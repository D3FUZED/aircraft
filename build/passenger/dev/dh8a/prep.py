# usage: prep.py   -> xml/dh8a.ac, xml/dh8a.xml, dev/dh8a/lines.json
# De Havilland Canada DHC-8-100 from the free model of FlightGear's collection (fgaddon, trunk/Aircraft/DHC-8, GPL 2 or later), as the two patrol aircraft of the Netherlands Coastguard fly it.
# Brought to the maker's measures: standing on its springs, a lower fin, a new round middle of the body with closed windows and doors cut to the maker's sizes, new wheels, black rubber on the leading edges, and the radar, the camera and the aerials of the patrol aircraft.
# Axes of the .ac file: x back, y up, z left. Of the movements (FlightGear): x back, y right, z up.
import sys,re,json,math,numpy as np,bpy
from mathutils import Vector
from mathutils.geometry import tessellate_polygon
H='/work/'; sys.path.insert(0,H); sys.path.insert(0,H+'dev/dh8a')
from acn import parse
from sheet import finto,FWD,nose_glass
SRC='/work/originals/flightgear/fgaddon/Aircraft/DHC-8/Models/'; A,ma=parse(SRC+'DH8B.ac'); D={o['name']:o for o in A}
TEX,TEXW,TEXE,TEXS='dh8a.png','dh8a_wing.png','dh8a_eng.png','dh8a_small.png' # the last one: glass, hubs and lamps (small.py)
MATS=[('white',(.93,.94,.95)),('boot',(.165,.161,.156)),('metal',(.70,.71,.73)),('bay',(.20,.21,.22)),('tyre',(.125,.12,.12)),('steel',(.60,.62,.64)),('dark',(.10,.10,.10)),('leg',(.80,.81,.82)),('lining',(.80,.78,.74)),('step',(.36,.37,.39)),('hot',(.30,.28,.27)),
 ('radome',(.150,.145,.138)),('spin',(.235,.228,.218)),('spin2',(.29,.272,.255)),('eye',(.11,.112,.11)),('grey',(.55,.57,.59)),('rubber',(.160,.155,.148)),('gasket',(.115,.112,.108)),('cam',(.66,.67,.68)),('cam2',(.535,.542,.538)),('yellow',(.86,.57,.09)),('label',(.68,.71,.10)),('smoke',(.27,.258,.243)),('seal',(.76,.75,.72)),('duct',(.33,.33,.33)),('trough',(.42,.40,.375)),('pit',(.075,.062,.055)),('joint',(.70,.76,.71)),('bright',(.78,.79,.80)),('rust',(.36,.20,.13)),('redlamp',(.85,.10,.07)),('greenlamp',(.06,.62,.30)),('small',(1,1,1))]; MI={n:i for i,(n,_) in enumerate(MATS)}
GROUND=-1.86; FIN=lambda y:np.where(y>1.2,1.2+(y-1.2)*((GROUND+7.49-1.2)/(5.7723-1.2)),y) # the source's fin is 14 cm too high above the ground
D['fuselage']['V']=[(x,y-.062*math.exp(-((x+5.045)/.22)**2)*min(1,max(0,(y-.84)/.2)),z) for x,y,z in D['fuselage']['V']] # the roof behind the windscreen stood 6 cm too high (measured against the outline on a photo)
cone=lambda x:11.69+(x-11.69)*(1-FWD['cone']/1.41) if x>11.69 else x # the tail's end
for n in('fuselage','fuselage.int'): D[n]['V']=[(cone(x),y,z) for x,y,z in D[n]['V']]
def pane_(x,y,z): # the side windows of the cockpit begin .05 further forward than in the source and reach .02 lower (measured on two photos): the post beside the windscreen gets narrower
    S,H_,s=x+7.675,y+1.86,1 if z>0 else -1; q=np.array([S,H_,abs(z)])
    if 2.36<S<3.6 and abs(z)>.5: k=.02*min(1,max(0,(H_-2.15)/.10))*min(1,max(0,(2.345-H_)/.045)); q+=[0,-k,.4*k]
    for a,d in(((2.429,2.270,.946),(-.045,-.001,-.034)),((2.415,2.246,.954),(-.045,-.001,-.034)),((2.817,2.722,.783),(-.030,0,-.026)),((2.825,2.731,.778),(-.030,0,-.026)),((2.833,2.743,.773),(-.030,0,-.026))):
        if np.linalg.norm(np.array([S,H_,abs(z)])-a)<.004: q+=d
    return q[0]-7.675,q[1]-1.86,q[2]*s
for n in('fuselage','windows'): D[n]['V']=[tuple(float(v) for v in pane_(*p)) for p in D[n]['V']]
for n in('vstab','fore.rudder','aft.rudder'): D[n]['V']=[(float(finto(x,FIN(y))),float(FIN(y)),z) for x,y,z in D[n]['V']]
for n in('hstab','elevator','elevator.spring.tab','elevator.trim.tab'): D[n]['V']=[(x-FWD['tail'],float(FIN(y)),z+(.10*(1 if z>0 else -1) if 3.43<abs(z)<3.47 and n in('hstab','elevator') else 0)) for x,y,z in D[n]['V']] # the slot beside the elevator's horn is .10 further out
class Obj:
    def __init__(s,n,tex): s.n,s.tex=n,tex; s.V=[]; s.F=[]; s.at={}
    def v(s,p):
        k=tuple(np.round(p,5))
        if k not in s.at: s.at[k]=len(s.V); s.V.append(tuple(map(float,p)))
        return s.at[k]
    def add(s,P,U,m='white',two=0):
        if U is None: U=[(0,0)]*3
        s.F.append((0x20 if two else 0,MI[m],[(s.v(p),float(u[0]),float(u[1])) for p,u in zip(P,U)]))
    def quad(s,q,m,ref): # plain four corners, seen from the side of `ref`
        q=[np.array(x,float) for x in q]; n=np.cross(q[2]-q[0],q[3]-q[1]); q=q if n@np.array(ref,float)>=0 else q[::-1]
        for t in((0,1,2),(0,2,3)):
            if np.linalg.norm(np.cross(q[t[1]]-q[t[0]],q[t[2]]-q[t[0]]))>1e-9: s.add([q[i] for i in t],None,m)
OUT={}
def ob(n,tex=''): return OUT.setdefault(n,Obj(n,tex))
def fill(P): # triangles of a flat outline with any number of corners
    P=np.array(P,float)
    if len(P)==3: return [(0,1,2)]
    v=[Vector(p) for p in P]; n=np.array(sum((v[i].cross(v[(i+1)%len(v)]) for i in range(len(v))),Vector())); R=[]
    for t in tessellate_polygon([v]): k=np.cross(P[t[1]]-P[t[0]],P[t[2]]-P[t[0]]); R.append(tuple(t) if k@n>=0 else tuple(t[::-1]))
    return R
def tris(o):
    V=np.array(o['V'],float)
    for a,m,r in o['S']:
        if len(r)<3 or a&15: continue
        for t in fill([V[q[0]] for q in r]):
            i=[r[k][0] for k in t]
            if len(set(i))==3: yield a,V[i]
def slices(T,xs): # lowest, highest and widest point of the skin at each x
    P=np.array(T); r=[]
    for x in xs:
        q=P[(P[:,:,0].min(1)<=x)&(P[:,:,0].max(1)>=x)]; pts=[]
        for i in range(3):
            a,b=q[:,i],q[:,(i+1)%3]; h=(a[:,0]-x)*(b[:,0]-x)<=0; a,b=a[h],b[h]; d=b[:,0]-a[:,0]; t=np.where(abs(d)>1e-9,(x-a[:,0])/np.where(abs(d)>1e-9,d,1),0)[:,None]; pts.append(a+(b-a)*t)
        q=np.concatenate(pts); r.append((q[:,1].min(),q[:,1].max(),abs(q[:,2]).max()))
    return np.array(r)
# ---- the lines through the middle of the body and of an engine: the picture is unrolled around them
FU=[P for n in('fuselage','windows') for _,P in tris(D[n])]; xb=np.unique(np.round(np.concatenate([[-7.675,-7.66,-7.61,-7.55,-7.44,-7.33,-7.21,-7.09],np.arange(-7,-3.8,.2),[-3.89,2.74,4.02,4.58,4.95,5.49,6.26,7.41,9.08,11.69,*(cone(q) for q in(11.92,12.25,12.49,12.9))]]),3)); s_=slices(FU,xb)
from mathutils.bvhtree import BVHTree
HOLE={tuple(np.round(p,3)) for p in D['engines.int']['V'] if p[0]>3} # the open end of each engine's cover moves to where the real exhaust ends (measured on photos), and the cover goes with it
def end_(p):
    if tuple(np.round(p,3)) not in HOLE or p[0]<3.5: return p
    k,w=(p[0]+7.675-11.905)*1.03/1.43/.53,(abs(p[2])-3.9397)*1.02/.247; r=.965/(abs(k)**2.6+abs(w)**2.6)**(1/2.6); S=12.0+k*r*.53; s=1 if p[2]>0 else -1; return (S-7.675,3.315-(S-11.47)*.4387-1.86-.006,s*(3.9547+w*r*.247)) # the same oval as the black rim, so that no white corner looks into the pipe
