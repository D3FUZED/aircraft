import sys; sys.path.insert(0,'/work/w4')
import numpy as np, bpy
from acn import parse
from mathutils.bvhtree import BVHTree
o,m=parse('/work/originals/imfrustrated45/a350-family/Models/A350-900.ac'); D={x['name']:x for x in o}
f=D['Fuselage.001']; V=[tuple(v) for v in f['V']]; T=[]
for fl,mt,s in f['S']:
    if fl&15: continue
    for k in range(1,len(s)-1): T.append((s[0][0],s[k][0],s[k+1][0]))
b=BVHTree.FromPolygons(V,T)
w=D['cabin.windows']; W=np.array(w['V']); par=list(range(len(W)))
def fn(i):
    while par[i]!=i: i=par[i]
    return i
for fl,mt,s in w['S']:
    for q in s[1:]: par[fn(q[0])]=fn(s[0][0])
g={}
for i in range(len(W)): g.setdefault(fn(i),[]).append(i)
print(len(g)); r=[]
for k,v in g.items(): q=W[v]; r.append((q.min(0).round(2).tolist(),q.max(0).round(2).tolist(),len(v)))
r.sort()
for x in r[:12]+r[-8:]: print(x)
print([x for x in r if x[1][1]>3])
print('sizes',sorted({tuple((np.array(x[1])-np.array(x[0])).round(1)) for x in r}))
hole=0
for lo,hi,n in r:
    x,y=(lo[0]+hi[0])/2,(lo[1]+hi[1])/2; h=b.ray_cast((x,y,9),(0,0,-1),9); hole+=h[0] is None or abs(h[0][2])<abs(lo[2])-.6
print('holes',hole)
print('half width at door height (y up 2.2) by x', {x:round(b.ray_cast((x,2.2,9),(0,0,-1),12)[0][2],2) if b.ray_cast((x,2.2,9),(0,0,-1),12)[0] else None for x in [-28.2,-27.5,-26.6,-26,-25,-24,17.5,18,19,19.4,20,20.6,21]})
print('and y 1.4', {x:round(b.ray_cast((x,1.4,9),(0,0,-1),12)[0][2],2) for x in [-28.2,-27.5,-26.6,-25,17.5,18,19,20.8]})
print('and y 3', {x:round(b.ray_cast((x,3.,9),(0,0,-1),12)[0][2],2) for x in [-28.2,-27.5,-26.6,-25,17.5,18,19,20.8]})
print('crown,keel at mid', b.ray_cast((-10,9,.05),(0,-1,0),12)[0], b.ray_cast((-15,-9,.05),(0,1,0),12)[0])
for n in ('Cube.013','Cube.017','Cube.018','Cube.019','Cube.020','Cube.021','Cube.022','Cube.024','Cube.026','Cube.027','Cube.030','right.main.door.002'):
    x=D[n]; q=np.array(x['V']); print(n,x['tex'],q.min(0).round(2),q.max(0).round(2),len(x['S']),m[x['S'][0][1]][0])
