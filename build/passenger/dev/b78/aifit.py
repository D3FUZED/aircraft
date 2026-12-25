import sys,os; W='/work/w4/'; sys.path.insert(0,W)
import numpy as np
from acn import parse
from PIL import Image
A='/work/originals/flightgear/fgdata/AI/Aircraft/787/'
def tris(f,names=None):
    O,_=parse(f); T=[];U=[];N=[]
    for o in O:
        if names and o['name'] not in names: continue
        for fl,mt,s in o['S']:
            if len(s)<3 or fl&15: continue
            for j in range(1,len(s)-1):
                t=(s[0],s[j],s[j+1]); T.append([o['V'][q[0]] for q in t]); U.append([(q[1],q[2]) for q in t]); N.append(o['name'])
    return np.array(T,float),np.array(U,float),np.array(N)
if __name__=='__main__':
  for t in('789','788'):
    P,U,_=tris(A+f'Models/{t}.ac',[t]); n=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]); n/=np.linalg.norm(n,axis=1)[:,None]+1e-12
    for sd in(1,-1):
        for nm,m in(('body',(np.abs(P[:,:,2]).max(1)<3)&(n[:,2]*sd>.5)&(P[:,:,1].max(1)<9)&(P[:,:,2].mean(1)*sd>1)),('fin',(np.abs(P[:,:,2]).max(1)<.6)&(n[:,2]*sd>.5)&(P[:,:,1].min(1)>7.8))):
            p,u=P[m].reshape(-1,3),U[m].reshape(-1,2); M=np.c_[p[:,0],p[:,1],np.ones(len(p))]; c,r,_,_=np.linalg.lstsq(M,u,rcond=None); e=np.abs(M@c-u).max(0); print(t,'left' if sd>0 else 'right',nm,m.sum(),'u=',c[:,0].round(6),'v=',c[:,1].round(6),'maxerr px',(e*1024).round(2),'x',p[:,0].min().round(2),p[:,0].max().round(2),'y',p[:,1].min().round(2),p[:,1].max().round(2))
