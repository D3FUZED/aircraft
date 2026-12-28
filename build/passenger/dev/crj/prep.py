# usage: prep.py crj9|crjx   -> xml/<type>.ac, xml/<type>.xml
# Bombardier CRJ900 and CRJ1000 from FlightGear's collection (fgaddon, trunk/Aircraft/CRJ700-family, revision 22033: shapes and pictures CC BY 4.0, movements GPL 2), brought to the maker's measures:
# half a metre more wing on each side, standing on its wheels as the planning paper has it (nose 1.1 degrees down), closed cabin windows (they are painted), engines and gear in one file with the body.
# Axes of the .ac file: x back, y up, z left. Of the movements (FlightGear): x back, y right, z up.
import sys,re,math,numpy as np,bpy
from mathutils import Vector
from mathutils.geometry import tessellate_polygon
H='/work/w4/'; sys.path.insert(0,H)
from acn import parse
sys.path.insert(0,H+'dev/crj')
from sheet import Sheet
T=sys.argv[1]; LONG=T=='crjx'; SH=Sheet(T); SRC='/work/originals/flightgear/fgaddon/Aircraft/CRJ700-family/Models/'; NAME='CRJ1000' if LONG else 'CRJ900'; TEX=T+'.png'
A,ma=parse(SRC+NAME+'.ac'); D={o['name']:o for o in A}
NOSE_=(-17.532,0,-3.201) if LONG else (-16.172,0,-3.201); MAIN_=(1.506,0,-3.357) if LONG else (1.356,0,-3.357); ENG_=(10.086,2.27,-.31) if LONG else (8.736,2.27,-.31)
MATS=[('white',(.93,.94,.95)),('chrome',(.74,.75,.77)),('bay',(.21,.22,.23)),('frame',(.17,.18,.19)),('glass',(.12,.15,.18)),('lens',(.80,.83,.86)),('tyre',(.12,.12,.13)),('steel',(.60,.62,.64)),('dark',(.10,.10,.11)),('leg',(.80,.81,.82)),('lining',(.80,.78,.74)),('step',(.36,.37,.39)),('hot',(.42,.41,.40)),('panel',(.64,.64,.64))]; MI={n:i for i,(n,_) in enumerate(MATS)}
# ---- standing: the line through the lowest points of the wheels becomes level
p0,p1=np.array([NOSE_[0],NOSE_[2]-.258]),np.array([MAIN_[0],MAIN_[2]-.4533]); g=math.atan2(p1[1]-p0[1],p1[0]-p0[0]); c_,s_=math.cos(-g),math.sin(-g); print('%s stands %.2f degrees nose down'%(T,math.degrees(-g)))
def turn(x,y): return x*c_-y*s_,x*s_+y*c_ # x back, y up
HALF=(26.17 if LONG else 24.85)/2; W0=12.581131 if LONG else 11.954875; K=(HALF-2.5)/(W0-2.5)
SPAN=lambda z:np.sign(z)*np.where(np.abs(z)>2.5,2.5+(np.abs(z)-2.5)*K,np.abs(z))
class Obj:
    def __init__(s,n,cr,tex): s.n,s.cr,s.tex=n,cr,tex; s.V=[]; s.F=[]; s.at={}
    def v(s,p):
        k=tuple(np.round(p,5))
        if k not in s.at: s.at[k]=len(s.V); s.V.append(tuple(map(float,p)))
        return s.at[k]
    def add(s,P,U,m='white',two=0):
        Q=[]
        for p in P: x,y=turn(p[0],p[1]); Q.append((x,y,p[2]))
        s.F.append((0x20 if two else 0,MI[m],[(s.v(p),float(u[0]),float(u[1])) for p,u in zip(Q,U)]))
    def quad(s,q,m,ref):
        q=[np.array(x,float) for x in q]; n=np.cross(q[1]-q[0],q[2]-q[0]); q=q if n@np.array(ref,float)>=0 else q[::-1]; s.add([q[0],q[1],q[2]],[(0,0)]*3,m); s.add([q[0],q[2],q[3]],[(0,0)]*3,m)
