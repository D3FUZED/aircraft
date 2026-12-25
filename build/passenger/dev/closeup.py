# closeup.py <out name> <type:paint> ... : one row of close pictures per aircraft: main gear from outside, nose gear, engine from ahead and from behind, belly, wing root from behind. PAGE as in shot.js
import sys,json,subprocess,os; import numpy as np
H=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0,H+'/dev'); sys.path.insert(0,H); import wheels,moves
from PIL import Image,ImageDraw
out=sys.argv[1]; meta=json.load(open(os.environ.get('PAGE',H+'/../p4')+'/meta.json')); sh=[]; W,Hh=560,360; n=0; rows=[]
for a in sys.argv[2:]:
    t,l=a.split(':'); L=json.load(open(f'{H}/full/{t}/layout.json')); w=[]
    for x in wheels.find(t):
        M=moves.mat(L['moves'][x['m']]['steps'],0); w.append((x['r'],M[:3,:3]@x['c']+M[:3,3]))
    big=max(r for r,_ in w); w=[c for r,c in w if r>.55*big]; nose=min(w,key=lambda c:c[2]); main=[c for c in w if c[2]>nose[2]+3 and c[0]>0]; g=max(main,key=lambda c:c[0]); fz=-34+meta[t]['len']/2; k=meta[t]['len']/40; x,z=g[0],np.mean([c[2] for c in main]); u=k**.6
    V=[((-x-5*u,1.5,z-3*u),(-x,1.1*u,z)),((-4.5*u,1.3,nose[2]-3*u),(0,1.0*u,nose[2])),((-x-9*u,2.4,z-15*k),(-x-1.5*k,2.1*u,z-6*k)),((-x-7*u,1.8,z+3*u),(-x-1.5*k,2.4*u,z-6*k)),((-x-2*u,1.0,z-9*u),(0,2.2*u,z+2*u)),((-8*u,6*u,z+10*u),(-1.8*u,3.2*u,z+1*u)),((x+8*u,6*u,z+10*u),(1.8*u,3.2*u,z+1*u))]
    for i,(p,q) in enumerate(V): sh.append(dict(view='stand',set=[] if i else [['#type',t],['#paint',l],['#phase','parked']],open=0,gear=0,pos=[float(p[0]),float(p[1]),float(p[2]+fz)],tgt=[float(q[0]),float(q[1]),float(q[2]+fz)],out=f'shots/cu{n}.png')); n+=1
    rows.append((a,len(V)))
json.dump(dict(w=W,h=Hh,bare=1,shots=sh),open(f'{H}/shots/cu_{os.path.basename(out)}.json','w')); r=subprocess.run(['node','shot.js',f'shots/cu_{os.path.basename(out)}.json'],cwd=H,capture_output=True,text=True); [print(x) for x in (r.stdout+r.stderr).split('\n') if 'rror' in x]
c=max(k for _,k in rows); M=Image.new('RGB',(W*c,Hh*len(rows))); n=0
for i,(a,k) in enumerate(rows):
    for j in range(k): im=Image.open(f'{H}/shots/cu{n}.png').convert('RGB'); ImageDraw.Draw(im).text((8,8),a,fill=(255,60,0)); M.paste(im,(j*W,i*Hh)); n+=1
M.save(f'{H}/shots/{out}.png'); print(M.size)
