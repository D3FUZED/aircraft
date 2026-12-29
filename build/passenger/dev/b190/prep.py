# prep.py: ../venv/bin/python -I dev/b190/prep.py (from w4). Builds the whole aircraft: xml/b190.ac, xml/b190.xml (how doors and gear move), xml/b190_normals.npz and outlines.json (what paint.py has to draw round)
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from shape import *; from place import uv,at as px
pi=math.pi; HP=pi/2
NOSEUP=1.245 # degrees: the real one stands nose up; everything here is built with the row of windows level and turned at the very end
LEVEL='level' in sys.argv # for laying it over photos: not turned, into xml/b190lv.ac
if not LEVEL: TURN[:]=[math.cos(ang(NOSEUP)),-math.sin(ang(NOSEUP)),0.]
LINES=defaultdict(list) # outlines for the painter: region -> [(what, [(a,b)...])]
SIDES=((1,'L'),(-1,'R'))
mir=lambda p,s:A(p[0],p[1],p[2]*s)
# ---------------------------------------------------------------- body
K=.9
def par(S,L): return [(x,S.th(x,y)*K) for x,y in L] # outline given by side view places
_q=np.linspace(-HP,HP,721); _p=np.array([CAB(t) for t in _q]); _l=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(_p,axis=0),axis=1))])
TH=[-HP]+[ang(a) for a in(-77,-67,-60,-53,-45,-30,-8,15,32,42,50,57,65,73,81)]+[HP] # close together where the round of the body is tight
def skin(S,xs,ths,loops,near=.05,thin=lambda x,j:True,least=.12,more=()): # triangles of a half skin in (x, angle)
    X=np.array(xs); Z=np.concatenate([[0],np.cumsum(np.maximum(np.diff(X),least))]); go=lambda x:float(np.interp(x,X,Z)); re_=lambda z:float(np.interp(z,Z,X)) # rings that lie close together are spread for the triangulation
    g=[(go(x),t*K) for i,x in enumerate(xs) for j,t in enumerate(ths) if thin(x,j)]+[(go(x),t*K) for x,t in more]; tr=lambda j:thin(xs[0],j); tl=[t for j,t in enumerate(ths) if tr(j)]
    b=[(go(x),-HP*K) for x in xs]+[(go(xs[-1]),t*K) for j,t in enumerate(ths) if 0<j<len(ths)-1 and (not hasattr(thin,'end') or thin(xs[-1],j))]+[(go(x),HP*K) for x in xs[::-1]]+[(go(xs[0]),t*K) for t in tl[1:-1][::-1]]
    v,F=sheet(g,{n:[(go(x),y) for x,y in L] for n,L in loops.items()},b,near); return [(round(re_(x),6),y/K) for x,y in v],F
class Laid: # one half of a skin with everything worked out: places, directions, ways
    def __init__(s,S,v,c=(0,0,0)): s.S=S; s.v=v; s.p=[A(*S.P(x,t)) for x,t in v]; s.n=[S.n(x,t) for x,t in v]; s.w=[S.way(x,t) for x,t in v]; s.c=A(*c); s.b={}
    def dirs(s,t,n): # directions at the corners of a triangle. Where nose and windscreen meet there is an edge: each side keeps its own
        x=np.mean([s.v[i][0] for i in t]); a=np.mean([s.v[i][1] for i in t])
        if s.S is not BODY or not -5.5<x<-4.2: return [s.n[i] for i in t]
        q=PIT if n in('screen','rubber','frame') or which(float(x),float(a)) else BOW
        for i in t:
            if (i,q) not in s.b: s.b[i,q]=q.n(*s.v[i])
            x_,a_=s.v[i]
            if n not in('screen','rubber','frame') and a_<ang(44) and (i,0) not in s.b:
                d=float(np.interp(a_,[ang(25),ang(44)],[.22,.03])); w=(x_-float(np.interp(a_,np.radians([20,30,40,50]),[-4.936,-4.995,-5.055,-5.072]))+d)/(2*d); w=min(1.,max(0.,w)); w=w*w*(3-2*w); s.b[i,0]=unit(PIT.n(x_,a_)*w+BOW.n(x_,a_)*(1-w))
        return [s.b[i,0] if n not in('screen','rubber','frame') and s.v[i][1]<ang(44) else s.b[i,q] for i in t]
def lay(o,L,F,side,reg,m='white',pick=None,normals=True): # triangles of one name into an object; side 1: the half as it is, -1: mirrored
    for t,n in F:
        if pick is not None and n!=pick: continue
        t=t if side>0 else t[::-1]; P=[mir(L.p[i],side)+L.c for i in t]; N=[mir(q,side) for q in L.dirs(t,n)]
        face(o,P,[uv(reg,L.v[i][0],L.w[i]) for i in t] if reg else None,m,N if normals and reg else None)
def edge(F,name): # outline of a named patch as pairs of corners, the patch on the left
    E=set()
    for t,n in F:
        if n!=name: continue
        for a,b in zip(t,t[1:]+t[:1]):
            if (b,a) in E: E.discard((b,a))
            else: E.add((a,b))
    return E
def leaf(o,L,F,name,side,deep,m,rim='leg',shrink=.012,skip=None): # inner sheet and rim of a door cut from a skin
    I=set(i for t,n in F if n==name for i in t); cx=np.mean([L.v[i][0] for i in I]); R=(max(L.v[i][0] for i in I)-min(L.v[i][0] for i in I))/2
    q={i:mir(L.p[i]-L.n[i]*deep-A((L.v[i][0]-cx)/R*shrink,0,0),side)+L.c for i in I}; p={i:mir(L.p[i],side)+L.c for i in I}
    for t,n in F:
        if n==name: face(o,[q[i] for i in(t[::-1] if side>0 else t)],None,m)
    for a,b in edge(F,name):
        if skip and skip(L.v[a],L.v[b]): continue
        c=(p[a]+p[b])/2; mid=mir(A(cx,c[1],c[2]*side) if 0 else A(cx,np.mean([p[i][1] for i in I]),c[2]*side),side) if side>0 else A(cx,np.mean([p[i][1] for i in I]),c[2]); quad(o,[p[a],p[b],q[b],q[a]],rim,c-mid)
def jamb(o,L,F,name,side,deep,m,skip=None): # rim of the hole
    I=set(i for t,n in F if n==name for i in t); my=np.mean([L.p[i][1] for i in I]); cx=np.mean([L.v[i][0] for i in I]); f=lambda i,d:mir(L.p[i]-L.n[i]*d,side)+L.c
    for a,b in edge(F,name):
        if skip and skip(L.v[a],L.v[b]): continue
        q=[f(a,0),f(b,0),f(b,deep),f(a,deep)]; c=(q[0]+q[1])/2; quad(o,q,m,A(cx,my+L.c[1],c[2])-c)
XS=[TIP+v for v in(0,.0035,.014,.034,.064,.105,.155,.215,.285)]+[SEAM_,-6.72,-6.57,-6.38,-6.15,-5.89,-5.60,-5.32,-5.16,-5.03,-4.90,-4.78,-4.66,-4.53,-4.39,-4.23,-4.05,-3.76,-3.55,-3.25,-2.95,-2.55,-1.9,-.9,.3,1.4,2.4,3.3,4.06,4.5,4.95,5.475,5.85,6.25,6.75,7.3,7.9,8.5,8.95,9.32]
thin=lambda x,j:not(j%2 and x<TIP+.05) and not(j%4 and x<TIP+.01)
def onpit(y,z): # the place on the glass of the cockpit with this height and distance from the middle: x and angle
    a,b=-5.3,-3.6
    for _ in range(40):
        c=(a+b)/2; t=math.atan2(y-MID(c),z); p=cockpit(c,min(t,HP)); a,b=(a,c) if math.hypot(p[1]-MID(c),p[2])>math.hypot(y-MID(c),z) else (c,b)
    return c,min(HP,math.atan2(y-MID(c),z))
def meetline(t): # where the nose ends and the windscreen begins, at one angle
    a,b=-5.15,-4.7
    for _ in range(30): c=(a+b)/2; a,b=(a,c) if which(c,t) else (c,b)
    return b,t
def round3(P,r,n=3): # polygon with its corners cut round
    R=[]; P=[A(*p) for p in P]
    for i,p in enumerate(P):
        a,b=P[i-1]-p,P[(i+1)%len(P)]-p; a,b=a/np.linalg.norm(a),b/np.linalg.norm(b)
        for t in np.linspace(0,1,n+1): R.append(tuple(p+a*r*(1-t)**2+b*r*t**2))
    return R
FRAME=[meetline(ang(a)) for a in(90,82,74,66,58,50,44)]+[onpit(y,z) for y,z in((.0785,.562),(.066,.610),(.062,.640),(.072,.6545),(.13,.653),(.22,.645),(.31,.634),(.392,.619),(.438,.603),(.466,.568),(.482,.500),(.497,.390),(.509,.260),(.516,.130),(.518,0))] # metal frame of the windscreen: from the middle of its foot outwards, up its side and back along the top, after a photo from straight ahead
GLASSP=[(.189,.042),(.187,.15),(.181,.25),(.169,.35),(.153,.44),(.132,.525),(.110,.597),(.096,.630),(.103,.6415),(.16,.6355),(.23,.6275),(.32,.614),(.390,.600),(.426,.584),(.446,.552),(.458,.490),(.469,.400),(.481,.280),(.488,.150),(.490,.055),(.480,.042),(.34,.042)]
def widen(L,d): # outline moved outwards by d
    P=np.array(L); e=np.roll(P,-1,0)-P; e/=np.linalg.norm(e,axis=1)[:,None]; n=np.stack([e[:,1],-e[:,0]],1)*(1 if np.sum(P[:,0]*np.roll(P[:,1],-1)-np.roll(P[:,0],-1)*P[:,1])>0 else -1); m=n+np.roll(n,1,0); return [tuple(v) for v in P+m/np.maximum(.8,(m*m).sum(1)/2)[:,None]*d]
rubber=[(x,t*K) for x,t in(onpit(*q) for q in widen(GLASSP,.0085))] # a strip of its own, so that it stays sharp from close by
frame_=[(x,t*K) for x,t in FRAME]; screen=[(x,t*K) for x,t in(onpit(*q) for q in GLASSP)]
tri_=round3([(-4.742,.092),(-4.458,.088),(-4.470,.352)],.030)
def drop(x0,x1,y0,y1,r0,r1,n=5): # the window behind it: a D lying on its side, its rear edge one large round
    a=rounded(x0,x1,y0,y1,(r0,r1,r1,r0),n); return a
pane=drop(-4.385,-3.962,.080,.424,.040,.166,5)
L1=(-3.76,-2.95,-.85,.925); C1=(4.06,5.475,-.745,.91); C1P=[(4.06,-.745),(5.16,-.745),(5.475,-.615),(5.475,.845),(4.06,.980)] # cargo door: its top edge goes down with the roof
def doorline(b,r,step=.3): return dense(rounded(b[0],b[1],b[2],b[3],r,5),step)
def fix(L): # near the crown the side view height says little: take the way along the skin instead
    return [(x,BODY.th(x,y)*K) for x,y in L]
def cross(L): # upright edges get a corner on every row of the skin: the light would zigzag along them
    R=[]
    for a,b in zip(L,L[1:]+L[:1]):
        R.append(a); q=sorted((t*K-a[1])/(b[1]-a[1]) for t in TH if abs(b[1]-a[1])>1e-6 and min(a[1],b[1])<t*K<max(a[1],b[1])) if abs(b[0]-a[0])<.02 else []
        R+=[(a[0]+(b[0]-a[0])*w,a[1]+(b[1]-a[1])*w) for w in q if w*math.dist(a,b)>.05 and (1-w)*math.dist(a,b)>.05]
    return R
