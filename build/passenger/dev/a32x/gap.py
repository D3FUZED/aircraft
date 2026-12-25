import sys; sys.path[:0]=['dev/a32x','.']
import numpy as np, mkbody; from collections import Counter
_,F=mkbody.scan(mkbody.SRC+'A320-216.ac')
k=lambda p:tuple(np.round(p,3))
def bound(fs):
    c={}
    for f in fs:
        p=f['p']; n=len(p)
        for i in range(n):
            a,b=k(p[i]),k(p[(i+1)%n]); 
            if (b,a) in c: c.pop((b,a))
            else: c[(a,b)]=f
    return c
print(Counter(f['o'] for f in F).most_common(60))
for d in ('Cargo1','Cargo2','DoorL1','DoorR4'):
    D=[f for f in F if f['o']==d]; q=np.array([p for f in D for p in f['p']]); lo,hi=q.min(0),q.max(0); print(d,len(D),lo.round(3),hi.round(3))
    B=bound(D); print(' door edge',len(B))
    N=[f for f in F if f['o']!=d and not f['o'].endswith('Inner') and (np.array(f['p']).min(0)<hi+.3).all() and (np.array(f['p']).max(0)>lo-.3).all()]; print(' near',Counter(f['o'] for f in N))
    H=bound(N); E=[e for e in H if all((np.array(p)>lo-.12).all() and (np.array(p)<hi+.12).all() for p in e)]; print(' hole edges',len(E))
    A=np.array([[a,b] for a,b in E]) if E else np.zeros((0,2,3))
    for a,b in B:
        m=(np.array(a)+b)/2; 
        t=np.clip(((m-A[:,0])*(A[:,1]-A[:,0])).sum(1)/np.maximum(1e-9,((A[:,1]-A[:,0])**2).sum(1)),0,1); c=A[:,0]+t[:,None]*(A[:,1]-A[:,0]); dd=np.linalg.norm(c-m,axis=1); j=dd.argmin(); print('  ',m.round(2),'gap',round(float(dd[j]),3),(c[j]-m).round(3))
