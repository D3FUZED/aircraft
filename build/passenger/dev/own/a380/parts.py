# parts.py [wing tail gear extra fan]: our own pictures of the A380's wings, tailplanes, landing gear, engine parts and fan centre (wing.png, tail.png, landing-gears.png, extra.png, rr_fan.png), in the layout of the model.
# Drawn only from the geometry (geo.py: which part a point belongs to and where it sits on the aircraft) and from plain facts (tyre and rim sizes, where a wing has slats, spoilers and tank covers); no other picture is read.
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np; from PIL import Image,ImageFilter
from geo import *
HERE=os.path.dirname(os.path.abspath(__file__)); K=2 # drawn twice as large, then halved
def new(w,h,col): a=np.empty((h*K,w*K,3),'f4'); a[:]=col; return a
def put(a,m,col,al=1.): m=(np.asarray(m,'f4')*al)[...,None]; a[:]=a*(1-m)+np.asarray(col,'f4')*m
def dark(a,m,al): a*=1-(np.asarray(m,'f4')*al)[...,None]
def big(m,k,f=ImageFilter.MaxFilter): return np.asarray(Image.fromarray((m*255).astype('u1')).filter(f(k)))>0
def seams(I,k=3): # joints: where two parts meet in the sheet
    q=np.zeros(I.shape,bool); d=(I[:,1:]!=I[:,:-1])&(I[:,1:]>0)&(I[:,:-1]>0); q[:,1:]|=d; d=(I[1:]!=I[:-1])&(I[1:]>0)&(I[:-1]>0); q[1:]|=d; return big(q,k)
def bleed(a,on,n=24): # paint runs on past the edge of every part
    a=a.copy(); on=on.copy()
    for _ in range(n):
        s=np.zeros_like(a); c=np.zeros(on.shape,'f4')
        for ax,d in((0,1),(0,-1),(1,1),(1,-1)): r=np.roll(on,d,ax); s+=np.roll(a,d,ax)*r[...,None]; c+=r
        f=~on&(c>0); a[f]=s[f]/c[f][:,None]; on|=f
    return a
def soft(m,r): return np.asarray(Image.fromarray((np.asarray(m,'f4')*255).astype('u1')).filter(ImageFilter.GaussianBlur(r)),'f4')/255
def save(a,n,on=None):
    a=(a[::2,::2]+a[1::2,::2]+a[::2,1::2]+a[1::2,1::2])/4
    if on is not None: a=bleed(a,on[::2,::2]&on[1::2,::2]&on[::2,1::2]&on[1::2,1::2])
    Image.fromarray(a.round().clip(0,255).astype('u1')).save(f'{HERE}/{n}'); print(n,flush=True)
def sel(t,*ex): return np.nonzero(np.isin(TEX,t))[0]
WINGS=[f'wing_{k}.png' for k in 'abcdefg']
def corners(names): p=P[np.isin(O,names)].reshape(-1,3); return {(round(abs(float(q[0])),2),round(float(q[2]),2)) for q in p}
def shared(a,b): # line between two groups of parts: the corners that both have, by distance from the middle of the aircraft
    d={}; [d.setdefault(x,[]).append(z) for x,z in corners(a)&corners(b)]; k=sorted(d); return lambda v:np.interp(v,k,[np.mean(d[q]) for q in k])
def outline(names): # front and rear edge of one part with straight edges
    c=sorted(corners(names)); r=[]
    for sg in(1,-1): # lower and upper hull
        h=[]
        for q in [(x,z*sg) for x,z in c]:
            while len(h)>1 and (h[-1][0]-h[-2][0])*(q[1]-h[-2][1])-(h[-1][1]-h[-2][1])*(q[0]-h[-2][0])<=0: h.pop()
            h.append(q)
        r.append(lambda v,h=h,sg=sg:np.interp(v,[q[0] for q in h],[q[1]*sg for q in h]))
    return r
