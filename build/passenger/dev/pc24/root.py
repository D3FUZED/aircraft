# root.py: the rounded fairing between wing and body, which the source has not: a ring of curves that leave the wing's skin at the dark seal line and arrive on the body. Used by prep.py and paint.py; not run by itself.
# After photos: under the wing the seal runs from 0.93 m out at the front edge to 1.11 m at the wheel wells, and the belly stays wide up to there; the outer end of the leg's door plate shows this step.
import math,numpy as np
from scipy.interpolate import PchipInterpolator,LinearNDInterpolator
import shape as S, places as T, lines as L
A_=np.array; I=lambda x,a,b:float(np.interp(x,a,b))
ZLOW=lambda x:I(x,[-1.96,-1.84,-1.4,-.8,-.36,.2,.6,.84],[.915,.935,1.00,1.07,1.11,1.11,1.075,1.02]); ZUP=lambda x:I(x,[-1.96,-1.84,-1.4,-.6,.2,.84],[.915,.935,.985,1.04,1.04,1.02])
CL=[.006,.022,.05,.095,.16,.25,.36,.48,.905,.955,.985]; CU=[.985,.95,.88,.79,.70,.60,.48,.36,.25,.16,.095,.05,.022,.006]; GAP=.48 # where the curves start, below and above
def skin(x,t): P,N=S.skin(x,t); return P+N*L.lift(x,T.s_of(x,t))[...,None],N # with the edge of the fairing on it (lines.py)
def _at(c,low): # the place along the wing whose curve starts at this part of the chord
    x=-.5
    for _ in range(30): z=ZLOW(x) if low else ZUP(x); x=float(S.xle(z)+(S.xte(z)-S.xle(z))*c)
    return x
def _col(x,low): # start on the wing, end on the body, and how strongly it leaves and arrives
    z=ZLOW(x) if low else ZUP(x); a,b=float(S.xle(z)),float(S.xte(z)); c=min(1,max(0,(x-a)/(b-a))); q=lambda z_,c_=c:S.wing(c_,z_,low); E=q(z); te=q(z-.02)-E; f=(q(z,min(1,c+.004))-q(z,max(0,c-.004))); n=np.cross(f,te); n/=np.linalg.norm(n); n*=1 if (n[1]<0)==low else -1
    if low: dx=I(x,[-1.96,-1.84,-1.66,-1.3,.5,.73,.80,.84],[-.29,-.23,-.11,0,0,.08,.17,.28]); xb=E[0]+dx; tb=L.belly_t(xb,I(x,[-1.96,-1.84,-1.6,-1.2,.4,.84],[.74,.67,.58,.50,.50,.60])); k=I(x,[-1.96,-1.84,-1.3,.4,.84],[.30,.28,.24,.24,.34]) # k: over how much of its way it goes down from the wing
    else: dx=I(x,[-1.96,-1.84,-1.62,-1.2,.3,.68,.79,.84],[-.30,-.22,-.10,0,0,.08,.18,.28]); xb=E[0]+dx; yb=E[1]+I(x,[-1.96,-1.84,-1.62,-1.2,-.3,.4,.84],[.05,.12,.17,.19,.19,.16,.05]); tb=S.at(xb,yb); k=(1.15,1.15)
    return E,te/np.linalg.norm(te),n,xb,tb,k
def _edge(front): # the two columns at the wing's front and rear edge
    z=.905 if front else 1.02; c=0. if front else 1.; E=S.wing(c,z,True); te=S.wing(c,z-.02,True)-E; xb=E[0]+(-.33 if front else .32); yb=E[1]+(-.03 if front else .01); return E,te/np.linalg.norm(te),A_([-1. if front else 1.,0,0]),xb,S.at(xb,yb),(1.,1.)
