# ATR 72-600F paint: FedEx (from dogsaysmoo/atr-72-500 Models/FDX.png, GPL v2) and Default (white, from dev/at76/Default.png) -> dev/at7f/paint/*.png, 4096 px.
# Old door outlines go (the model cuts its own), registration N820FX becomes N709FE; colours run on 16 px outside the pieces so that no white edge shows.
import sys; W4='/work/w4/'; sys.path.insert(0,W4)
import os,numpy as np; from PIL import Image,ImageFilter,ImageDraw,ImageFont; from acn import parse
S='/work/originals/dogsaysmoo/atr-72-500/Models/'; O=W4+'dev/at7f/paint/'; os.makedirs(O,exist_ok=True); W=4096
src=open(W4+'dev/at76_paint.py').read(); exec(src[src.index('def fill'):src.index('box=[')]) # fill(), grow()
V={1:.282629,-1:.540441}; ux=lambda z,s:.500526-s*.036496*z; vy=lambda y,s:V[s]-.036496*y
DOOR={'L1':(-1,6.19,7.01,1.11,3.05,.12),'R1':(1,6.30,6.90,1.20,2.45,.12),'C1':(-1,-10.17,-8.87,1.077,2.659,.02),'EL':(-1,-8.57,-7.97,1.87,2.72,.14),'ER':(1,-8.57,-7.97,1.87,2.72,.14)}
def ring(W,z0,z1,y0,y1,r,s):
    z=((np.arange(W)+.5)/W-.500526)/(-s*.036496); y=(V[s]-(np.arange(W)+.5)/W)/.036496; Z,Y=np.meshgrid(z,y); dz=np.abs(Z-(z0+z1)/2)-(z1-z0)/2+r; dy=np.abs(Y-(y0+y1)/2)-(y1-y0)/2+r
    return np.hypot(np.maximum(dz,0),np.maximum(dy,0))-r+np.minimum(np.maximum(dz,dy),0)
def crop(W,z0,z1,y0,y1,s,pad): a=sorted((ux(z0-pad,s),ux(z1+pad,s))); return slice(int(vy(y1+pad,s)*W),int(vy(y0-pad,s)*W)+1),slice(int(a[0]*W),int(a[1]*W)+1)
def tline(n,s,q,w=.014,al=.62): c=crop(W,*q[:4],s,.15); return c,((1.5-np.abs(ring(W,*q,s)[c])/w).clip(0,1)*(al if n[0]!='E' else al*.75))[...,None]
# the pieces of the picture that are in use
M=Image.new('L',(W,W)); dr=ImageDraw.Draw(M)
for f in('ATR-72-500.ac','ATR-72-500-engine.ac'):
    for o in parse(S+f)[0]:
        if o['tex'].endswith('EXK.png'):
            for fl,mt,q in o['S']:
                if len(q)>2: dr.polygon([(a[1]*W-.5,(1-a[2])*W-.5) for a in q],fill=255)
used=np.asarray(M.filter(ImageFilter.MinFilter(3)))>0
def spread(a,n=16):
    a=a.copy(); m=used.copy()
    for _ in range(n):
        s=np.zeros_like(a); c=np.zeros(m.shape,'f4')
        for d,x in((1,0),(-1,0),(1,1),(-1,1)): r=np.roll(m,d,x); s+=np.roll(a,d,x)*r[...,None]; c+=r
        g=(~m)&(c>0); a[g]=s[g]/c[g][:,None]; m|=g
    return a
