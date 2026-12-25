# half width of the 767 skin (fuselage only) at heights above the ground, along the length
import sys; W4='/work/w4'; sys.path.insert(0,W4)
import numpy as np, bpy
from mathutils.bvhtree import BVHTree
src=open(W4+'/dev/b763/prep.py').read(); exec(src[:src.index('# ---- outlines')])
T=tree({FUS}); Y=[2.3,2.4,2.45,2.5,2.6,2.8,3.0,3.2,3.6,3.9,4.1,4.22,4.5,4.8,5.2,5.6,6.0,6.3,6.6,6.75,6.9]
print('   z  '+' '.join('%5.2f'%y for y in Y)+'  keel crown')
for z in [5,5.7,6.3,7,7.5,8,9,10,12,14,18,19,20,24,28,30,34,36,37,38,39,40,41,42,43,44,45,46,47]:
    r=[]
    for y in Y:
        h=[T.ray_cast((z-26.91,s*6,y-.05),(0,-s,0),9)[0] for s in (1,-1)]; r.append(min(abs(q[1]) if q else 0 for q in h))
    k=T.ray_cast((z-26.91,0.01,-3),(0,0,1),20)[0]; c=T.ray_cast((z-26.91,0.01,7.3),(0,0,-1),20)[0]
    print('%5.1f '%z+' '.join('%5.2f'%q for q in r)+'  %.2f %.2f'%(k[2]+.05 if k else 0,c[2]+.05 if c else 0))
