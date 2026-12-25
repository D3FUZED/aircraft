import sys,json,numpy as np; H='/work/w4'; sys.path.insert(0,H)
from acn import parse
C=json.load(open(f'{H}/cfg/{sys.argv[1]}.json'))
for b in C['bodies']:
    f=b['file']; O,_=parse(H+'/'+f if f.startswith('xml/') else '/work/originals/'+f)
    for o in O:
        V=np.array([(v[0],-v[2],v[1]) for v in o['V']])
        if not len(V): continue
        for fl,mt,q in o['S']:
            p=V[[c[0] for c in q]]; s=np.ptp(p,0)
            if s[1]<.06 and 1.4<abs(p[:,1].mean())<2.0 and s[0]>.6 and .55<s[2]<1.3 and s[0]<1.6: print(f.split('/')[-1],o['name'],'x',p[:,0].min().round(2),p[:,0].max().round(2),'y',p[:,1].mean().round(2),'z',p[:,2].min().round(2),p[:,2].max().round(2),'mat',mt)
