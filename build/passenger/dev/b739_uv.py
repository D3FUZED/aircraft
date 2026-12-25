import sys,os; sys.path.insert(0,os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from acn import parse
import numpy as np
Y='/work/originals/yv3399/737-800yv/Models/';O='/work/originals/omega13a/737-next-generation/Models/'
def bx(o):
    V=np.array(o['V']); u=np.array([(q[1],q[2]) for s in o['S'] for q in s[2]]); return 'xyz %s uv %.3f..%.3f %.3f..%.3f'%(' '.join('%.2f..%.2f'%(a,b) for a,b in zip(V.min(0),V.max(0))),u[:,0].min(),u[:,0].max(),u[:,1].min(),u[:,1].max())
for f in ('LWing.ac','RWing.ac','VertStab.ac','winglet2.ac','nosegear.ac','HorzStab.ac'):
    for D in (Y,O):
        o_,_=parse(D+f)
        for o in o_:
            if '737-' in o['tex']: print(f,D.split('/')[3],o['name'],len(o['S']),bx(o))
for D,f in ((Y,'737-800'),(O,'737-800'),(O,'737-700'),(O,'737-900')):
    o_,m=parse(D+f+'.ac')
    for o in o_:
        if o['V'] and o['S'] and ('737-' in o['tex'] or 'indow' in o['name']):
            print(f,D.split('/')[3],o['name'],o['tex'].split('/')[-1],len(o['S']),bx(o),[round(x,2) for x in m[o['S'][0][1]][0]],m[o['S'][0][1]][1])