like=lambda *w:[n for n in NAMES if n.startswith(w)]
def wing():
    W=2048; k=sel(WINGS); X,N,I=raster(k[P[k][:,:,0].mean(1)>0],W*K,W*K); a=new(W,W,(200,204,208)); on=I>0; x=np.abs(X[...,0]); z=X[...,2]; top=N[...,1]>0; T=lambda *n:np.isin(I,ids(*n))
    for n,c,b in(('wingseg*',(171,176,182),(190,194,198)),('leading*',(206,209,213),(200,204,208)),('slat*',(213,216,219),(207,210,214)),('trailing*',(197,201,205),(190,194,198)),('spoiler*',(203,206,210),(176,180,184)),('flap*',(200,204,207),(190,194,198)),('aileron*',(204,207,211),(196,200,204)),('tip*',(212,215,218),(204,208,211)),('bathtub',(226,228,230),(226,228,230)),('FTF/*',(176,180,184),(176,180,184)),('door*',(214,216,219),(214,216,219)),('gearbay*',(120,124,128),(120,124,128))):
        m=T(n); a[m&top]=c; a[m&~top]=b
    box=T('wingseg*'); zf,zr=shared(like('wingseg'),like('leading'))(x),shared(like('wingseg'),like('trailing'))(x); f=(z-zf)/np.maximum(zr-zf,.1); up=box&top; lo=box&~top; ln=lambda d,w:np.exp(-(d/(w*1.55))**2)*.72; ch=np.maximum(zr-zf,.1)
    s=x*1.0 # panel joints: across the box, square to the rear spar, and along it
    along=x+ (z-zf)*.42 
    for q in np.arange(6.2,38,2.75): dark(a,up*ln(along-q,.045),.13)
    for q in np.arange(5.4,38,3.4): dark(a,lo*ln(along-q,.045),.12)
    for q in(.36,.68): dark(a,up*ln((f-q)*ch,.045),.12)
    for q in(.27,.56,.80): dark(a,lo*ln((f-q)*ch,.045),.10)
    # walkway: dark outline on the box between the body and the outer engine, round corners
    d0=np.maximum(np.maximum((.085-f)*ch,(f-.925)*ch),np.maximum(5.35-x,x-23.7)); r=.55; e1=np.minimum((f-.085)*ch,(.925-f)*ch); e2=np.minimum(x-5.35,23.7-x); c=(e1<r)&(e2<r); d=np.where(c,np.hypot(r-e1,r-e2)-r,-np.minimum(e1,e2)); put(a,up*np.exp(-((d+.06)/.085)**2),(98,102,107),.5)
    # tank covers below, filler caps above
    for q in np.arange(6.0,34.5,.92):
        if min(abs(q-14.87),abs(q-25.43))<.75: continue
        u=x-q; v=(f-.47)*ch; h=np.hypot(u/.17,v/.26); put(a,lo&(h<1.),(178,182,187),.6); dark(a,lo&(np.abs(h-1)<.12),.28)
    for q,w in((18.3,.30),(29.6,.38)): h=np.hypot(x-q,(f-w)*ch); dark(a,up&(np.abs(h-.13)<.022),.35)
    for q in(33.2,): u=x-q; v=(f-.55)*ch; put(a,lo&(np.hypot(u/.16,v/.34)<1),(58,61,65),.85)
    # joints between the parts; hinge lines and actuator covers of the ailerons; slat rear edge
    j=seams(I,3); same=T('bathtub')|T('FTF/*'); dark(a,(soft(j&~same,5)*2.9*on).clip(0,1),.42); dark(a,(soft(j&same,5)*2.9*on).clip(0,1),.22)
    m=T('leading*')&top; dark(a,m*ln(along%2.75-1.4,.045),.12); m=T('trailing*')&top; dark(a,m*ln(along%2.75-.2,.045),.12)
    for q in(27.4,30.1,33.0): m=T('aileron*')&(np.abs(x-q)<.16); dark(a,m&~top,.10); dark(a,(T('aileron*')&~top)*ln(np.abs(x-q)-.16,.04),.22)
    m=T('spoiler*'); a[m&~top]=(150,155,160)
    for n in('flap04','flap05','flap06'): zb,ze=[q(x) for q in outline([n])]; m=T(n); dark(a,m&top&(z-zb<.45),.10); dark(a,m*ln(z-zb-.45,.045),.18); dark(a,m*ln(ze-z-.5,.045),.12)
    # flap track covers: one joint near the front, a small drain at the back
    m=T('FTF/*'); dark(a,m*ln((z*1.0)%1.9-.6,.04),.16)
    # root glove: lengthwise joints; wheel well doors: frame
    m=T('bathtub'); dark(a,m*ln(z-20.1,.05),.18); dark(a,m*ln(z-22.3,.05),.18)
    dark(a,on&(soft(~on,3)>.12)&T('door*'),.07)
    save(a,'wing.png',on)
