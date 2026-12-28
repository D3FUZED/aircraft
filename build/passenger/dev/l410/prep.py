# usage: prep.py   -> xml/l410.ac, xml/l410.xml, dev/l410/Default.png
# Let L-410 UVP-E20 from the free model of FlightGear's collection (fgaddon, trunk/Aircraft/Let-L410, revision 22033, GPL 2), brought to the maker's measures:
# 0.19 m more wing on each side, tanks at the wing tips, closed cabin windows (they are painted), one front hold door on the right, the passenger door with its ladder. Axes of the .ac file: x back, y up, z left.
import sys,re,math,numpy as np
from collections import defaultdict
from PIL import Image,ImageFilter
H='/work/w4/'; sys.path.insert(0,H)
from acn import parse
SRC='/work/originals/flightgear/fgaddon/Aircraft/Let-L410/Models/'; A,ma=parse(SRC+'l410.ac'); D={o['name']:o for o in A}
MATS=[('white',(.93,.94,.95)),('chrome',(.72,.73,.75)),('bay',(.20,.21,.22)),('glass',(.12,.15,.18)),('lens',(.80,.83,.86)),('tyre',(.12,.12,.13)),('steel',(.56,.58,.60)),('dark',(.10,.10,.11)),('ladder',(.70,.72,.74)),('wall',(.80,.78,.74)),('floor',(.27,.28,.31)),('seat',(.17,.23,.36)),('end',(.62,.60,.56)),('day',(.74,.84,.93))]; MI={n:i for i,(n,_) in enumerate(MATS)}
SPAN=lambda z:np.sign(z)*(np.abs(z)+np.clip((np.abs(z)-6)/3.556,0,None)*.185)
class Obj:
    def __init__(s,n,cr=30,tex='l410.png'): s.n,s.cr,s.tex=n,cr,tex; s.V=[]; s.F=[]; s.at={}
    def v(s,p):
        k=tuple(np.round(p,5))
        if k not in s.at: s.at[k]=len(s.V); s.V.append(tuple(map(float,p)))
        return s.at[k]
    def add(s,P,U,m='white',two=0): s.F.append((0x20 if two else 0,MI[m],[(s.v(p),float(u[0]),float(u[1])) for p,u in zip(P,U)]))
    def quad(s,q,m,ref): # plain four corners, seen from the side of `ref`
        q=[np.array(x,float) for x in q]; n=np.cross(q[1]-q[0],q[2]-q[0]); q=q if n@np.array(ref,float)>=0 else q[::-1]; s.add([q[0],q[1],q[2]],[(0,0)]*3,m); s.add([q[0],q[2],q[3]],[(0,0)]*3,m)
OUT={}
def ob(n,cr=30,tex='l410.png'): return OUT.setdefault(n,Obj(n,cr,tex))
def tris(o):
    V=np.array(o['V'],float)
    for a,m,r in o['S']:
        if len(r)<3: continue
        for k in range(1,len(r)-1): q=(r[0],r[k],r[k+1]); yield a,np.array([V[i[0]] for i in q]),np.array([[i[1],i[2]] for i in q])
def put(src,dst,mat=None,cr=30,keep=lambda P:True,wing=False):
    g=ob(dst,cr,'' if mat else 'l410.png')
    for a,P,U in tris(D[src]):
        if not keep(P): continue
        if wing: P=P.copy(); P[:,2]=SPAN(P[:,2])
        g.add(P,U if not mat else [(0,0)]*3,mat or 'white',a&0x20)
# ---- the skin, with the right front door and the left bag door closed in it
TR=[(P,U) for n in('fuselage','porte','portebagageG') for a,P,U in tris(D[n])]
key=lambda p:tuple(np.round(p,3)); E=defaultdict(list)
for P,U in TR:
    for i in range(3): E[(key(P[i]),key(P[(i+1)%3]))].append((P[i],U[i]))
