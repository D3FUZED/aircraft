import sys; sys.path.insert(0,'/work/w4/dev/b77w')
from lib import *
v=sys.argv[1]; O,_=parse(f'/work/originals/franck-vmd/boeing-777-flightgear/777-VMD/Models/Liveries-{"300ER/777-300" if v=="300" else "200ER/777-200"}.ac'); by={o['name']:o for o in O}
names=[n for n in sys.argv[2:]]
E={}; k=lambda p:tuple(round(x,3) for x in p)
for n in names:
    o=by[n]
    for fl,mt,s in o['S']:
        q=[k(o['V'][a[0]]) for a in s]
        for a,b in zip(q,q[1:]+q[:1]):
            if a==b: continue
            if (b,a) in E: E.pop((b,a))
            else: E[(a,b)]=n
par={}
def f(i):
    while par.setdefault(i,i)!=i: par[i]=par[par[i]]; i=par[i]
    return i
for a,b in E: par[f(a)]=f(b)
g=collections.defaultdict(list)
for a,b in E: g[f(a)].append((a,b))
L=[]
for c in g.values():
    P=np.array([p for e in c for p in e]); P=np.stack([P[:,0],-P[:,2],P[:,1]],1); L.append((len(c),P.min(0),P.max(0)))
L.sort(key=lambda t:(t[1][0]))
print(len(L),'open edges')
import itertools
for n,a,b in L:
    d=b-a
    if (d[0]<.3 and d[2]<.4 and n in(18,20)): continue
    print('%4d  x %6.2f %6.2f  y %5.2f %5.2f  z %5.2f %5.2f'%(n,a[0],b[0],a[1],b[1],a[2],b[2]))
print('small round ones',sum((b-a)[0]<.3 and (b-a)[2]<.4 and n in(18,20) for n,a,b in L))
