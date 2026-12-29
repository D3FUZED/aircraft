# usage: prep.py   -> xml/il76.ac, xml/il76.xml
# Il-76TD from the Il-76 of FlightGear's collection (fgaddon, trunk/Aircraft/IL-76, GPL 2, by Emmanuel Baranger). It has the real length to within 0.3 percent (cfg.py stretches it by that), so nothing is moved.
# New here: the hold behind the doors in the tail with the floor on the ramp, the wheels (3300 faces a row in the source), and the places in the picture. Axes of the .ac file: x back, y up, z left. Of the movements (FlightGear): x back, y right, z up.
import sys,re,math,numpy as np,bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.geometry import tessellate_polygon
H='/work/w4/'; sys.path.insert(0,H); sys.path.insert(0,H+'dev/il76')
from acn import parse
import sheet as SH
SRC='/work/originals/flightgear/fgaddon/Aircraft/IL-76/Models/'; TEX='il76.png'; A,ma=parse(SRC+'il76.ac'); D={o['name']:o for o in A}
MATS=[('white',(.93,.94,.95)),('chrome',(.74,.75,.77)),('bay',(.21,.22,.23)),('frame',(.50,.51,.53)),('glass',(.12,.15,.18)),('radome',(.23,.24,.25)),('tyre',(.12,.12,.13)),('steel',(.60,.62,.64)),('dark',(.10,.10,.11)),('leg',(.66,.68,.70)),('hot',(.42,.41,.40)),('metal',(.66,.67,.68)),('hold',(.60,.63,.61)),('floor',(.36,.37,.38)),('rim',(.33,.45,.36))]; MI={n:i for i,(n,_) in enumerate(MATS)}
class Obj:
    def __init__(s,n,cr,tex): s.n,s.cr,s.tex=n,cr,tex; s.V=[]; s.F=[]; s.at={}
    def v(s,p):
        k=tuple(np.round(p,5))
        if k not in s.at: s.at[k]=len(s.V); s.V.append(tuple(map(float,p)))
        return s.at[k]
    def add(s,P,U,m='white',two=0): s.F.append((0x20 if two else 0,MI[m],[(s.v(p),float(u[0]),float(u[1])) for p,u in zip(P,U)]))
    def quad(s,q,m,ref):
        q=[np.array(x,float) for x in q]; n=np.cross(q[1]-q[0],q[2]-q[0]); n=n if np.linalg.norm(n)>1e-9 else np.cross(q[2]-q[0],q[3]-q[0]); q=q if n@np.array(ref,float)>=0 else q[::-1]
        for t in((q[0],q[1],q[2]),(q[0],q[2],q[3])):
            if np.linalg.norm(np.cross(t[1]-t[0],t[2]-t[0]))>1e-7: s.add(t,[(0,0)]*3,m)
OUT={}
def ob(n,cr=30,tex=TEX): return OUT.setdefault(n,Obj(n,cr,tex))
def comps(o):
    par=list(range(len(o['V']))); at={}
    def f(i):
        while par[i]!=i: par[i]=par[par[i]]; i=par[i]
        return i
    for i,v in enumerate(o['V']): par[f(i)]=f(at.setdefault(tuple(np.round(v,3)),i))
    for a,m,r in o['S']:
        for q in r[1:]: par[f(q[0])]=f(r[0][0])
    G={}
    for s in o['S']: G.setdefault(f(s[2][0][0]),[]).append(s)
    return list(G.values())
def tris(o,S=None): # corners and places in the picture, in metres of the source
    V=np.array(o['V'],float)
    for a,m,r in S or o['S']:
        if len(r)<3: continue
        if len(r)==3: L=[(0,1,2)]
        else:
            P=[Vector(V[q[0]]) for q in r]; n=sum((P[i].cross(P[(i+1)%len(P)]) for i in range(len(P))),Vector()); L=[]
            for t in tessellate_polygon([P]): k=(P[t[1]]-P[t[0]]).cross(P[t[2]]-P[t[0]]); L.append(t if k.dot(n)>=0 else t[::-1])
        for t in L:
            q=[r[i] for i in t]
            if len({i[0] for i in q})==3: yield V[[i[0] for i in q]],np.array([[i[1],i[2]] for i in q])
