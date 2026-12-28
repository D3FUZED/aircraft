# usage: bayseen.py <type>   which faces of the dark wheel wells can be seen from above, where the skin should hide them
import sys,re,numpy as np,bpy
H='/work/w4/'; sys.path.insert(0,H)
from acn import parse
from mathutils import Vector; from mathutils.bvhtree import BVHTree
O=parse(H+'xml/%s.ac'%sys.argv[1])[0]; print([(o['name'],len(o['S'])) for o in O])
VV=[];FF=[];IN=[]
for o in O:
    if re.match('gear|wheel|CabinPane',o['name']): continue
    b=len(VV); VV+=[tuple(v) for v in o['V']]
    for f in o['S']:
        q=[b+x[0] for x in f[2]]
        for i in range(1,len(q)-1): FF.append((q[0],q[i],q[i+1])); IN.append(o['name'])
B=BVHTree.FromPolygons(VV,FF)
for i,(f,n) in enumerate(zip(FF,IN)):
    if n!='mainbay': continue
    P=np.array([VV[j] for j in f]); area=np.linalg.norm(np.cross(P[1]-P[0],P[2]-P[0]))/2; seen=0; hits=[]
    for w in ((.33,.33,.34),(.6,.2,.2),(.2,.6,.2),(.2,.2,.6),(.8,.1,.1),(.1,.8,.1),(.1,.1,.8)):
        p=(np.array(w)[:,None]*P).sum(0)
        for d in ((0,1,0),(.5,.8,1),(.5,.8,-1),(-.5,.8,1),(-.5,.8,-1),(.9,.5,1),(.9,.5,-1),(0,.3,1),(0,.3,-1)):
            v=Vector(d).normalized(); h=B.ray_cast(Vector(p)+v*.004,v)
            if h[0] is None: seen+=1; hits.append(d)
    if seen: print('seen',seen,round(area,4),P.round(3).tolist(),set(hits))
