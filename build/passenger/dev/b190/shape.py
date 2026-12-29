# shape.py: the skin of the body and of the engine housings as smooth functions; prep.py cuts the doors, panes and wells out of them. The nose up to the cabin comes from the source, all behind it from measured photos
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from kit import *
SRC='/work/originals/flightgear/fgaddon/Aircraft/b1900d/Models/b1900d.ac'
ang=np.radians
def pieces(o): # connected pieces of an object of the source
    p=list(range(len(o['V']))); key={}
    def f(a):
        while p[a]!=a: p[a]=p[p[a]]; a=p[a]
        return a
    for i,v in enumerate(o['V']):
        k=tuple(np.round(v,3)); p[f(i)]=f(key.setdefault(k,i))
    for s in o['S']:
        for q in s[2][1:]: p[f(q[0])]=f(s[2][0][0])
    G=defaultdict(list)
    for s in o['S']: G[f(s[2][0][0])].append(s)
    return sorted(G.values(),key=len,reverse=True)
class Source: # the body of the source, closed with its glass, windows and doors, as a smooth surface
    def __init__(s):
        O,_=parse(SRC); T=[]
        for o in O:
            if o['name'] not in('Fuselage','Glass','windows','Window','Windows','Door'): continue
            for f in(pieces(o)[0] if o['name']=='Fuselage' else o['S']):
                q=[np.array(o['V'][a[0]],float) for a in f[2]]
                for i in range(1,len(q)-1):
                    n=np.cross(q[i]-q[0],q[i+1]-q[0])
                    if n@n>1e-14: T.append((q[0],q[i],q[i+1]))
        s.T=np.array(T); n=np.cross(s.T[:,1]-s.T[:,0],s.T[:,2]-s.T[:,0]); ar=np.linalg.norm(n,axis=1); n/=ar[:,None]; c=s.T.mean(1); c[:,1]+=.2; c[:,0]=0; w=(n*np.where(np.abs(s.T.mean(1)[:,2:3])>1e9,c,c)).sum(1); n[w<0]*=-1
        at=defaultdict(list)
        for i,t in enumerate(s.T):
            for j in range(3): at[tuple(np.round(t[j],3))].append(i)
        s.N=np.zeros((len(s.T),3,3))
        for i,t in enumerate(s.T):
            for j in range(3): L=[k for k in at[tuple(np.round(t[j],3))] if n[k]@n[i]>math.cos(ang(35))]; s.N[i,j]=unit(sum(n[k]*ar[k] for k in L))
        s.bvh=BVHTree.FromPolygons([Vector(v) for v in s.T.reshape(-1,3)],[(3*i,3*i+1,3*i+2) for i in range(len(s.T))])
    def hit(s,x,y,th): # farthest skin on the way out from (x,y,0)
        d=Vector((0,math.sin(th),max(math.cos(th),1e-4))); o=Vector((x,y,2e-4)); best=None; t=0
        for _ in range(6):
            p,_,i,l=s.bvh.ray_cast(o,d,1.3-t)
            if p is None: break
            t+=l+1e-4; best=(np.array(p),i); o=Vector(np.array(p)+np.array(d)*1e-4)
        if best is None: return None
        p,i=best; a,b,c=s.T[i]; n=np.cross(b-a,c-a); w=np.array([np.cross(c-b,p-b)@n,np.cross(a-c,p-c)@n,0])/(n@n); w[2]=1-w[0]-w[1]; w=np.clip(w,0,1); w/=w.sum()
        q=sum(w[j]*(p-((p-s.T[i][j])@s.N[i][j])*s.N[i][j]) for j in range(3)); r=p+.7*(q-p); return r
SC=Source()
tab=lambda t:(lambda x,X=np.array([a for a,_ in t]),Y=np.array([b for _,b in t]):float(np.interp(x,X,Y)))
def smooth(t): # soft curve through measured places
    from scipy.interpolate import PchipInterpolator as P
    f=P([a for a,_ in t],[b for _,b in t]); lo,hi=t[0][0],t[-1][0]; return lambda x:float(f(min(hi,max(lo,x))))