open_=[(a,b) for a,b in E if (b,a) not in E and a!=b and .02<min(a[1],b[1]) and max(a[1],b[1])<.42 and -3.3<a[0]<1.2 and -3.3<b[0]<1.2 and abs(a[2])>.95 and abs(b[2])>.95]
nxt={b:(a,)+E[(a,b)][0] for a,b in open_}; at={} ; PANES=[]
for a,b in open_: at[a]=E[(a,b)][0]
while nxt: # one cabin window after the other, closed with level strips so that the side stays flat
    s0=next(iter(nxt)); c=s0; L=[]
    while c in nxt: a=nxt.pop(c)[0]; L.append(at[a]); c=a
    P=np.array([p for p,_ in L])
    if len(L)<8: print('odd hole',P.mean(0)); continue
    PANES.append(((P[:,0].min()+P[:,0].max())/2,(P[:,1].min()+P[:,1].max())/2,float(np.sign(P[:,2].mean())),np.ptp(P[:,0]),np.ptp(P[:,1]),abs(P[:,2]).max()))
    cp,cu=P.mean(0),np.mean([u for _,u in L],0)
    for i in range(len(L)):
        p,q=L[i],L[(i+1)%len(L)]; Q=np.array([p[0],q[0],cp]); W=np.array([p[1],q[1],cu])
        if np.cross(Q[1]-Q[0],Q[2]-Q[0])[2]*cp[2]<0: Q,W=Q[::-1],W[::-1]
        TR.append((Q,W))
print('cabin windows closed',len(PANES),[(round(x,2),int(s)) for x,_,s,*_ in sorted(PANES)])
sk=ob('fuselageskin')
for P,U in TR: sk.add(P,U)
pn=ob('CabinPane',30,'')
for x,y,s,w,h,z in PANES: pn.quad([(x-w/2,y-h/2,s*(z+.004)),(x+w/2,y-h/2,s*(z+.004)),(x+w/2,y+h/2,s*(z+.004)),(x-w/2,y+h/2,s*(z+.004))],'glass',(0,0,s))
# ---- doors
put('portesoute1','doorfront'); put('portesoute2','doormain'); put('vitreporte','doormainglass','glass'); put('portebagageD','bagdoor')
# the ladder: three steps on two rails, folded up inside the doorway while the door is closed. Drawn as it stands outside; the animation brings it in
SILL,GND=-.80,-1.77; g=ob('ladder',30,''); XA,XB=.36,.96; z0,z1=1.02,1.38; top,foot=np.array([0,SILL,z0]),np.array([0,GND+.05,z1])
def beam(a,b,w,h,m): # square bar from a to b
    a,b=np.array(a,float),np.array(b,float); d=(b-a)/np.linalg.norm(b-a); e=np.cross(d,[0,1.,0]) if abs(d[1])<.9 else np.cross(d,[1.,0,0]); e/=np.linalg.norm(e); f=np.cross(d,e); c=[(-1,-1),(1,-1),(1,1),(-1,1)]; R=[[p+e*w/2*i+f*h/2*j for i,j in c] for p in(a,b)]
    for k in range(4): g.quad([R[0][k],R[0][(k+1)%4],R[1][(k+1)%4],R[1][k]],m,e*(c[k][0]+c[(k+1)%4][0])+f*(c[k][1]+c[(k+1)%4][1]))
    g.quad(R[0],m,-d); g.quad(R[1],m,d)
for x in(XA,XB): beam(top+[x,.02,0],foot+[x,0,0],.045,.045,'ladder')
for t in(.30,.62,.94): p=top+(foot-top)*t; beam(p+[XA,0,.02],p+[XB,0,.02],.03,.20,'steel')
# ---- wings, tail, engines
for n in('ailes','aileronG','aileronD','ailerontrim','boutaileG','boutaileD','spoilerG','spoilerD',*('volet%s%d'%(s,i) for s in 'GD' for i in(1,2,3,4))): put(n,{'ailes':'wings'}.get(n,n),wing=True)
put('ailes2','hstab'); put('direction','rudder'); put('directiontrim','rudder')
for n in('profondeurG','profondeurD','profondeurtrimG','profondeurtrimD'): put(n,'elevator')
put('moteurs','nacelle'); put('echappes','exhaust','dark'); put('antennes','aerials'); put('ajout','fintop')
put('vitres','screen','glass',keep=lambda P:P[:,0].mean()<-3.6 and P[:,1].mean()>0); put('vitres','noselens','lens',keep=lambda P:P[:,0].mean()<-6.5)
ok=lambda P:not(-.2<P[:,0].mean()<1.25 and P[:,2].mean()>.4 and P[:,1].mean()<.75) and not(P[:,0].mean()<-3.6 and P[:,1].mean()>-.35)
put('trous','mainbay','bay',keep=ok)
def low(p): return (p[0],min(p[1],-.83),p[2]) if abs(p[2])<1.06 and -1.9<p[0]<-.5 and p[1]<.7 else p # the wells for the main wheels stay under the floor of the cabin
OUT['mainbay'].V=[low(p) for p in OUT['mainbay'].V]
put('vitreslampes','lamplens','lens',wing=True)
# ---- the round middle of the propellers; the blades are drawn by the game (engines.json)
PR={o['name']:o for o in parse(SRC+'Propeller/propeller.ac')[0]}
for s in(1,-1):
    g=ob('spinner',40)
    for a,P,U in tris(PR['bol']): g.add(P+np.array([-3.602,.8154,s*2.3282]),[(0,0)]*3,'chrome')
