import sys,os; sys.path.insert(0,os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from acn import parse
import numpy as np
Y='/work/originals/yv3399/737-800yv/Models/'
o_,m=parse(Y+'737-800.ac')
for nm in ('doorLF','cargodoorF'):
    o=[o for o in o_ if o['name']==nm][0]; V=np.array([(v[0],-v[2],v[1]) for v in o['V']]); print(nm,V.min(0),V.max(0),len(V))
    fl={}
    A=[]
    for f,mt,s in o['S']:
        p=V[[q[0] for q in s]]; n=np.cross(p[1]-p[0],p[2]-p[0]); a=np.linalg.norm(n)/2; n=n/max(1e-9,np.linalg.norm(n)); u=np.array([q[1:] for q in s]); A.append((a,hex(f),len(s),n.round(2),p.min(0).round(2),p.max(0).round(2),u.min(0).round(3),u.max(0).round(3)))
    A.sort(key=lambda t:-t[0])
    for t in A[:30]: print(*t)