WID=smooth([(3.7,.7035),(4.2,.7035),(4.8,.698),(5.3,.683),(5.8,.650),(6.3,.597),(6.8,.525),(7.3,.435),(7.8,.332),(8.3,.225),(8.8,.128),(9.2,.058),(9.32,.040)])
TOP=smooth([(3.4,1.069),(3.8,1.064),(4.1,1.050),(4.5,1.007),(5.5,.876),(6.5,.745),(7.5,.617),(8.5,.500),(9.1,.446),(9.32,.425)])
BOT=smooth([(3.7,-1.089),(4.1,-1.083),(4.5,-1.040),(5,-.918),(5.5,-.770),(6,-.622),(6.5,-.478),(7,-.342),(7.5,-.212),(8,-.090),(8.4,.004),(8.74,.066),(9.2,.092),(9.32,.098)])
def step(a,b,x): t=min(1,max(0,(x-a)/(b-a))); return t*t*(3-2*t)
_c=[SC.hit(1.0,0,t) for t in np.linspace(-math.pi/2,math.pi/2,181)]
from scipy.interpolate import UnivariateSpline
_t=np.linspace(-math.pi/2,math.pi/2,181); _r=np.array([math.hypot(p[1],p[2]) for p in _c]); _r=(_r+_r[::-1])/2
_k=np.concatenate([_t-math.pi,_t,_t+math.pi]); _v=np.concatenate([_r,_r,_r]); _f=UnivariateSpline(_k,_v,s=543*.0012**2)
CAB=lambda t:(math.sin(t)*float(_f(t)),math.cos(t)*float(_f(t))) # the cabin's round: height and width at an angle from the side
# ---- front of the body: places measured in photos (side views and one from straight ahead), sections as rounded boxes; only the round of the cockpit roof with the windscreen still comes from the source, ironed smooth
from scipy.interpolate import RectBivariateSpline,CubicSpline,PchipInterpolator
from scipy.ndimage import gaussian_filter1d
from scipy.sparse import diags,kron,identity
from scipy.sparse.linalg import spsolve
def soft(t,s=.09): # curve close to measured places, without any corner in it
    X=[a for a,_ in t]; Y=[b for _,b in t]; f=PchipInterpolator(X,Y); d0,d1=float(f(X[0],1)),float(f(X[-1],1)); u=np.arange(X[0]-.6,X[-1]+.6,.01); v=np.where(u<X[0],Y[0]+(u-X[0])*d0,np.where(u>X[-1],Y[-1]+(u-X[-1])*d1,f(np.clip(u,X[0],X[-1])))); g=CubicSpline(u,gaussian_filter1d(v,s/.01)); return lambda x:float(g(x))
TIP,SEAM_=-7.200,-6.830; TIPY=-.637; RC=(-.620,.288,.298) # tip of the nose, seam of the radome; the seam: height of its middle, half height, half width
MID=soft([(-7.6,-.665),(-7.2,-.637),(-6.83,-.620),(-6.4,-.592),(-6.0,-.555),(-5.5,-.490),(-5.1,-.400),(-4.6,-.240),(-4,-.090),(-3.5,-.030),(-3.0,-.005),(-2.6,0),(-2.2,0),(9.4,0)],.12)
NT=soft([(-6.83,-.332),(-6.6,-.243),(-6.26,-.133),(-5.73,.020),(-5.5,.077),(-5.25,.126),(-5.05,.155),(-4.7,.190),(-4.3,.21),(-3.6,.21)]); NB=soft([(-6.83,-.908),(-6.6,-.969),(-6.4,-1.012),(-6.1,-1.052),(-5.85,-1.074),(-5.5,-1.093),(-5.1,-1.103),(-4.5,-1.100),(-3.5,-1.094),(-2.6,-1.089),(-2,-1.089)])
NW=soft([(-6.83,.298),(-6.6,.384),(-6.3,.483),(-6.05,.553),(-5.8,.606),(-5.5,.652),(-5.2,.683),(-4.9,.6965),(-4.5,.7015),(-4.0,.7035),(-2,.7035)]) # half width
NYU=soft([(-6.83,-.620),(-6.5,-.585),(-6.0,-.47),(-5.5,-.37),(-5.0,-.30),(-4.4,-.27),(-3.6,-.27)]); NEU=soft([(-6.83,2.0),(-6.5,2.15),(-6.0,2.7),(-5.5,3.2),(-5.0,3.4),(-3.6,3.4)]) # where the round above begins, and how square it is
NYL=soft([(-6.83,-.620),(-6.4,-.60),(-5.9,-.54),(-5.4,-.44),(-4.9,-.32),(-4.4,-.30),(-2,-.30)]); NEL=soft([(-6.83,2.0),(-6.4,2.2),(-5.9,2.75),(-5.4,3.5),(-4.9,4.1),(-4.4,4.2),(-2,4.2)]) # and the round below
def polar(x,th,T,Bo,W,yu,eu,yl,el,m): # distance from the middle to a rounded box
    s,c=np.sin(th),np.maximum(np.cos(th),0.); lo,hi=np.zeros_like(s),np.full_like(s,1.6)
    for _ in range(48):
        r=(lo+hi)/2; y,z=m+r*s,r*c; g=np.where(y>yu,(np.abs(y-yu)/(T-yu))**eu+(z/W)**eu,np.where(y<yl,(np.abs(yl-y)/(yl-Bo))**el+(z/W)**el,z/W)); lo,hi=np.where(g<1,r,lo),np.where(g<1,hi,r)
    return lo