l1=cross(fix(dense(rounded(L1[0],L1[1],L1[2],L1[3],(.10,.10,.24,.14),5),.45)[:-3]+[(L1[0],y) for y in(.70,.60,.49,.36,.20,0,-.25,-.5)])); c1=cross(fix(dense([tuple(p) for p in round3(C1P,.15,4)],.45)))
# front wheel: a plate that hangs in front of the leg and closes the front of the well, and two doors behind it
FP=(-6.79,-6.385,.25,.160); FW=(-6.385,-5.32,.14)
def under(S,L): return [(x,(S.under(x,z) if z>1e-6 else -HP)*K) for x,z in L]
plate=under(BODY,[(FP[0],0),(-6.595,0),(FP[1],0),(FP[1],.08),(FP[1],FP[3]),(-6.585,.172),(-6.60,.180),(-6.612,.246),(-6.622,FP[2]),(-6.70,FP[2]),(-6.775,FP[2]-.006),(FP[0],FP[2]-.025),(FP[0],.12)])
well=under(BODY,[(FW[0],0),(-6.0,0),(-5.7,0),(FW[1],0),(FW[1],FW[2]/2),(FW[1],FW[2]),(-5.7,FW[2]),(-6.0,FW[2]),(FW[0],FW[2]),(FW[0],FW[2]/2)])
EXTRA=[] # more places above and below the doors, where the round of the body is tight
for L in(l1,c1):
    lx=None; mid_=np.mean([p[0] for p in L]); xs_=[p[0] for p in L]
    for s_ in(-1,1):
        lx=None
        for x,y in sorted((p for p in L if p[1]*s_>0 and min(xs_)+.08<p[0]<max(xs_)-.08),key=lambda p:p[0]):
            if lx is None or x-lx>.17: lx=x; EXTRA+=[(x,t) for t in TH[1:-1] if (t*s_-y/K*s_)>.055 and min(abs(x-q) for q in XS)>.08]
from scipy.spatial import ConvexHull
_w=par(BODY,tri_)+par(BODY,pane); _h=[_w[i] for i in ConvexHull(A(*_w)).vertices]; _s=A(*[(x,t*K) for x,t in(onpit(y,z) for y,z in((.062,.640),(.072,.6545),(.13,.653),(.22,.645),(.31,.634),(.392,.619)))]); _d=unit(_s[-1]-_s[1]); _n=A(-_d[1],_d[0]); _n=_n if (A(*_h).mean(0)-_s.mean(0))@_n>0 else -_n; _o=float((_s@_n).max())+.007; print('room between window and frame',round(float((A(*_h)@_n).min())-_o+.007,3)); _b=[tuple(A(*p)+A(math.cos(q),math.sin(q))*.045) for p in _h for q in np.linspace(0,2*pi,16,endpoint=False)]; _b=[_b[i] for i in ConvexHull(A(*_b)).vertices]; _c=[]; [_c.append(p) for p in _b if not _c or math.dist(p,_c[-1])>.035]; cwin=[]
for p,q in zip(_c,_c[1:]+_c[:1]): # cut off along the frame of the windscreen
    u_,v_=[float(A(*w)@_n)-_o for w in(p,q)]
    if u_>=0: cwin.append(tuple(p))
    if u_*v_<0: cwin.append(tuple(A(*p)+(A(*q)-A(*p))*u_/(u_-v_)))
print('piece with the side windows',[(round(a,3),round(b,3)) for a,b in cwin]) # one piece of skin with both side windows of the cockpit, in finer pixels
print('body'); BL,BF=skin(BODY,XS,TH,dict(screen=screen,rubber=rubber,frame=frame_,cwin=cwin,L1=l1,C1=c1,plate=plate,well=well),.045,thin,more=EXTRA); duct=par(BODY,[(-6.02,-.838),(-5.865,-.862),(-5.71,-.886),(-5.71,-.794),(-5.865,-.816)]); BR,BG=skin(BODY,XS,TH,dict(duct=duct,screen=screen,rubber=rubber,frame=frame_,cwin=cwin,plate=plate,well=well),.045,thin)
LL,LR=Laid(BODY,BL),Laid(BODY,BR)
for s,k,L,F in((1,'L',LL,BF),(-1,'R',LR,BG)):
    lay(ob('body',38,'b190.png'),L,F,s,'body'+k,pick='')
    lay(ob('screenframe',38,'b190g.png'),L,F,s,'frame'+k,pick='frame'); lay(ob('screenrubber',38),L,F,s,None,'black',pick='rubber')
    lay(ob('cockpitside',38,'b190g.png'),L,F,s,'cwin'+k,pick='cwin')
    for n in('screen',): lay(ob('cockpitglass',38,'b190.png'),L,F,s,'body'+k,'glass',pick=n) # in the same picture as the skin round it, so that the lighter shapes keep the windows
    lay(ob('NoseGearDoorPlate',38,'b190.png'),L,F,s,'body'+k,pick='plate'); lay(ob('NoseGearDoor'+k,38,'b190.png'),L,F,s,'body'+k,pick='well')
    seam=lambda a,b:a[1]<-HP+1e-4 and b[1]<-HP+1e-4
    leaf(ob('NoseGearDoorPlate'),L,F,'plate',s,.018,'leg','leg',.004,seam); leaf(ob('NoseGearDoor'+k),L,F,'well',s,.014,'leg','leg',.004,seam)
    jamb(ob('wells'),L,F,'plate',s,.05,'bay',lambda a,b:seam(a,b) or abs(a[0]-FP[1])+abs(b[0]-FP[1])<1e-4); jamb(ob('wells'),L,F,'well',s,.05,'bay',lambda a,b:seam(a,b) or abs(a[0]-FP[1])+abs(b[0]-FP[1])<1e-4)
    for n,o_ in(('tri',tri_),('pane',pane)): o_=[(x,BODY.way(x,t/K)) for x,t in par(BODY,dense(o_,.03))]; LINES['body'+k].append((n,[(*a,*b) for a,b in zip(o_,o_[1:]+o_[:1])]))
    for n in('screen','rubber','frame','L1','C1','plate','well','duct'):
        E=[(L.v[a][0],L.w[a],L.v[b][0],L.w[b]) for a,b in edge(F,n)]
        if E: LINES['body'+k].append((n,E))
q=[A(*BODY.P(x,t/K)) for x,t in duct]; n_=BODY.n(-5.8,duct[0][1]/K); d_=[mir(p-n_*d,-1) for p,d in zip(q,(0,.026,.055,.055,.026))]; q=[mir(p,-1) for p in q]; o=ob('inlets') # the triangle on the right side of the nose: its floor sinks in to the open rear end
fl=[(d_[0],d_[1],d_[4]),(d_[1],d_[2],d_[3],d_[4]),(q[0],q[1],d_[1]),(q[1],q[2],d_[2],d_[1]),(q[0],q[4],d_[4]),(q[4],q[3],d_[3],d_[4]),(q[2],q[3],d_[3],d_[2])]; no=mir(n_,-1)
for P,m_ in zip(fl,('black','black','dark','dark','dark','dark','black')):
    P=list(P); w=np.cross(P[1]-P[0],P[2]-P[0]); g_=no if len(P)==3 and P[0] is d_[0] or P[0] is d_[1] else A(-1,0,0) if m_=='black' else (d_[1]+d_[4])/2-(P[0]+P[1])/2; face(o,P if w@g_>0 else P[::-1],None,m_)
e=[BODY.P(9.32,t) for t in TH]; ring=[A(*p) for p in e]+[mir(p,-1) for p in e[1:-1][::-1]]; face(ob('body',38,'b190.png'),ring,[uv('bodyL',9.32,(p[1]-.26)) for p in ring]) # slanting end of the tail
zs=lambda x,z:BODY.P(x,BODY.under(x,z))[1]
def endwall(S,x,zz,top,C,r,zt=None): # wall across a well, its lower edge along the skin
    P=[A(x,S.P(x,S.under(x,abs(z)) if abs(z)>1e-6 else -HP)[1]+.004,z)+C for z in np.linspace(-zz,zz,9)]+[A(x,top,zt or zz)+C,A(x,top,-(zt or zz))+C]; P=P if np.cross(P[8]-P[0],P[9]-P[0])[0]*r>0 else P[::-1]; face(ob('wells'),P[9 if 0 else 0:],None,'bay')
WX=[-6.81,-6.7,-6.58,-6.38,-5.8,-5.30]; WL_=[.268,.268,.268,.215,.215,.215]; WT_=[min(.215,.62*body(x,-.6)[2]) for x in WX] # its walls: half width at the skin and at the ceiling
for s in(1,-1): # well of the front wheel, open below
    for i in range(5): (a,b),(za,zb),(ta,tb)=WX[i:i+2],WL_[i:i+2],WT_[i:i+2]; quad(ob('wells'),[(a,zs(a,za)+.004,za*s),(b,zs(b,zb)+.004,zb*s),(b,-.42,tb*s),(a,-.42,ta*s)],'bay',(0,0,-s))
for i in range(5): (a,b),(ta,tb)=WX[i:i+2],WT_[i:i+2]; quad(ob('wells'),[(a,-.42,-ta),(b,-.42,-tb),(b,-.42,tb),(a,-.42,ta)],'bay',(0,-1,0))
for i,r in((0,1),(-1,-1)): endwall(BODY,WX[i],WL_[i],-.42,A(0,0,0),r,WT_[i])
# ---------------------------------------------------------------- doors, their stairs and struts
def rx(p,c,a): y,z=p[1]-c[1],p[2]-c[2]; q=ang(a); return A(p[0],c[1]+y*math.cos(q)-z*math.sin(q),c[2]+y*math.sin(q)+z*math.cos(q)) # turn about the length of the aircraft
GROUND=lambda x:-2.191+(x+6.763)*(.156/7.263)
def cabw(y): return BODY.P(-3.3,BODY.th(-3.3,y))[2]
CF=-.4918 # floor of the hold, 1.45 m above the ground
for n,o,L_ in(('L1','doorL1',L1),('C1','doorC1',C1)):
    lay(ob(o,38,'b190.png'),LL,BF,1,'bodyL',pick=n); leaf(ob(o),LL,BF,n,1,.045,'white','white'); jamb(ob('jambs'),LL,BF,n,1,.10,'leg')
    I=[(a,b) for a,b in edge(BF,n)]; q_={i:LL.p[i]-LL.n[i]*.10 for e in I for i in e} # inner frame: it makes the opening smaller all round
    def lip(p,n=n):
        if n=='L1': return A(min(L1[1]-.055,max(L1[0]+.055,p[0])),min(L1[3]-.075,max(L1[2]+.035,p[1])),0)
        return A(min(5.43,max(4.11,p[0])),min(.83,max(CF,p[1])),0)
    for a,b in I:
        pa,pb=[lip(q_[i]) for i in(a,b)]
        for p in(pa,pb): p[2]=BODY.P(p[0],BODY.th(p[0],p[1]))[2]-.135
        quad(ob('jambs'),[q_[a],q_[b],pb,pa],'leg' if n=='L1' else 'hold',(0,0,1))
