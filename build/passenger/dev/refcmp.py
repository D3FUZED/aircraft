# refcmp.py <page A> <page B (unreduced)> <out> type:paint ...: the same close pictures from both pages, and the places where they differ by more than an edge
import sys,json,subprocess,os; import numpy as np
H=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0,H+'/dev'); sys.path.insert(0,H); import wheels,moves
from PIL import Image,ImageDraw,ImageFilter
A,B,out=sys.argv[1:4]; meta=json.load(open(H+'/../p4/meta.json')); W,Hh=720,460; far=float(os.environ.get('FAR','1'))
def views(t):
    L=json.load(open(f'{H}/full/{t}/layout.json')); w=[]
    for x in wheels.find(t): M=moves.mat(L['moves'][x['m']]['steps'],0); w.append((x['r'],M[:3,:3]@x['c']+M[:3,3]))
    big=max(r for r,_ in w); w=[c for r,c in w if r>.55*big]; nose=min(w,key=lambda c:c[2]); main=[c for c in w if c[2]>nose[2]+3 and c[0]>0]; x=max(c[0] for c in main); z=np.mean([c[2] for c in main]); ln=meta[t]['len']; hw=meta[t]['crown']; u=(ln/40)**.6; e=min((s for s in [0]),default=0); k=ln/40; en=meta[t]['span']*.16
    V=dict(gearL=((-x-5*u,1.5,z-3*u),(-x,1.1*u,z)),gearR=((x+5*u,1.4,z+3.4*u),(x,1.1*u,z)),inside=((-.3,1.0,z+5*u),(-x*.7,1.5*u,z)),insideR=((.3,.8,z-6*u),(x*.7,1.7*u,z)),noseL=((-4.5*u,1.3,nose[2]-3*u),(0,1.*u,nose[2])),noseR=((4.5*u,1.3,nose[2]+3*u),(0,1.*u,nose[2])),
      engF=((-en-7*u,2.4,z-14*k),(-en,2*u,z-6*k)),engR=((en+8*u,2.2,z+3*u),(en,2.2*u,z-6*k)),engO=((en+9*u,2.6,z-9*k),(en,2.2*u,z-6*k)),bellyF=((0,.7,z-9*u),(0,2.2*u,z)),bellyB=((-2*u,.7,z+9*u),(0,2.2*u,z-1)),rootL=((-8*u,hw*1.15,z+10*u),(-1.8*u,hw*.6,z+u)),rootR=((9*u,hw*1.2,z-9*u),(1.8*u,hw*.6,z)),tail=((-12*u,hw*1.3,ln/2+7*u),(0,hw*.95,ln/2-5*u)),nose=((-8*u,hw*.9,-ln/2-5*u),(0,hw*.55,-ln/2+4*u)))
    if far!=1: V={k:(tuple(np.array(q)+(np.array(p)-q)*far),q) for k,(p,q) in V.items()}
    G=dict(upB=((-3*u,2,z+11*u),(0,2.2*u+6,z-1),.5),upF=((4*u,2,nose[2]-9*u),(0,2.*u+6,nose[2]+3),.5),upAll=((-6*u,1.5,z-10*u),(0,2.2*u+6,z),1.)); return V,G,-34+ln/2
sh=[]; names=[]
for a in sys.argv[4:]:
    t,l=a.split(':'); V,G,fz=views(t)
    for i,(n,v) in enumerate([*V.items(),*G.items()]): sh.append(dict(view='stand',set=[] if i else [['#type',t],['#paint',l],['#phase','parked']],open=0,gear=v[2] if len(v)>2 else 0,pos=[float(v[0][0]),float(v[0][1]),float(v[0][2]+fz)],tgt=[float(v[1][0]),float(v[1][1]),float(v[1][2]+fz)])); names.append((a,n))
jobs=[]
for tag,P in (('a',A),('b',B)):
    for i,s in enumerate(sh): s['out']=f'shots/rc_{out}_{tag}{i}.png'
    f=f'{H}/shots/rc_{out}_{tag}.json'; json.dump(dict(w=W,h=Hh,bare=1,shots=sh),open(f,'w')); jobs.append(subprocess.Popen(['node','shot.js',f],cwd=H,env={**os.environ,'PAGE':P},stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True))
for j in jobs: [print(x) for x in j.communicate()[0].split('\n') if 'rror' in x]
R=[]
for i,(a,n) in enumerate(names):
    x,y=[Image.open(f'{H}/shots/rc_{out}_{q}{i}.png').convert('RGB') for q in 'ab']; d=np.abs(np.asarray(x.filter(ImageFilter.GaussianBlur(1))).astype(int)-np.asarray(y.filter(ImageFilter.GaussianBlur(1)))).max(2)
    m=np.asarray(Image.fromarray(((d>38)*255).astype('u1')).filter(ImageFilter.MinFilter(5)))>0; R.append((int(m.sum()),i,a,n,m))
R.sort(key=lambda r:-r[0]); T={}
for c,i,a,n,m in R: T.setdefault(a,[]).append(f'{n} {c}')
for a in T: print(a,', '.join(T[a][:9]))
K=[r for r in R if r[0]>int(os.environ.get('MIN','25'))][:int(os.environ.get('TOP','18'))]; S=Image.new('RGB',(W*2//2*3*2//2,max(1,(len(K)+2)//3)*Hh//2)); S=Image.new('RGB',(W*3,max(1,(len(K)+2)//3)*(Hh//2)))
for j,(c,i,a,n,m) in enumerate(K):
    ys,xs=np.nonzero(m)
    for q,g in enumerate('ab'):
        im=Image.open(f'{H}/shots/rc_{out}_{g}{i}.png').convert('RGB'); dr=ImageDraw.Draw(im); 
        if g=='a': dr.rectangle((xs.min()-8,ys.min()-8,xs.max()+8,ys.max()+8),outline=(255,0,0),width=2)
        dr.text((8,8),f'{a} {n} {c} '+('page' if g=='a' else 'unreduced'),fill=(255,60,0)); S.paste(im.resize((W//2,Hh//2),Image.LANCZOS),((j%3)*W+q*W//2,(j//3)*(Hh//2)))
S.save(f'{H}/shots/rc_{out}.png'); print(S.size)
