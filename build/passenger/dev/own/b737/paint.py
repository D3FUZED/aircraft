# Paint sheets (4096) for the 737-700, 737-800 and 737-900 shapes, drawn from the position of every sheet point on the aircraft (geom.py). White aircraft, joints, doors, windows, marks: own drawing. Colours of Alaska, United and KLM: carried over from FlightGear's background aircraft (fgdata AI/Aircraft/738 and 739, GPL v2; KLM by Gooneybird) by art_*.py, waves.py, curves.py, signs.py.
# usage: paint.py [name ...]   names: see JOBS below -> <this folder>/<name>.png
import sys,os,math; H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H)
import numpy as np
from PIL import Image,ImageFilter
import geom,signs,curves,waves,art_small,art_alaska,art_united,art_globe
N=4096; MAXENG=('b738_Default','b738_Tuifly','b738_AlaskaAirlines','b738_UnitedAirlines'); WHITE=(230,230,230); DOORS=('doorLF','doorLR','doorRF','doorRR'); CARGO=('cargodoorF','cargodoorR'); EXITS=('EexitLF','EexitLR','EexitRF','EexitRR','EexitLH','EexitRH')
NAVY=art_alaska.PAL[1]; AGREY=art_alaska.PAL[5]; UBLUE=art_united.BLUE; UGREY=(200,200,200); KBLUE=(0,164,226); KDARK=(0,65,130)
FGY=lambda y:np.interp(y,[0,1.2,3.65,5.15,12.5],[.05,1.32,3.83,5.35,12.33]) # height on our aircraft -> height on the background 737-900
Y8=lambda y:np.interp(y,[0,1.2,3.65,5.15,12.5],[.05,1.33,3.844,5.37,12.38]) # the same for the 737-800
class Sheet:
    def __init__(s,t):
        g=geom.build(t); s.t=t; s.ys,s.xs=g['ys'].astype(int),g['xs'].astype(int); s.P=g['P']; s.N=g['N']; s.o=g['o']; s.names=list(g['names']); s.x,s.y,s.z=s.P.T; s.sd=np.where(s.x<0,-1,1); fin=s.part('vstab','rudder'); s.sd[fin]=np.where(s.N[fin,0]<0,-1,1); s.c=np.full((len(s.ys),3),230.,'f4')
        s.back,s.mid={'b737':(-5.829,-3.021),'b738':(0.,0.),'b739':(2.543,1.52)}[t] # how much further back the tail and the wing sit than on the 737-800
        M=np.zeros((N,N),bool); M[g['ys'][g['inside']],g['xs'][g['inside']]]=True; d=np.zeros((N,N),'u1'); e=~M
        for i in range(1,9): # distance from the edge of the piece, in sheet points
            e=e|np.roll(e,1,0)|np.roll(e,-1,0) if i%2 else e|np.roll(e,1,1)|np.roll(e,-1,1); e=e|(np.roll(e,1,1)|np.roll(e,-1,1) if i%2 else np.roll(e,1,0)|np.roll(e,-1,0)); d+=~e
        s.rim=np.where(g['inside'],d[s.ys,s.xs].astype('i2'),-1) # 0: the outermost point
        s.body=np.nonzero(s.part('fuselage','lhfairing','rhwtobfairing','lhngdoor','rhngdoor',*DOORS,*CARGO,*EXITS))[0]; s.skin=np.nonzero(s.part('fuselage','lhfairing','rhwtobfairing'))[0]; s.fin=np.nonzero(fin)[0]; s.eng=np.nonzero(s.part('engnose.001','lreverserib_1'))[0]
        s.wup=np.nonzero(s.part('lhwinglet.002','rhwinglet.002'))[0]; s.wdn=np.nonzero(s.part('lhwinglet.001','rhwinglet.001'))[0]; s.nose=np.nonzero(s.part('lhngdoor','rhngdoor'))[0]
        for q in (s.wup,s.wdn): s.chord(q)
    def part(s,*n): return np.isin(s.o,[s.names.index(k) for k in n if k in s.names])
    def chord(s,q): # place on a winglet: share of the height, distance behind the front edge and share of the depth
        if not hasattr(s,'h'): s.h=np.zeros(len(s.ys),'f4'); s.fr=s.h.copy(); s.ch=s.h.copy()
        for sg in(-1,1):
            m=q[s.x[q]*sg>0]; y,z=s.y[m],s.z[m]; ok=s.rim[m]>=0; y0,y1=y[ok].min(),y[ok].max(); g=np.linspace(y0,y1,40); g=g[(g>y0+.25*(y1-y0))&(g<y0+.9*(y1-y0))] if s.part('lhwinglet.002','rhwinglet.002')[m[0]] else g[(g>y0+.08*(y1-y0))&(g<y0+.75*(y1-y0))]
            L=[]
            for f in(np.min,np.max): e=np.array([f(z[ok&(np.abs(y-v)<.02)]) for v in g]); c=np.polyfit(g,e,1); r=np.abs(np.polyval(c,g)-e); c=np.polyfit(g[r<=np.median(r)*2+.004],e[r<=np.median(r)*2+.004],1); L.append(np.polyval(c,y)); print('winglet edge',sg,'off the straight line',round(float(r.max()),3))
            A,B=L; s.h[m]=(y-(1.4*(17.42-np.abs(s.x[m])).clip(0,None) if y1>4.5 else 0)-y0)/(y1-y0); s.fr[m]=z-A; s.ch[m]=(z-A)/(B-A)
    def on(s,i,cov,col): cov=np.asarray(cov,'f4')[:,None]; s.c[i]=s.c[i]*(1-cov)+np.asarray(col,'f4')*cov
    def ink(s,i,cov,a,dark=(72,74,80),light=(150,162,182)): # a line: dark on light paint, light on dark paint
        k=np.nonzero(cov>.004)[0]; i=i[k]; c=s.c[i]; L=(c@np.array([.3,.59,.11],'f4'))[:,None]; w=((L-50)/50).clip(0,1); T=np.array(dark,'f4')*w+np.array(light,'f4')*(1-w); q=(cov[k]*a)[:,None]*(.55+.45*w); s.c[i]=c*(1-q)+T*q
    def near(s,i,z0,z1,y0,y1,side=0): m=(s.z[i]>z0)&(s.z[i]<z1)&(s.y[i]>y0)&(s.y[i]<y1); return i[m&(s.sd[i]==side) if side else m]
    def save(s,name,fill=WHITE,lip=(200,203,208)):
        im=np.empty((N,N,3),'u1'); im[:]=np.array(fill,'u1'); im[s.ys,s.xs]=s.c.round().clip(0,255).astype('u1')
        if name in MAXENG: k=s.eng; b=np.asarray(Image.fromarray(im).filter(ImageFilter.GaussianBlur(2.2))); im[s.ys[k],s.xs[k]]=b[s.ys[k],s.xs[k]] # the 737 MAX takes single points of these engine covers, one in about six: softened to that grain, else edges come out as steps
        im[N-14:,:14]=lip; Image.fromarray(im).save(f'{H}/{name}.png',compress_level=6); print(name,flush=True)
