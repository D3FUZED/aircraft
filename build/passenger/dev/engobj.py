import sys,json,numpy as np; H='/work/w4'; sys.path.insert(0,H)
from acn import parse
C=json.load(open(f'{H}/cfg/b77w.json'))
for b in C['bodies']:
    f=b['file']; O,_=parse(f if f.startswith('/') else H+'/'+f if f.startswith(('xml/','dev/')) else '/work/originals/'+f); print(f,len(O),b.get('skip'))
    for o in O:
        V=np.array([(v[0],-v[2],v[1]) for v in o['V']]) if len(o['V']) else np.zeros((0,3))
        if not len(V): continue
        q=V[V[:,1]>0] if len(V[V[:,1]>0]) else V; a,b_=q.min(0),q.max(0)
        if 7<a[1] and b_[1]<13 and b_[2]<1.5: print('  ',o['name'],o.get('tex','').split('/')[-1],len(o['S']),'x',a[0].round(2),b_[0].round(2),'y',a[1].round(2),b_[1].round(2),'z',a[2].round(2),b_[2].round(2))