def box(o,S): V=np.array(o['V'],float); P=np.array([V[q[0]] for s in S for q in s[2]]); return P.min(0),P.max(0)
def put(src,dst,mat=None,cr=30,lay=None,at=None,S=None,keep=lambda P,U:True):
    g=ob(dst,cr,'' if mat else TEX)
    for P,U in tris(D[src],S):
        if keep(P,U): P=at(P) if at else P; g.add(P,lay(P) if lay else SH.rest(U) if not mat else [(0,0)]*3,mat or 'white')
# ---- skin and fin. The fin is what stands on the round tail
TOP=lambda x:np.interp(x,[7,8,9,10,11,12,13,14,15,16,17,18,19,20,23],[-.6,-.45,-.28,-.08,.12,.3,.45,.55,.6,.6,.55,.45,.3,.1,.0]); SKIN=[]
for P,U in tris(D['fuselage']):
    c=P.mean(0)
    if P[:,0].min()>=SH.FX and abs(P[:,2]).max()<.55 and c[1]>TOP(c[0]): ob('fin').add(P,SH.fin(P))
    else: ob('fuselageskin').add(P,SH.body(P)); SKIN.append(P)
put('fuseau','fin',lay=SH.fin); put('direction','rudder',lay=SH.fin); put('bosse','radome','radome',40)
put('vitres','screen','glass'); put('tourvitres','screenframe',lay=SH.body); 
put('crewG','crewdoorL',lay=SH.body); put('crewD','crewdoorR',lay=SH.body); put('cargo0','ramp',lay=SH.body)
for s,l in(('G','L'),('D','R')):
    for i in '12': put('cargo'+s+i,'hatch'+l+i,lay=SH.body)
for n in D:
    if n in('ailes','aileronG','aileronD','slatG','slatD') or re.match('spoiler|volet[GD][12]$',n): put(n,'wings' if n=='ailes' else n)
put('ailes2','hstab'); put('profondeurG','elevatorL'); put('profondeurD','elevatorR'); put('montants','pylons')
for c in comps(D['antennes']):
    if len(c)<100: put('antennes','aerials','white',S=c)
# ---- engines, from the left tip to the right one. Each side of each cover has a place of its own in the picture
E_=sorted(((*box(D['moteurs'],c),c) for c in comps(D['moteurs'])),key=lambda e:-(e[0]+e[1])[2])
ring=lambda n,a,r,m,k,g: [g.quad([a+[0,0,0],a+[0,r*math.cos(t0),r*math.sin(t0)],a+[0,r*math.cos(t1),r*math.sin(t1)],a+[0,0,0]],m,[k,0,0]) for t0,t1 in((2*math.pi*j/n,2*math.pi*(j+1)/n) for j in range(n))]
for i,(lo,hi,c) in enumerate(E_):
    n=['LO','LI','RI','RO'][i]; ax=np.array(D['helice%s1%s'%('GGDD'[i],'EIIE'[i])]['V'],float); a=(ax.min(0)+ax.max(0))/2; r=np.ptp(ax[:,1])/2; print('engine',n,'front',lo[0].round(3),'back',hi[0].round(3),'axis',a.round(3),'fan r',round(r,3))
    for P,U in tris(D['moteurs'],c):
        w=P.mean(0)
        if w[0]-lo[0]<.13: ob('intake'+n,40,'').add(P,[(0,0)]*3,'chrome')
        else: ob('nacelle'+n,40).add(P,SH.nac(i,P,a,lo[0]))
    ring(18,np.array([ax[:,0].min(),a[1],a[2]]),r*.99,'dark',-1,ob('disc'+n,30,''))
    b=np.array(D['helice%s2%s'%('GGDD'[i],'EIIE'[i])]['V'],float); ring(16,np.array([b[:,0].max(),(b[:,1].min()+b[:,1].max())/2,(b[:,2].min()+b[:,2].max())/2]),np.ptp(b[:,1])/2,'dark',1,ob('discrear'+n,40,''))