GX=np.arange(-6.95,-2.049,.05); GT=np.radians(np.arange(-120,121,3)); fold=np.where(GT>math.pi/2,math.pi-GT,np.where(GT<-math.pi/2,-math.pi-GT,GT))
def cap(x): t=min(1.2,max(0.,(x-TIP)/(SEAM_-TIP))); return math.sqrt(t*(1.08-.08*t)),TIPY+(RC[0]-TIPY)*t
def cowlrow(x):
    if x<SEAM_-1e-6: f,c=cap(x); return polar(x,fold,c+RC[1]*f,c-RC[1]*f,RC[2]*f,c,2.,c,2.,MID(x))
    return polar(x,fold,NT(x),NB(x),NW(x),NYU(x),NEU(x),NYL(x),NEL(x),MID(x))
COWL=np.array([cowlrow(float(x)) for x in GX]); fcowl=RectBivariateSpline(GX,GT,COWL)
TOPC,BOTC=1.069,-1.089 # roof and belly of the cabin
CTOP=soft([(-4.7,1.),(-4.2,.992),(-3.9,.995),(-3.65,1.020),(-3.4,1.030),(-3.0,1.024),(-2.6,1.020),(-2,1.019)],.12) # the roof against that of the source
def _raw(x,t):
    for e in(0,.0007,-.0007,.002,-.002,.005,-.005,.012,-.012): # a ray can slip through between two faces of the source
        p=SC.hit(x+e*.1,M0(x),t+e)
        if p is not None: return p
M0=smooth([(-7.27,-.643),(-7,-.640),(-6.6,-.600),(-6.2,-.575),(-5.6,-.518),(-5.1,-.454),(-4.6,-.247),(-4,-.080),(-3.5,-.026),(-2.6,0)])
def cabrow(x): # upper half of the cockpit and the cabin front: the source, its roof raised
    y,z=np.array([_raw(x,t)[1:] for t in np.radians(np.arange(0,91,2.5))]).T; y=np.where(y>0,y*(1+(CTOP(x)-1)*np.clip(y/.5,0,1)),y); m=MID(x); a=np.arctan2(y-m,z); o=np.argsort(a); return np.interp(fold,a[o],np.hypot(y-m,z)[o],left=np.nan,right=np.nan)
Z1=.7035
def cabround(): # the cabin itself: the source's round above, a squarer one below
    y=np.array([CAB(t)[0] for t in _t]); z=np.array([CAB(t)[1] for t in _t])*Z1/max(CAB(t)[1] for t in _t); k=TOPC/y[-1]; u=y>.05; a=np.arctan2(y[u]*k,z[u]); r=np.hypot(y[u]*k,z[u]); lo=polar(0.,_t,2.,BOTC,Z1,1.,2.,-.30,4.2,0.); T=np.concatenate([_t[~u],a]); R=np.concatenate([lo[~u],r]); o=np.argsort(T); return T[o],R[o]