SKIN=re.compile('^(fuselageskin|fairing|door|pylons|geardoorF)')
def lay(n,P,U): # the new place in the picture, or a plain colour
    if n in('fin','rudder'): return SH.fin(P),None
    if not SKIN.match(n): return (SH.rest(U),None) if U[:,1].max()<.6345 else (SH.body(P),None)
    if n.startswith('geardoorF') or n=='fairing' or SH.off(P,U)<.02: return SH.body(P),None # two pieces of the CRJ1000's fairing lie beside their place in the source's picture
    return None,'panel' if U[:,1].min()>.9 and U[:,0].min()>.38 and U[:,0].max()<.5 else 'dark'
OUT={}
def ob(n,cr=30,tex=TEX): return OUT.setdefault(n,Obj(n,cr,tex))
def tris(o):
    V=np.array(o['V'],float)
    for a,m,r in o['S']:
        if len(r)<3: continue
        if len(r)==3: L=[(0,1,2)]
        else:
            P=[Vector(V[q[0]]) for q in r]; n=sum((P[i].cross(P[(i+1)%len(P)]) for i in range(len(P))),Vector()); L=[]
            for t in tessellate_polygon([P]): k=(P[t[1]]-P[t[0]]).cross(P[t[2]]-P[t[0]]); L.append(t if k.dot(n)>=0 else t[::-1])
        for t in L:
            q=[r[i] for i in t]
            if len({i[0] for i in q})==3: yield a,V[[i[0] for i in q]],np.array([[i[1],i[2]] for i in q])
def put(src,dst,mat=None,cr=30,keep=lambda P:True,wing=False,D_=D,at=None):
    g=ob(dst,cr,'' if mat else TEX)
    for a,P,U in tris(D_[src]):
        if not keep(P): continue
        P0=P; P=P.copy()
        if wing: P[:,2]=SPAN(P[:,2])
        if at: P=at(P)
        if mat: g.add(P,[(0,0)]*3,mat,a&0x20); continue
        U,m=lay(dst,P0,U); g.add(P,U,m or 'white',a&0x20) if not m else ob(dst+'plain',cr,'').add(P,[(0,0)]*3,m,a&0x20)
# ---- the skin with its cabin windows closed
TR=[(P,U) for n in ('Fuselage.001','Fuselage_0') if n in D for a,P,U in tris(D[n])]
key=lambda p:tuple(np.round(p,3)); E={}
for P,U in TR:
    for i in range(3): E[(key(P[i]),key(P[(i+1)%3]))]=(P[i],U[i])
nxt={b:a for a,b in E if (b,a) not in E and a!=b and -.81<min(a[1],b[1]) and max(a[1],b[1])<-.44 and abs(a[2])>1.2 and abs(b[2])>1.2 and (-14.2 if LONG else -12.9)<min(a[0],b[0]) and max(a[0],b[0])<8.8}; at={a:E[(a,b)] for a,b in E if nxt.get(b)==a}; PANES=[]
while nxt:
    c=s0=next(iter(nxt)); L=[]
    while c in nxt: a=nxt.pop(c); L.append(at[a]); c=a
    P=np.array([p for p,_ in L]); assert len(L)>=16 and c==s0,(len(L),P.mean(0)); lo,hi=P.min(0),P.max(0); sd=np.sign(P[:,2].mean()); PANES.append(((lo+hi)/2,hi-lo,sd))
    cy=(lo[1]+hi[1])/2; o=np.argsort(abs(P[:,1]-cy))[:4]; cp=np.array([(lo[0]+hi[0])/2,cy,P[o,2].mean()]); cu=np.mean([u for _,u in L],0)
    for i in range(len(L)):
        p,q=L[i],L[(i+1)%len(L)]; Q=np.array([p[0],q[0],cp]); W=np.array([p[1],q[1],cu])
        if np.cross(Q[1]-Q[0],Q[2]-Q[0])[2]*sd<0: Q,W=Q[::-1],W[::-1]
        TR.append((Q,W))
