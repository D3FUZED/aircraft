# prep.py <300|200> : Franck VMD's 777 (.ac, one file of 190,000 faces, livery spread over five pictures) -> a light .ac with only the visible outside,
# one flat "sheet" for the whole livery (left side, right side, fin, engine covers), window and door holes closed (the pipeline cuts the doors again), door positions of the real aircraft.
# writes dev/b77w/<v>.ac, <v>.npz (sheet coordinates + source coordinates, for sheet.py) and xml/b77w.xml or xml/b772.xml
import sys,re,math,json; sys.path.insert(0,'/work/w4/dev/b77w')
from lib import *
import moves, bpy
from mathutils.geometry import delaunay_2d_cdt
v=sys.argv[1]; SRC='/work/originals/franck-vmd/boeing-777-flightgear/777-VMD/Models/'; D={'300':'Liveries-300ER/777-300','200':'Liveries-200ER/777-200'}[v]; XML={'300':'777-300ER-v2.xml','200':'777-200ER-v2.xml'}[v]; TID={'300':'b77w','200':'b772'}[v]
K={'300':dict(x0=-30.73, warp=[(0,0),(7.16,6.80),(17.69,17.10),(24.9,24.35),(44.98,44.43),(46.7,45.9),(76,75.2)], ng=6.08, wing=38., tail=66., doors=[(-24.38,-22.87),(-13.79,-12.30),(1.87,3.13),(16.02,17.28),(29.01,30.48)], cargo=['entry5r','entry6r','entry7r'], stub='5'),
   '200':json.load(open('/work/w4/dev/b77w/k200.json')) if v=='200' else None}[v]
X0=K['x0']; WX,WY=zip(*K['warp']); warp=lambda x: float(np.interp(x-X0,WX,WY))+X0; shift=lambda s: float(np.interp(s,WX,WY))-s
AX_Z=0.0; RAD=3.1; PX=54.6; SW=4096
O,M=parse(SRC+D+'.ac'); by={o['name']:o for o in O}; O=[o for o in O if o['S']]
FG=lambda p:(p[0],-p[2],p[1])   # .ac point -> x back, y right, z up
out=[]                           # objects: dict(name, tex, faces=[(flag, colour index, [(x,y,z,u,v)...])], kids of)
COL=[('white',.94,.94,.94),('dark',.16,.16,.165),('grey',.50,.51,.52),('glass',.10,.13,.16),('frame',.30,.30,.29),('metal',.62,.63,.65),('hot',.36,.32,.28),('light',.72,.72,.70),('bay',.29,.29,.295)]; CI={c[0]:i for i,c in enumerate(COL)}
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
        if c[2]<-.4 and any(a<c[0]-X0<b for a,b in rng) and abs(c[1])>.05: (R if c[1]>0 else Q)[k2(P,1 if c[1]>0 else -1)]=i
    a={R[k] for k in R if k not in Q}; b=[Q[k] for k in Q if k not in R]; print('  freight side: out',len(a),'in',len(b))
    skin=[f for i,f in enumerate(skin) if i not in a]+[([(p[0],-p[1],p[2])+tuple(p[3:]) for p in skin[i][0]][::-1],skin[i][1]) for i in b]
swap(K.get('swap',[(6,20),(45,60)]))
L0=loops(skin)
for l in L0:
    P=np.array(l); d=np.ptp(P,0); c=(P.min(0)+P.max(0))/2; s=c[0]-X0
    if d[0]<.02 and d.max()>1: rest.append(('ring',l)); continue
    isd=any(abs(c[0]-(a+b)/2)<.15 and .9<d[0]<1.7 and d[2]>1.8 for a,b in K['doors'])
    if isd: fills+=[(t,None) for t in fill(l,1)]
    elif RAT[0]<s<RAT[1] and c[1]>.8 and d.max()<2.5: fills+=[(t,None) for t in fill(l)]; print('  turbine bay closed',s)
    elif len(l)>30 and .9<abs(c[1])<1.6 and .5<c[2]<1.9: fills+=[(t,None) for t in fill(l)]; print('  tailplane root closed',s)
    elif 1.3<s<3.4 and c[2]>.3 and abs(P[:,1]).max()>.1 and d[2]<.8: rest.append(('cockpit',l))
    elif d.max()<.95 and not(c[2]<-2.4 and abs(c[1])>1.8 and s>20): fills+=[(t,None) for t in fill(l)]
    elif c[1]>.8 and c[2]<-1 and (17<s*1.0<19 or 1.2<d[2]<2.4) and s<K['x0']*-1+27.5 and d[0]<3.5 and not(33<s<43 and v=='300') and not(28<s<37 and v=='200'): fills+=[(t,None) for t in fill(l,1)]; print('  cargo hole',s-d[0]/2,s+d[0]/2,c[2]-d[2]/2,c[2]+d[2]/2)
    else: rest.append(('left open',l))
