# places.py: where every part has its place in the picture (2048 x 1024, pixels from the top left; paint.py draws it twice as large). Used by prep.py and paint.py.
# The body is unrolled: as far up in the picture as it is along the skin. Left and right side, fin and engines each have a place of their own, and seen from outside nothing is mirrored.
import math,numpy as np
import shape as S
W,H=2048,1024
KX=2036/(S.X1-S.X0); KY=87. # pixels a metre along the body, and around it
LEFT,RIGHT=132,447 # the line half way up the body's side
FIN=(6,633,80.); FINR=(566,633,80.); FX0,FY1=2.12,2.74 # left upper corner and pixels a metre; x of the left end and height of the top
NAC=(1124,634,78.,70.) # both engines, the right one 230 further on
NX0=2.34; NR=.462; NX1=5.20
TAIL=(1590,632,47.); WING=(4,851,47.)
ARC=None
def arc(): # length along the skin from half way up the side (t = 90 degrees), up is positive
    global ARC
    if ARC is None:
        from scipy.interpolate import RectBivariateSpline
        u=np.sqrt(np.linspace(0,1,420))*0+np.linspace(1e-3,math.sqrt(S.X1-S.X0),420); t=np.radians(np.linspace(0,180,181)); UU,TT=np.meshgrid(u,t,indexing='ij'); P,_=S.skin(S.X0+UU**2,TT); d=np.linalg.norm(np.diff(P,axis=1),axis=2); a=np.concatenate([np.zeros((len(u),1)),np.cumsum(d,1)],1); a=a[:,90:91]-a; ARC=RectBivariateSpline(u,t,a,s=0)
    return ARC
def s_of(x,t): return arc().ev(np.sqrt(np.clip(np.asarray(x,float)-S.X0,1e-6,None)),np.abs(t))
def t_of(x,s): # the other way round
    x,s=np.broadcast_arrays(np.asarray(x,float),np.asarray(s,float)); lo=np.zeros(x.shape); hi=np.full(x.shape,math.pi)
    for _ in range(38): m=(lo+hi)/2; h=s_of(x,m)>s; lo=np.where(h,m,lo); hi=np.where(h,hi,m)
    return (lo+hi)/2
def body(x,s,side): x=np.asarray(x,float); s=np.asarray(s,float); u=6+(x-S.X0)*KX; return np.stack([u if side>0 else W-u,(LEFT if side>0 else RIGHT)-s*KY],-1)
def fin(x,y,side): x0,y0,k=FIN if side>0 else FINR; u=(np.asarray(x,float)-FX0)*k; return np.stack([x0+(u if side>0 else (8.45-FX0)*k-u),y0+(FY1-np.asarray(y,float))*k],-1)
def nacelle(x,a,side): # a: angle around the engine, 0 on the far side from the body, up is positive
    u=(np.asarray(x,float)-NX0)*NAC[2]; w=(NX1-NX0)*NAC[2]; return np.stack([NAC[0]+(0 if side>0 else 230)+(u if side>0 else w-u),NAC[1]+102-np.asarray(a,float)*NR*NAC[3]],-1)
def wing(x,z,side,low): # from above, or for the lower side from below; nose up
    k=(0 if side>0 else 1)+(2 if low else 0); u=(np.abs(np.asarray(z,float))-.72)*WING[2]; w=7.82*WING[2]; u=u if (side>0)==bool(low) else w-u; return np.stack([WING[0]+k*372+u,WING[1]+(np.asarray(x,float)+2.08)*WING[2]],-1)
def tail(x,z,side,low):
    k=(0 if side>0 else 1); u=np.abs(np.asarray(z,float))*TAIL[2]; w=3.42*TAIL[2]; u=u if (side>0)==bool(low) else w-u; return np.stack([TAIL[0]+k*166+u,TAIL[1]+(103 if low else 0)+(np.asarray(x,float)-5.92)*TAIL[2]*.94],-1)
SMALL=(1494,846) # places for small parts: name -> left upper corner, pixels a metre
def pylon(x,z,side,low): return np.stack([SMALL[0]+(0 if side>0 else 158)+(np.asarray(x,float)-2.55)*64,SMALL[1]+(46 if low else 0)+(np.abs(np.asarray(z,float))-.60)*48],-1)
def strake(x,y,side): return np.stack([SMALL[0]+(0 if side>0 else 168)+(np.asarray(x,float)-3.92)*62,SMALL[1]+96+(-.30-np.asarray(y,float))*62],-1)
def pod(x,y): return np.stack([SMALL[0]+320+(np.asarray(x,float)+.6)*100,SMALL[1]+20-np.asarray(y,float)*100],-1)
def lip(up,row): return np.stack([1842+np.asarray(up,float)/math.pi*108,908+np.asarray(row,float)*9.],-1) # the polished ring of an engine: up is the angle from its top (0 to pi), row the ring of points from outside to inside
# Places with more pixels a metre, for what is looked at from close by. name: left upper corner, width, height. The body's own picture shows all of it as well, for the shapes seen from afar
BIT=dict(pane_f=(908,641,184,126),pane_s=(464,683,150,62),win0=(446,750,58,78),win1=(506,750,58,78),win2=(566,750,58,78),wheel=(4,640,100,100),rim=(108,640,62,62),nose=(108,706,62,62),tread=(4,744,100,24),
    tipL=(1924,632,122,48),tipR=(1924,682,122,48),tipLl=(1924,732,122,48),tipRl=(1924,782,122,48),grille=(1924,834,58,58),grille2=(174,641,56,56),louvre=(1986,834,58,26),holes=(1986,864,58,20),pipe=(1960,950,84,30),rear=(1960,984,84,22),squares=(1986,888,28,18),
    eye=(6,853,112,46),fuel=(632,853,108,70),toilet=(1010,853,88,60),power=(1122,853,60,40),cap=(1190,853,40,64))
CELL={n:(1960+14*(i%6),910+13*(i//6),12,11) for i,n in enumerate(['black','rubber','white','metal','dull','cap','groove','bright','hot','tyre','grey','lens','red','dark','bay','leg'])} # `rubber` is the seal round the front door: an operator with a dark or a white one changes this colour, and the same ring in the body's picture # one even colour each
def bit(n,a,b): u,v,w,h=BIT[n]; return np.stack([u+np.asarray(a,float)*w,v+np.asarray(b,float)*h],-1) # a and b run from 0 to 1, right and down
def cell(n,a,b): u,v,w,h=CELL[n]; return np.stack([u+2.5+np.clip(np.asarray(a,float),0,1)*(w-5),v+2.5+np.clip(np.asarray(b,float),0,1)*(h-5)],-1)
def tip(x,z,side,low): return bit('tip'+('L' if side>0 else 'R')+('l' if low else ''),np.clip((np.asarray(x,float)-.17)/1.11,0,1),np.clip((np.abs(np.asarray(z,float))-8.085)/.425,0,1)) # the last part of a wing
def uv(p): p=np.asarray(p,float); return np.stack([p[...,0]/W,1-p[...,1]/H],-1)
