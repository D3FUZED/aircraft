import sys; sys.path.insert(0,'/work/w4/dev/b77w')
from lib import *
v=sys.argv[1]; O,_=parse(f'/work/originals/franck-vmd/boeing-777-flightgear/777-VMD/Models/Liveries-{"300ER/777-300" if v=="300" else "200ER/777-200"}.ac'); by={o['name']:o for o in O}
for n in sys.argv[2:]:
    o=by[n]; G=groups(o,True); print('==',n,o['tex'],len(o['S']),'uv islands',len(G))
    for c in G[:26]:
        a,b,u,w=box(o,c); print('%5d  x %6.2f %6.2f  y %5.2f %5.2f  z %5.2f %5.2f  uv %.3f-%.3f  %.3f-%.3f  px/m %.0f'%(len(c),a[0],b[0],a[1],b[1],a[2],b[2],u[0],w[0],u[1],w[1],(w[0]-u[0])*4096/max(.01,b[0]-a[0])))