def tail():
    W=2048; X,N,I=raster(sel(['tail.png']),W*K,W*K); a=new(W,W,(236,238,240)); on=I>0; x=np.abs(X[...,0]); z=X[...,2]; T=lambda *n:np.isin(I,ids(*n)); top=N[...,1]>0; ln=lambda d,w:np.exp(-(d/(w*1.55))**2)*.72
    a[on]=(238,240,242); a[T('leading')]=(205,208,212); a[T('elev*')]=(241,242,244); a[T('tips')]=(238,240,242); a[on&~top]*=.965
    zf,zr=outline(['leading'])[1](x),outline(like('elev'))[0](x); ch=np.maximum(zr-zf,.1); f=(z-zf)/ch; m=T('stabilizer'); al=x+(z-zf)*.45
    for q in np.arange(3.1,15,2.35): dark(a,m*ln(al-q,.045),.13)
    dark(a,m*ln((f-.20)*ch,.045),.15); dark(a,m*ln((f-.78)*ch,.045),.16)
    for q in(4.05,8.2,11.6): dark(a,(m&~top)*ln(np.maximum(np.abs(x-q)-.20,np.abs((f-.52)*ch)-.30),.05),.24)
    dark(a,m*ln(x-1.72,.045),.14)
    for q in(2.3,4.2,7.1,9.6,12.0): e=T('elev*'); dark(a,(e&~top)*ln(np.abs(x-q)-.13,.04),.18)
    j=seams(I,3); dark(a,(soft(j,5)*2.9*on).clip(0,1),.42); save(a,'tail.png',on)
def wheel(a,U,V,cx,cy,ku,kv,R,rim,holes): # tyre and rim, seen from the side; ku, kv: sheet units for one metre
    u=(U-cx)/ku; v=(V-cy)/kv; r=np.hypot(u,v); t=np.arctan2(v,u); m=r<R*1.25
    q=np.zeros(r.shape+(3,),'f4'); q[:]=(29,30,32)
    def ring(r0,r1,c,al=1.): k=((r-r0)/.006+.5).clip(0,1)*((r1-r)/.006+.5).clip(0,1)*al; q[:]=q*(1-k[...,None])+np.asarray(c,'f4')*k[...,None]
    ring(R*.90,R*1.3,(37,38,40)); ring(R*.875,R*.90,(22,23,25)); ring(rim+.075,rim+.09,(38,39,42)); ring(rim,rim+.035,(20,21,23)) # shoulder, side wall, bead
    ring(rim-.035,rim,(206,209,212)); ring(rim-.055,rim-.035,(120,124,128)); ring(.125,rim-.055,(168,172,176)); ring(.125,rim*.60,(182,186,190))
    a0=2*np.pi/holes; tt=(t+a0/2)%a0-a0/2; rm=(rim-.055+.145)/2+.012; h=np.hypot((r-rm)/.038,r*np.sin(tt)/(.030)); k=((1-h)/.12+.5).clip(0,1)[...,None]; q=q*(1-k)+np.array((40,42,45),'f4')*k # cooling holes
    ring(0,.135,(126,130,134)); ring(0,.118,(196,199,202)); ring(0,.060,(150,154,158)); ring(0,.030,(92,95,99))
    b0=2*np.pi/10; tb=(t+b0/2)%b0-b0/2; h=np.hypot(r-.092,r*np.sin(tb)); k=((.011-h)/.006+.5).clip(0,1)[...,None]; q=q*(1-k)+np.array((74,77,81),'f4')*k # nuts
    a[m]=q[m]
