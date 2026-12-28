# prep.py : Franck VMD's 777-200F (.ac, 245,000 faces, livery spread over five pictures) -> a light .ac with only the visible outside, one flat "sheet" for the whole livery (left side, right side, fin, engine covers).
# A copy of dev/b77w/prep.py (777-200ER and -300ER). What is different for the freighter:
#  - wing, engines, fin and most of the body stay where the source has them; only the nose, the landing gear with its bays, the tailplane and the last metre of the body move to the maker's measures
#  - the hole of the main deck door is closed (the pipeline cuts it at the maker's place), no cabin windows, no doors 2 to 4
#  - fan, exhaust and landing lights get pictures of our own (parts.py), nothing of the source's AFR1, AFR4, AFR5, AFR7 and AFR8 is used
#  - after the review (marks plain_side, recess, WIDE, skin_root, skin_front, INLET): the torn skin at the main deck door and the open bay of the small turbine take the plain other side; two pairs of square recesses are closed;
#    the body behind 45.5 m is wider (it cut the corner between rings, the last pair of pallets came through); the skin round the tailplane and behind the front edge of the wing's fairing is never dropped; the air inlets have walls
# writes dev/b77f/F.ac, F.json, warpF.json (for paint.py) and xml/b77f.xml
import sys,re,math,json; sys.path.insert(0,'/work/dev/b77w')
from lib import *
import moves, bpy
from mathutils.geometry import delaunay_2d_cdt
v='F'; SRC='/work/src/franck-vmd/boeing-777-flightgear/777-VMD/Models/'; D={'F':'Liveries-F/777-200F'}[v]; XML={'F':'777-200F-v2.xml'}[v]; TID={'F':'b77f'}[v]
HERE='/work/dev/b77f/'
# metres behind the nose: [source, real]. Door 1 and the nose wheel sit .3 too far back in the source, the end of the body .2
K=dict(x0=-25.38, warp=[(0,0),(7.16,6.80),(18.3,18.3),(60,60),(63.14,62.94),(76,75.8)], ng=6.08, doors=[(-19.03,-17.52),(-8.44,-6.95),(11.07,12.33),(24.06,25.53)], swap=[(6,19.65),(37.5,48.9)], rat=(34.8,37.85), fx=24.35)
GEAR=-.59   # the main gear stands .6 too far back in the source: 32.38, the maker says 31.78
STAB=-.29   # the tips of the tailplane end at 64.02 in the source (without the thin wicks behind them), the maker says 63.73
X0=K['x0']; WX,WY=zip(*K['warp']); warp=lambda x: float(np.interp(x-X0,WX,WY))+X0; shift=lambda s: float(np.interp(s,WX,WY))-s
bay=lambda x,z: GEAR*float(np.interp(x-X0,[23.5,29.0,34.6,39.5],[0,1,1,0]))*float(np.interp(z,[-1.62,-1.15],[1,0])) # the bays in the belly move along with the gear, the skin before and behind them gives way
skinx=lambda p: warp(p[0])+bay(p[0],p[2])
AX_Z=0.0; RAD=3.1; PX=54.6; SW=4096
O,M=parse(SRC+D+'.ac'); by={o['name']:o for o in O}; O=[o for o in O if o['S']]
FG=lambda p:(p[0],-p[2],p[1])   # .ac point -> x back, y right, z up
out=[]                           # objects: dict(name, tex, faces=[(flag, colour index, [(x,y,z,u,v)...])], kids of)
COL=[('white',.94,.94,.94),('dark',.16,.16,.165),('grey',.50,.51,.52),('glass',.10,.13,.16),('frame',.30,.30,.29),('metal',.62,.63,.65),('hot',.33,.29,.255),('plug',.27,.24,.215),('steel',.60,.61,.63),('light',.72,.72,.70),('bay',.29,.29,.295)]; CI={c[0]:i for i,c in enumerate(COL)}
SH=[]                            # for sheet.py: triangles (sheet xy px, source tex, source uv, position)
def poly(o,sf): return [FG(o['V'][q[0]])+(q[1],q[2]) for q in sf[2]]
def nrm(P):
    P=np.array([p[:3] for p in P]); n=np.zeros(3)
    for i in range(len(P)): n+=np.cross(P[i],P[(i+1)%len(P)])
    l=np.linalg.norm(n); return n/l if l>1e-12 else n
def dedupe(P):
    R=[]
    for p in P:
        if not R or max(abs(p[i]-R[-1][i]) for i in range(3))>1e-4: R.append(p)
    while len(R)>1 and max(abs(R[0][i]-R[-1][i]) for i in range(3))<=1e-4: R.pop()
    return R
# ---- the skin of the body
big=groups(by['Fuselage']); keep=[c for c in big if len(c)>1000]; ant=[c for c in big if len(c) in(152,53) and (box(by['Fuselage'],c)[1]-box(by['Fuselage'],c)[0]).max()>.3]; frame=[c for c in big if len(c)==430][0]
skin=[]  # (polygon with source uv, picture)
mid_z=lambda x: float(np.interp(x-X0,[0,1,2.4,4,7,10],[-.62,-.62,-.55,-.40,-.10,0])) if x-X0<10 else float(np.interp(x,[TX0,TX0+4,TX0+8,TX0+12.6],[0,.28,.72,1.26]))
xt=max(box(by['Fuselage'],c)[1][0] for c in keep); TX0=xt-12.6
def outward(P):
    c=np.mean([p[:3] for p in P],0); n=nrm(P); r=np.array([0,c[1],c[2]-mid_z(c[0])]); r/=max(1e-9,np.linalg.norm(r)); return n@r, n
def add(name,sel=None,groups_=None,tol=.02):
    o=by[name]; k=0
    for c in (groups_ or groups(o)):
        for sf in c:
            P=dedupe(poly(o,sf)); 
            if len(P)<3: continue
            q,n=outward(P)
            if sel and not sel(P,q,n): continue
            if not sel and q<tol and not (abs(n[0])>.5): continue
            skin.append((P,o['tex'].split('/')[-1])); k+=1
    print('  skin',name,k,'of',len(o['S']))
indoor=lambda P: any(min(p[0] for p in P)>a-.012 and max(p[0] for p in P)<b+.012 and min(p[2] for p in P)>-.75 and max(p[2] for p in P)<1.85 for a,b in K['doors'])
add('Fuselage',lambda P,q,n: not indoor(P) and (q>.05 or abs(n[0])>.6),keep)
for n in ('Fuselageraccord',):
    if n in by: add(n,lambda P,q,n: not indoor(P) and q>.05,[c for c in groups(by[n]) if len(c)<300])