def band(d,half,aa): return ((half-np.abs(d))/aa+.5).clip(0,1)
def rrect(u,v,w,h,r): return np.hypot(np.maximum(np.abs(u)-w/2+r,0),np.maximum(np.abs(v)-h/2+r,0))-r+np.minimum(np.maximum(np.abs(u)-w/2+r,np.abs(v)-h/2+r),0) # distance to a rounded box, negative inside
def poly(p,z,y): # distance to a convex outline, negative inside
    c=p.mean(0); d=np.full(len(z),9.); ins=np.ones(len(z),bool)
    for a,b in zip(p,np.roll(p,-1,0)):
        e=b-a; l=np.hypot(*e)
        if l<1e-6: continue
        t=(((z-a[0])*e[0]+(y-a[1])*e[1])/l**2).clip(0,1); d=np.minimum(d,np.hypot(z-a[0]-t*e[0],y-a[1]-t*e[1])); n=(z-a[0])*e[1]-(y-a[1])*e[0]; n0=(c[0]-a[0])*e[1]-(c[1]-a[1])*e[0]; ins&=n*n0>=0
    return np.where(ins,-d,d)
def write(s,i,sg,z0,y0,col,side=0,mirror=True): # a sign on both sides, readable on both; z0: its front end on the aircraft
    for sd in ((-1,1) if not side else (side,)):
        k=s.near(i,z0-.05,z0+sg.w+.05,y0-sg.base-.05,y0-sg.base+sg.h+.05,sd); u=s.z[k]-z0 if sd<0 else z0+sg.w-s.z[k]; s.on(k,sg.at(u,s.y[k]-y0+sg.base),col)
def flag(s,i,f,z0,y0,w,h,turn=True): # the front of the flag at z0
    for sd in(-1,1):
        k=s.near(i,z0-.02,z0+w+.02,y0-.02,y0+h+.02,sd); u=s.z[k]-z0; c,a=f(u,s.y[k]-y0,w,h); s.on(k,a,c)
def sheet9(s,i,join=True): # places in the left sheet of the background 737-900; on the fin its front and rear edge fall on ours
    y=s.y[i]; px=(s.z[i]+(3.0 if s.t=='b738' else .457)+1)/44.2*1024-.5; py=(1-(FGY(y)+29.4)/44.2)*1024-.5; f=s.part('vstab','rudder')[i]; k=s.fin[s.rim[s.fin]>=0]; g=np.linspace(7.2,11.9,40); L=[]
    for q in(np.min,np.max): L.append(np.polyfit(g,[q(s.z[k][np.abs(s.y[k]-v)<.02]) for v in g],1))
    z0,z1=np.polyval(L[0],y),np.polyval(L[1],y); a=952.6-.8667*(py-70); b=996.5-.2917*(py-70); t=(s.z[i]-z0)/(z1-z0); q=np.where(t>0,a+t*(b-a),a+(s.z[i]-z0)*1024/44.2); w=np.maximum((t/.3).clip(0,1),((y-5.15)/.8).clip(0,1)) if join else 1.; return np.where(f,q*w+px*(1-w),px),py # at the foot of the fin it runs over into the body without a step
