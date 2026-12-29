# sheet.py: the places in the picture. The body is unrolled (as far up as it is along the skin), its two sides one above the other over the whole width, the fin has a place of its own, and the source's picture of wings, engines and small parts lies beside it at its own size.
import math,numpy as np
W,PX=4096,144; X0=-13.31 # pixels a metre along the body; X0: metres of the finished model at the left edge
YC,R=-1.885,1.80; S0,S1=-3.0,3.05; HB=int((S1-S0)*PX)//8*8; REST=1200 # rows of the source's picture (2048 wide) that are kept, from its foot
F0,F1=-1.0,4.42; FX=5.9; HF=REST; H=REST+2*HB; KF=min(HF/(F1-F0),2048/2/(15.1-FX-.0)) # the fin: both sides beside each other, right of the small parts
def unroll(y): y=np.asarray(y,float); q=np.clip((y-YC)/R,-1,1); return R*np.arcsin(q)+np.sign(q)*np.maximum(np.abs(y-YC)-R,0)
def roll(s): s=np.asarray(s,float); e=R*math.pi/2; return YC+np.where(np.abs(s)<e,R*np.sin(np.clip(s,-e,e)/R),np.sign(s)*(R+np.abs(s)-e))
BASE=dict(L=REST,R=REST+HB) # from the foot of the picture, in pixels
def body(P): # x back, y up, z left; the left side as one sees it, nose left; the right side with its nose on the right
    l=P[:,2].mean()>0; u=(P[:,0]-X0)*PX/W; return np.stack([u if l else 1-u,(BASE['L' if l else 'R']+(unroll(P[:,1])-S0)*PX)/H],1)
def fin(P): l=P[:,2].mean()>0; u=(P[:,0]-FX)*KF; return np.stack([(2048+u if l else 4096-u)/W,(P[:,1]-F0)*KF/H],1)
def rest(U): return np.stack([U[:,0]*.5,U[:,1]*2048/H],1)
KN=118; NB=int((F1-F0)*KF)+6 # the covers of the engines: above the fins, 118 pixels a metre, four engines beside each other, the outer side of each below its inner side
def nac(i,P,ax,x0): # i: engine from the left tip to the right one, ax: a point on its axis, x0: its front
    out=1 if i<2 else -1; c=P.mean(0); side=out if (c[2]-ax[2])*out>=0 else -out; a=np.arctan2(P[:,1]-ax[1],np.abs(P[:,2]-ax[2])*np.sign((P[:,2]-ax[2])*side+1e-9)); a=np.clip(a,-1.75,1.75); r=.76; x=P[:,0]-x0; w=2.62*KN
    u=2048+(i+.02)*w+(x if side>0 else 2.5-x)*KN+4; v=NB+(0 if side==out else 2.52*KN+6)+(a*r+1.26)*KN; return np.stack([u/W,v/H],1)
