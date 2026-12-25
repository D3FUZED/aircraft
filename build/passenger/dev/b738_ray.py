import sys,numpy as np,bpy
from mathutils.bvhtree import BVHTree
d=sys.argv[1]; P=np.fromfile(d+'/body.P','<f4').reshape(-1,3); I=np.fromfile(d+'/body.I','<u4').reshape(-1,3); T=np.fromfile(d+'/body.T','u1'); U=np.fromfile(d+'/body.U','<f4').reshape(-1,2)
b=BVHTree.FromPolygons([tuple(map(float,p)) for p in P],[tuple(map(int,i)) for i in I]); n0=P[:,2].min()
xs=[.2,.4,.6,.8,1,1.2,1.4,1.6,1.7,1.8,1.9,2,2.2,2.4,2.6,2.8,3,3.1,3.2]; zs=[19.2,19.4,19.55,19.7,19.9,20.1,20.3,20.42,20.6,20.8,21]
for nm,o,v in (('from below',0,(0,1,0)),('from above',12,(0,-1,0))):
    print(nm); print('z\\x  '+' '.join('%5.1f'%x for x in xs))
    for z in zs: print('%5.2f'%z,' '.join('%5.2f'%h[0][1] if (h:=b.ray_cast((x,o,z+n0),v,20))[0] else '  .  ' for x in xs))
