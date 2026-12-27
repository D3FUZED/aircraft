import numpy as np,sys
from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
import os; K=os.path.dirname(os.path.abspath(__file__))+'/work' # comp.py <type> <how many>: the separate pieces of a type, largest first
def comps(t):
    a=np.fromfile(f'{K}/geo/{t}.f32','f4').reshape(-1,3,5); part=np.fromfile(f'{K}/geo/{t}.part','u1'); P=a[...,:3]
    q=np.round(P.reshape(-1,3)/.004).astype('i8'); _,v=np.unique(q,axis=0,return_inverse=True); v=v.reshape(-1,3); n=v.max()+1
    g=coo_matrix((np.ones(len(v)*2),(np.r_[v[:,0],v[:,1]],np.r_[v[:,1],v[:,2]])),shape=(n,n)); _,l=connected_components(g,False); return a,part,l[v[:,0]]
if __name__=='__main__':
    a,part,c=comps(sys.argv[1]); P=a[...,:3]; A=np.linalg.norm(np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]),axis=1)/2
    for i in sorted(set(c),key=lambda i:-A[c==i].sum())[:int(sys.argv[2])]:
        m=c==i; p=P[m].reshape(-1,3); print(i,m.sum(),'area %.1f'%A[m].sum(),'lo',p.min(0).round(2),'hi',p.max(0).round(2),'parts',set(part[m].tolist()) if len(set(part[m].tolist()))<6 else '..')
