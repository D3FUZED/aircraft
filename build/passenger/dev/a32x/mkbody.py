# mkbody.py: copy of the A320 body whose fuselage picture strips are re-spaced for the 44.5 m body (same picture size, even detail along the whole length).
# Only texture coordinates change; the points are moved by "cut" in cfg/. Writes A321-body.ac, layout321.npz (moved picture pieces, masks), layout320.npz
import sys,os; D=os.path.dirname(os.path.abspath(__file__)); W=os.path.dirname(os.path.dirname(D)); sys.path[:0]=[W,D]
import numpy as np; from PIL import Image,ImageDraw
from lay import *
def scan(path): # every face with a Fuse-Main picture: line numbers of its corners, uv, x
    L=open(path,encoding='latin-1').read().split('\n'); i=[1]; out=[]
    while L[i[0]].startswith('MATERIAL'): i[0]+=1
    def obj(off):
        i[0]+=1; name=tex='';loc=[0,0,0];V=[];F=[]
        while True:
            k=L[i[0]].split(None,1); i[0]+=1
            if not k: continue
            c=k[0]
            if c=='name': name=k[1].strip().strip('"')
            elif c=='texture': tex=k[1].strip().strip('"').split('/')[-1]
            elif c=='loc': loc=[float(q) for q in k[1].split()]
            elif c=='data': i[0]+=1
            elif c=='numvert': n=int(k[1]); V=[tuple(map(float,q.split()[:3])) for q in L[i[0]:i[0]+n]]; i[0]+=n
            elif c=='numsurf':
                for _ in range(int(k[1])):
                    i[0]+=1
                    if L[i[0]].startswith('mat'): i[0]+=1
                    n=int(L[i[0]].split()[1]); i[0]+=1; F.append((i[0],[(int(a[0]),float(a[1]),float(a[2])) for a in (q.split() for q in L[i[0]:i[0]+n])])); i[0]+=n
            elif c=='kids':
                o=[off[j]+loc[j] for j in range(3)]
                if tex=='Fuse-Main.png':
                    for ln,r in F: out.append(dict(o=name,ln=ln,r=r,x=[V[q[0]][0]+o[0] for q in r],p=[(V[q[0]][0]+o[0],-V[q[0]][2]-o[2],V[q[0]][1]+o[1]) for q in r]))
                for _ in range(int(k[1])): obj(o)
                return
    obj([0,0,0]); return L,out
