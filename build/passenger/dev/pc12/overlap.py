# overlap.py: which parts of xml/pc12.ac share pixels of the two pictures, and where (after prep.py). A dark part that shares some with a light one paints it dark
import sys,os,numpy as np,collections
W=os.path.abspath(__file__).rsplit('/',3)[0]+'/'; sys.path.insert(0,W); from acn import parse
A,M=parse(W+'xml/pc12.ac'); SZ={'pc12.png':(2048,1192),'pc12w.png':(2048,1292)}; own={k:np.full((h,w),-1,int) for k,(w,h) in SZ.items()}; C=collections.defaultdict(list)
for n,o in enumerate(A):
    t=str(o.get('tex') or o.get('texture') or ''); k='pc12w.png' if 'pc12w' in t else 'pc12.png' if 'pc12.png' in t else None
    if not k: continue
    w,h=SZ[k]; G=own[k]; mine=np.zeros_like(G,bool)
    for f in o['S']:
        q=np.array([[c[1]*w,(1-c[2])*h] for c in f[2]][:3]); lo=np.floor(q.min(0)).astype(int); hi=np.ceil(q.max(0)).astype(int); a=q[1]-q[0]; b=q[2]-q[0]; d=a[0]*b[1]-a[1]*b[0]
        if abs(d)<1e-6: continue
        X,Y=np.meshgrid(np.arange(max(lo[0],0),min(hi[0],w-1)+1)+.5,np.arange(max(lo[1],0),min(hi[1],h-1)+1)+.5); px,py=X-q[0,0],Y-q[0,1]; u=(px*b[1]-py*b[0])/d; v=(a[0]*py-a[1]*px)/d; m=(u>.02)&(v>.02)&(u+v<.98); mine[(Y[m]-.5).astype(int),(X[m]-.5).astype(int)]=1
    ys,xs=np.nonzero(mine&(G>=0))
    for y,x in zip(ys,xs): C[k,A[G[y,x]]['name'],o['name']].append((x*2,y*2))
    G[mine]=n
for c,l in sorted(C.items(),key=lambda c:-len(c[1])):
    if len(l)>12: l=np.array(l); print(*c,len(l),'px, box',l.min(0),l.max(0))
