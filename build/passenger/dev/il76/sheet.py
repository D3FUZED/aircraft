# sheet.py: the places in the picture of the Il-76. As dev/rj85/sheet.py, but the body is unrolled round a line that follows its rising tail. Its two sides lie one above the other over the whole width, the fin and the engine covers have places of their own, and the source's picture of wings, tailplane and small parts lies beside them at its own size.
import math,numpy as np
W,PX=4096,87; X0=-23.40 # pixels a metre along the body; X0: metres of the source at the left edge
_X=[-23.3,-22.5,-21,-20,-19,-17,-15,-13,-5,1,4.4,6,8,10,12,14,16,18,20,22.5]
_Y=[-3.6,-3.5,-3.45,-3.35,-3.3,-3.3,-3.34,-3.34,-3.34,-3.42,-3.36,-3.18,-2.94,-2.64,-2.33,-2.02,-1.68,-1.34,-1.1,-.9]
_R=[.25,.68,1.36,1.71,1.96,2.24,2.38,2.4,2.4,2.4,2.39,2.39,2.39,2.33,2.12,1.85,1.5,.96,.5,.3]
yc=lambda x:np.interp(x,_X,_Y); rr=lambda x:np.interp(x,_X,_R)
S0,S1=-4.75,4.25; HB=int((S1-S0)*PX)//8*8; REST=1366
F0,F1=-.75,7.45; FX=11.0; KF=80; H=REST+2*HB
def unroll(x,y): x,y=np.asarray(x,float),np.asarray(y,float); R=rr(x); d=y-yc(x); q=np.clip(d/R,-1,1); return R*np.arcsin(q)+np.sign(q)*np.maximum(np.abs(d)-R,0)
def roll(x,s): x,s=np.asarray(x,float),np.asarray(s,float); R=rr(x); e=R*math.pi/2; return yc(x)+np.where(np.abs(s)<e,R*np.sin(np.clip(s/R,-math.pi/2,math.pi/2)),np.sign(s)*(R+np.abs(s)-e))
BASE=dict(L=REST,R=REST+HB) # from the foot of the picture, in pixels
def body(P): # x back, y up, z left; the left side as one sees it, nose left; the right side with its nose on the right
    l=P[:,2].mean()>0; u=(P[:,0]-X0)*PX/W; return np.stack([u if l else 1-u,(BASE['L' if l else 'R']+(np.clip(unroll(P[:,0],P[:,1]),S0+.02,S1-.02)-S0)*PX)/H],1)
def fin(P): l=P[:,2].mean()>0; u=(P[:,0]-FX)*KF; return np.stack([(2060+u if l else 4090-u)/W,(P[:,1]-F0)*KF/H],1)
def rest(U): return np.stack([U[:,0]*.5,U[:,1]*2048/H],1)
KN=86; NB=int((F1-F0)*KF)+8; GN=3.5 # the covers of the engines: above the fins, four engines beside each other, the outer side of each below its inner side
def nac(i,P,ax,x0): # i: engine from the left tip to the right one, ax: a point on its axis, x0: its front
    out=1 if i<2 else -1; c=P.mean(0); side=out if (c[2]-ax[2])*out>=0 else -out; a=np.arctan2(P[:,1]-ax[1],np.abs(P[:,2]-ax[2])*np.sign((P[:,2]-ax[2])*side+1e-9)); a=np.clip(a,-1.75,1.75); r=.98; x=P[:,0]-x0; w=5.85*KN
    u=2052+i*w+(x if side>0 else 5.7-x)*KN+4; v=NB+(0 if side==out else GN*KN+6)+(a*r+GN/2)*KN; return np.stack([u/W,v/H],1)
if __name__=='__main__': print(W,H,'body',HB,'engines end at',NB+2*GN*KN+6,'of',REST)