D['engines']['V']=[end_(p) for p in D['engines']['V']]
# the source's engine cover is too deep below, most of all towards its end, and the end is 8 cm too long (its outline laid over six photos, less what the wing bends up in flight)
RAW=BVHTree.FromPolygons([tuple(p) for T_ in [[P for _,P in tris(D['engines']) if P[:,2].mean()>0]]+[[P for _,P in tris(D['geardoorL%d'%i])] for i in range(1,7)] for P in T_ for p in P],[(3*i,3*i+1,3*i+2) for i in range(sum(sum(1 for _ in tris(D[n]) if n[0]=='g' or _[1][:,2].mean()>0) for n in ['engines']+['geardoorL%d'%i for i in range(1,7)]))])
def cover_(p):
    S,H_=p[0]+7.675,p[1]+1.86
    if S<6.9 or H_>2.85: return p
    h=RAW.ray_cast(Vector((min(p[0],5.05),-1,3.9547)),Vector((0,1,0)),4)[0]; b=h[1]+1.86 if h else 2.3; t=min(1,max(0,(2.55-H_)/(2.55-min(b,2.45)))); x=S-max(0,S-12.1)*.12*min(1,(2.85-H_)/.2)
    return (x-7.675,p[1]+t*np.interp(S,[6.9,8.15,9.5,10.6,11.6,12.05,12.4,12.65,12.78],[0,.045,.06,.07,.10,.115,.125,.13,.04]),p[2])
D['engines']['V']=[cover_(p) for p in D['engines']['V']]
for n in 'LR': # the joints between the doors, too, stand where the photos show them
    for i in range(1,7): D['geardoor%s%d'%(n,i)]['V']=[cover_((x-.083 if abs(x-2.293)<.012 else x-.051 if abs(x-2.961)<.012 else x,y,z)) for x,y,z in D['geardoor%s%d'%(n,i)]['V']]
EN=[P for _,P in tris(D['engines']) if P[:,2].mean()>0]; xe=np.array([-1.15,-1.0,-.84,-.68,-.14,.47,1.24,2.3,2.96,3.5,3.95,4.3,4.62,4.83,4.99]); e_=slices([P-np.array([0,0,3.9547]) for P in EN],xe)
ln=lambda x,s:dict(x=x.round(4).tolist(),c=((s[:,0]+s[:,1])/2).round(4).tolist(),h=((s[:,1]-s[:,0])/2).round(4).tolist(),w=np.maximum(s[:,2],.02).round(4).tolist())
json.dump(dict(body=ln(xb,s_),eng=ln(xe,e_)),open(H+'dev/dh8a/lines.json','w'))
from sheet import Sheet,small; SH=Sheet()
def skin(o,P,m='white'): o.add(P,SH.bodyuv(np.array(P)),m)
# ---- the round middle of the body, from ring to ring, 64 corners each. The windows of the source are left out (they are painted), the doors are cut to the maker's sizes
V=np.concatenate([np.array(D[n]['V'],float) for n in('fuselage','doorC')])
def ring(x): # one side of a ring, from the keel to the crown
    P=np.unique(np.round(V[abs(V[:,0]-x)<.006],5),axis=0); return P[P[:,2]>-1e-3]
def half(x,T): # the ring at the given turns around the middle
    P=ring(x); c,h=(P[:,1].min()+P[:,1].max())/2,np.ptp(P[:,1])/2; w=P[:,2].max(); t=np.arctan2((P[:,1]-c)/h,P[:,2]/w); o=np.argsort(t); return np.stack([np.interp(T,t[o],P[o,1]),np.interp(T,t[o],P[o,2])],1)
P=ring(4.95); c_,h_=(P[:,1].min()+P[:,1].max())/2,np.ptp(P[:,1])/2; TH=np.sort(np.arctan2((P[:,1]-c_)/h_,P[:,2]/P[:,2].max())); assert len(TH)==33
def exact(x): P=ring(x); assert len(P)==33,len(P); return P[np.argsort(P[:,1])][:,1:]
R0,R1=exact(-3.89),exact(9.08); true=lambda x:float(np.round(ring(x)[:,0],5).mean()); X=[-3.89,2.74,4.02,4.58,4.95,5.49,6.21,7.41,9.08]; RG=[R0]+[half(x,TH) for x in X[1:-1]]+[R1]; RG[1]=R0+(RG[1]-R0)*((2.50+3.89)/(2.74+3.89)); X[1]=2.50 # the second ring steps forward, clear of a window
RG[4]=RG[3]+(RG[4]-RG[3])*((4.93-4.58)/(4.95-4.58)); X[4]=4.93; RG[6]=RG[6]+(RG[7]-RG[6])*((6.26-6.21)/(7.41-6.21)); X[6]=6.26 # two rings step aside for the baggage door
X[0],X[-1]=true(-3.89),true(9.08); print('rings at',X[0],X[-1])
for r in RG: r[0,1]=r[-1,1]=0
for r in RG[1:-1]: r[:,1]=np.maximum(r[:,1],0)
class Hole: # a door with round corners in the side view, x and y of the source
    def __init__(s,x0,x1,y0,y1,r,mid,panels):
        s.x0,s.x1,s.y0,s.y1,s.mid,s.panels=x0,x1,y0,y1,mid,panels; a=np.linspace(0,math.pi/2,7); L=[(x0+r-r*math.cos(t),y0+r-r*math.sin(t)) for t in a[::-1]]+[(x0+r-r*math.cos(t),y1-r+r*math.sin(t)) for t in a]; s.L=np.array(L); s.R=np.array([(x1-(x-x0),y) for x,y in L]) # left and right half, from below to above
HL1=Hole(-3.115,-2.353,-.80,.88,.17,-2.734,[0]); HC1=Hole(4.96,6.23,-.72,.80,.17,5.49,[4,5]) # the maker: .762 wide and 1.65 high; 1.27 x 1.52
def tok(i,x,y): # which strip a height is on, at x between ring i and the next
    t=(x-X[i])/(X[i+1]-X[i]); q=RG[i][:,0]*(1-t)+RG[i+1][:,0]*t; return float(np.interp(y,q,np.arange(33)))
def pos(i,x,k,s): t=(x-X[i])/(X[i+1]-X[i]); j=min(int(k),31); f=k-j; a=RG[i][j]*(1-f)+RG[i][j+1]*f; b=RG[i+1][j]*(1-f)+RG[i+1][j+1]*f; q=a*(1-t)+b*t; return np.array([x,q[0],s*q[1]])
sk=ob('fuselageskin',TEX); LEAF={'L1':[],'C1':[]}
def cell(o,i,poly,s,keep=None): # outline in (x, strip) -> skin
    P=[]
    for x,k in poly:
        p=pos(i,x,k,s)
        if not P or np.linalg.norm(p-P[-1])>1e-4: P.append(p)
    if len(P)>1 and np.linalg.norm(P[0]-P[-1])<1e-4: P.pop()
    if len(P)<3: return
    F2=np.array([(x,k*.13,0) for x,k in poly]) if len(P)==len(poly) else np.array([(p[0],p[1],0) for p in P])
    for t in fill(F2):
        q=np.array([P[a] for a in t]); n=np.cross(q[1]-q[0],q[2]-q[0]); 
        if np.linalg.norm(n)<1e-8: continue
        m=q.mean(0)-np.array([0,SH.body.at(q[:,0].mean())[0],0]); q=q if n@np.array([0,m[1],m[2]])>0 else q[::-1]
        if keep is None: skin(o,q)
        else: keep.append(q)
