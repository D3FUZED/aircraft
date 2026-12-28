# usage: paint.py bcs1|bcs3   -> dev/a220/<type>_Default.png: a plain white A220, drawn from its own shape. Every pixel knows its place on the aircraft (metres of the .ac file: x back, y up, z left).
# Taken from the source: only the soft shading of its white picture (cs100.png, GPL 2 or later) on the wheels, legs and beside the wing.
import sys,os,re,numpy as np
from PIL import Image,ImageFilter
H='/work/w4/'; sys.path.insert(0,H)
from acn import parse
T=sys.argv[1]; W,HP=4096,9344; O,_=parse(H+'xml/%s.ac'%T); DA=2.134 if T=='bcs3' else 0.; NOSE=-17.36-DA
Xm=np.full((HP,W,3),np.nan,'f4'); Nm=np.zeros((HP,W,3),'f4'); ID=np.full((HP,W),-1,'i2'); names=[o['name'] for o in O]
def lay(o,i):
    V=np.array(o['V'],float); F=[]
    for a,m,r in o['S']: P=V[[q[0] for q in r]]; U=np.array([[q[1]*W-.5,(1-q[2])*HP-.5] for q in r]); n=np.cross(P[1]-P[0],P[2]-P[0]); l=np.linalg.norm(n); F.append((P,U,n/max(l,1e-9),l))
    if o['name'] in('wings','hstab') or re.match('flap|spoil|ailer|elev',o['name']): F.sort(key=lambda f:f[2][1])
    for P,U,n,l in F:
        x0,y0=np.floor(U.min(0)).astype(int); x1,y1=np.ceil(U.max(0)).astype(int); x0,y0=max(x0,0),max(y0,0); x1,y1=min(x1,W-1),min(y1,HP-1)
        if x1<x0 or y1<y0: continue
        a,b,c=U; d=(b[0]-a[0])*(c[1]-a[1])-(c[0]-a[0])*(b[1]-a[1])
        if abs(d)<1e-9: continue
        X,Y=np.meshgrid(np.arange(x0,x1+1),np.arange(y0,y1+1)); u=((X-a[0])*(c[1]-a[1])-(c[0]-a[0])*(Y-a[1]))/d; v=((b[0]-a[0])*(Y-a[1])-(X-a[0])*(b[1]-a[1]))/d; e=.8/np.sqrt(abs(d))+1e-6; e=min(e,.5)
        m=(u>=-e)&(v>=-e)&(u+v<=1+e); u,v=u[m],v[m]; p=P[0]+u[:,None]*(P[1]-P[0])+v[:,None]*(P[2]-P[0]); Xm[Y[m],X[m]]=p; Nm[Y[m],X[m]]=n; ID[Y[m],X[m]]=i
for i,o in enumerate(O):
    if 'a220.png' in o['tex']: lay(o,i)
ok=ID>=0; is_=lambda rx:np.isin(ID,[i for i,n in enumerate(names) if re.search(rx,n)]); x,y,z=Xm[...,0],Xm[...,1],Xm[...,2]; s=x-NOSE; img=np.full((HP,W,3),128,'f4')
def put(m,c): img[m]=c
def mix(m,c,a): a=np.clip(a,0,1); a=a[m][:,None] if np.ndim(a) else a; img[m]=img[m]*(1-a)+np.array(c,'f4')*a
WHITE=(243,244,246); GREY=(188,193,199); METAL=(206,209,213)
ao=np.asarray(Image.open('/work/originals/godboybr/cseries/Models/cs100.png').convert('L').resize((4096,4096),Image.LANCZOS)).astype('f4')/163; AO=np.ones((HP,W),'f4'); AO[2048:6144]=ao.clip(.35,1.05)
body=is_('^fuselageskin$|^Circle$|geardoorF'); put(ok,WHITE)
line=lambda m,d,w=.008,a=.35,c=(120,124,130): mix(m,c,np.where(m,np.clip((w-d)/.007+.5,0,1)*a,0))
sk=is_('^fuselageskin$')
if T=='bcs1': pass # the source's shading beside the wing belongs to the shorter body, and is stretched on the longer one
for q in (1.42,5.98,8.42,15.0+DA,20.9+DA,24.9+(DA and 3.734),29.2+(DA and 3.734)): line(sk,abs(s-q),.006,.22) # joints of the body's sections
def ring(z0,z1,y0,y1,r,m):
    dx=abs(s-(z0+z1)/2)-(z1-z0)/2+r; dy=abs(y-(y0+y1)/2)-(y1-y0)/2+r; return np.where(m,np.hypot(np.maximum(dx,0),np.maximum(dy,0))-r+np.minimum(np.maximum(dx,dy),0),9)
