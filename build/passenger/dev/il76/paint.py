# usage: paint.py  -> dev/il76/Default.png: a plain white Il-76. Wings, tailplane and small parts from the source's own picture (texture.png, GPL 2, shading by Emmanuel Baranger), all else drawn here
import sys,numpy as np
from PIL import Image
H='/work/w4/'; sys.path.insert(0,H+'dev/il76')
import sheet as S
o=np.full((S.H,S.W,3),244,'f4'); a=np.asarray(Image.open('/work/originals/flightgear/fgaddon/Aircraft/IL-76/Models/texture.png').convert('RGB')).astype('f4')[-S.REST:]
g=a.copy(); m=np.zeros(a.shape[:2],bool); m[:-256]=True # the lowest 256 rows are plain materials
v=a.mean(2); w=np.where(v<120,150+(v-95)*.5,206*np.clip(v/205,0,1.04)**.8); g[m]=w[m][:,None]*np.array([.992,1,1.008]); o[S.H-S.REST:,:2048]=g
def mix(m,c,k): k=np.where(m,np.clip(k,0,1),0)[...,None]; o[:]=o*(1-k)+np.array(c,'f4')*k
row=S.H-1-np.arange(S.H)+.5
def side(d): # x of the source, height and way round of each dot of this side
    u=(np.arange(S.W)+.5)/S.W; x=(u if d=='L' else 1-u)*S.W/S.PX+S.X0; s=(row-S.BASE[d])/S.PX+S.S0; on=(row>=S.BASE[d])&(row<S.BASE[d]+S.HB); X,Q=np.meshgrid(x,s); return X,S.roll(X,Q),np.broadcast_to(on[:,None],(S.H,S.W)),Q
def ring(x,y,x0,x1,y0,y1,r): dx=abs(x-(x0+x1)/2)-(x1-x0)/2+r; dy=abs(y-(y0+y1)/2)-(y1-y0)/2+r; return np.hypot(np.maximum(dx,0),np.maximum(dy,0))-r+np.minimum(np.maximum(dx,dy),0)
def line(m,d,w=.012,k=.55,c=(104,108,114)): mix(m,c,np.clip((w-abs(d))/.012+.5,0,1)*k)
for d in 'LR':
    x,y,on,s=side(d)
    mix(on,(58,60,63),np.clip((-22.62-x)/.02+.5,0,1)) # the tip of the nose
    line(on&(y>-4.75)&(y<-2.7),ring(x,y,-15.64,-14.56,-4.68,-2.80,.14),.012,.5) # the crew door
    mix(on,(38,42,48),np.clip((.115-np.hypot(x+15.10,y+3.40))/.012+.5,0,1)) # the round window in it
    for q in(-19.05,-12.3,-6.9,4.1,9.3): line(on&(y>-5.2),x-q,.005,.12)
for i in range(4): # rings on the engine covers
    for k in(0,1):
        out=1 if i<2 else -1; x0=2052+i*5.85*S.KN+4; r0=S.NB+(0 if k==0 else S.GN*S.KN+6); R0,R1=int(S.H-r0-S.GN*S.KN),int(S.H-r0); C0,C1=int(x0),int(x0+5.7*S.KN); px=(np.arange(S.W)+.5-x0)/S.KN; sd=out if k==0 else -out; px=px if sd>0 else 5.7-px; M=np.zeros((S.H,S.W),bool); M[R0:R1,C0:C1]=True; X=np.broadcast_to(px,(S.H,S.W))
        for q,t in((.95,.45),(2.35,.35),(4.3,.45)): line(M,X-q,.008,t)
Image.fromarray(o.round().clip(0,255).astype('u1')).save(H+'dev/il76/Default.png'); print('picture',S.W,S.H)