HL=A(0,L1[2],cabw(L1[2])-.004); inner=[(y,cabw(y)-.045) for y in np.linspace(L1[2]+.02,L1[3]-.03,15)]
low=lambda a:min(rx((0,y,z+.045),HL,a)[1] for y,z in inner); a=120.
while low(a)>GROUND(-3.35)+.155: a+=.25
AL=a; print('stairs open',AL,'lowest',low(AL)-GROUND(-3.35))
O_=[rx((0,y,z),HL,AL) for y,z in inner]; Oy=[p[1] for p in O_][::-1]; Oz=[p[2] for p in O_][::-1]; zc=lambda y:float(np.interp(y,Oy,Oz))
st=ob('doorL1'); slim=lambda p:min(0.,BODY.P(p[0],BODY.th(p[0],min(.9,max(-.8,p[1]))))[2]-cabw(min(.9,max(-.8,p[1])))) # the body gets narrower towards the front of the door
back=lambda *P:[q+A(0,0,slim(q)) for q in(rx(p,HL,-AL) for p in P)]
def bx(o,x0,x1,q,m): # block with a side view in the open position, laid back into the closed one
    n=len(q); c=np.mean(q,0)
    for x,r in((x0,-1),(x1,1)):
        P=back(*[(x,y,z) for z,y in q]); face(o,P if np.cross(P[1]-P[0],P[2]-P[0])[0]*r>0 else P[::-1],None,m if isinstance(m,str) else m[0])
    for i in range(n):
        (z0,y0),(z1,y1)=q[i],q[(i+1)%n]; r=A(0,(y0+y1)/2-c[1],(z0+z1)/2-c[0]); rr=rx(r,(0,0,0),-AL); quad(o,back((x0,y0,z0),(x1,y0,z0),(x1,y1,z1),(x0,y1,z1)),m if isinstance(m,str) else m[1 if y1==y0 and r[1]>0 else 0],rr)
N=5; top=L1[2]; H1=(top-min(Oy)-.05)/N; X0,X1=L1[0]+.055,L1[1]-.055
for i in range(N): # black treads as separate plates, below each a narrower white block, so that one looks past it
    y=top-i*H1; z0=zc(y)+(.004 if i else .012); z1=(zc(y-H1) if i<N-1 else min(max(Oz)-.03,z0+.27))+.045; bx(st,X0+.015,X1-.015,[(z0,y-.024),(z1,y-.024),(z1,y),(z0,y)],('dark','grip'))
    if i<N-1: zr=z1-.075; w_=.10; P=lambda *q:back(*q); y1=y-.024; y2=y-H1; quad(st,P((X0+w_,y2,zr),(X1-w_,y2,zr),(X1-w_,y1,zr),(X0+w_,y1,zr)),'white',rx(A(0,0,1),(0,0,0),-AL)); [quad(st,P((x,y2,zr),(x,y1,zr),(x,y1,zc(y1)+.01),(x,y2,zc(y2)-.05)),'white',(r,0,0)) for x,r in((X0+w_,-1),(X1-w_,1))]
tang=[unit(A(0,*(O_[min(i+1,14)]-O_[max(i-1,0)])[1:])) for i in range(15)]
up=[p+A(0,-t[2],t[1])*(-1)*(.150 if 2<i<12 else .075+.075*max(0,min(i,14-i))/3) for i,(p,t) in enumerate(zip(O_,tang))]; up=[p if p[1]>=o[1] else 2*o-p for p,o in zip(up,O_)]
for x0,x1 in((X0-.03,X0+.012),(X1-.012,X1+.03)): # white beams on both sides, in the soft curve of the door, with bolts
    c=[0,2,4,6,8,10,12,14]; Q=[back(A(x0,*O_[i][1:]),A(x0,*up[i][1:]),A(x1,*up[i][1:]),A(x1,*O_[i][1:])) for i in c]; dn=lambda v:rx(A(*v),(0,0,0),-AL)
    for i,(p,q) in enumerate(zip(Q,Q[1:])):
        n_=np.cross(np.subtract(q[1],p[1]),A(1,0,0)); n_=n_ if n_@(p[1]-p[0])>0 else -n_
        quad(st,[p[0],p[1],q[1],q[0]],'white',A(-1,0,0)); quad(st,[p[1],p[2],q[2],q[1]],'white',n_); quad(st,[p[2],p[3],q[3],q[2]],'white',A(1,0,0))
    for w in(0,-1): quad(st,Q[w],'white',Q[w][0]-Q[1 if w==0 else -2][0])
    xo=x0-.0015 if x0<X0 else x1+.0015
    for i in(2,5,8,11): m_=(O_[i]*.5+up[i]*.5); t_=tang[i]; n_=A(0,-t_[2],t_[1]); quad(st,back(*[A(xo,*(m_+t_*a+n_*b)[1:]) for a,b in((-.012,0),(0,-.012),(.012,0),(0,.012))]),'dark',A(1 if xo>x1 else -1,0,0))
def swing(name,F,Q,c,a,m,r,rest=None): # rope or strut from the frame F to a place Q on the open door; it swings about F. rest: where it points while the door is closed
    F,Q=A(*F),A(*Q); q=rx(Q,c,-a) if rest is None else F+A(*rest); f=math.degrees(math.atan2(*(Q-F)[[2,1]])); g=math.degrees(math.atan2(*(q-F)[[2,1]])); d=(f-g+180)%360-180; bar(ob(name),F,rx(Q,F,-d),r,r,m,(1,0,0)); move('rotate',[name],'door/'+name,[(0,0),(1,d)],F,(1,0,0))
for x,k,ft in((X0+.0,'A',.36),(X1-.0,'B',.80)): # posts and ropes
    a0=(x,O_[4][1]+.10,O_[4][2]+.05); b0=(x,a0[1]+.50,a0[2]+.50); e0=(x,O_[12][1]+.08,O_[12][2]+.02); P=back(a0,b0,e0); bar(st,P[0],P[1],.020,.020,'steel',(1,0,0)); bar(st,P[1],P[2],.010,.010,'steel',(1,0,0)); swing('L1rope'+k,(x,ft,cabw(ft)-.075),b0,HL,AL,'steel',.010)
move('rotate',['doorL1'],'door/L1',[(0,0),(1,AL)],HL,(1,0,0))
H0,H1_=[A(*BODY.P(x,BODY.th(x,y)))-A(0,.004,.004) for x,y in((4.12,.966),(5.40,.846))]; HA=unit(H1_-H0); AC=-97.
def rot3(p,c,ax,a): p,c=A(*p),A(*c); v=p-c; q=ang(a); return c+v*math.cos(q)+np.cross(ax,v)*math.sin(q)+ax*(ax@v)*(1-math.cos(q))
for x in(C1[0]+.05,C1[1]-.05): # gas struts
    y=.34; z=BODY.P(x,BODY.th(x,y))[2]-.09; y1=.58; Q=rot3((x,y1,BODY.P(x,BODY.th(x,y1))[2]-.05),H0,HA,AC); swing('C1strut'+('A' if x<4.8 else 'B'),(x,y,z),(x,Q[1],Q[2]),H0,AC,'steel',.024,(0,-1,-.05))
q=A(4.76,C1[2]+.12,BODY.P(4.8,BODY.th(4.8,C1[2]+.12))[2]-.06); box(ob('doorC1'),q-A(.06,.012,.02),q+A(.06,.012,.02),'dark') # handle inside
move('rotate',['doorC1'],'door/C1',[(0,0),(1,AC)],H0,HA)
# rooms behind the doors, only there while a door is open
R=ob('cabinroom'); FL=-.80; ws=[BODY.th(0,y) for y in(FL,-.45,-.1,.3,.62)]+[HP*.62,HP*.82,HP]; sec=lambda x,t,s,k=.885:(x,BODY.P(x,t)[1]*(k if BODY.P(x,t)[1]>0 else 1),BODY.P(x,t)[2]*k*s)
def room(x0,x1,floor,fm,wm,seg,hole=None,k=.885): # walls and ceiling with a gap at the door
    lev=lambda x:max(floor,BODY.P(x,-HP)[1]+.075); ts=lambda x:[BODY.th(x,lev(x))]+[max(t,BODY.th(x,lev(x))+.01*i) for i,t in enumerate(ws[1:],1)]; at_=lambda x,t,i,s:A(x,lev(x),sec(x,t,s,k)[2]) if i==0 else A(*sec(x,t,s,k))
    for a,b in zip(seg,seg[1:]):
        for s in(1,-1):
            open_=s>0 and hole and hole[0]-.02<=(a+b)/2<=hole[1]+.02; qa,qb=([[BODY.th(x,hole[2]),HP*.82,HP] for x in(a,b)] if open_ else [ts(a),ts(b)]); j=1 if open_ else 0
            for i in range(len(qa)-1): m=(qa[i]+qa[i+1])/2; quad(R,[at_(a,qa[i],i+j,s),at_(b,qb[i],i+j,s),at_(b,qb[i+1],i+1,s),at_(a,qa[i+1],i+1,s)],wm,-A(0,math.sin(m),s*math.cos(m)))
        p,q=at_(a,ts(a)[0],0,1),at_(b,ts(b)[0],0,1); quad(R,[mir(p,-1),mir(q,-1),q,p],fm,(0,1,0))
    for x,r in((x0,1),(x1,-1)):
        t_=ts(x); P=[at_(x,t,i,1) for i,t in enumerate(t_)]+[at_(x,t,i,-1) for i,t in list(enumerate(t_))[::-1][1:]]; n=np.cross(P[2]-P[0],P[5]-P[0])[0]
        if x==-3.95: v,F_=sheet([(0.,9.)],dict(way=[(-.24,FL+.002),(.24,FL+.002),(.24,.74),(-.24,.74)]),[(p[2],p[1]) for p in P]); [quad(R,[A(x,v[i][1],v[i][0]) for i in t]+[A(x,v[t[2]][1],v[t[2]][0])],'gloom',(r,0,0)) for t,n_ in F_ if not n_]; continue
        face(R,P if n*r>0 else P[::-1],None,'gloom' if x<2 else 'end')
room(-3.95,.95,FL,'dark','gloom',[-3.95,-3.80,-2.91,.95],(L1[0]-.04,L1[1]+.04,L1[3]))
for i in range(3): # windows on the other side, a little daylight in the dark
    x=-1.90+.7685*i; c=A(*sec(x,BODY.th(x,.205),-1,.88)); face(R,[c+A(.12*math.cos(t),.19*math.sin(t),0)+A(0,0,.004) for t in np.linspace(0,2*pi,8,endpoint=False)],None,'day')
