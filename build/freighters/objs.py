# objs.py <file.ac> [name regex]: the objects in a model. Boxes in FlightGear metres of that file: x back, y right, z up.
import sys,re,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from acn import parse
import numpy as np
p=sys.argv[1]; p=p if p.startswith('/') else '/work/originals/'+p; O,_=parse(p); rx=re.compile(sys.argv[2] if len(sys.argv)>2 else '.')
print(len(O),'objects',sum(len(o['S']) for o in O),'faces'); 
for o in O:
    if not o['V'] or not rx.search(o['name']): continue
    V=np.array([(v[0],-v[2],v[1]) for v in o['V']]); a,b=V.min(0),V.max(0); par='/'.join(x for x in o['path'] if x!=o['name'])[-40:]
    print(f"{o['name'][:34]:34} {o['tex'].split('/')[-1][:22]:22} {len(o['S']):6}  x {a[0]:7.2f} {b[0]:7.2f}  y {a[1]:7.2f} {b[1]:7.2f}  z {a[2]:6.2f} {b[2]:6.2f}  {par}")
