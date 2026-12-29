# usage: prep.py   -> xml/pc12.ac, xml/pc12.xml
# Pilatus PC-12 NG (PC-12/47E, five-bladed propeller) from the free PC-12/45 of FlightGear's collection (fgaddon, trunk/Aircraft/pc-12, GPL 2 or later), brought to the later model:
# the raked wing tips, the weather radar's pod on the right wing, a smooth spinner, five windows on the right, aerials, closed cabin windows (they are painted), an airstair with steps, a cabin behind both doors and wheels that are round.
# Axes of the .ac file: x back, y up, z left. Of the movements (FlightGear): x back, y right, z up.
import sys,math,numpy as np,bpy
from collections import defaultdict
from mathutils import Vector
from mathutils.geometry import tessellate_polygon
H=(__import__('os').path.abspath(__file__).rsplit('/',4)[0]+'/w4/'); sys.path.insert(0,H); sys.path.insert(0,H+'dev/pc12')
from acn import parse
import sheet as SH
from melt import melt,nets,thin,sample,slope
from scipy.spatial import cKDTree
A,_=parse('/work/originals/flightgear/fgaddon/Aircraft/pc-12/Models/pc-12.ac'); D={o['name']:o for o in A}
MATS=[('white',(.945,.949,.953)),('chrome',(.78,.79,.81)),('bay',(.33,.35,.34)),('glass',(.12,.15,.18)),('lens',(.80,.83,.86)),('tyre',(.12,.12,.13)),('steel',(.60,.62,.64)),('dark',(.10,.10,.11)),('leg',(.84,.85,.86)),('lining',(.87,.845,.79)),('step',(.17,.17,.18)),('edge',(.70,.71,.72)),('hot',(.52,.42,.34)),('soot',(.13,.11,.10)),('hub',(.80,.80,.79)),('floor',(.17,.16,.16)),('seat',(.85,.80,.71)),('seatdark',(.72,.66,.57)),('wood',(.31,.20,.13)),('day',(.74,.84,.93)),('beacon',(.75,.10,.08)),('green',(.10,.55,.30)),('red',(.70,.10,.10)),('frame',(.55,.56,.57)),('seal',(.055,.057,.062)),('metal',(.67,.68,.70)),('lampred',(.86,.07,.05)),('lampgreen',(.05,.66,.34)),('hole',(.02,.02,.022)),('panel',(.24,.215,.20)),('rail',(.66,.635,.59)),('well',(.15,.16,.16)),('curtain',(.50,.44,.36)),('primer',(.47,.49,.44))]; MI={n:i for i,(n,_) in enumerate(MATS)}
key=lambda p:tuple(np.round(p,4))
# All numbers in this file are places of the source. When the shape is written, everything from the cockpit to the tail comes 5 cm forward, and what is between that and the spinner a part of it: the source is that much too long there (its length was 14.46 m, the maker says 14.40; doors, windows, wing and tail were all behind their places on the maker's plan)
SHIFT,warp=SH.SHIFT,SH.warp; MID=(warp(8.944)-5.512)/2; GND=-1.2305 # the ground
def ahead(a): # the place in the source that ends up so many metres ahead of the middle of the finished aircraft
    x=MID-a; return x+SHIFT if x>-3.35 else (x+SHIFT*4.75/1.45)/(1-SHIFT/1.45) if x>-4.75 else x
class Obj:
    def __init__(s,n,cr,tex): s.n,s.cr,s.tex=n,cr,tex; s.V=[]; s.F=[]; s.at={}
    def v(s,p):
        k=tuple(np.round(p,5))
        if k not in s.at: s.at[k]=len(s.V); s.V.append(tuple(map(float,p)))
        return s.at[k]
    def add(s,P,U=None,m='white',two=0): s.F.append((0x20 if two else 0,MI[m],[(s.v(p),float(u[0]),float(u[1])) for p,u in zip(P,U if U is not None else [(0,0)]*3)]))
    def tri(s,a,b,c,m,ref=None):
        a,b,c=(np.asarray(x,float) for x in(a,b,c)); n=np.cross(b-a,c-a)
        if np.linalg.norm(n)<1e-10: return
        s.add([a,b,c] if ref is None or n@np.asarray(ref,float)>=0 else [a,c,b],None,m)
    def quad(s,q,m,ref): # plain four corners, seen from the side of `ref`
        q=[np.asarray(x,float) for x in q]; s.tri(q[0],q[1],q[2],m,ref); s.tri(q[0],q[2],q[3],m,ref)
    def box(s,lo,hi,m,skip=''):
        lo,hi=np.minimum(lo,hi).astype(float),np.maximum(lo,hi).astype(float); C=lambda i,j,k:(( lo,hi)[i][0],(lo,hi)[j][1],(lo,hi)[k][2])
        for n,q,r in(('b',[C(0,0,0),C(0,0,1),C(1,0,1),C(1,0,0)],(0,-1,0)),('t',[C(0,1,0),C(0,1,1),C(1,1,1),C(1,1,0)],(0,1,0)),('f',[C(0,0,0),C(0,1,0),C(0,1,1),C(0,0,1)],(-1,0,0)),('r',[C(1,0,0),C(1,1,0),C(1,1,1),C(1,0,1)],(1,0,0)),('i',[C(0,0,0),C(1,0,0),C(1,1,0),C(0,1,0)],(0,0,-1)),('o',[C(0,0,1),C(1,0,1),C(1,1,1),C(0,1,1)],(0,0,1))):
            if n not in skip: s.quad(q,m,r)
    def rod(s,a,b,r,m,n=8,r1=None):
        a,b=np.asarray(a,float),np.asarray(b,float); d=(b-a)/np.linalg.norm(b-a); e=np.cross(d,[0,0,1.] if abs(d[2])<.9 else [0,1.,0]); e/=np.linalg.norm(e); g=np.cross(d,e); r1=r if r1 is None else r1; R=[math.cos(t)*e+math.sin(t)*g for t in np.linspace(0,2*math.pi,n+1)]
        for i in range(n): s.quad([a+R[i]*r,a+R[i+1]*r,b+R[i+1]*r1,b+R[i]*r1],m,R[i]+R[i+1]); s.tri(a,a+R[i]*r,a+R[i+1]*r,m,-d); s.tri(b,b+R[i]*r1,b+R[i+1]*r1,m,d)
OUT={}; NORM=[] # NORM: points and the directions that their skin has there, where they are known better than from the triangles
def ob(n,cr=30,tex=''): return OUT.setdefault(n,Obj(n,cr,tex))
def cut_poly(V,r):
    if len(r)<4: return [tuple(range(len(r)))] if len(r)==3 else []
    P=[Vector(V[q]) for q in r]; n=sum((P[i].cross(P[(i+1)%len(P)]) for i in range(len(P))),Vector())
    if n.length<1e-12: return []
    # laid flat along its own normal, so that a polygon that is a little bent is cut up in the same way from both sides
    return [t if (P[t[1]]-P[t[0]]).cross(P[t[2]]-P[t[0]]).dot(n)>=0 else t[::-1] for t in tessellate_polygon([P])]
def tris(n): # all triangles of one object of the source: (n,3,3)
    o=D[n]; V=np.array(o['V'],float); R=[]
    for a,m,r in o['S']:
        if a&15 or len(r)<3: continue
        ids=[q[0] for q in r]
        for t in cut_poly(V,ids): q=V[[ids[i] for i in t]]; (np.linalg.norm(np.cross(q[1]-q[0],q[2]-q[0]))>1e-9) and R.append(q)
    return np.array(R)
def comps(T): # connected pieces
    par={}
    def f(k):
        while par.setdefault(k,k)!=k: par[k]=par[par[k]]; k=par[k]
        return k
    K=[[key(p) for p in t] for t in T]
    for a,b,c in K: par[f(b)]=f(a); par[f(c)]=f(a)
    G=defaultdict(list)
    for i,k in enumerate(K): G[f(k[0])].append(i)
    return sorted((T[g] for g in G.values()),key=lambda g:-len(g))
def outward(T): # a closed piece whose faces look inside is turned round
    c=T.reshape(-1,3).mean(0); v=np.einsum('ij,ij->i',np.cross(T[:,0]-c,T[:,1]-c),T[:,2]-c).sum(); return T if v>=0 else T[:,::-1]
def halve(T,ax,at): # cuts triangles along a plane; both parts come back
    R=[]
    for t in T:
        h=t[:,ax]-at; h=np.where(abs(h)<1e-4,0,h)
        if (h>=0).all() or (h<=0).all(): R.append(t); continue
        for sg in(1,-1):
            q=[]
            for i in range(3):
                a,b,ha,hb=t[i],t[(i+1)%3],h[i],h[(i+1)%3]
                if ha*sg>=0: q.append(a)
                if ha*hb<0: lo=(a,b,ha,hb) if key(a)<key(b) else (b,a,hb,ha); q.append(lo[0]+(lo[1]-lo[0])*(lo[2]/(lo[2]-lo[3])))
            for k in range(1,len(q)-1):
                w=np.array([q[0],q[k],q[k+1]]); (np.linalg.norm(np.cross(w[1]-w[0],w[2]-w[0]))>1e-9) and R.append(w)
    return np.array(R)
def finer(T,need,times=6): # edges that `need` names are halved, on both sides of them alike, until none is left
    T=np.asarray(T,float)
    for _ in range(times):
        E=np.stack([T,np.roll(T,-1,1)],2).reshape(-1,2,3); w=need(E[:,0],E[:,1]).reshape(-1,3)
        if not w.any(): break
        R=[T[~w.any(1)]]
        for t,k in zip(T[w.any(1)],w[w.any(1)]):
            n=int(k.sum()); s_=int(np.argmax(k)) if n==1 else (int(np.argmin(k))+1)%3; a,b,c=np.roll(t,-s_,0); half=lambda p,q:np.round((p+q)/2,6)
            if n==1: m=half(a,b); R.append(np.array([[a,m,c],[m,b,c]]))
            elif n==2: m,o=half(a,b),half(b,c); R.append(np.array([[m,b,o],[a,m,o],[a,o,c]]))
            else: m,o,q=half(a,b),half(b,c),half(c,a); R.append(np.array([[a,m,q],[m,b,o],[q,o,c],[m,o,q]]))
        T=np.concatenate(R)
    return T
def along(T,f): # cuts triangles along the line where f is 0, so that there are edges on it
    R=[]; F=f(T.reshape(-1,3)).reshape(-1,3); F=np.where(abs(F)<.0015,0,F); whole=(F>=0).all(1)|(F<=0).all(1); R=[T[whole]]
    for t,h in zip(T[~whole],F[~whole]):
        for sg in(1,-1):
            q=[]
            for i in range(3):
                a,b,ha,hb=t[i],t[(i+1)%3],h[i],h[(i+1)%3]
                if ha*sg>=0: q.append(a)
                if ha*hb<0: lo=(a,b,ha,hb) if key(a)<key(b) else (b,a,hb,ha); q.append(lo[0]+(lo[1]-lo[0])*(lo[2]/(lo[2]-lo[3])))
            for k in range(1,len(q)-1):
                w=np.array([q[0],q[k],q[k+1]]); (np.linalg.norm(np.cross(w[1]-w[0],w[2]-w[0]))>1e-9) and R.append(w[None])
    return np.concatenate(R)
def loops(T): # the open edges, one chain after the other, against the direction of the faces beside them
    E={}
    for t in T:
        for i in range(3): E[(key(t[i]),key(t[(i+1)%3]))]=1
    nx=defaultdict(list); 
    for a,b in E:
        if (b,a) not in E and a!=b: nx[b].append(a)
    L=[]
    while nx:
        s0=c=next(iter(nx)); q=[]
        while c in nx:
            q.append(c); a=nx[c].pop(); nx[c] or nx.pop(c); c=a
            if c==s0: break
        L.append((np.array(q),c==s0))
    return L
def strips(P,side): # an opening in the side is closed with level strips, so that the body keeps its roundness
    i0,i1=int(P[:,1].argmin()),int(P[:,1].argmax()); n=len(P); a=[P[(i0+k)%n] for k in range((i1-i0)%n+1)]; b=[P[(i0-k)%n] for k in range((i0-i1)%n+1)]; R=[]; i=j=0
    while i<len(a)-1 or j<len(b)-1:
        if j==len(b)-1 or (i<len(a)-1 and a[i+1][1]<=b[j+1][1]): t=[a[i],a[i+1],b[j]]; i+=1
        else: t=[a[i],b[j+1],b[j]]; j+=1
        t=np.array(t); m=np.cross(t[1]-t[0],t[2]-t[0])
        if np.linalg.norm(m)>1e-10: R.append(t if m[2]*side>0 else t[::-1])
    return R
# ---- the places in the pictures
JX,JY=[3.0,3.5,4,5,6,6.4,6.8,7.3],[1.545,1.528,1.507,1.453,1.362,1.345,1.36,1.36] # the line where the fin leaves the body
def lay(P,zone):
    c=P.mean(0); n=np.cross(P[1]-P[0],P[2]-P[0]); L=c[2]>=0
    if zone=='skin': zone='wing' if abs(c[2])>1.0 else 'fin' if c[0]>3.0 and c[1]>np.interp(c[0],JX,JY)-.004 and abs(c[2])<.2 else 'body'
    if zone=='body': return SH.body(P),'pc12.png'
    if zone=='fin': return SH.fin(P,L),'pc12.png'
    if zone=='wing': return SH.wing(P,n[1]>=0),'pc12w.png'
    if zone=='tail': return SH.tail(P,n[1]>=0),'pc12w.png'
    if zone=='strake': return SH.strake(P,L,(n[2]>0)==L),'pc12w.png'
    if zone[0]=='cover': return SH.cover(P,zone[1]+(3 if n[2]<0 else 0),L),'pc12w.png'
def skin(name,T,zone,cr=30): # painted faces; the two pictures become two objects
    for P in T: U,t=lay(P+SH.AWAY.get(name[:4],0),zone); ob(name if t=='pc12.png' else name+'w',cr,t).add(P,U)
def plain(name,T,m,cr=40):
    g=ob(name,cr)
    for P in T: g.add(P,None,m)
# ---- the skin
C=comps(tris('fuselage')); main=C[0]; FAIR=[]; STR=[]
for g in C[1:]:
    lo,hi=g.reshape(-1,3).min(0),g.reshape(-1,3).max(0)
    if hi[1]<.3 and lo[0]>0 and hi[0]<1.2 and len(g)>150: FAIR.append(outward(g))
    elif lo[0]>3: STR.append(g)
WIN=[]
for P,ok in loops(main): # cabin windows: closed here, painted later
    lo,hi=P.min(0),P.max(0)
    if ok and lo[1]>.7 and hi[1]<1.2 and lo[0]>-.6 and hi[0]<2.4 and abs(P[:,2]).min()>.6 and hi[0]-lo[0]<.35: s=np.sign(P[:,2].mean()); WIN.append(((lo+hi)/2,s)); main=np.concatenate([main,strips(P,s)])
print('cabin windows closed',[(round(float(c[0]),2),round(float(c[1]),2),int(s)) for c,s in WIN])

# the wing behind the ailerons is up to 3.5 cm too long at its end, on the maker's plan
def slim(T): q=T.reshape(-1,3).copy(); q[:,0]-=.034*np.clip((abs(q[:,2])-5.7)/1.85,0,1)*np.clip((q[:,0]-.45)/.42,0,1)*(abs(q[:,2])>5.7); return q.reshape(-1,3,3)
main=slim(main)
# the wing tips of the older model go: from 7.585 m outward the wing gets the tips of the NG: a round corner in front, then swept back and up by 31 degrees, with a back edge that bends backwards to a pointed corner
ZT=7.585
for s in(1,-1): main=halve(main,2,ZT*s)
main=main[abs(main.mean(1)[:,2])<=ZT]; TIPS=[]; EDGE={}
ST=[(7.625,-.250,.836,.95),(7.67,-.213,.842,.90),(7.72,-.150,.855,.84),(7.78,-.035,.872,.78),(7.837,.074,.893,.71),(7.90,.200,.922,.64),(7.965,.330,.953,.57),(8.05,.507,1.004,.48),(8.128,.665,1.050,.36),(8.143,.700,1.056,.12)] # across, front and back edge, thickness as a part of that at the root
RISE=lambda z:(lambda t,a=.22:(np.where(t<a,t*t/(2*a),t-a/2)/(1-a/2)))(np.clip((np.asarray(z,float)-ZT)/(8.143-ZT),0,1)) # how far up, from 0 to 1: a short bend, then straight
LOW_=lambda z:(lambda t,a=.36:float(np.where(t<a,t*t/(2*a),t-a/2)/(1-a/2)))(np.clip(((np.asarray(z,float)-ZT)/(8.143-ZT)-.28)/.72,0,1)) # its front edge stays low at first and then climbs more steeply, up to a clear corner (the maker's side view and photos)
for s in(1,-1):
    for P,ok in loops(main):
        if ok and abs(P[:,2]-ZT*s).max()<1e-3:
            x0,x1=P[:,0].min(),P[:,0].max(); yl,yt=[float(P[abs(P[:,0]-x)<.004][:,1].mean()) for x in(x0,x1)]; t=(P[:,0]-x0)/(x1-x0); h=P[:,1]-(yl+(yt-yl)*t); R=[P]
            print('wing tip',s,len(P),'section',np.round((x0,x1,yl,yt),3))
            for z,xa,xb,k in ST: u=float(RISE(z)); ya,yb=yl+(.868-yl)*LOW_(z),yt+(.890-yt)*u; EDGE[z]=(xa,xb,ya,yb); R.append(np.stack([xa+(xb-xa)*t,ya+(yb-ya)*t+h*k,np.full(len(t),s*z)],1))
            T=[]; n=len(P)
            for a,b in zip(R,R[1:]):
                for i in range(n): j=(i+1)%n; T+=[[a[i],b[i],b[j]],[a[i],b[j],a[j]]]
            e=R[-1]; o=np.argsort(e[:,0]); T+=[[e[i],e.mean(0),e[(i+1)%n]] for i in range(n)]; T=np.array(T); T=T[np.linalg.norm(np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]),axis=1)>1e-10]
            TIPS.append(outward(T))
print('open',[(len(P),P.min(0).round(2).tolist(),P.max(0).round(2).tolist()) for P,ok in loops(main) if len(P)>5 and np.ptp(P,0).max()>.05])
def plug(P,by,m,name='inside',ref=None): # a hole in the skin gets a dark pocket behind it
    g=ob(name,30); c=P.mean(0); Q=P+np.asarray(by); d=Q.mean(0); n=len(P)
    for i in range(n): j=(i+1)%n; q=[P[i],P[j],Q[j],Q[i]]; g.quad(q,m,(c+d)/2-sum(q)/4)
    for i in range(n): g.tri(Q[i],Q[(i+1)%n],d,m,c-d)
for P,ok in loops(main):
    lo,hi=P.min(0),P.max(0)
    if not ok: continue
    if hi[0]<-4.2 and lo[0]>-4.6: s=np.sign(P[:,2].mean()); plug(P,(0.03,0,-.16*s),'soot')
    if hi[1]>1.36 and np.ptp(P,0).max()<.09 and lo[0]>1.5: main=np.concatenate([main,np.array([t if np.cross(t[1]-t[0],t[2]-t[0])[1]>=0 else t[::-1] for t in (np.array([P[i],P[(i+1)%len(P)],P.mean(0)]) for i in range(len(P)))])]) # small notches at the hinge of the cargo door
# the sunk air scoops of the cowl are flat here: they lost their shape in the lighter models, and the NG has them at other places. They are painted
for x0,x1,y0,y1 in((-3.69,-3.45,.16,.33),(-4.21,-4.085,.258,.35),(-4.14,-3.955,.655,.749),(-4.25,-3.98,.775,.86),(-4.25,-3.98,-.24,-.12)):
    for s in((1,-1) if y1<.75 and y0>0 else (0,)):
        q=main.reshape(-1,3); k=((q[:,0]>x0)&(q[:,0]<x1)&(q[:,1]>y0)&(q[:,1]<y1)&((q[:,2]*s>.1) if s else (abs(q[:,2])<.1))).reshape(-1,3); gone=k.all(1); left=main[~gone]; add=[]
        for P,ok in loops(left):
            if ok and ((P[:,0]>x0)&(P[:,0]<x1)&(P[:,1]>y0)&(P[:,1]<y1)&((P[:,2]*s>.1) if s else (abs(P[:,2])<.1))).all(): add+=[P[list(t)] for t in cut_poly(P,list(range(len(P))))]
        print('scoop',(x0,x1,s),'faces away',int(gone.sum()),'new',len(add))
        if add: main=np.concatenate([left,np.array(add)])