def main():
    todo=[('A320-216.ac','A321-body.ac'),('CFM56.ac','A321-CFM56.ac'),('CFMLEAP1A.ac','A321-LEAP.ac')]; FI=[]; TX=[]
    for k,(a,b) in enumerate(todo):
        L,F=scan(SRC+a); TX.append(L); FI+=[dict(f,k=k) for f in F]
    par={}
    def fnd(i):
        while par.setdefault(i,i)!=i: par[i]=par[par[i]]; i=par[i]
        return i
    for f in FI:
        ks=[(round(q[1]*8192),round(q[2]*8192)) for q in f['r']]
        for q in ks[1:]: par[fnd(q)]=fnd(ks[0])
    isl={}
    for f in FI: isl.setdefault(fnd((round(f['r'][0][1]*8192),round(f['r'][0][2]*8192))),[]).append(f)
    P=lambda uv:[(u*S,(1-v)*S) for u,v in uv]; q=2 # masks at half size
    def ras(uvs,grow=0):
        im=Image.new('L',(S//q,S//q)); d=ImageDraw.Draw(im)
        for uv in uvs:
            p=[(a/q,b/q) for a,b in P(uv)]; d.polygon(p,fill=255,outline=255)
            if grow: d.line(p+[p[0]],fill=255,width=grow)
        return np.array(im)>0
    strip=[];rest=[]
    for fs in isl.values():
        ok=sum(1 for f in fs if min(r[2] for r in f['r'])>.555 and max(abs(r[1]-U0-K0*x) for r,x in zip(f['r'],f['x']))<.004); (strip if ok>.5*len(fs) else rest).append(fs)
    old=ras([[(r[1],r[2]) for r in f['r']] for fs in strip for f in fs]); new=ras([[(float(g(r[1])),r[2]) for r in f['r']] for fs in strip for f in fs],3)
    r2=[]
    for fs in rest: # pieces that take their colour from the middle of a strip move with it
        m=ras([[(r[1],r[2]) for r in f['r']] for f in fs]); (strip if (m&old).sum()>.5*m.sum() else r2).append(fs)
    rest=r2; mrest=np.zeros((S//q,S//q),bool); mv=[]; boxes=[]
    for fs in rest: m=ras([[(r[1],r[2]) for r in f['r']] for f in fs],3); fs[0]['m']=m
    # neighbours that touch move as one picture block
    for fs in rest:
        m=fs[0]['m']; ys,xs=np.nonzero(m)
        if not len(ys): print('outside the picture',fs[0]['o'],len(fs),[tuple(round(q,3) for q in r) for r in fs[0]['r']][:3]); fs[0]['hit']=False; continue
        fs[0]['hit']=(m&new).sum()>max(3,.02*m.sum()); fs[0]['b']=(xs.min(),ys.min(),xs.max()+1,ys.max()+1)
        if not fs[0]['hit']: mrest|=m
    hits=[fs for fs in rest if fs[0]['hit']]; print('strip pieces',len(strip),'others',len(rest),'in the way',[(fs[0]['o'],tuple(int(v) for v in fs[0]['b'])) for fs in hits])
    full=np.asarray(Image.open(D+'/blank320.png').convert('L').resize((S//q,S//q)))
    occ=new|mrest; 
    if hits: # one block per group of overlapping boxes, to a free place
        grp=[]
        for fs in hits:
            b=list(fs[0]['b']); g_=[fs]
            for h in [h for h in grp if not(h[0][2]<b[0]-2 or h[0][0]>b[2]+2 or h[0][3]<b[1]-2 or h[0][1]>b[3]+2)]: b=[min(b[0],h[0][0]),min(b[1],h[0][1]),max(b[2],h[0][2]),max(b[3],h[0][3])]; g_+=h[1]; grp.remove(h)
            grp.append((b,g_))
        I=lambda o:np.pad(o.astype('i4').cumsum(0).cumsum(1),((1,0),(1,0)))
        for b,g_ in sorted(grp,key=lambda h:-(h[0][2]-h[0][0])*(h[0][3]-h[0][1])):
            for sc in (1,.75,.6,.5,.4,.3):
                w,h=int((b[2]-b[0])*sc)+8,int((b[3]-b[1])*sc)+8; J=I(occ); T=J[h:,w:]-J[:-h,w:]-J[h:,:-w]+J[:-h,:-w]; ys,xs=np.nonzero(T==0)
                if len(ys): break
            assert len(ys),'no free place'; k=int(np.argmin(np.abs(ys-b[1])+np.abs(xs-b[0]))); y,x=int(ys[k])+4,int(xs[k])+4
            occ[y-4:y-4+h,x-4:x-4+w]=True; mv.append((b,(x,y,int((b[2]-b[0])*sc),int((b[3]-b[1])*sc)))); print('block',[int(v) for v in b],'->',mv[-1][1],[fs[0]['o'] for fs in g_])
            for fs in g_:
                for f in fs: f['d']=(b,mv[-1][1])
    ch=0; st={id(f) for fs in strip for f in fs}
    for f in FI:
        L=TX[f['k']]
        for j,(v,a,b_) in enumerate(f['r']):
            if id(f) in st: a=float(g(a))
            elif 'd' in f: B,(x,y,w,h)=f['d']; a=(x+(a*S/q-B[0])*w/(B[2]-B[0]))*q/S; b_=1-(y+((1-b_)*S/q-B[1])*h/(B[3]-B[1]))*q/S
            else: continue
            L[f['ln']+j]=f'{v} {a:.6f} {b_:.6f}'; ch+=1
    for k,(a,b) in enumerate(todo): open(D+'/'+b,'w').write('\n'.join(TX[k]))
    print('corners changed',ch,'of',sum(len(f['r']) for f in FI))
    np.savez_compressed(D+'/layout321.npz',strip=new,old=old,rest=mrest,moved=np.array([[*map(int,b),*t] for b,t in mv]).reshape(-1,8))
if __name__=='__main__': main()