ex=13.11+DA; line(sk,abs(ring(ex,ex+.59,-2.21,-1.13,.13,sk)),.012,.62,(96,100,106)) # the exits over the wing
# cabin doors: a dark sill under each, and the small window of the handle at its rear side
for (a,w),bot,sd in (((4.85,.97),3.10,1),((4.34,.98),3.10,-1),((25.73+(DA and 3.734),.95),3.10,1),((25.73+(DA and 3.734),.95),3.10,-1)):
    k=sk&(z*sd>0); b=bot-5.74; mix(k,(92,95,99),np.where(k,np.clip((.045-abs(y-b+.05))/.01+.5,0,1)*np.clip((w/2+.05-abs(s-a-w/2))/.02+.5,0,1)*.85,0)); mix(k,(70,73,78),np.where(k,np.clip((.075-abs(y-b-.98))/.01+.5,0,1)*np.clip((.038-abs(s-a-w*.79))/.01+.5,0,1)*.9,0))
line(sk&(Nm[...,1]>.3),np.hypot((s-2.95),(z-.0))*0+9) # nothing on the roof
# --- belly fairing
fa=is_('^Circle$'); rr=np.hypot(y+2.4,z); th=np.arctan2(np.abs(z),-(y+2.4)); bn=np.where(fa,(np.nan_to_num(th)/np.pi*90),0).astype(int).clip(0,89); near=fa&(((s>14.6+DA)&(s<15.6+DA))|((s>16.95+DA)&(s<17.8+DA)))
env=np.zeros(90); np.maximum.at(env,bn[near],rr[near]); g_=np.nonzero(env)[0]; env=np.interp(np.arange(90),g_,env[g_]); well=fa&(s>15.6+DA)&(s<16.95+DA)&(rr<env[bn]-.07); FA=fa
# --- wings
wing=is_('^wings$'); mov=is_('^flap[LR]|^spoiler|^aileron'); az=abs(z); tipm=wing&(az>15.95)
put(wing|mov|is_('^flapac'),GREY); put(is_('^flapac'),(196,200,205)); put(tipm,WHITE); mix(wing&(az>15.6)&(az<=15.95),WHITE,((az-15.6)/.35))
put(is_('^spoiler'),(182,187,193)); put(is_('^hstab$|^elevator'),(226,229,232)); put(is_('^fuselagefin'),(222,224,227))
# leading edge: how far a point lies behind the front edge of the wing at its distance from the body
def front(m):
    b=np.round(az[m]*20).astype(int); o=np.full(b.max()+1,np.inf); np.minimum.at(o,b,x[m]); f=np.interp(np.arange(len(o)),np.nonzero(np.isfinite(o))[0],o[np.isfinite(o)]); k_=[q for q in ((1.75,2.3,4,7,10,13,16) if az[m].max()>9 else (.6,1.2,3,5,6)) if q*20<len(f)]; f=np.interp(np.arange(len(f)),[q*20 for q in k_],[np.median(f[int(q*20)-2:int(q*20)+3]) for q in k_]); r=np.full(m.shape,9.,'f4'); r[m]=x[m]-np.interp(az[m]*20,np.arange(len(f)),f); return r