from mathutils.geometry import delaunay_2d_cdt
GL=[('look',6.515,2.05,.37,.46,.05),('win',8.12,2.13,.26,.36,.09),('win',8.90,2.13,.26,.36,.09),('win',10.39,2.13,.26,.36,.09),('win',11.52,2.13,.26,.36,.09)]; GLR=[('win2',5.28,2.13,.26,.36,.09)] # the clear panes: place in the small picture, metres behind the nose, height of the middle, size, round corners. The other four on each side are covered (paint.py)
def pane(n,xs,y,w,h,r,k=3): x,y=xs-7.675,y+GROUND; a=np.linspace(0,math.pi/2,k+1); return [(x+sx*(w/2-r+r*math.cos(t if sx*sy>0 else math.pi/2-t)),y+sy*(h/2-r+r*math.sin(t if sx*sy>0 else math.pi/2-t))) for sx,sy in((1,1),(-1,1),(-1,-1),(1,-1)) for t in a]
def cut(i,hs,ws,s): # a panel with a door, or a part of one, and windows in it: the outlines are laid over the 32 strips
    a,b=X[i],X[i+1]; Q=[]
    for nm,h in hs: L,R=h.L.tolist(),h.R.tolist(); Q.append((nm,L+R[::-1] if len(h.panels)==1 else ([(h.mid,h.y0)]+(L if i==h.panels[0] else R)+[(h.mid,h.y1)])))
    Q+=[(w,pane(*w)) for w in ws]
    K=.12; V2=[Vector((x,k*K)) for k in range(33) for x in(a,b)]; F2=[[2*k,2*k+1,2*k+3,2*k+2] for k in range(32)]
    for _,q in Q:
        q=[Vector((x,tok(i,x,y)*K)) for x,y in q]
        if sum(q[k-1].x*q[k].y-q[k].x*q[k-1].y for k in range(len(q)))<0: q=q[::-1]
        F2.append(list(range(len(V2),len(V2)+len(q)))); V2+=q
    v,_,f,_,_,of=delaunay_2d_cdt(V2,[],F2,1,1e-5,True)
    for t,o in zip(f,of):
        k_=max(o); nm=Q[k_-32][0] if k_>=32 else None; got=None if nm is None else LEAF[nm] if isinstance(nm,str) else []; cell(sk,i,[(v[k].x,min(32,v[k].y/K)) for k in t],s,got)
        if nm is not None and not isinstance(nm,str): # glass: its own piece, with the small picture on it
            for q in got: ob('panes',TEXS).add(q,[small(nm[0],(p[0]+7.675-nm[1])/nm[3]+.5,(p[1]-GROUND-nm[2])/nm[4]+.5) for p in q],'small')
for i in range(len(X)-1):
    a,b=X[i],X[i+1]
    for s in(1,-1):
        hs=[(n,h) for h,n in((HL1,'L1'),(HC1,'C1')) if s>0 and i in h.panels]; ws=[w for w in GL+(GLR if s<0 else []) if a<w[1]-7.675<b]
        if hs or ws: cut(i,hs,ws,s); continue
        for j in range(32): cell(sk,i,[(a,j),(b,j),(b,j+1),(a,j+1)],s)
TIP=[-7.68,-7.66,-7.61,-7.44,-7.21]; tip=[]; NOSE=[] # the tip of the nose has more rings than anybody sees: two are left out
for _,P in tris(D['fuselage']): # nose and tail as they were
    if P[:,0].max()<-7.205: tip.append(P); continue
    if P[:,0].max()<=-3.885: NOSE.append(P)
    elif P[:,0].min()>=9.075: skin(sk,P)
# the roof of the cockpit was angular: the edges there are cut in two, and their middles are lifted onto the curve that the directions of the corners ask for
k_=lambda p:tuple(np.round(p,4)); NN={}; ED_={}; HOT=set(); eg=lambda a,b:frozenset((k_(a),k_(b)))
for P in NOSE:
    n=np.cross(P[1]-P[0],P[2]-P[0]); hot=P[:,1].mean()>.815 and P[:,0].mean()>-5.9
    for i in range(3):
        NN[k_(P[i])]=NN.get(k_(P[i]),0)+n; e=eg(P[i],P[(i+1)%3]); ED_[e]=ED_.get(e,0)+1
        if hot: HOT.add(e)
HOT={e for e in HOT if ED_[e]==2} # not the edges of the windows, nor the joint with the rings behind
def half_(a,b): n0,n1=(NN[k_(p)]/np.linalg.norm(NN[k_(p)]) for p in(a,b)); return (a+b)/2-(n0*((b-a)@n0)+n1*((a-b)@n1))/8
for P in NOSE:
    h=[eg(P[i],P[(i+1)%3]) in HOT for i in range(3)]; n=sum(h); M_=[half_(P[i],P[(i+1)%3]) if h[i] else None for i in range(3)]
    if n==0: T_=[P]
    elif n==3: T_=[(P[0],M_[0],M_[2]),(M_[0],P[1],M_[1]),(M_[2],M_[1],P[2]),(M_[0],M_[1],M_[2])]
    else:
        r=next(i for i in range(3) if h[i] and not (n==2 and h[i-1])); a,b,c=(P[(r+q)%3] for q in range(3)); m=M_[r] # a-b is cut, and b-c too when there are two
        if n==1: T_=[(a,m,c),(m,b,c)]
        else: m2=M_[(r+1)%3]; T_=[(m,b,m2),(a,m,m2),(a,m2,c)]
    for t in T_: skin(sk,np.array(t))
Q=np.unique(np.round(np.array(tip).reshape(-1,3),5),axis=0); rows=[]
for x in TIP: q=Q[abs(Q[:,0]-x)<.012]; c=(q[:,1].min()+q[:,1].max())/2; q=q[np.hypot(q[:,1]-c,q[:,2])>.02]; q=q[np.argsort(np.arctan2(q[:,1]-c,q[:,2]))]; assert len(q)==64,(x,len(q)); rows.append(q)
for a,b in zip(rows,rows[1:]):
    for k in range(64):
        for t in((a[k],a[(k+1)%64],b[(k+1)%64]),(a[k],b[(k+1)%64],b[k])):
            t=np.array(t); m=t.mean(0)-np.array([-6.9,-.65,0]); n=np.cross(t[1]-t[0],t[2]-t[0]); skin(sk,t if n@m>0 else t[::-1])
c=np.array([-7.684,rows[0][:,1].mean(),0])
for k in range(64): t=np.array([c,rows[0][k],rows[0][(k+1)%64]]); n=np.cross(t[1]-t[0],t[2]-t[0]); skin(sk,t if n[0]<0 else t[::-1])
# ---- the doors: outside, a lining 5 cm further in, and the edge between them
def leaf(n,T,dep,lin):
    g=ob('door'+n,TEX); w=ob('door'+n+'in'); E={}; k=lambda p:tuple(np.round(p,4)); N={}
    for q in T:
        m=np.cross(q[1]-q[0],q[2]-q[0])
        for p in q: N[k(p)]=N.get(k(p),0)+m
    inn=lambda p:p-N[k(p)]/np.linalg.norm(N[k(p)])*dep
    for q in T:
        skin(g,q); w.add([inn(p) for p in q[::-1]],None,lin)
        for a in range(3):
            e=(k(q[a]),k(q[(a+1)%3]))
            if e[::-1] in E: E.pop(e[::-1])
            else: E[e]=(q[a],q[(a+1)%3])
    for a,b in E.values(): w.add([a,inn(b),b],None,'grey'); w.add([a,inn(a),inn(b)],None,'grey')
leaf('L1',LEAF['L1'],.05,'lining'); leaf('C1',LEAF['C1'],.05,'lining')
# the steps are the source's own; they are drawn as they stand outside, and folded in with the door
HX,HY,HZ=-2.73,-.969244,.821214; OPEN=108.; ca,sa=math.cos(math.radians(OPEN)),math.sin(math.radians(OPEN))
def fold(P): P=np.array(P,float); y,z=P[:,1]-HY,P[:,2]-HZ; return np.stack([P[:,0],HY+y*ca+z*sa,HZ-y*sa+z*ca],1) # from outside to the closed door
cd,sd=math.cos(math.radians(114.3-OPEN)),math.sin(math.radians(114.3-OPEN)) # the source opens it to 114.3 degrees, and the bulge of the door then lies in the ground
def lift(P): P=np.array(P,float); y,z=P[:,1]-HY,P[:,2]-HZ; return np.stack([P[:,0],HY+y*cd+z*sd,HZ-y*sd+z*cd],1)
def unfold(P): P=np.array(P,float); y,z=P[:,1]-HY,P[:,2]-HZ; return np.stack([P[:,0],HY+y*ca-z*sa,HZ+y*sa+z*ca],1)
LQ=np.array([unfold(q) for q in LEAF['L1']]).reshape(-1,3); o_=np.argsort(LQ[:,2]); lz,ly=LQ[o_,2],LQ[o_,1] # the open leaf from the side: its upper face is what the steps stand on
g=ob('doorL1steps'); st=D['stairs']; VS=np.array(st['V'],float); pr=list(range(len(VS)))
def fnd(i):
    while pr[i]!=i: i=pr[i]
    return i