def save(a,n): Image.fromarray(spread(a).round().clip(0,255).astype('u1')).save(O+n+'.png')
# ---- Default: the lines were laid over the paint with a known strength, so they can be taken off again exactly
D=np.asarray(Image.open(W4+'dev/at76/Default.png').convert('RGB')).astype('f4').copy()
for n in('L1','C1','EL','ER','R1'): s,*q=DOOR[n]; c,t=tline(n,s,q); D[c]=((D[c]-np.array((120,122,126),'f4')*t)/(1-t)).clip(0,255)
save(D,'Default')
# ---- FedEx
F=np.asarray(Image.open(S+'FDX.png').convert('RGB')).astype('f4').copy(); P=np.array((41,0,122),'f4')
s,*q=DOOR['R1']; c=crop(2048,*q[:4],s,.25); d=ring(2048,*q,s)[c]; k=(np.abs(d)<.12)&(np.abs(F[c]-P).max(-1)>22); k=grow(k,2); F[c]=fill(F[c],k)
s,*q=DOOR['L1']; c=crop(2048,*q[:4],s,.45); a=F[c]; line=grow((np.abs(ring(2048,*q,s)[c])<.10)&(np.ptp(a,axis=-1)<90)&(a.max(-1)<225),3)|(np.abs(ring(2048,*q,s)[c])<.055)
line|=(np.abs(ring(2048,*q,s)[c])<.16)&(np.abs(a-P).max(-1)>9)&(a.min(-1)<236)
al=((252-a[...,0])/(252-41)).clip(0,1); xs=[];ys=[] # share of purple; its edge is a straight line: fit it where the door line is not in the way
for y in range(a.shape[0]):
    r=al[y]; i=np.nonzero((r[:-1]<.5)&(r[1:]>=.5))[0]
    if len(i)==1 and not line[y,max(0,i[0]-5):i[0]+7].any(): xs.append(i[0]+(.5-r[i[0]])/(r[i[0]+1]-r[i[0]])); ys.append(y)
m,b=np.polyfit(ys,xs,1); print('purple edge',len(ys),'rows, slope',round(m,3),'fit error px',np.abs(np.polyval((m,b),ys)-xs).max().round(2))
X,Y=np.meshgrid(np.arange(a.shape[1]),np.arange(a.shape[0])); sd=(X-(m*Y+b))/np.hypot(1,m); pu=np.zeros_like(a)+np.median(a[(sd>6)&(np.abs(a-P).max(-1)<12)],0); wh=fill(a,line|(sd>-3)); t=(sd+.5).clip(0,1)[...,None]; mix=wh*(1-t)+pu*t; a[line]=mix[line]
T=[((330,400),(436,432)),((1610,930),(1718,962))] # old registration (2048 px picture)
for (x0,y0),(x1,y1) in T: c=(slice(y0,y1),slice(x0,x1)); k=grow(np.abs(F[c]-P).max(-1)>22,2); k[:1]=k[-1:]=False; k[:,:1]=k[:,-1:]=False; F[c]=fill(F[c],k)
F=np.asarray(Image.fromarray(F.round().clip(0,255).astype('u1')).resize((W,W),Image.LANCZOS)).astype('f4').copy()
for x0,x1,y0,y1 in((3345,3640,1290,1580),(465,752,235,525)): # the purple runs beside the front edge of the fin with a white sliver of a few pixels: purple up to the edge there
    for x in range(x0,x1):
        k=np.nonzero(np.abs(F[y0:y1,x]-P).max(-1)<22)[0]
        if len(k): y=y0+k[0]; F[y-26:y+5,x]=F[y+7,x]
fo=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',51*4)
im=Image.new('L',(260*4,60*4)); dd=ImageDraw.Draw(im); x=8*4
for ch in 'N709FE': dd.text((x,50*4),ch,font=fo,fill=255,anchor='ls',stroke_width=2,stroke_fill=255); x+=dd.textlength(ch,font=fo)+1*4
im=im.resize((260,60),Image.LANCZOS); al=np.asarray(im).astype('f4')[...,None]/255; print('registration width',x/4-8)
for right,(X0,Yb) in((1,(2*334-8,2*427)),(0,(2*1613-8,2*957.5))): Y0=int(Yb-50); c=(slice(Y0,Y0+60),slice(X0,X0+260)); lim=al.copy(); F[c]=F[c]*(1-lim)+255*lim
save(F,'FedEx')