for w,l in rest: P=np.array(l); print('  %-9s %3d s %6.2f %6.2f y %5.2f %5.2f z %5.2f %5.2f'%(w,len(l),P[:,0].min()-X0,P[:,0].max()-X0,P[:,1].min(),P[:,1].max(),P[:,2].min(),P[:,2].max()))
print('skin',len(skin),'fill',len(fills),'loops',len(L0))
# ---- sheet: left side, right side, below them the fin and the engine covers
ROW=int(RAD*math.pi*PX)+24; HB=2*ROW; EH=int(2.02*math.pi*PX)+16; EW=int(6.9*PX); FW=int(14.6*PX); FH=int(10.6*PX)+8; SHH=HB+max(FH,2*EH)+8
def uvbody(p,side,x): # x: already in its final place
    r=math.atan2(p[1]*side,-(p[2]-mid_z(p[0]))); r=r if r>-.6 else r+2*math.pi; r=max(0,min(math.pi,r))
    return ((x-X0)*PX+6, (0 if side<0 else ROW)+8+(math.pi-r)*RAD*PX)
FX0=warp(K.get('fx',29.3)); FZ1=12.5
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
def emit(name,items,uvf,cls,xf=warp,y0=0.,tex='body.png'): # items: (polygon, picture)
    F=[]
    for P,t in items:
        for sd,Q in splity(P,y0):
            Q=dedupe(Q)
            if len(Q)<3 or np.linalg.norm(np.cross(np.subtract(Q[1][:3],Q[0][:3]),np.subtract(Q[2][:3],Q[0][:3])))<1e-9 and len(Q)==3: continue
            X=[xf(p[0]) for p in Q]; U=[uvf(p,sd,x) for p,x in zip(Q,X)]; F.append((0x10,0,[(x,p[1],p[2],u[0]/SW,1-u[1]/SHH) for x,p,u in zip(X,Q,U)])); record(U,Q,t if Q[0][3] is not None else None,cls)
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
# round the tailplane root the skin consists of slivers, and the pipeline drops slivers that the tailplane half covers: a coarse second skin just below fills those gaps
from mathutils.bvhtree import BVHTree; from mathutils import Vector
VV=[]; FF=[]
for P,_ in skin+fills: FF.append(list(range(len(VV),len(VV)+len(P)))); VV+=[p[:3] for p in P]
bv=BVHTree.FromPolygons(VV,FF); back=[]
for sd,xs_,zs_ in [(sd,np.arange(TX0+1.2+o*.22,TX0+9.6,.45),np.arange(-.1+o*.15,2.5,.3)) for sd in(-1,1) for o in(0,1)]:
    G={(i,j):bv.ray_cast(Vector((x,sd*4,z)),Vector((0,-sd,0)))[0] for i,x in enumerate(xs_) for j,z in enumerate(zs_)}
    for i in range(len(xs_)-1):
        for j in range(len(zs_)-1):
            q=[G[a] for a in ((i,j),(i+1,j),(i+1,j+1),(i,j+1))]
            if any(p is None or abs(p[1])<.5 for p in q) or max(p[1] for p in q)-min(p[1] for p in q)>.5: continue
            t=[(p[0],p[1]-sd*(.010 if zs_[0]<0 else .016),p[2],None,None) for p in q]; back+=[(u[::1 if sd<0 else -1],None) for u in (t[:3],[t[0],t[2],t[3]])]
print('  second skin at the tailplane',len(back)); emit('skin',skin+fills+back,uvbody,'body',tex='skin.png')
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
gl=by['glassehublot']; plain('cabinpane','glassehublot',None,'glass',xf=W3)
# ---- fin and rudder
dt=shift(K['tail']); TT=lambda p:(p[0]+dt,p[1],p[2]); tx=lambda x:x+dt; fin=[]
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
dw=shift(K['wing']); WG=lambda p:(p[0]+dw,p[1],p[2]); 
for n in ('LHstab','RHstab','LHelevator','RHelevator'): plain('stab_'+n,n,xf=TT)
for o in list(O):
    n=o['name']
    if o['tex'].endswith('AFR6.png') and not re.search(r'geardoor|ramdoor|gear1$|navlight|^Cube',n): plain('wing_'+n,n,xf=WG)
    elif re.fullmatch(r'Wings\.003|WingsLight[LR]',n): plain('wing_'+n,n,xf=WG)
