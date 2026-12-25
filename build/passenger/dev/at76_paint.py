# Makes the ATR pictures dev/at76/Default.png and UTair.png (4096 px, layout of dogsaysmoo/atr-72-500, GPL).
# white base = brightest value of three source paints, leftovers of lettering filled in; UTair marks come from the FlightGear background aircraft (GPL).
import numpy as np
from PIL import Image, ImageFilter
S='/work/originals/dogsaysmoo/atr-72-500/Models/'; O='/work/w4/dev/at76/'; AI='/work/originals/flightgear/fgdata/AI/Aircraft/AT7/Textures/'
m=np.stack([np.asarray(Image.open(S+n+'.png').convert('RGB')).astype('f4') for n in ('EXK','NZM','FDX')]).max(0)
K=2048/1932
def fill(a,k): # smooth filling of the masked pixels
    a=a.copy(); w=(~k).astype('f4')
    b=a*w[...,None]; c=w.copy(); todo=k.copy()
    while todo.any():
        s=np.zeros_like(a); n=np.zeros_like(c)
        for d,x in ((1,0),(-1,0),(1,1),(-1,1)): s+=np.roll(b,d,x); n+=np.roll(c,d,x)
        g=todo&(n>0); 
        if not g.any(): break
        b[g]=s[g]/n[g][:,None]; c[g]=1; todo&=~g
    for _ in range(1500):
        q=(np.roll(b,1,0)+np.roll(b,-1,0)+np.roll(b,1,1)+np.roll(b,-1,1))/4; b[k]=q[k]
    return b
def grow(k,n): return np.asarray(Image.fromarray((k*255).astype('u1')).filter(ImageFilter.MaxFilter(2*n+1)))>0
box=[(95,85,200,295),(235,222,360,308),(355,372,462,404),(568,425,665,475),(1465,335,1650,450),(1735,425,1860,450),(1740,580,1830,790),(1580,715,1705,802),(1470,870,1580,905),(1275,925,1360,975),(270,838,460,940),(85,930,205,948)] # in the 1932 px preview
for x0,y0,x1,y1 in box:
    x0,y0,x1,y1=[int(v*K) for v in (x0,y0,x1,y1)]; c=m[y0:y1,x0:x1]; l=c.min(-1); mx=np.asarray(Image.fromarray(l.astype('u1')).filter(ImageFilter.MaxFilter(41)).filter(ImageFilter.GaussianBlur(8))).astype('f4')
    k=(np.ptp(c,axis=-1)>4)|(l<mx-7); k=grow(k,4); p=2; k[:p]=k[-p:]=False; k[:,:p]=k[:,-p:]=False; m[y0:y1,x0:x1]=fill(c,k)
# place on the body (page metres) -> picture
V={1:.282629,-1:.540441}; ux=lambda z,s:.500526-s*.036496*z; vy=lambda y,s:V[s]-.036496*y
DOOR={'L1':(-1,6.19,7.01,1.11,3.05,.12),'R1':(1,6.30,6.90,1.20,2.45,.12),'C1':(-1,-10.17,-8.87,1.077,2.659,.02),'EL':(-1,-8.57,-7.97,1.87,2.72,.14),'ER':(1,-8.57,-7.97,1.87,2.72,.14)}
def ring(W,z0,z1,y0,y1,r,s): # distance to a door edge in metres
    z=((np.arange(W)+.5)/W-.500526)/(-s*.036496); y=(V[s]-(np.arange(W)+.5)/W)/.036496; Z,Y=np.meshgrid(z,y); dz=np.abs(Z-(z0+z1)/2)-(z1-z0)/2+r; dy=np.abs(Y-(y0+y1)/2)-(y1-y0)/2+r
    return np.hypot(np.maximum(dz,0),np.maximum(dy,0))-r+np.minimum(np.maximum(dz,dy),0)
def crop(W,z0,z1,y0,y1,s,pad): 
    a=sorted((ux(z0-pad,s),ux(z1+pad,s))); return slice(int(vy(y1+pad,s)*W),int(vy(y0-pad,s)*W)+1),slice(int(a[0]*W),int(a[1]*W)+1)
for n,(s,*q) in DOOR.items(): # old thick door lines away
    c=crop(2048,*q[:4],s,.2); d=ring(2048,*q,s)[c]; m[c]=fill(m[c],np.abs(d)<.085)
W=4096; base=np.asarray(Image.fromarray(m.clip(0,255).astype('u1')).resize((W,W),Image.LANCZOS)).astype('f4')
def lines(a,col,w=.014,al=.62):
    for n,(s,*q) in DOOR.items():
        c=crop(W,*q[:4],s,.15); d=np.abs(ring(W,*q,s)[c]); t=((1.5-d/w).clip(0,1)*(al if n[0]!='E' else al*.75))[...,None]; a[c]=a[c]*(1-t)+np.array(col,'f4')*t
    return a