add('entry8r',lambda P,q,n:q>-.2,[groups(by['entry8r'])[0]] if len(groups(by['entry8r'])[0])<340 else [c for c in groups(by['entry8r']) if len(c)==326])
add('Fuselage.002',lambda P,q,n: (q>.12) and not(abs(n[0])>.9)); add('Fuselage.004',lambda P,q,n:q>.1 or abs(n[1])>.5)
RAT=K.get('rat',(40.2,45.4)) # the emergency turbine's bay stands open in the source: closed here
for n in ('ApuD','ApuG'): add(n,lambda P,q,n:q>.3)
# close holes: walk along the open edges
key=lambda p:tuple(round(x,3) for x in p[:3])
def loops(polys):
    E={}
    for P,_ in polys:
        q=[key(p) for p in P]
        for a,b in zip(q,q[1:]+q[:1]):
            if a==b: continue
            if (b,a) in E: E.pop((b,a))
            else: E[(a,b)]=1
    nx=collections.defaultdict(list)
    for a,b in E: nx[b].append(a) # reversed: the filling polygon runs the other way
    L=[]
    while nx:
        s=next(iter(nx)); path=[s]; cur=s
        while True:
            if not nx.get(cur): nx.pop(cur,None); break
            n_=nx[cur].pop()
            if not nx[cur]: nx.pop(cur)
            if n_ in path: L.append(path[path.index(n_):]); path=path[:path.index(n_)+1]; cur=n_; 
            else: path.append(n_); cur=n_
            if cur==s and not nx.get(cur): break
    return [l for l in L if len(l)>2]
fills=[]; glass=[]; rest=[]
def fill(l,grid=0):
    P=np.array(l); ys=1 if P[:,1].mean()>0 else -1; flat=abs(P[:,1]).max()<.8 and np.ptp(P[:,1])>.02 and abs(P[:,2].mean()-mid_z(P[:,0].mean()))>2.4
    par=lambda p:(p[0],p[1]) if flat else (p[0],math.atan2(p[1]*ys,-(p[2]-mid_z(p[0])))*RAD) # position on the skin
    A=[par(p) for p in P]; pts=list(A); pos=[tuple(p) for p in P]
    if grid:
        a0=np.array(A); zz=np.unique(a0[:,1].round(2)); F=P[P[:,0]<P[:,0].min()+.10]; B=P[P[:,0]>P[:,0].max()-.10]; F=F[np.argsort(F[:,2])]; B=B[np.argsort(B[:,2])]
        for t in (.25,.5,.75):
            for z in np.arange(P[:,2].min()+.18,P[:,2].max()-.12,.22):
                f=[np.interp(z,F[:,2],F[:,i]) for i in(0,1)]; b=[np.interp(z,B[:,2],B[:,i]) for i in(0,1)]; p=(f[0]+(b[0]-f[0])*t,f[1]+(b[1]-f[1])*t,z); pts.append(par(p)); pos.append(p)
    n=len(A); r=delaunay_2d_cdt([tuple(map(float,p)) for p in pts],[],[list(range(n))],1,1e-6); vs,_,fs,ov=r[0],r[1],r[2],r[3]; P3=[pos[o_[0]] if o_ else None for o_ in ov]; res=[]
    for f in fs:
        if any(P3[i] is None for i in f): continue
        t=[tuple(P3[i])+(None,None) for i in f]; q,n_=outward(t)
        if (n_[2]*(1 if P[:,2].mean()>0 else -1) if flat else q)<0: t=t[::-1]
        res.append(t)
    return res
# the freight doors are only cut into the right side: there take the faces of the left side, mirrored; the pipeline cuts its own doors
def swap(rng):
    k2=lambda P,s: frozenset((round(p[0],2),round(p[1]*s,2)+0.0,round(p[2],2)) for p in P); R={}; Q={}; global skin
    for i,(P,t) in enumerate(skin):
        c=np.mean([p[:3] for p in P],0)
        if c[2]<(-.62 if c[0]-X0>37 else -.4) and any(# the left side has the main deck door from -.60 up
         a<c[0]-X0<b for a,b in rng) and abs(c[1])>.05: (R if c[1]>0 else Q)[k2(P,1 if c[1]>0 else -1)]=i
    a={R[k] for k in R if k not in Q}; b=[Q[k] for k in Q if k not in R]; print('  freight side: out',len(a),'in',len(b))
    skin=[f for i,f in enumerate(skin) if i not in a]+[([(p[0],-p[1],p[2])+tuple(p[3:]) for p in skin[i][0]][::-1],skin[i][1]) for i in b]
# the joint of the nose cone is a groove of four rings with 64 pieces each, .05 wide: one band does it, the line is painted
def groove():
    global skin; S=lambda p:p[0]-X0; ang=lambda p:math.atan2(p[1],p[2]+.62); g=[i for i,(P,_) in enumerate(skin) if all(.95<S(p)<1.06 for p in P)]; rest_=[f for i,f in enumerate(skin) if i not in set(g)]; rg=[{},{}]
    for P,_ in rest_:
        if max(map(S,P))<1.06 and min(map(S,P))<.8:
            for p in P:
                if S(p)>.95: rg[0][round(ang(p)/(math.pi/32))%64]=p
        elif min(map(S,P))>.95 and max(map(S,P))>1.2 and min(map(S,P))<1.06:
            for p in P:
                if S(p)<1.06: rg[1][round(ang(p)/(math.pi/32))%64]=p
    a,b=[[p for _,p in sorted(q.items())] for q in rg]; print('  groove of the nose cone: out',len(g),'rings',len(a),len(b))
    if len(a)!=len(b): return
    for k in range(len(a)):
        q=[a[k],a[(k+1)%len(a)],b[(k+1)%len(b)],b[k]]; q=[tuple(p[:3])+(None,None) for p in q]; q=q if outward(q)[0]>0 else q[::-1]; rest_.append((q,None))
    skin=rest_
groove()
swap(K.get('swap',[(6,20),(45,60)]))
# two flat recesses on each side ahead of the wing, .42 x .21 and .02 deep: photos of the freighter show smooth skin there
def smooth(s0,s1,h0,h1,cols):
    global skin; S=lambda p:p[0]-X0; n=len(skin); keep_=[]; cor={}
    for P,t in skin:
        if all(s0<S(p)<s1 and h0<p[2]+5.768<h1 and abs(p[1])>2 for p in P):
            for p in P:
                for c in cols:
                    if abs(S(p)-c)<.02 and min(abs(p[2]+5.768-h) for h in(4.305,4.58))<.01: cor[(1 if p[1]>0 else -1,c,int(p[2]+5.768>4.45))]=p
        else: keep_.append((P,t))
    for sd in(-1,1):
        for a,b in zip(cols,cols[1:]):
            q=[cor.get((sd,a,0)),cor.get((sd,b,0)),cor.get((sd,b,1)),cor.get((sd,a,1))]
            if None in q: print('  recess: corner missing',sd,a,b,q); return
            q=[tuple(p[:3])+(None,None) for p in q]; keep_.append((q if outward(q)[0]>0 else q[::-1],None))
    skin=keep_; print('  recesses closed: out',n-len(skin)+4,'in 4')