# a soft hollow in the cowl under each exhaust, from the spinner back to the outlet for warm air: it gives the inlet its cheek
HX0,HX1=float(ahead(6.42)),float(ahead(5.74))
HOLES=[]
def relaid(T,s): # one side of the cowl gets a net of even triangles instead of the long ones that ran along it: a hollow pressed into those gave stripes of light and shade
    from mathutils.geometry import delaunay_2d_cdt; from mathutils.bvhtree import BVHTree; from mathutils import Vector
    B=BVHTree.FromPolygons([tuple(map(float,v)) for v in T.reshape(-1,3)],[(i*3,i*3+1,i*3+2) for i in range(len(T))]); un=lambda a:np.array([0,math.sin(a),s*math.cos(a)]); fl=lambda p:np.array([p[0],math.atan2(p[1]-SH.yc(p[0]),s*p[2])*SH.R])
    def up(p): u=un(p[1]/SH.R); r=B.ray_cast(tuple(map(float,np.array([p[0],float(SH.yc(p[0])),0])+u*2)),tuple(map(float,-u)),2.); return None if r[0] is None else np.array(r[0])
    c=T.mean(1); n=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]); k=(c[:,0]>-4.715)&(c[:,0]<-3.84)&(c[:,1]>.055)&(c[:,1]<.80)&(c[:,2]*s>.24)&((n[:,1]*(c[:,1]-SH.yc(c[:,0]))+n[:,2]*c[:,2])>0)
    for i in np.nonzero(k)[0]: p=up(fl(c[i])); k[i]=p is not None and np.linalg.norm(p-c[i])<.006
    old=max(comps(T[k]),key=len); mine={tuple(sorted(map(key,t))) for t in old}; rest=np.array([t for t in T if tuple(sorted(map(key,t))) not in mine]); RL=sorted([q for q,_ in loops(old)],key=len); print('cowl: faces laid anew',len(old),'edges',[(len(q),q.min(0).round(3).tolist(),q.max(0).round(3).tolist()) for q in RL])
    RL=[max(RL,key=lambda q:np.ptp(q[:,0])*np.ptp(q[:,1]))]; Q=[]; ED=[]; back=[] # the source's own hole round the exhaust is smaller and goes
    for q in RL: n0=len(Q); Q+=[fl(p) for p in q]; back+=list(q); ED+=[(n0+i,n0+(i+1)%len(q)) for i in range(len(q))]
    HO=np.array([np.array(B.ray_cast((-4.395+.163*math.cos(t),.458+.128*math.sin(t),2.*s),(0,0,-s),2.)[0]) for t in np.linspace(0,2*math.pi,22,endpoint=False)]); HOLES.append(HO); RL.append(HO); n0=len(Q); Q+=[fl(p) for p in HO]; back+=list(HO); ED+=[(n0+i,n0+(i+1)%22) for i in range(22)] # the oval hole that the exhaust comes out of
    LP=[np.array([fl(p) for p in q]) for q in RL]; inside=lambda p:sum(bool(np.sum(((a:=P)[:,1]>p[1])!=((b:=np.roll(P,-1,0))[:,1]>p[1]))) and np.sum(((a[:,1]>p[1])!=(b[:,1]>p[1]))&(p[0]<(b[:,0]-a[:,0])*(p[1]-a[:,1])/np.where(a[:,1]==b[:,1],1,b[:,1]-a[:,1])+a[:,0]))%2 for P in LP)%2==1
    near=cKDTree(np.array(Q)); st=.046
    for j,a in enumerate(np.arange(-.6,.9,st*.866)):
        for x in np.arange(-4.72,-3.80,st): p=np.array([x+(j%2)*st/2,a]); inside(p) and near.query(p)[0]>st*.62 and Q.append(p)
    V2,_,F2,ov,_,_=delaunay_2d_cdt([Vector(map(float,p)) for p in Q],ED,[],0,1e-6); V3=np.array([back[o[0]] if o and o[0]<len(back) else up(v) for v,o in zip(V2,ov)]); R=[]
    for f3 in F2:
        if inside(np.mean([V2[i] for i in f3],0)): t=V3[list(f3)]; m=np.cross(t[1]-t[0],t[2]-t[0]); c_=t.mean(0); np.linalg.norm(m)>1e-9 and R.append(t if m@(c_-[c_[0],SH.yc(c_[0]),0])>0 else t[::-1])
    print('  now',len(R)); return np.concatenate([rest,np.round(np.array(R),4)])
def hollow(T):
    T=relaid(relaid(np.array(T,float),1),-1); near=lambda p,g=0.:(p[:,0]>HX0-.1-g)&(p[:,0]<HX1+.05+g)&(p[:,1]>.10-g)&(p[:,1]<.42+g)&(abs(p[:,2])>.22)
    T=finer(T,lambda a,b:(near(a)|near(b))&(np.linalg.norm(a-b,axis=1)>.062)); n_=len(T); T=np.concatenate([T]+[np.repeat(h[:,None],3,1) for h in HOLES]); q=T.reshape(-1,3); k=near(q)&(q[:,0]>-4.72); p=q[k]; t=np.clip((p[:,0]-HX0)/(HX1-HX0),0,1); mid=.262+.065*np.clip(1-(p[:,0]+4.70)/.30,0,1)**2; d=(p[:,1]-mid)/np.where(p[:,1]>mid,.100,.070); deep=.034*np.clip(1-d*d,0,1)**1.5*np.clip((1-t)/.55,0,1)**1.3; swell=.010*np.exp(-((p[:,1]-(mid-.085))/.045)**2)*np.clip((1-t)/.6,0,1)
    n=np.stack([0*p[:,0],p[:,1]-SH.yc(p[:,0]),p[:,2]],1); n/=np.linalg.norm(n,axis=1)[:,None]; q[k]=p+n*((swell-deep)*np.clip((p[:,0]+4.695)/.09,0,1))[:,None]; HOLES[:]=[np.round(T[n_+i*22:n_+i*22+22,0],4) for i in (0,1)]; return np.round(T[:n_],4)
main=hollow(main)
from mathutils.bvhtree import BVHTree
def tree(T): return BVHTree.FromPolygons([tuple(map(float,v)) for v in T.reshape(-1,3)],[(i*3,i*3+1,i*3+2) for i in range(len(T))])
# the fairing of the wing stands on the body with a clear edge: from above the end of the black rubber up to 1.60 m above the ground, and back in one arc
FE=np.array([(-.80,-.20),(-.70,-.02),(-.62,.095),(-.52,.178),(-.38,.245),(-.15,.312),(.10,.352),(.34,.370),(.65,.366),(.95,.350),(1.30,.318),(1.64,.265),(2.00,.185),(2.29,.095),(2.50,.005),(2.70,-.10)]); FX=np.linspace(-.80,2.70,701); FY_=__import__('scipy.interpolate',fromlist=['x']).PchipInterpolator(FE[:,0],FE[:,1])(FX); FL=cKDTree(np.stack([FX,FY_],1))
def under_edge(p): # how far below that line, across it; above it less than 0
    d,i=FL.query(p[:,:2]); return np.where(p[:,1]<np.interp(p[:,0],FX,FY_),d,-d)
FAIRED=lambda p:np.interp(p[:,0],[-.70,-.60,-.42,-.28,1.55,2.45],[0,.10,.72,1,1,0])*np.clip((abs(p[:,2])-.60)/.1,0,1)
def fairing(T):
    T=np.array(T,float); a,b,z=T.min(1),T.max(1),abs(T[:,:,2]); k=(b[:,0]>-1.3)&(a[:,0]<3.2)&(b[:,1]>-.6)&(a[:,1]<1.2)&(z.max(1)>.5)&(z.min(1)<1.6); S=T[k]; near=lambda p:(abs(under_edge(p))<.10)&(FAIRED(p)>0)&(abs(p[:,2])<1.2)
    S=finer(S,lambda a,b:(near(a)|near(b)|near((a+b)/2))&(np.linalg.norm(a-b,axis=1)>.17))
    for l in(-.022,0.,.022,.048): S=along(S,lambda p:np.where((p[:,0]>-.70)&(p[:,0]<2.45)&(abs(p[:,2])>.6)&(abs(p[:,2])<1.05),under_edge(p)-l,9.))
    q=S.reshape(-1,3); d=under_edge(q); out_=.017*np.interp(d,[0,.022,.048,.20,.32],[0,.72,1,.75,0])*FAIRED(q)*np.interp(abs(q[:,2]),[.885,.965],[1,0]); n=np.stack([0*q[:,0],q[:,1]-SH.yc(q[:,0]),q[:,2]],1); n/=np.linalg.norm(n,axis=1)[:,None]; q+=n*out_[:,None]; return np.concatenate([T[~k],np.round(S,4)])
main=fairing(main)
# on the right the source has large flat faces where the door is on the left: up to 2 mm too deep, and one saw their edges in the light. They get more corners, and those stand where they stand on the left
def evened(T):
    LS=np.concatenate([main[main[:,:,2].min(1)>.3],fairing(comps(tris('pax_door.ext'))[0])])*[1,1,-1]; B=tree(LS[:,::-1]); zone=lambda p,g=0.:(p[:,0]>-.80-g)&(p[:,0]<-.03+g)&(p[:,1]>.325-g)&(p[:,1]<.56+g)&(p[:,2]<-.5)&(p[:,2]>-1.)
    T=finer(T,lambda a,b:(zone(a)|zone(b)|zone((a+b)/2))&(np.linalg.norm(a-b,axis=1)>.10),3); q=T.reshape(-1,3); k=np.nonzero(zone(q))[0]; n=0
    for i in k:
        h=B.ray_cast((q[i,0],q[i,1],-3.),(0,0,1),4.)[0]
        if h is not None and .0002<abs(h[2]-q[i,2])<.004: q[i,2]=h[2]; n+=1
    print('right side evened: corners',len(k),'moved',n); return np.round(q.reshape(-1,3,3),4)
main=evened(main)
# needles go: corners a few millimetres apart become one, and a needle along an edge gives its corner to the neighbour across it. They have no direction of their own, and each one was a spike in the light. Open edges stay as they are, doors and other parts fit there
def tidy(T,zone,short=.008,low=.0035):
    T=np.round(np.asarray(T,float),4); n0=len(T); cz=zone(T.mean(1)); rest,T=T[~cz],T[cz]; fixed={key(p) for p in rest.reshape(-1,3)}; same=flips=0
    for _ in range(80):
        K=[[key(p) for p in t] for t in T]; E=defaultdict(list); [E[tuple(sorted((k[i],k[(i+1)%3])))].append((n,i)) for n,k in enumerate(K) for i in range(3)]; edge=fixed|{p for e,w in E.items() if len(w)!=2 for p in e}; AT={k:p for kk,t in zip(K,T) for k,p in zip(kk,t)}; to={}; busy=set(); near=defaultdict(set); [near[k].update(kk) for kk in K for k in kk]
        for d,a,b in sorted((math.dist(AT[a],AT[b]),a,b) for a,b in E):
            if d>short: break
            if a in edge: a,b=b,a
            if a in edge or a in busy or b in busy: continue
            to[a]=AT[b]; busy|=near[a]|near[b]; same+=1
        if to:
            T=np.array([[to.get(k,p) for k,p in zip(kk,t)] for kk,t in zip(K,T)]); T=np.array([t for t in T if len({key(p) for p in t})==3]); continue
        nr=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]); ar=np.linalg.norm(nr,axis=1); ln=np.linalg.norm(T-np.roll(T,-1,1),axis=2); hi=ar/ln.max(1); used=set(); new=[]; done=0
        for n in np.argsort(hi):
            if hi[n]>low: break
            i=int(ln[n].argmax()); w=E[tuple(sorted((K[n][i],K[n][(i+1)%3])))]
            if len(w)!=2: continue
            m,j=w[0] if w[1][0]==n else w[1]
            if n in used or m in used: continue
            a,b,p,c=T[n][i],T[n][(i+1)%3],T[n][(i+2)%3],T[m][(j+2)%3]; two=[np.array([a,c,p]),np.array([c,b,p])]; old=nr[m]+nr[n]; old=old/(np.linalg.norm(old)+1e-12); q=[np.cross(t[1]-t[0],t[2]-t[0]) for t in two]; h2=[np.linalg.norm(v)/max(math.dist(t[k],t[k-1]) for k in range(3)) for v,t in zip(q,two)]
            if min(h2)<=hi[n]*1.5 or min(v@old/(np.linalg.norm(v)+1e-12) for v in q)<.8 or tuple(sorted((key(p),key(c)))) in E: continue
            used|={n,m}; new+=two; done+=1
        if not done: break
        flips+=done; T=np.concatenate([np.delete(T,list(used),0),np.array(new)])
    print('needles: corners made one',same,'edges turned',flips,'faces',n0,'->',len(rest)+len(T)); return np.concatenate([rest,T])
main=tidy(main,lambda c:(c[:,0]>-1.45)&(c[:,0]<3.6)&(abs(c[:,2])<1.02)&(c[:,1]>-.45)&(c[:,1]<.75))
def unstep(T,zone,wide=.012): # the top of the fin stood a few millimetres out over the part below it, on a shelf as thin as a line: the corners of its outer rim move to the inner one
    T=np.round(np.asarray(T,float),4); c=T.mean(1); n=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]); n/=np.linalg.norm(n,axis=1)[:,None]+1e-12; z=zone(c); sh=z&(abs(n[:,1])>.9)&(np.ptp(T[:,:,1],1)<.014); rim={key(p) for p in T[sh].reshape(-1,3)}; low={key(p) for t in T[~sh] if t[:,1].min()<t[:,1].max()-.01 for p in t if p[1]>t[:,1].max()-.004}&rim
    I=np.array(sorted(low)); kd=cKDTree(I); to={}
    for p in rim-low: d,i=kd.query(p); d<wide and to.update({p:I[i]})
    T=np.array([[to.get(key(p),p) for p in t] for t in T]); T=np.array([t for t in T if len({key(p) for p in t})==3]); print('shelf at the top of the fin: faces',int(sh.sum()),'corners moved',len(to),'of',len(rim-low)); return T
main=unstep(main,lambda c:(c[:,0]>6.6)&(c[:,0]<8.0)&(c[:,1]>2.55)&(c[:,1]<2.64)&(abs(c[:,2])<.2)&(abs(c[:,2])>.002))
# the flap and its groove become one skin with the wing: the game cuts the flaps out by itself (wings.json), and finds one sheet above and one below. The gap is painted
XU,YU=(lambda z:1.4734-.10164*abs(z)),(lambda z:.142+.1112*(abs(z)-3.6)); XL,YL=(lambda z:1.0026-.0707*abs(z)),(lambda z:.064+.1196*(abs(z)-3.6)) # where the upper skin of the wing ends above the flap, and the lower one ahead of it
def normals(T): n=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]); return n/(np.linalg.norm(n,axis=1)[:,None]+1e-12)
c=main.mean(1); n=normals(main); groove=(n[:,1]<0)&(c[:,0]>XL(c[:,2])-.002)&(c[:,0]<XU(c[:,2])+.01)&(abs(c[:,2])<5.70)&(abs(c[:,2])>.95)&(c[:,1]>YL(c[:,2])+.002); print('groove of the flaps: faces away',int(groove.sum())); main=main[~groove]
FLAPS=[]
def border(T): # the corners of open edges
    E={}; [E.setdefault((key(t[i]),key(t[(i+1)%3])),t[i]) for t in T for i in range(3)]; return np.array([p for (a,b),p in E.items() if (b,a) not in E])
q=border(main[abs(main.mean(1)[:,2])>.5]); OPEN=cKDTree(q[(q[:,0]>.55)&(abs(q[:,2])>.95)&(abs(q[:,2])<5.75)])
for a in 'LR':
    T=next(g for g in comps(tris('flap.'+a)) if np.ptp(g[:,:,2])>1); T=outward(T); c=T.mean(1); n=normals(T); T=T[~((c[:,0]<XU(c[:,2])-.001)&(n[:,1]>-.05))]; q=T.reshape(-1,3).copy(); z=q[:,2]; near=(q[:,0]<XL(z)+.024); up=(abs(q[:,0]-XU(z))<.006)&(q[:,1]>YU(z)-.012); print('flap',a,'points moved to the wing',int(near.sum()),int(up.sum()),'worst',np.linalg.norm(np.stack([q[up,0]-XU(z[up]),q[up,1]-YU(z[up])]),axis=0).max().round(4))
    q[near,0]=XL(z[near]); q[near,1]=YL(z[near]); q[up,0]=XU(z[up]); q[up,1]=YU(z[up]); T=q.reshape(-1,3,3); T=T[np.linalg.norm(np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]),axis=1)>1e-9]; s=1 if a=='L' else -1; T=halve(halve(T,2,.9918*s),2,.9965*s); q=T.reshape(-1,3).copy(); d,i=OPEN.query(q); q[d<.007]=OPEN.data[i[d<.007]]; print('  shares points with the wing',len(set(map(key,q[d<.007])))); T=q.reshape(-1,3,3); FLAPS.append(T[np.linalg.norm(np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]),axis=1)>1e-9])
# a sheet on the right side lay three millimetres deeper than on the left one: a step in the light over the wing
q=main.reshape(-1,3).copy(); f=(abs(q-[.0096,.3459,0])[:,:2].max(1)<.002)&(abs(abs(q[:,2])-.8347)<.0015); print('sheet over the wing: corners moved',int(f.sum())); q[f]=np.stack([np.full(f.sum(),.0096),np.full(f.sum(),.3462),np.sign(q[f,2])*.8375],1)
main=np.round(q.reshape(-1,3,3),4); main=main[np.linalg.norm(np.cross(main[:,1]-main[:,0],main[:,2]-main[:,0]),axis=1)>1e-9]; FLAPS=[np.round(T,4) for T in FLAPS]
main=halve(main,2,0.)
WING=np.concatenate([main,*FLAPS,*TIPS]); WING=WING[abs(WING.mean(1)[:,2])>.7]; wn=normals(WING); OVER,BELOW=tree(WING[wn[:,1]>.2]),tree(WING[wn[:,1]<-.2])
def skinat(p,top): # how high the upper or the lower skin of the wing is above some place
    r=(OVER.ray_cast((float(p[0]),float(p[1])+2,float(p[2])),(0,-1,0),4) if top else BELOW.ray_cast((float(p[0]),float(p[1])-2,float(p[2])),(0,1,0),4)); return None if r[0] is None else r[0][1]
    h=np.array([[(lambda y:-9. if y is None else p[1]-y)(skinat(p,False)) for p in t] for t in T]); T=T[h.min(1)<up].copy(); h=h[h.min(1)<up]; T[:,:,1]-=np.maximum(h-up,0); n=np.linalg.norm(np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]),axis=1); return T[n>1e-9]
def looksin(T,far): # which faces look at another face of the same piece close by: the inside of a pipe or a duct
    b=tree(T); n=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]); n/=np.linalg.norm(n,axis=1)[:,None]+1e-12; c=T.mean(1); return np.array([b.ray_cast(tuple(map(float,a+q*.002)),tuple(map(float,q)),far)[0] is not None for a,q in zip(c,n)])
AIL=np.concatenate([slim(np.array(tris('aileron.'+a),float)) for a in 'LR']); m=normals(AIL); AUP,ALOW=tree(AIL[m[:,1]>.1]),tree(AIL[m[:,1]<-.1])
def hinged(T): # the wing goes on .06 m farther over each aileron than in the source: that is where the maker's plan has the hinge line
    T=np.array(T,float); k=(abs(T[:,:,2]).max(1)>5.6)&(T[:,:,0].min(1)>.20)&(T[:,:,0].max(1)<1.05); K_=T[k]
    for z in(5.745,7.480): K_=halve(halve(K_,2,z),2,-z) # corners close to both ends, so that the whole edge moves and not only its middle
    T=np.concatenate([T[~k],K_]); q=T.reshape(-1,3); a_=abs(q[:,2]); X_={}
    for s in(1,-1):
        for up in(1,0):
            k=np.nonzero((q[:,2]*s>5.735)&(q[:,2]*s<7.49)&(q[:,0]>.40)&(q[:,0]<.98))[0]; n=np.repeat(normals(T),3,0)[k,1]; k=k[(n>.1) if up else (n<-.1)]; edge={key(p) for P,_ in loops(T[np.repeat((normals(T)[:,1]>.1) if up else (normals(T)[:,1]<-.1),1)]) for p in P}; k=[i for i in k if key(q[i]) in edge]
            for i in k:
                r=(AUP.ray_cast((q[i,0]+.06,3.,q[i,2]),(0,-1,0),4) if up else ALOW.ray_cast((q[i,0]+.06,-3.,q[i,2]),(0,1,0),5))
                if r[0] is not None and abs(r[0][1]-q[i,1])<.03: X_[key(q[i])]=(q[i,0]+.06,r[0][1]+(.0025 if up else -.0025),q[i,2])
    print('hinge line of the ailerons: corners moved',len(X_)); return np.array([[X_.get(key(p),p) for p in t] for t in T])
