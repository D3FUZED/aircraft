# where do the parts of the 787 sit in the picture, and is the mapping planar?
import sys; sys.path.insert(0,'/work/w4/dev/b78'); import numpy as np
from aifit import tris
R='/work/originals/iskenderwang/787-family/Models/'
P,U,N=tris(R+'787-9.ac'); n=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]); n/=np.linalg.norm(n,axis=1)[:,None]+1e-12
for o in ['fuselage','bodyfairing','fin','rudder','fwdcargodoor','aftcargodoor','bulkcargodoor','lhgearibdoor','rhgearibdoor','lhfnosedoor','rhfnosedoor','lhnosedoor','rhnosedoor','gearbay','lhibdoor','lhfdoor','lhobdoor','cac','antennae','wifiantenna','lhibflap']:
    m=N==o; u=U[m]; c=u.mean(1); 
    # group by location in rows of the picture
    for nm,a,b in (('R side',.925,1),('crown',.855,.925),('L side',.78,.855),('belly',.68,.78),('fins',.5,.68),('low',0,.5)):
        k=(c[:,1]>a)&(c[:,1]<=b)
        if k.any(): 
            q=u[k].reshape(-1,2); p=P[m][k].reshape(-1,3); M=np.c_[p,np.ones(len(p))]; f,_,_,_=np.linalg.lstsq(M,q,rcond=None); e=np.abs(M@f-q).max(0)*8192
            print(f"{o:14}{nm:7}{k.sum():5} box",q.min(0).round(3),q.max(0).round(3),'normal',n[m][k].mean(0).round(2),'px/m u',(f[:3,0]*8192).round(1),'v',(f[:3,1]*8192).round(1),'err',e.round(1))
