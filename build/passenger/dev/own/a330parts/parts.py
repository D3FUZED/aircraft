# parts.py [wing tail gear flaptrack engine fans]: our own pictures of the A330's wings, tailplane, landing gear, flap track covers, pylons, exhaust and fans (wing.png, tail.png, gear.png, flaptrack.png, engine.png, fan_rr.png, fan_ge.png), one set for the -200 and the -300, in the layout of the model.
# Drawn only from the geometry (geo.py: which part a point belongs to and where it sits on the aircraft) and from plain facts (tyre and rim sizes, where a wing has slats, spoilers, walkway and tank covers); no other picture is read.
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np; from PIL import Image,ImageFilter
from geo import *
HERE=os.path.dirname(os.path.abspath(__file__))
def new(n,col): a=np.empty((n,n,3),'f4'); a[:]=col; return a
def put(a,m,col,al=1.): m=(np.asarray(m,'f4')*al)[...,None]; a[:]=a*(1-m)+np.asarray(col,'f4')*m
def dark(a,m,al): a*=1-(np.asarray(m,'f4')*al)[...,None]
def soft(m,r): return np.asarray(Image.fromarray((np.asarray(m,'f4').clip(0,1)*255).astype('u1')).filter(ImageFilter.GaussianBlur(r)),'f4')/255
def rim(m,r): return (soft(~m,r)*2).clip(0,1)*m # 1 at the edge of a part, 0 further in
def ln(d,w=.05): return np.exp(-(d/w)**2) # soft line, w: half width in metres
def step(d,w): return (.5-d/w).clip(0,1) # 1 where d<0, with a soft edge
def seams(I,r): # joints: where two parts meet in the sheet
    q=np.zeros(I.shape,bool); d=(I[:,1:]!=I[:,:-1])&(I[:,1:]>0)&(I[:,:-1]>0); q[:,1:]|=d; d=(I[1:]!=I[:-1])&(I[1:]>0)&(I[:-1]>0); q[1:]|=d; return (soft(np.asarray(Image.fromarray((q*255).astype('u1')).filter(ImageFilter.MaxFilter(3)))>0,r)*r).clip(0,1)
def bleed(a,on,n=20): # paint runs on past the edge of every part: point by point at first, then in steps of four points (small parts take in a wide strip around them when they are made smaller)
    if n==20 and len(a)>=1024: far,fon=a[2::4,2::4].copy(),on[2::4,2::4]&on[1::4,1::4]; far=bleed(far,fon,16).repeat(4,0).repeat(4,1)
    else: far=None
    a=a.copy(); on=on.copy()
    for _ in range(n):
        s=np.zeros_like(a); c=np.zeros(on.shape,'f4')
        for ax,d in((0,1),(0,-1),(1,1),(1,-1)): r=np.roll(on,d,ax); s+=np.roll(a,d,ax)*r[...,None]; c+=r
        f=~on&(c>0); a[f]=s[f]/c[f][:,None]; on|=f
    if far is not None: a[~on]=far[~on]
    return a
def stamp(a,u,v,col,r=9): n=len(a); x,y=int(u*n),int((1-v)*n); a[max(0,y-r):y+r+1,max(0,x-r):x+r+1]=col # parts that use one point of the sheet
def save(a,n,on=None,half=False,stamps=()):
    if half: a=(a[::2,::2]+a[1::2,::2]+a[::2,1::2]+a[1::2,1::2])/4; on=on[::2,::2]&on[1::2,::2]&on[::2,1::2]&on[1::2,1::2] if on is not None else None
    if on is not None: a=bleed(a,on)
    for s in stamps: stamp(a,*s)
    Image.fromarray(a.round().clip(0,255).astype('u1')).save(f'{HERE}/{n}'); print(n,a.shape[:2],flush=True)
