import sys; sys.path.insert(0,'/work/w4')
from acn import parse
import numpy as np, bpy
from mathutils.bvhtree import BVHTree
O,m=parse('/work/originals/flightgear/fgdata/AI/Aircraft/767/Models/763.ac'); print(m)
o=[o for o in O if o['name']=='763'][0]; V=[(v[0],-v[2],v[1]) for v in o['V']]
print('flags',{hex(s[0]) for s in o['S']},'crease',o['crease'],'nverts',{len(s[2]) for s in o['S']})
b=BVHTree.FromPolygons(V,[[q[0] for q in s] for _,_,s in o['S']])
print('top z from above'); 
for x in [-25.4,-25.2,-25,-24.5,-24,-23.35,-23,-22,-21]: print(x,[round(h[0][2],2) if (h:=b.ray_cast((x,y,30),(0,0,-1),60))[0] else None for y in (0,.3,.6,.7)])
print('wing top z'); 
for x in [-1.65,-.95,0,.75,1.65]: print(x,[round(h[0][2],2) if (h:=b.ray_cast((x,y,30),(0,0,-1),60))[0] else None for y in (2.55,3,3.5,4,4.5,5)])
print('wing bottom z'); 
for x in [-1.65,-.95,-.5,0,.5,.75,1.65]: print(x,[round(h[0][2],2) if (h:=b.ray_cast((x,y,0),(0,0,1),60))[0] else None for y in (2.45,2.5,2.55,3,3.5,4,4.5,5,5.5)])
print('section half width by angle at x'); 
import math
for x in (-21.4,-20.9,-20.4,15.7,16.2,16.8):
    for zc in (4.65,):
        print(x,[(a,round(math.hypot(h[0][1],h[0][2]-zc),2)) for a in range(-20,95,10) if (h:=b.ray_cast((x,0,zc),(0,math.cos(math.radians(a)),math.sin(math.radians(a))),9))[0]])
# nose doors of the source
g=[o for o in O if o['name']=='Gear'][0]; W=[(v[0],-v[2],v[1]) for v in g['V']]
for fl,mt,s in g['S']:
    P=np.array([W[q[0]] for q in s]); 
    if P[:,0].min()>-23.4 and P[:,0].max()<-22 and abs(P[:,1]).min()>.7: 
        n=np.cross(P[1]-P[0],P[2]-P[0]); print(hex(fl),(n/np.linalg.norm(n)).round(1),[(tuple(p.round(2)),round(q[1],3),round(q[2],3)) for p,q in zip(P,s)])
for fl,mt,s in g['S']:
    P=np.array([W[q[0]] for q in s]); 
    if P[:,1].min()>4.78 and P[:,1].max()<5.04 and P[:,2].min()>1.27 and len(s)>3 : 
        n=np.cross(P[1]-P[0],P[2]-P[0]); print(hex(fl),(n/np.linalg.norm(n)).round(1),[(tuple(p.round(2)),round(q[1],3),round(q[2],3)) for p,q in zip(P,s)])