CT,CR=cabround(); _o=np.concatenate([-math.pi-CT[::-1],CT[1:-1],math.pi-CT[::-1]]); _g=UnivariateSpline(_o,np.concatenate([CR[::-1],CR[1:-1],CR[::-1]]),s=len(_o)*.0010**2)
CABR=lambda t:float(_g(t)); CABN=lambda t:(math.sin(t)*CABR(t),math.cos(t)*CABR(t)) # the cabin's round: height and width at an angle from the side
FOOT=[(-5.073,.147,.0),(-5.071,.144,.111),(-5.069,.139,.202),(-5.070,.134,.265),(-5.043,.121,.466),(-4.995,.090,.576),(-4.914,.038,.629)] # foot of the windscreen of the source: ahead of it its nose, behind it its cockpit
def ironed(): # smooth surface through the places of the cockpit that can be trusted; it runs on straight ahead of the windscreen, inside the nose
    X=np.arange(-5.55,-2.049,.05); T=GT; n,m=len(X),len(T); D=np.zeros((n,m)); Wt=np.zeros((n,m)); fx=[(math.atan2(y-M0(x),z),x) for x,y,z in FOOT][::-1]
    for i,x in enumerate(X):
        x=float(x); c=polar(x,fold,NT(x),NB(x),NW(x),NYU(x),NEU(x),NYL(x),NEL(x),MID(x)); m_=MID(x); y=m_+c*np.sin(fold); cab=np.array([CABR(t) for t in fold]); D[i]=c; Wt[i]=np.where(y<-.10,30.,0.) # below: as the nose and the cabin
        if x>=-2.65: D[i]=cab if abs(m_)<.003 else np.interp(fold,CT,CR); Wt[i]=30.; continue
        if x<-5.02: continue
        r=cabrow(x); xf=np.interp(fold,[a for a,_ in fx],[b for _,b in fx]); ok=(~np.isnan(r))&(x>xf+.05)&(y>.0)&(fold>math.radians(4)); D[i]=np.where(ok,np.nan_to_num(r),D[i]); Wt[i]=np.where(ok,1.,Wt[i])
    d3=lambda k,h:diags([[-1.]*(k-3),[3.]*(k-3),[-3.]*(k-3),[1.]*(k-3)],[0,1,2,3],shape=(k-3,k))/h**1.5; Lx,Lt=40.,30.
    A_=diags(Wt.ravel())+Lx*kron(d3(n,1).T@d3(n,1),identity(m))+Lt*kron(identity(n),d3(m,1).T@d3(m,1)); return X,spsolve(A_.tocsc(),(Wt*D).ravel()).reshape(n,m),D,Wt
CX,CABG,_D,_W=ironed(); fcab=RectBivariateSpline(CX,GT,CABG)
def pol(x,t,r): m=MID(x); return (x,m+math.sin(t)*r,math.cos(t)*r if abs(t)<HP-1e-6 else 0.)
HP=math.pi/2
@__import__('functools').lru_cache(None)
def nose(x,th): # the nose with its radome, running on inside the cockpit
    if x<=TIP+1e-6: return (TIP,TIPY,0.)
    if x<-6.88: f,c=cap(x); return pol(x,th,float(polar(x,np.array([th]),c+RC[1]*f,c-RC[1]*f,RC[2]*f,c,2.,c,2.,MID(x))[0]))
    return pol(x,th,float(fcowl(min(x,-2.1),th)[0,0]))
@__import__('functools').lru_cache(None)
def cockpit(x,th): return pol(x,th,float(fcab(max(x,CX[0]),th)[0,0])-.02*(1-step(-5.16,-4.92,x))) # a little lower ahead of the windscreen, so that the nose alone is the skin there
def which(x,th): # is the skin here that of the cockpit
    return x>-2.7 or (x>-5.16 and cockpit(x,th)[1]*math.sin(th)+cockpit(x,th)[2]*math.cos(th)>nose(x,th)[1]*math.sin(th)+nose(x,th)[2]*math.cos(th))