smooth(18.4,19.72,4.29,4.6,(18.43,19.06,19.69))
# the main deck door's hole on the left: the strips of skin round it are bent round the hole (24 corners), which tears when they are cut into triangles, and the hole's rim lies there twice. The right side has plain strips there: take them, mirrored
def plain_side(side,s0,s1,z0,z1,why):
    global skin; k2=lambda P,s: frozenset((round(p[0],2),round(p[1]*s,2)+0.0,round(p[2],2)) for p in P); A_=[]; B_=[] # A_: the side that gets the faces of the other one, B_
    for i,(P,t) in enumerate(skin):
        c=np.mean([p[:3] for p in P],0)
        if s0<min(p[0]-X0 for p in P) and max(p[0]-X0 for p in P)<s1 and z0<c[2]<z1 and abs(c[1])>.05: (A_ if c[1]*side>0 else B_).append(i)
    a={k2(skin[i][0],1) for i in A_}; b={k2(skin[i][0],-1) for i in B_}; out_={i for i in A_ if k2(skin[i][0],1) not in b}; in_=[i for i in B_ if k2(skin[i][0],-1) not in a]
    print(' ',why,': out',len(out_),'in',len(in_)); skin=[f for i,f in enumerate(skin) if i not in out_]+[([(p[0],-p[1],p[2])+tuple(p[3:]) for p in skin[i][0]][::-1],skin[i][1]) for i in in_]
plain_side(-1,37.8,45.6,-.62,9,'main deck door, left')
plain_side(1,34.2,38.2,-9,-2.35,'bay of the small turbine, right') # it stood open, with a white plate in it
# square recesses on each side, .46 x .25 below the front doors and .44 x .24 ahead of the tail, that the freighter does not have on any photo I saw: their walls and round corners go, the holes are closed below with the others
def recess(s0,s1,g0,g1,hull): # hull: half width of the skin there by metres behind the nose and height
    global skin; n=len(skin); G=lambda p:p[2]+5.768; S=lambda p:p[0]-X0; keep_=[]
    for P,t in skin:
        if all(s0<S(p)<s1 and g0<G(p)<g1 for p in P) and (any(abs(p[1])<hull(S(p),G(p))-.03 for p in P) or np.linalg.norm(sum(np.cross(np.subtract(P[i][:3],P[0][:3]),np.subtract(P[i+1][:3],P[0][:3])) for i in range(1,len(P)-1)))<.004): continue
        keep_.append((P,t))
    skin=keep_; print('  recess at',s0,': out',n-len(skin))
recess(7.10,7.71,3.22,3.83,lambda s,g: float(np.interp(g,[3.10,3.27,3.52,3.63,3.84],[1.36,1.63,1.95,2.06,2.28]))-.02)
recess(50.40,50.99,4.20,4.92,lambda s,g: 1.64+(g-4.27-(s-50.47)*.205))
# exhaust of the small turbine, left at the end of the body: its pipe goes, the hole is closed below and painted dark (the pipe's paint lay over that of the skin)
S_=lambda p:round(p[0]-X0,2); cnt=collections.Counter(S_(p) for P,_ in skin for p in P if S_(p)>60.4); st={s+d for s,n in cnt.items() if n>=60 for d in(-.01,0.,.01)}; st={round(s,2) for s in st}
n_=len(skin); skin=[(P,t) for P,t in skin if not(min(map(S_,P))>60.4 and not any(S_(p) in st for p in P))]; print('  exhaust pipe: out',n_-len(skin),'stations',sorted(s for s,n in cnt.items() if n>=60))
L0=loops(skin)
for l in L0:
    P=np.array(l); d=np.ptp(P,0); c=(P.min(0)+P.max(0))/2; s=c[0]-X0
    if d[0]<.02 and d.max()>1: rest.append(('ring',l)); continue
    isd=any(abs(c[0]-(a+b)/2)<.15 and .9<d[0]<1.7 and d[2]>1.8 for a,b in K['doors'])
    if 39<s<44 and c[1]<0 and d[0]>3.4 and d[2]>3: fills+=[(t,None) for t in fill(l,1)]; print('  main deck door closed',s-d[0]/2,s+d[0]/2,c[2]-d[2]/2,c[2]+d[2]/2) # the hole of the main deck door, left; the pipeline cuts its own
    elif isd: fills+=[(t,None) for t in fill(l,1)]
    elif RAT[0]<s<RAT[1] and c[1]>.8 and d.max()<2.5: fills+=[(t,None) for t in fill(l)]; print('  turbine bay closed',s)
    elif len(l)>30 and .9<abs(c[1])<1.6 and .5<c[2]<1.9: fills+=[(t,None) for t in fill(l)]; print('  tailplane root closed',s)
    elif 1.3<s<3.4 and c[2]>.3 and abs(P[:,1]).max()>.1 and d[2]<.8: rest.append(('cockpit',l))
    elif d.max()<.95 and not(c[2]<-2.4 and abs(c[1])>1.8 and s>20): fills+=[(t,None) for t in fill(l)]
    elif c[1]>.8 and c[2]<-1 and (17<s*1.0<19 or 1.2<d[2]<2.4) and s<K['x0']*-1+27.5 and d[0]<3.5 and not(28<s<37): fills+=[(t,None) for t in fill(l,1)]; print('  cargo hole',s-d[0]/2,s+d[0]/2,c[2]-d[2]/2,c[2]+d[2]/2)
    else: rest.append(('left open',l))
for w,l in rest: P=np.array(l); print('  %-9s %3d s %6.2f %6.2f y %5.2f %5.2f z %5.2f %5.2f'%(w,len(l),P[:,0].min()-X0,P[:,0].max()-X0,P[:,1].min(),P[:,1].max(),P[:,2].min(),P[:,2].max()))
print('skin',len(skin),'fill',len(fills),'loops',len(L0))
INLET=[]
for sd in(-1,1): q=[(X0+x,sd*y,z,0,0) for x,y,z in((20.10,1.50,-2.64),(21.30,1.50,-2.64),(21.30,2.35,-2.22),(20.10,2.35,-2.22))]; INLET.append(q if nrm(q)[2]<0 else q[::-1])
for l in L0: # and dark walls from the rim of the opening up into the body: one looked through a slit beside the ramp to the ground
    P=np.array(l)
    if len(l)==16 and abs(P[:,0].min()-X0-20.06)<.03 and P[:,2].max()<-2.4:
        up=[(p[0],p[1]*.97,p[2]+.42) for p in l]
        for i in range(len(l)): INLET.append([tuple(l[i])+(0,0),tuple(l[(i+1)%len(l)])+(0,0),tuple(up[(i+1)%len(l)])+(0,0),tuple(up[i])+(0,0)])
        INLET.append([tuple(p)+(0,0) for p in up]); print('  inlet: walls',len(l))