for a,m,r in st['S']:
    for q in r[1:]: pr[fnd(q[0])]=fnd(r[0][0])
gr={}
for a,m,r in st['S']: gr.setdefault(fnd(r[0][0]),[]).append((a,m,r))
for S in gr.values():
    P=VS[sorted({q[0] for a,m,r in S for q in r})]; tr=np.ptp(P[:,0])>.4; c_=P.mean(0)[None]; up_=(lift(c_)-c_)[0] # a tread stays level, the cheeks turn with the door
    if np.ptp(P[:,1])>.8 and np.ptp(P[:,0])<.05 and len(S)<40 or np.ptp(P[:,0])>.4: # the two cheeks and the treads
        for a,m,r in S:
            for t in fill([VS[q[0]] for q in r]):
                q=VS[[r[i][0] for i in t]].copy(); q=q+up_ if tr else lift(q); n=np.cross(q[1]-q[0],q[2]-q[0]); q[:,1]=np.maximum(q[:,1],np.interp(q[:,2],lz,ly)+.055); g.add(fold(q),None,'step' if np.ptp(P[:,0])>.4 and abs(n[1])>.6*np.linalg.norm(n) else 'leg')
def tube(g,pts,r,m,n=6,caps=True): # a round bar through the points
    pts=[np.array(p,float) for p in pts]; R=[]
    for i,p in enumerate(pts):
        d=pts[min(i+1,len(pts)-1)]-pts[max(i-1,0)]; d/=np.linalg.norm(d); e=np.cross(d,[1.,0,0]) if abs(d[0])<.8 else np.cross(d,[0,1.,0]); e/=np.linalg.norm(e); f=np.cross(d,e); rr=r if np.isscalar(r) else r[i]; R.append([p+(e*math.cos(t)+f*math.sin(t))*rr for t in np.linspace(0,2*math.pi,n,endpoint=False)])
    for i in range(len(R)-1):
        for k in range(n): q=[R[i][k],R[i][(k+1)%n],R[i+1][(k+1)%n],R[i+1][k]]; g.quad(q,m,sum(q)/4-(pts[i]+pts[i+1])/2)
    if caps:
        for q,d in((R[0],pts[0]-pts[1]),(R[-1],pts[-1]-pts[-2])):
            for k in range(1,n-1): t=[q[0],q[k],q[k+1]]; t=t if np.cross(t[1]-t[0],t[2]-t[0])@d>0 else t[::-1]; g.add(t,None,m)
rl=ob('doorL1rail')
for x in(-3.075,-2.395): tube(rl,fold(lift([(x,-1.25,1.77),(x,-.88,2.22),(x,-.80,2.235),(x,-.03,1.37)])),.014,'steel',5)
# ---- the nose: windscreen, wells, tail pipe
SCR=[]
for a,P in tris(D['windows']):
    if P[:,0].mean()<-4 and P[:,1].mean()>.2: SCR.append(P)
for a,P in tris(D['fuselage.int']): ob('nosebay' if P[:,0].mean()<0 else 'endcone').add(P,None,'bay' if P[:,0].mean()<0 else 'dark')
# ---- wings, tail. The rubber on the leading edges is cut out of the skin, so that its edge stays sharp
def cutat(P,f): # one triangle on both sides of a line: (outside, inside)
    h=np.array([f(p) for p in P]); 
    if (h>=0).all(): return [P],[]
    if (h<=0).all(): return [],[P]
    A_,B_=[],[]
    for i in range(3):
        p,q,hp,hq=P[i],P[(i+1)%3],h[i],h[(i+1)%3]; (A_ if hp>=0 else B_).append(p)
        if hp==0: B_.append(p)
        if hp*hq<0: x=(p+(q-p)*(hp/(hp-hq))) if tuple(p)<tuple(q) else (q+(p-q)*(hq/(hq-hp))); A_.append(x); B_.append(x)
    fan=lambda L:[np.array([L[0],L[k],L[k+1]]) for k in range(1,len(L)-1)]; return fan(A_),fan(B_)
def boots(P,F_): # F_: lines; inside all of them is rubber
    out=[]; ins=[P]
    for f in F_:
        nx=[]
        for q in ins: a,b=cutat(q,f); out+=a; nx+=b
        ins=nx
    return out,ins
def thin(T,ratio): # fewer triangles for small round parts
    me=bpy.data.meshes.new('t'); V_={}; F_=[]
    for q in T: F_.append([V_.setdefault(tuple(np.round(p,5)),len(V_)) for p in q])
    me.from_pydata(list(V_),[],F_); o=bpy.data.objects.new('t',me); bpy.context.scene.collection.objects.link(o); m=o.modifiers.new('d','DECIMATE'); m.ratio=ratio; e=o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); e.calc_loop_triangles(); R=[np.array([e.vertices[i].co[:] for i in t.vertices]) for t in e.loop_triangles]; bpy.data.objects.remove(o); return R
# ---- the panes of the cockpit: cut off below the row of screws, a line of black rubber around each, and glass with the small picture
def kinds(T): # connected pieces
    id_,up_2={},[]
    def top(i):
        while up_2[i]!=i: i=up_2[i]
        return i
    for q in T:
        v=[id_.setdefault(tuple(np.round(p,4)),len(id_)) for p in q]
        while len(up_2)<len(id_): up_2.append(len(up_2))
        for a in v[1:]: up_2[top(a)]=top(v[0])
    G_={}
    for q in T: G_.setdefault(top(id_[tuple(np.round(q[0],4))]),[]).append(q)
    return list(G_.values())
for C in kinds(SCR):
    far=max(p[0] for q in C for p in q)>-4.4; FS=[lambda p:.80-p[1]]+([lambda p:-4.225-p[0],lambda p:1-((p[0]+4.365)/.14+(p[1]-.767)/.033)] if far else [])
    for f in FS:
        nx=[]
        for q in C: a,b=cutat(q,f); nx+=a; [skin(sk,t) for t in b if np.linalg.norm(np.cross(t[1]-t[0],t[2]-t[0]))>1e-7]
        C=[t for t in nx if np.linalg.norm(np.cross(t[1]-t[0],t[2]-t[0]))>1e-7]
    k=lambda p:tuple(np.round(p,4)); E={}; NV={}; PT={}
    for q in C:
        n=np.cross(q[1]-q[0],q[2]-q[0])
        for a in range(3):
            e=(k(q[a]),k(q[(a+1)%3])); PT[e[0]]=q[a]; NV[e[0]]=NV.get(e[0],0)+n
            if e[::-1] in E: E.pop(e[::-1])
            else: E[e]=1
    nxt={a:b for a,b in E}; LP=[next(iter(nxt))]; IN={v:p for v,p in PT.items() if v not in nxt}; MD={}
    while nxt[LP[-1]]!=LP[0]: LP.append(nxt[LP[-1]])
    LP=LP[LP.index(max(LP,key=lambda v:v[1]-v[0])):]+LP[:LP.index(max(LP,key=lambda v:v[1]-v[0]))]; q_=np.array([PT[v] for v in LP]); n_=len(LP); far_=int(np.argmax(np.linalg.norm(q_-q_[0],axis=1)))
    def corners(i,j): # the true corners of the outline between two of its points: small steps on the way are not corners
        a,b=q_[i],q_[j%n_]; l=b-a; w=[np.linalg.norm(q_[k%n_]-a-l*np.clip((q_[k%n_]-a)@l/(l@l),0,1)) for k in range(i+1,j)]
        if not w or max(w)<.014: return []
        k=i+1+int(np.argmax(w)); return corners(i,k)+[k]+corners(k,j)
    CO=[0]+corners(0,far_)+[far_]+corners(far_,n_); INW=[]
    for h,c in enumerate(CO):
        n=NV[LP[c]]/np.linalg.norm(NV[LP[c]]); m=[]
        for a,b in((CO[h-1],c),(c,CO[(h+1)%len(CO)])): e=q_[b]-q_[a]; m.append(np.cross(n,e/np.linalg.norm(e))); m[-1]/=np.linalg.norm(m[-1])
        INW.append(((m[0]+m[1])/max(.6,1+m[0]@m[1]),n))
    for h,c in enumerate(CO):
        d=CO[(h+1)%len(CO)] if h+1<len(CO) else n_; a,b=q_[c],q_[d%n_]
        for i in range(c,d): t=0 if i==c else (q_[i]-a)@(b-a)/((b-a)@(b-a)); (w0_,n0),(w1_,n1)=INW[h],INW[(h+1)%len(CO)]; w_=w0_*(1-t)+w1_*t; MD[LP[i]]=q_[i]+w_*.020-n0*.003; IN[LP[i]]=q_[i]+w_*.027-n0*.003
    for a,b in E: # black rubber, and inside it the thin pale edge of the glass
        for P_,Q_,m in((PT,MD,'gasket'),(MD,IN,'seal')):
            for t in((P_[a],P_[b],Q_[b]),(P_[a],Q_[b],Q_[a])): ob('screenrubber').add(t,None,m)
    for q in C: t=[IN[k(p)] for p in q]; ob('screen',TEXS).add(t,[small('side',(p[0]+5.375)/1.25,(p[1]-.39)/.43) if far else small('front',abs(p[2])/.95,(p[1]-.39)/.43) for p in t],'small')
