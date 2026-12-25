import sys; sys.path[:0]=['dev/a32x','.']
import numpy as np, mkbody; import runpy
_,F=mkbody.scan(mkbody.SRC+'A320-216.ac')
D=[f for f in F if f['o']=='Cargo2']; 
print('door faces near corner'); 
for f in D:
    p=np.array(f['p'])
    if p[:,0].min()<3.2 and p[:,2].min()<-1.2: print([tuple(q.round(3)) for q in p])
print('body faces')
for f in F:
    if f['o']=='Fuselage':
        p=np.array(f['p'])
        if p[:,1].min()>.7 and p[:,0].max()>2.75 and p[:,0].min()<3.3 and p[:,2].min()<-1.2 and p[:,2].max()>-2.1: print([tuple(q.round(3)) for q in p])