def _curve(col,u):
    E,te,n,xb,tb,k=col; B,m=skin(xb,tb); B=B-m*(.028 if np.isscalar(k) else .009); E=E+n*.0015; # its rim goes under the body's skin
    d=B-E; u=np.asarray(u,float)
    fr=float(np.interp(E[0],[-1.62,-1.2],[1,0])) if np.isscalar(k) else 1.
    if fr<1: # under the wing: the belly goes on nearly level, then up to the wing in one bend
        z=E[2]+d[2]*u; h=np.clip((E[2]-z)/k,0,1); h=h*h*(3-2*h); w=E[1]+te[1]/te[2]*(z-E[2]); q=(z-B[2]); sl=-m[2]/m[1]; b=B[1]+sl*q*np.exp(-q/.10*.7)+.035*q; w2=u*u*(3-2*u); Q=np.stack([E[0]+d[0]*w2,w+(b-w)*h,z],-1)
        if fr<=0: return Q,n,m
    if np.isscalar(k): B=B+m*.019; d=B-E; k=(.95,.95) # at the front edge one round bend, as above the wing
    ke,kb=k; tt=d-m*(d@m); tt/=np.linalg.norm(tt); l=np.linalg.norm(d); u=u[:,None]; H=(2*u**3-3*u**2+1)*E+(u**3-2*u**2+u)*l*ke*te+(3*u**2-2*u**3)*B+(u**3-u**2)*l*kb*tt; return (H if fr>=1 else H*fr+Q*(1-fr)),n,m
U0=A_([0,.16,.34,.53,.74,1.]); SEALW=.026 # how wide the black seal is
def us(col): l=float(np.linalg.norm(skin(col[3],col[4])[0]-col[0])); r=U0.copy(); r[1]=SEALW/l; r[2]=.30; return r # its first band is the seal
def ring(): # rows of places: once round the wing's foot. Returns places, directions, and the columns between which the way of the leg is cut
    cols=_cols(); R=[_curve(c,us(c)) for c in cols]; P=A_([r[0] for r in R]); K=len(P)
    a=np.roll(P,-1,0)-np.roll(P,1,0); b=np.gradient(P,axis=1); N=np.cross(a,b); N/=np.maximum(1e-9,np.linalg.norm(N,axis=-1,keepdims=True)); o=P-A_([-.5,-1.52,.4]); N*=np.sign((N*o).sum(-1,keepdims=True)); N[:,0]=[r[1] for r in R]; N[:,-1]=[r[2] for r in R]
    t=np.arctan2(P[...,2],P[...,1]-S.yc(P[...,0])); B,M=skin(P[...,0],t); f=np.hypot(P[...,2],P[...,1]-S.yc(P[...,0]))-np.hypot(B[...,2],B[...,1]-S.yc(B[...,0])); q=(f<.004)&(P[...,0]>-9); q[:,0]=False; q[:,-1]=False; P=np.where(q[...,None],B+M*.004,P); w=np.clip((.03-f)/.03,0,1)[...,None]; w[:,0]=0; N=N*(1-w)+M*w; N/=np.linalg.norm(N,axis=-1,keepdims=True) # never under the body's skin, and lit like it where they meet
    k=1+len(CU)+1+CL.index(GAP); return P,N,k
_F=None
def low(x,z): # height of its underside
    global _F
    if _F is None:
        q=[]
        for x_ in np.linspace(-.62,.72,45): q.append(_curve(_col(float(x_),True),np.linspace(0,1,40))[0])
        q=np.concatenate(q); _F=LinearNDInterpolator(q[:,[0,2]],q[:,1])
    return _F(x,z)
def _cols(): return [_edge(False)]+[_col(_at(c,False),False) for c in CU]+[_edge(True)]+[_col(_at(c,True),True) for c in CL]
def _s(c): E,xb,tb=c[0],c[3],c[4]; return float(T.s_of(E[0],S.at(E[0],E[1]))),float(T.s_of(xb,tb)) # length along the body's skin at both ends of a curve
def ring_uv(P,sd): # in the picture: on the body's side, where the wing's foot hides the skin
    cols=_cols(); q=A_([_s(c) for c in cols]); s=q[:,:1]+(q[:,1:]-q[:,:1])*A_([us(c) for c in cols]); return T.body(P[...,0],s,sd)
_G=None
def low_uv(x,z,sd):
    global _G
    if _G is None: X=np.linspace(-.62,.72,28); _G=X,A_([(*_s(c),c[0][2],float(S.skin(c[3],c[4])[0][2])) for c in(_col(float(v),True) for v in X)])
    e,b,ze,zb=[np.interp(x,_G[0],_G[1][:,i]) for i in range(4)]; u=np.clip((ze-np.asarray(z))/(ze-zb),0,1); return T.body(x,e+(b-e)*u,sd)