main=hinged(main)
# the bay that the inner end of each flap slides out of is a piece of its own, plain primer. The game takes loose pieces that lie wholly beside the cabin along with the flap (`goes` in wings.json), so a flange inside the body holds on to it: without that the bay of the right side went away, and one looked into the cabin
q=main.reshape(-1,3); a_=abs(q[:,2]); inbay=((q[:,0]>.928)&(q[:,0]<1.5575)&(a_>.4395)&(a_<.9935)&(q[:,1]<-.115)&(q[:,0]<1.402+1.24*np.clip(a_-.441,0,1))).reshape(-1,3).all(1)&(normals(main)[:,1]<.1)
print('bay of the flap: faces',int(inbay.sum())); plain('flapbay',main[inbay],'primer',30); main=main[~inbay]
for s in(1,-1): ob('flapbay',30).add([(1.169,-.2,s*.44),(1.295,-.199,s*.44),(1.23,-.17,s*.30)],None,'primer',1)
# the edge of the round hole of each main wheel gets twice as many corners, on the circle
WC=(.433,1.376,.355); WN=(.4325,1.4030,.3270) # middle (along, out) and radius: of the source, and now
def onring(p): d=np.hypot(p[:,0]-WC[0],abs(p[:,2])-WC[1]); return (abs(d-WC[2])<.0075)&(abs(p[:,2])<1.735)&(p[:,1]<-.12)&(p[:,1]>-.45)
rounder=lambda T:finer(np.array(T,float),lambda a,b:onring(a)&onring(b)&(np.linalg.norm(a-b,axis=1)>.052)&(np.linalg.norm(a-b,axis=1)<.20)&(a[:,2]*b[:,2]>0),1)
main=rounder(main)
# ---- the weather radar on the right wing: a pod right on the seam of the tip, black in front. Behind the cap it becomes one body with the wing: from the seam outwards and up to the middle of the tip the skin is drawn anew, in even rings from front to back. Each ring is the outline of wing and pod together at one place along the aircraft, melted into each other as putty would do it, with a corner right on the front edge of the tip
from scipy.ndimage import map_coordinates,spline_filter,gaussian_filter1d
from scipy.interpolate import PchipInterpolator,CubicSpline
PZ,PY,PR_=-7.69,.505,.155; X0P=float(ahead(2.50)); XCAP=X0P+.445; ZI,XE_=7.46,.42 # the seam; how far back the new skin goes
P=next(P for P,ok in loops(main) if ok and abs(P[:,2]+ZT).max()<1e-3); x0,x1=P[:,0].min(),P[:,0].max(); yl,yt=[float(P[abs(P[:,0]-x)<.004][:,1].mean()) for x in(x0,x1)]; t=(P[:,0]-x0)/(x1-x0); h=P[:,1]-(yl+(yt-yl)*t); zs=[ZT]+[s[0] for s in ST]; FA_,FB_,FK_=(PchipInterpolator(zs,[v]+[s[i] for s in ST]) for i,v in((1,x0),(2,x1),(3,1.)))
R=[]
for z in np.concatenate([np.linspace(ZT,8.05,56),np.linspace(8.06,8.143,8)]): u,l_=float(RISE(z)),LOW_(z); xa,xb,k=float(FA_(z)),float(FB_(z)),float(FK_(z)); ya,yb=yl+(.868-yl)*l_,yt+(.890-yt)*u; R.append(np.stack([xa+(xb-xa)*t,ya+(yb-ya)*t+h*k,np.full(len(t),-z)],1))
FT_=outward(np.array([q for a,b in zip(R,R[1:]) for i in range(len(P)) for j in((i+1)%len(P),) for q in([a[i],b[i],b[j]],[a[i],b[j],a[j]])]+[[R[-1][i],R[-1].mean(0),R[-1][(i+1)%len(P)]] for i in range(len(P))])); FT_=FT_[np.linalg.norm(np.cross(FT_[:,1]-FT_[:,0],FT_[:,2]-FT_[:,0]),axis=1)>1e-10]
c=main.mean(1); SKIN_=np.concatenate([main[(main[:,:,2].min(1)<-7.2)&(c[:,2]>-ZT-.001)],FT_]); near_=tree(SKIN_); m=normals(SKIN_); UPP,LOWR=tree(SKIN_[m[:,1]>.02]),tree(SKIN_[m[:,1]<-.02])
h_=.01; o_=np.array([XCAP-.05,.24,-8.16]); n_=(int((XE_+.05-o_[0])/h_)+1,72,79); G=np.stack(np.meshgrid(*(o_[a]+h_*np.arange(n_[a]) for a in range(3)),indexing='ij'),-1); DW=np.zeros(n_)
for i in np.ndindex(*n_): DW[i]=near_.find_nearest(tuple(map(float,G[i])))[3]
for i in range(n_[0]): # inside is what lies between the upper and the lower skin
    for k in range(n_[2]):
        for e_ in((.0003,.0004),(.0026,.0011),(-.0023,-.0017)): # a ray that runs exactly along the edge of two faces misses both of them now and then
            x_,z_=float(G[i,0,k,0])+e_[0],float(G[i,0,k,2])+e_[1]; a,b=UPP.ray_cast((x_,3.,z_),(0,-1,0),4),LOWR.ray_cast((x_,-3.,z_),(0,1,0),5)
            if a[0] is not None and b[0] is not None: y=G[i,:,k,1]; DW[i,(y<a[0][1])&(y>b[0][1]),k]*=-1; break
tail_=[(-.2,.155),(.04,.155),(.10,.1525),(.20,.143),(.30,.127),(.40,.105),(.50,.077),(.58,.046),(.655,.0)]; q=G-[XCAP,PY,PZ]; u=np.clip(q[...,0]/.655,0,1); q[...,1]-=.050*u**1.4; q[...,2]-=-.02*u; r_=np.hypot(q[...,1],q[...,2]); tail_=PchipInterpolator(*zip(*tail_)); x_=np.clip(q[...,0],-.2,.655); DP=np.maximum((r_-tail_(x_))/np.sqrt(1+np.minimum(tail_(x_,1)**2,4.)),q[...,0]-.655) # the pod behind its cap, getting thinner towards its end
soft=(.012+.095*np.clip((G[...,0]-XCAP-.01)/.16,0,1))*(.55+.45*np.clip((PZ+.04-G[...,2])/.10,0,1)); DM=melt(DW,DP,soft); COEF=spline_filter(DM,3); melted=lambda P:map_coordinates(COEF,((np.asarray(P,float)-o_)/h_).T,order=3,prefilter=False,mode='nearest')
def outlines(x,h=.004): # the outline of the melted body at one place along the aircraft: points (height, across), from its inner lower end round the outside to its inner upper end
    ys,zs_=np.arange(.26,.93,h),np.arange(-8.15,-7.395,h); Y,Z=np.meshgrid(ys,zs_,indexing='ij'); F=melted(np.stack([np.full(Y.size,x),Y.ravel(),Z.ravel()],1)).reshape(Y.shape); s=F<0; at=defaultdict(list); pt={}
    def edge(i,j,ax):
        k=(i,j,ax)
        if k not in pt: a,b=F[i,j],F[i+(ax==0),j+(ax==1)]; t=a/(a-b); pt[k]=(ys[i]+(h*t if ax==0 else 0),zs_[j]+(h*t if ax==1 else 0))
        return k
    n4=s[:-1,:-1].astype(int)+s[1:,:-1]+s[:-1,1:]+s[1:,1:]
    for i,j in zip(*np.nonzero((n4>0)&(n4<4))):
        e=[]; (s[i,j]!=s[i+1,j]) and e.append(edge(i,j,0)); (s[i+1,j]!=s[i+1,j+1]) and e.append(edge(i+1,j,1)); (s[i,j+1]!=s[i+1,j+1]) and e.append(edge(i,j+1,0)); (s[i,j]!=s[i,j+1]) and e.append(edge(i,j,1))
        for a,b in zip(e[::2],e[1::2]): at[a].append(b); at[b].append(a)
    best=[]; seen=set()
    for s0 in sorted(at,key=lambda k:len(at[k])):
        if s0 in seen: continue
        q=[s0]; seen.add(s0)
        while True:
            m_=[k for k in at[q[-1]] if k not in seen]
            if not m_: break
            q.append(m_[0]); seen.add(m_[0])
        if len(q)>len(best): best=q; shut=len(at[s0])==2 and s0 in at[q[-1]]
    C_=np.array([pt[k] for k in best])
    if shut: i=int(C_[:,1].argmax()); C_=np.roll(C_,-i,0); C_=np.concatenate([C_,C_[:1]])
    if C_[len(C_)//8,0]>C_[-1-len(C_)//8,0]: C_=C_[::-1]
    if not shut: # it ends on the seam
        k=np.nonzero(C_[:,1]<=-ZI)[0]; i,j=k[0],k[-1]; cut=lambda a,b:a+(b-a)*((-ZI-a[1])/(b[1]-a[1])); C_=np.concatenate([[cut(C_[i-1],C_[i])] if i else C_[:0],C_[i:j+1],[cut(C_[j],C_[j+1])] if j+1<len(C_) else C_[:0]])
    return C_,shut
NH=11 # corners from the seam to the front edge, above and below
def ring_(x):
    C_,shut=outlines(x); i=int(C_[:,1].argmin()); d=np.gradient(gaussian_filter1d(C_,4,axis=0),axis=0); a=np.unwrap(np.arctan2(d[:,1],d[:,0])); w=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(C_,axis=0),axis=1)+.045*abs(np.diff(a)))]); g=np.concatenate([np.linspace(0,w[i],NH+1),np.linspace(w[i],w[-1],NH+1)[1:]]); return np.stack([np.full(len(g),x),np.interp(g,w,C_[:,0]),np.interp(g,w,C_[:,1])],1),shut
XF_=float(min(main[(c[:,2]<-7.4)&(c[:,2]>-7.55)].reshape(-1,3)[:,0])); XS_=[XCAP]+[x for x in(XCAP+.022,) if x<XF_-.008]+[XF_+a for a in(.003,.012,.034,.070,.115,.165,.22,.28,.345,.41,.48,.55,.62) if XCAP+.012<XF_+a<XE_-.02]+[XE_]; RG=[ring_(x) for x in XS_]; print('right tip: front edge of the wing at the seam %.3f, end of the cap %.3f, rings'%(XF_,XCAP),[(round(x,3),s) for x,(_,s) in zip(XS_,RG)])
T=[]
for (a,_),(b,_) in zip(RG,RG[1:]):
    for i in range(2*NH): T+=[(a[i],a[i+1],b[i+1]),(a[i],b[i+1],b[i])] if (i<NH) else [(a[i],a[i+1],b[i]),(a[i+1],b[i+1],b[i])]
T=np.array(T); T=T[np.linalg.norm(np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]),axis=1)>1e-8]
def grad(P,e=.012): P=np.asarray(P,float); g=np.stack([melted(P+np.eye(3)[a]*e)-melted(P-np.eye(3)[a]*e) for a in range(3)],-1); return g/np.linalg.norm(g,axis=-1,keepdims=True)
q=T.reshape(-1,3); T=np.where(((np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0])*grad(T.mean(1))).sum(1)>0)[:,None,None],T,T[:,::-1]); NEWTIP=T; q=T.reshape(-1,3); NORM.append((q,grad(q))); print('pod and front of the right tip: triangles',len(T),'farthest from the melted body %.4f'%abs(melted(T.mean(1))).max())
def without(T): # the old skin goes there; it stays a centimetre longer, under the edge of the new one
    T=halve(halve(T,0,XE_-.012),2,-ZI-.012); c=T.mean(1); return T[~((c[:,0]<XE_-.012)&(c[:,2]<-ZI-.012))]
k=main[:,:,2].min(1)<-ZI-.012; main=np.concatenate([main[~k],without(main[k])]); TIPS[1]=without(TIPS[1])
q=main.mean(1); n=np.cross(main[:,1]-main[:,0],main[:,2]-main[:,0]); n/=np.linalg.norm(n,axis=1)[:,None]; duct=np.zeros(len(main),bool); near=(q[:,0]<-4.25)&(q[:,1]<.42)&(abs(q[:,2])<.36); duct[near]=looksin(main[near],.7); duct|=(q[:,0]<-4.845)&(n[:,0]<-.8); duct|=(q[:,0]>-4.7)&(q[:,0]<-4.2)&(n[:,0]<-.55)&(q[:,1]<.34)&(q[:,1]>-.05)&(abs(q[:,2])<.33)
# ---- the round hole of each main wheel: the wheel swings in 4 cm farther out now, and is bigger; the hole follows, so that the tyre fills it and lies flush with the wing
WHOLE=np.concatenate([P for P,ok in loops(main) if P[:,2].min()>.9 and P[:,2].max()<3 and P[:,1].max()<0]); WHOLE=WHOLE[abs(np.hypot(WHOLE[:,0]-WC[0],WHOLE[:,2]-WC[1])-WC[2])<.012]; A3=lambda q:np.stack([0*q[:,0]+1,q[:,0],q[:,2],q[:,0]**2,q[:,2]**2,q[:,0]*q[:,2]],1); W3=np.linalg.lstsq(A3(WHOLE),WHOLE[:,1],rcond=None)[0]; print('corners of the hole of a wheel',len(WHOLE),'farthest from the curved sheet through them %.4f'%abs(A3(WHOLE)@W3-WHOLE[:,1]).max())
def wellmoved(T):
    T=np.array(T,float); q=T.reshape(-1,3); a=np.stack([q[:,0],q[:,1],abs(q[:,2])],1); d=np.hypot(a[:,0]-WC[0],a[:,2]-WC[1]); k=(abs(d-WC[2])<.014)&(a[:,2]<1.735)&(a[:,1]<-.12); m=a[k].copy(); n=m.copy(); f=(WN[2]/d[k]); n[:,0]=WN[0]+(m[:,0]-WC[0])*f; n[:,2]=WN[1]+(m[:,2]-WC[1])*f; n[:,1]=m[:,1]+A3(n)@W3-A3(m)@W3; n[:,2]*=np.sign(q[k,2]); q[k]=n; return q.reshape(-1,3,3)
main=wellmoved(main)
# ---- the cockpit: five panes, each with round corners, a black seal and a post in the colour of the body between it and the next one. The source's own panes nearly touched each other and were a little too far back, so skin and panes there are laid out anew on the same surface. Flat coordinates: along, and round the body as in the picture
from mathutils.geometry import delaunay_2d_cdt
q=main.mean(1); part=(q[:,0]>-2.98)&(q[:,0]<-1.44)&(q[:,1]>.70); PANES=np.concatenate([g for g in comps(tris('windows')) if g[:,:,0].max()<-1.5]); S0=np.concatenate([main[part],PANES]); wide_=(q[:,0]>-3.7)&(q[:,0]<-1.25)&(q[:,1]>.3); NB=np.concatenate([main[wide_],PANES])
BND=max((P for P,ok in loops(S0) if ok),key=len); print('cockpit: faces',len(S0),'edge',len(BND),'other edges',[len(P) for P,ok in loops(S0) if len(P)!=len(BND)])
def finely(T,l): # the same faces in small pieces: middle, direction and size of each
    C,N=[],[]
    for t in T:
        k=max(1,int(np.linalg.norm(t-np.roll(t,1,0),axis=1).max()/l)); n=np.cross(t[1]-t[0],t[2]-t[0])/(2*k*k); u,v=(t[1]-t[0])/k,(t[2]-t[0])/k
        for i in range(k):
            for j in range(k-i): C.append(t[0]+u*(i+1/3)+v*(j+1/3)); N.append(n); (i+j<k-1) and (C.append(t[0]+u*(i+2/3)+v*(j+2/3)),N.append(n))
    return np.array(C),np.array(N)
FC,FN=finely(NB,.03); FT=cKDTree(FC)
def smooth(P,sig=.045): # the direction of the skin round about each point
    R=[]
    for p,i in zip(P,FT.query_ball_point(P,sig*2.6)): w=np.exp(-((FC[i]-p)**2).sum(1)/(2*sig*sig)); n=(FN[i]*w[:,None]).sum(0); R.append(n/np.linalg.norm(n))
    return np.array(R)
flat=lambda p:np.array([p[0],SH.R*((math.atan2(p[1]-SH.yc(p[0]),p[2])+math.pi/2)%(2*math.pi)-math.pi/2)]); S0T=tree(S0); cn=smooth(S0.reshape(-1,3),.03).reshape(-1,3,3)
def lifted(u): # from the flat picture to the surface, and a little out from the flat faces of the source to the round shape that they stand for
    x,a=float(u[0]),u[1]/SH.R; o=np.array([x,float(SH.yc(x)),0]); d=np.array([0,math.sin(a),math.cos(a)]); r=S0T.ray_cast(tuple(map(float,o)),tuple(map(float,d)),3)
    if r[0] is None: r=S0T.find_nearest(tuple(map(float,o+d*.8)))
    p=np.array(r[0]); t=S0[r[2]]; e,f_,g=t[1]-t[0],t[2]-t[0],p-t[0]; A_=np.array([[e@e,e@f_],[e@f_,f_@f_]]); v,w=np.linalg.solve(A_,[e@g,f_@g]); b=np.array([1-v-w,v,w]); return p+.8*sum(b[i]*(-((p-t[i])@cn[r[2]][i])*cn[r[2]][i]) for i in range(3))
def from_top(x,z): r=S0T.ray_cast((x,3.,float(z)),(0,-1,0),4); return flat(np.array(r[0]))
def from_side(x,y,s=1): r=S0T.ray_cast((x,float(y),3.*s),(0,0,-s),4); return flat(np.array(r[0]))
def rounded(P,r): # corners become arcs; r: one radius for each corner, 0 leaves it
    P=np.array(P); R=[]; n=len(P)
    for i in range(n):
        a,b,c=P[i-1],P[i],P[(i+1)%n]; u,v=a-b,c-b; lu,lv=np.linalg.norm(u),np.linalg.norm(v); u,v=u/lu,v/lv; h=math.acos(np.clip(u@v,-1,1))/2
        if r[i]==0: R.append(b); continue
        l=min(r[i]/math.tan(h),.48*lu,.48*lv); k=max(2,int(round((math.pi-2*h)/math.radians(24 if r[i]<.08 else 13)))); p,q=b+u*l,b+v*l
        for j in range(k+1): t=j/k; R.append((1-t)**2*p+2*t*(1-t)*b*(1)+t*t*q)
    return np.array(R)
def grown(P,d): # an outline a little wider all round
    a,b=P-np.roll(P,1,0),np.roll(P,-1,0)-P; n=[np.stack([v[:,1],-v[:,0]],1)/np.linalg.norm(v,axis=1)[:,None] for v in(a,b)]; m=n[0]+n[1]; m/=np.linalg.norm(m,axis=1)[:,None]; area=(P[:,0]*np.roll(P[:,1],-1)-np.roll(P[:,0],-1)*P[:,1]).sum(); return P+m*d*np.sign(area)/np.maximum(.6,(m*n[0]).sum(1))[:,None]
