# see.py <300|200|file.ac> x0 x1 y0 y1 z0 z1 view(L R F B T D) px/m out [regex]  : quick textured/coloured flat view of the source
import sys,re; sys.path.insert(0,'/work/w4/dev/b77w')
from lib import *
from PIL import Image; Image.MAX_IMAGE_PIXELS=None
import os,hashlib
v=sys.argv[1]; bx=[float(a) for a in sys.argv[2:8]]; vw=sys.argv[8]; s=float(sys.argv[9]); out=sys.argv[10]; rx=re.compile(sys.argv[11] if len(sys.argv)>11 else '.'); tint=len(sys.argv)>12
D={'300':'300ER/777-300','200':'200ER/777-200'}; path=f'/work/originals/franck-vmd/boeing-777-flightgear/777-VMD/Models/Liveries-{D[v]}.ac' if v in D else v
O,M=parse(path); T={}
def tex(n):
    if n not in T:
        p=os.path.join(os.path.dirname(path),n.split('/')[-1]); p=p.replace('AFR8.png','AFR8LAT.png'); T[n]=np.asarray(Image.open(p).convert('RGB').resize((1024,1024))) if os.path.exists(p) else None
    return T[n]
A={'L':(0,2,1,1),'R':(0,2,1,-1),'F':(1,2,0,1),'B':(1,2,0,-1),'T':(0,1,2,-1),'D':(0,1,2,1)}[vw]; ax,ay,az,sg=A
w=int((bx[2*ax+1]-bx[2*ax])*s); h=int((bx[2*ay+1]-bx[2*ay])*s); Z=np.full((h,w),1e9); I=np.full((h,w,3),255,'u1')
for o in O:
    if not rx.search(o['name']) or re.search('seat|flash|flare|nav$|Beacon|Strobe',o['name']): continue
    P=np.array([(a,-c,b) for a,b,c in o['V']]); 
    if (P.max(0)<np.array(bx[::2])).any() or (P.min(0)>np.array(bx[1::2])).any(): continue
    col0=np.array([80+b%150 for b in hashlib.md5(o['name'].encode()).digest()[:3]],float); t=tex(o['tex']) if o['tex'] and not tint else None
    for fl,mt,q in o['S']:
        for k in range(1,len(q)-1):
            i=[q[0],q[k],q[k+1]]; p=P[[a[0] for a in i]]; c=p.mean(0)
            if any(c[j]<bx[2*j] or c[j]>bx[2*j+1] for j in range(3)): continue
            n=np.cross(p[1]-p[0],p[2]-p[0]); l=np.linalg.norm(n)
            if l<1e-10: continue
            n/=l; x=(p[:,ax]-bx[2*ax])*s; y=h-(p[:,ay]-bx[2*ay])*s; z=p[:,az]*sg
            i0,i1=max(0,int(x.min())),min(w-1,int(x.max())+1); j0,j1=max(0,int(y.min())),min(h-1,int(y.max())+1)
            if i1<i0 or j1<j0: continue
            X,Y=np.meshgrid(np.arange(i0,i1+1)+.5,np.arange(j0,j1+1)+.5); d=(y[1]-y[2])*(x[0]-x[2])+(x[2]-x[1])*(y[0]-y[2])
            if abs(d)<1e-9: continue
            a=((y[1]-y[2])*(X-x[2])+(x[2]-x[1])*(Y-y[2]))/d; b=((y[2]-y[0])*(X-x[2])+(x[0]-x[2])*(Y-y[2]))/d; e=1-a-b; m=(a>=-1e-3)&(b>=-1e-3)&(e>=-1e-3); zz=a*z[0]+b*z[1]+e*z[2]; m&=zz<Z[j0:j1+1,i0:i1+1]
            sh=.35+.65*abs(n@np.array([.25,.35,.6])/.74) if vw in'LRFB' else .35+.65*abs(n@np.array([.3,.3,.75])/.86)
            if t is not None:
                u=a*i[0][1]+b*i[1][1]+e*i[2][1]; vv=a*i[0][2]+b*i[1][2]+e*i[2][2]; c=t[((1-vv)*1024).astype(int)%1024,(u*1024).astype(int)%1024]
            else: c=np.broadcast_to(np.array(M[mt][0])*230 if not tint else col0,X.shape+(3,))
            Z[j0:j1+1,i0:i1+1][m]=zz[m]; I[j0:j1+1,i0:i1+1][m]=(c[m]*min(1,sh)).astype('u1')
if vw in 'RB': pass
Image.fromarray(I).save(out); print(out,I.shape)
