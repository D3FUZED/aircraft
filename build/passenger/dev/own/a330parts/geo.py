# geo.py: the A330's shape as our game models hold it (full/a332 and full/a333: tri.npz, layout.json; only corner positions and picture coordinates are read, no picture). Draws every triangle into its picture sheet, so that each sheet point knows its part and its place on the aircraft. Both types share their sheets, so the -300's parts are moved to where the -200 has them.
import os,json,math,numpy as np
H=os.path.realpath(os.path.dirname(os.path.abspath(__file__))+'/../../..')
def read(t):
    D=np.load(f'{H}/full/{t}/tri.npz'); L=json.load(open(f'{H}/full/{t}/layout.json')); return D['P'].astype('f8'),D['S'].astype('f8'),D['O'].astype(str),np.array([str(s['tex']) for s in L['isl']])[D['I']]
P,S,O,TEX=read('a332'); _p,_s,_o,_t=read('a333'); _p=_p.copy(); lo=lambda p,o,n:p[o==n].reshape(-1,3).min(0); _wing=lo(P,O,'wing.in1')-lo(_p,_o,'wing.in1')
for n in sorted(set(_o)): _p[_o==n]+=(lo(P,O,n)-lo(_p,_o,n))*[0,1,1] if n in O and n not in('cylinder','FairingPylons','antennae','flap.outer1','aileron.outer1') else _wing
_p[(_o=='cylinder')&(_t=='windshield_pane.png')]+=lo(P,O,'windshield')-lo(read('a333')[0],_o,'windshield')-_wing
OLD=len(P); P=np.concatenate([P,_p]); S=np.concatenate([S,_s]); O=np.concatenate([O,_o]); TEX=np.concatenate([TEX,_t]) # metres: x right, y up from the ground, z back from the middle of the -200
NAMES=sorted(set(O)); ID={n:i+1 for i,n in enumerate(NAMES)}
def raster(sel,W,Hh,keep=None): # -> place, normal, part number (0 = nothing) of every point; the first triangle that covers a point keeps it
    X=np.zeros((Hh,W,3),'f4'); N=np.zeros((Hh,W,3),'f4'); I=np.zeros((Hh,W),'u2'); T=np.full((Hh,W),-1,'i4')
    for k in sel:
        p,u=P[k],S[k]; q=np.stack([u[:,0]*W-.5,(1-u[:,1])*Hh-.5],1); lo=np.floor(q.min(0)-1).astype(int).clip(0); hi=np.minimum(np.ceil(q.max(0)+1).astype(int),[W-1,Hh-1]); d=(q[1,1]-q[2,1])*(q[0,0]-q[2,0])+(q[2,0]-q[1,0])*(q[0,1]-q[2,1])
        if abs(d)<1e-6 or (hi<lo).any(): continue
        A,B=np.meshgrid(np.arange(lo[0],hi[0]+1),np.arange(lo[1],hi[1]+1)); a=((q[1,1]-q[2,1])*(A-q[2,0])+(q[2,0]-q[1,0])*(B-q[2,1]))/d; b=((q[2,1]-q[0,1])*(A-q[2,0])+(q[0,0]-q[2,0])*(B-q[2,1]))/d; c=1-a-b; e=.7/max(1,math.sqrt(abs(d))); m=(a>=-e)&(b>=-e)&(c>=-e); ys,xs=B[m],A[m]; f=I[ys,xs]==0; ys,xs=ys[f],xs[f]
        n=np.cross(p[1]-p[0],p[2]-p[0]); n=n/max(1e-9,np.linalg.norm(n)); X[ys,xs]=(a[m][f][:,None]*p[0]+b[m][f][:,None]*p[1]+c[m][f][:,None]*p[2]); N[ys,xs]=n; I[ys,xs]=ID[O[k]]; T[ys,xs]=k
    return X,N,I,T
def ids(*names): return [ID[n] for n in NAMES if any(n==q or (q.endswith('*') and n.startswith(q[:-1])) for q in names)]