wa,wb=.0385,.015 # half the way from pane to pane at the middle post, and how far the frame reaches over the edge of the glass
shield=[(from_top(x,z),r) for x,z,r in((-2.669,wa,.04),(-2.372,wa,0),(-2.079,wa,.035),(-2.055,.15,0),(-2.012,.27,0),(-1.960,.365,0),(-1.914,.447,.035),(-2.18,.535,0),(-2.438,.622,.045),(-2.555,.455,0),(-2.622,.29,0),(-2.655,.15,0))]
side_r=[(from_top(-2.392,.690),.03),(from_top(-2.15,.597),0),(from_top(-1.892,.513),.05),(from_side(-1.76,1.268),.4),(from_side(-1.640,1.232),.12),(from_side(-1.582,1.10),.6),(from_side(-1.596,.965),.6),(from_side(-1.675,.862),.09),(from_side(-1.90,.846),0),(from_side(-2.145,.846),.05),(from_side(-2.30,.885),0)]
tri_l=[(from_top(-2.402,.694),.012),(from_side(-2.226,1.050),.012),(from_side(-2.150,.848),.012),(from_side(-2.285,.846),.03)]
side_l=[(from_side(-2.168,1.108),.03),(from_top(-2.04,.560),0),*side_r[2:9],(from_side(-2.074,.846),.03)]
other=lambda L:[(np.array([p[0],math.pi*SH.R-p[1]]),r) for p,r in L][::-1]
GL=[rounded(*zip(*L)) for L in(shield,other(shield),other(side_r),tri_l,side_l)]; SE=[grown(P,wb) for P in GL]
np.savez(H+'xml/pc12_panes.npz',**{'p%d'%i:P for i,P in enumerate(GL)})
Q=[flat(p) for p in BND]; nb=len(Q); ED=[(i,(i+1)%nb) for i in range(nb)]; mid_=[i for i in range(nb) if abs(BND[i][2])<1e-4]; a,b=min(mid_,key=lambda i:BND[i][0]),max(mid_,key=lambda i:BND[i][0]); last=a
for x in np.linspace(Q[a][0],Q[b][0],9)[1:-1]: Q.append(np.array([x,math.pi/2*SH.R])); ED.append((last,len(Q)-1)); last=len(Q)-1
ED.append((last,b))
for P in GL+SE: n=len(P); k=len(Q); Q+=list(P); ED+=[(k+i,k+(i+1)%n) for i in range(n)]
def within(P,p): x,y=p; a,b=P,np.roll(P,-1,0); c=(a[:,1]>y)!=(b[:,1]>y); return (np.sum(c&(x<(b[:,0]-a[:,0])*(y-a[:,1])/np.where(c,b[:,1]-a[:,1],1)+a[:,0]))%2)==1
qt=cKDTree(np.array(Q)); BF=np.array(Q[:nb])
for x in np.arange(-2.93,-1.44,.125):
    for a in np.arange(.02,math.pi*SH.R,.135):
        p=np.array([x,a]); (within(BF,p) and qt.query(p)[0]>.055) and Q.append(p)
V2,_,F2,ov,_,_=delaunay_2d_cdt([Vector(map(float,p)) for p in Q],ED,[],0,1e-6); V3=[BND[o[0]] if o and o[0]<nb else lifted(v) for v,o in zip(V2,ov)]; V3=np.array(V3); print('cockpit laid out anew:',len(Q),'points',len(F2),'faces')
CAN,GLA,SEA=[],[],[]
for f3 in F2:
    c=np.mean([V2[i] for i in f3],0)
    if not within(BF,c): continue
    t=V3[list(f3)]; m=np.cross(t[1]-t[0],t[2]-t[0])
    if np.linalg.norm(m)<1e-9: continue
    if m@(t.mean(0)-[t[:,0].mean(),SH.yc(t[:,0].mean()),0])<0: t=t[::-1]
    (GLA if any(within(P,c) for P in GL) else SEA if any(within(P,c) for P in SE) else CAN).append(t)
CAN,GLA,SEA=(np.array(q) for q in(CAN,GLA,SEA)); print('  body',len(CAN),'glass',len(GLA),'seal',len(SEA)); [ob('screenw',50,'pc12w.png').add(t,SH.glass(t)) for t in np.concatenate([GLA,SEA])]; skin('canopy',CAN,'body')
main=main[~part]; duct=duct[~part]
q=main.mean(1); plate_=(abs(q[:,2])<.222)&(q[:,1]<.272)&(q[:,0]>-4.90)&(q[:,0]<-4.70); a_=abs(q[:,2]); plate_|=(a_<.222)&(q[:,1]<.295)&(q[:,0]>-4.90)&(q[:,0]<-4.78)|(a_>.2)&(a_<.285)&(q[:,1]>.2)&(q[:,1]<.262)&(q[:,0]>-4.78)&(q[:,0]<-4.70)&(duct|(np.ptp(main[:,:,0],1)>.05)&(np.ptp(main[:,:,1],1)<.02)); n=np.cross(main[:,1]-main[:,0],main[:,2]-main[:,0]); n/=np.linalg.norm(n,axis=1)[:,None]+1e-12; plate_|=(a_>.2)&(a_<.28)&(q[:,1]>.215)&(q[:,1]<.262)&(q[:,0]>-4.84)&(q[:,0]<-4.74)&(n[:,1]<-.4)&(n[:,2]*np.sign(q[:,2])<.1); plate_|=(a_<.30)&(q[:,1]>.08)&(q[:,1]<.31)&(q[:,0]>-4.86)&(q[:,0]<-4.45)&((n[:,2]*np.sign(q[:,2])<-.1)|(abs(n[:,0])>.95)&(a_<.24)); print('plate over the inlet: faces away',plate_.sum(),'and of the duct',duct.sum()); 
def paned(T): # the cabin windows with a little skin round them become pieces of their own
    T=np.asarray(T,float); F=lambda c,s:(lambda p:np.where(p[...,2]*s>.4,np.maximum(abs(p[...,0]-c)-SH.PHW,abs(p[...,1]-SH.PCY)-SH.PHH),9.)); G=[]
    for c,s in SH.PANES:
        f=F(c,s); T=along(finer(T,lambda a,b:(np.min([f(a+(b-a)*t) for t in np.linspace(0,1,7)],0)<.02)&(np.linalg.norm(a-b,axis=1)>.24)),f); G.append(f)
    c_=T.mean(1); w=np.stack([g(c_) for g in G],1); k=np.where(w.min(1)<0,w.argmin(1),-1); R=[]
    for i in range(len(G)):
        if not (k==i).any(): continue
        L=loops(T[k==i]); R.append((np.array(strips(L[0][0],SH.PANES[i][1])) if len(L)==1 and L[0][1] else T[k==i],i)) # inside, level strips are enough
    return T[k<0],R
SKIN_,PN_=paned(main[~duct&~plate_]); [[ob('pane',50,'pc12w.png').add(t,SH.pane(t,i)) for t in T] for T,i in PN_]; PNL=list(PN_); print('window patches',[(i,len(T)) for T,i in PN_]); skin('skin',SKIN_,'skin') # the opening of the inlet begins right under the spinner
CHK=[]; CHEEK=[(-4.701,.307,.292),(-4.701,.337,.278),(-4.701,.394,.276),(-4.733,.359,.261),(-4.746,.336,.251),(-4.770,.299,.231)]; INM=(-4.742,.312,.246) # beside the spinner, where the source's thick lip ran up the cowl: skin now
near=lambda p:min((key(q) for q in main.reshape(-1,3)[np.linalg.norm(main.reshape(-1,3)-p,axis=1)<.004]),key=lambda q:np.linalg.norm(np.array(q)-p),default=p)
for s_ in(1,-1):
    c=[np.array(near(np.array([a,b,s_*w]))) for a,b,w in CHEEK]; m=np.array([INM[0],INM[1],s_*INM[2]]); T=np.array([[m,a,b] for a,b in zip(c,c[1:])]); n=normals(T); T=np.array([t if k[2]*s_-k[0]>0 else t[::-1] for t,k in zip(T,n)]); skin('skin',T,'skin'); CHK.append(T)
for T,s_ in zip(FLAPS,(1,-1)): T=halve(T,2,.97*s_); skin('skin',T[abs(T.mean(1)[:,2])>.97],'wing') # what is closer to the middle is made new below
for T in TIPS: skin('wingtip',T,'wing',35)
skin('radarpod',NEWTIP,'wing',60)
for T in STR: skin('strake',T,'strake')
ob('inside',30).quad([(7.115,.855,-.05),(7.115,.855,.05),(6.945,1.165,.05),(6.945,1.165,-.05)],'edge',(1,.3,0)) # behind the gap in front of the rudder
# ---- wings and tail
for a,b in(('L',1),('R',-1)):
    T=slim(np.array(tris('aileron.'+a),float).copy()); k=abs(T[:,:,2])<5.7025; print('inner end of the aileron',len({key(p) for p in T[k]}),'corners'); T[k,2]-=np.sign(T[k,2])*.018; k=abs(T[:,:,2])>7.45; T[k,2]+=np.sign(T[k,2])*.016; a_=abs(T[:,:,2])-5.8; up=T[:,:,1]>.374+.12*a_; e=np.where(up,.6347-.0855*a_,.6025-.0698*a_); T[:,:,1]+=np.where(up,-1,1)*.007*np.clip((e-T[:,:,0])/.02,0,1); skin('aileron'+a,T,'wing') # its inner end goes into the wing: one could look through the slot there. The slot at its outer end is a thin line on photos, .012 m
skin('rudder',halve(tris('rudder'),2,0.),'fin'); skin('rudder',halve(tris('rudder.trim'),2,0.),'fin'); skin('hstab',halve(tris('hstab'),2,0.),'tail'); EL_=np.array(halve(tris('elevator'),2,0.),float); q=EL_.reshape(-1,3); k=abs(q[:,2])<2.1; HG=np.array([np.percentile(q[k,0],2)+.035,q[k,1][q[k,0]<np.percentile(q[k,0],10)].mean()]); t=math.radians(5.); d=q[:,:2]-HG; q[:,0],q[:,1]=HG[0]+d[:,0]*math.cos(t)+d[:,1]*math.sin(t),HG[1]-d[:,0]*math.sin(t)+d[:,1]*math.cos(t); print('elevator: turned about',HG.round(3)); skin('elevator',EL_,'tail') # it hangs down by 5 degrees when nobody holds the wheel, as on every photo of a parked one
skin('bullet',halve(tris('Circle.027'),2,0.),'fin',40); plain('taillamp',tris('Circle.028'),'lens')

# ---- the covers of the flap arms: each is two closed halves that meet at the hinge. The front half stays on the wing, the back half goes with the flap (the game does that by their places, see wings.json), and between them are two bare arms that hide in the back half while the flap is in
COV=[(1.01,.286,.235),(3.10,.118,.255),(4.93,.25,.185)] # across, tip of the front half, how deep it hangs at the hinge
def cover(name,k,sg,st,ends,cr=36): # st: (along, half width, depth below the skin, middle offset outwards, how much farther back its keel is, how round it is). Nine corners in each section, from one upper edge round the keel to the other one: flat sides that meet in an edge
    zc=COV[k][0]; R=[]
    for x,w,d,o,*more in st:
        sl,ro=(more+[0,0])[:2]
        y=skinat((min(x,XT[k]-.012),0,sg*(zc+o)),False); y=y+min(.014,.35*max(0,(skinat((min(x,XT[k]-.012),0,sg*(zc+o)),True)-y))); R.append([np.array([x-sl*b,y+b*d,sg*(zc+o)+a*w]) for a,b in((p*(1-ro)+u*ro,q*(1-ro)+v*ro) for (p,q),(u,v) in zip(((-1,0),(-.985,-.10),(-.60,-.52),(-.11,-.965),(0,-1),(.11,-.965),(.60,-.52),(.985,-.10),(1,0)),((-1,0),(-.99,-.50),(-.80,-.80),(-.36,-.965),(0,-1),(.36,-.965),(.80,-.80),(.99,-.50),(1,0))))])
    g=[]
    for a,b in zip(R,R[1:]):
        for i in range(len(a)-1):
            for t in((a[i],b[i+1],a[i+1]),(a[i],b[i],b[i+1])): t=np.array(t); np.linalg.norm(np.cross(t[1]-t[0],t[2]-t[0]))>1e-9 and g.append(t)
        if min(p[0] for p in a)>XT[k]-.06 or min(p[0] for p in b)>XT[k]-.02: # behind the edge of the flap the cover has a top of its own
            for t in((a[0],a[-1],b[-1]),(a[0],b[-1],b[0])): t=np.array(t); m=np.cross(t[1]-t[0],t[2]-t[0]); np.linalg.norm(m)>1e-9 and g.append(t if m[1]>0 else t[::-1])
    for t in g: skin(name,np.array([t]),('cover',k),cr)
    for r,way,m in((R[0],-1,ends[0]),(R[-1],1,ends[1])):
        if m:
            for i in range(1,len(r)-1): ob(name+('' if m=='white' else 'dark'),cr).tri(r[0],r[i],r[i+1],m,(way,0,0))
    return R
XT=[1.551-.1135*(z-1.01) for z,_,_ in COV] # the back edge of the flap at each cover
for a,s in(('L',1),('R',-1)):
    for k,(zc,tip,deep) in enumerate(COV):
        xh=float(XL(zc))+.052; L=xh-tip; end=XT[k]+.085; E_=end-xh-.008; f_=deep/.255
        if k<2: fr=[(tip+L*t,.0825*w,deep*d,0,.085*t**3) for t,w,d in((0,.04,.0),(.15,.27,.17),(.35,.53,.40),(.56,.75,.63),(.78,.91,.84),(1,1,1))]
        else: fr=[(tip+L*t,.0825*w,deep*d,0,.085*t**3,1-t) for t,w,d in((0,.86,.74),(.10,.90,.80),(.40,.97,.92),(.75,1,.985),(1,1,1))]
        cover('fairing'+a,k,s,fr,(None if k<2 else 'white','hole'))
        cover('flapcover'+a,k,s,[(xh+.008+E_*t,.0825*w,deep-f_*u,0,.085*max(0,1-t/.45)**1.5) for t,w,u in((0,1,0),(.20,1,-.008),(.42,.98,-.012),(.60,.91,.002),(.75,.77,.034),(.88,.54,.088),(.96,.30,.142),(1,.10,.190))],('hole','white'))
        g=ob('arms'+a,30); y=skinat((xh,0,s*zc),False)
        # one stout arm, a black hook beside it and the thin rod that turns the flap
        A_=np.array([xh-.05,y-.105*f_]); B_a=np.array([xh+.225,y-.050*f_]); d=(B_a-A_)/np.linalg.norm(B_a-A_); u=np.array([-d[1],d[0]]); PRF=[A_-u*.036,A_+u*.036,A_+d*.16+u*.030,B_a+u*.016,B_a+d*.018,B_a-u*.016,A_+d*.13-u*.034]
        for w in(-.019,.019): [g.tri(*(np.array([*p,s*zc+w]) for p in(PRF[0],PRF[i],PRF[i+1])),'edge',(0,0,w)) for i in range(1,6)]
        for i in range(7): a_,b_=PRF[i],PRF[(i+1)%7]; m=(a_+b_)/2-(A_+B_a)/2; g.quad([[*a_,s*zc-.019],[*a_,s*zc+.019],[*b_,s*zc+.019],[*b_,s*zc-.019]],'edge',(m[0],m[1],0))
        HK=[(xh-.03,y-.012),(xh+.035,y-.004),(xh+.082,y-.020),(xh+.105,y-.055),(xh+.098,y-.092)]
        side_=np.array([[-(b[1]-a[1]),b[0]-a[0]] for a,b in zip(HK,HK[1:])]); side_/=np.linalg.norm(side_,axis=1)[:,None]; side_=np.vstack([side_[:1],(side_[1:]+side_[:-1])/2,side_[-1:]]) # its pieces share their corners: the game would take a loose one behind the hinge along with the flap
        for (a0,a1),(b0,b1),ea,e in zip(HK,HK[1:],side_,side_[1:]): p=[(a0-ea[0]*.011,a1-ea[1]*.011),(a0+ea[0]*.011,a1+ea[1]*.011),(b0+e[0]*.011,b1+e[1]*.011),(b0-e[0]*.011,b1-e[1]*.011)]; [g.quad([[*c,s*zc+s*(.047+w)] for c in p],'seal',(0,0,s*w)) for w in(-.007,.007)]; [g.quad([[*p[i],s*zc+s*.040],[*p[i],s*zc+s*.054],[*p[j],s*zc+s*.054],[*p[j],s*zc+s*.040]],'seal',(e[0]*sg_,e[1]*sg_,0)) for i,j,sg_ in((0,3,-1),(1,2,1))]
        g.rod((xh-.04,y-.150*f_,s*zc-s*.034),(xh+.20,y-.070*f_,s*zc-s*.034),.0085,'metal',5)
        if k==2: # the outer one is cut off in front and has a round lamp there. Beside it, towards the tip, a thin pointed cover goes on ahead
            cover('fairing'+a,k,s,[(tp+(.40-tp)*t,.034*w,.075*d,.050) for tp in(float(ahead(1.67)),) for t,w,d in((0,.08,.05),(.30,.55,.45),(.62,.90,.85),(1,1,1))],(None,None))
            c=np.array([tip-.003,y-deep*.74*.52,s*(zc-.006)]); LAMPW=c
            for r0,r1,m,dx in((0,.050,'lens',.001),(.050,.061,'hole',0)):
                for i in range(18):
                    t0,t1=2*math.pi*i/18,2*math.pi*(i+1)/18; e=lambda r,t:c+np.array([-dx,r*math.cos(t),r*math.sin(t)]); q=[e(r0,t0),e(r1,t0),e(r1,t1),e(r0,t1)]; ob('lampcover'+a,20).tri(q[1],q[2],q[0],m,(-1,0,0)); r0 and ob('lampcover'+a,20).tri(q[2],q[3],q[0],m,(-1,0,0))
# the inner end of each flap goes on under the body up to 44 centimetres from the middle, with its rear corner cut off. In the source it is a single sheet there; here it is a closed end as thick as the flap that the game cuts out beside it, that the game moves with it
LOW=tree(main[normals(main)[:,1]<-.05]); lowskin=lambda x,z:(lambda r:-.2 if r[0] is None else r[0][1])(LOW.ray_cast((float(x),-3.,float(z)),(0,1,0),5))
THICK=lambda x:np.interp(x,[.93,.957,1.005,1.155,1.243,1.375,1.45,1.5,1.55],[.014,.032,.046,.056,.058,.047,.032,.024,.008])
for a,s,F in(('L',1,FLAPS[0]),('R',-1,FLAPS[1])):
    D_=tree(F[normals(F)[:,1]<-.05]); at_=lambda x,z:(lambda r:None if r[0] is None else r[0][1])(D_.ray_cast((float(x),-3.,s*float(z)),(0,1,0),9)); R=[]
    for z,small in((.972,0),(.87,0),(.76,0),(.66,0),(.558,0),(.50,0),(.455,0),(.4465,0),(.441,.003)):
        zz=max(z,.4465); xs=[x for x in np.arange(.90,1.60,.002) if at_(x,zz) is not None]; x0,x1=xs[0]+small,xs[-1]-small; lo_=[np.array([x,at_(x,zz),s*z]) for x in np.linspace(x0,x1,8)]; up_=[p+[0,float(THICK(p[0]+(1.55-x1)*(p[0]-x0)/(x1-x0)))-small,0] for p in lo_]; R.append(lo_+up_[::-1])
    g=[]
    for p,q in zip(R,R[1:]):
        for i in range(len(p)): j=(i+1)%len(p); g+=[[p[i],p[j],q[j]],[p[i],q[j],q[i]]]
    for r in(R[0],R[-1]):
        for i in range(7): g+=[[r[i],r[i+1],r[14-i]],[r[i],r[14-i],r[15-i]]]
    T=np.array(g); T=T[np.linalg.norm(np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]),axis=1)>1e-9]; skin('flapend'+a,outward(T),'wing',42)
# ---- polished metal: it is painted as what it would mirror (sky above, ground below), so it has places of its own in the second picture
def shiny(name,q,U,ref,cr=60): # four corners with their places, seen from the side of `ref`
    q=[np.asarray(x,float) for x in q]; U=SH.metal(U); g=ob(name,cr,'pc12w.png')
    for a,b,c in((0,1,2),(0,2,3)):
        n=np.cross(q[b]-q[a],q[c]-q[a])
        if np.linalg.norm(n)<1e-10: continue
        o=(a,b,c) if n@np.asarray(ref,float)>=0 else (a,c,b); g.add([q[k] for k in o],[U[k] for k in o])