def sel(t): return np.nonzero(TEX==t)[0]
def edge(names,far,up=None,cut=0,out=2): # front (far=0) or rear (far=1) edge of some parts by distance from the middle of the aircraft (cut=0, out=2), or lower edge by length (cut=2, out=1); up: only faces that look up
    k=np.nonzero(np.isin(O,names)&(TEX!='pw_extra.png'))[0]; p=P[k].copy(); n=np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]); p[:,:,0]=np.abs(p[:,:,0])
    if up is not None: p=p[(n[:,1]>0)==up]
    gx=np.arange(1,30,.1) if cut==0 else np.arange(-9,0,.1); gz=[]
    for x in gx:
        z=[]
        for i,j in((0,1),(1,2),(2,0)):
            a,b=p[:,i],p[:,j]; m=((a[:,cut]-x)*(b[:,cut]-x)<=0)&(np.abs(a[:,cut]-b[:,cut])>1e-6); z+=(a[m,out]+(x-a[m,cut])/(b[m,cut]-a[m,cut])*(b[m,out]-a[m,out])).tolist()
        gz.append((max if far else min)(z) if z else np.nan)
    gz=np.array(gz); g=~np.isnan(gz); return lambda v:np.interp(v,gx[g],gz[g])
like=lambda *w:[n for n in NAMES if n.startswith(w)]
SLATX=(12.55,15.35,18.15,20.95,23.75,26.4) # where one slat ends and the next begins
def wing():
    n=2048; X,N,I,_=raster(sel('wings_main.png'),n,n); a=new(n,(196,200,205)); on=I>0; x=np.abs(X[...,0]); z=X[...,2]; up=N[...,1]>=0; T=lambda *q:np.isin(I,ids(*q)); L=lambda d,w=.10:ln(d,w); f0=lambda v:np.interp(v,(3.9,9,10,28.6),(-6.62,-3.86,-3.39,6.38)) # line behind the slats
    skin=T('wing.in*','cylinder'); zr=np.interp(x,(3.9,9.3,19.3,28.3),(-.60,.22,3.72,7.20)); zf=f0(x); ch=np.maximum(zr-zf,.3); f=(z-zf)/ch
    V,U=np.meshgrid(1-(np.arange(n)+.5)/n,(np.arange(n)+.5)/n,indexing='ij'); low=skin&(V>.169+.675*U); top=skin&~low # the lower skin has the upper left half of the sheet
    # colours: grey box between the spars, lighter front and rear parts
    a[top]=(203,206,210); a[low]=(189,193,198)
    box=top*step(zf+.06-z,.14)*step(z-(zr-.14),.14)*step(3.72-x,.05)*step(x-28.15,.05); put(a,box,(170,175,181)); a[T('slat*')]=(208,211,215); a[T('spoiler*','box')]=(198,202,207); a[T('flap*')]=(197,201,206); a[T('aileron*')]=(202,206,210); a[T('LeftGearRodDoor','RightGearRodDoor')]=(216,219,222)
    m=low&(z<zf); a[m]=(205,208,212)
    # The finished picture has 12 points for a metre: slanting lines are drawn two points wide and soft, or they would look like stairs; lines along the flight direction can be thinner.
    # joints of the box above: a few across, square to the rear spar, two along it
    al=x+(z-zf)*.40; B=box>.5
    for q in(6.05,8.7,11.6,14.3,17.2,19.9,22.8,25.6): dark(a,B*L(al-q),.085)
    for q in(.33,.66): dark(a,B*L((f-q)*ch),.065)
    dark(a,top*L(z-zf-.02)*(x>3.9)*(x<28.4),.19); dark(a,top*L(z-(zr-.12))*(x>3.8)*(x<28.2),.12)
    # walkway: a dark line with round corners on the box
    e1=np.minimum(z-(zf+.42),(zr-.55)-z); e2=np.minimum(x-4.25,21.6-x); r=.6; c=(e1<r)&(e2<r); d=np.where(c,np.hypot(r-e1,r-e2)-r,-np.minimum(e1,e2)); put(a,B*np.exp(-((d+.05)/.11)**2),(84,88,94),.42)
    for q,w in((7.4,.52),(13.1,.40),(18.6,.55),(24.2,.45)): h=np.hypot(x-q,(f-w)*ch); dark(a,B*L(h-.13,.09),.13) # fuel caps and dipsticks
    m=T('slat*')|(low&(z<zf)); [dark(a,m*L(x-q,.055),.24) for q in SLATX] # slat ends
    # below: tank covers between the ribs, joints along the spars
    B=low&(z>zf+.1)&(z<zr-.1); dark(a,low*L(z-zf)*(x>3.8),.14); dark(a,low*L(z-(zr-.35))*(x>3.8)*(x<28),.09)
    for q in np.arange(4.75,27.5,.98):
        if abs(q-9.2)<.7: continue
        for w,s in((.36,1.),(.68,.82)):
            if w>.5 and q>19: continue
            h=np.hypot((x-q)/(.21*s),(f-w)*ch/(.31*s)); put(a,B*step(h-1,.45),(173,177,183),.70); dark(a,B*ln(h-1,.35),.09)
    for q in(7.7,10.9,15.8,20.4,25.1): dark(a,B*L(al-q),.07)
    for q,w in((6.6,.86),(12.4,.88),(23.3,.80)): h=np.maximum(np.abs(x-q)/.24,np.abs((f-w)*ch)/.11); put(a,B*step(h-1,.5),(78,82,88),.6) # small openings
    # flaps, spoilers, ailerons: edges, hinge line, actuators seen from below
    for g,s in((('spoiler*',),.28),(('flap*',),.18),(('aileron*',),.26),(('LeftGearRodDoor','RightGearRodDoor'),.15)):
        for q in ids(*g): m=I==q; dark(a,rim(m,3.2),s)
    ze=edge(like('flap.inner0','flap.outer0'),1)(x); m=T('flap*'); dark(a,m*L(ze-z-.42),.07)
    for q in(6.35,11.95,16.45): dark(a,m*L(x-q,.055),.10)
    m=T('aileron*'); [dark(a,m*L(x-q,.055),.11) for q in(21.1,22.6,25.0,26.6)]
    J=np.where(T('wing.in*'),1,np.where(T('cylinder'),2,0)); dark(a,on*seams(J,3.2),.17)
    dark(a,skin*L(x-28.42,.055),.16); m=T('LeftGearRodDoor','RightGearRodDoor'); dark(a,m*L(x-4.75,.055),.09) # tip, leg door
    save(a,'wing.png',on,stamps=((.772,.594,(46,49,54)),(0,0,(206,214,222)),(.962,.977,(205,208,212),4))) # walls and glass of the landing lamp in the wing root