# ---- colours ----
def alaska(s,num=None,reg=None):
    i=np.concatenate([s.body,s.fin,np.nonzero(s.part('geardoor','geardoorrh'))[0]]); px,py=sheet9(s,i); s.c[i]=waves.waves(waves.load(),px,py,art_alaska.PAL,art_alaska.ORDER,.24)
    for sd,f in((-1,'L'),(1,'R')):
        A=np.load(f'{H}/cache/alaska_{f}.npy',mmap_mode='r'); m=np.nonzero((px>855)&(py<235)&(s.sd[i]==sd)&(np.abs(s.x[i])<.45))[0]; w=((px[m]-855)/2).clip(0,1); s.on(i[m],w,sample(A,(px[m]+.5)*3-.5,(py[m]-39.5)*3-.5))
    R=art_small.load(); k=s.eng; x,y=engplace(s,k); s.c[k]=art_small.paint(R['eng'],x,y,1.5) # soft edges: the 737 MAX reads this point by point
    k=s.wup; y=125-(s.h[k]-.10)*104; le=513-(y-21)*.849; te=506-(y-75.5)*.507; s.c[k]=art_small.paint(R['wl'],le+s.ch[k].clip(0,1)*(te-le),y,.15); s.on(k,((.10-s.h[k])/.006+.5).clip(0,1),NAVY); s.c[s.wdn]=NAVY # the waves start a little above the foot: the bend to the wing gets only a few points of the finished picture and must be of one colour
    k=s.body; T=signs.alaska(); write(s,k,T,5.29+.33,40.895*(1-278/1024)-28.153-.2,NAVY)
    if reg: g=signs.text(reg,.27,'interb',space=.09); write(s,k,g,25.85+s.back,4.13,NAVY); flag(s,k,signs.usflag,25.85+g.w+.3+s.back,4.12,.52,.29)
    if num: number(s,num,.29,NAVY,'interb')
def united(s,num=None,reg=None):
    A=curves.united('738'); k=s.body; z=s.z[k] if s.t=='b738' else np.interp(s.z[k],[0,14.9,15.92,17.1,18.1,50],[0,14.9,16.5,16.5,18.1,50]); z=z-s.back*np.interp(z,[12,30],[0,1]); y=Y8(s.y[k]); zz=z.clip(A['lo'],A['hi']); c=A['line'](zz); d=(A['line'](zz+.05)-A['line'](zz-.05))/.1; n=np.sqrt(1+d*d); b=c-A['gap'](zz)
    s.on(k,((b-y)/n/.012+.5).clip(0,1),UGREY); s.on(k,band((y-c)/n,.052,.012),UBLUE); g=np.nonzero(s.part('geardoor','geardoorrh'))[0]; s.c[g]=UGREY
    i=s.fin; px,py=sheet9(s,i,False); G=np.load(f'{H}/cache/united_globe.npy',mmap_mode='r'); a=952.6-.8667*(py-70)-1.6*((s.y[i]-6.9)/.15).clip(0,1); s.on(i,((px-a)/.3/1.32+.5).clip(0,1),sample(G,(px+.5-art_globe.X0)*8-.5,(py+.5-art_globe.Y0)*8-.5)) # in front of the line of the leading edge the long foot of the fin stays white
    s.c[s.eng]=UBLUE; s.c[s.wup]=UBLUE; s.c[s.wdn]=UBLUE
    write(s,k,*((signs.united(1.10),6.93,3.33) if s.t=='b738' else (signs.united(1.03),6.5,3.36)),UBLUE) # on the 737-900 one window's width of the body shows the same piece of the sheet as the one before it (z 15.98..16.5 and 16.5..17.05): nothing may stand or slope there
    if reg: g=signs.text(reg,.25,'inters',space=.12); write(s,k,g,27.55+s.back,4.12,(62,64,70)); flag(s,k,signs.usflag,27.55+g.w+.28+s.back,4.11,.5,.27)
    if num: number(s,num,.29,(45,47,52),'interb')