# ---- sheet: left side, right side, below them the fin and the engine covers
ROW=int(RAD*math.pi*PX)+24; HB=2*ROW; EH=int(2.02*math.pi*PX)+16; EW=int(6.9*PX); FW=int(14.6*PX); FH=int(10.6*PX)+8; SHH=HB+max(FH,2*EH)+8
def uvbody(p,side,x): # x: already in its final place
    r=math.atan2(p[1]*side,-(p[2]-mid_z(p[0]))); r=r if r>-.6 else r+2*math.pi; r=max(0,min(math.pi,r))
    return ((x-X0)*PX+6, (0 if side<0 else ROW)+8+(math.pi-r)*RAD*PX)
FX0=K['fx']; FZ1=12.5
def uvfin(p,side,x): return ((x-FX0)*PX+(0 if side<0 else FW)+6, HB+4+(FZ1-p[2])*PX)
EC=(9.89,-2.89)
def uveng(p,k,x): # k: 0 left engine outboard, 1 left inboard, 2 right inboard, 3 right outboard
    yc=EC[0]*(-1 if k<2 else 1); sd=-1 if k in(0,2) else 1; r=math.atan2((p[1]-yc)*sd,-(p[2]-EC[1])); r=r if r>-.6 else r+2*math.pi; r=max(0,min(math.pi,r))
    return (2*FW+8+(k%2)*EW+(x-EX0)*PX+6, HB+4+(k//2)*EH+(math.pi-r)*2.0*PX)
def splity(P,y0=0.): # cut a polygon along the plane y = y0 -> (left part, right part)
    A,B=[],[]
    for i in range(len(P)):
        a,b=P[i],P[(i+1)%len(P)]; ha,hb=a[1]-y0,b[1]-y0
        if abs(ha)<1e-4: A.append(a); B.append(a)
        elif ha<0: A.append(a)
        else: B.append(a)
        if ha*hb<0 and abs(ha)>=1e-4 and abs(hb)>=1e-4:
            t=ha/(ha-hb); c=tuple(None if a[j] is None else a[j]+(b[j]-a[j])*t for j in range(5)); A.append(c); B.append(c)
    return [(s,q) for s,q in ((-1,A),(1,B)) if len(q)>2]
def record(uvp,P,tex,cls):
    for k in range(1,len(P)-1): SH.append(([uvp[0],uvp[k],uvp[k+1]],tex,[(P[i][3],P[i][4]) for i in(0,k,k+1)],[P[i][:3] for i in(0,k,k+1)],cls))
def emit(name,items,uvf,cls,xf=skinx,y0=0.,tex='body.png',wide=None): # items: (polygon, picture); wide: how much wider, by metres behind the nose
    F=[]
    for P,t in items:
        for sd,Q in splity(P,y0):
            Q=dedupe(Q)
            if len(Q)<3 or np.linalg.norm(np.cross(np.subtract(Q[1][:3],Q[0][:3]),np.subtract(Q[2][:3],Q[0][:3])))<1e-9 and len(Q)==3: continue
            X=[xf(p) for p in Q]; U=[uvf(p,sd,x) for p,x in zip(Q,X)]; F.append((0x10,0,[(x,p[1]*(wide(p[0]-X0) if wide else 1),p[2],u[0]/SW,1-u[1]/SHH) for x,p,u in zip(X,Q,U)])); record(U,Q,t if Q[0][3] is not None else None,cls)
    out.append(dict(name=name,tex=tex,F=F)); print('  object',name,len(F))
def rigid(dx,dz=0): return lambda p:(p[0]+dx,p[1],p[2]+dz)
def plain(name,src,sel=None,col=None,tex=None,xf=None,par=None,two=False): # faces that keep their own picture, or get a colour
    o=by[src] if isinstance(src,str) else None; F=[]; D=[]
    for sf in (sel if isinstance(sel,list) else o['S']):
        P=dedupe(poly(o,sf))
        if len(P)<3 or (callable(sel) and not sel(P,nrm(P))): continue
        if not col and o['tex'].endswith('AFR6.png') and all(.513<=p[3]<=.561 and .558<=p[4]<=.601 for p in P): D.append((0x30,CI['bay'],[xf(p)+(0,0) for p in P])); continue
        F.append((0x30 if two or sf[0]&0x20 else 0x10,CI[col] if col else 0,[xf(p)+(p[3],p[4]) for p in P]))
    out.append(dict(name=name,tex='' if col else (tex or o['tex'].split('/')[-1]),F=F,par=par)); D and out.append(dict(name=name+'.bay',tex='',F=D,par=par)); return F
W3=lambda p:(warp(p[0]),p[1],p[2])
# The body from 45.5 m on: the source has rings only at 45.53, 49.44, 50.91, 52.77, 55.63 and 58.50 and goes straight from one to the next, so it cuts off the curve and is up to .29 m too narrow on each side:
# the last pair of pallets (to 49.6 m) came out through the skin. With rings between them it follows a curve like the one on a photo from below (width there: .91 of the full one at 49.8 m, .79 at 52.6). [metres behind the nose, half width]
WIDE=[(45.53,3.104),(46.5,3.092),(47.5,3.055),(48.5,2.995),(49.44,2.918),(50.2,2.835),(50.91,2.745),(51.8,2.605),(52.77,2.425),(54.2,2.105),(55.63,1.76),(58.50,1.033)]; WAS=[(45.53,3.104),(49.44,2.651),(50.91,2.481),(52.77,2.266),(58.50,1.033)]
wide=lambda s: 1. if s<=45.53 or s>=58.5 else float(np.interp(s,*zip(*WIDE)))/float(np.interp(s,*zip(*WAS)))
def rings(items,at): # cuts faces along planes across the body
    for s_ in at:
        R=[]
        for P,t in items:
            h=[p[0]-X0-s_ for p in P]
            if max(h)<1e-3 or min(h)>-1e-3: R.append((P,t)); continue
            A,B=[],[]
            for i in range(len(P)):
                a,b,ha,hb=P[i],P[(i+1)%len(P)],h[i],h[(i+1)%len(P)]
                if abs(ha)<1e-4: A.append(a); B.append(a)
                else: (A if ha<0 else B).append(a)
                if ha*hb<0 and abs(ha)>=1e-4 and abs(hb)>=1e-4:
                    if tuple(a[:3])>tuple(b[:3]): u,v_,w=b,a,hb/(hb-ha) # the same point from both sides of an edge
                    else: u,v_,w=a,b,ha/(ha-hb)
                    c=tuple(None if u[j] is None or v_[j] is None else u[j]+(v_[j]-u[j])*w for j in range(5)); A.append(c); B.append(c)
            R+=[(q,t) for q in(A,B) if len(q)>2]
        items=R
    return items
# the air inlet of the auxiliary engine, right side at 59.5 m, .44 long: its wall ends in the air and one looked through it, a back wall closes it
E_=collections.Counter(); at_={}
for P,_ in skin+fills:
    q=[tuple(round(x,2) for x in p[:3]) for p in P]
    for i_,(a,b) in enumerate(zip(q,q[1:]+q[:1])):
        if a!=b: E_[a,b]+=1; at_[a]=P[i_]
R_=[at_[a] for a,b in E_ if (b,a) not in E_ and 59.2<a[0]-X0<59.85 and a[2]>2.0]; ys=1 if np.mean([p[1] for p in R_])>0 else -1; c=np.mean([p[:3] for p in R_],0)
R_.sort(key=lambda p:math.atan2(p[2]-c[2],p[0]-c[0])); q,n=outward([tuple(p[:3])+(None,None) for p in R_]); fills.append(([tuple(p[:3])+(None,None) for p in (R_ if n[1]*ys>0 else R_[::-1])],skin[0][1])); print('  back wall of the inlet of the auxiliary engine: corners',len(R_),np.round([(p[0]-X0,p[1],p[2]) for p in R_],2).tolist())
n_=len(skin)+len(fills); body_=rings(skin+fills,[s for s,_ in WIDE if s not in dict(WAS)]+[19.5,20.45]); print('  rings at the rear: faces',n_,'to',len(body_)); root_=lambda P: all(51.6<p[0]-X0<60.2 and .1<p[2]<2.2 and abs(p[1])>.05 for p in P) # the skin round the tailplane: cfg "whole" keeps all of it. The pipeline dropped slivers that the tailplane half covers, and one looked through the body there
front_=lambda P: all(19.45<p[0]-X0<20.5 and -2.7<p[2]<.7 for p in P) # the skin behind the front edge of the wing's fairing: 9 m long strips of which 8 cm are in sight, the pipeline missed them and left a slit
emit('skin',[f for f in body_ if not root_(f[0]) and not front_(f[0])],uvbody,'body',tex='skin.png',wide=wide); emit('skin_front',[f for f in body_ if front_(f[0])],uvbody,'body',tex='skin.png',wide=wide); emit('skin_root',[f for f in body_ if root_(f[0])],uvbody,'body',tex='skin.png',wide=wide)
for i,c in enumerate(ant): plain('antenna%d'%i,'Fuselage',c,'white',xf=W3)
plain('cockpitframe','Fuselage',frame,'frame',xf=W3)
for i,l in enumerate(L0):
    if any(w=='cockpit' and l is q for w,q in rest):
        G=[]; P=np.array(l); fs=delaunay_2d_cdt([(float(p[1]*.8 if abs(p[1])<.4 else p[1]),float(p[2]+p[0]*.25)) for p in l],[],[list(range(len(l)))],1,1e-6)
        for f in fs[2]:
            t=[tuple(l[fs[3][j][0]]) for j in f if fs[3][j]]
            if len(t)<3: continue
            n=nrm(t); c=np.mean(t,0); 
            if n@np.array([-1,c[1]*.8,.5])<0: t=t[::-1]
            G.append((0x30,CI['glass'],[(warp(p[0])+.012,p[1]*.995,p[2]-.004,0,0) for p in t]))
        out.append(dict(name='cockpitglass%d'%i,tex='',F=G)); print('  glass',len(l),len(G))
# windows as loose pieces: the pipeline paints them
# the freighter has no cabin windows
# ---- fin and rudder
dt=0.; TT=lambda p:(p[0]+STAB,p[1],p[2]); tx=lambda p:p[0]+dt; fin=[]
for n in ('Tail','Rudder','LRudder'):
    o=by[n]
    for c in groups(o):
        a,b,_,_=box(o,c)
        if np.ptp([a[2],b[2]])<.35 and b[0]-a[0]<.6: continue # hinge pieces, static wicks
        for sf in c:
            P=dedupe(poly(o,sf)); n_=nrm(P) if len(P)>2 else None
            if n_ is None: continue
            if abs(n_[1])>.25 or abs(n_[2])>.5 or n_[0]<-.3: fin.append((P,'AFR5.png'))
            else: fin.append((P,'AFR5.png'))
emit('fin',fin,uvfin,'fin',xf=tx)
# ---- tail plane, wing
def nowick(n): # the thin static wicks behind the edges are far below a pixel and would count as length of the aircraft
    o=by[n]; return [f for c in groups(o) if not(len(c)<=6 and (lambda d:d[1]<.05 and d[2]<.05 and d[0]>.4)(np.ptp([box(o,c)[0],box(o,c)[1]],0))) for f in c]
dw=0.; WG=lambda p:(p[0],p[1],p[2]); GG=lambda p:(p[0]+GEAR,p[1],p[2])
def WL(p): # the opening for the leg in the lower side of the wing moves along with the gear, the front edge of the flaps stays
    if 2.9<abs(p[1])<6.3 and p[2]<-1.25: return (p[0]+GEAR*float(np.interp(p[0]-X0,[27.5,30.6,32.7,32.8],[0,1,1,0])),p[1],p[2])
    return tuple(p[:3])
for n in ('LHstab','RHstab','LHelevator','RHelevator'): plain('stab_'+n,n,nowick(n),xf=TT)
for o in list(O):
    n=o['name']
    if o['tex'].endswith('AFR6.png') and not re.search(r'geardoor|ramdoor|gear1$|navlight|^Cube',n): plain('wing_'+n,n,nowick(n),xf=WL if n=='Wings' else WG)
    elif re.fullmatch(r'Wings\.003|WingsLight[LR]',n): plain('wing_'+n,n,xf=WG)
for n in ('Lnavlights','Rnavlights'): plain('tip_'+n,n,None,'light',xf=WG)
# ---- engines
EX0=-5.4+dw; ew=lambda p:p[0]+dw; cov=[[],[]]
def radial(P):
    c=np.mean([p[:3] for p in P],0); y=EC[0]*(1 if c[1]>0 else -1); r=np.array([0,c[1]-y,c[2]-EC[1]]); R=np.linalg.norm(r); return nrm(P)@(r/max(1e-9,R)),R,c,nrm(P)
inner=collections.defaultdict(list)
for n in ['LHEngChrome']+['moteur%d'%i for i in(1,2,3,4)]+['Reversers%d%s'%(i,s) for i in(1,2,3,4) for s in('','.001','.002')]:
    o=by[n]
    for sf in o['S']:
        P=dedupe(poly(o,sf))
        if len(P)<3: continue
        q,R,c,nn=radial(P); lip=n=='LHEngChrome' and c[0]<-5.0
        if q>.15 and R>1.45 and not lip and c[0]<.4: cov[int(c[1]>0)].append((P,'AFR8LAT.png'))
        elif q>.05 and R>1.9 and not lip: cov[int(c[1]>0)].append((P,'AFR8LAT.png'))
        else: inner[('lip' if lip else 'in',int(c[1]>0))].append((o,sf))
# The source has 64 thin strips around each engine, with doubled walls inside, and simplifying them tears edges. So the round parts are turned anew here, along the source's own outline (32 strips);
# only the piece at the top behind the joint, where the cover opens for the pylon, stays the source's.
PROF=[(20.418,1.810),(20.726,1.900),(21.41,1.975),(23.20,1.975),(23.90,1.940),(24.45,1.865),(24.98,1.780),(25.50,1.662)] # the cover: metres behind the nose, radius
LIP=[(20.418,1.810),(20.245,1.739),(20.150,1.650),(20.122,1.580),(20.157,1.504),(20.224,1.455)]
TOPS=23.2; TOPA=math.radians(168.75); prof=lambda s: float(np.interp(s,*zip(*PROF)))
tilt=lambda s,a: s-.046*math.cos(math.pi-a)*float(np.interp(s,[20.45,20.70],[1,0]))+0*a # the inlet leans: its top is .09 further ahead than its bottom. a: angle from the bottom
def pol(p,c): # radius and angle from the bottom
    return math.hypot(p[1]-c,p[2]-EC[1]),abs(math.atan2(p[1]-c,-(p[2]-EC[1])))
def turn(c,st,n,flip=0,lean=False,gap=False): # quads of a turned surface around the engine at y = c; st: [(s, r), ...]; gap: leaves out the piece at the top
    R=[]; A_=[2*math.pi*k/n for k in range(n)]
    for (sa,ra),(sb,rb) in zip(st[:-1],st[1:]):
        for k in range(n):
            a,b=A_[k],A_[(k+1)%n]
            if gap and min(sa,sb)>=TOPS-.001 and abs(math.pi-(a+math.pi/n))<math.pi-TOPA+.01: continue
            q=[((tilt(s_,min(t,2*math.pi-t)) if lean else s_)+X0,c+r_*math.sin(t),EC[1]-r_*math.cos(t),None,None) for s_,r_,t in ((sa,ra,a),(sb,rb,a),(sb,rb,b),(sa,ra,b))]
            P=dedupe(q[::-1] if flip else q)
            if len(P)>2: R.append(P)
    return R
def solid(name,P,col,two=False): out.append(dict(name=name,tex='',F=[(0x30 if two else 0x10,CI[col],[p[:3]+(0,0) for p in q]) for q in P])); print('  engine',name,len(P))
for s in (0,1):
    c=EC[0]*(1 if s else -1); own=[]
    for P,t in cov[s]: # keep what is not simply round: the top at the pylon, the small fin beside it
        q=[pol(p,c) for p in P]; sm=[p[0]-X0 for p in P]
        if (min(sm)>TOPS-.02 and min(a for _,a in q)>TOPA-.02) or (max(r-prof(x) for (r,_),x in zip(q,sm))>.05 and max(sm)<TOPS+.1): own.append((P,t))
    fin_=[(P,t) for P,t in own if max(p[0]-X0 for p in P)<TOPS+.1 and max(pol(p,c)[0]-prof(p[0]-X0) for p in P)>.05 and min(p[0]-X0 for p in P)>21.5]; ids={id(P) for P,_ in fin_}; own=[o for o in own if id(o[0]) not in ids]
    if fin_: # the small fin on the inner side of the cover: the source's faces gave only its rim, so it is a plate built along that rim, .024 thick
        g=collections.defaultdict(list)
        for P,_ in fin_:
            for p in P: g[round((p[0]-X0)*5)].append((p[0]-X0,)+pol(p,c)+(1 if p[1]>c else -1,))
        rim=[(np.mean([q[0] for q in v]),max(q[1] for q in v),np.mean([q[2] for q in v]),v[0][3]) for _,v in sorted(g.items())]; rim[0]=(rim[0][0]-.02,1.96)+rim[0][2:]; rim.append((rim[-1][0]+.05,1.95)+rim[-1][2:])
        at=lambda s_,r_,a_,sd,o: (s_+X0,c+sd*r_*math.sin(a_+o/r_),EC[1]-r_*math.cos(a_+o/r_),None,None); F_=[]
        for a,b in zip(rim[:-1],rim[1:]):
            for o in(-.012,.012):
                q=[at(a[0],1.95,a[2],a[3],o),at(b[0],1.95,b[2],b[3],o),at(b[0],b[1],b[2],b[3],o*.6),at(a[0],a[1],a[2],a[3],o*.6)]; n_=nrm(q); w_=np.array([0,math.cos(a[2])*a[3],math.sin(a[2])])*o; F_.append(q if n_@w_>0 else q[::-1])
            q=[at(a[0],a[1],a[2],a[3],-.0072),at(b[0],b[1],b[2],b[3],-.0072),at(b[0],b[1],b[2],b[3],.0072),at(a[0],a[1],a[2],a[3],.0072)]; n_=nrm(q); w_=np.array([0,math.sin(a[2])*a[3],-math.cos(a[2])]); F_.append(q if n_@w_>0 else q[::-1])
        own+=[(dedupe(q),'AFR8LAT.png') for q in F_ if len(dedupe(q))>2]; print('  fin of the cover: rim',[(round(float(r[0]),2),round(float(r[1]),2),round(math.degrees(r[2]))) for r in rim])
    print('  cover: kept from the source',len(own),'of',len(cov[s]))
    skin_=turn(c,PROF,32,lean=True,gap=True); k=nrm(skin_[0])@np.array([0,skin_[0][0][1]-c,skin_[0][0][2]-EC[1]])>0
    if not k: skin_=[q[::-1] for q in skin_]
    emit('cowl%d'%s,[(P,'AFR8LAT.png') for P in skin_]+own,lambda p,sd,x,s=s:uveng(p,(0 if sd<0 else 1) if s==0 else (2 if sd<0 else 3),x),'eng',xf=ew,y0=c)
    f_=0 if k else 1; T_=lambda st,n,inside=0,**kw: turn(c,st,n,flip=f_^inside,**kw)
    solid('englip%d'%s,T_(LIP[::-1],32,lean=True),'metal')
    solid('engbarrel%d'%s,T_([(20.224,1.455),(21.66,1.450)],32,1,lean=True)+T_([(21.66,1.450),(21.66,.30)],32,1),'grey') ; out[-1]['F']=[(fl,CI['dark'] if abs(P[0][0]-P[1][0])+abs(P[1][0]-P[2][0])<.01 else m,P) for fl,m,P in out[-1]['F']]
    solid('engduct%d'%s,T_([(23.1,1.915),(24.45,1.800),(25.50,1.640)],32,1,gap=True)+T_([(25.50,1.640),(25.50,1.662)],32,0,gap=True),'light')
    solid('engwall%d'%s,T_([(23.1,1.23),(23.1,1.915)],24,1),'dark')
    solid('engcore%d'%s,T_([(23.1,1.23),(25.52,1.23),(26.08,1.11),(26.60,.885)],24),'steel')
    solid('engnozzle%d'%s,T_([(26.58,.86),(27.08,.775)],24)+T_([(27.08,.775),(27.08,.745),(26.1,.84)],24),'hot'); 
    solid('engplug%d'%s,T_([(26.1,.84),(26.1,.50),(26.48,.59),(26.76,.62),(27.6,.36),(28.50,.06),(28.51,0)],20),'plug')
    B=[] # the wall across the duct at the bottom
    for y in (-.11,.11): q=[(x+X0,c+y,EC[1]-r,0,0) for x,r in ((23.12,1.2),(25.30,1.2),(25.05,1.70),(23.12,1.86))]; B.append(q if (nrm(q)[1]>0)==(y>0) else q[::-1])
    q=[(25.30+X0,c-.11,EC[1]-1.2,0,0),(25.30+X0,c+.11,EC[1]-1.2,0,0),(25.05+X0,c+.11,EC[1]-1.70,0,0),(25.05+X0,c-.11,EC[1]-1.70,0,0)]; B.append(q if nrm(q)[0]>0 else q[::-1]); solid('engsplit%d'%s,B,'light')
    F=[]
    for o,sf in inner[('in',s)]: # beside the pylon at the top
        P=dedupe(poly(o,sf)); q=[pol(p,c) for p in P]
        if min(p[0]-X0 for p in P)>TOPS-.03 and min(a for _,a in q)>TOPA-.03: F.append((0x30,CI['light'],[p[:3]+(0,0) for p in P]))
    out.append(dict(name='engtop%d'%s,tex='',F=F)); print('  engine top',len(F))
for n in ('Lfan','Rfan'): plain('fan'+n[0],n,xf=WG)
# ---- gear and gear doors
dn=shift(K['ng']); NG=lambda p:(p[0]+dn,p[1],p[2]); dz_n,dz_m=-.16,-.03
low=lambda d,dx: (lambda p:(p[0]+dx,p[1],p[2]+d))
GEARN=['FrtGear','FrtGear.001','FUdamper','FLdamper','FrtGear.002','FrtGear.003','FrtGear.008','FrtGear.010','FrtGear.011','FrtGear.005','FrtGear.004','FrtGear.006','FrtStrut','FrtWheel']
def par(o): return [p for p in o['path'][:-1] if p in by]
for n in GEARN:
    if n in by: plain(n,n,xf=low(dz_n,dn) if n in('FrtStrut','FrtWheel') else NG,par=par(by[n]))
for s in 'LR':
    h=s+'H'
    for n in [s+'gear',s+'lockbrace',s+'lockbrace1',s+'lbrace1.001',s+'lbrace.001',s+'lockbrace.001',s+'lockbrace1.001',s+'lbrace1',s+'lbrace',s+'Udamper',s+'Bdamper',s+'strut',s+'axle',s+'axle.001',h+'wheel.1',h+'wheel.2',h+'wheel.3']:
        if n in by: plain(n,n,xf=low(dz_m,GEAR) if re.search('strut|axle|wheel',n) else GG,par=par(by[n]))
    for n in (s+'gear1',s+'ramdoor',s+'wing.geardoor'): plain(n,n,xf=GG,two=True)
def gdoor(n,xf,extra=None): # outside: livery sheet, inside: plain dark
    o=by[n]; A,B=[],[]
    for sf in o['S']:
        P=dedupe(poly(o,sf))
        if len(P)<3: continue
        q,_=outward(P); (A if q>.35 else B).append((P,o['tex'].split('/')[-1]))
    if n in('LRdoor','RRdoor'): # the source's outline has pieces of hinges in it, which showed as dashes: four clean strips between its two ends
        sg=-1 if n[0]=='L' else 1; V_=[p for P,_ in A for p in P]; a0,a1=min(p[0] for p in V_),max(p[0] for p in V_); e0=[(0,-2.780),(.232,-2.767),(.478,-2.731),(.708,-2.670),(.778,-2.643)]; e1=[(0,-2.942),(.262,-2.928),(.536,-2.888),(.700,-2.846),(.778,-2.816)]
        A=[([(a0,sg*e0[k][0],e0[k][1],None,None),(a1,sg*e1[k][0],e1[k][1],None,None),(a1,sg*e1[k+1][0],e1[k+1][1],None,None),(a0,sg*e0[k+1][0],e0[k+1][1],None,None)][::-sg],None) for k in range(4)]; assert outward(A[0][0])[0]>0
    if 'main' in n: # the upper edge goes up to the wing and the flap: the source leaves a slit there
        y=max((abs(p[1]) for P,_ in A for p in P)); sg=-1 if n[0]=='L' else 1; E_=sorted({(round(p[0],3),round(p[2],3)) for P,_ in A for p in P if abs(abs(p[1])-y)<.012}); top={}
        for a,b in E_: top[a]=max(b,top.get(a,-9))
        q=sorted(top.items()); q=[q[0],max(q[1:-1],key=lambda t:t[1]),q[-1]]; print('  top edge',q)
        for (a,za),(b,zb),h0,h1 in ((q[0],q[1],q[0][1]+.10,q[1][1]+.12),(q[1],q[2],-1.68,-1.68)): A.append(([(a,sg*y,za,None,None),(b,sg*y,zb,None,None),(b,sg*y,h1,None,None),(a,sg*y,h0,None,None)][::sg],None))
    emit(n,A,uvbody,'body',xf=xf,tex='skin.png'); m=by[n]['name']; inn=lambda p: (lambda r: (xf(p),p[1]*r,mid_z(p[0])+(p[2]-mid_z(p[0]))*r,0,0))(1-.035/math.hypot(p[1],p[2]-mid_z(p[0]))); out.append(dict(name=n+'.in',tex='',F=[(0x10,CI['light'],[inn(p) for p in P][::-1]) for P,_ in A],alias=n)); print('  door',n,len(A),len(B))
for n in ('LFdoor','RFdoor','LRdoor','RRdoor'): gdoor(n,lambda p:p[0]+dn) # the rear ones are built anew below, see gdoor
for n in ('Lmain.geardoor','Rmain.geardoor'): gdoor(n,lambda p:p[0]+GEAR)
# wells
out.append(dict(name='well_inlets',tex='',F=[(0x30,CI['dark'],[(skinx(p),p[1],p[2],0,0) for p in q]) for q in INLET]))
for n,xf in (('Wheelwell',NG),('Fuselage.001',GG),('Wings4',GG)): plain('well_'+n,n,None,'dark',xf=xf,two=True)
# ---- write
def w(f,o,kids):
    ix={}; V=[]; S=[]
    for fl,m,P in o['F']:
        q=[]
        for x,y,z,u,vv in P:
            k=(round(x,4),round(y,4),round(z,4))
            if k not in ix: ix[k]=len(V); V.append(k)
            q.append((ix[k],u or 0,vv or 0))
        S.append((fl,m,q))
    f.write('OBJECT poly\nname "%s"\n'%o['name'])
    if o['tex']: f.write('texture "%s"\n'%o['tex'])
    f.write('crease 40\nnumvert %d\n'%len(V)+''.join('%g %g %g\n'%(x,z,-y) for x,y,z in V)+'numsurf %d\n'%len(S)+''.join('SURF 0x%x\nmat %d\nrefs %d\n'%(fl,m,len(q))+''.join('%d %.6f %.6f\n'%t for t in q) for fl,m,q in S))
    k=kids.get(o['name'],[]); f.write('kids %d\n'%len(k)); [w(f,c,kids) for c in k]
DEC=[(r'H?wheel\.\d|FrtWheel',.105),(r'axle$',.14),(r'axle\.001',.2),(r'^FrtGear$',.17),(r'^FrtGear\.001|^[LR]gear$',.28),(r'^well_Wheel',.5),(r'^antenna[01]$',.4)] # small parts with thousands of faces: fewer faces, so that the doors keep theirs
def deci(o,ratio):
    me=bpy.data.meshes.new('d'); ix={}; V=[]; Fc=[]; UV=[]
    for fl,m,P in o['F']:
        q=[]
        for x,y,z,u,w_ in P:
            k=(round(x,4),round(y,4),round(z,4))
            if k not in ix: ix[k]=len(V); V.append(k)
            q.append(ix[k])
        if len(set(q))==len(q): Fc.append(q); UV+=[(u or 0,w_ or 0) for _,_,_,u,w_ in P]
    me.from_pydata(V,[],Fc); ul=me.uv_layers.new(name='u')
    if len(ul.data)!=len(UV): print('  not simplified',o['name']); return
    for i,t in enumerate(UV): ul.data[i].uv=t
    ob=bpy.data.objects.new('d',me); bpy.context.scene.collection.objects.link(ob); md=ob.modifiers.new('d','DECIMATE'); md.ratio=ratio; md.use_collapse_triangulate=True; dg=bpy.context.evaluated_depsgraph_get(); e=ob.evaluated_get(dg).to_mesh(); ul=e.uv_layers[0].data; fl,m,_=o['F'][0]; n0=sum(len(P)-2 for _,_,P in o['F'])
    o['F']=[(0x30 if any(f[0]&0x20 for f in o['F']) else 0x10,m,[tuple(e.vertices[e.loops[i].vertex_index].co)+tuple(ul[i].uv) for i in p.loop_indices]) for p in e.polygons]; print('  simplified',o['name'],n0,'->',len(o['F'])); bpy.data.objects.remove(ob)
for o in out:
    r=next((r for q,r in DEC if re.search(q,o['name'])),None)
    if r: deci(o,r)
names={o['name'] for o in out}; kids=collections.defaultdict(list); top=[]
for o in out:
    p=[q for q in (o.get('par') or []) if q in names]; (kids[p[-1]] if p else top).append(o)
W='/work/'
with open(W+f'dev/b77f/{v}.ac','w') as f:
    f.write('AC3Db\n'+''.join('MATERIAL "%s" rgb %g %g %g  amb 0.2 0.2 0.2  emis 0 0 0  spec 0 0 0  shi 0  trans 0\n'%c for c in COL)+'OBJECT world\nkids %d\n'%len(top)); [w(f,o,kids) for o in top]
json.dump(dict(SHH=SHH,PX=PX,ROW=ROW,HB=HB,FW=FW,EW=EW,EH=EH,X0=X0,FX0=FX0,EX0=EX0,dw=dw,dt=dt,FZ1=FZ1,rat=RAT,TX0=TX0),open(W+f'dev/b77f/{v}.json','w'))
xs=[0,1,2.4,4,7,10]+[TX0-X0,TX0-X0+4,TX0-X0+8,TX0-X0+12.6]; json.dump([list(WX),list(WY),[xs,[mid_z(x+X0) for x in xs]]],open(W+f'dev/b77f/warp{v}.json','w'))
print('faces',sum(len(o['F']) for o in out),'triangles',sum(len(P)-2 for o in out for _,_,P in o['F']),'sheet',SW,SHH,'nose gear moved %.2f'%dn)
# ---- movements: the source's own gear animations, pivots moved with the parts
A=moves.read(SRC+XML); X=[]; g3=lambda t,c:'<%s>'%t+''.join('<%s>%.4f</%s>'%(q,x,q) for q,x in zip(('x-m','y-m','z-m') if t=='center' else 'xyz',c))+'</%s>'%t
for a in A:
    nm=[n for n in a['names'] if n in names or any(b['k']=='group' and b['name']==n for b in A)]
    if a['k']=='group':
        if a['name'] in('Frtstrut','Frontgear','LHaxle','LHstrut','LHgear','RHaxle','RHstrut','RHgear'): X.append('<animation><name>%s</name>%s</animation>'%(a['name'],''.join('<object-name>%s</object-name>'%n for n in a['names'] if n in names or n in('Frtstrut','LHaxle','LHstrut','RHaxle','RHstrut'))))
        continue
    if not re.search(r'gear/gear\[\d\]/position-norm',a['prop']) or not nm or re.search('Fuselage|queu',nm[0]): continue
    c=list(a['cen']); front=a['prop'].startswith('gear/gear[0]'); c[0]+=dn if front else GEAR; e=a['ent']; n0=nm[0]
    if re.search(r'main\.geardoor',n0): e=[(0,0),(.12,90 if e[1][1]>0 else -90),(.88,90 if e[1][1]>0 else -90),(1,0)]
    if re.fullmatch('[LR]Fdoor',n0): s_=1 if e[1][1]>0 else -1; e=[(0,0),(.13,90*s_),(.87,90*s_),(1,0)]
    if n0 in('Frontgear','FrtGear.008','FrtGear.010'): e=[(0,e[0][1]),(.2,e[1][1]),(.84,0),(1,0)]
    if re.fullmatch('[LR]Rdoor',n0): s_=1 if e[1][1]>0 else -1; e=[(0,0),(.14,90*s_),(1,90*s_)]
    nm=nm+[n+'.in' for n in nm if n+'.in' in names]
    body='<interpolation>'+''.join('<entry><ind>%g</ind><dep>%g</dep></entry>'%t for t in e)+'</interpolation>' if e else '<factor>%g</factor>'%a['factor']+('<offset-deg>%g</offset-deg>'%a['offset'])
    X.append('<animation><type>%s</type>%s<property>%s</property>%s%s%s</animation>'%('rotate' if a['k']=='r' else 'translate',''.join('<object-name>%s</object-name>'%n for n in nm),a['prop'],body,g3('axis',a['axis']),g3('center',c)))
open(W+f'xml/{TID}.xml','w').write('<?xml version="1.0"?>\n<!-- gear movements of the 777-VMD by Franck VMD and others (GPL-2.0), pivots moved with the parts; made by dev/b77f/prep.py -->\n<PropertyList>\n'+'\n'.join(X)+'\n</PropertyList>\n'); print('movements',len(X))