for q,n_ in(([(-3.93,FL,-.24),(-3.93,.74,-.24),(-4.30,.62,-.24),(-4.30,FL,-.24)],(0,0,1)),([(-3.93,FL,.24),(-3.93,.74,.24),(-4.30,.62,.24),(-4.30,FL,.24)],(0,0,-1)),([(-3.93,.74,-.24),(-3.93,.74,.24),(-4.30,.62,.24),(-4.30,.62,-.24)],(0,-1,0)),([(-3.93,FL,-.24),(-3.93,FL,.24),(-4.30,FL,.24),(-4.30,FL,-.24)],(0,1,0))): quad(R,q,'dark' if n_[1]>0 else 'gloom',n_)
quad(R,[(-4.30,FL,-.24),(-4.30,.24,-.24),(-4.30,.24,.24),(-4.30,FL,.24)],'dark',(1,0,0)); quad(R,[(-4.30,.24,-.24),(-4.30,.62,-.24),(-4.30,.62,.24),(-4.30,.24,.24)],'day',(1,0,0)) # way to the cockpit, daylight through its windscreen
for a,b,c,d in((-.29,-.24,FL,.79),(.24,.29,FL,.79),(-.24,.24,.74,.79)): quad(R,[(-3.925,c,a),(-3.925,d,a),(-3.925,d,b),(-3.925,c,b)],'frame',(1,0,0)) # frame round it
cf=CF; room(3.95,5.60,cf,'grey','hold',[3.95,4.03,4.6,5.1,5.51,5.60],(C1[0]-.04,C1[1]+.04,C1[3]),.90)
for z in np.linspace(-.42,.42,7): quad(R,[(5.55,-.45,z-.012),(5.55,.70,z-.012),(5.55,.70,z+.012),(5.55,-.45,z+.012)],'net',(-1,0,0))
for y in np.linspace(-.40,.6,6): quad(R,[(5.547,y-.012,-.44),(5.547,y+.012,-.44),(5.547,y+.012,.44),(5.547,y-.012,.44)],'net',(-1,0,0))
# ---------------------------------------------------------------- engine housings with their wells, doors and pipes
print('engines'); EZ=2.616
def between(f,a,b): # angle at which f changes its sign
    for _ in range(40): c=(a+b)/2; a,b=(c,b) if f(c)<0 else (a,c)
    return (a+b)/2
_u,_l=way_out(UP,XI,EM(XI)),way_out(LO,XI,EM(XI)); VAL=between(lambda t:float(np.interp(t,ERAY,_u)-np.interp(t,ERAY,_l)),-.3,.6) # the groove between the engine and its intake at the lip: an angle about the middle line
_u,_l=housing(XC,False),housing(XC,True); CSIDE=between(lambda t:.004-float(np.interp(t,ERAY,_l)-np.interp(t,ERAY,_u)),-1.3,-.5) # where the oil cooler begins at the side of its opening
ETH=[-HP]+[ang(a) for a in(-80,-71,-63,-57)]+[CSIDE,ang(-46),ang(-34),ang(-18),VAL-.10,VAL]+[ang(a) for a in(17,31,46,61,76)]+[HP]
_f=lambda t:FRONT.P(XI,t); FTH=[-HP]+[ang(a) for a in(-74,-58)]+[math.atan2(p[1]-EY,p[2]) for p in(COWL1.P(XI,t) for t in ETH if VAL-1e-9<=t<HP-1e-6)]+[HP]
EX1=[XI,-2.06,-1.95,-1.80,-1.60,XC]; EX2=[XC,-1.2,-1.0,-.90,-.85,-.81,-.775,-.745,-.45,-.19,.24,.685,.85,1.02,1.17,1.28,1.345,XE]
HO=(-.735,-.19,.312); GD=(-.19,.685,.312) # open hole for the wheels, doors behind it: from, to, half width: they hang at the very corner of the flat underside
K=.4; undere=lambda L:[(x,(COWL2.under(x,z) if z>1e-6 else -HP)*K) for x,z in L]
hole=undere([(HO[0],0),(HO[1],0),(HO[1],.22),(HO[1],HO[2]),(-.45,HO[2]),(HO[0]+.09,HO[2]),(HO[0]+.02,HO[2]-.07),(HO[0],.16)]); gd=undere([(GD[0],0),(.24,0),(GD[1],0),(GD[1],.22),(GD[1],GD[2]),(.24,GD[2]),(GD[0],GD[2]),(GD[0],.22)]); flat_=[(x,t/K) for x,t in undere([(.24,.22),(-.02,.22),(.46,.22)])]
few=lambda x,j:not(-.95<x<-.76 and ETH[j]>-.55) and not(x>-.76 and j in(9,11)) and not(x>.3 and j in(2,7)) and not(x>1.1 and j in(1,4,13,15)) # the rings that lie close together are only needed where the oil cooler ends
few.end=1
NAC=[(FRONT,*skin(FRONT,[XF,-2.255,XI],FTH,{},.02,least=.05)),(COWL1,*skin(COWL1,EX1,ETH,{},.02,least=.06)),(COWL2,*skin(COWL2,EX2,ETH,dict(hole=hole,door=gd),.03,few,least=.06,more=flat_))]; K=.9
seam=lambda a,b:a[1]<-HP+1e-4 and b[1]<-HP+1e-4
def scoop(o,rings,m): # rings of places joined to a pipe, seen from inside
    n=len(rings[0])
    for a,b in zip(rings,rings[1:]):
        c=(np.mean(a,0)+np.mean(b,0))/2
        for j in range(n): k=(j+1)%n; q=[a[j],a[k],b[k],b[j]]; quad(o,q,m,c-np.mean(q,0))
def fan(o,P,m,ref): # flat end, closed from its middle
    c=np.mean(P,0)
    for a in range(len(P)): q=[P[a],P[(a+1)%len(P)],c]; face(o,q if np.cross(q[1]-q[0],q[2]-q[0])@A(*ref)>0 else q[::-1],None,m)
# the opening of the intake seen from the front, in (z, y): half an oval from groove to groove, closed above by the round of the engine itself. SN: which way is out
_h=[VAL+.16]+[t for t in ETH if t<=VAL][::-1]; _o=lambda t:float(np.interp(t,ERAY,_l0)); _l0=way_out(LO,XI,EM(XI)); SM=[A(math.cos(t)*_o(t),EM(XI)+math.sin(t)*_o(t)) for t in _h]; SM[-1][0]=0.; SM=[p*A(-1,1) for p in SM[:-1]]+SM[::-1]; SN=[]
for i in range(len(SM)): t=SM[min(i+1,len(SM)-1)]-SM[max(i-1,0)]; SN.append(unit(A(t[1],-t[0])))
if sum(n@(p-A(0,-.65)) for n,p in zip(SN,SM))<0: SN=[-n for n in SN]
def endn(x,t): # the blunt end: from the direction of the side to straight back
    p_=lambda x,t:A(*COWL2.P(x,t)); a=p_(1.345,t); b=p_(1.345,min(HP,t+.02))-p_(1.345,max(-HP,t-.02)); f=unit(np.cross(p_(XE,t)-a,b)); f=f if f[0]>0 else -f; return unit(COWL2.n(1.345-.0125,t)+f) if x<1.36 else unit(f+A(1.5,0,0))
