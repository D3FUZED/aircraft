import sys; sys.path.insert(0,'/work/w4/dev/b77w')
from lib import *
v=sys.argv[1]; bx=[float(a) for a in sys.argv[2:8]]; O,_=parse(f'/work/originals/franck-vmd/boeing-777-flightgear/777-VMD/Models/Liveries-{"300ER/777-300" if v=="300" else "200ER/777-200"}.ac')
for o in O:
    for c in groups(o):
        a,b,u,w=box(o,c)
        if a[0]>=bx[0] and b[0]<=bx[1] and a[1]>=bx[2] and b[1]<=bx[3] and a[2]>=bx[4] and b[2]<=bx[5]: print(f"{o['name'][:26]:26} {o['tex'][-14:]:14} {len(c):5}  x {a[0]:6.2f} {b[0]:6.2f}  y {a[1]:5.2f} {b[1]:5.2f}  z {a[2]:5.2f} {b[2]:5.2f}")