def tail():
    n=1024; X,N,I,_=raster(sel('wings_tail.png'),n,n); a=new(n,(216,219,223)); on=I>0; x=np.abs(X[...,0]); z=X[...,2]; T=lambda *q:np.isin(I,ids(*q)); H=T('hstab'); E=T('elev*'); zf=edge(['hstab'],0)(np.clip(x,1.1,9.4)); zh=np.interp(x,(1.0,8.8),(24.28,27.30)); ch=np.maximum(zh-zf,.3); f=(z-zf)/ch
    a[on]=(216,219,223); nose=.36+.02*(9.4-x); put(a,H*step(z-zf-nose,.14)*step(x-8.72,.06),(182,186,191)); dark(a,H*ln(z-zf-nose,.10)*(x<8.72),.13); a[E]=(220,223,226) # bare metal nose
    zh=edge(like('elev'),0)(np.clip(x,1.05,8.75)); dark(a,(E|H)*ln(z-zh,.105)*(x>.98)*(x<8.82),.25); dark(a,(E|H)*ln(x-8.80,.055)*(z>zh),.26); dark(a,(E|H)*ln(x-1.02,.055)*(z>zh),.26)
    al=x+(z-zf)*.45
    for q in(2.6,4.4,6.0,7.7): dark(a,H*ln(al-q,.10)*(f>.1)*(f<1),.07)
    dark(a,H*ln((f-.62)*ch,.10)*(x<8.7),.06); dark(a,H*ln(x-8.72,.055)*(z<zh),.14)
    for q in(2.9,5.2,7.4): dark(a,E*ln(x-q,.055),.09)
    for q in(2.1,3.9,5.8,7.6): k=np.maximum(np.abs(x-q)/.13,np.abs(z-zh-.10)/.20); put(a,E*step(k-1,.4),(204,208,212),.7) # hinge covers
    save(a,'tail.png',on)