NDIR=[None,None,[endn(x,t) if x>1.33 else COWL2.n(max(x,-.755+.0125),t) if x>-.755 else COWL2.n(min(x,-.755-.0125),t) for x,t in NAC[2][1]]] # never across the place where the oil cooler ends
for s,k in SIDES:
    C=A(0,0,EZ*s)
    for h,io in((s,'o'),(-s,'i')): # h: side of the housing this half lies on
        reg='eng'+k+io; d=ob('MainGearDoor'+k+io,38,'b190e.png'); LINES[reg]=[]
        for (S_,v_,EF),nd_ in zip(NAC,NDIR):
            L=Laid(S_,v_,C); L.n=nd_ or L.n; lay(ob('nacelle'+k,38,'b190e.png'),L,EF,h,reg,pick='')
            if S_ is not COWL2: continue
            lay(d,L,EF,h,reg,pick='door'); leaf(d,L,EF,'door',h,.016,'leg','leg',.004,seam); sk=lambda a,b:seam(a,b) or abs(a[0]-HO[1])+abs(b[0]-HO[1])<1e-4
            jamb(ob('wells'),L,EF,'door',h,.04,'bay',sk); jamb(ob('wells'),L,EF,'hole',h,.04,'stain',sk)
            LINES[reg]+= [(n,[(L.v[a][0],L.w[a],L.v[b][0],L.w[b]) for a,b in edge(EF,n)]) for n in('hole','door')]
        hx,ty=GD[0],GD[1]; za=GD[2]; p0=A(hx,ENG.P(hx,ENG.under(hx,za))[1],za*h)+C; p1=A(ty,ENG.P(ty,ENG.under(ty,za))[1],za*h)+C
        move('rotate',['MainGearDoor'+k+io],'gear/gear[0]/position-norm',[(0,0),(.12,-86*h),(1,-86*h)],p0,p1-p0)
    # well: its front half is bare metal, browned by the heat, over the folded wheels; dark behind it
    w=ob('wellsmain',38,'b190e.png'); zz=.300; ex=lambda x,z:ENG.P(x,ENG.under(x,z))[1]+.004; CX_=[(HO[0]-.005,None),(-.715,-.80),(-.665,-.56),(-.58,-.445),(-.30,-.435),(-.17,-.50),(-.12,-.62),(.24,-.62),(GD[1]+.005,-.62)]
    top_=lambda x,y,z=0: ENG.P(x,ENG.under(x,z))[1]+.004 if y is None else y
    wq=lambda P,U,ref:(lambda n:face(w,P if n@A(*ref)>=0 else P[::-1],[uv('well',*q) for q in(U if n@A(*ref)>=0 else U[::-1])],'stain'))(np.cross(np.subtract(P[2],P[0]),np.subtract(P[3],P[1]))) # everything in it is in one picture: a = along, b = across the ceiling and down the walls
    for i,((a,ya),(b,yb)) in enumerate(zip(CX_,CX_[1:])):
        f=[A(a,top_(a,ya,z),z)+C for z in(-zz,0,zz)]; g=[A(b,top_(b,yb,z),z)+C for z in(-zz,0,zz)]
        if ya is None:
            for j in(0,1): wq([f[j],g[j],g[j+1],f[j+1]],[(a-.03,(j-1)*zz),(b,(j-1)*zz),(b,j*zz),(a-.03,j*zz)],(1,-.2,0))
        else: wq([f[0],g[0],g[2],f[2]],[(a,-zz),(b,-zz),(b,zz),(a,zz)],(1 if i<3 else -.5 if i in(4,5) else 0,-1,0))
        for q in(1,-1): wq([A(a,ex(a,zz),zz*q)+C,A(b,ex(b,zz),zz*q)+C,A(b,top_(b,yb,zz),zz*q)+C,A(a,top_(a,ya,zz),zz*q)+C],[(a,q*.72),(b,q*.72),(b,q*zz),(a,q*zz)],(0,0,-q))
    endwall(ENG,GD[1]+.005,zz,-.62,C,-1)
    # narrow dark gap behind the spinner
    f=[A(*FRONT.P(XF,t)) for t in FTH]; r0=f+[mir(p,-1) for p in f[1:-1][::-1]]; r1=[A(XF+.004,EY+(p[1]-EY)*.93,p[2]*.93) for p in r0]; o=ob('engfront'+k)
    for a in range(len(r0)): b=(a+1)%len(r0); quad(o,[r0[a]+C,r0[b]+C,r1[b]+C,r1[a]+C],'dark',(-1,0,0))
    fan(o,[p+C for p in r1],'black',(-1,0,0))
    # thick round lip of the intake in warm bare metal; it runs from groove to groove, black inside
    lp=ob('intakelip'+k,60,'b190e.png'); ring_=lambda d,x: [A(x,p[1]-n[1]*d,p[0]-n[0]*d)+C for p,n in zip(SM,SN)]; m_=len(SM)
    LR_=[(.0,XI,0.),(.006,XI-.028,25.),(.025,XI-.050,85.),(.046,XI-.040,135.),(.057,XI-.006,175.)]; rl=[ring_(d,x) for d,x,_ in LR_]
    for (r_a,(_,_,fa)),(r_b,(_,_,fb)) in zip(list(zip(rl,LR_)),list(zip(rl,LR_))[1:]):
        for a in range(m_-1):
            b=a+1; q=[r_a[a],r_a[b],r_b[b],r_b[a]]; ny=[SN[i][1]*math.cos(ang(f_)) for i,f_ in((a,fa),(b,fa),(b,fb),(a,fb))]; sn=(SN[a]+SN[b])/2; out=A(-math.sin(ang((fa+fb)/2)),sn[1]*math.cos(ang((fa+fb)/2)),sn[0]*math.cos(ang((fa+fb)/2)))
            t_=[uv('lip',.05+.02*(i%2),math.asin(max(-1,min(1,v)))*.25) for i,v in enumerate(ny)]; nn=np.cross(q[2]-q[0],q[3]-q[1]); face(lp,q if nn@out>=0 else q[::-1],t_ if nn@out>=0 else t_[::-1],'chrome')
    inn=[rl[-1],ring_(.062,-1.92)]
    for i in range(m_-1): quad(o,[inn[0][i],inn[0][i+1],inn[1][i+1],inn[1][i]],'black',-A(0,(SN[i]+SN[i+1])[1],(SN[i]+SN[i+1])[0]))
    fan(o,inn[1],'black',(-1,0,0)); rf=[A(*FRONT.P(XI,t)) for t in FTH[:4]]; rf=[mir(p,-1) for p in rf[1:]][::-1]+rf # the round of the engine is its roof
    for p,q in zip(rf,rf[1:]): quad(o,[p+C,q+C,q+C+A(.22,-.004,0),p+C+A(.22,-.004,0)],'black',(0,-1,0))
    # opening of the oil cooler: a thin lip, dark behind it
    ct=[t for t in ETH if t<=CSIDE+1e-9]; lo_,hi_=[[A(*S_.P(XC,t)) for t in ct] for S_ in(COWL2,COWL1)]; lo_,hi_=[[mir(p,-1) for p in q[1:]][::-1]+q for q in(lo_,hi_)]; ins=ob('engfront'+k)
    g=[p+(q-p)*min(1.,.013/max(1e-6,float(np.linalg.norm(q-p)))) for p,q in zip(lo_,hi_)]
    for i in range(len(g)-1):
        quad(ins,[lo_[i]+C,lo_[i+1]+C,g[i+1]+C,g[i]+C],'white',(-1,0,0)); e_=[g[j]+C+A(.17,0,0) for j in(i,i+1)]; quad(ins,[g[i]+C,g[i+1]+C,e_[1],e_[0]],'black',A(0,-.9,0)-A(0,*(g[i])[1:])); quad(ins,[hi_[i]+C,hi_[i+1]+C,e_[1],e_[0]],'black',(-1,-.2,0))
    # exhaust pipes: the one on the right hand side of each engine is longer and points upwards, the left one runs nearly level
    for h in(1,-1):
        P=[(-1.910,-.335,.245),(-1.900,-.333,.360),(-1.865,-.328,.455),(-1.800,-.318,.505),(-1.720,-.305,.530)] if h>0 else [(-1.955,-.335,.245),(-1.945,-.325,.370),(-1.895,-.302,.470),(-1.790,-.257,.525),(-1.550,-.153,.575)]
        P=[A(x,y,z*h)+C for x,y,z in P]; e=ob('exhaust'+k,50,'b190g.png'); cutat=lambda w,h=h:.25*w[2]*h; # the mouth is cut at an angle: its outer side reaches further back
        rr=[.094,.092,.090,.088,.0875]; n=16; R_=[]; al=[0.]
        for i in range(1,len(P)): al.append(al[-1]+float(np.linalg.norm(P[i]-P[i-1])))
        for i,p in enumerate(P): d=unit(P[min(i+1,4)]-P[max(i-1,0)]); u,v=frame(d); R_.append([p+(u*math.cos(a)+v*math.sin(a))*rr[i]+d*(cutat(u*math.cos(a)*rr[i]) if i==4 else 0.) for a in np.linspace(0,2*pi,n,endpoint=False)])
        d=unit(P[-1]-P[-2]); u,v=frame(d); R_+=[[P[-1]-d*(t-cutat(u*math.cos(a)*r))+(u*math.cos(a)+v*math.sin(a))*r for a in np.linspace(0,2*pi,n,endpoint=False)] for t,r in((-.001,.080),(.095,.072))]; al+=[al[-1]+.008]; al=[q*.515/al[-1] for q in al]
        for i in range(5):
            for j in range(n):
                b=(j+1)%n; q=[R_[i][j],R_[i][b],R_[i+1][b],R_[i+1][j]]; vv=lambda j:-.23+.46*j/n; t_=[uv('pipe',al[i],vv(j)),uv('pipe',al[i],vv(j+1)),uv('pipe',al[i+1],vv(j+1)),uv('pipe',al[i+1],vv(j))]; c=np.mean(q,0)-(P[min(i,4)]+P[min(i+1,4)])/2 if i<4 else d
                nn=np.cross(q[1]-q[0],q[2]-q[0]); face(e,q if nn@c>0 else q[::-1],t_ if nn@c>0 else t_[::-1],'hot')
        scoop(e,R_[5:],'black'); face(e,R_[6] if np.cross(R_[6][3]-R_[6][0],R_[6][5]-R_[6][0])@d>0 else R_[6][::-1],None,'black')
    # polished spinner: its picture is what it mirrors, by how far the skin looks up or down
    pf_=[(-2.975,0),(-2.966,.016),(-2.935,.044),(-2.86,.088),(-2.75,.133),(-2.62,.173),(-2.48,.203),(-2.350,.2175)]; sp=ob('spinner'+k,50,'b190e.png'); n_=20
    sl=[math.atan2(pf_[min(i+1,7)][1]-pf_[max(i-1,0)][1],pf_[min(i+1,7)][0]-pf_[max(i-1,0)][0]) for i in range(len(pf_))]; sl[0]=HP*.9
    for i in range(len(pf_)-1):
        for j in range(n_):
            a,b=2*pi*j/n_,2*pi*(j+1)/n_; q=[]; t_=[]
            for i_,w in((i,a),(i,b),(i+1,b),(i+1,a)):
                x,r=pf_[i_]
                if r<1e-6 and w==b: continue
                q.append(A(x,EY+r*math.cos(w),EZ*s+r*math.sin(w))); t_.append(uv('spin',.05+x+2.975,math.asin(max(-1,min(1,math.cos(w)*math.cos(sl[i_]))))*.25))
            o_=np.mean(q,0)-A(-2.0,EY,EZ*s); ok_=np.cross(q[1]-q[0],q[2]-q[0])@o_>0; face(sp,q if ok_ else q[::-1],t_ if ok_ else t_[::-1],'chrome')
# ---------------------------------------------------------------- wings with their upturned tips
print('wings'); from scipy.interpolate import PchipInterpolator as Pch
EB=(.105,.15) # how far the rubber reaches back above and below; it narrows towards its ends, so that they are round. The glass at the end of the wing reaches further
ST=[(z,LEX(z),LEY(z),TEX(z),TEY(z),float(np.interp(z,[0,.7,3.9,8.3],[.165,.172,.155,.125])),float(np.interp(z,[7.4,8.3],[1.,.4])),b_) for z,b_ in((.60,EB),(.75,EB),(1.08,EB),(1.37,EB),(2.262,EB),(2.325,EB),(2.905,EB),(2.970,EB),(3.14,EB),(3.18,(.05,.065)),(3.215,(.09,.12)),(3.34,EB),(3.55,EB),(3.9,EB),(5,EB),(6.6,EB),(8.23,EB),(8.285,(.085,.11)),(8.31,(.045,.06)))]
GL=(.12,.13) # glass over the lamps: a tray that runs back slantwise round the corner of the wing; the winglet begins right behind it
ST+=[(8.36,-.318,-.109,.465,-.133,.118,.35,GL),(8.46,-.232,-.099,.470,-.122,.113,.3,GL),(8.56,-.128,-.088,.483,-.110,.108,.3,GL),(8.635,-.042,-.072,.493,-.098,.105,.3,GL),(8.685,.022,-.045,.500,-.080,.10,.3,GL),(8.715,.060,-.010,.508,-.035,.10,.3,EB),(8.738,.098,.040,.518,.022,.10,.3,EB),(8.757,.150,.105,.535,.092,.10,.3,EB),(8.787,.288,.270,.577,.262,.095,.3,EB),(8.816,.430,.440,.622,.432,.09,.3,EB),(8.828,.505,.530,.650,.524,.05,.3,EB)] # the turn upwards is tight: solved together from eleven photos
YZ=np.array([(q[2],q[0]) for q in ST]); SW=np.concatenate([[ST[0][0]],ST[0][0]+np.cumsum(np.linalg.norm(np.diff(YZ,axis=0),axis=1))]); FN=9; NI=FN+1 # the front edge is the NIth place
def rib(q,i,T=None):
    z,x0,y0,x1,y1,t,cam,b_=q; d=unit(YZ[min(i+1,len(YZ)-1)]-YZ[max(i-1,0)]); up=A(0,d[1],-d[0]); c=x1-x0
    return [A(x0+c*a,y0+(y1-y0)*a,z)+up*u*c*(1 if z>1.15 else min(1,(TEX(1.15)-x0)/c)) for a,u,_ in foil(t,FN,cam,0.,(b_[0]/c,b_[1]/c),.0065)]
RW=[rib(q,i) for i,q in enumerate(ST)]
for q,r in zip(ST,RW): # small rounding where the front edge meets the body: a little thicker above and forward
    w=min(1.,max(0.,(.75-q[0])/.10)); w=w*w*(3-2*w)
    if w>0:
        for p in r: a=(p[0]-q[1])/(q[3]-q[1]); f_=max(0.,1-a/.30); f_=f_*f_*(3-2*f_); p[1]+=.060*w*f_*(1 if p[1]>=r[NI][1]-1e-6 else .0); p[0]-=.050*w*f_