def klm(s,num=None,reg=None):
    A=curves.klm(); k=s.body; z=(s.z[k]-s.back*np.interp(s.z[k],[6,26],[0,1])).clip(A['lo'],A['hi']); y=Y8(s.y[k]); top=lambda z:A['top'](z)-.115*np.exp(-((z-17.2)/6)**2); t=top(z); d=(top(z+.05)-top(z-.05))/.1; n=np.sqrt(1+d*d); b=A['band'](z); s.on(k,((y-t+b)/n/.012+.5).clip(0,1),KDARK); s.on(k,((y-t)/n/.012+.5).clip(0,1),KBLUE)
    i=s.fin; s.c[i]=WHITE; write(s,i,signs.klm(.83),34.1+s.back,7.05,KBLUE)
    i=s.eng; g=signs.klm(.30)
    for vw in(-1,1): m=i[np.sign(s.N[i,0])==vw]; u=s.z[m]-15.13-s.mid; u=u if vw<0 else g.w-u; s.on(m,g.at(u,s.y[m]-1.43),KBLUE)
    k=s.wup; g=signs.klm(.142); m=(np.abs(s.h[k]-.36)<.02)&(np.abs(s.ch[k]-.455)<.02); zc=np.median(s.z[k][m]); u=s.z[k]-zc+g.w/2
    lf=s.N[k,0]<0; u=np.where(lf,u,g.w-u); s.on(k,((.1-s.h[k])*2.26/.01+.5).clip(0,1),(203,203,203)); s.on(k,g.at(u,s.y[k]-3.58-.27*2.26),KBLUE); s.c[s.wdn]=(203,203,203)
    k=s.body; g=signs.klm(.43); write(s,k,g,6.2,3.92,WHITE); write(s,k,signs.text('Royal Dutch Airlines',.28,'inters',4.1),8.25,3.93,WHITE); write(s,k,signs.text('The Flying Dutchman',.17,'inters'),27.1+s.back,2.52,KDARK); write(s,k,signs.text('AIRFRANCE KLM',.075,'inters',space=.15),3.0,2.93,WHITE)
    if reg: g=signs.text(reg,.29,'inters',space=.05); write(s,k,g,27.2+s.back,4.03,WHITE); flag(s,k,signs.nlflag,27.2+s.back+g.w+.2,4.02,.5,.31); flag(s,k,signs.euflag,27.2+s.back+g.w+.88,4.02,.47,.31)
    if num: number(s,num,.28,KDARK,'interb')
TBLUE=(38,160,218); TPALE=(128,203,238); TNAVY=(12,40,82); TRED=(214,12,28)
def tui(s,num=None,reg=None): # both edges read off photos of PH-TFN (737 MAX 8) and D-ATYL (737-800), as places on the aircraft
    b=s.back; k=s.body; A=np.array(TUI_LOW); B=np.array(TUI_HIGH); z=s.z[k]; y=s.y[k]
    for q,col in((A,TBLUE),(B,TNAVY)):
        g=np.linspace(q[0,0],q[-1,0],800); v=np.interp(g,q[:,0],q[:,1]); w=np.hanning(31); w/=w.sum(); v=np.convolve(np.pad(v,15,'reflect',reflect_type='odd'),w,'valid'); t=np.interp(z,g,v); d=np.interp(z,g,np.gradient(v,g)); s.on(k,((y-t)/np.sqrt(1+d*d)/.012+.5).clip(0,1),col)
    s.c[s.fin]=TPALE; M=np.load(H+'/cache/tui_smile.npy'); write(s,s.fin,signs.Sign(M,M.shape[1]/3.3),34.5,6.12,TRED)
    M=np.load(H+'/cache/tui_title.npy'); h,w=M.shape; sl=.075; X,Y=np.meshgrid(np.arange(w+int(h*sl)),np.arange(h)); M=sample(M[...,None],X.ravel()-(h-1-Y.ravel())*sl,Y.ravel().astype(float))[:,0].reshape(X.shape); M[(X-(h-1-Y)*sl<0)|(X-(h-1-Y)*sl>w-1)]=0; write(s,k,signs.Sign(M,h/1.36),5.93,3.06,TRED)
    for n,(p,sd) in geom.outlines(s.t).items(): # a wide frame round each door, blue round the exits over the wing
        if n in CARGO: continue
        z0,z1,y0,y1=p[:,0].min(),p[:,0].max(),p[:,1].min(),p[:,1].max(); q=s.near(s.body,z0-.3,z1+.3,y0-.3,y1+.3,sd); q=q[s.part('fuselage')[q]]; d=poly(p,s.z[q],s.y[q]); s.on(q,band(d-.065,.038 if n in DOORS else .022,.012),WHITE if n in DOORS else TBLUE)
    i=s.eng; g=signs.text('TUI.COM',.36,'inter')
    for vw in(-1,1): m=i[np.sign(s.N[i,0])==vw]; u=s.z[m]-15.05-s.mid; u=u if vw<0 else g.w-u; s.on(m,g.at(u,s.y[m]-1.40+g.base),(38,44,66))
    if s.winglet=='blue': s.c[s.wup]=TPALE; s.c[s.wdn]=TPALE
    if reg: write(s,k,signs.text(reg,.33,'inters',space=.06),28.75+b,4.03,WHITE); write(s,k,signs.text('BOEING 737 MAX 8' if s.winglet=='white' else 'BOEING 737-800',.13,'interb',slant=.25),28.05+b,3.12,WHITE)
    if num: number(s,num,.29,(45,47,52),'interb')
