import sys; sys.path.insert(0,'/work/w4/dev/b78'); import numpy as np
from aifit import tris,A
R='/work/originals/iskenderwang/787-family/Models/'
def edges(P,hs): # x range of the fin at each height
    P=P[(np.abs(P[:,:,2]).max(1)<.75)]; r=[]
    for h in hs:
        xs=[]
        for a,b in((0,1),(1,2),(2,0)):
            p,q=P[:,a],P[:,b]; m=(p[:,1]-h)*(q[:,1]-h)<0; t=(h-p[m,1])/(q[m,1]-p[m,1]); xs.append(p[m,0]+t*(q[m,0]-p[m,0]))
        xs=np.concatenate(xs); r.append((xs.min(),xs.max()) if len(xs) else (np.nan,np.nan))
    return np.array(r)
if __name__=='__main__':
    hs=np.arange(4.6,13.4,.5)
    for t,n in(('789','9'),('788','8')):
        P,_,N=tris(R+f'787-{n}.ac'); nose=P[N=='fuselage'][:,:,0].min(); m=np.isin(N,['fin','rudder','chrome'])&(P[:,:,0].min(1)>10); e=edges(P[m],hs)-nose
        Q,_,_=tris(A+f'Models/{t}.ac',[t]); q0=Q[:,:,0].min(); f=edges(Q[Q[:,:,0].min(1)>10],hs+3.51)-q0; g=edges(Q[Q[:,:,0].min(1)>10],hs+3.2)-q0
        print(t,'tops',P[m][:,:,1].max(),Q[:,:,1].max(),nose,q0)
        for h,a,b,c in zip(hs,e,f,g): print(round(h,2),a.round(2),b.round(2),c.round(2))