def gear():
    W,Hh=2048,1024; g=[i for i in sel(['landing-gears.png'])]; g=sorted(g,key=lambda i:('Wheel' in O[i],)); X,N,I=raster(g,W*K,Hh*K); a=new(W,Hh,(150,153,156)); on=I>0; T=lambda *n:np.isin(I,ids(*n)); y=X[...,1]; z=X[...,2]; x=X[...,0]
    a[on]=(186,189,192); a[T('NGear')]=(192,195,198); a[T('L2GearBaseRod','R2GearBaseRod','LeftGearBaseRod','RightGearBaseRod')]=(170,174,177); a[T(*[n for n in NAMES if 'ompressor' in n])]=(178,181,184)
    ln=lambda d,w:np.abs(d)<w/2
    m=T('NGearStrut'); a[m]=(212,215,219); dark(a,m*ln(y-1.02,.05),.45); dark(a,m&(y<.55),.16); dark(a,m*ln(y-.55,.03),.4) # bright piston, darker axle
    m=T('LGear','RGear'); dark(a,m&(y<1.62),.14); dark(a,m*ln(y-1.62,.04),.5); dark(a,m*ln(y-2.30,.03),.22); dark(a,m*ln(y-3.05,.03),.22); put(a,m&(y>1.68)&(y<1.98),(222,225,228),.8)
    m=T('L2Gear','R2Gear'); dark(a,m&(y<1.60),.14); dark(a,m*ln(y-1.60,.03),.45); dark(a,m*ln(y-2.2,.03),.22)
    m=T(*[n for n in NAMES if 'BaseRod' in n]); dark(a,m*ln((z*1.0)%.62-.31,.035),.22)
    m=T('leftgear.hyd1','rightgear.hyd1'); a[m]=(206,209,213); ax=np.abs(x); dark(a,m&(ax>4.85),.16); dark(a,m*ln(ax-4.85,.04),.5)
    m=T('NGear'); dark(a,m*ln(y-1.62,.03),.3); dark(a,m*ln(y-2.45,.03),.2)
    e=soft(~on,7); dark(a,e*on,.42) # each piece a little darker towards its edges, as if the light came less far in
    V,U=np.meshgrid(1-(np.arange(Hh*K)+.5)/(Hh*K),(np.arange(W*K)+.5)/(W*K),indexing='ij')
    for cx,cy,r in LAMPS: # landing and taxi lamps: rim, glass, bright middle
        d=np.hypot((U-cx)*2,V-cy)/r; m=(d<1.15)&on; k=((1-d)/.03).clip(0,1); put(a,m,(120,123,127)); put(a,m&(d<.86),(52,55,60)); put(a,m&(d<.80),(214,220,226)); glow=np.exp(-(d/.42)**2)
        w=(m&(d<.80))*glow*.9; put(a,w,(255,255,248)); dark(a,m&(d<.80)&((np.abs((U-cx)*2/r%.25-.125)<.018)),.12)
    on|=U<.23; wheel(a,U,V,.1162,.7629,.1499,.2991,.70,.33,9); wheel(a,U,V,.1148,.2434,.1356,.2721,.70,.33,9); save(a,'landing-gears.png',on)
def lamps(): # the six-sided front faces of the nose gear lamps: groups of triangles of NGear in the lower middle of the sheet that share a middle
    from collections import defaultdict
    t=[i for i in np.nonzero((O=='NGear')&(TEX=='landing-gears.png'))[0]]; par={i:i for i in t}; own={}
    def root(i):
        while par[i]!=i: i=par[i]
        return i
    for i in t:
        for s in S[i]: k=tuple(np.round(s,3)); par[root(i)]=root(own.setdefault(k,i))
    G=defaultdict(list); [G[root(i)].append(i) for i in t]; r=[]
    for g in G.values():
        q=S[g].reshape(-1,2); n=len(set(map(tuple,np.round(q,3)))); lo,hi=q.min(0),q.max(0); w,h=(hi-lo)*[2,1]; p=P[g].reshape(-1,3); flat=np.ptp(p[:,2])
        if 5<=n<=8 and flat<.1 and .8<w/h<1.25 and lo[0]>.5 and w>.06: r.append((float((lo+hi)[0]/2),float((lo+hi)[1]/2),float((w+h)/4))); print('lamp',np.round(r[-1],3),p.min(0).round(2),p.max(0).round(2))
    return r