for n in ('Lnavlights','Rnavlights'): plain('tip_'+n,n,None,'light',xf=WG)
# ---- engines
EX0=-5.4+dw; ew=lambda x:x+dw; cov=[[],[]]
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
for s in (0,1):
    emit('cowl%d'%s,cov[s],lambda p,sd,x,s=s:uveng(p,(0 if sd<0 else 1) if s==0 else (2 if sd<0 else 3),x),'eng',xf=ew,y0=EC[0]*(1 if s else -1))
    for w in ('lip','in'):
        F=[]
        for o,sf in inner[(w,s)]: P=dedupe(poly(o,sf)); F.append((0x30,CI['metal' if w=='lip' else 'grey'],[WG(p)+(0,0) for p in P]))
        out.append(dict(name='eng%s%d'%(w,s),tex='',F=F)); print('  engine',w,s,len(F))
hot=by['LHEngChrome1']
for i,c in enumerate(g for g in groups(hot) if len(g) in(3393,2160,256)): plain('exhaust%d'%i,'LHEngChrome1',c,xf=WG)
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
        if n in by: plain(n,n,xf=low(dz_m,dw) if re.search('strut|axle|wheel',n) else WG,par=par(by[n]))
    for n in (s+'gear1',s+'ramdoor',s+'wing.geardoor'): plain(n,n,xf=WG,two=True)
def gdoor(n,xf,extra=None): # outside: livery sheet, inside: plain dark
    o=by[n]; A,B=[],[]
    for sf in o['S']:
        P=dedupe(poly(o,sf))
        if len(P)<3: continue
        q,_=outward(P); (A if q>.35 else B).append((P,o['tex'].split('/')[-1]))
    if 'main' in n: # the upper edge goes up to the wing and the flap: the source leaves a slit there
        y=max((abs(p[1]) for P,_ in A for p in P)); sg=-1 if n[0]=='L' else 1; E_=sorted({(round(p[0],3),round(p[2],3)) for P,_ in A for p in P if abs(abs(p[1])-y)<.012}); top={}
        for a,b in E_: top[a]=max(b,top.get(a,-9))
        q=sorted(top.items()); q=[q[0],max(q[1:-1],key=lambda t:t[1]),q[-1]]; print('  top edge',q)
        for (a,za),(b,zb),h0,h1 in ((q[0],q[1],q[0][1]+.10,q[1][1]+.12),(q[1],q[2],-1.68,-1.68)): A.append(([(a,sg*y,za,None,None),(b,sg*y,zb,None,None),(b,sg*y,h1,None,None),(a,sg*y,h0,None,None)][::sg],None))
    emit(n,A,uvbody,'body',xf=xf,tex='skin.png'); m=by[n]['name']; inn=lambda p: (lambda r: (xf(p[0]),p[1]*r,mid_z(p[0])+(p[2]-mid_z(p[0]))*r,0,0))(1-.035/math.hypot(p[1],p[2]-mid_z(p[0]))); out.append(dict(name=n+'.in',tex='',F=[(0x10,CI['light'],[inn(p) for p in P][::-1]) for P,_ in A],alias=n)); print('  door',n,len(A),len(B))
for n in ('LFdoor','RFdoor','LRdoor','RRdoor'): gdoor(n,lambda x:x+dn if K.get('rigidnose',1) else warp(x))
for n in ('Lmain.geardoor','Rmain.geardoor'): gdoor(n,lambda x:x+dw)
# wells
for n,xf in (('Wheelwell',NG),('Fuselage.001',WG),('Wings4',WG)): plain('well_'+n,n,None,'dark',xf=xf,two=True)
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
DEC=[(r'^exhaust\d',.22),(r'^engin\d',.4),(r'^englip',.5),(r'H?wheel\.\d|FrtWheel',.105),(r'axle$',.14),(r'axle\.001',.2),(r'^FrtGear$',.17),(r'^FrtGear\.001|^[LR]gear$',.28),(r'^well_Wheel',.5),(r'^antenna[01]$',.4)] # small parts with thousands of faces: fewer faces, so that the doors keep theirs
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
W='/work/w4/'
with open(W+f'dev/b77w/{v}.ac','w') as f:
    f.write('AC3Db\n'+''.join('MATERIAL "%s" rgb %g %g %g  amb 0.2 0.2 0.2  emis 0 0 0  spec 0 0 0  shi 0  trans 0\n'%c for c in COL)+'OBJECT world\nkids %d\n'%len(top)); [w(f,o,kids) for o in top]
