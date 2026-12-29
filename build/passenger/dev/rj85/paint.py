# usage: paint.py  -> dev/rj85/Default.png: a plain white RJ85. Wings, tail and small parts from the source's own picture (texture.png, GPL 2, shading by Emmanuel Baranger), all else drawn here
import sys,numpy as np
from PIL import Image
H='/work/w4/'; sys.path.insert(0,H+'dev/rj85')
import sheet as S; from cfg import D
NOSE,GND=-14.164,-4.2995; o=np.full((S.H,S.W,3),244,'f4'); a=np.asarray(Image.open('/work/originals/flightgear/fgaddon/Aircraft/BAe-146/Models/texture.png').convert('RGB')).astype('f4')[-S.REST:]
g=a.copy(); m=np.zeros(a.shape[:2],bool); m[:-256]=True # the lowest 256 rows are plain materials
v=a.mean(2); w=np.where(v<120,150+(v-95)*.5,206*np.clip(v/205,0,1.04)**.8); g[m]=w[m][:,None]*np.array([.992,1,1.008]); o[S.H-S.REST:,:2048]=g
def mix(m,c,k): k=np.where(m,np.clip(k,0,1),0)[...,None]; o[:]=o*(1-k)+np.array(c,'f4')*k
row=S.H-1-np.arange(S.H)+.5
def side(d): # metres of the model at each dot of this side
    u=(np.arange(S.W)+.5)/S.W; x=(u if d=='L' else 1-u)*S.W/S.PX+S.X0; s=(row-S.BASE[d])/S.PX+S.S0; on=(row>=S.BASE[d])&(row<S.BASE[d]+S.HB); return np.broadcast_to(x-NOSE,(S.H,S.W)),np.broadcast_to((S.roll(s)-GND)[:,None],(S.H,S.W)),np.broadcast_to(on[:,None],(S.H,S.W)),np.broadcast_to(s[:,None],(S.H,S.W))
def ring(x,y,x0,x1,y0,y1,r): dx=abs(x-(x0+x1)/2)-(x1-x0)/2+r; dy=abs(y-(y0+y1)/2)-(y1-y0)/2+r; return np.hypot(np.maximum(dx,0),np.maximum(dy,0))-r+np.minimum(np.maximum(dx,dy),0)
def line(m,d,w=.009,k=.55,c=(104,108,114)): mix(m,c,np.clip((w-abs(d))/.008+.5,0,1)*k)
for d,sd in(('L',-1),('R',1)):
    z,y,on,s=side(d); up=S.unroll
    for n,(q,zc,w,y0,h) in D.items():
        if q!=sd: continue
        a0,a1=float(up(y0+GND)),float(up(y0+h+GND)); line(on,ring(z,s,zc-w/2,zc+w/2,a0,a1,.10 if n[0]=='C' else .14),.011,.62)
        if n[0]!='C': line(on,ring(z,s,zc-.10,zc+.10,a0+(a1-a0)*.47,a0+(a1-a0)*.47+.07,.03),.012,.5)
    line(on&(y>.6)&(y<4),z-1.42+.10*(y-1.6),.006,.34) # the edge of the nose cone
    for q in(5.95,13.95,16.9): line(on&(y<3.95),z-q,.004,.13)
    if d=='R': mix(on,(46,45,44),np.clip((.0-ring(z,s,24.25,25.0,float(up(-.98)),float(up(-.72)),.12))/.01+.5,0,1)) # the exhaust of the small engine in the tail
    else: mix(on,(70,70,70),np.clip((.055-np.hypot(z-24.4,s-float(up(-.95))))/.01+.5,0,1))
for i in range(4): # rings on the engine covers
    for k in(0,1):
        out=1 if i<2 else -1; x0=2048+(i+.02)*2.62*S.KN+4; r0=S.NB+(0 if k==0 else 2.52*S.KN+6); R0,R1=int(S.H-r0-2.52*S.KN),int(S.H-r0); C0,C1=int(x0),int(x0+2.5*S.KN); px=(np.arange(S.W)+.5-x0)/S.KN; sd_=out if k==0 else -out; px=px if sd_>0 else 2.5-px; M=np.zeros((S.H,S.W),bool); M[R0:R1,C0:C1]=True; X=np.broadcast_to(px,(S.H,S.W))
        line(M,X-.86,.008,.5); line(M,X-1.62,.006,.3)
Image.fromarray(o.round().clip(0,255).astype('u1')).save(H+'dev/rj85/Default.png'); print('picture',S.W,S.H)
