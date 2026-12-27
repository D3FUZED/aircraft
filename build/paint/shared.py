# shared.py: pieces that get paint although they aren't body, fin or engine, because they use the same spot of the picture
import sys,numpy as np,geom
from comp import comps
for t in sys.argv[1:]:
    a,part,c=comps(t); P=geom.straight(t,a[...,:3]); cen=P.mean(1); A3=np.linalg.norm(np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]),axis=1)/2; g=geom.build(t); F=g['frame']; lab=np.full((2048,4096),-1,'i4'); lab[g['ys'],g['xs']]=np.arange(len(g['xs'])); uv=(a[...,3:].mean(1)*[4096,2048]).astype(int).clip(0,[4095,2047]); i=lab[uv[:,1],uv[:,0]]; far=(i>=0)&(np.linalg.norm(g['P'][i]-cen,axis=1)>.6)&(part==0)
    r=[(round(float(A3[far&(c==k)].sum()),2),int(k),cen[far&(c==k)].mean(0).round(1).tolist(),g['P'][i[far&(c==k)]].mean(0).round(1).tolist(),np.bincount(g['cls'][i[far&(c==k)]]).tolist()) for k in np.unique(c[far])]
    print(t,round(float(A3[far].sum()),1),'m2',sorted(r,reverse=True)[:7])
