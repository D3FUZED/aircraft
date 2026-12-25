# half width of the skin and roof/keel heights at stations (metres from the nose, metres above the ground) of the ATR source body
import sys; W4='/work/w4'; sys.path.insert(0,W4)
import numpy as np, bpy; from acn import parse; from mathutils.bvhtree import BVHTree
objs,m=parse('/work/originals/dogsaysmoo/atr-72-500/Models/ATR-72-500.ac'); V=[];F=[]
for o in objs:
    if o['name'] in('Fuselage','NoWindows','CargoDoor','LeftPAXDoor','RightPAXDoor'):
        b=len(V); V+=[(-v[2],v[1]+3.86,v[0]+13.58) for v in o['V']]
        for fl,mt,s in o['S']:
            for k in range(1,len(s)-1): F.append((b+s[0][0],b+s[k][0],b+s[k+1][0]))
B=BVHTree.FromPolygons(V,F); ys=[1.0,1.1,1.2,1.3,1.5,1.75,2.0,2.3,2.6,2.8,2.9,3.0,3.1,3.2,3.3]
print('z     '+' '.join('%5.2f'%y for y in ys)+'  keel roof')
for z in [2.4,2.6,2.8,3.0,3.2,3.41,3.8,4.5,5.5,6.35,7,8,10,12,14,16,17,18,18.5,19,19.3,19.6,20,20.3,20.6,21,21.5,22,22.5,23]:
    r=[]
    for y in ys:
        q=[]
        for s in(1,-1): h=B.ray_cast((s*5,y,z),(-s,0,0),5)[0]; q.append(abs(h[0]) if h else 0)
        r.append(min(q))
    a=B.ray_cast((.01,-1,z),(0,1,0),9)[0]; c=B.ray_cast((.01,9,z),(0,-1,0),9)[0]; print('%5.2f '%z+' '.join('%5.2f'%x for x in r),' %.2f %.2f'%(a[1] if a else 0,c[1] if c else 0))