# marks from the background aircraft: canvas pixel -> metres -> their picture
def sample(pic,s,z0,z1,y0,y1):
    c=crop(W,z0,z1,y0,y1,s,0); X,Y=np.meshgrid((np.arange(c[1].start,c[1].stop)+.5)/W,(np.arange(c[0].start,c[0].stop)+.5)/W); z=(X-.500526)/(-s*.036496); y=(V[s]-Y)/.036496
    u=(-.034304*z+.49959) if s>0 else (.034304*z+.500169); v=(.275017 if s>0 else .98155)-.034304*(y+.03); h,w=pic.shape[:2]; px=(u*w-.5).clip(0,w-1.01); py=(v*h-.5).clip(0,h-1.01); x0=px.astype(int); y0_=py.astype(int); fx=(px-x0)[...,None]; fy=(py-y0_)[...,None]
    return c,(pic[y0_,x0]*(1-fx)+pic[y0_,x0+1]*fx)*(1-fy)+(pic[y0_+1,x0]*(1-fx)+pic[y0_+1,x0+1]*fx)*fy
soft=lambda t,lo,hi: (lambda q:q*q*(3-2*q))(((t-lo)/(hi-lo)).clip(0,1))
def belly(a,pic,col): # grey underside with the hump over the gear fairing
    for s in (1,-1):
        c,g=sample(pic,s,-13.55,13.5,.3,1.8); al=soft(g.mean(-1),216,204)*(np.ptp(g,axis=-1)<14); y=((V[s]-(np.arange(c[0].start,c[0].stop)+.5)/W)/.036496)[:,None]; z=(((np.arange(c[1].start,c[1].stop)+.5)/W-.500526)/(-s*.036496))[None]
        al=np.where(y>1.262,al*((z>-5.4)&(z<2.8)),1.)
        a[c]=a[c]*(1-al[...,None])+a[c]*np.array(col,'f4')/255*al[...,None]
def nacelle(a,col): 
    c=(slice(int(.545*W),int(.97*W)),slice(int(.11*W),int(.595*W))); a[c]=a[c]*np.array(col,'f4')/255
pic=lambda n: np.asarray(Image.open(AI+n+'/AT7-tex.png').convert('RGB').resize((4096,4096),Image.BICUBIC).filter(ImageFilter.GaussianBlur(2.6))).astype('f4')
U=pic('UTair')
D=base.copy(); belly(D,U,(212,214,216)); D=lines(D,(120,122,126)); Image.fromarray(D.clip(0,255).astype('u1')).save(O+'Default.png')
T=base.copy(); belly(T,U,(190,192,194)); nacelle(T,(196,198,200)); blue=np.array((0,51,148),'f4')
def mark(s,z0,z1,y0,y1,kind='b'):
    c,g=sample(U,s,z0,z1,y0,y1)
    if kind=='b':
        al=(g[...,2]-g[...,0])/148; hole=grow((g.max(-1)<150)&(al<.62)&(g.min(-1)<140),5)
        al=soft(al,.3,.72)
        if hole.any(): al=fill(al[...,None],hole)[...,0]
        col=blue
    else: al=soft(229-g.mean(-1),70,150); col=np.array((24,26,34),'f4')
    T[c]=T[c]*(1-al[...,None])+col*al[...,None]