def surf(src,dst,kind,area=(),fin=False,thin_=0): # area: (lines, piece, material) of what is cut out of the skin
    for a,P in ([(0,P) for P in thin([P for _,P in tris(D[src])],thin_)] if thin_ else tris(D[src])):
        P=P.copy()
        if fin: P[:,1]=FIN(P[:,1])
        parts=[(P,0)]
        for F_,pn,pm in area:
            nx=[]
            for q,b in parts:
                if b: nx.append((q,b)); continue
                o,i=boots(q,F_); nx+=[(x,0) for x in o]+[(x,(pn,pm)) for x in i]
            parts=nx
        for q,b in parts:
            n=np.cross(q[1]-q[0],q[2]-q[0]); 
            if np.linalg.norm(n)<1e-9: continue
            if b: ob(b[0]).add(q,None,b[1]); continue
            ob(dst,TEX if kind in('fin','fair') else TEXW).add(q,SH.finuv(q) if kind=='fin' else SH.fairuv(q) if kind=='fair' else SH.wing(q,n[1]>0,kind),'white',a&0x20)
Z=lambda p:abs(p[2]); WI=[lambda p:1.45-Z(p),lambda p:Z(p)-3.50,lambda p:p[0]-.985]; WO=[lambda p:5.06-Z(p),lambda p:Z(p)-12.5,lambda p:p[0]-(.756+(Z(p)-5.1)*.0925+.30-(Z(p)-5.1)*.0216)]
D['wingmain']=dict(D['wing'],S=[S for S in D['wing']['S'] if min(abs(D['wing']['V'][q[0]][2]) for q in S[2])>1.18]) # the wing itself; the skin that carries it over the body is made new (wingroot.py)
TG=[lambda p:12.665-Z(p),lambda p:1.465-p[0],lambda p:p[0]-1.83] # the smoked glass around the lamps at the tips
surf('wingmain','wings','wing',((WI,'wingsboot','boot'),(WO,'wingsboot','boot'),(TG,'wingtip','smoke'))); 
import wingroot; from mathutils.bvhtree import BVHTree as BV_
WR_=wingroot.Root(SH.body.at); o_=OUT['fuselageskin']; SKB=BV_.FromPolygons(o_.V,[[q[0] for q in r] for a,m,r in o_.F])
def crown_(x,z): return SKB.ray_cast(Vector((x,4,z)),Vector((0,-1,0)),9)[0][1]
ROOT_=[] # the triangles of the new skin
def root_(g,t): ROOT_.append(np.array(t,float)); ob(g,TEX).add(t,SH.finuv(t) if g=='fin' else SH.fairuv(t))
RIDGE,RIMS=wingroot.mesh(root_,crown_,WR_)
def soft(): # smooth directions of that skin for full2.py: like the skin next to it where it ends on other skin, so that no line shows there
    key=lambda p:tuple(np.round(np.array(p)/.0015).astype(int)); near=lambda k:[(k[0]+a,k[1]+b,k[2]+c) for a in(-1,0,1) for b in(-1,0,1) for c in(-1,0,1)]; at={}; T=[(t,np.cross(t[1]-t[0],t[2]-t[0])) for t in ROOT_]; rim={}
    for p,n in RIMS:
        for e in(1,-1): rim[key(p*[1,1,e])]=n*[1,1,e]
    for i,(t,n) in enumerate(T):
        for p in t: at.setdefault(key(p),[]).append(i)
    P_,N_=[],[]; cut=math.cos(math.radians(42)); hits=0
    for t,n in T:
        u=n/np.linalg.norm(n)
        for p in t:
            c=[i for k in near(key(p)) for i in at.get(k,())]; m=sum(T[i][1] for i in c if T[i][1]@u>cut*np.linalg.norm(T[i][1])); m=m/np.linalg.norm(m); r=next((rim[k] for k in near(key(p)) if k in rim),None)
            if r is not None and r@u>.6: m=r; hits+=1
            P_.append((p[0],-p[2],p[1])); N_.append((m[0],-m[2],m[1]))
    np.savez(H+'dev/dh8a/soft.npz',p=np.array(P_),n=np.array(N_)); print('soft corners',len(P_),'like the skin beside them',hits)
soft()
for n in('flapLO','flapRO'): D[n]['V']=[(x+.045*min(1,max(0,(x-2.91+(abs(z)-4.35)*.0587)/.35)),y,z) for x,y,z in D[n]['V']] # the flap's rear edge stands out a little behind the aileron's
for n in('aileronL','aileronR','flapI','flapLO','flapRO','spoilerLI','spoilerLO','spoilerRI','spoilerRO'): surf(n,n.lower(),'wing',(),False,.4 if 'ail' in n else 0)
for s in(1,-1): # the source leaves a slit between the wing and the flap below it
    c=[(5.0,1.205),(6.6,1.268),(8.36,1.346),(10.16,1.4247)]
    for (z0,y0),(z1,y1) in zip(c,c[1:]):
        for xa,da,xb_,db in((1.95,-.026,2.106,.005),(2.106,.005,2.175,-.011)):
            q=[np.array(p) for p in([xa,y0+da,s*z0],[xb_,y0+db,s*z0],[xb_,y1+db,s*z1],[xa,y1+da,s*z1])]
            for t in((0,1,2),(0,2,3)): r=np.array([q[i] for i in t]); r=r if np.cross(r[1]-r[0],r[2]-r[0])[1]<0 else r[::-1]; ob('wings',TEXW).add(r,SH.wing(r,False,'wing'))
ED=np.array([.534,.8455]); ends=[ED@np.array(q) for q in((9.775,2.68),(11.510,5.42))] # the rubber on the fin is cut square to the edge at both ends (measured on a photo)
FB=[lambda p:ends[0]-ED@p[:2],lambda p:ED@p[:2]-ends[1],lambda p:p[0]-(9.775+(p[1]-2.68)*.6314+.345-(p[1]-2.68)*.022)] # .29 wide at its foot, .24 at its top
FT_=[P for _,P in tris(D['fuselage'])]; FT_=BVHTree.FromPolygons([tuple(p) for P in FT_ for p in P],[(3*i,3*i+1,3*i+2) for i in range(len(FT_))])
def sit(x,y,z): h=FT_.ray_cast(Vector((min(x,12.82),4,z)),Vector((0,-1,0)),9)[0] if y<1.26 and x>11.9 else None; return (x,h[1]+.012 if h else y,z)
for n in('fore.rudder','aft.rudder'): D[n]['V']=[sit(*p) for p in D[n]['V']] # the source leaves a gap of up to 8 cm between the rudder and the tail below it
surf('vstab','fin','fin',((FB,'finboot','boot'),)); surf('fore.rudder','rudder','fin'); surf('aft.rudder','rudder','fin')
TB=[lambda p:.24-Z(p),lambda p:p[0]-(12.063-FWD['tail']+.1355*Z(p)+.21),lambda p:p[0]-(12.063-FWD['tail']+.1355*3.55+.21-.36*(Z(p)-3.55))] # on the tailplane it runs to the tip and gets narrow there, outside the slot of the elevator's horn
surf('hstab','hstab','tail',((TB,'hstabboot','boot'),),False,.7)
for n in('elevator','elevator.spring.tab','elevator.trim.tab'): surf(n,'elevator','tail',(),False,.4 if n=='elevator' else 0)
# ---- engines. The spinner is a piece of its own: the game turns it with the blades, and they are black on these two
import exhaust
NB_=BVHTree.FromPolygons([tuple(p) for P in EN for p in P],[(3*i,3*i+1,3*i+2) for i in range(len(EN))]) # the source's cover, left engine
def oldw(S,h,q): # half its width at that place, on one side
    x=NB_.ray_cast(Vector((S-7.675,h-1.86,3.9547+q*1.5)),Vector((0,0,-q)),1.5)[0]; return abs(x[2]-3.9547) if x else .20 # inside the wing there is none
