import sys; sys.path.insert(0,'/work/w4')
from acn import parse
import numpy as np
F='/work/originals/legoboyvdlp/a320-family/Models/Fuselage/res/'
for f in ('A320-216.ac','CFM56.ac','CFMLEAP1A.ac'):
    O,_=parse(F+f)
    for o in O:
        if o['tex'].split('/')[-1]!='Fuse-Main.png': continue
        a=b=0; bad=[]
        for fl,mt,s in o['S']:
            U=np.array([[q[1],q[2],o['V'][q[0]][0]] for q in s])
            if U[:,1].min()<.56: continue
            e=np.abs(U[:,0]-(.4993+.02628*U[:,2])).max()
            if e<.004: a+=1
            else: b+=1; bad.append((U[:,0].min(),U[:,0].max(),1-U[:,1].max(),1-U[:,1].min()))
        if a or b: bad=np.array(bad); print(f[:6],o['name'],'strip',a,'other in rows',b,'' if not len(bad) else 'px box %s'%[int(1900*v) for v in (bad[:,0].min(),bad[:,2].min(),bad[:,1].max(),bad[:,3].max())])
O,_=parse(F+'A320-216.ac'); o=[o for o in O if o['name']=='Fuselage'][0]; X=sorted({round(v[0],2) for v in o['V'] if -10.5<v[0]<-5.5 or .5<v[0]<3.5}); print(X)
X=np.array([(v[0],-v[2],v[1]) for v in o['V']]); 
for lo,hi in ((-9.7,-8.2),(2.5,3.2)):
    q=X[(X[:,0]>lo)&(X[:,0]<hi)&(X[:,1]>=0)]; print(q[np.argsort(q[:,0])].round(2).tolist())