for c in comps(D['boutsmoteurs']):
    if len(c)==16: continue # a cross in front of the fan, which the real engine doesn't have
    lo,hi=box(D['boutsmoteurs'],c); put('boutsmoteurs','spinner' if len(c)!=384 else 'tailcone','metal' if len(c)!=384 else 'hot',40,S=c)
put('rearmoteurs','nozzle','hot',40); put('reverse','nozzle','metal',40)
# the two buckets behind each engine, with the outline of those in the source (1200 faces each there)
OUTB=[(0,.785),(.25,.727),(.45,.670),(.60,.585),(.68,.519)]
for e,(x,y,z) in dict(LO=(-4.19,-3.408,10.754),LI=(-6.24,-3.151,6.398),RI=(-6.24,-3.151,-6.398),RO=(-4.19,-3.408,-10.754)).items():
    for i in '12':
        g=ob('bucket'+e+i,40,''); sd=(1 if (z>0)==(i=='2') else -1); A_=[math.radians(t) for t in np.linspace(-88,88,10)]; at=lambda q,t,k:(x+q[0],y+(q[1]+k)*math.sin(t),z+sd*(q[1]+k)*math.cos(t))
        for t0,t1 in zip(A_,A_[1:]):
            m=(t0+t1)/2; up=[.35,math.sin(m),sd*math.cos(m)]
            for q0,q1 in zip(OUTB,OUTB[1:]):
                g.quad([at(q0,t0,0),at(q0,t1,0),at(q1,t1,0),at(q1,t0,0)],'metal',up); g.quad([at(q0,t0,-.03),at(q0,t1,-.03),at(q1,t1,-.03),at(q1,t0,-.03)],'hot',[-k for k in up])
            for q,k in((OUTB[0],-1),(OUTB[-1],1)): g.quad([at(q,t0,0),at(q,t1,0),at(q,t1,-.03),at(q,t0,-.03)],'metal',[k,0,0])
        for t,k in((A_[0],-1),(A_[-1],1)):
            for q0,q1 in zip(OUTB,OUTB[1:]): g.quad([at(q0,t,0),at(q1,t,0),at(q1,t,-.03),at(q0,t,-.03)],'metal',[0,0,-sd])
# ---- what is behind the openings
GND=-7.359
for c in comps(D['trous']):
    lo,hi=box(D['trous'],c); k=len(c)
    if k==416: dst,mat='duct','dark'
    elif k==64: dst,mat='rootduct','dark'
    elif k==55: dst,mat='mainbay','bay'
    elif k==34: dst,mat='nosebay','bay'
    elif k==16 and hi[0]<3: continue # behind the slats
    else: dst,mat='tailwall','frame'
    if dst=='duct': # its rear end lay in the skin of the nozzle
        ax=min(((-3.408,10.754,-4.35),(-3.151,6.398,-6.4),(-3.151,-6.398,-6.4),(-3.408,-10.754,-4.35)),key=lambda e:abs(e[1]-(lo[2]+hi[2])/2)); put('trous',dst,mat,S=c,at=lambda P,e=ax:np.array([[p[0],e[0]+(p[1]-e[0])*.94,e[1]+(p[2]-e[1])*.94] if p[0]>e[2] else p for p in P])); continue
    put('trous',dst,mat,S=c,at=(lambda P:np.stack([P[:,0],np.minimum(P[:,1],GND+2.12),P[:,2]],1)) if dst=='mainbay' else None) # the wheel bays end below the floor of the hold
