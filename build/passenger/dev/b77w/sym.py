import sys; src=open('/work/w4/dev/b77w/prep.py').read().split("L0=loops(skin)")[0]
exec(src)
key=lambda P,s: frozenset((round(p[0],2),round(p[1]*s,2)+0.0,round(p[2],2)) for p in P)
from collections import Counter
R={};Lf={}
for P,t in skin:
    c=np.mean([p[:3] for p in P],0)
    if c[1]>.05: R[key(P,1)]=(P,t)
    elif c[1]<-.05: Lf[key(P,-1)]=(P,t)
a=[k for k in R if k not in Lf]; b=[k for k in Lf if k not in R]
print(len(R),len(Lf),'only right',len(a),'only left',len(b))
h=lambda K:Counter((int((np.mean([q[0] for q in k])-X0)//4*4),'low' if np.mean([q[2] for q in k])<-.5 else 'up') for k in K)
print(sorted(h(a).items())); print(sorted(h(b).items()))