TUI_LOW=((-.5,3.06),(0,3.0),(.5,2.92),(1.2,2.80),(2,2.68),(3,2.55),(4,2.47),(5,2.43),(6,2.43),(6.9,2.46),(7.7,2.53),(8.5,2.64),(9.3,2.78),(10.1,2.96),(10.95,3.16),(11.75,3.38),(12.6,3.61),(13.4,3.85),(14.2,4.08),(15,4.27),(15.85,4.42),(16.65,4.50),(17.45,4.54),(18.3,4.55),(19.1,4.53),(19.9,4.48),(20.7,4.38),(21.5,4.22),(22.35,4.01),(23.15,3.81),(23.95,3.55),(24.8,3.31),(25.6,3.10),(26.4,2.92),(27.2,2.79),(28.05,2.71),(28.85,2.66),(29.65,2.64),(30.5,2.64),(31.3,2.66),(32.1,2.70),(32.9,2.78),(33.75,2.91),(34.5,3.05),(35.4,3.25),(36.2,3.45),(37,3.65),(38.2,3.95),(39.5,4.2))
TUI_HIGH=((21,5.6),(22.2,5.3),(23.1,5.11),(23.95,4.97),(24.8,4.79),(25.6,4.56),(26.4,4.32),(27.2,4.09),(28.05,3.92),(28.85,3.82),(29.65,3.77),(30.5,3.75),(31.3,3.74),(32.1,3.76),(32.9,3.83),(33.75,3.94),(34.5,4.07),(35.4,4.23),(36.2,4.38),(37,4.5),(38.2,4.68),(39.5,4.85))
def number(s,t,cap,col,font): # on the nose wheel doors, upright when they hang open
    g=signs.text(t,cap,font); g_=signs.Sign(g.a,g.sc); k=s.nose; u=np.where(s.x[k]<0,s.z[k]-(3.52-g.w/2),3.52+g.w/2-s.z[k]); s.on(k,g_.at(u,np.abs(s.x[k])-.27+cap/2+g.base),col)
