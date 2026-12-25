# thinsheets.py: some source models have two sheets 1 to 2 cm apart, such as the outside and the inside of an engine cover. After simplification the inner one cuts through the outer one (splinters of another colour),
# and far away both flicker. part(g, x0, x1, by, within) moves the plain coloured sheet that lies behind a painted one `by` metres away from it. Where the two sheets are joined (the rear edge) nothing moves.
import numpy as np
def part(g,H,x0,x1,by=.07,within=.03):
    import bpy; from mathutils.bvhtree import BVHTree; from mathutils import Vector
    P,I,U=g['P'].astype(float),g['I'].reshape(-1,3),g['U']; c=P[I]; N=np.cross(c[:,1]-c[:,0],c[:,2]-c[:,0]); A=np.linalg.norm(N,axis=1); N/=A[:,None]+1e-12
    ax=np.abs(c[:,:,0]); e=(ax.min(1)>x0)&(ax.max(1)<x1)&(A>2e-6); flat=(U[I][:,:,1].max(1)<16/H)&(np.ptp(U[I][:,:,0],1)<1e-3); o=np.nonzero(e&~flat)[0]; B=BVHTree.FromPolygons([tuple(p) for p in P],[tuple(int(x) for x in i) for i in I[o]]); S=[]
    for k in np.nonzero(e&flat)[0]:
        ok=1
        for w in ((.34,.33,.33),(.8,.1,.1),(.1,.8,.1),(.1,.1,.8)):
            q=B.find_nearest(Vector(w@c[k])); ok&=q[3]<within and abs(np.dot(q[1],N[k]))>.8
        if ok: S.append(k)
    if not S: return 0,0
    key=np.unique(np.round(P,4),axis=0,return_inverse=True)[1].ravel(); m=np.zeros(len(I),bool); m[S]=1; mine=np.zeros(key.max()+1,bool); mine[key[I[m]]]=1; other=np.zeros_like(mine); other[key[I[~m&~(flat&e)]]]=1; hold=mine&other; at=np.zeros((len(mine),3)); at[key]=P; H_=at[hold]; D=np.zeros_like(at)
    for v in np.nonzero(mine&~hold)[0]:
        p=at[v]; q=B.find_nearest(Vector(p)); n=np.array(q[1]); d=p-np.array(q[0]); s=np.sign(d@n) if q[3]>1e-3 else 0
        if not s: continue
        t=np.linalg.norm(H_-p,axis=1).min() if len(H_) else 9; D[v]=n*s*by*min(1,t/(3*by))
    g['P'][:]=(P+D[key]).astype('<f4'); return len(S),int((np.abs(D).max(1)>0).sum())