# ---- the hold: 20 m long, 3.45 wide and 3.40 high, its floor 2.20 above the ground. Behind it the inside of the skin, as far as the doors go
GND=-7.359; FL=GND+2.20; X0,X1=-15.4,4.51; SEC=[(FL,1.725),(FL+1.9,1.725),(FL+2.85,1.42),(FL+3.30,.80),(FL+3.40,0.)]; room=ob('holdroom',30,'')
pts=[(y,z) for y,z in SEC]+[(y,-z) for y,z in SEC[-2::-1]]; mid=np.array([0,FL+1.7,0])
for (y0,z0),(y1,z1) in zip(pts,pts[1:]):
    for x0,x1 in zip(np.linspace(X0,X1,5),np.linspace(X0,X1,5)[1:]): room.quad([(x0,y0,z0),(x0,y1,z1),(x1,y1,z1),(x1,y0,z0)],'hold',[0,mid[1]-(y0+y1)/2,-(z0+z1)/2])
room.quad([(X0,FL,1.725),(X0,FL,-1.725),(X1,FL,-1.725),(X1,FL,1.725)],'floor',[0,1,0])
for j in range(1,len(pts)-1): room.quad([(X0,*pts[0]),(X0,*pts[j]),(X0,*pts[j+1]),(X0,*pts[0])],'hold',[1,0,0])
VV=[];FF=[]
for P in SKIN: b=len(VV); VV+=[tuple(p) for p in P]; FF.append((b,b+1,b+2))
BV=BVHTree.FromPolygons(VV,FF)
def out(x,y,z): # where the skin is, seen from the middle of the hold
    o=Vector((x,-3.3,0)); d=Vector((0,y+3.3,z)); d.normalize(); h=BV.ray_cast(o,d,6)[0]; return (-3.3+d.y*2.36,d.z*2.36) if h is None else (h.y,h.z)
rim_=[(y,z,out(X1+.02,y,z)) for y,z in pts]
for (y0,z0,a),(y1,z1,b) in zip(rim_,rim_[1:]):
    if a and b: room.quad([(X1,y0,z0),(X1,y1,z1),(X1,*b),(X1,*a)],'hold',[1,0,0])
n_=0
for P in SKIN: # the inside of the skin behind the hold, 6 cm in
    if P[:,0].min()<4.4 or P[:,0].max()>19.2: continue
    k=np.cross(P[1]-P[0],P[2]-P[0]); l=np.linalg.norm(k)
    if l<1e-7: continue
    room.add((P-k/l*.06)[::-1],[(0,0)]*3,'hold'); n_+=1
def top(x): h=BV.ray_cast(Vector((x,-2.6+.1*(x-5),.52)),Vector((0,1,0)),6)[0]; return h.y-.05 if h is not None else None
T_=[(x,top(x)) for x in np.arange(9,19.3,1.)]
for (x0,y0),(x1,y1) in zip(T_,T_[1:]): # below the fin
    if y0 is not None and y1 is not None: room.quad([(x0,y0,-.52),(x0,y0,.52),(x1,y1,.52),(x1,y1,-.52)],'hold',[0,-1,0])
print('inside of the skin',n_,'triangles')
# ---- the fairings of the main wheels: their open edge goes onto the skin, or one looks into the body along it
cnt={}; q3=lambda p:tuple(np.round(p,3)); FA=[(P,U) for P,U in tris(D['caches'])]; to={}; far=0
for P,_ in FA:
    for i in range(3): e=(q3(P[i]),q3(P[(i+1)%3])); cnt[frozenset(e)]=cnt.get(frozenset(e),0)+1
for e,k in cnt.items():
    if k!=1: continue
    for p in e:
        if p in to: continue
        h,n,_,d=BV.find_nearest(Vector(p))
        if h is not None and d<.22: to[p]=np.array(h)-np.array(n)*.012*(1 if n.dot(h-Vector((h.x,-3.3,0)))>0 else -1); far=max(far,d)