Y1=TOPC
@__import__('functools').lru_cache(None)
def body(x,th): # place on the skin: x along the body, th angle from the side line (-90 to 90 degrees), left side
    if x<=-5.5: return nose(x,th)
    if x<-2.2: return cockpit(x,th) if which(x,th) else nose(x,th)
    y,z=CABN(th); z=0. if abs(th)>HP-1e-6 else z
    if x<=3.4: return (x,y,z)
    w=step(5.8,9.0,x); t,b,wd=TOP(x),BOT(x),WID(x); m=(t+b)/2; e=abs(y)/(TOPC if y>0 else -BOTC)*(1-w)+abs(math.sin(th))*w; c=z/Z1*(1-w)+max(0,math.cos(th))*w
    yy=m+(t-m if y>0 else m-b)*e*(1 if y>0 else -1); s=step(8.9,9.32,x); return (x+s*.353*(yy-(t+b)/2),yy,wd*c)
class Skin: # places, directions and ways along a skin P(x, angle)
    def __init__(s,P,mid): s.P,s.mid=P,mid; s.C={}
    def n(s,x,th,h=.012):
        e=.03; a,b=max(-math.pi/2,th-e),min(math.pi/2,th+e); u=A(*s.P(x,b))-A(*s.P(x,a)); v=A(*s.P(x+h,th))-A(*s.P(x-h,th)); q=np.cross(v,u)
        if q@q<1e-14: return A(-1,0,0)
        q=unit(q)
        if abs(th)>math.pi/2-1e-6: q[2]=0; q=unit(q)
        return q
    def way(s,x,th): # metres along the skin from the side line
        k=round(x,5)
        if k not in s.C: T=np.linspace(-math.pi/2,math.pi/2,73); Q=np.array([s.P(x,t) for t in T]); l=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(Q,axis=0),axis=1))]); s.C[k]=(T,l-np.interp(0,T,l))
        return float(np.interp(th,*s.C[k]))
    def th(s,x,y): # angle at which the skin has height y
        a,b=-math.pi/2,math.pi/2
        for _ in range(40): c=(a+b)/2; a,b=(c,b) if s.P(x,c)[1]<y else (a,c)
        return (a+b)/2
    def under(s,x,z,lo=-math.pi/2,hi=-.3): # angle on the underside at which the skin is z wide
        a,b=lo,hi
        for _ in range(40): c=(a+b)/2; a,b=(c,b) if s.P(x,c)[2]<z else (a,c)
        return (a+b)/2
BODY=Skin(body,MID); BOW=Skin(nose,MID); PIT=Skin(cockpit,MID)
# engine housings: one skin from the propeller to the end under the wing. Four measured rounds are melted together: the engine itself (UP), the broad lower cowl with the intake (LO), the squarer box behind both (BOX) and the swelling of the oil cooler (COOL). A place is the way out from the middle line of the housing at an angle
def rounded_box(tops,bots,wids,exps,mids,over=None): # -> how far out a place is, below 1: inside; over: how square the upper half is, when that differs
    T,Bo,W,E,Mi=map(smooth,(tops,bots,wids,exps,mids)); Eo=smooth(over) if over else E
    def f(x,y,z): t,b,w,m=T(x),Bo(x),W(x),Mi(x); q=np.abs(y-m)/np.where(y>m,t-m,m-b); return q**np.where(y>m,Eo(x),E(x))+(np.abs(z)/w)**np.where(y>m,Eo(x),E(x))
    return f