IZ=[q[0] for q in ST]; at_z=lambda z:IZ.index(z)
boots=((.75,2.262),(3.18,8.31)); LAMPZ=(2.970,3.14); TIPZ=(8.36,8.685); INZ=(1.08,1.37)
for s,k in SIDES:
    R_=[[mir(p,s) for p in r] for r in RW]; o=ob('wing'+k,30,'b190w.png')
    wuv=lambda q,j,i,k=k:[uv('wing'+('t' if j<NI else 'b')+k,SW[i+d],p[0]) for p,d in zip(q,(0,0,1,1) if s>0 else (1,1,0,0))] if len(q)==4 and i<len(SW)-1 else [uv('wing'+('t' if j<NI else 'b')+k,SW[-1],p[0]) for p in q]
    gap=lambda i,q:(ST[i][0]==2.325 and max(p[0] for p in q)<.80) # not through the engine housing: the well of the wheels lies there
    front=lambda i,j:abs(j+.5-NI)<3 and any(a<=ST[i][0]<b for a,b in(LAMPZ,TIPZ))
    inlet=lambda i,j:ST[i][0]==INZ[0] and j in(NI,NI+1,NI+2)
    loft(o,R_,wuv,'white',(0,1),s<0,lambda i:any(a<=ST[i][0] and ST[i+1][0]<=b for a,b in boots),gap,lambda i,j:front(i,j) or inlet(i,j),strips=3)
    run=np.concatenate([[0],np.cumsum([float(np.linalg.norm(q[NI]-p[NI])) for p,q in zip(R_,R_[1:])])]) # way along the front edge
    for (z0,z9),reg in((LAMPZ,'land'+k),(TIPZ,'tip'+k)): # glass flush with the front edge, the lamps behind it are in the picture
        i0,i9=at_z(z0),at_z(z9); mid_=(run[i0]+run[i9])/2; g=ob('lampglass',75,'b190g.png')
        def spot(i): # places of one rib in the picture: how far along the edge, how far from it over the skin
            r=R_[i]; t=unit(R_[min(i+1,i9)][NI]-R_[max(i-1,i0)][NI]); o=[]
            for q in range(NI-3,NI+4):
                d=r[q]-r[NI]; w=0.
                for e in range(min(q,NI),max(q,NI)): v=r[e+1]-r[e]; w+=math.sqrt(max(0.,float(v@v-(v@t)**2)))
                o.append((run[i]-mid_+float(d@t),math.copysign(w,q-NI)))
            return o
        SPOT=[spot(i) for i in range(len(R_)) if i0<=i<=i9]; LINES[reg]=[('in',SPOT[0]),('out',SPOT[-1])]
        for i in range(i0,i9):
            a_,b_=R_[i],R_[i+1]; pa,pb=SPOT[i-i0],SPOT[i-i0+1]
            for j in range(6): q=[a_[NI-3+j],a_[NI-2+j],b_[NI-2+j],b_[NI-3+j]]; t_=[uv(reg,u_,-w_) for u_,w_ in(pa[j],pa[j+1],pb[j+1],pb[j])]; ok=np.cross(q[2]-q[0],q[3]-q[1])[0]<0; face(g,q if ok else q[::-1],t_ if ok else t_[::-1],'lens')
    i=at_z(INZ[0]); a_,b_=[r[NI:NI+4] for r in(R_[i],R_[i+1])]; e_=ob('inlets'); xb=a_[0][0]+.20; bk=lambda p:A(xb,min(-.875,p[1]),p[2]) # opening in the front edge with its dark duct
    for r_,w_ in((a_,1),(b_,-1)): P=[*r_,A(xb,r_[3][1],r_[3][2]),bk(r_[0])]; face(e_,P if np.cross(P[1]-P[0],P[3]-P[0])[2]*w_*s>0 else P[::-1],None,'black')
    quad(e_,[a_[0],b_[0],bk(b_[0]),bk(a_[0])],'black',(0,-1,0)); quad(e_,[a_[3],b_[3],A(xb,*b_[3][1:]),A(xb,*a_[3][1:])],'black',(0,1,0)); quad(e_,[A(xb,*a_[3][1:]),A(xb,*b_[3][1:]),bk(b_[0]),bk(a_[0])],'black',(-1,0,0))
    for q_,w_ in(((a_[0],b_[0]),A(0,-.010,0)),((a_[3],b_[3]),A(0,.010,0))): quad(e_,[q_[0],q_[1],q_[1]+w_+A(-.001,0,0),q_[0]+w_+A(-.001,0,0)],'steel',(-1,0,0)) # its bright rim
    # flat air scoop low on the side of the body, just ahead of the wing: a shelf 4 cm thick with a slit in front
    SY=-.955; zb=lambda x:BODY.P(x,BODY.th(x,SY))[2]-.02; pl_=[(-1.475,zb(-1.475)),(-1.470,.700),(-1.455,.745),(-1.415,.770),(-1.215,.774),(-1.185,.755),(-1.175,.710),(-1.165,zb(-1.165))]; o=ob('scoops',50); up_=[mir(A(x,SY+.018+.10*max(0.,.72-z)*(1 if 0<i<7 else 1),z),s) for i,(x,z) in enumerate(pl_)]; lo_=[mir(A(x,SY-.018-.05*max(0.,.72-z),z),s) for x,z in pl_]
    for P,r_ in((up_,1),(lo_,-1)): face(o,P if np.cross(P[2]-P[0],P[5]-P[0])[1]*r_>0 else P[::-1],None,'white')
    for i in range(7): c=(up_[i]+up_[i+1])/2-A(-1.32,SY,.62*s); quad(o,[up_[i],up_[i+1],lo_[i+1],lo_[i]],'white',c*A(1,0,1))
    p,q=[[P[0]*.12+P[1]*.88,P[0]*.75+P[1]*.25] for P in(up_,lo_)]; quad(o,[v+A(-.002,d,0) for v,d in((p[0],-.010),(p[1],-.010),(q[1],.010),(q[0],.010))],'black',(-1,0,0))
    pin=[(.205,.010),(.295,.0),(.290,.085),(.225,.080)]; o=ob('rods') # thin black fin under the end of the wing
    yb=min(p[1] for p in rib((8.15,LEX(8.15),LEY(8.15),TEX(8.15),TEY(8.15),.126,.5,EB),at_z(8.23)) if .1<p[0]<.35); pp=[[A(x,yb+.012-h,(8.15+d)*s) for x,h in pin] for d in(-.005,.005)]
    for P,r_ in((pp[0],-s),(pp[1],s)): face(o,P if np.cross(P[1]-P[0],P[2]-P[0])[2]*r_>0 else P[::-1],None,'black')
    for i,r_ in((1,(1,0,0)),(2,(0,-1,0)),(3,(-1,0,0))): j=(i+1)%4; quad(o,[pp[0][i],pp[0][j],pp[1][j],pp[1][i]],'black',r_)
# ---------------------------------------------------------------- fin with its spine, tailplane, pod
print('tail'); TN=9
def flat(ribs): return ribs
FL_=lambda y:7.5635+(y-1.50)*.9082; FT=lambda y:9.23+(y-.447)*.4446; fy=[.30,.62,1.05,1.50,2.05,2.52]
sec_=lambda x0,x1,y,t,n=TN:[A(x0+(x1-x0)*a,y,u*(x1-x0)) for a,u,_ in foil(t,n)]
fin=[sec_(FL_(y),FT(y),y,float(np.interp(y,[.3,2.5],[.082,.070]))) for y in fy]
fuv=lambda q,j,i:[uv('fin'+('L' if j<TN else 'R'),p[0],p[1]) for p in q]
loft(ob('fin',30,'b190f.png'),fin,fuv,'white',(0,1),True)
SP=smooth([(4.02,1.015),(4.12,1.070),(4.4,1.078),(5.2,1.060),(6.0,1.050),(6.18,1.062),(6.45,1.140),(7.0,1.318),(7.56,1.498),(7.95,1.62)]); SB=smooth([(4.0,.025),(4.4,.036),(5.2,.040),(6.2,.045),(7.0,.055),(7.95,.060)]); rs=[]
for x in(4.02,4.06,4.12,4.4,5.2,6.05,6.18,6.32,6.5,7.0,7.5,7.95):
    t=SP(x); b=TOP(x)-.10; w=SB(x); r=min(.022,w*.6) if x>4.1 else .012; m=max(t-.10,b+.03); rs.append([A(x,b,w*1.25),A(x,min(m,TOP(x)+.02),w),A(x,max(t-.05,b+.05),w*.80 if t-TOP(x)>.12 else w*.9),A(x,t-.012,r),A(x,t,0),A(x,t-.012,-r),A(x,max(t-.05,b+.05),-(w*.80 if t-TOP(x)>.12 else w*.9)),A(x,min(m,TOP(x)+.02),-w),A(x,b,-w*1.25)])
o=ob('fin',30,'b190f.png')
for a,b in zip(rs,rs[1:]):
    for j in range(8): q=[a[j],a[j+1],b[j+1],b[j]]; n=np.cross(q[1]-q[0],q[3]-q[0]); n=n if n@n>1e-12 else np.cross(q[2]-q[1],q[3]-q[1]); q=q if n@A(0,.3 if j in(3,4) else 0,1 if j<4 else -1)>0 else q[::-1]; face(o,q,[uv('fin'+('L' if j<4 else 'R'),p[0],p[1]) for p in q])
PR=[(8.135,2.657,.004,.004),(8.150,2.657,.034,.032),(8.20,2.658,.060,.058),(8.29,2.662,.080,.080),(8.42,2.652,.112,.108),(8.65,2.635,.137,.140),(9.3,2.633,.140,.143),(9.80,2.642,.128,.130),(9.95,2.648,.121,.122),(10.15,2.655,.108,.109),(10.250,2.658,.102,.103)]; pn=14 # x, middle, half height, half width
pr=[[A(x,m+h*math.sin(a),w*math.cos(a)) for a in np.linspace(HP,HP+2*pi,pn,endpoint=False)] for x,m,h,w in PR]
podc=lambda x:float(np.interp(x,[p[0] for p in PR],[p[1] for p in PR])); podh=lambda x:max(.03,float(np.interp(x,[p[0] for p in PR],[p[2] for p in PR])))
puv=lambda q:[uv('pod'+('L' if np.mean([v[2] for v in q])>=0 else 'R'),p[0],math.asin(max(-1,min(1,(p[1]-podc(p[0]))/podh(p[0]))))*.15) for p in q]
ringloft(ob('pod',45,'b190f.png'),pr,puv,'white',(1,0)); ringloft(ob('lenses',60),[pr[-1]]+[[A(x,2.659+r*math.sin(a),r*math.cos(a)) for a in np.linspace(HP,HP+2*pi,pn,endpoint=False)] for x,r in((10.262,.100),(10.310,.086),(10.352,.055),(10.372,.018))],None,'rose',(0,1)); ringloft(ob('podring',45),[[A(x,2.658+r*math.sin(a),r*math.cos(a)) for a in np.linspace(HP,HP+2*pi,pn,endpoint=False)] for x,r in((10.246,.104),(10.260,.1035))],None,'dark',(0,0)) # the whole end is a clear, pinkish cap behind a thin dark ring
TL=lambda z:8.505+.3887*z; TT=lambda z:10.11+.0891*z; tz=[0,1.2,2.70,2.745,2.775,2.800,2.817]
tail=[[A(TL(z)+d+(TT(z)-TL(z)-d)*a,2.69-.065*a+u*(TT(z)-TL(z)),z) for a,u,_ in foil(t,TN,0.,0.,(b_/(TT(z)-TL(z)),)*2)] for z,t,d,b_ in zip(tz,(.105,.103,.095,.088,.080,.070,.035),(0,0,0,.004,.010,.022,.055),(.105,.105,.105,.085,.045,.045,.045))]
for s,k in SIDES:
    tuv=lambda q,j,i,k=k:[uv('tail'+('t' if j<TN else 'b')+k,abs(p[2]),p[0]) for p in q]
    loft(ob('tailplane',30,'b190t.png'),[[mir(p,s) for p in r] for r in tail],tuv,'white',(0,1),s<0,lambda i:i<4) # black up to 2.775 m
    lets=[[A(x0+(x1-x0)*a,y,2.43*s+u*(x1-x0)) for a,u,_ in foil(t,7,0.,0.,(.062/(x1-x0),)*2)] for y,x0,x1,t in((2.66,9.535,10.028,.075),(2.60,9.550,10.030,.075),(2.04,9.692,10.034,.075),(1.99,9.712,10.034,.04))]
    loft(ob('tailets',30,'b190t.png'),lets,lambda q,j,i,k=k,s=s:[uv('let'+k+('o' if (j<7)==(s>0) else 'i'),p[0],p[1]) for p in q],'white',(0,1),False,lambda i:True)
    st_=[[A(x0+(x1-x0)*a,.235+u*(x1-x0),z*s) for a,u,_ in foil(t,7,0.,0.,(.095/(x1-x0),)*2)] for z,x0,x1,t in((.36,6.605,7.51,.062),(1.0,6.965,7.61,.062),(1.58,7.29,7.695,.066),(1.62,7.325,7.70,.03))]
    loft(ob('stabilons',30,'b190t.png'),st_,lambda q,j,i,k=k:[uv('stab'+('t' if j<7 else 'b')+k,abs(p[2]),p[0]) for p in q],'white',(0,1),s<0,lambda i:True)