print('edge of the fairings: points moved',len(to),'by up to',round(far,3))
for P,U in FA: P=np.array([to.get(q3(p),p) for p in P]); ob('sponson').add(P,SH.body(P))
# the floor on the ramp: as wide as the hold, and narrower where the ramp ends in round corners
RV=[];RF=[]
for P,U in tris(D['cargo0']): b=len(RV); RV+=[tuple(p) for p in P]; RF.append((b,b+1,b+2))
RB=BVHTree.FromPolygons(RV,RF); ramp=ob('rampfloor',30,''); SL=math.tan(math.radians(8.9)); L=[]
for x in(4.53,5.2,6,7,8,8.8,9.36):
    y=FL+.0+(x-4.51)*SL; w=0
    for z in np.arange(0,1.9,.02):
        h=RB.ray_cast(Vector((x,y,z)),Vector((0,-1,0)),3)[0]
        if h is not None: w=z
    L.append((x,y,min(1.725,w-.03)))
print('ramp floor, half its width',[round(q[2],2) for q in L])
for (x0,y0,w0),(x1,y1,w1) in zip(L,L[1:]):
    ramp.quad([(x0,y0,-w0),(x0,y0,w0),(x1,y1,w1),(x1,y1,-w1)],'floor',[0,1,0])
    for s in(1,-1): # its sides, down to the skin
        g=lambda x,y,w:(x,max(float(RB.ray_cast(Vector((x,y,w)),Vector((0,-1,0)),3)[0].y),y-1)+.01,s*w); ramp.quad([(x0,y0,s*w0),(x1,y1,s*w1),g(x1,y1,w1),g(x0,y0,w0)],'hold',[0,0,s])
x,y,w=L[-1]; ramp.quad([(x,y,-w),(x,y,w),(x,y-.25,w),(x,y-.25,-w)],'hold',[1,0,0])
# ---- landing gear: legs of the source, wheels turned anew
low=lambda P:P-[0,.09,0] # the nose wheels stand on the ground too
put('axeAH','gearF','leg',40); put('axeA','gearFaxle','leg',40,at=low)
for a,b in(('G','L'),('D','R')):
    for i in '12': put('axe%s%sH'%(a,i),'gear%s%s'%(b,i),'leg',40); put('axe%s%s'%(a,i),'gear%s%saxle'%(b,i),'leg',40)
    for i,o in(('1','big1'),('2','big2'),('3','leg1'),('3A','fore1'),('3B','aft1'),('4','leg2'),('4A','fore2'),('4B','aft2')): put('porte'+a+i,'geardoor%s%s'%(b,o),lay=SH.body)
    for i in '12': put('porteA'+a+i,'geardoorF%s%s'%(b,i),lay=SH.body)
def wheel(n,c,r,w,hub): # c: middle, r: radius, w: width, hub: radius of the rim
    prof=[(hub,-.38),(hub+.45*(r-hub),-.5),(r-.02,-.33),(r,0),(r-.02,.33),(hub+.45*(r-hub),.5),(hub,.38)]; N=18; A=[2*math.pi*i/N for i in range(N+1)]; at=lambda q,a:np.array(c)+[q[0]*math.cos(a),q[0]*math.sin(a),q[1]*w]
    for q0,q1 in zip(prof,prof[1:]):
        for a0,a1 in zip(A,A[1:]): m=(a0+a1)/2; e=np.array([q1[1]-q0[1],(q0[0]-q1[0])/w]); ob(n,40,'').quad([at(q0,a0),at(q0,a1),at(q1,a1),at(q1,a0)],'tyre',[math.cos(m)*e[0],math.sin(m)*e[0],e[1]])
    for s in(1,-1):
        rim=[(hub,.38*s),(hub*.78,.28*s),(hub*.40,.24*s),(.001,.40*s)]
        for q0,q1 in zip(rim,rim[1:]):
            for a0,a1 in zip(A[::2],A[2::2]): ob(n+'hub',40,'').quad([at(q0,a0),at(q0,a1),at(q1,a1),at(q1,a0)],'rim',[0,0,s])