def sample(A,x,y): h,w=A.shape[:2]; x=x.clip(0,w-1.01); y=y.clip(0,h-1.01); i=x.astype(int); j=y.astype(int); f=(x-i)[:,None]; g=(y-j)[:,None]; i2=np.minimum(i+1,w-1); j2=np.minimum(j+1,h-1); return (np.asarray(A[j,i])*(1-f)+np.asarray(A[j,i2])*f)*(1-g)+(np.asarray(A[j2,i])*(1-f)+np.asarray(A[j2,i2])*f)*g
def engplace(s,k): z=13.58+(s.z[k]-s.mid-14.36)*(3.52/3.84); y=.67+(s.y[k]-.34)*(2.04/2.01); return (z+1.30)/18.602*1024-.5,(1-(y+4.384)/18.602)*1024-.5
# ---- own drawing: joints, doors, windows, marks ----
def details(s):
    B=s.skin; z,y=s.z[B],s.y[B]; F=B[s.part('fuselage')[B]]; b,m=s.back,s.mid; plug=lambda q:q+(m if 11<q<=23 else b if q>23 else 0); aa=.010
    for q in(5.98,8.52,12.33,14.1,22.05,25.6,28.78,33.1,35.7): s.ink(F,band(s.z[F]-plug(q),.004,aa),.30 if q not in(8.52,25.6) else .18)
    side=np.abs(s.N[F,0])>.25
    for q,z0,z1 in((4.60,4.2,33.1+b),(3.22,5.98,33.1+b),(2.28,3.2,30+b)): s.ink(F,band(s.y[F]-q,.004,aa)*side*(s.z[F]>z0)*(s.z[F]<z1),.20)
    top=s.N[F,1]>.75; s.ink(F,band(np.abs(s.x[F])-.62,.004,aa)*top*(s.z[F]>6)*(s.z[F]<27+b),.16); bot=s.N[F,1]<-.8; s.ink(F,band(np.abs(s.x[F])-.5,.004,aa)*bot*(s.z[F]>6)*(s.z[F]<30+b),.16)
    W=B[s.part('lhfairing','rhwtobfairing')[B]]
    for q in(15.35,16.75,18.6,20.4,21.8): s.ink(W,band(s.z[W]-q-m,.004,aa),.24)
    s.ink(W,band(s.y[W]-1.55,.004,aa)*(s.z[W]>15.35+m)*(s.z[W]<21.8+m),.2); s.ink(W,band(s.rim[W]-.6,1.2,1.)*(s.rim[W]>=0),.16)
    # nose cone with its lightning strips
    n_=F[s.rim[F]>=0]; tip=np.median(s.y[n_][s.z[n_]<s.z[n_].min()+.02]); q=s.near(F,-.1,1.4,0,9); s.ink(q,band(s.z[q]-1.02-(s.y[q]-tip)*.08,.005,aa),.45)
    r=np.hypot(s.x[q],s.y[q]-tip); an=np.arctan2(s.y[q]-tip,np.abs(s.x[q]))
    for a in(-38,-13,13,38): s.ink(q,band(r*np.sin(an-math.radians(a)),.006,aa)*(s.z[q]>.22)*(s.z[q]<.96)*(np.abs(an-math.radians(a))<.6),.22) # eight strips, run straight back from the tip
    # the frame of the cockpit glass, measured in space (seen from the side the front panes are almost edge-on)
    q=s.near(B,1.2,3.5,3.2,4.3); d=geom.far(s.P[q],geom.rimlines(s.t)); s.ink(q,((.024-d)/.012+.5).clip(0,1),.5,dark=(58,62,68),light=(120,126,136))
    # doors that open: a thin line on the cut, a scuff strip under the sill, small marks on the panel
    for k,(p,sd) in geom.outlines(s.t).items():
        z0,z1,y0,y1=p[:,0].min(),p[:,0].max(),p[:,1].min(),p[:,1].max(); q=s.near(s.body,z0-.3,z1+.3,y0-.3,y1+.3,sd); q=q[s.part('fuselage',k,'lhfairing','rhwtobfairing')[q]]; d=poly(p,s.z[q],s.y[q]); own=s.part(k)[q]
        if k in DOORS:
            s.ink(q,band(d,.008,.010),.62); e=s.z[q]-(z0+z1)/2; v=s.y[q]-y0; s.on(q,(~own)*(.5-rrect(e,v+.055,z1-z0+.10,.05,.02)/.010).clip(0,1)*.9,(150,154,160)); s.ink(q,(~own)*band(rrect(e,v+.055,z1-z0+.10,.05,.02),.004,.01),.5)
            o=q[own]; u=(s.z[o]-(z0+z1)/2)*-sd*-1; v=s.y[o]-y0; t=np.maximum(np.abs(u)*1.732+(v-.82)-.045-.045,-(v-.82)-.045); s.on(o,band(t,.006,.007)*.85,(196,60,58)) # red triangle, point up: pressure warning
            for n,w in((.70,.30),(.665,.22),(.63,.26)): s.on(o,((.5-(np.abs(u)-w/2)/.006).clip(0,1)*band(v-n,.006,.006))*.4,(110,112,118))
        elif k in CARGO:
            s.ink(q,band(d,.007,.010),.55); s.ink(q[own],(.5-rrect(s.z[q[own]]-(z0+z1)/2,s.y[q[own]]-y0-.16,.26,.075,.03)/.01).clip(0,1),.30); s.ink(q[own],band(rrect(s.z[q[own]]-(z0+z1)/2,s.y[q[own]]-y0-.16,.26,.075,.03),.004,.008),.5)
            q2=s.near(F,z1+.1,z1+.4,y0,y0+.6,sd); s.ink(q2,band(rrect(s.z[q2]-z1-.25,s.y[q2]-y0-.42,.2,.17,.03),.004,.01),.45)
        else:
            s.ink(q,band(d,.007,.010),.55); s.ink(q,(~own)*band(d-.045,.02,.01),.13)
            o=q[own]; s.on(o,(.5-rrect(s.z[o]-(z0+z1)/2,s.y[o]-y1+.055,.16,.035,.012)/.006).clip(0,1)*.8,(176,52,50))
    for k,v in geom.unlit(s.t).items():
        for x0,y0,z0,h,l in v: q=np.nonzero(s.part(k,'fuselage')&(np.sign(s.x)==np.sign(x0))&(np.abs(s.z-z0)<.3)&(np.abs(s.y-y0)<.35))[0]; d=rrect(s.z[q]-z0,s.y[q]-y0,l-.024,h-.024,.075); s.on(q,(.5-(d-.03)/.025).clip(0,1)*.55,(150,154,160)); s.on(q,(.5-d/.025).clip(0,1),(36,42,50)) # the same window as panes() in bake.py draws
    if s.t!='b738': # cabin windows are part of the shape here, their corners are cut straight: rounded with paint
        for p in geom.dark(s.t):
            x0,x1=p[:,0].min(),p[:,0].max(); z0,z1,y0,y1=p[:,2].min(),p[:,2].max(),p[:,1].min(),p[:,1].max()
            if not(abs((y0+y1)/2-3.65)<.05 and .2<z1-z0<.45 and y1-y0<.5 and z0>5.9): continue
            q=s.near(s.body,z0-.15,z1+.15,y0-.15,y1+.15,-1 if x0<0 else 1); d=rrect(s.z[q]-(z0+z1)/2,s.y[q]-3.65,.262,.352,.10); lum=s.c[q]@np.array([.3,.59,.11],'f4'); s.on(q,(.5-(d-.024)/.012).clip(0,1)*.45*((lum-90)/90).clip(0,1),(150,154,160));  s.on(q,(.5-d/.012).clip(0,1),(34,42,50))
        for sd in(-1,1)if s.t=='b739'else(): q=s.near(F,27.0,28.4,2.7,4.4,sd); d=rrect(s.z[q]-27.61,s.y[q]-3.46,.56,1.24,.09); s.ink(q,band(d,.006,.01),.42)
    marks(s,F,plug)
    # fin
    i=s.fin; yb=np.linspace(5.4,11.7,64)
    for n,f in(('rudder',np.min),('vstab',np.max)): # the hinge line, on both pieces along their own edge
        k=np.nonzero(s.part(n))[0]; r=k[s.rim[k]>=0]; zb=np.array([f(s.z[r][np.abs(s.y[r]-q)<.02]) for q in yb]); C=np.polyfit(yb,zb,1); ok=np.abs(np.polyval(C,yb)-zb)<.05; C=np.polyfit(yb[ok],zb[ok],1); s.ink(k,band(s.z[k]-np.polyval(C,s.y[k]),.013,.010)*(s.y[k]<11.75),.42)
    v=i[s.part('vstab')[i]]; yb=np.linspace(6.9,12.1,60); vi=v[s.rim[v]>=0]; le=np.array([s.z[vi][np.abs(s.y[vi]-q)<.03].min() for q in yb]); C2=np.polyfit(yb,le,1); fr=s.z[v]-np.polyval(C2,s.y[v]); s.ink(v,band(fr-.34,.004,.01)*(s.y[v]>6.9)*(s.y[v]<12.2),.28); s.on(v,((.05-fr)/.05).clip(0,1)*(s.y[v]>6.9)*(s.y[v]<12.2)*.55,(196,200,206))
    s.ink(i,band(s.y[i]-12.2,.004,.01),.3); s.ink(v,band(s.y[v]-9.05,.004,.01)*(fr>.34),.16)
    # engine covers (lines wide and soft: the 737 MAX takes its covers from this sheet point by point, thin lines would break up)
    k=s.eng; e=s.z[k]-m; y=s.y[k]; ea=.014; hw=.010; s.ink(k,band(e-15.02,hw,ea),.24); s.ink(k,band(y-2.29,hw,ea)*(e>15.02),.14); s.ink(k,band(y-.50,hw,ea)*(e>15.02),.22)
    for q in(15.35,15.75,16.15): s.ink(k,(.5-rrect(e-q,y-.55,.10,.045,.012)/ea).clip(0,1),.28)
    s.ink(k,band(rrect(e-15.60,y-.92,.24,.36,.05),hw,ea),.20); s.ink(k,band(np.hypot((e-17.35)/1.6,y-1.98)-.075,hw,ea),.24); s.ink(k,(.5-rrect(e-17.1,y-1.05,.16,.10,.03)/ea).clip(0,1),.13)
    for q,v_,w in((15.45,1.88,.18),(16.95,1.62,.18)): s.ink(k,(.5-rrect(e-q,y-v_,w,.05,.01)/ea).clip(0,1),.22)
    a=e-15.97; w=y-1.26; r=np.hypot(a,w); s.on(k,(.5-rrect(a,w,.26,.22,.02)/ea).clip(0,1),(230,230,230)); s.on(k,((.088-r)/ea+.5).clip(0,1),(196,32,38)); s.on(k,((.058-r)/ea+.5).clip(0,1),(236,236,236)); s.on(k,((.07-r)/ea+.5).clip(0,1)*band(a+w,.018,ea),(196,32,38))
    s.on(k,(.5-rrect(a,y-.86,.115,.58,.01)/ea).clip(0,1),(230,230,230)); s.on(k,(.5-rrect(a,y-.86,.05,.52,.01)/ea).clip(0,1),(196,32,38)) # with a white edge, else it is lost on dark paint
    k=np.nonzero(s.part('handle'))[0]; q=(s.ys[k]-s.ys[k].min())/max(1,np.ptp(s.ys[k])); s.c[k]=(205-70*np.abs(q-.35))[:,None]*np.array([1,1.01,1.03])
    # winglets: bare metal front edge
    k=s.wup; f=s.fr[k]; g=212+18*np.cos(((f/.11).clip(-.3,1)-.45)*3.6); s.on(k,((.10-f)/.035+.5).clip(0,1)*((s.h[k]-.16)/.03).clip(0,1),np.stack([g*.985,g*.995,g*1.0],1)) # soft, the finished picture is coarse here
    s.ink(k,band((s.h[k]-.115)*2.26,.004,.010),.25); s.ink(k,band((s.h[k]-.955)*2.26,.004,.008)*(s.fr[k]>.12),.2)
    k=np.nonzero(s.part('rhwinglet.002')&(s.xs<609)&(s.ys>3218)&(s.ys<3242))[0]; s.c[k]=(200,203,208) # the light at the rear tip of the winglet; the bare metal lip of the 737-800 engine takes its colour from this spot in the finished picture
    k=np.nonzero(s.part('geardoor','geardoorrh'))[0]; s.ink(k,(s.rim[k]>=0)*(2.5-s.rim[k]).clip(0,1),.35)
    k=s.nose; s.ink(k,(s.rim[k]>=0)*(2.5-s.rim[k]).clip(0,1),.40); s.on(k,band(s.z[k]-4.26,.028,.006),(190,34,40))
