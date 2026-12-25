import sys,os,math; sys.path.insert(0,os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from acn import parse
import numpy as np
O,_=parse('/work/originals/omega13a/737-next-generation/Models/'+sys.argv[1]); o=[o for o in O if o['name']=='fuselage'][0]; V=np.array(o['V'])
w=V[(np.abs(V[:,1]-1.07)<.3)&(V[:,2]>1.3)]; xs=np.unique(w[:,0].round(3)); print('window stations left',xs[:].tolist())
A=np.unique(V[:,0].round(3)); print('all stations',len(A))
def loop(x):
    A=set()
    for fl,mt,s in o['S']:
        q=[o['V'][k[0]] for k in s]
        for i in range(len(q)):
            a,b=q[i],q[(i+1)%len(q)]
            if (a[0]-x)*(b[0]-x)<0: t=(x-a[0])/(b[0]-a[0]); y=a[1]+(b[1]-a[1])*t; z=a[2]+(b[2]-a[2])*t; A.add((round(math.degrees(math.atan2(z,y-.58)),1),round(math.hypot(y-.58,z),3)))
    return sorted(A)
for x in map(float,sys.argv[2:]): l=loop(x); print(x,len(l),[a for a in l if a[0]>=0])