for src,n in(('roueA','wheelF'),('roueG1','wheelL1'),('roueG2','wheelL2'),('roueD1','wheelR1'),('roueD2','wheelR2')):
    V=np.array(D[src]['V'],float); par=list(range(len(V)))
    def f(i):
        while par[i]!=i: i=par[i]
        return i
    for a,m,r in D[src]['S']:
        for q in r[1:]: par[f(q[0])]=f(r[0][0])
    G={}
    for i in range(len(V)): G.setdefault(f(i),[]).append(i)
    assert len(G)==4
    for g in G.values(): q=V[g]; lo,hi=q.min(0),q.max(0); m=(lo+hi)/2; r=(hi[1]-lo[1])/2; wheel(n,low(m) if src=='roueA' else m,r,hi[2]-lo[2],r*.50)
    print(n,'r',r.round(3),'w',(hi-lo)[2].round(3))
def dump():
    f=open(H+'xml/il76.ac','w'); f.write('AC3Db\n')
    for n,c in MATS: f.write('MATERIAL "%s" rgb %.3f %.3f %.3f  amb 1 1 1  emis 0 0 0  spec 0.2 0.2 0.2  shi 10  trans 0\n'%(n,*c))
    L=[o for o in OUT.values() if o.F]; f.write('OBJECT world\nkids %d\n'%len(L))
    for o in L:
        f.write('OBJECT poly\nname "%s"\n'%o.n+('texture "%s"\n'%o.tex if o.tex else '')+'crease %.1f\nnumvert %d\n'%(o.cr,len(o.V))); f.writelines('%.5f %.5f %.5f\n'%v for v in o.V); f.write('numsurf %d\n'%len(o.F))
        for a,m,r in o.F: f.write('SURF 0x%x\nmat %d\nrefs %d\n'%(0x10|a,m,len(r))); f.writelines('%d %.6f %.6f\n'%q for q in r)
        f.write('kids 0\n')
    f.close(); V=np.concatenate([o.V for o in L]); print('objects',len(L),'triangles',sum(len(o.F) for o in L),'from',V.min(0).round(3),'to',V.max(0).round(3),'size',np.ptp(V,0).round(2)); print({o.n:len(o.F) for o in L})
dump()
# ---- movements, read off the source's file
an=[]; P_=lambda i:'gear/gear[%d]/position-norm'%i
def rot(names,prop,ent,cen,ax): an.append('<animation><type>rotate</type>'+''.join('<object-name>%s</object-name>'%n for n in names)+'<property>%s</property><interpolation>'%prop+''.join('<entry><ind>%g</ind><dep>%g</dep></entry>'%e for e in ent)+'</interpolation><center><x-m>%.4f</x-m><y-m>%.4f</y-m><z-m>%.4f</z-m></center><axis><x>%.5f</x><y>%.5f</y><z>%.5f</z></axis></animation>'%(*cen,*ax))
line=lambda names,prop,ent,a,b:rot(names,prop,ent,[(p+q)/2 for p,q in zip(a,b)],[q-p for p,q in zip(a,b)])
rot([n for n in OUT if n.startswith('gearF') or n.startswith('wheelF')],P_(0),[(0,85),(1,0)],(-14.70944,0,-4.58994),(0,1,0))
m_=lambda p,s:(p[0],p[1]*s,p[2])
for l,s in(('L',1),('R',-1)): # points of the left side; FlightGear's y is to the right, so they are negative
    f=lambda n,g,ent,a,b:line(['geardoor%s%s'%(l,n)],P_(g),ent,*((m_(a,1),m_(b,1)) if s>0 else (m_(b,-1),m_(a,-1))))
    f1,f2=[(0,0),(.15,-85),(.80,-85),(1,0)],[(0,0),(.15,-105),(.70,-105),(1,0)]
    line(['geardoorF%s1'%l],P_(0),f1,*((( -17.38238,-1.07296,-5.28433),(-15.70724,-1.07296,-5.38997)) if s>0 else ((-15.70724,1.07296,-5.38997),(-17.38238,1.07296,-5.28433))))
    line(['geardoorF%s2'%l],P_(0),f2,*(((-15.70724,-.5344,-5.59509),(-14.12224,-.5344,-5.66564)) if s>0 else ((-14.12224,.5344,-5.66564),(-15.70724,.5344,-5.59509))))
    big=[(0,0),(.2,80),(.7,80),(1,0)]; f('big1',1,big,(-4.51258,-.2842,-6.10221),(-1.9198,-.278,-6.12708)); f('big2',1,big,(-1.9198,-.278,-6.12708),(.66663,-.27177,-6.15213))
    f('leg1',1,[(0,0),(.1,-50),(1,-50)],(-3.32402,-3.29916,-5.30371),(-3.02706,-3.29064,-5.30732)); f('leg2',1,[(0,0),(.1,-50),(1,-50)],(-.82181,-3.28802,-5.2516),(-.52414,-3.27932,-5.25541))
    small=lambda v:[(0,0),(.1,v),(.9,v),(1,0)]
    f('fore1',1,small(90),(-3.3241,-3.08602,-5.46605),(-3.32382,-1.81522,-5.7478)); f('aft1',1,small(-90),(-3.02716,-3.07805,-5.46929),(-3.02736,-1.81065,-5.75032)); f('fore2',1,small(90),(-.8224,-3.07986,-5.46172),(-.82245,-1.7765,-5.76916)); f('aft2',1,small(-90),(-.52458,-2.69718,-5.60548),(-.52432,-2.00709,-5.72421))
    for i,x,t in(('1',-3.18118,.8),('2',-.67002,.7)):
        leg=['gear%s%s'%(l,i),'gear%s%saxle'%(l,i),'wheel%s%s'%(l,i),'wheel%s%shub'%(l,i)]; rot(leg,P_(1),[(0,90*s),(1,0)],(x,-2.90504*s,-4.58994),(1,0,0)); rot(leg[1:],P_(1),[(0,90*s),(t,90*s),(1,0)],(x,-3.19368*s,-6.68964),(1,0,0))