def marks(s,F,plug):
    b=s.back
    def box(sd,z0,y0,w,h,r=.03,a=.45,fill=None,k=1): 
        q=s.near(F,z0-w,z0+w,y0-h,y0+h,sd); d=rrect(s.z[q]-z0,s.y[q]-y0,w,h,r)
        if fill is not None: s.on(q,(.5-d/.010).clip(0,1)*k,fill)
        s.ink(q,band(d,.004,.010),a); return q
    def disc(sd,z0,y0,r,a=.5,fill=None):
        q=s.near(F,z0-r-.05,z0+r+.05,y0-r-.05,y0+r+.05,sd); d=np.hypot(s.z[q]-z0,s.y[q]-y0)-r
        if fill is not None: s.on(q,(.5-d/.010).clip(0,1),fill)
        s.ink(q,band(d,.005,.010),a)
    def lines(sd,z0,y0,w,n,col=(120,122,128),a=.5):
        for j in range(n): q=s.near(F,z0-w,z0+w,y0-.3,y0+.3,sd); s.on(q,(.5-(np.abs(s.z[q]-z0)-w/2+(j%2)*.03)/.01).clip(0,1)*band(s.y[q]-y0+j*.034,.006,.008)*a,col)
    for sd in(-1,1):
        for q in(6.62,6.98): disc(sd,q,2.74,.055,.55,(206,209,213)); disc(sd,q,2.74,.014,.9)
        for a,c in((-.36,-.15),(.36,-.15),(-.36,.15),(.36,.15)): # corners round the plates that must stay clean
            q=s.near(F,6.2,7.4,2.4,3.1,sd); u=s.z[q]-6.8-a; v=s.y[q]-2.74-c; m1=(.5-rrect(u+np.sign(a)*.03,v,.07,.012,.004)/.008).clip(0,1); m2=(.5-rrect(u,v+np.sign(c)*.03,.012,.07,.004)/.008).clip(0,1); s.on(q,np.maximum(m1,m2)*.9,(190,45,45))
        for z0,y0 in((2.30,2.98),(2.36,2.72)): # air pressure probes: a plate with a short tube pointing forward
            q=s.near(F,z0-.3,z0+.3,y0-.1,y0+.1,sd); u,v=s.z[q]-z0,s.y[q]-y0; s.on(q,(.5-rrect(u-.05,v,.15,.055,.027)/.01).clip(0,1),(176,179,184)); s.on(q,(.5-rrect(u+.045,v-.006,.15,.024,.012)/.01).clip(0,1),(74,76,82))
        q=s.near(F,2.2,2.6,2.3,2.6,sd); s.on(q,(.5-(np.hypot(s.z[q]-2.40,s.y[q]-2.44)-.05)/.01).clip(0,1),(176,179,184)); s.on(q,(.5-rrect(s.z[q]-2.44,s.y[q]-2.44,.11,.022,.01)/.01).clip(0,1),(74,76,82)) # vane
        q=s.near(F,5.2,6.0,1.30,2.0,sd); s.on(q,band((s.z[q]-5.72+(s.y[q]-1.55)*.30)*.96,.020,.010)*(.5-(np.abs(s.y[q]-1.67)-.24)/.012).clip(0,1),(188,40,44)) # how far the nose wheels may be turned when the aircraft is towed
        disc(sd,2.62,2.62,.022,.7); lines(sd,5.24,2.52,.36,2,(130,132,138),.45)
        box(sd,4.05,1.66,.42,.30,.05,.34); box(sd,33.75+b,3.02,.34,.26,.04,.30); box(sd,36.3+b,3.72,.62,.30,.06,.30)
    box(1,2.98,1.92,.30,.27,.05,.5); lines(1,2.98,2.13,.24,2); box(1,8.9,1.95,.24,.24,.04,.4); disc(1,3.55,2.24,.03,.6,(88,150,96)); box(1,25.45+b,2.05,.2,.2,.03,.38)
    box(-1,9.35,1.62,.5,.42,.07,.3); disc(-1,24.9+b,1.98,.075,.45); disc(-1,25.3+b,1.98,.075,.45); box(-1,30.55+b,1.86,.30,.26,.04,.42); lines(-1,30.55+b,2.07,.24,2)
    q=box(-1,28.05+b,2.02,.42,.21,.09,.7,(96,99,104)); s.on(q,(.5-rrect(s.z[q]-28.05-b,s.y[q]-2.03,.34,.085,.04)/.01).clip(0,1),(168,171,176))
    q=F[(s.N[F,1]<-.6)&(np.abs(s.x[F])<.5)&(s.z[F]>6)&(s.z[F]<14)]
    for z0,w,h in((7.4,.55,.55),(12.9,.5,.36)): s.ink(q,band(rrect(s.z[q]-z0,s.x[q],w,h,.05),.004,.01),.4)