def extra():
    W=2048; X,N,I=raster(sel(['extra.png']),W*K,W*K); a=new(W,W,(150,153,157)); on=I>0; T=lambda *n:np.isin(I,ids(*n)); inner=np.abs(X[...,0])<20; ze=X[...,2]-np.where(inner,25.456,33.732); yl=X[...,1]-np.where(inner,3.185,4.176); xl=np.abs(X[...,0])-np.where(inner,14.867,25.432); ln=lambda d,w:np.abs(d)<w/2
    m=T('rim'); a[m]=(209,212,216); dark(a,m&(ze>-2.76),.25)
    m=T('pylon'); a[m]=(206,209,212); hot=m&(ze>2.75)&(yl<1.02+.055*(ze-2.75)); a[hot]=(142,137,130); dark(a,m*ln(ze-2.75,.035)&(yl<1.1),.5); dark(a,m&(ze>2.75)&ln(yl-1.02-.055*(ze-2.75),.035),.45)
    for q in(-.35,1.25,4.35,6.6): dark(a,m*ln(ze-q,.03),.24)
    dark(a,(m&~hot)*ln(yl-1.72,.03),.16)
    for q,v in((.42,1.42),(3.45,1.75)): dark(a,m*ln(np.maximum(np.abs(ze-q)-.28,np.abs(yl-v)-.13),.028),.26)
    m=T('NozzleH'); g=((ze-2.74)/1.2).clip(0,1); a[m]=(np.array((150,144,137))*(1-g[...,None])+np.array((112,103,95))*g[...,None])[m]; dark(a,m*ln(ze-3.28,.03),.35); dark(a,m&(ze>3.84),.35)
    m=T('Object01'); g=((ze-3.31)/1.76).clip(0,1); a[m]=(np.array((74,70,67))*(1-g[...,None])+np.array((104,99,95))*g[...,None])[m]; dark(a,m*ln(ze-4.2,.03),.3)
    m=T('bypass1','bypass2'); a[m]=(58,60,63); th=np.arctan2(yl,xl); dark(a,m&(np.abs(((th/(2*np.pi)*12)%1)-.5)<.03),.3); dark(a,m*ln(ze-1.6,.04),.3); put(a,m&(ze>2.45),(96,97,99)); dark(a,m*ln(ze-2.45,.03),.35)
    save(a,'extra.png',on)
def fan():
    W=1024; X,N,I=raster(sel(['rr_fan.png']),W*K,W*K); V,U=np.meshgrid(1-(np.arange(W*K)+.5)/(W*K),(np.arange(W*K)+.5)/(W*K),indexing='ij'); u,v=(U-.499)/.132,(V-.4945)/.132; r=np.hypot(u,v); t=np.arctan2(v,u); a=new(W,W,(64,67,72)); k=lambda d,w=.012:((-d)/w+.5).clip(0,1)
    b=2*np.pi/20; tb=(t+b/2+r*.35)%b-b/2; dark(a,(r>1.0)*k(np.abs(r*np.sin(tb))-.018),.55); put(a,k(np.abs(r-1.02)-.018),(84,87,92)); put(a,k(r-1.0),(24,25,28)) # root ring with the gaps between the blades, spinner
    turn=(t/(2*np.pi)+.12)%1 # white spiral, one turn and a quarter, thinner towards the middle
    for n in(0,1): s=turn+n; ok=(s>.0)&(s<1.28); rr=.10+.50*s/1.28; w=.022+.052*(s/1.28); put(a,k(np.abs(r-rr)-w)*ok,(240,242,244))
    save(a,'rr_fan.png')
if __name__=='__main__':
    todo=sys.argv[1:] or ['wing','tail','gear','extra','fan']
    if 'gear' in todo: LAMPS=lamps()
    for n in todo: globals()[n]()