XF,XI,XC,XE=-2.340,-2.140,-1.385,1.389 # front of the housing, front of the intake behind its lip, front of the oil cooler, end of the housing under the wing
ETOP=[(XF,-.099),(-2.2,-.040),(-1.95,-.014),(-1.6,-.010),(-1.3,-.018),(-1.0,-.040),(-.6,-.098),(-.2,-.205),(.1,-.308),(.4,-.428),(.7,-.560),(1.0,-.700),(1.17,-.775),(1.28,-.815),(1.345,-.840),(1.375,-.855),(XE,-.868)]
EBOT=[(-2.2,-.80),(XI,-.822),(-2.05,-.868),(-1.9,-.922),(-1.7,-.966),(-1.45,-1.000),(-1.2,-1.024),(-1.0,-1.039),(-.6,-1.049),(0,-1.046),(.4,-1.036),(.8,-1.016),(1.02,-.990),(1.17,-.962),(1.28,-.932),(1.345,-.908),(1.375,-.890),(XE,-.872)]
EWID=[(XF,.236),(-2.2,.275),(-1.95,.305),(-1.6,.335),(-1.3,.348),(-.9,.355),(.4,.355),(.8,.348),(1.02,.332),(1.17,.298),(1.28,.235),(1.345,.160),(1.375,.090),(XE,.004)]
EMID=[(XF,-.335),(-1.95,-.345),(-1.4,-.45),(-.6,-.55),(0,-.63),(.8,-.80),(1.28,-.870),(XE,-.870)]
UP=rounded_box(ETOP,[(XF,-.571),(XI,-.578),(-1.95,-.592),(-1.4,-.66),(-1.0,-.72)],EWID,[(XF,2.0),(-2.1,2.05),(-1.5,2.35),(-1.0,2.6)],[(XF,-.335),(-1.95,-.345),(-1.0,-.40)])
LO=rounded_box([(-2.2,-.470),(XI,-.470),(-1.7,-.42),(-1.0,-.40)],EBOT,[(-2.2,.284),(XI,.287),(-1.9,.311),(-1.7,.326),(-1.45,.336),(-1.2,.345),(-1.0,.350)],[(-2.2,2.15),(XI,2.2),(-1.9,2.9),(-1.65,3.7),(-1.4,4.2),(-1.0,4.6)],[(-2.2,-.645),(-1.9,-.67),(-1.5,-.72),(-1.0,-.76)],[(-2.2,3.6),(-1.9,3.0),(-1.0,2.6)])
BOX=rounded_box(ETOP,EBOT,EWID,[(-2.1,3.0),(-1.3,4.3),(-.9,5.2),(-.6,6.5),(.7,6.5),(1.02,4.2),(1.28,2.6),(XE,2.2)],EMID,[(-2.1,2.05),(-1.5,2.35),(-.9,2.8),(.7,2.8),(1.28,2.4),(XE,2.2)])
COOL=rounded_box([(-1.5,-.80),(-.9,-.80),(-.75,-.86)],[(-1.45,-1.110),(XC,-1.121),(-1.2,-1.146),(-1.0,-1.155),(-.90,-1.152),(-.85,-1.140),(-.81,-1.112),(-.785,-1.078),(-.765,-1.03),(-.75,-.97)],[(-1.45,.328),(XC,.332),(-1.1,.334),(-.95,.326),(-.87,.306),(-.82,.272),(-.785,.215),(-.765,.13),(-.75,.03)],[(-1.4,2.7),(-.75,2.5)],[(-1.5,-.945),(-.85,-.945),(-.75,-.93)])
EM=smooth([(XI,-.52),(-1.9,-.52),(-1.4,-.54),(-.6,-.55),(0,-.63),(.8,-.80),(1.28,-.870),(XE,-.870)]) # the middle line
ERAY=np.radians(np.arange(-90,90.1,.5)); _es,_ec=np.sin(ERAY),np.maximum(0,np.cos(ERAY))
def way_out(f,x,m): # farthest place inside f on the way out from the middle line, for every angle; 0: the way misses it
    r=np.linspace(0,1.0,201)[None,:]; v=f(x,m+_es[:,None]*r,_ec[:,None]*r)<1; hit=v.any(1); i=200-np.argmax(v[:,::-1],1); lo=i/200.; hi=lo+.005
    for _ in range(18): c=(lo+hi)/2; g=f(x,m+_es*c,_ec*c)<1; lo,hi=np.where(g,c,lo),np.where(g,hi,c)
    return np.where(hit,lo,0.)