def kept(P): # what stays of it: all in front of the plate, and below that the part ahead of the rear doors
    a,b=cutat(P,lambda p:p[0]-(10.52-7.675)); r=list(b)
    for q in a: u,v=cutat(q,lambda p:p[1]-(2.284-1.86)); [r.extend(cutat(w,lambda p:p[0]-(11.63-7.675))[1]) for w in v]
    return [q for q in r if np.linalg.norm(np.cross(q[1]-q[0],q[2]-q[0]))>1e-8]
for s,n in((1,'L'),(-1,'R')):
    exhaust.build(lambda k,T,pic,m,n=n:ob(k+n,TEXE).add(T,SH.enguv(T)) if m=='white' else ob(k+n+'pic',TEXS).add(T,[small(*u) for u in pic],'small') if pic else ob(k+n).add(T,None,m),oldw,s)
    for P in(q for _,P in tris(D['engines']) if P[:,2].mean()*s>=0 for q in kept(P)):
        r=np.hypot(P[:,1]-.98,abs(P[:,2])-3.9547)
        if P[:,0].max()<-1.16 and r.max()<.36: continue
        ob('nacelle'+n,TEXE).add(P,SH.enguv(P),'white')
    pr_=[(-1.945,0),(-1.915,.055),(-1.85,.124),(-1.73,.203),(-1.58,.264),(-1.43,.300),(-1.28,.322),(-1.165,.332)]; N=18; c=lambda x,r,k:np.array([x,.98+r*math.sin(2*math.pi*k/N),s*3.9547+r*math.cos(2*math.pi*k/N)])
    for (x0,r0),(x1,r1) in zip(pr_,pr_[1:]):
        for k in range(N): q=[c(x0,r0,k),c(x0,r0,k+1),c(x1,r1,k+1),c(x1,r1,k)]; ob('spinner'+n).quad(q,'spin2' if x0>-1.29 else 'spin',sum(q)/4-np.array([x1+.3,.98,s*3.9547]))
    for k in range(N): t=np.array([c(-1.165,.332,k),c(-1.165,.332,k+1),c(-1.165,0,0)]); ob('spinner'+n).add(t if np.cross(t[1]-t[0],t[2]-t[0])[0]>0 else t[::-1],None,'dark')
# ---- the way of the wheels: dark walls that follow the inside of the engine's cover
T=[P for P in EN if P[:,0].max()>.4]; bv=BVHTree.FromPolygons([tuple(p) for P in T for p in P],[(3*i,3*i+1,3*i+2) for i in range(len(T))])
def wide(x,y,d): h=bv.ray_cast(Vector((x,y,3.9547)),Vector((0,0,d)),1)[0]; return min(.41,(abs(h[2]-3.9547) if h else .41)-.055)
XW=[1.25,1.8,2.3,2.96,3.3,3.60,3.86]; YW=[.12,.38,.62,.80]
for s in(1,-1):
    g=ob('mainbay'); G_=[[[np.array([x,(y if x<3.5 else .24+(y-.12)*.72),s*(3.9547+d*wide(x,y,d))]) for y in YW] for x in XW] for d in(1,-1)]
    for d,W_ in zip((1,-1),G_):
        for i in range(len(XW)-1):
            for j in range(len(YW)-1): g.quad([W_[i][j],W_[i+1][j],W_[i+1][j+1],W_[i][j+1]],'bay',(0,0,-s*d))
    for i in range(len(XW)-1): g.quad([G_[0][i][-1],G_[0][i+1][-1],G_[1][i+1][-1],G_[1][i][-1]],'bay',(0,-1,0))
    for i,r in((0,1),(-1,-1)):
        for j in range(len(YW)-1): g.quad([G_[0][i][j],G_[0][i][j+1],G_[1][i][j+1],G_[1][i][j]],'bay',(r,0,0))
# ---- landing gear. The legs are made new from plain pieces, as photos of both aircraft and a sharp one of a sister show them. The body stands STAND higher on them than on the source's (measured on four photos: .1; more would leave the maker's height by over 1 %)
STAND=.07; GR_=GROUND-STAND; UP=GROUND-(-2.0572)-.1273; NUP=.03; WR=.395; NR=.2286 # the wheels are .79 across (measured on photos; the source's are .67)
WMP=np.array([2.1,GR_+WR,0]); WNP=np.array([1.807-7.675,GR_+NR,0]); Hg=lambda S,h:np.array([S-7.675,GR_+h,0]); Hb=lambda S,h:np.array([S-7.675,h-1.86,0]) # height above the ground, or on the body
def bar(g,pts,m,n=8,p=2.4): # a bar through (middle, half its size along S, half its size across); the last ring closes it
    R=[]
    for i,(c,a,b) in enumerate(pts):
        d=pts[min(i+1,len(pts)-1)][0]-pts[max(i-1,0)][0]; d=d/np.linalg.norm(d); u=np.array([d[1],-d[0],0]); u=u if u[0]>0 else -u; R.append([c+u*a*np.sign(math.cos(t))*abs(math.cos(t))**(2/p)+np.array([0,0,b*np.sign(math.sin(t))*abs(math.sin(t))**(2/p)]) for t in np.linspace(0,2*math.pi,n,endpoint=False)+math.pi/n])
    for a,b in zip(R,R[1:]):
        c=(sum(a)+sum(b))/(2*n)
        for k in range(n): q=[a[k],a[(k+1)%n],b[(k+1)%n],b[k]]; g.quad(q,m,sum(q)/4-c)
    for q,d in((R[0],pts[0][0]-pts[1][0]),(R[-1],pts[-1][0]-pts[-2][0])):
        for k in range(1,n-1): g.quad([q[0],q[k],q[k+1],q[k+1]],m,d)
def plank(g,L,z0,z1,m): # an outline in the side view, from z0 to z1
    for z,d in((z0,-1),(z1,1)):
        P=[p+np.array([0,0,z]) for p in L]
        for t in fill(P): g.quad([P[t[0]],P[t[1]],P[t[2]],P[t[2]]],m,(0,0,d))
    c=sum(L)/len(L)
    for a,b in zip(L,L[1:]+L[:1]): e=b-a; o=np.array([e[1],-e[0],0]); o=o if o@((a+b)/2-c)>0 else -o; g.quad([a+[0,0,z0],b+[0,0,z0],b+[0,0,z1],a+[0,0,z1]],m,o)
def pin(g,c,r,z0,z1,m,n=10,cap=None): # a round piece across
    P=[c+np.array([r*math.cos(t),r*math.sin(t),0]) for t in np.linspace(0,2*math.pi,n,endpoint=False)]
    for k in range(n): a,b=P[k],P[(k+1)%n]; g.quad([a+[0,0,z0],b+[0,0,z0],b+[0,0,z1],a+[0,0,z1]],m,(a+b)/2-c)
    for z,d in((z0,-1),(z1,1)):
        for k in range(1,n-1): g.quad([q+[0,0,z] for q in(P[0],P[k],P[k+1],P[k+1])],cap or m,(0,0,d))
for s in(1,-1):
    g=ob('gear'+'LR'[s<0]); zc=np.array([0,0,s*3.9547]); L_=lambda q:[(c+zc,a,b) for c,a,b in q]
    bar(g,L_([(Hb(9.79,2.62),.115,.070),(Hg(9.80,1.80),.125,.075),(Hg(9.80,1.045),.125,.072)]),'leg',10) # the leg: flat, seen from in front half as wide as from the side
    bar(g,L_([(Hg(9.80,1.05),.108,.066),(Hg(9.80,1.015),.108,.066)]),'dark',10)
    plank(g,[Hg(9.905,1.13)+zc,Hg(9.955,1.16)+zc,Hg(9.955,1.70)+zc,Hg(9.905,1.76)+zc],-.050,.050,'bright') # bare metal at its rear edge, with a brown window on each side
    for d in(1,-1): g.quad([Hg(S,h)+zc+[0,0,d*.0525] for S,h in((9.912,1.24),(9.948,1.24),(9.948,1.60),(9.912,1.60))],'rust',(0,0,d))
    plank(g,[Hg(S,h)+zc for S,h in((9.53,.97),(9.62,1.02),(9.74,1.025),(9.90,1.00),(9.905,.92),(9.83,.86),(9.82,.76),(9.72,.74),(9.60,.79),(9.51,.87))],-.056,.056,'joint') # the pale joint above the tyres
    bar(g,L_([(Hg(9.775,.80),.060,.060),(Hg(9.775,.30),.060,.060)]),'bright',8); pin(g,Hg(9.775,WR)+zc,.125,-.092,.092,'dark',12) # between the tyres: the leg, the brakes, and dark hoses in front
    for dz in(-.036,.036): tube(g,[Hg(9.60,.93)+zc+[0,0,dz],Hg(9.615,.74)+zc+[0,0,dz],Hg(9.655,.52)+zc+[0,0,dz*.8],Hg(9.70,.40)+zc+[0,0,dz]],.017,'dark',4,False)
    bar(g,L_([(Hb(9.02,2.46),.105,.048),(Hg(9.475,1.20),.115,.050)]),'steel',8,4) # the slanting brace: a wide flat arm, and a narrow pale one below it
    bar(g,L_([(Hg(9.455,1.24),.036,.034),(Hg(9.585,.905),.036,.034)]),'joint',6); pin(g,Hg(9.575,.92)+zc,.038,-.075,.075,'bright',8)