unwarp=lambda x:float(SH.unwarp(x))
RING=lambda y:-4.855-.041*(y-.449) # the front of the cowl leans a little: where it is at some height
# ---- the lip of the inlet: a thin round edge of polished metal, from one side of the spinner under it to the other
ARC=[(-4.701,.005,.0),(-4.701,.013,.078),(-4.701,.036,.153),(-4.701,.073,.222),(-4.701,.124,.283),(-4.701,.185,.321),(-4.701,.236,.327),(-4.701,.274,.317),(-4.701,.307,.2925),(-4.701,.322,.2845),(-4.701,.338,.2785)]
LIP=np.array([(a,b,-w) for a,b,w in ARC[:0:-1]]+ARC); l_=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(LIP,axis=0),axis=1)**.7)]); nl=41; LIP=np.stack([PchipInterpolator(l_,LIP[:,0])(np.linspace(0,l_[-1],nl)),*(CubicSpline(l_,LIP[:,i])(np.linspace(0,l_[-1],nl)) for i in(1,2))],1); t_=np.gradient(LIP,axis=0)[:,1:]; t_/=np.linalg.norm(t_,axis=1)[:,None]; IN=np.stack([0*t_[:,0],t_[:,1],-t_[:,0]],1) # inwards, across the edge
u_=abs(np.arange(nl)-(nl-1)/2)/((nl-1)/2); fw=np.interp(u_,[0,.86,.94,1],[1,1,.70,.06]); wd=np.interp(u_,[0,.80,.92,1],[1,1,.62,.05]); SEC=[(-.038,.004),(-.036,-.0035),(.002,-.0025),(.021,.006),(.0305,.023),(.022,.041),(-.002,.051),(-.050,.053)] # how far ahead of the edge of the skin and how far inwards: a band as wide as a hand that begins on the cowl, rolls round the edge and goes into the opening
onskin=tree(main[~duct]); LR=[]
for f,d in SEC:
    q=LIP+np.stack([-f*(fw if f>0 else .25+.75*fw),0*fw,0*fw],1)+IN*(d*(wd if d>0 else 1+0*wd))[:,None]
    if d<0 and f<0: q=np.array([(lambda r:np.array(r[0])+np.array(r[1])*(.0025 if r[1].dot(Vector((0,p[1]-.2,p[2])))>0 else -.0025))(onskin.find_nearest(tuple(map(float,p)))) for p in q])
    LR.append(q)
along_=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(LIP,axis=0),axis=1))]); across=np.concatenate([[0],np.cumsum([math.dist(a,b) for a,b in zip(SEC,SEC[1:])])])
for k in range(len(SEC)-1):
    for i in range(nl-1): q=[LR[k][i],LR[k][i+1],LR[k+1][i+1],LR[k+1][i]]; c=(LIP[i]+LIP[i+1])/2+(IN[i]+IN[i+1])/2*.026*(wd[i]+wd[i+1])/2+[.020,0,0]; shiny('inletlip',q,[(SH.MLIP[0]+along_[i+(a in(1,2))],SH.MLIP[1]+across[k+(a>1)]*2.4) for a in range(4)],sum(q)/4-c)
# behind it: a dark channel, open upwards to the round back of the spinner
g=ob('duct',40); W1=np.stack([np.full(nl,-4.60),LR[-1][:,1]+.012,LR[-1][:,2]*.97],1); W2=np.stack([np.full(nl,-4.44),LR[-1][:,1]*.86+.045,LR[-1][:,2]*.88],1); RB=.2465
for a,b in((LR[-1],W1),(W1,W2)):
    for i in range(nl-1): q=[a[i],a[i+1],b[i+1],b[i]]; g.quad(q,'dark',IN[i]+IN[i+1])
g.quad([(-4.44,.055,-.29),(-4.44,.055,.29),(-4.44,.34,.29),(-4.44,.34,-.29)],'hole',(-1,0,0))
for i in range(32): # the drum behind the spinner; its lower side is the ceiling of the channel
    t0,t1=2*math.pi*i/32,2*math.pi*(i+1)/32; P=lambda x,t:np.array([x,.449+RB*math.sin(t),RB*math.cos(t)]); low_=math.sin((t0+t1)/2)<-.42; o_=P(0,(t0+t1)/2)-[0,.449,0]; low_ and g.quad([P(-4.64,t0),P(-4.64,t1),P(-4.44,t1),P(-4.44,t0)],'dark',o_); x1=-4.64 if low_ else -4.79; g.quad([P(-4.875,t0),P(-4.875,t1),P(x1,t1),P(x1,t0)],'white' if low_ else 'dark',o_); low_ or [g.quad([P(RING(.449+RB*math.sin(t0))+.006,t0),P(RING(.449+RB*math.sin(t1))+.006,t1),*(np.array([RING(.449+RB*math.sin(t))+.006,.449+.258*math.sin(t),.258*math.cos(t)]) for t in(t1,t0))],'dark',(-1,0,0))]
UP_=[(-4.875,.312,.200),(-4.848,.308,.210),(-4.8095,.3036,.2206),(-4.7705,.2992,.2309),INM,(-4.716,.314,.267),(-4.690,.305,.286),(-4.645,.292,.278),(-4.60,.285,.275),(-4.44,.26,.26)] # the lower edge of the cowl beside the drum: the skin rolls over it onto the drum
for s_ in(1,-1):
    for a,b in zip(UP_,UP_[1:]): dr=lambda x:np.array([x,.449-RB*math.sin(.72),s_*RB*math.cos(.72)]); g.quad([np.array(a)*[1,1,s_],np.array(b)*[1,1,s_],dr(b[0]),dr(a[0])],'white' if b[0]<-4.62 else 'dark',(-.2,-1,0))
# ---- the exhausts: two bent oval pipes of bronze-coloured metal with a collar where they leave the cowl, cut slantwise at the end. Outer and inner wall in the plan, on the finished aircraft (measured on the maker's plan and on photos from the front and the side)
PO=[(-4.475,.22),(-4.515,.38),(-4.448,.553),(-4.36,.625),(-4.24,.70)]; PI=[(-4.297,.255),(-4.315,.34),(-4.262,.407),(-4.17,.47),(-3.983,.606)]
fo,fi_=CubicSpline(range(5),PO),CubicSpline(range(5),PI); HH=lambda t:np.interp(t,[0,1,2,3,4],[.080,.080,.078,.0765,.0755]); NE=16
def spot(t,a,s,k=1.,less=0.): # one place on the pipe: how far along it, and which of its corners. Oval at the cowl, nearly a rectangle with round corners at the end
    o,i=fo(t),fi_(t); c,e=(o+i)/2,(o-i)/2; w=np.linalg.norm(e); e=e/w; w=w*k-less; h=HH(t)*k-less; th=2*math.pi*a/NE; u,v=(np.sign(f)*abs(f)**np.interp(t,[1,4],[.90,.66]) if abs(f)>1e-9 else 0. for f in(math.cos(th),math.sin(th))); return np.array([unwarp(c[0]+e[0]*w*u),.455+h*v,s*(c[1]+e[1]*w*u)])
oval=lambda t,s,k=1.,less=0.:np.array([spot(t(a) if callable(t) else t,a,s,k,less) for a in range(NE)])
CUT_=lambda a:4.00+.10*np.clip(-math.cos(2*math.pi*a/NE)*1.42,-.6,1)-.16*max(0,1-(math.sin(2*math.pi*a/NE)/.72)**2)*(math.cos(2*math.pi*a/NE)<0) # the wall next to the body goes on a little farther than the outer one, and its edge is cut in a hollow curve between two pointed corners
for s_ in(1,-1):
    st=[(.55,.95),(.92,1.),(1.30,1.),(1.75,1.),(2.30,1.),(2.90,1.),(3.45,1.)]; R=[oval(t,s_,k) for t,k in st]+[oval(CUT_,s_)]; g=ob('exhaustin',40); u0=SH.MPIPE[s_>0]; L=[np.zeros(NE)]
    for a,b in zip(R,R[1:]): L.append(L[-1]+np.linalg.norm(b-a,axis=1)*(1 if len(L)>7 else 0)+(np.linalg.norm(b.mean(0)-a.mean(0)) if len(L)<=7 else 0))
    for r in range(len(R)-1):
        c=(R[r].mean(0)+R[r+1].mean(0))/2
        for k in range(NE): j=(k+1)%NE; q=[R[r][k],R[r][j],R[r+1][j],R[r+1][k]]; shiny('exhaust',q,[(u0+(k+d)/NE*.66,.06+L[r+e][(k+d)%NE]) for d,e in((0,0),(1,0),(1,1),(0,1))],sum(q)/4-c)
    E0,E1_,E3_,E2_=R[-1],oval(CUT_,s_,1.,.005),oval(3.45,s_,1.,.008),oval(2.9,s_,1.,.012); aim=fo(4.)+fi_(4.)-fo(3.5)-fi_(3.5); aim=np.array([aim[0],0,s_*aim[1]])
    for k in range(NE): j=(k+1)%NE; shiny('exhaust',[E0[k],E0[j],E1_[j],E1_[k]],[(u0+(k+d)/NE*.66,.06+L[-1][(k+d)%NE]+e*.006) for d,e in((0,0),(1,0),(1,1),(0,1))],aim); [g.quad([a_[k],a_[j],b_[j],b_[k]],'hole',(a_.mean(0)+b_.mean(0))/2-(a_[k]+a_[j]+b_[j]+b_[k])/4) for a_,b_ in((E1_,E3_),(E3_,E2_))]; g.tri(E2_[k],E2_[j],E2_.mean(0),'hole',aim)
for h,s_ in zip(HOLES,(1,-1)): # the hole: a black wall that goes in, and a black bottom round the pipe
    c=h.mean(0); d_=[(h-c)*[k,k,1]+c-np.array([0,0,s_*e]) for k,e in((1.,0.),(.97,.012),(.90,.085))]; d_[2][:,2]=c[2]-s_*.10; g=ob('exhausthole',30)
    for a,b in zip(d_,d_[1:]): [g.quad([a[i],a[(i+1)%22],b[(i+1)%22],b[i]],'hole',c-(a[i]+b[i])/2) for i in range(22)]
    [g.tri(d_[2][i],d_[2][(i+1)%22],c-[0,0,s_*.10],'hole',(0,0,s_)) for i in range(22)]
# ---- the round middle of the propeller, without the cut-outs of the four-bladed one; the blades are drawn by the game (engines.json)
def turned(g,cen,prof,N,mats,ax=0,ref=None): # turned on a lathe: prof = (along, radius), mats = one colour for each ring
    cen=np.asarray(cen,float); o=[1,2] if ax==0 else [0,1]; R=[]
    for a,r in prof:
        q=np.zeros((N,3)); t=np.linspace(0,2*math.pi,N,endpoint=False); q[:,ax]=a; q[:,o[0]]=r*np.cos(t); q[:,o[1]]=r*np.sin(t); R.append(cen+q)
    for k in range(len(prof)-1):
        da,dr=prof[k+1][0]-prof[k][0],prof[k+1][1]-prof[k][1]
        for i in range(N):
            j=(i+1)%N; q=[R[k][i],R[k][j],R[k+1][j],R[k+1][i]]; m=sum(q)/4-cen; ref=np.zeros(3); rad=m.copy(); rad[ax]=0; rad/=np.linalg.norm(rad)+1e-12; ref=rad*da; ref[ax]=-dr; g.quad(q,mats[k] if isinstance(mats,(list,tuple)) else mats,ref)
FIT=[(0,0),(.006,.012),(.030,.036),(.065,.066),(.110,.097),(.165,.130),(.232,.164),(.310,.190),(.400,.212),(.480,.227),(.560,.240),(.620,.249),(.645,.250)] # the source's was a round bullet with holes for four blades; that of the five-bladed one is pointed (measured on photos from the side)
DOWN_=math.radians(2.); down=lambda p:(lambda d:np.array([-4.80+d[0]*math.cos(DOWN_)-d[1]*math.sin(DOWN_),.4452+d[0]*math.sin(DOWN_)+d[1]*math.cos(DOWN_),p[2]]))(np.asarray(p,float)-[-4.80,.4452,0]) # the line that the propeller turns about points down in front by 2 degrees (the maker's side view); it goes through the front of the cowl here
lean=lambda p:down(p-np.array([.006*(p[1]-.4452)*np.clip((p[0]+5.17)/.30,0,1),0,0])) # its back edge follows the front of the cowl, so that the gap between them is thin and even
FA=[0,.012,.040,.085,.150,.235,.335,.445,.560,.6445]; SP=[]; NS=32
for a in FA: r=float(np.interp(a,*zip(*FIT))); SP.append([lean(np.array([-5.512+a,.4452+r*math.sin(2*math.pi*k/NS),r*math.cos(2*math.pi*k/NS)])) for k in range(NS)])
arc_=np.concatenate([[0],np.cumsum([math.dist((a,np.interp(a,*zip(*FIT))),(b,np.interp(b,*zip(*FIT)))) for a,b in zip(FA,FA[1:])])])
for r in range(len(FA)-1):
    for k in range(NS): j=(k+1)%NS; q=[SP[r][k],SP[r][j],SP[r+1][j],SP[r+1][k]]; shiny('spinner',q,[(SH.MSPIN[0]+arc_[a]*math.cos(2*math.pi*b/NS),SH.MSPIN[1]+arc_[a]*math.sin(2*math.pi*b/NS)) for a,b in((r,k),(r,k+1),(r+1,k+1),(r+1,k))],sum(q)/4-[-4.9,.4452,0])
for k in range(NS): ob('spinnerback',30).tri(SP[-1][k],SP[-1][(k+1)%NS],down((-4.868,.4452,0)),'hole',(1,0,0))

# ---- the black cap of the weather radar's pod
CAP=[(0,.0),(.012,.040),(.045,.077),(.10,.110),(.18,.136),(.28,.150),(.36,.1565),(.450,.1585),(.4515,.150)]
nr=24; ang=np.linspace(0,2*math.pi,nr,endpoint=False); R=[np.stack([np.full(nr,X0P+a),PY+r*np.sin(ang),PZ-r*np.cos(ang)],1) for a,r in CAP] # corner 0 looks outward, to the tip
arc_=np.concatenate([[0],np.cumsum([math.dist(a,b) for a,b in zip(CAP,CAP[1:])])])
for k,(a,b) in enumerate(zip(R,R[1:])):
    for i in range(nr): j=(i+1)%nr; shiny('radarcap',[a[i],a[j],b[j],b[i]],[(SH.MCAP[0]+arc_[k+m]*math.cos(2*math.pi*c/nr),SH.MCAP[1]+arc_[k+m]*math.sin(2*math.pi*c/nr)) for m,c in((0,i),(0,i+1),(1,i+1),(1,i))],(a[i]+a[j]+b[i]+b[j])/4-[a[0][0]+.05,PY,PZ])
# ---- aerials, probes, lamps on the legs
nrm=lambda p:np.stack([0*p[:,0],p[:,1]-SH.yc(p[:,0]),p[:,2]],1)/np.linalg.norm(np.stack([p[:,1]-SH.yc(p[:,0]),p[:,2]],1),axis=1)[:,None] # away from the middle line of the body
SK=np.concatenate([main,CAN,GLA,SEA]); SA,SB,SC_=SK[:,0],SK[:,1],SK[:,2]
def hit(o,d): # where a ray from outside meets the skin
    o,d=np.asarray(o,float),np.asarray(d,float); d=d/np.linalg.norm(d); e,f=SB-SA,SC_-SA; q=np.cross(d,f); t=(e*q).sum(1); ok=abs(t)>1e-12; s=o-SA; T=np.where(ok,t,1); u=np.where(ok,(s*q).sum(1)/T,-1); w=np.cross(s,e); v=np.where(ok,(w@d)/T,-1); l=np.where(ok,(f*w).sum(1)/T,-1); h=(u>=-1e-6)&(v>=-1e-6)&(u+v<=1+1e-6)&(l>1e-4); assert h.any(),('no skin',o,d); return o+d*l[h].min()
top=lambda x,z=0.:hit((x,5,z),(0,-1,0)); low=lambda x,z=0.:hit((x,-3,z),(0,1,0))
def fin_(name,base,tip,t0,t1,side,m='white',cr=20): # a thin blade: base and tip are (front point, back point), side = direction of its thickness
    g=ob(name,cr); side=np.asarray(side,float); sec=lambda p,q,t:[p,(p*.65+q*.35)+side*t/2,q,(p*.65+q*.35)-side*t/2]; A_=sec(*(np.asarray(x,float) for x in base),t0); B_=sec(*(np.asarray(x,float) for x in tip),t1); mid=(sum(A_)+sum(B_))/8
    for i in range(4): q=[A_[i],A_[(i+1)%4],B_[(i+1)%4],B_[i]]; g.quad(q,m,sum(q)/4-mid)
    g.quad(B_,m,sum(B_)/4-sum(A_)/4)
d_=np.array([0,-.02,0]); a,b=top(2.45)+d_,top(2.70)+d_; fin_('aerials',(a,b),((2.76,1.85,0),(2.86,1.85,0)),.030,.014,(0,0,1)) # the big one above the cabin
a,b=top(.93)+d_,top(1.01)+d_; fin_('aerials',(a,b),((.99,1.615,0),(1.02,1.615,0)),.02,.012,(0,0,1))
g=ob('aerials',20)
def turned_y(g,cen,prof,N,m):
    for k in range(len(prof)-1):
        for i in range(N):
            t0,t1=2*math.pi*i/N,2*math.pi*(i+1)/N; f=lambda p,t:np.array([cen[0]+p[1]*math.cos(t),cen[1]+p[0],cen[2]+p[1]*math.sin(t)]); q=[f(prof[k],t0),f(prof[k],t1),f(prof[k+1],t1),f(prof[k+1],t0)]; o=sum(q)/4-np.array(cen); o[1]=0; o/=np.linalg.norm(o)+1e-9; g.quad(q,m,o*(prof[k+1][0]-prof[k][0])+np.array([0,prof[k][1]-prof[k+1][1],0]))
def puck(x,r,h,z=0,m='white'): p=top(x,z); turned_y(g,(p[0],p[1]-.02,p[2]),[(0,r),(h+.012,r*.93),(h+.02,r*.75),(h+.0201,0)],16,m)
puck(-.70,.055,.022); puck(-.95,.055,.022); puck(1.69,.035,.018); p=top(.165); g=ob('aerials'); q=[p+np.array(v) for v in((-.098,.0,-.052),(-.098,.0,.052),(.098,.0,.052),(.098,.0,-.052))] # the tall one on the roof is a square box with slanting sides on a foot plate
ring4=lambda h,a,b,o=0.:[p+np.array([sx*a+o,h,sz*b]) for sx,sz in((-1,-1),(-1,1),(1,1),(1,-1))]; BX=[ring4(-.012,.100,.056),ring4(.006,.100,.056),ring4(.006,.083,.040),ring4(.080,.058,.026,.012)]
for a,b in zip(BX,BX[1:]): [g.quad([a[i],a[(i+1)%4],b[(i+1)%4],b[i]],'white',(sum((a[i],a[(i+1)%4],b[i],b[(i+1)%4]))/4-(p+[0,.03,0]))*[1,.05,1] if a is not BX[1] else (0,1,0)) for i in range(4)]
g.quad(BX[-1],'white',(0,1,0))
fin_('aerials',(low(1.78)-d_,low(1.98)-d_),((2.03,-.575,0),(2.13,-.575,0)),.028,.014,(0,0,1)) # under the body
fin_('aerials',(low(-1.22)-d_,low(-1.12)-d_),((-1.15,-.345,0),(-1.10,-.345,0)),.018,.01,(0,0,1)); p=low(2.70); BX=[[p+np.array([sx*a+o,h,sz*b]) for sx,sz in((-1,-1),(-1,1),(1,1),(1,-1))] for h,a,b,o in((.02,.062,.026,0),(-.030,.044,.018,.006))]; g=ob('aerials') # a low box
[g.quad([BX[0][i],BX[0][(i+1)%4],BX[1][(i+1)%4],BX[1][i]],'white',(BX[0][i]+BX[0][(i+1)%4])/2-p-[0,.02,0]) for i in range(4)]; g.quad(BX[1],'white',(0,-1,0))
for x in(-3.44,): p=low(x); ob('aerials').rod(p-d_,p+[.03,-.06,0],.006,'steel',6); ob('aerials').rod(p+[.03,-.06,0],p+[.11,-.012,0],.005,'steel',6)
def aft(T,ax,at): # the point farthest back on one cut through a shape
    X=[]
    for i in range(3): a,b=T[:,i],T[:,(i+1)%3]; k=(a[:,ax]-at)*(b[:,ax]-at)<0; t=((at-a[k,ax])/(b[k,ax]-a[k,ax]))[:,None]; X.append(a[k]+(b[k]-a[k])*t)
    X=np.concatenate(X); return X[X[:,0].argmax()]
shape=lambda n:np.array([[OUT[n].V[i[0]] for i in r] for _,_,r in OUT[n].F])
def wick(p,d,l=.13): # a thin wire that leads static away: three sides, no ends
    p,d=np.asarray(p,float),np.asarray(d,float); d=d/np.linalg.norm(d); e=np.cross(d,[0,1.,0]); e/=np.linalg.norm(e); f=np.cross(d,e); R=[e*math.cos(t)+f*math.sin(t) for t in(1.57,3.66,5.76)]; g=ob('wicks',60)
    for i in range(3): a,b=R[i],R[(i+1)%3]; g.quad([p-d*.012+a*.0042,p-d*.012+b*.0042,p+d*l+b*.0025,p+d*l+a*.0025],'step',a+b)