# ---- the cabin, seen through the open door: floor, walls, windows and 19 seats
g=ob('cabinroom',30,''); XF,XR,D0,D1=-3.5,1.3,-.125,1.15; PF=[(-.79,.76),(-.55,.89),(-.3,.94),(0,.965),(.3,.92),(.58,.83),(.72,.72)]; mid_=(XF+XR)/2
for s in(1,-1):
    for (ya,ha),(yb,hb) in zip(PF,PF[1:]):
        for x0,x1 in(((XF,D0),(D1,XR)) if s>0 else ((XF,XR),)): g.quad([[x0,ya,s*ha],[x1,ya,s*ha],[x1,yb,s*hb],[x0,yb,s*hb]],'wall',[0,0,-s])
        if s>0:
            for x,r in((D0,1),(D1,-1)): g.quad([[x,ya,ha],[x,ya,ha+.09],[x,yb,hb+.09],[x,yb,hb]],'wall',[r,0,0])
g.quad([[XF,-.79,-.76],[XR,-.79,-.76],[XR,-.79,.80],[XF,-.79,.80]],'floor',[0,1,0]); g.quad([[XF,.72,-.72],[XR,.72,-.72],[XR,.72,.76],[XF,.72,.76]],'wall',[0,-1,0])
for x,r in((XF,1),(XR,-1)):
    for (ya,ha),(yb,hb) in zip(PF,PF[1:]): g.quad([[x,ya,-ha],[x,ya,ha],[x,yb,hb],[x,yb,-hb]],'end',[r,0,0])
g.quad([[XF+.01,-.78,-.28],[XF+.01,-.78,.28],[XF+.01,.66,.28],[XF+.01,.66,-.28]],'bay',[1,0,0]) # the way to the pilots
for s,xs in((1,(-3.04,-2.58,-2.11,-1.57,-1.06,-.47)),(-1,(-3.04,-2.58,-2.11,-1.57,-1.06,-.49,-.02,.47,.94))):
    for x in xs: g.quad([[x-.14,.05,s*.950],[x+.14,.05,s*.950],[x+.14,.37,s*.892],[x-.14,.37,s*.892]],'day',[0,0,-s])
def box(x0,x1,y0,y1,z0,z1):
    for q,r in(([[x0,y0,z0],[x0,y0,z1],[x0,y1,z1],[x0,y1,z0]],[-1,0,0]),([[x1,y0,z0],[x1,y0,z1],[x1,y1,z1],[x1,y1,z0]],[1,0,0]),([[x0,y0,z0],[x1,y0,z0],[x1,y1,z0],[x0,y1,z0]],[0,0,-1]),([[x0,y0,z1],[x1,y0,z1],[x1,y1,z1],[x0,y1,z1]],[0,0,1]),([[x0,y1,z0],[x0,y1,z1],[x1,y1,z1],[x1,y1,z0]],[0,1,0])): g.quad(q,'seat',r)
rows=[(-3.02+.7*i,z) for i in range(4) for z in(.62,)]+[(-3.02+.7*i,z) for i in range(6) for z in(-.66,-.24)]+[(-.22,.62),(1.18,-.66),(1.18,-.24)]; assert len(rows)==19
for x,z in rows: box(x-.42,x-.02,-.52,-.38,z-.19,z+.19); box(x-.06,x+.04,-.38,.26,z-.19,z+.19); box(x-.28,x-.2,-.79,-.52,z-.03,z+.03)
# ---- tanks at the wing tips: 200 litres each
for s in(1,-1):
    g=ob('tiptank',50); cx0,cx1,cy,cz,R=-2.53,.22,1.49,9.735,.25; prof=[(0,.0),(.012,.24),(.04,.45),(.09,.66),(.17,.86),(.27,.97),(.36,1),(.46,.97),(.58,.86),(.71,.65),(.84,.39),(.94,.16),(1,0)]; N=16
    ring=[[np.array([cx0+(cx1-cx0)*t,cy+R*r*math.sin(a)+.03*(t-.5)*0,s*(cz+R*r*math.cos(a))]) for a in np.linspace(0,2*math.pi,N,endpoint=False)] for t,r in prof]
    for i in range(len(prof)-1):
        for j in range(N):
            q=[ring[i][j],ring[i+1][j],ring[i+1][(j+1)%N],ring[i][(j+1)%N]]; ref=(sum(q)/4-np.array([(cx0+cx1)/2,cy,s*cz]))*np.array([.1,1,1]); n=np.cross(q[2]-q[0],q[3]-q[1])
            if n@ref<0: q=q[::-1]
            uv=lambda p:(.596+(p[0]-cx0)*.05536,1-(.850+(p[1]-cy)*.05536)) # a free white spot at the foot of the picture
            for t in((0,1,2),(0,2,3)):
                if len({key(q[k]) for k in t})==3: g.add([q[k] for k in t],[uv(q[k]) for k in t])