g=ob('gearF')
bar(g,[(Hb(1.745,1.02),.070,.070),(Hg(1.745,.53),.070,.070)],'leg',14,2); bar(g,[(Hg(1.745,.535),.079,.079),(Hg(1.745,.495),.079,.079)],'dark',14,2)
plank(g,[Hg(S,h) for S,h in((1.675,.50),(1.815,.50),(1.805,.40),(1.70,.305),(1.565,.275),(1.505,.315),(1.525,.40),(1.60,.455))],-.058,.058,'leg'); pin(g,Hg(1.548,.335),.043,-.088,.088,'bright',10) # the housing with the knee in front
for d in(1,-1): bar(g,[(Hg(1.555,.325)+[0,0,d*.062],.034,.014),(Hg(1.807,NR)+[0,0,d*.062],.034,.014)],'leg',6)
pin(g,WNP,.030,-.10,.10,'bright',8)
plank(g,[Hg(S,h) for S,h in((1.415,.245),(1.50,.235),(1.52,.36),(1.425,.365))],-.080,.080,'steel') # a metal box with slots in front, between the wheels, and a round lamp below it
knob_=[(Hg(1.462,.236),.036,.036),(Hg(1.452,.205),.034,.034),(Hg(1.446,.186),.020,.020)]; bar(g,knob_,'cam',8,2); g.quad([Hg(1.529,.408)+[-.004,.003,-.040],Hg(1.529,.408)+[-.004,.003,.040],Hg(1.590,.448)+[-.004,.003,.040],Hg(1.590,.448)+[-.004,.003,-.040]],'label',(-1,1,0))
q=[Hg(1.4125,.250)+[0,0,-.074],Hg(1.4125,.250)+[0,0,.074],Hg(1.4215,.360)+[0,0,.074],Hg(1.4215,.360)+[0,0,-.074]]; u_=[small('lamp',a,b) for a,b in((.02,.14),(.98,.14),(.98,.86),(.02,.86))]
for t in((0,1,2),(0,2,3)): P=np.array([q[k] for k in t]); n=np.cross(P[1]-P[0],P[2]-P[0]); t=t if n[0]<0 else t[::-1]; ob('gearFpic',TEXS).add([q[k] for k in t],[u_[k] for k in t],'small')
tube(g,[Hb(1.80,.90),Hb(1.90,.86),Hb(1.955,.76),Hb(1.93,.66),Hg(1.80,.575)],.012,'dark',4,False); plank(g,[Hb(1.835,.93),Hb(1.885,.93),Hb(1.880,.66),Hb(1.84,.63)],-.022,.022,'dark') # a black hose in a loop behind the leg
def wheel(g,c,R,w,rim,s,pic,N=16): # a tyre and its hub, round the z axis; s: which side looks outward. The openings of the hub are in the small picture
    pro=[(rim,.36),(rim+.35*(R-rim),.5),(R-.035,.43),(R,.24)]; pro=[(r,t*w) for r,t in pro]; pro+= [(r,-t) for r,t in pro[::-1]]; a=np.linspace(0,2*math.pi,N,endpoint=False); pt=lambda r,t,k:np.array([c[0]+r*math.cos(a[k%N]),c[1]+r*math.sin(a[k%N]),c[2]+t])
    for (r0,t0),(r1,t1) in zip(pro,pro[1:]):
        for k in range(N): q=[pt(r0,t0,k),pt(r0,t0,k+1),pt(r1,t1,k+1),pt(r1,t1,k)]; m=sum(q)/4-np.array([c[0],c[1],c[2]]); rad=np.array([m[0],m[1],0]); rad/=np.linalg.norm(rad); mid=rad*(rim+R)/2*.9; g.quad(q,'tyre',m-mid)
    h=ob(g.n+'hub',TEXS); uv=lambda r,k:small(pic,.5+.5*r/rim*math.cos(a[k%N]),.5+.5*r/rim*math.sin(a[k%N]))
    for e in(1,-1): # a deep dish with a round cap on the outside, a plain drum on the inside
        L=((rim,.36*w),(rim*.86,.13*w),(rim*.34,.17*w),(rim*.29,.30*w),(0,.33*w)) if e==s else ((rim,.36*w),(0,.28*w))
        for (r0,t0),(r1,t1) in zip(L,L[1:]):
            for k in range(N):
                for t in([(r0,t0,k),(r0,t0,k+1),(r1,t1,k+1)],[(r0,t0,k),(r1,t1,k+1),(r1,t1,k)]):
                    P=[pt(q[0],e*q[1],q[2]) for q in t]; n=np.cross(P[1]-P[0],P[2]-P[0])
                    if np.linalg.norm(n)>1e-9: o=(0,1,2) if n[2]*e>0 else (0,2,1); h.add([P[i] for i in o],[uv(t[i][0],t[i][2]) for i in o],'small')
for s,n in((1,'L'),(-1,'R')):
    for d in(.2235,-.2235): wheel(ob('wheel'+n),(WMP[0],WMP[1],s*3.9547+d),WR,.25,.197,1 if d>0 else -1,'hub',24)
for d in(.155,-.155): wheel(ob('wheelF'),(WNP[0],WNP[1],d),NR,.14,.120,1 if d>0 else -1,'hubF',24)
# the front doors of the main wheels. A single deep one hangs from its left edge on both engines while the wheels are down (outside on the left engine, inside on the right one: seen on photos of both sides);
# the narrow one beside it shuts again behind the legs. They lie on the cover, 4 mm out, and are deeper in front than behind
NB=[P for P in EN]+[P for i in range(1,7) for _,P in tris(D['geardoorL%d'%i])]; NB=BVHTree.FromPolygons([tuple(p) for P in NB for p in P],[(3*i,3*i+1,3*i+2) for i in range(len(NB))])
FD=[8.66,9.07,9.47,9.88]
def round_(S): # the lower half of the cover at S: how far round from the lowest line (left is positive), and where that is
    L=[]
    for t in np.linspace(-1.25,1.25,101):
        d=Vector((0,-math.cos(t),math.sin(t))); h=NB.ray_cast(Vector((S-7.675,.74,3.9547))+d*1.6,-d,2)[0]
        if h: L.append(np.array([h[1],h[2]-3.9547]))
    L=np.array(L); a=np.concatenate([[0],np.cumsum(np.hypot(*np.diff(L,axis=0).T))]); a-=np.interp(0,L[:,1],a); return a,L
def on_(R,u,off): # a point that far round, `off` metres outside
    a,L=R; p,q=[np.array([np.interp(u+e,a,L[:,0]),np.interp(u+e,a,L[:,1])]) for e in(-.03,.03)]; t=(q-p)/np.linalg.norm(q-p); return np.array([np.interp(u,a,L[:,0]),np.interp(u,a,L[:,1])])+np.array([-t[1],t[0]])*off
