import sys; sys.path.insert(0,'/work/w4')
from acn import parse
import numpy as np
f,name=sys.argv[1:3]
O,_=parse('/work/originals/'+f)
for o in O:
    if o['name']!=name: continue
    par=list(range(len(o['V']))); at={}
    def fnd(i):
        while par[i]!=i: par[i]=par[par[i]]; i=par[i]
        return i
    for i,v in enumerate(o['V']): par[fnd(i)]=fnd(at.setdefault(tuple(round(q,3) for q in v),i))
    for fl,mt,s in o['S']:
        for q in s[1:]: par[fnd(q[0])]=fnd(s[0][0])
    g={}
    for sf in o['S']: g.setdefault(fnd(sf[2][0][0]),[]).append(sf)
    R=[]
    for k,L in g.items():
        ids={q[0] for sf in L for q in sf[2]}; V=np.array([(o['V'][i][0],-o['V'][i][2],o['V'][i][1]) for i in ids]); uv=np.array([[q[1],q[2]] for sf in L for q in sf[2]]); R.append((V.min(0),V.max(0),len(L),uv.min(0),uv.max(0)))
    R.sort(key=lambda r:tuple(np.round(r[0],1)))
    for a,b,n,u,v in R: print(n,'x %.2f %.2f y %.2f %.2f z %.2f %.2f'%(a[0],b[0],a[1],b[1],a[2],b[2]),'uv %.2f %.2f..%.2f %.2f'%(*u,*v))
