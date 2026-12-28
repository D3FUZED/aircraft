# sheet.py: the places in the picture. The source shows the body from the side, fin and all, so its round top and underside have next to no pixels and half of the picture is empty.
# Here the body is unrolled (as far up in the picture as it is along the skin), and the fin has a place of its own. Picture: 4096 wide.
import math,numpy as np
W=4096; YC,R=-1.045,1.345 # the middle of the round body and half its height, metres of the source
FIT={'crj9':dict(L=((.0279,.5089),(.02799,.89785)),R=((-.02801,.49009),(.02725,.71818))),'crjx':dict(L=((.0259,.50767),(.0259,.88607)),R=((-.02597,.491),(.02556,.70983)))} # source: u from x, v from y
def unroll(y): q=np.clip((np.asarray(y,float)-YC)/R,-1,1); return R*np.arcsin(q)+np.sign(q)*np.maximum(np.abs(np.asarray(y,float)-YC)-R,0)
def roll(s): s=np.asarray(s,float); e=R*math.pi/2; return YC+np.where(np.abs(s)<e,R*np.sin(np.clip(s,-e,e)/R),np.sign(s)*(R+np.abs(s)-e))
class Sheet:
    def __init__(o,t):
        o.t=t; o.f=FIT[t]; o.k=abs(o.f['L'][0][0])*W; o.low=int(.6345*W); o.S0,o.S1=-2.72,2.32; o.h=int((o.S1-o.S0)*o.k); o.F0,o.F1=-.45,3.36; o.hf=int((o.F1-o.F0)*o.k); o.H=o.low+2*o.h+o.hf; o.H+=-o.H%16
        o.base=dict(L=o.low,R=o.low+o.h,F=o.low+2*o.h) # from the foot of the picture, in pixels
    def body(o,P): # x back, y up, z left of the source
        d='L' if P[:,2].mean()>0 else 'R'; a,b=o.f[d][0]; return np.stack([a*P[:,0]+b,(o.base[d]+(unroll(P[:,1])-o.S0)*o.k)/o.H],1)
    def fin(o,P): d='L' if P[:,2].mean()>0 else 'R'; a,b=o.f[d][0]; return np.stack([a*P[:,0]+b,(o.base['F']+(P[:,1]-o.F0)*o.k)/o.H],1)
    def rest(o,U): return np.stack([U[:,0],U[:,1]*W/o.H],1)
    def off(o,P,U): d='L' if P[:,2].mean()>0 else 'R'; (a,b),(c,e)=o.f[d]; return max(np.abs(a*P[:,0]+b-U[:,0]).max(),np.abs(c*P[:,1]+e-U[:,1]).max())