HINGE={}; RO=[round_(S) for S in FD]
for k,(R,S) in enumerate(zip(RO,FD)): a,L=R; up_=(a>0)&(L[:,1]>.2); HINGE[S]=float(np.interp(L[:,0].min()+np.interp(S,[8.66,9.88],[.17,.09]),L[up_,0],a[up_]))
for s,n in((1,'L'),(-1,'R')):
    for i,N_ in((1,5),(2,4)):
        G_=[]
        for S,R in zip(FD,RO):
            h=HINGE[S]; e=h-np.interp(S,[8.66,9.88],[.60,.40]); u0,u1=(h,e+.004) if i==1 else (e-.004,-h)
            G_.append([[np.array([S-7.675,*((lambda q:(q[0],q[1]+s*3.9547))(on_(R,u0+(u1-u0)*j/N_,off)))]) for j in range(N_+1)] for off in(-.004,.022)])
        g,w=ob('geardoor%s%d'%(n,i),TEXE),ob('geardoor%s%din'%(n,i))
        for x in range(len(FD)-1):
            for j in range(N_):
                q=[G_[x][0][j],G_[x+1][0][j],G_[x+1][0][j+1],G_[x][0][j+1]]; nn=np.cross(q[2]-q[0],q[3]-q[1]); c=sum(q)/4-np.array([sum(q)[0]/4,.74,s*3.9547]); q=q if nn@c>0 else q[::-1]
                for t in((0,1,2),(0,2,3)): P=np.array([q[k] for k in t]); g.add(P,SH.enguv(P))
                w.quad([G_[x][1][j],G_[x+1][1][j],G_[x+1][1][j+1],G_[x][1][j+1]],'leg',-c)
        for j in range(N_):
            for x,r in((0,-1),(-1,1)): w.quad([G_[x][0][j],G_[x][0][j+1],G_[x][1][j+1],G_[x][1][j]],'leg',(r,0,0))
        for x in range(len(FD)-1):
            for j in(0,N_): q=[G_[x][0][j],G_[x+1][0][j],G_[x+1][1][j],G_[x][1][j]]; w.quad(q,'leg',sum(q)/4-G_[x][0][2])
    h0,h1=[np.array([S-7.675,*((lambda q:(q[0],q[1]))(on_(R,HINGE[S],0)))]) for S,R in((FD[0],RO[0]),(FD[-1],RO[-1]))]; HINGE[n]=(h0,h1)
    p=h1+np.array([-.03,.085,s*3.9547+.012]); b_=[p+np.array([a*.022,b*.105,c*.014]) for a in(-1,1) for b in(-1,1) for c in(-1,1)] # the narrow piece that stands up at the end of the open door
    for q,r in(((0,1,3,2),(-1,0,0)),((4,5,7,6),(1,0,0)),((1,3,7,5),(0,0,1)),((0,2,6,4),(0,0,-1)),((2,3,7,6),(0,1,0))): ob('gearpost'+n).quad([b_[k] for k in q],'leg',r)
for s in 'LR':
    for i in range(3,7):
        for a,P in tris(D['geardoor%s%d'%(s,i)]):
            if i>4: P=P+np.array([0,.007,0])*(P[:,1:2]>.28) # no slit above the rear doors, which are closed most of the time
            n=np.cross(P[1]-P[0],P[2]-P[0]); q=P.mean(0); ob('geardoor%s%d'%(s,i),TEXE).add(P,SH.enguv(P)) if n@[0,q[1]-.74,q[2]-np.sign(q[2])*3.9547]>.3*np.linalg.norm(n)*np.hypot(q[1]-.74,abs(q[2])-3.9547) else ob('geardoor%s%din'%(s,i)).add(P,None,'leg')
for i in range(1,5):
    for a,P in tris(D['geardoorF%d'%i]): n=np.cross(P[1]-P[0],P[2]-P[0]); n/=np.linalg.norm(n)+1e-12; ob('geardoorF%d'%i,TEX).add(P,SH.bodyuv(P)) if n[1]<-.6 else ob('geardoorF%din'%i).add(P,None,'leg' if n[1]>.6 or i>2 else 'step')
exec(open(H+'dev/dh8a/extras.py').read()) # what only the patrol aircraft have
def dump():
    f=open(H+'xml/dh8a.ac','w'); f.write('AC3Db\n')
    for n,c in MATS: f.write('MATERIAL "%s" rgb %.3f %.3f %.3f  amb 1 1 1  emis 0 0 0  spec 0.2 0.2 0.2  shi 10  trans 0\n'%(n,*c))
    L=[o for o in OUT.values() if o.F]; f.write('OBJECT world\nkids %d\n'%len(L))
    for o in L:
        f.write('OBJECT poly\nname "%s"\n'%o.n+('texture "%s"\n'%o.tex if o.tex else '')+'crease 40.0\nnumvert %d\n'%len(o.V)); f.writelines('%.5f %.5f %.5f\n'%v for v in o.V); f.write('numsurf %d\n'%len(o.F))
        for a,m,r in o.F: f.write('SURF 0x%x\nmat %d\nrefs %d\n'%(0x10|a,m,len(r))); f.writelines('%d %.6f %.6f\n'%q for q in r)
        f.write('kids 0\n')
    f.close(); Q=np.concatenate([o.V for o in L if not o.n.startswith('door')]); print('objects',len(L),'triangles',sum(len(o.F) for o in L),'size',np.ptp(Q,0).round(3),'lowest %.3f'%Q[:,1].min()); print(sorted(((len(o.F),o.n) for o in L),reverse=True)[:24])
dump()
# ---- movements, read off the source's DH8B.xml (FlightGear's axes)
an=[]
def one(kind,names,prop,ent,cen,ax):
    names=[n+e for n in names for e in('','in','hub','pic') if n+e in OUT]; assert names,cen; an.append('<animation><type>%s</type>'%kind+''.join('<object-name>%s</object-name>'%n for n in names)+'<property>%s</property><interpolation>'%prop+''.join('<entry><ind>%g</ind><dep>%g</dep></entry>'%e for e in ent)+'</interpolation><center><x-m>%.5f</x-m><y-m>%.5f</y-m><z-m>%.5f</z-m></center><axis><x>%.5f</x><y>%.5f</y><z>%.5f</z></axis></animation>'%(*cen,*ax))
rot=lambda *a:one('rotate',*a); mov=lambda *a:one('translate',*a); P_=lambda i:'gear/gear[%d]/position-norm'%i
rot(['doorL1','doorL1steps','doorL1rail'],'door/L1',[(0,0),(1,OPEN)],(HX,-HZ,HY),(1,0,0))
# the baggage door comes in a hand's width, runs up along the wall and stops under the ceiling
CY,CZ=.10,0.; rot(['doorC1'],'door/C1',[(0,0),(.15,0),(1,-96)],(5.6,-CZ,CY),(1,0,0)); mov(['doorC1'],'door/C1',[(0,0),(.15,.18),(1,.18)],(5.6,-1.2,.04),(0,1,0)) # the first named is the outermost
for s,n,i in((-1,'L',1),(1,'R',2)): # FlightGear's y is to the right
    rot(['gear'+n,'wheel'+n],P_(i),[(0,-65),(.18,-65),(.86,0),(1,0)],(1.03712,0,.630404+UP),(0,1,0)); o,q=s*4.34431,s*3.52903
    l,r=(o,q) if s<0 else (q,o) # the left one of a pair, and the right one
    h0,h1=HINGE[n]; zc=(1 if n=='L' else -1)*3.9547 # FlightGear's axes: back, right, up
    for k,ent in((1,[(0,0),(.14,1),(1,1)]),(2,[(0,0),(.14,1),(.86,1),(1,0)])): e=1 if k==1 else -1; ax=h1-h0; ax=np.array([ax[0],-e*ax[2],ax[1]]); rot(['geardoor%s%d'%(n,k)],P_(i),[(t,-e*75*v) for t,v in ent],(h0[0],-(zc+e*h0[2]),h0[1]),tuple(ax/np.linalg.norm(ax)))
    one('rotate',['gearpost'+n],'gear/gear[%d]/position-norm'%i,[(0,-100),(.14,0),(1,0)],(h1[0],-(zc+h1[2]),h1[1]),(1,0,0))
    for k,ent,w,z in((1,[(0,0),(.14,1),(.86,1),(1,0)],85,cover_((2.5,.072279,4.344))[1]),(2,[(0,0),(.14,1),(.86,1),(1,0)],70,cover_((3.4,.332083,4.344))[1])):
        rot(['geardoor%s%d'%(n,2*k+1)],P_(i),[(t,-w*v) for t,v in ent],(2,l,z),(1,0,0)); rot(['geardoor%s%d'%(n,2*k+2)],P_(i),[(t,w*v) for t,v in ent],(2,r,z),(1,0,0))
rot(['geardoorcam'],P_(0),[(0,0),(.45,0),(1,170)],(AX(CAM_),0,0),(0,0,1)) # the camera looks ahead and to the left in the air; on the ground its glasses are turned to the rear
rot(['gearF','wheelF'],P_(0),[(0,112),(.18,112),(.86,0),(1,0)],(-6.012,0,-.963867+NUP),(0,1,0))
v_=np.array([-7.0696+6.32414,0,-1.02561+1.12834]); v_/=np.linalg.norm(v_)
for k,s in((1,-1),(2,1)): rot(['geardoorF%d'%k],P_(0),[(0,0),(.14,90*s),(.86,90*s),(1,0)],(-6.32414,.265056*s,-1.12834),tuple(-v_))
for k,s in((3,-1),(4,1)): w_=np.array([-6.29418+5.76465,(.150435-.153177)*s,-1.15524+1.18284]); rot(['geardoorF%d'%k],P_(0),[(0,0),(.14,130*s),(1,130*s)],(-5.76465,.153177*s,-1.18284),tuple(-w_/np.linalg.norm(w_)))
open(H+'xml/dh8a.xml','w').write('<?xml version="1.0"?>\n<PropertyList>\n'+'\n'.join(an)+'\n</PropertyList>\n')
