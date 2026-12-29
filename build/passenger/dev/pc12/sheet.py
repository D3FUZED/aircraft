# sheet.py: the places in the two pictures of the PC-12 (used by prep.py, paint.py and lamps.py). Axes: x back, y up, z left, metres of the source.
# pc12.png holds the body and the fin: left body, right body, then fin left and fin right. The body is unrolled round its middle line, the fin is seen from the side. No side is mirrored.
# pc12w.png holds wings and tailplane from above and from below, and the small parts.
import numpy as np
K,W,H=280,4096,2384            # pixels a metre, size of the first picture
KW,WW,HW=250,4096,2584         # the same for the second one
R=.9                           # the round body as wide as this
X0,X1=-5.62,9.0085
YC=((-6,.42),(-4,.36),(-3,.38),(-1.5,.60),(3,.62),(5,.90),(6,.90),(7.3,1.0)) # height of the middle line along the body
yc=lambda x:np.interp(x,[a for a,_ in YC],[b for _,b in YC])
ROW=dict(L=.05+1.4138,R=2.96+1.4138) # up from the foot of the picture, metres, to the middle line
FIN=5.86; FY=.42; FX=dict(L=(.08,3.0),R=(7.35,9.0))
def body(P): # points (n,3), all of one side
    P=np.asarray(P,float); L=P[:,2].mean()>=0; th=np.arctan2(P[:,1]-yc(P[:,0]),np.abs(P[:,2])); u=(P[:,0]-X0) if L else (X1-P[:,0]); return np.stack([u*K/W,(ROW['L' if L else 'R']+th*R)*K/H],1)
def fin(P,left):
    P=np.asarray(P,float); a,x=FX['L' if left else 'R']; u=a+(P[:,0]-x if left else x-P[:,0]); return np.stack([u*K/W,(FIN+P[:,1]-FY)*K/H],1)
# second picture: rows from the foot, metres
ROWS=dict(top=.06,under=2.92,tailtop=5.78,tailunder=5.78,strake=7.32,cover=7.96,metal=8.88)
def wing(P,top): P=np.asarray(P,float); return np.stack([(8.19-P[:,2] if top else 8.19+P[:,2])*KW/WW,(ROWS['top' if top else 'under']+1.62-P[:,0])*KW/HW],1)
def tail(P,top): P=np.asarray(P,float); return np.stack([(2.72-P[:,2] if top else 8.2+P[:,2])*KW/WW,(ROWS['tailtop']+8.55-P[:,0])*KW/HW],1)
def strake(P,left,outer): P=np.asarray(P,float); a={(1,1):.08,(1,0):2.75,(0,1):5.42,(0,0):8.09}[int(left),int(outer)]; return np.stack([(a+P[:,0]-3.8)*KW/WW,(ROWS['strake']+P[:,1]+.02)*KW/HW],1)
C0=(.28,.11,.06) # where the covers of the flap arms begin
def cover(P,k,left): P=np.asarray(P,float); return np.stack([(.01+(k*2+(0 if left else 1))*1.364+P[:,0]-C0[k%3])*KW/WW,(ROWS['cover']+P[:,1]+.5)*KW/HW],1)
MSPIN=(.74,.72); MPIPE=(1.60,2.45); MLIP=(3.30,.08) # polished metal: the middle of the spinner's round patch, the two exhausts (right, left), the lip of the inlet
GLASS=(11.75,2.85) # the panes of the cockpit, unrolled round the body like in the first picture: their left end, and the x of the source at their foot
def glass(P): P=np.asarray(P,float); th=np.arctan2(P[:,1]-yc(P[:,0]),P[:,2]); return metal(np.stack([GLASS[0]+th*R,.08+P[:,0]+GLASS[1]],1))
MCAP=(6.55,.72) # the middle of the round patch of the radar's black cap
WL=(-.319,.271,1.061,2.041); WR=(-.579,.281,1.061,1.811,2.561) # the cabin windows left and right (the maker's plan and photos from the side), and their patches of skin, .33 x .42 m, which have a finer place in the second picture. The last one on the left is in the cargo door
PANES=[(c,1) for c in WL]+[(c,-1) for c in WR]; PHW,PHH,PCY=.165,.210,.955
def pane(P,k): P=np.asarray(P,float); return metal(np.stack([7.30+.40*k+.19+(P[:,0]-PANES[k][0])*PANES[k][1],P[:,1]-PCY+.31],1))
def metal(Q): Q=np.asarray(Q,float); return np.stack([Q[:,0]*KW/WW,(ROWS['metal']+Q[:,1])*KW/HW],1)
AWAY=dict(rudd=np.array([.07,-.04,0]),elev=np.array([.07,-.04,0]),aile=np.array([.14,0,0])) # rudder, elevators and ailerons lie this much further back in the pictures than on the aircraft. Their round front edge is hidden in the fin and the wing (the aileron's by 12 cm), and would otherwise share its place with the skin over it
SHIFT=.05 # the finished aircraft is this much shorter between the spinner and the cockpit than the source (see prep.py)
warp=lambda x:x-SHIFT*np.clip((np.asarray(x,float)+4.75)/1.45,0,1)
def unwarp(x): x=np.asarray(x,float); return np.where(x>=-3.35,x+SHIFT,np.where(x>-4.75,(x+SHIFT*4.75/1.45)/(1-SHIFT/1.45),x)) # from a place on the finished aircraft to the numbers of these scripts