json.dump(dict(SHH=SHH,PX=PX,ROW=ROW,HB=HB,FW=FW,EW=EW,EH=EH,X0=X0,FX0=FX0,EX0=EX0,dw=dw,dt=dt,FZ1=FZ1,rat=RAT,**({k:K[k] for k in('doors','val','tailend','act')} if v=='200' else {})),open(W+f'dev/b77w/{v}.json','w'))
xs=[0,1,2.4,4,7,10]+[TX0-X0,TX0-X0+4,TX0-X0+8,TX0-X0+12.6]; json.dump([list(WX),list(WY),[xs,[mid_z(x+X0) for x in xs]]],open(W+f'dev/b77w/warp{v}.json','w'))
import pickle; pickle.dump(SH,open(W+f'dev/b77w/{v}.pkl','wb')); print('faces',sum(len(o['F']) for o in out),'triangles',sum(len(P)-2 for o in out for _,_,P in o['F']),'sheet',SW,SHH,'shifts wing %.2f nose gear %.2f tail %.2f'%(dw,dn,dt))
# ---- movements: the source's own gear animations, pivots moved with the parts
A=moves.read(SRC+XML); X=[]; g3=lambda t,c:'<%s>'%t+''.join('<%s>%.4f</%s>'%(q,x,q) for q,x in zip(('x-m','y-m','z-m') if t=='center' else 'xyz',c))+'</%s>'%t
for a in A:
    nm=[n for n in a['names'] if n in names or any(b['k']=='group' and b['name']==n for b in A)]
    if a['k']=='group':
        if a['name'] in('Frtstrut','Frontgear','LHaxle','LHstrut','LHgear','RHaxle','RHstrut','RHgear'): X.append('<animation><name>%s</name>%s</animation>'%(a['name'],''.join('<object-name>%s</object-name>'%n for n in a['names'] if n in names or n in('Frtstrut','LHaxle','LHstrut','RHaxle','RHstrut'))))
        continue
    if not re.search(r'gear/gear\[\d\]/position-norm',a['prop']) or not nm or re.search('Fuselage|queu',nm[0]): continue
    c=list(a['cen']); front=a['prop'].startswith('gear/gear[0]'); c[0]+=dn if front else dw; e=a['ent']; n0=nm[0]
    if re.search(r'main\.geardoor',n0): e=[(0,0),(.12,90 if e[1][1]>0 else -90),(.88,90 if e[1][1]>0 else -90),(1,0)]
    if re.fullmatch('[LR]Fdoor',n0): s_=1 if e[1][1]>0 else -1; e=[(0,0),(.13,90*s_),(.87,90*s_),(1,0)]
    if n0 in('Frontgear','FrtGear.008','FrtGear.010'): e=[(0,e[0][1]),(.2,e[1][1]),(.84,0),(1,0)]
    if re.fullmatch('[LR]Rdoor',n0): s_=1 if e[1][1]>0 else -1; e=[(0,0),(.14,90*s_),(1,90*s_)]
    nm=nm+[n+'.in' for n in nm if n+'.in' in names]
    body='<interpolation>'+''.join('<entry><ind>%g</ind><dep>%g</dep></entry>'%t for t in e)+'</interpolation>' if e else '<factor>%g</factor>'%a['factor']+('<offset-deg>%g</offset-deg>'%a['offset'])
    X.append('<animation><type>%s</type>%s<property>%s</property>%s%s%s</animation>'%('rotate' if a['k']=='r' else 'translate',''.join('<object-name>%s</object-name>'%n for n in nm),a['prop'],body,g3('axis',a['axis']),g3('center',c)))
open(W+f'xml/{TID}.xml','w').write('<?xml version="1.0"?>\n<!-- gear movements of the 777-VMD by Franck VMD and others (GPL-2.0), pivots moved with the parts; made by dev/b77w/prep.py -->\n<PropertyList>\n'+'\n'.join(X)+'\n</PropertyList>\n'); print('movements',len(X))