print('cabin windows closed',len(PANES),sorted(round(float(c[0]),2) for c,_,s in PANES if s>0))
sk=ob('fuselageskin')
for P,U in TR:
    U,m=lay('fuselageskin',P,U); (sk.add(P,U) if not m else ob('innerpanel',30,'').add(P,[(0,0)]*3,m))
pn=ob('CabinPane',30,'')
for c,z,s in PANES: x,y,w,h,q=c[0],c[1],z[0]-.05,z[1]-.05,s*(abs(c[2])+.08); pn.quad([(x-w/2,y-h/2,q),(x+w/2,y-h/2,q),(x+w/2,y+h/2,q),(x-w/2,y+h/2,q)],'glass',(0,0,s))
for n in('APUDoor','PwrHatch'): put(n,'fuselageskin')
put('Belly.001','fairing')
# ---- doors
put('LeftDoor','doorL1'); put('LeftDoorInt','doorL1in','lining'); put('Stairs','doorL1steps','step'); put('StairHandles','doorL1rail','steel',50)
put('RightDoor','doorR1'); put('RightDoorInt','doorR1in','lining'); put('CargoDoorFwd','doorC1'); put('CargoDoorAft','doorC2'); put('CargoDoorCtr','doorC3')
# ---- windscreen, wells, small parts
put('CockpitWindows','screen','glass'); put('CockpitFrame','screenframe','frame'); put('Antennas','aerials','white'); put('NoseGearWell','nosebay','bay'); put('MainGearWellS','mainbay','bay')
put('LandingLtCases','lampcase','bay',wing=True); put('LandingLtLens','lamplens','lens',wing=True)
# ---- wings and tail
for n in('Wings.001','WingChrome','AileronL','AileronR','FlapL1','FlapL2','FlapR1','FlapR2','SlatsL','SlatsR','Winglets',*('Spoiler%s%d'%(s,i) for s in 'LR' for i in(1,2,3,4))): put(n,{'Wings.001':'wings','WingChrome':'wings','Winglets':'winglets'}.get(n,n.lower()),wing=True)
put('Vstab.001','fin'); put('Rudder','rudder'); put('Hstabs','hstab'); put('ElevatorL','elevator'); put('ElevatorR','elevator'); put('EnginePylons','pylons')
# ---- engines: one file, put in place twice. The fan is a dark disc: the game cuts it out and puts real blades in
E_={o['name']:o for o in parse(SRC+'CRJ700-engine.ac')[0]}
for s in(1,-1): # left, right
    h=math.radians(1)*s; ch,sh=math.cos(h),math.sin(h); place=lambda P,s=s,ch=ch,sh=sh:np.stack([P[:,0]*ch+P[:,2]*sh+ENG_[0],P[:,1]+ENG_[2],-P[:,0]*sh+P[:,2]*ch+s*ENG_[1]],1); n='L' if s>0 else 'R'
    put('Nacelle','nacelle'+n,None,40,D_=E_,at=place); put('Reverser','reverser'+n,None,40,D_=E_,at=place)
    put('Intake','intake'+n,'chrome',40,D_=E_,at=place); put('Interior','duct'+n,'dark',40,D_=E_,at=place); put('Nozzle','nozzle'+n,'hot',40,D_=E_,at=place)
    for q in('NacelleRear','ReverserRear','NozzleRear','InteriorFront'): put(q,'duct'+n,'dark',40,D_=E_,at=place)
    g=ob('disc'+n,30,''); N=20; r=.665; ring=[np.array([[-.5,r*math.cos(a),r*math.sin(a)]]) for a in np.linspace(0,2*math.pi,N,endpoint=False)]; mid=place(np.array([[-.5,0,0]]))[0]
    for i in range(N):
        q=np.array([place(ring[i])[0],place(ring[(i+1)%N])[0],mid]); q=q if np.cross(q[1]-q[0],q[2]-q[0])[0]<0 else q[::-1]; g.add(q,[(0,0)]*3,'dark')