for s in(1,-1): # plates below the tail
    o=ob('plates',30,'b190t.png'); k='LR'[s<0]; c=[A(6.075,-.48,.44),A(6.285,-.92,.728),A(8.32,-.62,.476),A(8.71,.08,.05)]; n=unit(np.cross(c[2]-c[0],c[3]-c[1])); n=n if n[2]>0 else -n
    ins=[p+(np.mean(c,0)-p)*.035 for p in c]; ou=[mir(p+n*.013,s) for p in ins]; il=[mir(p-n*.013,s) for p in ins]; ed=[mir(p,s) for p in c]
    for q,w in((ou,1),(il,-1)):
        f_=lambda P,w=w,k=k:[uv('plate'+k+('o' if w>0 else 'i'),max(5.96,p[0]),p[1]) for p in P]; N_=mir(n*w,s)
        for P in [q]+[[q[a],q[(a+1)%4],ed[(a+1)%4],ed[a]] for a in range(4)]: P=P if np.cross(P[1]-P[0],P[2]-P[0])@N_>0 else P[::-1]; face(o,P,f_(P))
# ---------------------------------------------------------------- small things on the skin
def blade(o,base,top,t0,t1,m='white',n=5): # antenna: two sections, each (x front, x rear, y, z)
    r=[[A(x0+(x1-x0)*a,y,z+u*(x1-x0)) for a,u,_ in foil(t/(x1-x0),n)] for (x0,x1,y,z),t in((base,t0),(top,t1))]; loft(o,r,None,m,(0,1),top[2]>base[2])
def brent(x,z,S=BODY): # angle on the upper side at which the skin is z wide
    a,b=.05,HP
    for _ in range(40): c=(a+b)/2; a,b=(c,b) if S.P(x,c)[2]>z else (a,c)
    return (a+b)/2
roof=lambda x,z:BODY.P(x,brent(x,abs(z)))[1]; belly=lambda x,z:BODY.P(x,BODY.under(x,abs(z)) if abs(z)>1e-6 else -HP)[1]
o=ob('antennas'); blade(o,(-2.01,-1.775,roof(-1.9,.055)-.012,-.055),(-1.835,-1.705,1.366,-.055),.040,.018,n=4); blade(o,(2.607,2.779,belly(2.7,.21)+.012,.21),(2.740,2.855,-1.442,.21),.034,.016,n=4)
for x,z in((-1.64,.05),(1.80,-.20)): b=belly(x,z); blade(o,(x,x+.085,b+.012,z),(x+.04,x+.10,b-.065,z),.016,.010,n=3)
for x in(-1.13,-.38): b=roof(x,0); blade(o,(x-.055,x+.045,b-.010,0),(x+.005,x+.040,b+.075,0),.020,.010,n=3) # two small fins on the roof, as on F-GRYL
def dome(o,c,prof,m,up=1,n=14,flat=0.): # low round cover: prof [(radius, height)...]; flat: metres of straight side, a pill seen from above
    c=A(*c); E=np.linspace(0,2*pi,n,endpoint=False)+pi/n; R_=[[c+A(q*math.cos(a)+math.copysign(flat/2,math.cos(a)),h*up,q*math.sin(a)) for a in E] for q,h in prof]; ringloft(o,R_,None,m,(0,1))
dome(o,(-3.22,roof(-3.22,.055),.055),[(.077,-.03),(.075,.010),(.066,.024),(.045,.032)],'white',1,12,.15); dome(o,(3.76,roof(3.76,0),0),[(.052,-.02),(.050,.008),(.030,.022)],'white',1,8)
b=ob('beacons',60); by=belly(2.0,0) # pale domes of the red flashing lamps
for c,u in(((9.14,2.768,0),1),((2.0,by,0),-1)): dome(b,c,[(.081,-.02),(.081,-.002),(.078,.011)],'white',u,12); dome(b,c,[(.073,.010),(.071,.045),(.050,.076),(.014,.088)],'lens',u,12)
y=belly(-4.45,.35); box(ob('antennas'),(-4.60,y-.043,.300),(-4.30,y-.013,.400),'white'); box(ob('antennas'),(-4.56,y-.013,.325),(-4.34,y+.03,.375),'grey','y+y-') # flat aerial under the left of the nose
o=ob('pitots')
for s in(1,-1):
    x=-5.03; y=-.085; p=A(x,y,BODY.P(x,BODY.th(x,y))[2]*s-.01*s); q=p+A(-.07,-.035,.066*s); blade_=[[p+A(-.055,0,0),p+A(0,.012,0),p+A(.075,0,0),p+A(0,-.012,0)],[q+A(-.03,0,0),q+A(0,.009,0),q+A(.045,0,0),q+A(0,-.009,0)]]; ringloft(o,blade_,None,'steel',(0,1)); tube(o,[q+A(.05,0,0),q+A(-.13,0,0),q+A(-.165,0,0)],[.013,.013,.007],'steel',7)
o=ob('wipers') # thin black arms: they turn just below the frame and stand nearly upright beside the post in the middle
def onglass(y,z,h): x,t=onpit(y,abs(z)); p=A(*cockpit(x,t)); return mir(p+PIT.n(x,t)*h,1 if z>=0 else -1)
def onnose(x,z,h): t=brent(x,abs(z),BOW); return mir(A(*nose(x,t))+BOW.n(x,t)*h,1 if z>=0 else -1)
for s,z1 in((1,.112),(-1,.215)):
    a=onnose(-5.098,.10*s,.026); g=[onglass(y,(.10+(z1-.10)*q)*s,.020) for y,q in((.24,.30),(.41,.86))]; tube(o,[onnose(-5.098,.10*s,-.012),a+PIT.n(-4.9,HP)*.004],[.018,.015],'dark',10,(0,1))
    for p,q in zip([a]+g,g): bar(o,p,q,.013,.012,'dark',(0,1,0))
    r=[onglass(y,(.10+(z1-.10)*q)*s+(.018 if s<0 else .010)*0,.009) for y,q in((.215,.22),(.35,.64),(.475,1.04))]
    for p,q in zip(r,r[1:]): bar(o,p,q,.008,.016,'black',(0,1,0))
for s,k in SIDES:
    v=[[A(x0+(x1-x0)*a,1.405+u*(x1-x0),z*s) for a,u,_ in foil(.05,4)] for z,x0,x1 in((.05,8.03,8.60),(.285,8.21,8.60),(.30,8.24,8.59))]; loft(ob('vanes'),v,None,'white',(0,1),s<0)
    c=A(.322,.098,8.773); u_=A(0,.97,.235); w_=A(0,-.235,.97); ringloft(ob('lenses',60),[[mir(c+A(.0675*q*math.cos(a),0,0)+u_*.0335*q*math.sin(a)+w_*h,s) for a in np.linspace(0,2*pi,12,endpoint=False)] for q,h in((1.,-.012),(1.,.000),(.95,.008),(.55,.016))],None,'lens',(0,1)) # lamp on the outside of the winglet: a level oval
    # rods that let static electricity go, on the rear edges
    R_=ob('rods'); rod=lambda a,d,l: rodded(R_,A(a[0],a[1],a[2]*s),unit(A(d[0],d[1],d[2]*s)),l)
    def rodded(o,p,d,l): # three-sided, nearly 1 cm thick
        e,f=frame(d); c=[(e*math.cos(a)+f*math.sin(a))*.0055 for a in(HP,HP+2*pi/3,HP+4*pi/3)]
        for i in range(3): j=(i+1)%3; quad(o,[p+c[i]-d*.01,p+c[j]-d*.01,p+c[j]*.6+d*l,p+c[i]*.6+d*l],'leg',c[i]+c[j])
    for a,d,l in(((.558,.200,8.774),(1,.05,.12),.12),((.622,.430,8.814),(1,.12,.12),.12),((TT(2.76)-.005,2.625,2.76),(1,0,.12),.078),((TT(2.30),2.625,2.30),(1,0,0),.112),((10.032,2.10,2.43),(1,0,0),.12),((8.53,-.25,.253),(1,-.10,.05),.12)): rod(a,d,l)
    if s>0: rod((FT(1.02),1.02,0),(1,-.08,0),.12); rod((FT(1.70),1.70,0),(1,-.08,0),.12)