JOBS=dict(b737_Default=('b737',None,None,None),b737_KLM=('b737',klm,'GK','PH-BGK'),b737_UnitedAirlines=('b737',united,'0719','N13720'),b738_Tuifly=('b738',tui,'FF','PH-TFF'),b38m_Tuifly=('b738',tui,'FN','PH-TFN'),b738_Default=('b738',None,None,None),b738_AlaskaAirlines=('b738',alaska,'556','N556AS'),b738_UnitedAirlines=('b738',united,'0267','N37267'),b738_KLM=('b738',klm,'XZ','PH-BXZ'),b739_Default=('b739',None,None,None),b739_AlaskaAirlines=('b739',alaska,'268','N268AK'),b739_UnitedAirlines=('b739',united,'0848','N66848'),b38m_AlaskaAirlines=('b738',alaska,'801','N801AK'),b38m_UnitedAirlines=('b738',united,'7251','N27251'),b39m_AlaskaAirlines=('b739',alaska,'913','N913AK'),b39m_UnitedAirlines=('b739',united,'7519','N27519'))
if __name__=='__main__':
    S={}
    for n in (sys.argv[1:] or JOBS):
        t,f,num,reg=JOBS[n]
        if t not in S: S.clear(); S[t]=Sheet(t)
        s=S[t]; s.c[:]=230; s.winglet='white' if n[:4]=='b38m' else 'blue'
        if f: f(s,num,reg)
        details(s); s.save(n,lip=(200,203,208))