fr=front(wing&(az<16.6)); k=wing&(az>2.2)&(az<16.2); mix(k,(222,225,228),np.where(k,np.clip((.16-fr)/.02+.5,0,1),0)); line(k,abs(fr-.52-.10*(az<5.5)),.008,.45)
for q in (5.6,8.1,10.6,13.1,15.4): line(k&(fr<.56),abs(az-q),.007,.5)
fh=front(is_('^hstab$')); k=is_('^hstab$'); mix(k,(206,209,213),np.where(k,np.clip((.11-fh)/.02+.5,0,1),0))
# --- edges of everything that moves on wings and tail
def edge(rx,w,a,c=(110,114,120)):
    for i,n in enumerate(names):
        if not re.search(rx,n): continue
        m=ID==i
        if not m.any(): continue
        ys,xs=np.nonzero(m); b=(slice(max(0,ys.min()-9),ys.max()+10),slice(max(0,xs.min()-9),xs.max()+10)); g=Image.fromarray((m[b]*255).astype('u1')); inn=np.asarray(g.filter(ImageFilter.MinFilter(2*w+1)))>0; r=m[b]&~inn; q=img[b]; q[r]=q[r]*(1-a)+np.array(c,'f4')*a
edge('^spoiler|^aileron|^flap[LR]',2,.42); edge('^elevator',2,.35); edge('^rudder$',2,.38)
# --- engines
CY,CZ=-4.01626,5.536; rad=np.hypot(y-CY,az-CZ); nac=is_('^nacelle|reverser$'); inn=nac&((Nm[...,1]*(y-CY)+np.sign(z)*Nm[...,2]*(az-CZ))<0); e=x+7.31
put(inn,(150,153,157)); lip=nac&(e<.30+.06*(rad>1.0)); put(lip,METAL); line(nac&~lip&~inn,abs(e-.36),.007,.4); line(nac&~inn,abs(e-1.55),.007,.35); line(nac&~inn,abs(e-2.40),.010,.55); line(nac&~inn&(y<CY-.6),abs(az-CZ),.007,.4)
put(is_('^engine[LR]$'),(74,75,78)); k=is_('^engine[LR]$')&(e>3.2); put(k,(128,126,124)); put(is_('^enginefix'),(232,234,236))
fan=is_('^fan[LR]$'); put(fan,(62,64,68)); mix(fan,(28,29,31),np.where(fan,np.clip((.42-rad)/.25,0,1)*.7,0)); put(fan&(abs(Nm[...,0])<.35),(128,131,136))
sp=is_('^spinner'); put(sp,(58,60,64)); an=np.arctan2(y-CY,np.where(z>0,az-CZ,CZ-az)); t=np.where(sp,(an/(2*np.pi)+.5-rad/.27*.75)%1,9); put(sp&(t<.17)&(rad>.05)&(rad<.24),(236,237,238))
# --- wheels and legs
put(is_('^gear[FLR][UD]'),(226,229,232)); put(is_('^gear[LR]door'),(214,217,220))
for n,(cx,cy) in dict(wheelF=(-13.95034-DA,-5.27204),wheelL=(-.98942,-5.20529),wheelR=(-.98942,-5.20529)).items():
    m=is_('^%s$'%n); q=np.hypot(x-cx,y-cy); R=.335 if n=='wheelF' else .535; put(m,(40,40,42)); h=m&(q<R*.60); put(h,(186,189,192)); put(h&(q>R*.53),(120,123,127)); put(h&(q<R*.16),(110,112,116))
k=is_('^gear[FLR][UD]|^wheel'); img[k]*=AO[k][:,None].clip(.45,1.05)**.4
k=sk|fa

# colour runs on past the edges of every part, so that no other colour shows at a joint
m=ok.copy(); a=img; a[~m]=0
for _ in range(10):
    t=np.zeros_like(a); c=np.zeros(m.shape,'f4')
    for d in ((0,1),(0,-1),(1,0),(-1,0)): r=np.roll(m,d,(0,1)); t+=np.roll(a,d,(0,1))*r[...,None]; c+=r
    f=~m&(c>0); a[f]=t[f]/c[f][:,None]; m|=f
a[~m]=200; Image.fromarray(a.round().clip(0,255).astype('u1')).save(H+'dev/a220/%s_Default.png'%T); print(T,'painted',round(ok.mean(),3))
if len(sys.argv)>2: np.savez_compressed(sys.argv[2],X=Xm,ID=ID,names=names)