def wheel(a,U,V,cx,cy,ku,kv,R,lip,dish,holes,part,back=False): # tyre and rim, seen from the side; ku, kv: sheet units for one metre
    u=(U-cx)/ku; v=(V-cy)/kv; r=np.hypot(u,v); t=np.arctan2(v,u); m=(r<R*1.3)&part; q=np.zeros(r.shape+(3,),'f4'); q[:]=(35,36,38)
    def ring(r0,r1,c,al=1.,w=.012): k=((r-r0)/w+.5).clip(0,1)*((r1-r)/w+.5).clip(0,1)*al; q[:]=q*(1-k[...,None])+np.asarray(c,'f4')*k[...,None]
    ring(R*.90,R*1.4,(40,41,43)); ring(R*.865,R*.895,(24,25,27)); ring((R+lip)*.5-.012,(R+lip)*.5+.012,(43,44,47)); ring(lip,lip+.03,(21,22,24)) # shoulder, side wall, bead
    ring(-1,lip,(120,124,129)); ring(lip-.035,lip,(214,217,220)); ring(dish*.36,dish,(172,176,181)); ring(dish-.025,dish,(118,122,127))
    a0=2*np.pi/holes; tt=(t+a0*.3)%a0-a0/2; rm=dish*.72; s=dish*.15; h=np.hypot((r-rm)/s,rm*np.sin(tt)/(s*.85)); k=step(h-1,.3)[...,None]*(not back); q[:]=q*(1-k)+np.array((58,61,66),'f4')*k # cooling holes
    ring(-1,dish*.40,(130,134,139)); ring(-1,dish*.345,(200,203,207)); ring(-1,dish*.12,(140,144,149))
    if back: ring(-1,dish*.8,(92,95,100)); ring(dish*.42,dish*.50,(68,71,75)); ring(-1,dish*.33,(120,124,128)) # inner side: brake
    a[m]=q[m]
def lamp(a,U,V,cx,cy,ru,rv,on): # rim, glass, bright middle
    d=np.hypot((U-cx)/ru,(V-cy)/rv); m=(d<1.12)&on; put(a,m,(150,154,159)); put(a,m*step(d-.86,.05),(58,62,67)); put(a,m*step(d-.78,.05),(206,214,222)); put(a,m*step(d-.78,.05)*np.exp(-(d/.45)**2),(255,255,250),.95)
def gear():
    n=2048; k=sel('landing-gears.png'); k=k[np.argsort([('Wheel' in o) for o in O[k]],kind='stable')]; X,N,I,_=raster(k,n,n); a=new(n,(176,180,184)); on=I>0; T=lambda *q:np.isin(I,ids(*q)); y=X[...,1]; z=X[...,2]; x=np.abs(X[...,0])
    a[on]=(188,192,196)
    # main legs: painted light grey, joints as rings; bright piston; links and braces a little darker
    m=T('RGear'); a[m]=(200,203,207); [dark(a,m*ln(y-q,.03),.34) for q in(2.60,3.12,4.02)]; [put(a,m*ln(y-q,.04),(226,228,230),.8) for q in(2.70,3.95)]; dark(a,m*step(y-2.55,.03),.18); dark(a,m*step(4.42-y,.05),.14)
    m=T('LeftGearCompressor','RightGearCompressor'); a[m]=(186,190,194); put(a,m*step(1.36-y,.03),(224,227,231)); dark(a,m*ln(y-1.36,.03),.45); dark(a,m*ln(y-2.50,.03),.2)
    m=T('LeftGearCompressor1','RightGearCompressor1','LeftGearCompressor2','RightGearCompressor2'); a[m]=(178,182,186)
    m=T('LeftGearBaseRod','RightGearBaseRod'); a[m]=(184,188,192); zc=X[...,2]+.57; dark(a,m*ln(np.abs(zc)-.45,.03),.26); dark(a,m*ln(np.abs(zc)-.12,.03),.20); dark(a,m*step(np.abs(np.abs(zc)-.95)-.10,.03),.28); dark(a,m*(N[...,1]<-.5),.16)
    m=T('leftgear.hyd*','rightgear.hyd*'); a[m]=(172,176,181); put(a,m*step(np.abs(x-3.5)-.42,.04),(222,225,228)); [dark(a,m*ln(x-q,.03),.45) for q in(3.08,3.92,4.45)]
    m=T('fueldumpL','fueldumpR'); a[m]=(200,203,207)
    # nose leg
    m=T('NGearStrut'); a[m]=(222,225,229); dark(a,m*step(y-1.02,.03),.20); dark(a,m*ln(y-1.02,.025),.45); dark(a,m*ln(y-1.66,.025),.35)
    m=T('NGear'); a[m]=(200,203,207); [dark(a,m*ln(y-q,.025),.30) for q in(1.84,2.30,2.72,3.08)]; put(a,m*ln(y-2.38,.04),(226,228,230),.8); dark(a,m*(N[...,1]<-.5),.18)
    w=~np.isin(I,ids('NoseWheel','LeftWheel*','RightWheel*')); dark(a,rim(on&w,6)*w,.30) # every piece a little darker towards its edge
    V,U=np.meshgrid(1-(np.arange(n)+.5)/n,(np.arange(n)+.5)/n,indexing='ij')
    for l in((.604,.214,.0374,.075),(.5641,.073,.0374,.073),(.7104,.0434,.0236,.0434),(.7612,.0434,.0236,.0434),(.4038,.7271,.0108,.0217),(.4038,.7741,.0108,.0217)): lamp(a,U,V,*l,on&w)
    # wheels: tread with grooves, both sides, nose wheel
    W=np.isin(I,ids('LeftWheel*','RightWheel*')); m=W&(U>.236)&(V>.61); a[m]=(34,35,37); g=np.abs(((U-.2681)/.059)*1.5+.5)%.375; s=np.abs(U-.2681)/.0296; [dark(a,m*np.exp(-((s-q)/.045)**2),.5) for q in(.0,.30,.60)]
    wheel(a,U,V,.1177,.7643,.156,.314,.798,.452,.40,9,W&(U<.234)&(V>.52)); wheel(a,U,V,.2349,.4627,.156,.314,.798,.46,.415,9,W&(V<.61)&(U>.16),True)
    W=T('NoseWheel'); m=W&(V>.423); a[m]=(34,35,37); s=np.abs(V-.4744)/.0455; [dark(a,m*np.exp(-((s-q)/.045)**2),.5) for q in(.0,.30,.60)]
    wheel(a,U,V,.1147,.2432,.1475,.294,.638,.345,.29,8,W&(V<.423)); m=~on&(U>.150)&(U<.1635)&(V>.422)&(V<.527); a[m]=(34,35,37); on|=m; save(a,'gear.png',on) # rubber also in the gap beside the nose wheel's tread, or the bright rim next to it shines through