def melt(a,b,k): return np.maximum(a,b)+(np.maximum(k-np.abs(a-b),0)/k)**2*k/4 if k>1e-6 else np.maximum(a,b)
@__import__('functools').lru_cache(None)
def housing(x,cooler):
    m=EM(x); w=step(-2.10,-1.30,x); r=0.
    if w<1: r=melt(way_out(UP,x,m),way_out(LO,x,m),.05*step(XI,-1.70,x))
    if w>0: r=r*(1-w)+way_out(BOX,x,m)*w
    if cooler:
        c=way_out(COOL,x,m)
        if x<-.755: r=melt(r,c,.022)
    return r
_cx=np.linspace(-.755,1.0,40); _eb,_ew=smooth(EBOT),smooth(EWID); _cy=np.array([math.atan2(float(_eb(x))+.035-float(EM(x)),float(_ew(x))-.02) for x in _cx])
def lean(x,th): # the angle that belongs to the name of a place
    if x<=-.755 or th>=0: return th
    c0,c=_cy[0],float(np.interp(x,_cx,_cy)); return -math.pi/2+(th+math.pi/2)*(c+math.pi/2)/(c0+math.pi/2) if th<c0 else th*c/c0
def housing_skin(cooler):
    def P(x,th): x=min(XE,max(XI,x)); at_th=abs(th)>HP-1e-6; th=lean(x,th); r=float(np.interp(th,ERAY,housing(round(x,6),cooler))); return (x,EM(x)+math.sin(th)*r,0. if at_th else max(0.,math.cos(th))*r)
    return Skin(lambda x,th:(x,*P(x,th)[1:]),EM)
EY=-.335
@__import__('functools').lru_cache(None)
def _front(x): return way_out(UP,x,EY)
def front(x,th): x_=min(XI+.02,max(XF,x)); r=float(np.interp(th,ERAY,_front(round(x_,6)))); return (x,EY+math.sin(th)*r,max(0.,math.cos(th))*r if abs(th)<HP-1e-6 else 0.)
FRONT,COWL1,COWL2=Skin(front,lambda x:EY),housing_skin(False),housing_skin(True) # ring behind the propeller; housing down to the opening of the oil cooler; the rest with the oil cooler
class Housing(Skin): # all three, for whoever asks for a place on the housing
    def __init__(s): pass
    def of(s,x): return FRONT if x<XI-1e-6 else COWL1 if x<XC-1e-6 else COWL2
    def P(s,x,th): return s.of(x).P(x,th)
    def mid(s,x): return s.of(x).mid(x)
    def n(s,x,th,h=.012): return s.of(x).n(x,th,h)
    def way(s,x,th): return s.of(x).way(x,th)
ENG=Housing()
# front and rear edge of the wing by the distance from the middle
LEX=smooth([(0,-.98),(.75,-.972),(1.0,-.935),(2.0,-.915),(2.95,-.925),(3.1,-.915),(3.3,-.860),(3.55,-.742),(3.9,-.612),(5,-.552),(6.5,-.492),(8.0,-.430),(8.2,-.383),(8.30,-.346),(8.36,-.318),(8.46,-.232),(8.56,-.128),(8.64,-.036),(8.685,.022)])
TEX=smooth([(0,1.83),(.64,1.83),(.74,1.72),(.90,1.52),(1.15,1.425),(2.6,1.418),(2.95,1.40),(3.3,1.33),(3.9,1.215),(5,1.01),(6.5,.765),(8.0,.50),(8.3,.464),(8.46,.470),(8.64,.493)])
LIFT=lambda z:.058*min(1.,max(0.,(z-6)/2.4)) # the outer end of the wing stands a little higher than its straight line
LEY=lambda z:-.905+.0963*(z-.7)+LIFT(z)
TEY=lambda z:float(np.interp(z,[0,.7,1.3,8.3],[-.905,-.905,-.945,-.195]))+.107*max(0.,z-8.3)+LIFT(z)
if __name__=='__main__':
    print('cabin',Y1,Z1)
    for x in(-7.26,-7.2,-7,-6.5,-6,-5.3,-5,-4.7,-4.3,-4,-3,-2.5,0,3,4.5,6,7.5,9,9.32): print(x,[tuple(round(float(q),3) for q in body(x,ang(a))[1:]) for a in(-90,-45,0,45,90)])
