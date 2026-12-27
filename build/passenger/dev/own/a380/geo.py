# geo.py: the A380's shape as our game model holds it (full/a388/tri.npz, layout.json; shape: a380-omega, only corner positions and picture coordinates are read, no picture). Draws every triangle into its picture sheet, so that each sheet point knows its part and its place on the aircraft.
import os,sys,json,math,numpy as np
H=os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))); D=np.load(H+'/full/a388/tri.npz'); L=json.load(open(H+'/full/a388/layout.json')); TEX=np.array([str(s['tex']) for s in L['isl']])[D['I']]; O=D['O']; NOSE=36.345
P=D['P'].astype('f8').copy(); P[:,:,2]+=NOSE; S=D['S'].astype('f8') # metres: x right, y up from the ground, z from the nose tip
NAMES=sorted(set(O)); ID={n:i+1 for i,n in enumerate(NAMES)}
def raster(sel,W,Hh): # -> place, normal, part number (0 = nothing) of every point; the first triangle that covers a point keeps it
    X=np.zeros((Hh,W,3),'f4'); N=np.zeros((Hh,W,3),'f4'); I=np.zeros((Hh,W),'u2')
    for k in sel:
        p,u=P[k],S[k]; q=np.stack([u[:,0]*W-.5,(1-u[:,1])*Hh-.5],1); lo=np.floor(q.min(0)-1).astype(int).clip(0); hi=np.minimum(np.ceil(q.max(0)+1).astype(int),[W-1,Hh-1]); d=(q[1,1]-q[2,1])*(q[0,0]-q[2,0])+(q[2,0]-q[1,0])*(q[0,1]-q[2,1])
        if abs(d)<1e-9 or (hi<lo).any(): continue
        A,B=np.meshgrid(np.arange(lo[0],hi[0]+1),np.arange(lo[1],hi[1]+1)); a=((q[1,1]-q[2,1])*(A-q[2,0])+(q[2,0]-q[1,0])*(B-q[2,1]))/d; b=((q[2,1]-q[0,1])*(A-q[2,0])+(q[0,0]-q[2,0])*(B-q[2,1]))/d; c=1-a-b; e=.7/max(1,math.sqrt(abs(d))); m=(a>=-e)&(b>=-e)&(c>=-e); ys,xs=B[m],A[m]; f=I[ys,xs]==0; ys,xs=ys[f],xs[f]
        n=np.cross(p[1]-p[0],p[2]-p[0]); n=n/max(1e-9,np.linalg.norm(n)); X[ys,xs]=(a[m][f][:,None]*p[0]+b[m][f][:,None]*p[1]+c[m][f][:,None]*p[2]); N[ys,xs]=n; I[ys,xs]=ID[O[k]]
    return X,N,I
def ids(*names): return [ID[n] for n in NAMES if any(n==q or (q.endswith('*') and n.startswith(q[:-1])) for q in names)]