def flaptrack():
    n=1024; X,N,I,_=raster(sel('pw_extra.png'),n,n); a=new(n,(188,192,197)); on=I>0; V,U=np.meshgrid(1-(np.arange(n)+.5)/n,(np.arange(n)+.5)/n,indexing='ij'); s=(U-.255)*6.9 # about metres from the rear tip
    a[on]=(190,194,199); lo=(.36-V)/.29; a*=(1.03-.10*lo.clip(0,1))[...,None]; put(a,on*step(s-.17,.03),(150,48,44)); dark(a,on*ln(s-.17,.03),.2) # small red mark on the rear tip
    for q,w in((.78,.16),(2.05,.18),(2.95,.14),(3.28,.42),(4.05,.12)): dark(a,on*ln(s-q,.035),w)
    h=np.maximum(np.abs(s-2.5)/.20,np.abs(V-.20)/.020); dark(a,on*step(np.abs(h-1)-.12,.1),.13); dark(a,on*ln((V-.115)/.29*1.3-.02*s,.03)*(s>.8)*(s<3.2),.12)
    save(a,'flaptrack.png',on,stamps=((.25,.979,(224,227,230)),))
EX,EY,EZ=9.31,3.09,-7.86 # axis and fan of the engine
def engine():
    n=1024; X,N,I,_=raster(sel('ge_extra.png'),n*2,n*2); a=new(n*2,(150,152,155)); on=I>0; T=lambda *q:np.isin(I,ids(*q)); y=X[...,1]; z=X[...,2]; x=np.abs(X[...,0]); th=np.arctan2(y-2.93,x-9.41)
    m=T('rr.pylon*','ge.pylon*'); a[m]=(203,206,210); U=(np.arange(n*2)+.5)[None,:]/(n*2)+np.zeros((n*2,1)); V=1-U.T; line=np.maximum(.592,.592+(U-.773)*1.2157)+.066 # the lower edge runs flat, then up to the wing
    d=np.maximum(V-line,.606+(V-.592)*.45-U); hot=m*step(d,.004); put(a,hot,(150,144,136)); dark(a,m*np.exp(-(d/.0035)**2),.26) # bare metal above the hot exhaust
    for q,w in((-6.9,.16),(-5.9,.20),(-4.75,.16),(-3.4,.20),(-2.15,.16),(-.95,.14)): dark(a,(m*(1-hot))*ln(z-q,.03),w)
    dark(a,m*ln(y-4.62-.03*z,.03)*(z>-4.75)*(z<-.95),.14)
    for q,v in((-5.35,4.62),(-2.8,4.36)): h=np.maximum(np.abs(z-q)/.24,np.abs(y-v)/.10); dark(a,m*step(np.abs(h-1)-.14,.1),.17) # covers
    for q in(-6.42,-6.30,-6.18): h=np.maximum(np.abs(z-q)/.035,np.abs(y-4.62)/.07); put(a,m*step(h-1,.3),(84,88,94),.8) # cooling slots
    streak=(np.sin(th*17)+.7*np.sin(th*41+1)+.5*np.sin(th*7+2))*.018
    m=T('ge.nozzle*','ge.exhaust0','ge.exhaust1'); g=((U-.070)/.045).clip(0,1)[...,None]; g=np.where(U[...,None]>.5,0,g*g*(3-2*g)); c=np.array((176,178,181))*(1-g)+np.array((128,121,113))*g; a[m]=(c*(1+(1+.6*g)*streak[...,None]))[m] # core cover: bright metal that turns brown towards the hot end; both parts share a strip of the sheet, so the colour follows the sheet
    dark(a,m*np.exp(-((U-.060)/.0016)**2),.30); dark(a,m*np.exp(-((U-.126)/.0016)**2),.28); dark(a,m*step(.158-U,.002)*(U<.5),.25)
    m=T('ge.exhaust'); g=((z+3.35)/1.65).clip(0,1)[...,None]; c=np.array((112,106,100))*(1-g)+np.array((134,127,118))*g; a[m]=(c*(1+1.6*streak[...,None]))[m]; dark(a,m*ln(z+2.75,.03),.28)
    save(a,'engine.png',on,half=True)
