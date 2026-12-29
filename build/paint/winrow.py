# winrow.py: finds the row of cabin windows in the white picture of a type: its height and its slope
import sys,numpy as np
from PIL import Image
import geom
from comp import comps
for t in sys.argv[1:]:
    im=np.asarray(Image.open(f'{geom.A}/{geom.sheet(t)}/Default.webp').convert('L').resize((2048,1024))).astype(int)
    a,part,c=comps(t); P=a[...,:3]; U=a[...,3:]; n=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]); n/=np.maximum(1e-9,np.linalg.norm(n,axis=1,keepdims=True)); cen=P.mean(1); M=geom.META[t]; L=M['len']
    m=(np.abs(n[:,0])>.8)&(np.abs(cen[:,0])<3.8)&(np.abs(cen[:,0])>1)&(part==0)&(np.abs(cen[:,2])<L*.45)&(cen[:,1]>M['crown']*.45)
    pts=[]; rng=np.random.default_rng(1); A3=np.linalg.norm(np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]),axis=1)/2
    for k in np.nonzero(m)[0]:
        N=int(A3[k]*400)+1; r=rng.random((N,2)); f=r.sum(1)>1; r[f]=1-r[f]; w=np.c_[1-r.sum(1),r]; p=w@P[k]; u=w@U[k]; g=im[(u[:,1]*1024).astype(int).clip(0,1023),(u[:,0]*2048).astype(int).clip(0,2047)]; d=g<75; pts.append(p[d])
    p=np.concatenate(pts); best=None
    p=p[(p[:,2]>-L*.36)&(p[:,2]<L*.30)]
    for k in np.arange(-.03,.0451,.0015):
        y=p[:,1]-k*p[:,2]; h,e=np.histogram(y,np.arange(1,9,.05)); hh=np.convolve(h,np.ones(4),'same'); i=hh.argmax()
        if best is None or hh[i]>best[0]: sel=np.abs(y-(e[i]+0.0))<.2; best=(hh[i],k,float(np.median(y[sel])),h.sum())
    w=geom.WIN.get(t); print(t,'found y %.2f slope %.4f share %.2f'%(best[2],best[1],best[0]/max(1,best[3])),'| game',w and (w['y'],w['k']),flush=True)