# ---------------------------------------------------------------- wheels and legs
print('gear'); GP='gear/gear[0]/position-norm'
def tyred(o,c,r,w,rim,out,n=28,hub='hub'): # one wheel: the tyre by its section, its hub from the picture; out: sides that are seen
    h=w/2; S_=out[0]; k=r/.265; sec=[(.064,rim),(.088,rim+(r-rim)*.37),(.079,r-.029*k),(.046,r-.003*k),(-.046,r-.003*k),(-.079,r-.029*k)]+([(-.088,rim+(r-rim)*.37),(-.064,rim)] if len(out)>1 else [(-.074,rim+.005)]); sec=[(t*h/.088*S_,q) for t,q in sec]; al=[0.]
    for a,b in zip(sec,sec[1:]): al.append(al[-1]+math.dist(a,b))
    cs=[(math.cos(2*pi*j/n),math.sin(2*pi*j/n)) for j in range(n)]; at=lambda t,q,j:c+A(q*cs[j%n][0],q*cs[j%n][1],t); md=.5*(al[3]+al[4])
    for i in range(len(sec)-1):
        for j in range(n):
            q=[at(*sec[i],j),at(*sec[i],j+1),at(*sec[i+1],j+1),at(*sec[i+1],j)]; t_=[uv('tyre',.03,al[i]-md),uv('tyre',.07,al[i]-md),uv('tyre',.07,al[i+1]-md),uv('tyre',.03,al[i+1]-md)]; m_=np.mean(q,0)-c; rad=m_*A(1,1,0); ref=rad/np.linalg.norm(rad)*abs(sec[i][0]-sec[i+1][0])+A(0,0,(1 if sec[i][0]+sec[i+1][0]>0 else -1)*abs(sec[i][1]-sec[i+1][1])); ok=np.cross(q[2]-q[0],q[3]-q[1])@ref>0; face(o,q if ok else q[::-1],t_ if ok else t_[::-1],'tyre')
    for s_ in out: # bright rim, dished disc with its holes
        z0=.064*h/.088*s_; z1=z0-.018*s_; f=rim/.130; reg=lambda p:uv(hub,(p[0]-c[0])/f*s_,(p[1]-c[1])/f)
        for j in range(n): q=[at(z0,rim,j),at(z0,rim,j+1),at(z1,rim*.90,j+1),at(z1,rim*.90,j)]; t_=[reg(p) for p in q]; ok=np.cross(q[2]-q[0],q[3]-q[1])[2]*s_>0; face(o,q if ok else q[::-1],t_ if ok else t_[::-1],'steel')
        P=[at(z1,rim*.90,j) for j in range(n)]; P=P if s_>0 else P[::-1]; face(o,P,[reg(p) for p in P],'steel')
    if len(out)==1: P=[at(-.050*S_*h/.088,rim+.005,j*2) for j in range(n//2)]; face(o,P if S_<0 else P[::-1],None,'dark')
MA,MP=(.53,-1.766),(.646,-.697); MT=-73. # axle and pivot seen from the side; turn when the wheels go up, forwards
for s,k in SIDES:
    z0=2.616*s; a=A(*MA,z0); p=A(*MP,z0); g=ob('MainGear'+k,50); t=ob('MainWheels'+k,50,'b190g.png'); l=float(np.linalg.norm(a-p)); d=(a-p)/l; f=unit(A(-d[1],d[0],0)); f=f if f[0]<0 else -f; at=lambda q,w=0.,z=0.:p+d*l*q+f*w+A(0,0,z) # f: forwards, square to the leg
    for q in(1,-1): tyred(t,a+A(0,0,.160*q),.265,.176,.128,(q,))
    tube(g,[at(0,0,-.245),at(0,0,.245)],.030,'leg',6)
    for q in(1,-1): tube(g,[at(.0,0,.215*q),at(.30,.005,.115*q),at(.53,.004,.035*q)],[.026,.028,.034],'leg',6,(0,0)) # the wide Y
    tube(g,[at(.02),at(.715)],[.042,.054],'leg',10,(0,0)); tube(g,[at(.715),at(.745)],.058,'bronze',8); tube(g,[at(.745),at(.84)],.034,'chrome',8,(0,0)); tube(g,[at(.825),at(.87),at(1.035)],[.046,.052,.050],'leg',8,(1,1))
    tube(g,[at(.56,.012,-.128),at(.56,.012,.128)],.013,'steel',6); tube(g,[at(1,0,-.275),at(1,0,.275)],.026,'steel',6,(0,0)) # pins on the Y; the axle, a little longer than the wheels are wide
    for q in(1,-1): tube(g,[at(1,0,.268*q),at(1,0,.281*q)],.038,'dark',6,(0,1))
    tube(g,[at(1,0,-.078),at(1,0,.078)],.092,'dark',8) # brakes
    kn=at(.865,.155); bar(g,at(.735,.045),kn,.022,.070,'leg',(0,0,1)); bar(g,at(.985,.040),kn,.022,.062,'leg',(0,0,1)); tube(g,[kn-A(0,0,.05),kn+A(0,0,.05)],.014,'steel',6) # scissor links in front
    tube(g,[at(.36,-.045,.04*s),at(.62,-.075,.05*s),at(.78,-.158,.055*s),at(.92,-.160,.058*s),at(1.0,-.05,.06*s)],.009,'dark',4,(0,0)) # hose of the brakes in a loop behind
    move('rotate',['MainGear'+k,'MainWheels'+k],GP,[(0,MT),(1,0)],p,(0,0,1))
    U=A(-.13,-.80,z0); W=at(.50,.055); b=ob('MainGearBrace'+k,50); m=U+(W-U)*.56 # one thick folding strut
    tube(b,[U,m],.026,'leg',8); tube(b,[m,U+(W-U)*.90],.021,'steel',8,(0,0)); tube(b,[m-A(0,0,.050),m+A(0,0,.050)],.026,'leg',7)
    for q in(1,-1): bar(b,U+(W-U)*.88+A(0,0,.012*q),W+A(0,0,.040*q),.020,.030,'leg',(0,0,1))
    r_=W-p; c_,s_=math.cos(ang(MT)),math.sin(ang(MT)); W2=p+A(r_[0]*c_-r_[1]*s_,r_[0]*s_+r_[1]*c_,0); th=lambda v:math.degrees(math.atan2(v[1],v[0])); move('rotate',['MainGearBrace'+k],GP,[(0,(th(W2-U)-th(W-U)+180)%360-180),(1,0)],U,(0,0,1))
NA,NPv=A(-6.763,-1.951,0),A(-6.620,-.900,0); NT=94.
g=ob('NoseGear',50); t=ob('NoseWheel',50,'b190g.png'); l=float(np.linalg.norm(NA-NPv)); d=(NA-NPv)/l; f=unit(A(d[1],-d[0],0)); f=f if f[0]<0 else -f; at=lambda q,w=0.,z=0.:NPv+d*l*q+f*w+A(0,0,z)
tyred(t,NA,.242,.160,.112,(1,-1),28,'nub')
tube(g,[at(0,0,-.13),at(0,0,.13)],.030,'leg',8); tube(g,[at(0),at(.47)],.046,'leg',10,(0,0)); tube(g,[at(.44),at(.50)],.056,'leg',10); tube(g,[at(.50),at(.70)],.033,'chrome',10,(0,0)); tube(g,[at(.665),at(.70)],.050,'steel',10,(1,0))
tube(g,[at(.70),at(.745,0,-.018),at(.790,0,-.070),at(.835,0,-.112),at(.89,0,-.126),at(1.02,0,-.126)],[.050,.050,.046,.042,.038,.036],'steel',8,(0,1),(0,0,1)); tube(g,[at(1,0,-.166),at(1,0,.088)],.024,'steel',8); tube(g,[at(1,0,-.176),at(1,0,-.160)],.040,'dark',6) # one thick bent arm on the right hand side of the wheel
kn=at(.60,.150); bar(g,at(.475,.045),kn,.018,.060,'leg',(0,0,1)); bar(g,at(.715,.042),kn,.018,.052,'leg',(0,0,1)); tube(g,[kn-A(0,0,.045),kn+A(0,0,.045)],.012,'steel',6) # scissor links in front
tube(g,[at(.20,-.050,.03),at(.46,-.075,.03),at(.62,-.095,.02),at(.73,-.050,-.01)],.009,'dark',5,(0,0))
move('rotate',['NoseGear','NoseWheel'],GP,[(0,NT),(1,0)],NPv,(0,0,1))
U=A(-6.28,-.80,0); W=at(.22,-.05); b=ob('NoseGearBrace',50); m=(U+W)/2-A(0,.02,0)
for q in(1,-1): tube(b,[U+A(0,0,.080*q),m+A(0,0,.045*q),W+A(0,0,.034*q)],.016,'leg',6,(0,0))
tube(b,[m-A(0,0,.06),m+A(0,0,.06)],.018,'steel',6); r_=W-NPv; c_,s_=math.cos(ang(NT)),math.sin(ang(NT)); W2=NPv+A(r_[0]*c_-r_[1]*s_,r_[0]*s_+r_[1]*c_,0); th=lambda v:math.degrees(math.atan2(v[1],v[0])); move('rotate',['NoseGearBrace'],GP,[(0,(th(W2-U)-th(W-U)+180)%360-180),(1,0)],U,(0,0,1))
# the plate in front hangs down with the wheels out; both doors behind it fold up into the well
pf=A(FP[0]+.004,BODY.P(FP[0],-HP)[1],0); pl=ob('NoseGearDoorPlate')
move('rotate',['NoseGearDoorPlate','NoseGearDoorPlateLamp'],GP,[(0,0),(1,-82)],pf,(0,0,1))
for s,k in SIDES: a=A(FW[0],BODY.P(FW[0],BODY.under(FW[0],FW[2]))[1],FW[2]*s); b=A(FW[1],BODY.P(FW[1],BODY.under(FW[1],FW[2]))[1],FW[2]*s); move('rotate',['NoseGearDoor'+k],GP,[(0,0),(.1,84*s),(1,84*s)],a,b-a)
lx=-6.545; lp=A(lx,BODY.P(lx,-HP)[1],0); ln=BODY.n(lx,-HP); u,v=frame(ln,(0,0,1)); rs_=((-.006,.077),(.012,.074),(.012,.064),(.003,.061)); ring=[[lp+ln*h+(u*math.cos(a)+v*math.sin(a))*r for a in np.linspace(0,2*pi,18,endpoint=False)] for h,r in rs_] # lamp in the plate: a rim with the glass sunk into it
fuv=lambda p:uv('face',(p-lp)@v*1.2,(p-lp)@u*1.2)
for i,m_ in((0,'steel'),(1,'steel'),(2,'dark')):
    for a in range(18):
        b_=(a+1)%18; q=[ring[i][a],ring[i][b_],ring[i+1][b_],ring[i+1][a]]; c=(ring[i][a]+ring[i+1][a])/2-lp
        if i==1: ok=np.cross(q[2]-q[0],q[3]-q[1])@ln>0; q=q if ok else q[::-1]; face(ob('NoseGearDoorPlateLamp',38,'b190g.png'),q,[fuv(p) for p in q],m_)
        else: quad(pl,q,m_,c if i==0 else -c)
q=ring[3] if np.cross(ring[3][4]-ring[3][0],ring[3][9]-ring[3][0])@ln>0 else ring[3][::-1]; face(ob('NoseGearDoorPlateLamp',38,'b190g.png'),q,[fuv(p) for p in q],'lens')
dump('b190lv' if LEVEL else 'b190')
if not LEVEL: json.dump(LINES,open(H+'dev/b190/outlines.json','w'))
# ---------------------------------------------------------------- places for lamps.py, into.py and facts.py, in the axes of the page: x to the right, y up from the ground, z to the back from the middle
if not LEVEL:
    XY=np.array([v for o in OUT.values() for v in o.V]); GY=XY[:,1].min(); MX_=(XY[:,0].min()+XY[:,0].max())/2; page=lambda p:[round(float(v),3) for v in(-turn(p)[2],turn(p)[1]-GY,turn(p)[0]-MX_)]; to=lambda v:[round(float(q),3) for q in(-spin(unit(v))[2],spin(unit(v))[1],spin(unit(v))[0])]
    q=ang(-82); tp=lp-pf; tx=pf+A(tp[0]*math.cos(q)-tp[1]*math.sin(q),tp[0]*math.sin(q)+tp[1]*math.cos(q),0); td=A(ln[0]*math.cos(q)-ln[1]*math.sin(q),ln[0]*math.sin(q)+ln[1]*math.cos(q),0)
    PL=dict(beaconT=(9.14,2.862,0),beaconB=(2.0,by-.094,0),nav=(LEX(8.60)-.012,LEY(8.60)+.004,-8.60),strobe=(LEX(8.43)-.012,LEY(8.43)+.004,-8.43),tail=(10.374,2.660,0),landing=(LEX(3.065)-.012,LEY(3.065)-.005,-3.065),taxi=tuple(tx+td*.03),ice=(-1.30,-.52,-(EZ+.375)),
        prop=(-2.50,EY,-EZ),spinner=(-2.975,EY,-EZ),engFront=(XF,EY,-EZ),engBack=(XE,-.87,-EZ),mainAxle=(MA[0],MA[1],-EZ),noseAxle=tuple(NA),nose=(TIP,TIPY,0),
        L1sill=(-3.355,L1[2],BODY.P(-3.355,BODY.th(-3.355,L1[2]))[2]),L1top=(-3.355,L1[3],0),C1sill=(sum(C1[:2])/2,C1[2],BODY.P(4.77,BODY.th(4.77,C1[2]))[2]),C1top=(sum(C1[:2])/2,.913,0),C1floor=(sum(C1[:2])/2,CF,0),
        fuelL=(-.235,LEY(7.75)+.09,7.75),fuelR=(-.235,LEY(7.75)+.09,-7.75),auxL=(.16,-.74,1.58),auxR=(.16,-.74,-1.58),toilet=(3.55,-1.045,-.10),power=(.62,-1.06,EZ-.18))
    json.dump(dict(at={k:page(v) for k,v in PL.items()},taxiWay=to(td),ground=float(GY),mid=float(MX_),noseup=NOSEUP,L1=[L1[0],L1[1]],C1=[C1[0],C1[1]]),open(H+'dev/b190/places.json','w'),indent=1)
