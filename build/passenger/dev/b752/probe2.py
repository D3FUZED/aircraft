import sys; sys.path.insert(0,'/work/w4/dev/b752')
import numpy as np
from uvfit import load,comps
np.set_printoptions(suppress=True,precision=4)
a=[o for o in load('/work/originals/flightgear/fgdata/AI/Aircraft/757/Models/757-200.ac') if o['name']=='airframe'][0]
V,G=comps(a)
for k,L in G.items():
    P=np.array([V[q[0]] for s in L for q in s])
    if P[:,2].max()>8 or (P[:,2].min()<2.1 and len(L)>200):
        for s in L:
            p=V[[q[0] for q in s]]; n=np.cross(p[1]-p[0],p[2]-p[0]); n/=np.linalg.norm(n); u=np.array([q[1:] for q in s])
            if len(L)<20: print(len(L),'n',n.round(2),[(tuple(q.round(2)),tuple(w.round(3))) for q,w in zip(p,u)])
        for sd in (1,-1):
            X=[];Y=[]
            for s in L:
                p=V[[q[0] for q in s]]; n=np.cross(p[1]-p[0],p[2]-p[0]); n/=np.linalg.norm(n)
                if n[1]*sd>.5: X+=[(*q[[0,2]],1) for q in p]; Y+=[q[1:] for q in s]
            X=np.array(X);Y=np.array(Y); c,*_=np.linalg.lstsq(X,Y,rcond=None); print(len(L),sd,c.T,np.abs(X@c-Y).max())
B='/work/originals/fgmembers/757-200/Models/757-200.ac'
O={o['name']:o for o in load(B)}
print('full fin silhouette')
T=[]
for n in ('VStab','Rudder','Fuselage'):
    V,_=comps(O[n]); 
    for s in O[n]['S']: T.append(V[[q[0] for q in s[2]]][:,[0,2]])
def sil(T,z):
    X=[]
    for p in T:
        for i in range(len(p)):
            a_,b=p[i],p[(i+1)%len(p)]
            if (a_[1]-z)*(b[1]-z)<=0 and a_[1]!=b[1]: X.append(a_[0]+(b[0]-a_[0])*(z-a_[1])/(b[1]-a_[1]))
    return (min(X),max(X)) if X else None
for z in np.arange(2.4,10,.4): print(round(z,2),[round(v,2) for v in sil(T[:],z) or []],end=' ')
print('\nAI fin')
T=[]
V,G=comps(a)
for k,L in G.items():
    P=np.array([V[q[0]] for s in L for q in s])
    if P[:,2].max()>8: T+=[V[[q[0] for q in s]][:,[0,2]] for s in L]
for z in np.arange(5.2,13.1,.4): print(round(z,2),[round(v,2) for v in sil(T,z) or []],end=' ')