EL,HS,RU,WT=(shape(n) for n in('elevatorw','hstabw','rudder','wingtipw'))
for s in(1,-1): # the aerials on the fin; probes under the wings; the wires on the back edges
    y0=3.18+GND; xa,xb=float(ahead(-5.05)),float(ahead(-5.35)); g=ob('aerials'); wz=lambda x:hit((x,y0,s*2),(0,0,-s))[2]*s-.008; PL=[(xa,wz(xa)),(xa+.055,wz(xa)+.158),(xb-.030,wz(xa)+.158),(xb,wz(xa)+.105),(xb,wz(xb))] # a level plate on each side of the fin, like a small table, with its corners cut off
    for h,r in((.0125,1),(-.0125,-1)): [g.tri(*(np.array([PL[j][0],y0+h,s*PL[j][1]]) for j in(0,i,i+1)),'white',(0,r,0)) for i in range(1,4)]
    for i in range(4): a,b=PL[i],PL[i+1]; g.quad([[a[0],y0-.0125,s*a[1]],[a[0],y0+.0125,s*a[1]],[b[0],y0+.0125,s*b[1]],[b[0],y0-.0125,s*b[1]]],'frame',((a[0]+b[0])/2-(xa+xb)/2,0,s*((a[1]+b[1])/2-wz(xa)-.05)))
    p=low(.145,s*6.0); q=p+[.006,-.143,0]; g=ob('probes'); fin_('probes',(p+[-.050,.02,0],p+[.050,.02,0]),(q+[-.026,0,0],q+[.022,0,0]),.020,.016,(0,0,1),'edge'); g.rod(q+[.026,.004,0],q+[-.10,.002,0],.0125,'steel',8,.0115); g.rod(q+[-.10,.002,0],(-.109,q[1]-.001,s*6.0),.0115,'steel',8,.0075) # the heated tube that measures the speed
    e=aft(SK[abs(SK.mean(1)[:,2]-s*6.15)<.6]*[-1,1,1],2,s*6.15)*[-1,1,1]; q=e+[.012,-.010,0]; g.box(q+[-.150,-.004,-.004],q+[.01,.004,.004],'steel'); fin_('probes',(q+[-.182,0,-s*.028],q+[-.128,0,-s*.028]),(q+[-.152,0,s*.030],q+[-.118,0,s*.030]),.006,.006,(0,1,0),'steel') # the vane that feels when the wing is about to stall
    for z in(7.80,8.115): wick(aft(WT,2,s*z),(1,-.05,.28*s))
    for z in(1.0,1.65): wick(aft(EL,2,s*z),(1,-.04,0))
    for z in(2.44,2.57): wick(aft(EL,2,s*z),(1,-.04,.18*s))
    # the lamp on the outer edge of the tip: a metal plate with two screws, and on it a clear glass in the form of a drop, blunt in front, with its diodes inside. It has no colour until it is lit
    B=ob('lamp'+'GR'[s>0],50); c=np.array([.847,.8785,s*8.1425]); sl=(1.056-.700); NL=14; DROP=lambda L,W,h,o=0.:[c+np.array([(-L*.5+L*(1-math.cos(t))/2+o),W/2*math.sin(t)*(1+.42*math.cos(t))/1.06,s*h]) for t in np.linspace(0,2*math.pi,NL,endpoint=False)]
    K=[(DROP(.150,.056,-.012),'steel'),(DROP(.150,.056,.0045),'steel'),(DROP(.112,.044,.0045,-.002),'chrome'),(DROP(.112,.044,.0100,-.002),'lens'),(DROP(.100,.035,.0225,-.002),'lens')]
    for (a,_),(b,m) in zip(K,K[1:]):
        for i in range(NL): j=(i+1)%NL; q=[a[i],a[j],b[j],b[i]]; B.quad(q,m,(sum(q)/4-c)*[1,1,0]+[0,0,s*.004] if m!='chrome' else (0,0,s))
    e=K[-1][0]; [B.tri(e[0],e[i],e[i+1],'lens',(0,0,s)) for i in range(1,NL-1)]
    for x in(-.022,.004,.028): q=[c+np.array([x+u*.0065-.004,v*.0095,s*.0230]) for u,v in((-1,-1),(-1,1),(1,1),(1,-1))]; B.quad(q,'seal',(0,0,s))
    for x in(-.066,.064): q=[c+np.array([x+.005*math.cos(t),.005*math.sin(t),s*.0050]) for t in(0,1.57,3.14,4.71)]; B.quad(q,'hole',(0,0,s))
for y in(1.15,1.75,2.38): wick(aft(RU,1,y),(1,-.12,0))
ob('aerials').box((7.045,.905,-.052),(7.118,.925,.052),'seal'); ob('aerials').box((7.045,.935,-.034),(7.10,.952,.034),'seal') # the lower hinge of the rudder
RT_=tree(RU)
for s in(1,-1): # the short black lever at the front of its foot
    R=[]
    for x,y in((6.862,.826),(6.915,.806),(6.965,.784)):
        r=RT_.ray_cast((x,y,s*2.),(0,0,-s),3); w=.03 if r[0] is None else abs(r[0][2]); R.append([np.array([x+a,y+b,s*(w+o)]) for a,b,o in((.006,.013,-.004),(.006,.013,.010),(-.006,-.013,.010),(-.006,-.013,-.004))])
    for a,b in zip(R,R[1:]): [ob('aerials').quad([a[i],a[i+1],b[i+1],b[i]],'seal',(a[i]+a[i+1])/2-sum(a)/4+np.array([0,0,s*.001])) for i in range(3)]
    ob('aerials').quad(R[-1],'seal',(1,0,0))
# ---- raised pieces on the skin: the long bulge low on the left, before the wing, and the dark gutters over both doors
def onside(x,y): return hit((x,y,3),(0,0,-1))
xs=np.linspace(-1.775,-.640,13); R=[]
for x in xs:
    t=(x+1.775)/1.135; w=(1-(1-min(1,t/.16))**2)**.5; y=-.128+.012*t; q=[onside(x,y+k*.066*(.35+.65*w)) for k in(-1,-.72,0,.72,1)]; n=nrm(np.array(q)); R.append([a+m*(.032*w*h-(.004 if h==0 else 0)) for a,m,h in zip(q,n,(0,.78,1,.78,0))])
T=[]
for a,b in zip(R,R[1:]):
    for i in range(4): T+=[(a[i],b[i],b[i+1]),(a[i],b[i+1],a[i+1])]
T+=[(R[-1][0],R[-1][1],R[-1][2]),(R[-1][0],R[-1][2],R[-1][3]),(R[-1][0],R[-1][3],R[-1][4])]; T=np.array(T); n=normals(T); k=n[:,2]<0; k[-3:]=n[-3:,0]<0; T[k]=T[k][:,::-1]; skin('strip',T,'body',60)
for x0,x1,y,w_,h_g,m_ in((-1.335,-.525,1.4335,.0085,.0075,'white'),(float(ahead(.26)),float(ahead(-1.42)),1.4385,.0085,.0095,'rail'),(1.625,3.055,1.4065,.0070,.0080,'rail')): # over the passengers' door a thin strip in the colour of the body; over the cargo door two of bare metal above each other. w_: half its width along the skin, h_g: how far it stands out
    a,b=(hit((x,y+dy,3),(0,0,-1)) for x,dy in((x0,.013),(x0,-.013))); n=nrm(np.array([(a+b)/2]))[0]; u=(a-b)/np.linalg.norm(a-b); m=(a+b)/2; S=[m+u*w_*1.15-n*.004,m+u*w_*.8+n*h_g,m-u*w_*.8+n*h_g,m-u*w_*1.15-n*.004]; g=ob('gutter',40); X=lambda q,x:np.array([x,q[1],q[2]])
    for i in range(3): q=[X(S[i],x0),X(S[i+1],x0),X(S[i+1],x1),X(S[i],x1)]; g.quad(q,'seal' if i==2 and m_=='rail' else m_,sum(q)/4-X(m-n*.01,(x0+x1)/2))
    for x,r in((x0,-1),(x1,1)): g.quad([X(q,x) for q in S],m_,(r,0,0))
for x in np.linspace(1.70,2.98,6): a=hit((x,1.4225,3),(0,0,-1)); n=nrm(np.array([a]))[0]; u=np.cross(n,[1.,0,0]); ob('gutter',40).quad([a+n*.0035+np.array([dx,0,0])+u*dy for dx,dy in((-.05,-.008),(.05,-.008),(.05,.008),(-.05,.008))],'seal',n) # the hinge between the two
B_=hit((8.36,5,0),(0,-1,0)) if False else np.array([8.36,3.0,0]) # the red lamp on the tail: on the bullet
b3=tris('Circle.027').reshape(-1,3); B_[1]=np.interp(8.36,*(lambda q:(q[:,0],q[:,1]))(np.array(sorted({(round(float(p[0]),3),round(float(p[1]),4)) for p in b3 if abs(p[2])<.004 and p[1]>2.9}))))
turned_y(ob('beacons',50),B_-np.array([0,.012,0]),[(0,.054),(.018,.053)],14,'steel'); turned_y(ob('beacons',50),B_-np.array([0,.012,0]),[(.018,.050),(.034,.047),(.056,.036),(.068,.016),(.0705,0)],14,'lens') # clear glass; it is red only when it is lit
c=low(float(ahead(2.13)),-.27); n=np.array([0,c[1]-SH.yc(c[0]),c[2]]); n/=np.linalg.norm(n); e=np.array([1.,0,0]); u=np.cross(n,e); K=[[c+n*h+(e*math.cos(t)+u*math.sin(t))*r for t in np.linspace(0,2*math.pi,16,endpoint=False)] for r,h in((.056,-.012),(.055,.006),(.045,.007),(.040,.017))]; g=ob('beacons',50) # the one under the body is flat and to the right of the middle
for (a,b),m in zip(zip(K,K[1:]),('steel','steel','lens')): [g.quad([a[i],a[(i+1)%16],b[(i+1)%16],b[i]],m,(a[i]+b[i])/2-c+n*.03) for i in range(16)]
[g.tri(K[-1][0],K[-1][i],K[-1][i+1],'lens',n) for i in range(1,15)]
# the round lamp left of the cockpit that shines on the front edge of the wing: a black ring round clear glass
c=onside(float(ahead(3.23)),1.855+GND); n=nrm(np.array([c]))[0]; e=np.array([1.,0,0]); u=np.cross(n,e); g=ob('beacons',50); K=[[c+n*h+(e*math.cos(t)+u*math.sin(t))*r for t in np.linspace(0,2*math.pi,18,endpoint=False)] for r,h in((.0435,-.003),(.0425,.0035),(.0275,.0035),(.0270,.0015))]
for a,b in zip(K,K[1:]): [g.quad([a[i],a[(i+1)%18],b[(i+1)%18],b[i]],'seal',(a[i]+b[i])/2-c+n*.03) for i in range(18)]
[g.tri(K[-1][0],K[-1][i],K[-1][i+1],'lens',n) for i in range(1,17)]
# ---- under the nose: the scoop is a wedge that ends open at the back, 5 to 6 cm under the skin; the box in front of the outlet, open at the back too; a small tube low on the left
g=ob('chin',35)
def lipped(x0,x1,w0,w1,deep,N,bow=1.):
    R=[]
    for t in np.linspace(0,1,N): x=x0+(x1-x0)*t; w=w0+(w1-w0)*t; d=deep*t**bow; R.append([low(x,a*w)+np.array([0,.006 if b==0 else -d*b,0]) for a,b in((-1,0),(-.96,.72),(-.80,1),(.80,1),(.96,.72),(1,0))])
    for a,b in zip(R,R[1:]):
        for i in range(5): q=[a[i],a[i+1],b[i+1],b[i]]; g.quad(q,'white',(0,-1,(i-2)*.8 if i!=2 else 0))
    b=R[-1]; c=[p+np.array([-.03,.003,0])+np.array([0,.008 if 0<i<5 else 0,0]) for i,p in enumerate(b)]; [g.quad([b[i],b[i+1],c[i+1],c[i]],'white',(0,1,(2-i)*.8)) for i in range(5)]; [g.tri(c[0],c[i],c[i+1],'hole',(1,0,0)) for i in range(1,5)]
lipped(float(ahead(5.96)),float(ahead(5.62)),.050,.112,.056,5,.9); lipped(float(ahead(5.115)),float(ahead(5.03)),.110,.125,.050,3,.8)
p=low(float(ahead(5.86)),.285); g.rod(p+[-.004,.012,0],p+[.022,-.048,.010],.0115,'steel',8)

# ---- doors: the outer skin comes from the source; the inside, the steps, the struts and the cabin behind are new
pax=fairing(comps(tris('pax_door.ext'))[0]); cargo=fairing(comps(tris('cargo_door.ext'))[0])
for P,ok in loops(cargo): # its window, painted later
    lo,hi=P.min(0),P.max(0)
    if ok and lo[1]>.7 and hi[1]<1.2 and .25<hi[0]-lo[0]<.35: cargo=np.concatenate([cargo,strips(P,1)]); WIN.append(((lo+hi)/2,1)); print('window in the cargo door',((lo+hi)/2).round(2))
x2=lambda a,b:a[0]*b[1]-a[1]*b[0]
CARGO=(1.639,3.040,-.072,1.395,.11) # the opening of the cargo door: front, back, foot, top, round corners. The source hangs hinges and the tail of the wing's fairing on it, which stay on the outside of the door
def rim(T): # the outline of a door: its points in order round it
    if T[:,:,0].min()>1: # cargo door: only the open edges that lie on its round-cornered outline
        p=np.unique(np.concatenate([q for q,_ in loops(T)]).round(4),axis=0); x0,x1,y0,y1,r=CARGO; dx=abs(p[:,0]-(x0+x1)/2)-(x1-x0)/2+r; dy=abs(p[:,1]-(y0+y1)/2)-(y1-y0)/2+r; e=np.hypot(np.maximum(dx,0),np.maximum(dy,0))-r+np.minimum(np.maximum(dx,dy),0); p=p[((abs(e)<.007)|((p[:,1]>1.3)&((p[:,0]<1.71)|(p[:,0]>2.96))))&(p[:,2]<.8465)&(p[:,1]<1.3955)]; p=p[np.argsort(np.arctan2(p[:,1]-(y0+y1)/2,p[:,0]-(x0+x1)/2))]; k=[0]
        for i in range(1,len(p)):
            if np.linalg.norm(p[i]-p[k[-1]])>.013: k.append(i)
        return p[k]
    p=np.unique(T.reshape(-1,3).round(4),axis=0); th=np.arctan2(p[:,1]-SH.yc(p[:,0]),p[:,2])*SH.R; q=np.stack([p[:,0],th],1); o=np.lexsort((q[:,1],q[:,0])); h=[]
    for sg in(1,-1):
        c=[]
        for i in o[::sg]:
            while len(c)>1 and x2(q[c[-1]]-q[c[-2]],q[i]-q[c[-1]])<=1e-9: c.pop()
            c.append(i)
        h+=c[:-1]
    h=q[h]; L=[]; tot=0
    for a,b in zip(h,np.roll(h,-1,0)):
        d=b-a; l=np.linalg.norm(d)
        if l<1e-6: continue
        d=d/l; t=(q-a)@d; e=abs((q[:,0]-a[0])*d[1]-(q[:,1]-a[1])*d[0]); m=np.nonzero((e<.004)&(t>-1e-6)&(t<l-1e-3))[0]; L+=[(tot+t[i],i) for i in m]; tot+=l
    L=sorted(L); R=[]
    for t,i in L:
        if not R or t-R[-1][0]>.018: R.append((t,i))
    return p[[i for _,i in R]]
def inside(T,name,d,m,edge,zone=None): # the same shape set in, looking into the cabin, and the edge all round
    g=ob(name,30); off=lambda p:p-nrm(p)*d
    P=rim(T); c=P.mean(0); Q=off(P); n=len(P)
    for t in T: q=off(t); g.tri(q[0],q[2],q[1],m,-nrm(t).mean(0))
    for i in range(n): j=(i+1)%n; r=(P[i]+P[j])/2-c; g.quad([P[i],P[j],Q[j],Q[i]],edge,r)
def frame(T,name,d,m): # the reveal of the doorway
    g=ob(name,30); P=rim(T); c=P.mean(0); Q=P-nrm(P)*d; n=len(P)
    for i in range(n): j=(i+1)%n; g.quad([P[i],P[j],Q[j],Q[i]],m,c-(P[i]+P[j])/2)
    return P
def calm(T,deg=2.5): # the source's cargo door has 1,300 faces for a plain round sheet: flat pieces become one
    import bmesh
    b=bmesh.new(); at={}
    for t in T:
        try: b.faces.new([at.setdefault(key(p),None) or at.__setitem__(key(p),b.verts.new(tuple(map(float,p)))) or at[key(p)] for p in t])
        except ValueError: pass
    b.normal_update(); bmesh.ops.dissolve_limit(b,angle_limit=math.radians(deg),use_dissolve_boundaries=False,verts=b.verts[:],edges=b.edges[:]); bmesh.ops.triangulate(b,faces=b.faces[:]); S=np.array([[tuple(v.co) for v in f.verts] for f in b.faces],float)
    t=BVHTree.FromPolygons([tuple(map(float,v)) for v in S.reshape(-1,3)],[(i*3,i*3+1,i*3+2) for i in range(len(S))]); e=max(t.find_nearest(tuple(map(float,p)))[3] for p in np.unique(T.reshape(-1,3).round(4),axis=0)); print('cargo door',len(T),'->',len(S),'faces, farthest %.4f m'%e); return S
def patched(T,x0,x1,y0,y1): # a sunk handle becomes flat sheet again, it is painted
    q=T.reshape(-1,3); k=((q[:,0]>x0)&(q[:,0]<x1)&(q[:,1]>y0)&(q[:,1]<y1)).reshape(-1,3); left=T[~k.all(1)]; add=[]
    for P,ok in loops(left):
        if ok and ((P[:,0]>x0-.02)&(P[:,0]<x1+.02)&(P[:,1]>y0-.02)&(P[:,1]<y1+.02)).all(): add+=[P[list(t)] for t in cut_poly(P,list(range(len(P))))]
    print('handle',(x0,x1),'faces away',len(T)-len(left),'new',len(add)); return np.concatenate([left,np.array(add)]) if add else T
cargo=calm(patched(cargo,2.2,2.62,.08,.70),4)
def fewer(T,ratio): # Blender's own way of making a sheet coarser; its edge stays as it is
    at={}; F=[[at.setdefault(key(p),len(at)) for p in t] for t in T]; me=bpy.data.meshes.new('c'); me.from_pydata([list(map(float,k)) for k in at],[],F); o=bpy.data.objects.new('c',me); bpy.context.scene.collection.objects.link(o); E={}
    for f in F:
        for a in range(3): k=frozenset((f[a],f[(a+1)%3])); E[k]=E.get(k,0)+1
    rimv={v for k,n in E.items() if n==1 for v in k}; g=o.vertex_groups.new(name='in'); g.add([v for v in range(len(at)) if v not in rimv],1.,'REPLACE'); d=o.modifiers.new('d','DECIMATE'); d.ratio=ratio; d.vertex_group='in'; d.vertex_group_factor=1.; e=o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); e.calc_loop_triangles(); S=np.array([[tuple(e.vertices[v].co) for v in t.vertices] for t in e.loop_triangles],float)
    q=S.reshape(-1,3); t=cKDTree(np.array(list(at))[sorted(rimv)]); dd,i=t.query(q); q[dd<2e-4]=t.data[i[dd<2e-4]]; S=q.reshape(-1,3,3); b=tree(S); print('cargo door',len(T),'->',len(S),'edge kept',len({key(p) for p in q}&{list(at)[v] for v in rimv}),'of',len(rimv),'farthest %.4f m'%max(b.find_nearest(tuple(map(float,p)))[3] for p in at)); return S
cargo=fewer(cargo,.42)
# of the wing's fairing only a narrow hook goes up with the door, as on photos: its flat underside stays on the body. The cut runs level along the body, from the foot of the door to the outer corner of the fairing
HOOK=lambda p:p[...,1]+.072+.467*(p[...,2]-.708); k=(cargo[:,:,1].min(1)<-.05)&(cargo[:,:,0].min(1)<2.7); T=along(cargo[k],HOOK); low=HOOK(T).mean(1)<0; n=normals(T); n/=np.linalg.norm(n,axis=1)[:,None]+1e-12; LOWC=T[low&(abs(n[:,0])<.9)]; cargo=np.concatenate([cargo[~k],T[~low]]); FOOT=[[],[]]
for t,m in zip(T[~low],n[~low]):
    for i in range(3):
        a,b=t[i],t[(i+1)%3]
        if abs(HOOK(np.array([a,b]))).max()<.0016 and abs(m[0])<.9 and np.linalg.norm(a-b)>.002 and max(a[2],b[2])>.712: # both cut faces are closed, the one that looks down on the door and the one that looks up on the body
            fa,fb=[np.array([p[0],-.072,.708]) for p in(a,b)]
            for q in((a,b,fb),(a,fb,fa)):
                if np.linalg.norm(np.cross(q[1]-q[0],q[2]-q[0]))<1e-7: continue
                q=np.array(q); dn=np.cross(q[1]-q[0],q[2]-q[0])[1]<0; FOOT[0].append(q if dn else q[::-1]); FOOT[1].append(q[::-1] if dn else q)
