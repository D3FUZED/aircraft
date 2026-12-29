# through.py [rays]: looks at the finished shape (after dump.mjs) from many places round it and lists where one sees the back of a face first, so through a hole. Gear down, doors shut
import os,sys,numpy as np,collections; W=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../..')+'/shots/mesh/'; import bpy; from mathutils.bvhtree import BVHTree
P=np.concatenate([np.fromfile(W+f+'.f32','<f4').reshape(-1,3,6)[:,:,:3] for f in('body0','move0')]).astype(float); t=BVHTree.FromPolygons([tuple(p) for p in P.reshape(-1,3)],[(i*3,i*3+1,i*3+2) for i in range(len(P))]); N=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]); a=np.linalg.norm(N,axis=1); r=np.random.default_rng(3); n=int(sys.argv[1]) if len(sys.argv)>1 else 300000
C=collections.Counter(); D=collections.defaultdict(list); seen=0; k=r.choice(len(P),n,p=a/a.sum()*.4+.6/len(P)); w=r.dirichlet((1,1,1),n)
for i in range(n):
    q=(P[k[i]]*w[i][:,None]).sum(0); d=r.normal(size=3); d/=np.linalg.norm(d); s=q+d*22
    if d[1]<-.25: continue
    h=t.ray_cast(tuple(s),tuple(-d),30)
    if h[2] is None: continue
    seen+=1
    if N[h[2]]@(-d)>1e-4*a[h[2]]: c=tuple((np.array(h[0])/.25).round().astype(int)); C[c]+=1; D[c].append(np.r_[h[0],d])
print('rays that met it',seen,'backs seen',sum(C.values()))
for c,m in C.most_common(16): v=np.array(D[c]); print((np.array(c)*.25).tolist(),m,'middle',v[:,:3].mean(0).round(3).tolist(),'seen from',[x.round(2).tolist() for x in v[:3,3:]])