# ---- landing gear
G={o['name']:o for f in('maingear','nosegear') for o in parse(SRC+'CRJ700-%s.ac'%f)[0]}
def mv(o): return lambda P:P+np.array([o[0],o[2],0])
for s,n in((1,'L'),(-1,'R')):
    for q in('LowerFrontScissor','LowerRearScissor','LowerStrut','UpperFrontScissor','UpperRearScissor','UpperStrut','Axle'): put(n+'G'+q,'gear'+n,'leg',40,D_=G,at=mv(MAIN_))
    put(n+'GLowerRetract','gear%slinkA'%n,'steel',40,D_=G,at=mv(MAIN_)); put(n+'GUpperRetract','gear%slinkB'%n,'steel',40,D_=G,at=mv(MAIN_))
    rim=lambda P:np.hypot(P[:,0],P[:,1]).max()<.262
    put(n+'GTires','wheel'+n,'tyre',40,keep=lambda P:not rim(P),D_=G,at=mv(MAIN_)); put(n+'GTires','wheel%shub'%n,'steel',40,keep=rim,D_=G,at=mv(MAIN_))
for q in('NGLowerScissor','NGLowerStrut','NGScissorAnchor','NGUpperScissor','NGUpperStrut','NGAxle'): put(q,'gearF','leg',40,D_=G,at=mv(NOSE_))
rim=lambda P:np.hypot(P[:,0],P[:,1]).max()<.142
put('NGTires','wheelF','tyre',40,keep=lambda P:not rim(P),D_=G,at=mv(NOSE_)); put('NGTires','wheelFhub','steel',40,keep=rim,D_=G,at=mv(NOSE_))
for s in 'LR':
    for i in '12': put('Gear%sDoor%s'%(s,i),'geardoor%s%s'%(s,i)); put('Gear%sDoor%sInt'%(s,i),'geardoor%s%sin'%(s,i),'leg')
    put('GearNDoor'+s,'geardoorF'+s); put('GearNDoor%sInt'%s,'geardoorF%sin'%s,'leg')
put('GearNDoorC','geardoorFC'); put('GearNDoorCInt','geardoorFCin','leg')
def dump():
    f=open(H+'xml/%s.ac'%T,'w'); f.write('AC3Db\n')
    for n,c in MATS: f.write('MATERIAL "%s" rgb %.3f %.3f %.3f  amb 1 1 1  emis 0 0 0  spec 0.2 0.2 0.2  shi 10  trans 0\n'%(n,*c))
    L=[o for o in OUT.values() if o.F]; f.write('OBJECT world\nkids %d\n'%len(L))
    for o in L:
        f.write('OBJECT poly\nname "%s"\n'%o.n+('texture "%s"\n'%o.tex if o.tex else '')+'crease %.1f\nnumvert %d\n'%(o.cr,len(o.V))); f.writelines('%.5f %.5f %.5f\n'%v for v in o.V); f.write('numsurf %d\n'%len(o.F))
        for a,m,r in o.F: f.write('SURF 0x%x\nmat %d\nrefs %d\n'%(0x10|a,m,len(r))); f.writelines('%d %.6f %.6f\n'%q for q in r)
        f.write('kids 0\n')
    f.close(); V=np.concatenate([o.V for o in L]); print('objects',len(L),'triangles',sum(len(o.F) for o in L),'size',np.ptp(V,0).round(2))
dump()
# ---- movements, read off the source's files, turned with the aircraft
an=[]
def pt(p): x,z=turn(p[0],p[2]); return x,p[1],z
def one(kind,names,prop,ent,cen,ax):
    c=pt(cen); a=pt(ax); an.append('<animation><type>%s</type>'%kind+''.join('<object-name>%s</object-name>'%n for n in names)+'<property>%s</property><interpolation>'%prop+''.join('<entry><ind>%g</ind><dep>%g</dep></entry>'%e for e in ent)+'</interpolation><center><x-m>%.4f</x-m><y-m>%.4f</y-m><z-m>%.4f</z-m></center><axis><x>%.5f</x><y>%.5f</y><z>%.5f</z></axis></animation>'%(*c,*a))
