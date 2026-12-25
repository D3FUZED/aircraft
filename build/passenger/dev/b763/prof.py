# belly and side profile of the background body, FG metres
import sys; sys.path.insert(0,'/work/w4')
from acn import parse
import numpy as np, bpy
from mathutils.bvhtree import BVHTree
O,_=parse('/work/originals/flightgear/fgdata/AI/Aircraft/767/Models/763.ac')
o=[o for o in O if o['name']=='763'][0]; V=[(v[0],-v[2],v[1]) for v in o['V']]
b=BVHTree.FromPolygons(V,[[q[0] for q in s] for _,_,s in o['S']])
print('belly z from below (row x, col y)'); ys=[0,.3,.6,.72,1,1.5,2,2.5,3,3.5,4,4.6,5]
print('      '+' '.join('%5.2f'%y for y in ys))
for x in [-26,-25.6,-25.3,-25,-24.5,-24,-23.5,-23,-22.5,-22,-21.5,-3,-2.5,-2,-1.5,-1,-.5,0,.5,1,1.5,2,2.5,3]:
    print('%5.1f '%x+' '.join('%5.2f'%h[0][2] if (h:=b.ray_cast((x,y,-5),(0,0,1),30))[0] else '  -  ' for y in ys))
print('half width at z'); zs=[1.9,2.1,2.5,3,3.5,4,4.5,5,5.5,6,6.5,7]
print('      '+' '.join('%5.2f'%z for z in zs))
for x in [-24,-23,-22,-21,-20,-19,-15,-10,-5,0,5,10,14,16,17,18,19,20]:
    print('%5.1f '%x+' '.join('%5.2f'%h[0][1] if (h:=b.ray_cast((x,2.9,z),(0,-1,0),30))[0] else '  -  ' for z in zs))