print('hook of the cargo door: faces that stay on the body',len(LOWC),'and in each cut face',len(FOOT[0]),'back to x',np.array(FOOT[0])[:,:,0].max().round(2)); [skin('skin',np.array(t),'skin') for t in(LOWC,FOOT[1])]
def lining(P): # a new inside for the cargo door: the body is one and the same curve from its front to its back, so rows of flat strips are enough
    R=P[P[:,0]>2.9]; R=R[np.argsort(R[:,1])]; R=R[np.r_[True,np.diff(R[:,1])>.003]]; r=CARGO[4]; y0,y1=R[0,1],R[-1,1]; T=[]
    def ends(y): e=max(0,y0+r-y,y-y1+r); e=r-math.sqrt(max(0,r*r-e*e)); return CARGO[0]+e,CARGO[1]-e
    for a,b in zip(R,R[1:]): (p,q),(u,v)=ends(a[1]),ends(b[1]); A,B,C,D=[np.array([x,*w]) for x,w in((p,a[1:]),(q,a[1:]),(v,b[1:]),(u,b[1:]))]; T+=[(A,B,C),(A,C,D)]
    T=np.array(T); return T if np.cross(T[0,1]-T[0,0],T[0,2]-T[0,0])[2]>0 else T[:,::-1]
r_=[np.array([x,y,hit((CARGO[0]-.035,y,3.),(0,0,-1))[2]-.016-.10*(x-CARGO[0]+.035)]) for y in np.linspace(.075,.45,8) for x in(CARGO[0]-.035,CARGO[0]+.03)]; [ob('doorseal',40).quad([r_[2*i],r_[2*i+1],r_[2*i+3],r_[2*i+2]],'edge',(0,0,1)) for i in range(7)] # behind the front edge of the cargo door: one could look into the cabin there
g=ob('doorC1hole',40); c=np.array([CARGO[0]-.021,-.018,.838]); [g.tri(c,c+[0,.04*math.cos(a),.04*math.sin(a)],c+[0,.04*math.cos(b),.04*math.sin(b)],'hole',(-1,0,0)) for a,b in((2*math.pi*k/12,2*math.pi*(k+1)/12) for k in range(12))] # in the flat front of the piece of the wing's fairing that hangs on the door
lined=lining(rim(cargo)); skin('doorL1',pax,'body'); CSK,PN_=paned(cargo); [[ob('doorC1pane',50,'pc12w.png').add(t,SH.pane(t,i)) for t in T] for T,i in PN_]; PNL+=PN_; print('window patch of the door',[(i,len(T)) for T,i in PN_]); skin('doorC1',CSK,'body'); skin('doorC1',np.array(FOOT[0]),'body'); inside(pax,'doorL1in',.045,'lining','edge'); inside(lined,'doorC1in',.05,'lining','edge')
print('rims',len(rim(pax)),len(rim(cargo)),rim(cargo).round(2).tolist()); np.savez(H+'xml/pc12_rims.npz',L1=rim(pax),C1=rim(cargo)); PR=frame(pax,'cabinroom',.10,'edge'); CR=frame(cargo,'cabinroom',.10,'edge'); print('doors',PR.min(0).round(3),PR.max(0).round(3),CR.min(0).round(3),CR.max(0).round(3))
# ---- the light on the body: the source's flat faces, its closed windows and the doors all get the directions of one smooth skin, so that nothing but its shape shows in the light
q=main.mean(1); BODY=np.concatenate([main[(abs(q[:,2])<1.005)&(q[:,0]>-4.868)&~duct&~plate_],*CHK,CAN,GLA,SEA,LOWC,pax,cargo[cargo.mean(1)[:,1]<1.39]]); q=BODY.mean(1); BODY=BODY[~((q[:,0]>3.0)&(q[:,1]>np.interp(q[:,0],JX,JY)-.004)&(abs(q[:,2])<.2))]; near_edge=lambda p:np.where((FAIRED(p)>0)&(abs(p[:,2])<.93),abs(under_edge(p)),9.); k=near_edge(BODY.mean(1))<.14; a,b=finely(BODY[~k],.03),finely(BODY[k],.013); FC,FN=(np.concatenate([a[i],b[i]]) for i in(0,1)); FT=cKDTree(FC); FU=FN/np.linalg.norm(FN,axis=1)[:,None]
def smoothed(T,sig=.050): # one direction for each corner, from the skin round about that looks more or less the same way
    n0=np.repeat(normals(T),3,0); q=T.reshape(-1,3); R=np.zeros_like(q); SG=np.interp(near_edge(q),[.05,.16],[.013,sig]); f=np.interp(q[:,0],[-1.15,-.95,-.55,-.35],[0,1,1,0])*np.interp(abs(q[:,2]),[.45,.6,1.0,1.02],[0,1,1,0])*np.interp(q[:,1],[-.45,-.25,.35,.5],[0,1,1,0]); SG+=(.035-SG)*f*(SG<.035) # the fairing's front end flows out into the body: with the narrow measure every triangle in the crease there showed as a dark tooth
    _,i=np.unique(np.round(q,4),axis=0,return_inverse=True); i=i.reshape(-1); m=np.zeros((i.max()+1,3)); np.add.at(m,i,n0); m=m[i]; m/=np.linalg.norm(m,axis=1)[:,None]+1e-12; n0=np.where((f>0)[:,None],m,n0) # and there all faces that meet in a corner look the same way first
    for k,(p,n,sig) in enumerate(zip(q,n0,SG)):
        i=FT.query_ball_point(p,sig*2.5); w=np.exp(-((FC[i]-p)**2).sum(1)/(2*sig*sig))*np.clip((FU[i]@n-.25)/.6,0,1); v=(FN[i]*w[:,None]).sum(0); l=np.linalg.norm(v); R[k]=v/l if l>1e-9 else n
    return R
CUT_=[t for t,_ in PNL]+[SKIN_[(abs(SKIN_[:,:,1].mean(1)-SH.PCY)<.6)&(abs(SKIN_[:,:,2].mean(1))<1.0)&(SKIN_[:,:,0].mean(1)>-1.2)&(SKIN_[:,:,0].mean(1)<3.3)],CSK]; CUT_=np.concatenate(CUT_) # the corners that came in where the window patches were cut out
NORM.append((BODY.reshape(-1,3),smoothed(BODY))); NORM.append((CUT_.reshape(-1,3),smoothed(CUT_)))
for c,s in WIN:
    if abs(c[0]-2.06)<.05 and s>0: # the window seen on the inside of the raised cargo door
        g=ob('doorC1in'); q=np.array([[2.041+.13*math.cos(t),c[1]+.175*math.sin(t),0] for t in np.linspace(0,2*math.pi,16,endpoint=False)]); q=np.array([hit_ for hit_ in [ (lambda p:(lambda k:np.array([p[0],p[1],k]))(np.interp(p[1],*(lambda w:(w[:,1],w[:,2]))(np.array(sorted(cargo.reshape(-1,3)[abs(cargo.reshape(-1,3)[:,0]-c[0])<.2].tolist(),key=lambda w:w[1])))))) (p) for p in q]]); q=q-nrm(q)*.056; [g.tri(q[0],q[i],q[i+1],'day',(0,-.2,-1)) for i in range(1,15)]
HL=np.array([-.93,.0008,.7625]); HC=np.array([2.33,1.3996,.5141]); 
def turn(p,h,a): # about a line along the body through h: outward and down (door of the passengers, a<0 in this plane) or outward and up
    p=np.asarray(p,float); t=math.radians(a); y,z=p[...,1]-h[1],p[...,2]-h[2]; return np.stack([p[...,0],h[1]+y*math.cos(t)+z*math.sin(t),h[2]-y*math.sin(t)+z*math.cos(t)],-1)
AL=next(a for a in np.arange(150,120,-.25) if turn(pax,HL,-a)[...,1].min()>GND+.065); AC=116. # the airstair hangs a hand's width above the ground; how far the cargo door opens is measured on three photos of two aircraft
# turn(.., -a): up (0,1) -> outward
chk=turn(HL+[0,1,0],HL,-AL); print('airstair opens %.2f degrees, a point one metre up lands at'%AL,(chk-HL).round(2),'lowest %.3f above the ground'%(turn(pax,HL,-AL)[...,1].min()-GND)); chk=turn(HC-[0,1,0],HC,AC); print('cargo door',(chk-HC).round(2),'highest',round(float(turn(cargo,HC,AC)[...,1].max())-GND,2))
back=lambda p:turn(p,HL,AL) # from the open airstair to the closed door
inn=pax-nrm(pax.reshape(-1,3)).reshape(pax.shape)*.045; io=turn(inn,HL,-AL).reshape(-1,3)
g=ob('doorL1steps',30); X0_,X1_=-1.19,-.67
def slab(h): # how far out the inside of the open door lies at height h
    q=io[np.argsort(abs(io[:,1]-h))[:24]]; return float(q[:,2].max())
def obox(lo,hi,m,g=g): # a box as it stands on the open airstair, turned back into the closed door
    t=Obj('t',30,''); t.box(lo,hi,m)
    for _,mi,r in t.F: q=np.array([t.V[i[0]] for i in r]); g.add(back(q),None,MATS[mi][0])
for h in(-.235,-.475,-.715,-.955): z=slab(h); obox((X0_,h-.022,z-.012),(X1_,h,z+.195),'step'); obox((X0_,h-.03,z+.195),(X1_,h+.004,z+.207),'edge')
for x in(X0_-.022,X1_+.004): # side plates that carry the steps
    for h0,h1 in((-.10,-.36),(-.36,-.62),(-.62,-.88),(-.88,-1.08)):
        z0,z1=slab(h0),slab(h1); q=[np.array([x,h0,z0-.03]),np.array([x,h0,z0+.05]),np.array([x,h1,z1+.05]),np.array([x,h1,z1-.03])]; w=np.array([.018,0,0])
        g.quad([back(p) for p in q],'steel',(-1,0,0)); g.quad([back(p+w) for p in q],'steel',(1,0,0)); g.quad([back(p) for p in(q[1],q[2],q[2]+w,q[1]+w)],'steel',back(q[1]+[0,.05,.1])-back(q[1]))
# struts: two arms with an elbow, folded in line behind the closed door, as on photos of the open airstair from the front
def strut(name,A,B,h,al,sg): # A on the doorway, B on the door, both as they are when the door is closed; al = how far the door turns; the elbow stays on the side that the door came from
    A,B=np.array(A,float),np.array(B,float); g=np.linalg.norm(B-A); la,k=ARM[name[:6]]; lb=la+k*(g-1e-5)
    ang=lambda v:math.degrees(math.atan2(v[1],v[2])); pa=pb=None; T1,T2=[],[]; w=lambda x:(x+180)%360-180
    for u in np.linspace(0,1,41):
        Bu=turn(B,h,-al*u); v=Bu-A; d=min(max(np.linalg.norm(v),g),la+lb-1e-5); f=math.degrees(math.acos(max(-1,min(1,(la*la+d*d-lb*lb)/(2*la*d))))); a=ang(v)+sg*f; E=A+la*np.array([0,math.sin(math.radians(a)),math.cos(math.radians(a))]); b=ang(E-Bu)
        if u==0: a0,b0,E0=a,b,E; pa=pb=0.
        pa+=w(a-a0-pa); pb+=w(b-b0-pb); T1.append((u,-pa)); T2.append((u,-pb-al*u))
    print(name,'elbow closed',E0.round(3),'open',E.round(3),'on the door',Bu.round(3)); ob(name+'A',40).rod(A,E0,.011,'steel',8); g_=ob(name+'B',40); q=np.array([.024 if name[5]!='0' or 'C' in name else -.024,0,0]); g_.rod(B+q,E0+q,.011,'steel',8); g_.rod(E0+q*1.4,E0-q*.4,.014,'dark',8); return name,A,B,T1,T2
STR_=[]; ARM=dict(strutL=(.66,-1),strutC=(.36,1)) # length of the arm on the doorway; the other one is shorter (-1) or longer (1) by as much as the two joints are apart
STR_.append(strut('strutL0',(-1.235,.55,.785),(-1.235,.65,.768),HL,AL,1)); STR_.append(strut('strutL1',(-.650,.55,.785),(-.650,.65,.768),HL,AL,1)); STR_.append(strut('strutC0',(1.660,1.0,.715),(1.660,1.1,.700),HC,-AC,-1))
# ---- the cabin: seen through the open doors
g=ob('inside',30) # a sooty plate behind the round hole in the cowling where each exhaust comes out: past the pipe one could look through the nose
for s_ in(1,-1):
    c=np.array([-4.249,.50,s_*.415]); n=nrm(np.array([c]))[0]; c=c-n*.072; e=np.cross(n,[0,1,0]); e/=np.linalg.norm(e); f=np.cross(n,e); q=[c+.135*(e*math.cos(t)+f*math.sin(t)) for t in np.linspace(0,2*math.pi,10,endpoint=False)]; [g.tri(c,q[i],q[(i+1)%10],'soot',n) for i in range(10)]
g=ob('cabinroom',35); XF,XR=-1.52,3.2; D0,D1,C0,C1=PR[:,0].min(),PR[:,0].max(),CR[:,0].min(),CR[:,0].max(); PF=[(0,.715),(.2,.765),(.35,.785),(.56,.79),(.64,.79),(.78,.78),(.98,.75),(1.13,.695),(1.25,.605),(1.34,.50),(1.40,.41),(1.44,.33)]
for s in(1,-1): # dark panels up to the arm rests, a wooden edge, cream above
    for (ya,ha),(yb,hb) in zip(PF,PF[1:]):
        for x0,x1 in(((XF,D0),(D1,C0),(C1,XR)) if s>0 and yb<1.41 else ((XF,XR),)): g.quad([[x0,ya,s*ha],[x1,ya,s*ha],[x1,yb,s*hb],[x0,yb,s*hb]],'panel' if yb<.57 else 'wood' if yb<.65 else 'lining',[0,-.2,-s])
g.quad([[XF,0,-.715],[XR,0,-.715],[XR,0,.715],[XF,0,.715]],'floor',[0,1,0]); g.quad([[XF,1.44,-.33],[XR,1.44,-.33],[XR,1.44,.33],[XF,1.44,.33]],'lining',[0,-1,0]); g.quad([[C0+.1,-.07,.655],[C1-.1,-.07,.655],[C1-.03,0,.715],[C0+.03,0,.715]],'edge',[0,-.3,1])
for x,r in((XF,1),(XR,-1)):
    for (ya,ha),(yb,hb) in zip(PF[::2],PF[2::2]): g.quad([[x,ya,-ha],[x,ya,ha],[x,yb,hb],[x,yb,-hb]],'lining',[r,0,0])
g.quad([[XF+.01,.02,-.26],[XF+.01,.02,.30],[XF+.01,1.36,.30],[XF+.01,1.36,-.26]],'bay',[1,0,0]) # the way to the pilots
g.quad([[-1.50,0,-.30],[-.74,0,-.30],[-.74,1.38,-.30],[-1.50,1.38,-.30]],'wood',[0,0,1]) # wardrobe across from the airstair, as round as the wall behind it
for (ya,ha),(yb,hb) in zip(PF[::2],PF[2::2]):
    if hb>.35: g.quad([[-.74,ya,-ha],[-.74,ya,-.30],[-.74,yb,-.30],[-.74,yb,-hb]],'wood',[1,0,0])
CX=[(2.92+(.035 if i%2 else 0),z) for i,z in enumerate(np.linspace(-.72,.72,11))] # a curtain behind the last seats, in folds: in front of the small room for bags
for (xa,za),(xb,zb) in zip(CX,CX[1:]): hy=lambda z:float(np.interp(-abs(z),[-h for _,h in PF[3:]],[y for y,_ in PF[3:]])); g.quad([[xa,.01,za],[xb,.01,zb],[xb,hy(zb),zb],[xa,hy(za),za]],'curtain',[-1,0,0])
RW=(-.579,.281,1.061,1.811,2.561)
for s,xs in((-1,RW),(1,(-.319,.271,1.061))): # the windows with round corners
    for x in xs: q=[np.array([x+a*.135,.955+b*.178,s*(np.interp(.955+b*.178,[y for y,_ in PF],[h for _,h in PF])-.006)]) for a,b in((-1,-.45),(-.55,-1),(.55,-1),(1,-.45),(1,.45),(.55,1),(-.55,1),(-1,.45))]; [g.tri(q[0],q[i],q[i+1],'day',[0,-.2,-s]) for i in range(1,7)]
sm=lambda v,a,b:float(np.clip((v-a)/(b-a),0,1)); g.V=[(x,y,z+(.04*sm(-z,.2,.4)+.035*sm(y,1.0,1.2)*sm(-z,.1,.3) if z<0 else -.03*sm(z,.2,.4)*(x<XF+.02))) for x,y,z in g.V] # the right wall stands 4 cm farther in, its shoulder 7, and the front end of the left one 3: the lighter models have fewer facets, and there the lining came through the skin
def seat(x,z,f): # f: 1 looks ahead, -1 looks back. Foot, cushion with a round front edge, a back with round shoulders, side bolsters, head rest, two arm rests
    X=lambda a:x-f*a
    def prism(P,w,m,cen,sides=1): # an outline seen from the side, as wide as 2 w
        P=[np.array([X(a),b,0]) for a,b in P]; mid=sum(P)/len(P)
        for i in range(len(P)-1): a,b=P[i],P[i+1]; g.quad([a+[0,0,cen-w],a+[0,0,cen+w],b+[0,0,cen+w],b+[0,0,cen-w]],m,(a+b)/2-mid)
        if sides: [[g.tri(P[0]+[0,0,cen+q*w],P[i]+[0,0,cen+q*w],P[i+1]+[0,0,cen+q*w],m,(0,0,q)) for i in range(1,len(P)-1)] for q in(1,-1)]
    prism([(-.20,0),(-.20,.27),(.18,.27),(.18,0)],.15,'panel',z); prism([(-.25,.26),(-.25,.42),(.19,.455),(.275,.40),(.24,.27),(-.25,.26)],.205,'seat',z)
    out=[(-.235,.40),(-.245,.86),(-.150,1.045),(.150,1.045),(.245,.86),(.235,.40)]; lean=lambda h:-.235-.17*(h-.40); ft=[np.array([X(lean(h)),h,z+w]) for w,h in out]; mi=[np.array([X(lean(h)-(.028 if i not in(2,3) else .0)),h,z+w*.62]) for i,(w,h) in enumerate(out)]; bk=[p+np.array([f*.115,0,0]) for p in ft]
    for i in range(5): g.quad([ft[i],ft[i+1],mi[i+1],mi[i]],'seat',(-f,0,0)); g.quad([ft[i],ft[i+1],bk[i+1],bk[i]],'seat',(ft[i]+ft[i+1])/2-np.array([(ft[i][0]+ft[i+1][0])/2,.70,z]))
    for i in range(1,5): g.tri(mi[0],mi[i],mi[i+1],'seat',(-f,0,0)); g.tri(bk[0],bk[i],bk[i+1],'seatdark',(f,0,0))
    prism([(-.350,1.03),(-.315,1.06),(-.330,1.19),(-.405,1.19),(-.42,1.04)],.125,'seat',z)
    for q in(-1,1): prism([(-.24,.40),(-.24,.60),(.16,.60),(.19,.40)],.034,'seatdark',z+q*.232)
for z in(.43,-.43): seat(-.20,z,-1); seat(1.02,z,1)
seat(1.90,-.43,1); seat(1.90,.43,1)
for s in(1,-1): g.box((.16,.655,s*.785),(.60,.685,s*.36),'wood',skip='o' if s>0 else 'i') # a table on each side between the seats that face each other
# ---- landing gear
RW_=.306; UP=.0248 # the tyres of the type certificate are 645 mm high (8.50-10), but under the weight of the aircraft they stand 5 % lower on photos. They roll here, so they are round with half of what they stand on: the axles come up from those of the source, and with them the lower ends of the legs
def higher(T): T=np.array(T,float); T[:,:,1]+=UP*np.clip((-.35-T[:,:,1])/.42,0,1); return T
def gear(src,dst,m,small=.0025,skip=(),f=lambda T:T):
    for i,c in enumerate(comps(tris(src))):
        a=np.linalg.norm(np.cross(c[:,1]-c[:,0],c[:,2]-c[:,0]),axis=1).sum()/2
        if a<small or i in skip: continue
        plain(dst,f(c),m,40)
