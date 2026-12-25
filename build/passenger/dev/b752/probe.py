import sys; sys.path.insert(0,'/work/w4/dev/b752')
import bpy, numpy as np
from mathutils.bvhtree import BVHTree
from uvfit import load
B='/work/originals/fgmembers/757-200/Models/'
for f in ('winglets.ac','757-200RB211engines.ac','757-200PWengines.ac'):
    print('##',f)
    for o in load(B+f):
        V=np.array([(v[0],-v[2],v[1]) for v in o['V']]); print(o['name'],o['tex'],len(o['S']),V.min(0).round(2),V.max(0).round(2))
O={o['name']:o for o in load(B+'757-200.ac')}
def tree(o): return BVHTree.FromPolygons([(v[0],-v[2],v[1]) for v in o['V']],[[q[0] for q in s[2]] for s in o['S']])
F=tree(O['Fuselage']); W=tree(O['Windows'])
print('window row hits, fuselage / panes')
for x in np.arange(6,9,.06):
    a=F.ray_cast((x,5,1.5),(0,-1,0),9)[0]; b=W.ray_cast((x,5,1.5),(0,-1,0),9)[0]; print('%.2f'%x,None if a is None else round(a[1],3),None if b is None else round(b[1],3),end=' | ')
print()
for y in (0,): 
    for x in np.arange(-.4,46,1.5): a=F.ray_cast((x,0.03,9),(0,0,-1),20)[0]; b=F.ray_cast((x,0.03,-5),(0,0,1),20)[0]; s=F.ray_cast((x,5,1.2),(0,-1,0),9)[0]; print('%.1f'%x,[None if q is None else round(v,2) for q,v in ((a,a and a[2]),(b,b and b[2]),(s,s and s[1]))],end=' ')