# ---- landing gear
for i in range(1,8): put('axeA%d'%i,'gearF')
for a,b in(('G','L'),('D','R')):
    for i in(1,2): put('axe%s%d'%(a,i),'gear'+b)
    put('roue'+a,'wheel'+b); put('porte'+a,'geardoor'+b); put('porteA'+a,'geardoorF'+b)
put('roueA','wheelF'); put('porteA','gearF')
def dump():
    f=open(H+'xml/l410.ac','w'); f.write('AC3Db\n')
    for n,c in MATS: f.write('MATERIAL "%s" rgb %.3f %.3f %.3f  amb 1 1 1  emis 0 0 0  spec 0.2 0.2 0.2  shi 10  trans 0\n'%(n,*c))
    L=[o for o in OUT.values() if o.F]; f.write('OBJECT world\nkids %d\n'%len(L))
    for o in L:
        f.write('OBJECT poly\nname "%s"\n'%o.n+('texture "%s"\n'%o.tex if o.tex else '')+'crease %.1f\nnumvert %d\n'%(o.cr,len(o.V))); f.writelines('%.5f %.5f %.5f\n'%v for v in o.V); f.write('numsurf %d\n'%len(o.F))
        for a,m,r in o.F: f.write('SURF 0x%x\nmat %d\nrefs %d\n'%(0x10|a,m,len(r))); f.writelines('%d %.6f %.6f\n'%q for q in r)
        f.write('kids 0\n')
    f.close(); print('objects',len(L),'triangles',sum(len(o.F) for o in L))
dump()
# ---- movements, in FlightGear's axes (x back, y right, z up), read off the source's l410.xml
an=[]
def rot(names,prop,ent,cen,ax): an.append('<animation><type>rotate</type>'+''.join('<object-name>%s</object-name>'%n for n in names)+'<property>%s</property><interpolation>'%prop+''.join('<entry><ind>%g</ind><dep>%g</dep></entry>'%e for e in ent)+'</interpolation><center><x-m>%g</x-m><y-m>%g</y-m><z-m>%g</z-m></center><axis><x>%g</x><y>%g</y><z>%g</z></axis></animation>'%(*cen,*ax))
rot(['gearF','wheelF'],'gear/gear[0]/position-norm',[(0,135),(1,0)],(-5.148,0,-.861),(0,1,0)); rot(['gearL','wheelL'],'gear/gear[1]/position-norm',[(0,90),(1,0)],(-1.302,-1.57,-.758),(1,0,0)); rot(['gearR','wheelR'],'gear/gear[2]/position-norm',[(0,-90),(1,0)],(-1.302,1.57,-.758),(1,0,0))
rot(['geardoorFL'],'gear/gear[0]/position-norm',[(0,0),(.2,-100),(.98,-100),(1,0)],(-5.78,-.241,-.938),(.82,-.006,-.07)); rot(['geardoorFR'],'gear/gear[0]/position-norm',[(0,0),(.2,-100),(.98,-100),(1,0)],(-5.78,.241,-.938),(-.82,-.006,.07))
rot(['geardoorL'],'gear/gear[1]/position-norm',[(0,0),(1,-115)],(-1.178,-1.7,-.832),(1,0,0)); rot(['geardoorR'],'gear/gear[2]/position-norm',[(0,0),(1,-115)],(-1.178,1.7,-.832),(-1,0,0))
rot(['doorfront'],'door/leaf',[(0,0),(1,-170)],(-.109,-1.049,-.062),(0,0,1)); rot(['doormain','doormainglass'],'door/L1',[(0,0),(1,-100)],(.601,-.866,.705),(1,0,0)); rot(['bagdoor'],'door/C1',[(0,0),(1,100)],(-5.78,.561,.131),(.8196,.1626,.2094))
rot(['ladder'],'door/ladder',[(0,-186),(.35,-186),(1,0)],(.66,-.98,SILL+.02),(1,0,0))
open(H+'xml/l410.xml','w').write('<?xml version="1.0"?>\n<PropertyList>\n'+'\n'.join(an)+'\n</PropertyList>\n')