A=1024
zr=lambda x:(x/A-.49959)/-.034304; zl=lambda x:(x/A-.500169)/.034304; yr=lambda y:(.275017-y/A)/.034304-.03; yl=lambda y:(.98155-y/A)/.034304-.03
R=[('b',74,68,154,152),('k',208,196,258,216)]
Lf=[('b',870,794,955,880),('k',766,918,816,938)]
for k,x0,y0,x1,y1 in R: mark(1,zr(x1),zr(x0),yr(y1),yr(y0),k)
for k,x0,y0,x1,y1 in Lf: mark(-1,zl(x0),zl(x1),yl(y1),yl(y0),k)
# the lettering is cut up by windows and a door in that picture: drawn again as outlines (tenths of its pixels)
from PIL import ImageDraw, ImageFont
UT=[(330,742),(490,742),(502,762),(342,1070),(345,1086),(362,1093),(420,1092),(450,1078),(470,1050),(630,762),(655,742),(1288,742),(1300,754),(1282,788),(1266,797),(1085,797),(1062,806),(1040,836),(885,1098),(862,1128),(835,1142),(682,1142),(664,1133),(662,1115),(820,830),(822,808),(802,797),(748,797),(724,806),(702,834),(548,1098),(525,1130),(495,1142),(118,1142),(98,1130),(104,1108),(300,765)]
UT=[(x-22,y-672) for x,y in UT]
a_=[(1112,181),(1240,181),(1276,190),(1297,215),(1296,245),(1185,468),(1080,468),(1100,425),(1060,458),(1020,472),(985,474),(952,460),(940,430),(945,385),(965,350),(1000,320),(1050,300),(1110,292),(1160,290),(1180,276),(1184,258),(1170,248),(1050,250),(1076,202),(1090,186)]; hole=[(1150,334),(1105,342),(1068,366),(1056,392),(1066,406),(1092,404),(1122,382)]
i_=[(1402,181),(1485,181),(1345,468),(1232,468),(1372,198),(1384,185)]; dot=[(1436,68),(1532,68),(1500,150),(1400,150)]
r_=[(1562,181),(1632,181),(1604,240),(1640,205),(1682,183),(1716,181),(1738,195),(1741,215),(1724,244),(1690,252),(1650,264),(1618,290),(1596,322),(1508,468),(1400,468),(1532,198),(1544,185)]
Q=4
for s,ox,oy,tx,ty in ((1,708,176,308,211),(-1,144+2.2,896+3.2-.0,645,935.2)):
    a_u=(.49959,-.034304) if s>0 else (.500169,.034304); av=.275017 if s>0 else .98155
    def at(x,y): z=(x/A-a_u[0])/a_u[1]; yy=(av-y/A)/.034304-.03; return ux(z,s)*W,vy(yy,s)*W
    x0,y0=at(ox,oy); f=(at(ox+1,oy)[0]-x0); w,h=int(190*f),int(62*f); im=Image.new('L',(w*Q,h*Q)); dr=ImageDraw.Draw(im); sc=lambda P:[(x/10*f*Q,y/10*f*Q) for x,y in P]
    for P in (UT,a_,i_,dot,r_): dr.polygon(sc(P),fill=255)
    dr.polygon(sc(hole),fill=0); im=im.filter(ImageFilter.GaussianBlur(1.1*f*Q/2)).point(lambda v:max(0,min(255,int((v-96)*4)))).resize((w,h),Image.LANCZOS); al=np.asarray(im).astype('f4')[...,None]/255; X,Y=int(round(x0)),int(round(y0)); T[Y:Y+h,X:X+w]=T[Y:Y+h,X:X+w]*(1-al)+blue*al
    fo=ImageFont.truetype('/usr/share/fonts/opentype/inter/Inter-ExtraBoldItalic.otf',int(13.2*f*Q)); X,Y=at(tx,ty); im=Image.new('L',(int(70*f*Q),int(20*f*Q))); ImageDraw.Draw(im).text((4*f*Q,1*f*Q),'\u042e\u0422\u044d\u0439\u0440',font=fo,fill=255); im=im.resize((im.width//Q,im.height//Q),Image.LANCZOS); al=np.asarray(im).astype('f4')[...,None]/255; X,Y=int(X),int(Y); T[Y:Y+al.shape[0],X:X+al.shape[1]]=T[Y:Y+al.shape[0],X:X+al.shape[1]]*(1-al)+blue*al
for s,x,y in ((1,889,195.5),(-1,107,918.5)): # type name under the cockpit
    a_u=(.49959,-.034304) if s>0 else (.500169,.034304); av=.275017 if s>0 else .98155; X,Y=ux((x/A-a_u[0])/a_u[1],s)*W,vy((av-y/A)/.034304-.03,s)*W
    fo=ImageFont.truetype('/usr/share/fonts/opentype/inter/Inter-ExtraBoldItalic.otf',30*Q); im=Image.new('L',(160*Q,48*Q)); ImageDraw.Draw(im).text((4*Q,4*Q),'ATR 72',font=fo,fill=255); im=im.resize((160,48),Image.LANCZOS); al=np.asarray(im).astype('f4')[...,None]/255; X,Y=int(X),int(Y); T[Y:Y+48,X:X+160]=T[Y:Y+48,X:X+160]*(1-al)+np.array((24,26,34),'f4')*al
T=lines(T,(60,84,150)); Image.fromarray(T.clip(0,255).astype('u1')).save(O+'UTair.png')
P=Image.new('RGB',(2048,2048)); 
for i,n in enumerate(('Default','UTair')): P.paste(Image.open(O+n+'.png').crop((0,0,4096,2150)).resize((2048,1024)),(0,i*1024))
P.save(O+'look.png')