def fan(t,o,name,style):
    n=1024; X,N,I,_=raster(sel(t),n,n); a=new(n,(40,42,46)); on=I>0; T=lambda *q:np.isin(I,ids(*q)); V,U=np.meshgrid(1-(np.arange(n)+.5)/n,(np.arange(n)+.5)/n,indexing='ij')
    b=T('fan0','fan1'); v=((V-.672)/.325).clip(0,1); a[b]=(np.array((104,107,112))*(1-v[...,None])+np.array((74,77,83))*v[...,None])[b] # blade: root to tip
    F=np.array([[U[r][b[r]].min(),U[r][b[r]].max()] if b[r].any() else (0,1) for r in range(n)]); w=(U-F[:,:1])/np.maximum(F[:,1:]-F[:,:1],1e-3); put(a,b*step(w-.16,.08),(158,162,168),.85); dark(a,b*step(.80-w,.1),.18) # bright front edge
    k=np.nonzero((TEX==t)&np.isin(O,('fan.cone0',))&(np.arange(len(O))<(OLD if style else 10**9)))[0]; s=S[k].reshape(-1,2); cu,cv=[(s[:,i].min()+s[:,i].max())/2 for i in(0,1)]; R=(np.ptp(s[:,0])+np.ptp(s[:,1]))/4; u,v=(U-cu)/R,(V-cv)/R; r=np.hypot(u,v); th=np.arctan2(v,u)
    q=(r<1.35)&~b; c=new(n,(42,45,50)); put(c,step(np.abs(r-.93)-.03,.03),(70,74,80)); e=((th/(2*np.pi))+(.08 if style else .55))%1
    if style: # Trent: one broad comma
        p=e; rr=.16+.44*p; put(c,step(np.abs(r-rr)-(.035+.10*np.sin(np.pi*np.minimum(1,p*1.02))),.03)*(p<.93),(236,238,240))
    else: # CF6: a thin spiral, one and a half turns
        for j in(0,1): p=(e+j)/1.5; put(c,step(np.abs(r-(.10+.66*p))-(.03+.030*p),.03)*(p<1),(232,234,236))
    a[q]=c[q]; save(a,name,on|(r<1.25),stamps=((.075,.928,(38,40,44),14),))
def fans(): fan('rr_fan.png','rr','fan_rr.png',1); fan('ge_fan.png','ge','fan_ge.png',0)
if __name__=='__main__':
    for n in sys.argv[1:] or ['wing','tail','gear','flaptrack','engine','fans']: globals()[n]()