# the doors in the tail: the ramp lies level with the floor of the hold, and the two halves on each side swing out. How far those open is an estimate: far enough for the loader between them
LEVEL,SIDE=8.9,-142
rot(['ramp','rampfloor'],'door-T1',[(0,0),(1,LEVEL)],(4.51221,0,-5.75317),(0,1,0))
for i,l,a,b in(('2','L1',(9.11554,-1.91281,-4.03825),(13.08599,-1.75849,-2.98032)),('4','L2',(13.08599,-1.75849,-2.98032),(16.26021,-1.33948,-2.13455))):
    line(['hatch'+l],'door-T'+i,[(0,0),(1,SIDE)],a,b); line(['hatchR'+l[1]],'door-T'+str(int(i)+1),[(0,0),(1,SIDE)],m_(b,-1),m_(a,-1))
for e,x,y,z in(('LO',-3.55078,-10.76038,-3.38982),('LI',-5.60073,-6.39983,-3.13195),('RI',-5.60073,6.39983,-3.13195),('RO',-3.55078,10.76038,-3.38982)): # they slide back and swing to the left and right, over the numbers from 0 to 10
    for i in '12':
        n='bucket'+e+i; P='door-X'+e+i; an.append('<animation><type>translate</type><object-name>%s</object-name><property>%s</property><interpolation><entry><ind>0</ind><dep>0</dep></entry><entry><ind>.2</ind><dep>.2</dep></entry><entry><ind>1</ind><dep>.2</dep></entry></interpolation><axis><x>1</x><y>0</y><z>0</z></axis></animation>'%(n,P))
        rot([n],P,[(0,0),(.2,0),(1,60 if (e[0]=='R')==(i=='1') else -60)],(x,y,z),(0,0,1))
rot(['crewdoorL'],'door-L1',[(0,0),(1,-165)],(-15.63089,-2.30522,-3.77002),(0,0,1)); rot(['crewdoorR'],'door-R1',[(0,0),(1,165)],(-15.63089,2.30522,-3.77002),(0,0,1))
open(H+'xml/il76.xml','w').write('<?xml version="1.0"?>\n<PropertyList>\n'+'\n'.join(an)+'\n</PropertyList>\n')