gear('gear.F.1','gearF','leg',.0025,(0,)); gear('gear.F.2','gearF','leg',.0025,(0,4,5)); gear('gear.F.scissor.up','gearFs','steel'); gear('gear.F.scissor.down','gearFs','steel'); gear('gaer.F.link.1','linkF1','steel'); gear('gear.F.link.2','linkF2','steel',.004); gear('gear.F.link.3','linkF3','steel',.004)
# the fork over the nose wheel: a round arch
FK=[(-1.030,.1135),(-.90,.1135),(-.845,.1125),(-.800,.1065),(-.765,.0925),(-.741,.071),(-.727,.040),(-.723,.0)]; FK=[(y,-z) for y,z in FK[:-1]]+FK[::-1]; g=ob('gearF'); R=[]
for i,(y,z) in enumerate(FK):
    a,b=FK[max(i-1,0)],FK[min(i+1,len(FK)-1)]; t=np.array([0,b[0]-a[0],b[1]-a[1]]); t/=np.linalg.norm(t); n=np.cross([1.,0,0],t); w=np.interp(abs(z),[0,.09,.112],[.031,.024,.019]); d=.0095 if abs(z)>.1 else .012; c=np.array([-2.9874,y,z]); R.append([c+np.array([u*w,0,0])+n*v*d for u,v in((1,.55),(.55,1),(-.55,1),(-1,.55),(-1,-.55),(-.55,-1),(.55,-1),(1,-.55))])
for a,b in zip(R,R[1:]):
    for k in range(8): q=[a[k],a[(k+1)%8],b[(k+1)%8],b[k]]; g.quad(q,'leg',sum(q)/4-(np.mean(a,0)+np.mean(b,0))/2)
def wheel(name,c,R,w,rr,out,main): # a tyre and its rim. out = the side that looks outward (0: both alike)
    t=ob(name,40); q=[(-.62,rr),(-.99,rr+.42*(R-rr)),(-.93,R-.20*(R-rr)),(-.55,R),(.55,R),(.93,R-.20*(R-rr)),(.99,rr+.42*(R-rr)),(.62,rr)]
    turned(t,c,[(a*w,r) for a,r in q],34 if main else 26,'tyre',2); h=ob(name+'hub',40)
    for s in(1,-1):
        cap=main and s==out
        if cap: p=[(.62*w,rr),(.72*w,rr*.965),(.755*w,rr*.90),(.765*w,0)]; m=['hub']*3
        elif main: p=[(.60*w,rr),(.10*w,rr*.92),(.05*w,rr*.45),(.40*w,rr*.42),(.42*w,0)]; m=['steel','bay','bay','steel']
        else: p=[(.60*w,rr),(.52*w,rr*.88),(.22*w,rr*.80),(.30*w,rr*.46),(.72*w,rr*.40),(.76*w,0)]; m=['hub','hub','steel','hub','steel']
        turned(h,c,[(a*s,r) for a,r in p][::s],20 if cap else 16,m[::s],2)
        if cap: b=np.array(c)+[-.052,.066,s*.7715*w]; [h.tri(b,b+[.021*math.cos(t0),.021*math.sin(t0),0],b+[.021*math.cos(t1),.021*math.sin(t1),0],'hole',(0,0,s)) for t0,t1 in((2*math.pi*k/12,2*math.pi*(k+1)/12) for k in range(12))] # the hole for the valve in the flat disc
def lamp(name,p): # a round lamp on a leg: a clear lens with its bulb, a black ring, a dark drum behind it
    turned(ob(name,40),p,[(-.004,0),(-.0035,.017),(0,.0465),(-.006,.0485),(-.004,.0575),(.030,.0565),(.062,.040),(.0625,0)],18,['chrome','lens','seal','seal','seal','dark','dark'])
wheel('wheelF',(-2.9874,GND+.2225,0),.2225,.0795,.095,0,False)
for s,a in((1,'L'),(-1,'R')):
    for i in(1,2): gear('gear.%s.%d'%(a,i),'gear'+a,'leg',.003,(0,2) if i==2 else (),higher)
    c2=comps(tris('gear.%s.2'%a)); plain('gear'+a,higher(next(c for c in c2 if len(c)==774)),'leg')
    gear('gear.%s.3'%a,'gear'+a,'steel',f=higher); gear('gear.%s.4'%a,'gear'+a,'leg',f=higher); gear('gear.%s.5'%a,'brace%sA'%a,'leg'); gear('gear.%s.6'%a,'brace%sB'%a,'steel')
    wheel('wheel'+a,(.5281,GND+RW_,s*2.265),RW_,.1085,.146,s,True)
    for c in comps(tris('geardoor.'+a)): 
        c=wellmoved(rounder(c)); N=np.cross(c[:,1]-c[:,0],c[:,2]-c[:,0]); o=N[:,1]<0; skin('geardoor'+a,c[o],'wing'); plain('geardoor%sin'%a,c[~o],'leg',30)
    for c in comps(tris('geardoor.F.'+a)): N=np.cross(c[:,1]-c[:,0],c[:,2]-c[:,0]); o=N[:,1]<0; skin('geardoorF'+a,c[o],'body'); plain('geardoorF%sin'%a,c[~o],'leg',30)
    lamp('gear%slamp'%a,(.072,-.27,s*2.235)) # the landing light at the front of the leg
lamp('gearFlamp',(-3.088,-.445,0))
for s in(1,-1): # a dark ring inside the wing round each wheel that is up: the gap beside the tyre is even and one sees no light through it
    g=ob('wellrim',30); c=np.array([WN[0],0,s*WN[1]]); y_=lambda p:float((A3(np.array([[p[0],0,abs(p[2])]]))@W3)[0])+.012; R=[]
    for t in np.linspace(0,2*math.pi,41): u=np.array([math.cos(t),0,s*math.sin(t)]); a,b=c+u*(RW_+.006),c+u*(WN[2]+.022); a[1],b[1]=y_(a),y_(b); R.append((a,b))
    for (a,b),(d,e) in zip(R,R[1:]): (abs((b+e)[2]/2)<1.72) and g.quad([a,b,e,d],'hole',(0,-1,0))
T=np.concatenate([c for c in comps(tris('fuselage.003')) if len(c)>300]); T[:,:,1]=[[min(p[1],(skinat(p,True) or 9)-.06) for p in t] for t in T]; plain('mainbay',wellmoved(rounder(T)),'well',30) # its ceiling stays well below the upper skin, which gets coarser
g=ob('nosebay',30); x0,x1,y0,y1,z=-3.03,-1.635,-.284,.40,.187
for q,r in(([[x0,y1,-z],[x1,y1,-z],[x1,y1,z],[x0,y1,z]],(0,-1,0)),([[x0,y0,-z],[x0,y1,-z],[x0,y1,z],[x0,y0,z]],(1,0,0)),([[x1,y0,-z],[x1,y1,-z],[x1,y1,z],[x1,y0,z]],(-1,0,0)),([[x0,y0,z],[x1,y0,z],[x1,y1,z],[x0,y1,z]],(0,0,-1)),([[x0,y0,-z],[x1,y0,-z],[x1,y1,-z],[x0,y1,-z]],(0,0,1))): g.quad(q,'bay',r)
# ---- no gaps: where the corner of one piece of the skin lies on the edge of its neighbour, that edge gets a corner there too. Otherwise the two drift apart as soon as the shape gets coarser, and dots of light run along the seam
def knit(names):
    k4=lambda p:tuple(np.round(p,4)); L=[OUT[n] for n in names if n in OUT]; put=0
    for r in range(6):
        E=defaultdict(int); C={}
        for o in L:
            for _,_,f in o.F:
                q=[k4(o.V[c[0]]) for c in f]
                for i in range(3): E[tuple(sorted((q[i],q[(i+1)%3])))]+=1; C[q[i]]=o.V[f[i][0]]
        B=[e for e,n in E.items() if n==1 and e[0]!=e[1]]; Q=np.array(sorted({p for e in B for p in e})); kd=cKDTree(Q); at={}
        for a,b in B:
            a_,b_=np.array(a),np.array(b); d=b_-a_; l=np.linalg.norm(d); best=None
            for i in kd.query_ball_point((a_+b_)/2,l/2+.001):
                t=(Q[i]-a_)@d/l/l; g=np.linalg.norm(Q[i]-a_-d*t); t*l>.002 and (1-t)*l>.002 and g<.0016 and (best is None or abs(t-.5)<best[0]) and (best:=(abs(t-.5),t,i))
            if best: at[(a,b)]=(best[1],tuple(Q[best[2]]))
        if not at: break
        for o in L:
            F=[]
            for a0,m,f in o.F:
                q=[k4(o.V[c[0]]) for c in f]; hit=next((i for i in range(3) if tuple(sorted((q[i],q[(i+1)%3]))) in at),None)
                if hit is None: F.append((a0,m,f)); continue
                i,j,k=hit,(hit+1)%3,(hit+2)%3; e=tuple(sorted((q[i],q[j]))); t,p=at[e]; t=t if e[0]==q[i] else 1-t; u=[f[i][c]+(f[j][c]-f[i][c])*t for c in(1,2)]; n=(o.v(C[p]),*u); F+=[(a0,m,[f[i],n,f[k]]),(a0,m,[n,f[j],f[k]])]; put+=1
            o.F=F
    print('knitted: corners put on edges',put,'rounds',r+1,'open edges left',len(B))
knit(['skin','canopy','pane','skinw','wingtipw','radarpodw','radarcap','doorC1','doorC1pane','strakew','fairingLw','fairingRw','flapbay','exhausthole','hstabw','bullet'])
knit(['doorL1'])
# ---- the source's body is a row of flat strips. Where our own corners lie on a strip (round the windows, along the doors) they come out to the round section, up to 7 mm: seen along the skin the windows had a kink at the edge of a strip
SEC=np.array([(.8432,.5597),(.8330,.7790),(.8012,.9827),(.7714,1.0744),(.7368,1.1504),(.6357,1.2881),(.5316,1.3837),(.45,1.4304),(.3685,1.4701),(.1833,1.5251),(0,1.545)])
def rounded(p):
    from scipy.interpolate import UnivariateSpline
    p=np.asarray(p,float); a0=np.arctan2(SEC[:,1]-.35,SEC[:,0]); r0=np.hypot(SEC[:,1]-.35,SEC[:,0]); m=lambda v:np.concatenate([v,(math.pi-v if v is a0 else v)[:-1][::-1]]); sp=UnivariateSpline(m(a0),m(r0),k=3,s=len(m(a0))*.0016**2)
    a=np.arctan2(p[:,1]-.35,abs(p[:,2])); r=np.hypot(p[:,1]-.35,p[:,2]); i=np.clip(np.searchsorted(a0,a)-1,0,len(a0)-2); A,B=SEC[i]-[0,.35],SEC[i+1]-[0,.35]; d=np.stack([np.cos(a),np.sin(a)],1); e=B-A; flat=(A[:,0]*e[:,1]-A[:,1]*e[:,0])/(d[:,0]*e[:,1]-d[:,1]*e[:,0])
    w=np.interp(p[:,0],[-1.05,-.85,2.95,3.1],[0,1,1,0])*np.interp(a,[a0[0],a0[1]],[0,1])*np.interp(abs(r-flat),[.012,.03],[1,0]); s=w*(sp(a)-flat); return p+np.stack([0*s,s*d[:,1],s*d[:,0]*np.sign(p[:,2])],1),s
for o in OUT.values():
    if o.F and o.n!='cabinroom': q,s=rounded(o.V); o.V=[tuple(x) for x in q]; abs(s).max()>.001 and print('rounded',o.n,'by up to %.4f, inward %.4f'%(s.max(),-s.min()))
NORM=[(rounded(q)[0],n) for q,n in NORM]
LK=[] # the corners at the two upright edges of every window that the closest model keeps, eight a side: with fewer the oval of the glass gets a bend or loses a corner
for o in(OUT['pane'],OUT['doorC1pane']):
    V=np.array(o.V)
    for c,s in SH.PANES:
        for e in(-1,1):
            q=V[(V[:,2]*s>.4)&(abs(V[:,0]-c-e*SH.PHW)<.004)&(abs(V[:,1]-SH.PCY)<SH.PHH+.02)]
            if len(q): LK+=[q[abs(q[:,1]-y).argmin()] for y in np.linspace(q[:,1].min(),q[:,1].max(),8)]
LK=np.array(LK); LK[:,0]=warp(LK[:,0]); np.save(H+'xml/pc12_lock.npy',LK); print('window corners kept',len(LK))
def dump():
    f=open(H+'xml/pc12.ac','w'); f.write('AC3Db\n')
    for n,c in MATS: f.write('MATERIAL "%s" rgb %.3f %.3f %.3f  amb 1 1 1  emis 0 0 0  spec 0.2 0.2 0.2  shi 10  trans 0\n'%(n,*c))
    L=[o for o in OUT.values() if o.F]; f.write('OBJECT world\nkids %d\n'%len(L))
    for o in L:
        f.write('OBJECT poly\nname "%s"\n'%o.n+('texture "%s"\n'%o.tex if o.tex else '')+'crease %.1f\nnumvert %d\n'%(o.cr,len(o.V))); f.writelines('%.5f %.5f %.5f\n'%(warp(v[0]),v[1],v[2]) for v in o.V); f.write('numsurf %d\n'%len(o.F))
        for a,m,r in o.F: f.write('SURF 0x%x\nmat %d\nrefs %d\n'%(0x10|a,m,len(r))); f.writelines('%d %.6f %.6f\n'%q for q in r)
        f.write('kids 0\n')
    f.close(); V=np.concatenate([o.V for o in L]); V[:,0]=warp(V[:,0]); print('objects',len(L),'triangles',sum(len(o.F) for o in L),'from',V.min(0).round(3),'to',V.max(0).round(3)); print({o.n:len(o.F) for o in L})
dump(); q,n=(np.concatenate([a[i] for a in NORM]) for i in(0,1)); q=np.stack([warp(q[:,0]),q[:,1],q[:,2]],1); np.savez(H+'xml/pc12_normals.npz',p=np.stack([q[:,0],-q[:,2],q[:,1]],1),n=np.stack([n[:,0],-n[:,2],n[:,1]],1)) # full2.py wants x back, y right, z up
# ---- movements
an=[]
def one(kind,names,prop,ent,cen,ax): an.append('<animation><type>%s</type>'%kind+''.join('<object-name>%s</object-name>'%n for n in names)+'<property>%s</property><interpolation>'%prop+''.join('<entry><ind>%.4f</ind><dep>%.3f</dep></entry>'%e for e in ent)+'</interpolation><center><x-m>%.4f</x-m><y-m>%.4f</y-m><z-m>%.4f</z-m></center><axis><x>%.5f</x><y>%.5f</y><z>%.5f</z></axis></animation>'%(warp(cen[0]),-cen[2],cen[1],ax[0],-ax[2],ax[1]))
rot=lambda n,p,e,c,a:one('rotate',n,p,e,c,a) # centre and axis here in the axes of the .ac file
P_=lambda i:'gear/gear[%d]/position-norm'%i
rot([n for n in OUT if n.startswith('doorL1')],'door/L1',[(0,0),(1,AL)],HL,(1,0,0)); rot([n for n in OUT if n.startswith('doorC1')],'door/C1',[(0,0),(1,-AC)],HC,(1,0,0))
for n,A_,B_,T1,T2 in STR_: # the second arm goes with the door and turns about its joint there
    p='door/'+n[:-1]; rot([n+'A'],p+'A',T1,A_,(1,0,0)); al=AL if 'L' in n else -AC; rot([n+'B'],p+'B',[(0,0),(1,al)],HL if 'L' in n else HC,(1,0,0)); rot([n+'B'],p+'B',T2,B_,(1,0,0))
NF=(-2.9212,-.1849,0); rot(['gearF','gearFs','gearFlamp','wheelF','wheelFhub'],P_(0),[(0,-115),(1,0)],NF,(0,0,-1))
for s,a in((1,'L'),(-1,'R')): rot(['geardoorF'+a,'geardoorF%sin'%a],P_(0),[(0,0),(.12,90),(1,90)],(-2.3445,-.28305,s*.18893),(-1.30405*1,.00767,0)) if s>0 else rot(['geardoorF'+a,'geardoorF%sin'%a],P_(0),[(0,0),(.12,90),(1,90)],(-2.3445,-.28305,s*.18893),(1.30405,-.00767,0))
# the folding stay of the nose leg: joint on the leg, elbow, joint on the aircraft
J0,J1,J2=np.array([-2.893,-.468]),np.array([-2.733,-.385]),np.array([-2.412,-.145]); l1,l2=np.linalg.norm(J1-J0),np.linalg.norm(J2-J1); T1,T2,T3=[],[],[]; Q0,Q1=np.array([-2.92,-.325]),np.array([-2.482,-.048])
deg=lambda v:math.degrees(math.atan2(v[1],v[0])); wrap=lambda a:(a+180)%360-180; prev=None
def swing(p,a): t=math.radians(a); d=np.asarray(p)-np.array(NF[:2]); return np.array(NF[:2])+np.array([d[0]*math.cos(t)-d[1]*math.sin(t),d[0]*math.sin(t)+d[1]*math.cos(t)])
for u in np.linspace(1,0,41): # u: 1 down, 0 up
    a=115*(1-u); p=swing(J0,a); d=J2-p; L=np.linalg.norm(d); L_=min(max(L,abs(l1-l2)+1e-4),l1+l2-1e-4); c=(l1*l1+L_*L_-l2*l2)/(2*l1*L_); b=math.acos(max(-1,min(1,c))); e=[deg(d)+math.degrees(s*b) for s in(1,-1)]
    if prev is None: s_=min((0,1),key=lambda i:abs(wrap(e[i]-deg(J1-J0))))
    e=e[s_]; prev=e; j=p+l1*np.array([math.cos(math.radians(e)),math.sin(math.radians(e))]); T1.append((u,wrap(e-deg(J1-J0)-a))); T2.append((u,wrap(deg(j-J2)-deg(J1-J2)))); q=swing(Q0,a); T3.append((u,wrap(deg(q-Q1)-deg(Q0-Q1))))
rot(['linkF1'],P_(0),[(0,-115),(1,0)],NF,(0,0,-1)); rot(['linkF1'],P_(0),[(u,-t) for u,t in T1[::-1]],(*J0,0),(0,0,-1)); rot(['linkF2'],P_(0),[(u,-t) for u,t in T2[::-1]],(*J2,0),(0,0,-1)); rot(['linkF3'],P_(0),[(u,-t) for u,t in T3[::-1]],(*Q1,0),(0,0,-1))
for i,s,a in((1,1,'L'),(2,-1,'R')):
    ax=np.array([.926,.1035,0]); c=np.array([.39,-.0533,s*2.2679]); rot(['gear'+a,'gear%slamp'%a,'wheel'+a,'wheel%shub'%a,'brace%sA'%a],P_(i),[(0,83*s),(1,0)],c,ax)
    rot(['geardoor%sw'%a,'geardoor%sin'%a],P_(i),[(0,0),(1,-90*s)],(.397,-.1165,s*2.3871),(.4504,.0273,0))
    PA,PB=np.array([-.3976,s*2.2519]),np.array([-.1355,s*1.6410]); T5,T6=[],[] # up, left
    for u in np.linspace(0,1,21): # the stay slides together; both halves stay in line
        t=math.radians(83*(1-u))*s; d=PA-c[1:]; q=c[1:]+np.array([d[0]*math.cos(t)-d[1]*math.sin(t)*0,0])*0+np.array([d[0]*math.cos(t)-d[1]*math.sin(t),d[0]*math.sin(t)+d[1]*math.cos(t)]); an_=lambda v:math.degrees(math.atan2(v[1],v[0])); w0=an_(PB-PA); w1=an_(PB-q); T6.append((u,wrap(w1-w0))); T5.append((u,wrap(w1-w0-math.degrees(t))))
    rot(['brace%sA'%a],P_(i),[(u,t) for u,t in T5],(.1419,PA[0],PA[1]),(1,0,0)); rot(['brace%sB'%a],P_(i),[(u,t) for u,t in T6],(.0757,PB[0],PB[1]),(1,0,0))
open(H+'xml/pc12.xml','w').write('<?xml version="1.0"?>\n<PropertyList>\n'+'\n'.join(an)+'\n</PropertyList>\n')