rot=lambda *a:one('rotate',*a); mov=lambda *a:one('translate',*a); P_=lambda i:'gear/gear[%d]/position-norm'%i; DX=-1.36 if LONG else 0.
L1=[n for n in OUT if n.startswith('doorL1')]; R1=[n for n in OUT if n.startswith('doorR1')]
rot(L1,'door/L1',[(0,0),(1,150)],(-13.45+DX,-1.139,-1.796),(1,0,0)) # the stairs are the inside of the door; it stops a hand's width above the ground
rot(R1,'door/R1',[(0,0),(1,180)],(-13.68+DX,1.43,-1),(0,0,1)) # only until finish.py lets it swing forward, parallel to the body
a_=.07 if LONG else .05
mov(['doorC2'],'door/C2',[(0,0),(.1,a_),(1,a_)],(7.99-DX,-.613,-1.123),(-.0506,1.2263,.1617)); rot(['doorC2'],'door/C2',[(0,0),(.1,0),(1,-33 if LONG else -35)],(7.967-DX,0,-1.042),(1.09,.061,.0108)) # in, and up along the inside of the wall
for n,x,t,w in(('C1',-7.8381,(0,.7157,.9513),25),('C3',-5.0849,(0,.7103,.9736),30 if LONG else 25)): # off the skin, and down round the belly
    k=np.hypot(*t[1:]); mov(['door'+n],'door/'+n,[(0,0),(.1,-.1),(1,-.1)],(x,-.366,-1.61),tuple(q/k for q in t)); rot(['door'+n],'door/'+n,[(0,0),(.1,0),(1,w)],(x,-.008,-1.13),(1,0,0))
for s,n,i in((-1,'L',1),(1,'R',2)): # FlightGear's y is to the right
    leg=[q for q in OUT if re.match('(gear|wheel)%s'%n,q)]; X=MAIN_[0]; Z=MAIN_[2]
    rot(leg,P_(i),[(0,-90*s),(.1,-90*s),(.9,0),(1,0)],(X,1.86*s,Z+1.337),(1,0,0))
    rot(['gear%slinkA'%n,'gear%slinkB'%n],P_(i),[(0,71),(.2,71),(.9,0),(1,0)],(X-.0576,2.0081*s,Z+.7376),(-.0179*s,.0048,0)); rot(['gear%slinkB'%n],P_(i),[(0,180),(.2,180),(.9,0),(1,0)],(X-.113,1.8013*s,Z+.8156),(.0349*s,-.0093,0))
    both=[q for q in OUT if q.startswith('geardoor%s'%n)]; low=[q for q in both if q.startswith('geardoor%s2'%n)]
    rot(both,P_(i),[(0,0),(.2,0),(.8,90*s),(1,90*s)],(X,2.184*s,-2.266),(1,0,0)); rot(low,P_(i),[(0,0),(.4,80*s),(1,80*s)],(X,1.862*s,-2.279),(1,0,0))
rot([q for q in OUT if re.match('(gear|wheel)F',q)],P_(0),[(0,118),(.1,118),(.9,0),(1,0)],(NOSE_[0]-.055,0,NOSE_[2]+.969),(0,1,0))
for s,n in((-1,'L'),(1,'R')): rot(['geardoorF'+n,'geardoorF%sin'%n],P_(0),[(0,0),(.2,85),(1,85)],(-17.253+DX,.345*s,-2.041),(.782*s,0,-.272*s))
rot(['geardoorFC','geardoorFCin'],P_(0),[(0,0),(.1,0),(.9,-120),(1,-120)],(-16.098+DX,0,-2.344),(0,1,0))
open(H+'xml/%s.xml'%T,'w').write('<?xml version="1.0"?>\n<PropertyList>\n'+'\n'.join(an)+'\n</PropertyList>\n')
