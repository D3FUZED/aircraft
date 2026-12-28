# usage: prep.py bcs1|bcs3   -> xml/<type>.ac, xml/<type>.xml
# Airbus A220-100 and A220-300 from one free model, the CS100 of github.com/GodBoyBr/CSeries (GPL 2 or later), corrected after Airbus's planning paper:
# the skin is closed (doors and cabin windows become part of it; full2.py cuts the doors anew at the real places), 0.25 m more wing on each side, wheels further apart,
# and for the A220-300 a plain ring of 2.134 m before the wing and one of 1.600 m behind it. Own picture layout: a220.png, 4096 x 9344.
import sys,re,math,numpy as np,bpy
from mathutils import Vector
from mathutils.geometry import tessellate_polygon
from collections import defaultdict
H='/work/w4/'; sys.path.insert(0,H)
from acn import parse
SH=(.15,.365); MAIN=re.compile('(wheel|gear)[LR]') # metres that the main legs stand further back and further out than in the source
T=sys.argv[1]; LONG=T=='bcs3'; SRC='/work/originals/godboybr/cseries/Models/CS100'
A,ma=parse(SRC+'.ac'); XA,XB=-8.945,3.80; DA,DB=(2.134,1.600) if LONG else (0.,0.)
dx=lambda x: -DA if x<XA else DB if x>XB else 0.
NOSE,LEN=-17.36,35.03; K=LEN/(LEN+DA+DB)
MATS=[('chrome',(.72,.73,.75)),('white',(.9,.9,.9)),('bay',(.27,.28,.29)),('frame',(.16,.17,.18)),('lens',(.80,.83,.86)),('glass',(.12,.15,.18))]; MI={n:i for i,(n,_) in enumerate(MATS)}
HP=9344; vcs=lambda v:(3200+4096*v)/HP; veng=lambda v:(1152+2048*v)/HP
def tri(S,V): # many faces of the source have dents (they run round the windows), so a fan of triangles would cover the windows
    R=[]
    for a,m,r in S:
        if len(r)==3: R.append((a,r)); continue
        P=[Vector(V[q[0]]) for q in r]; n=sum((P[i].cross(P[(i+1)%len(P)]) for i in range(len(P))),Vector())
        for t in tessellate_polygon([P]):
            k=(P[t[1]]-P[t[0]]).cross(P[t[2]]-P[t[0]]); t=t if k.dot(n)>=0 else t[::-1]
            if len({*t})==3: R.append((a,[r[i] for i in t]))
    return R
class Obj:
    def __init__(s,n,cr,tex): s.n,s.cr,s.tex=n,cr,tex; s.V=[]; s.F=[]; s.at={}
    def v(s,p): k=tuple(np.round(p,5)); return s.at.setdefault(k,len(s.V)) if k in s.at else (s.at.update({k:len(s.V)}),s.V.append(tuple(map(float,p))),len(s.V)-1)[2]
    def add(s,P,U,m=1,two=0): s.F.append((0x20 if two else 0,m,[(s.v(p),*u) for p,u in zip(P,U)]))
OUT=[]
D={o['name']:o for o in A}
# ---- one closed skin
SKIN=['body','doorFL','doorFR','doorRL','doorRR','cargodoor','cargoRdoor']; TR=[]
for n in SKIN:
    V=np.array(D[n]['V'],float)
    for a,r in tri(D[n]['S'],V): TR.append((np.array([V[q[0]] for q in r]),np.array([[q[1],q[2]] for q in r])))
for P,U in TR: # four slivers lie in the wrong place of the picture
    l=P[:,2].mean()>0; u=.02802*P[:,0]+.4907 if l else -.02782*P[:,0]+.49812
    if abs(u-U[:,0]).max()>.012: U[:,0]=u; U[:,1]=np.clip(U[:,1],.887,.99) if l else np.clip(U[:,1],.76,.873)
key=lambda p:tuple(np.round(p,3)); E=defaultdict(list)
for P,U in TR:
    for i in range(3): E[(key(P[i]),key(P[(i+1)%3]))].append((P[i],U[i],P[(i+1)%3],U[(i+1)%3]))
nxt={}
for (a,b),q in E.items():
    if (b,a) not in E and a!=b and -1.80<a[1]<-1.2 and -1.80<b[1]<-1.2 and -11.2<a[0]<8.2: nxt[b]=(a,q[0][2],q[0][3]) # walk the hole the other way round
npan=0; PANES=[]
while nxt: # cabin windows: closed with level strips, so that the skin stays round
    s0=next(iter(nxt)); c=s0; L=[]
    while c in nxt: a,p,u=nxt.pop(c); L.append((p,u)); c=a
    xm=np.median([p[0] for p,_ in L]); L=[q for q in L if abs(q[0][0]-xm)<.25]; P=np.array([p for p,_ in L]); cx=(P[:,0].min()+P[:,0].max())/2; PANES.append((cx,(P[:,1].min()+P[:,1].max())/2,np.sign(P[:,2].mean()))); npan+=1
    top=int(P[:,1].argmax()); L=L[top:]+L[:top]; bot=min(range(len(L)),key=lambda i:L[i][0][1]); l=L[:bot+1]; r=[L[0]]+L[:bot-1 if bot<1 else bot-1:-1] if False else [L[0]]+L[:bot-1:-1]; i=j=0; n0=np.array([0,0,np.sign(P[:,2].mean())])
    while i<len(l)-1 or j<len(r)-1:
        if j==len(r)-1 or (i<len(l)-1 and l[i+1][0][1]>=r[j+1][0][1]): t=(l[i],l[i+1],r[j]); i+=1
        else: t=(l[i],r[j+1],r[j]); j+=1
        Q=np.array([q[0] for q in t]); W=np.array([q[1] for q in t]); k=np.cross(Q[1]-Q[0],Q[2]-Q[0])
        if np.linalg.norm(k)<1e-9: continue
        if k@n0<0: Q,W=Q[::-1],W[::-1]
        TR.append((Q,W))
print('cabin windows closed',npan)
# the wheel wells: whatever lies above the lower skin of the belly fairing and the wing there becomes a part of its own, plain and dark
from mathutils.bvhtree import BVHTree
def low(): # height of the lower skin at x and z, straight across the wells
    VV=[];FF=[]
    for n in [n for n in D if re.match('wings$|Circle$|flap',n)]:
        V=np.array(D[n]['V'],float); b=len(VV); VV+=[tuple(v) for v in V]; FF+=[tuple(b+q[0] for q in r) for a,r in tri([(0,0,q[2]) for q in D[n]['S']],V)]
    B=BVHTree.FromPolygons(VV,FF); zz=np.arange(0,3.8,.05); at=lambda x:np.interp(zz,*zip(*[(z,h[0].y) for z in zz for h in [B.ray_cast(Vector((x,-9,z+1e-4)),Vector((0,1,0)))] if h[0] is not None]))
    a,b=at(-2.0),at(-.2); return lambda x,z:float(np.interp(abs(z),zz,a+(b-a)*(x+2)/1.8))
LOW=low(); BAY=Obj('mainbay',35,'')
def inbay(n,P):
    c=P.mean(0); k=np.cross(P[1]-P[0],P[2]-P[0]); k/=max(1e-9,np.linalg.norm(k)); d=c[1]-LOW(c[0],c[2]); az=abs(c[2])
    if not(-2.0<c[0]<-.2 and az<3.5 and d>(-.1 if n=='body' else .05)): return False
    if n=='Circle': return az<1.7 and c[1]<-2.8 and (k[0]*(c[0]+1.1)+k[2]*(c[2]-.95*np.sign(c[2]))<.05 or k[1]<-.5) # looks into the well
    return az<1.6 and d<1.75 and (abs(k[1])<.3 or d<.5) if n=='body' else d<(1. if az<1.8 else .62) and k[1]<.3
N=[]
for P,U in TR:
    if inbay('body',P): BAY.add(P+[0,.06 if abs(np.cross(P[1]-P[0],P[2]-P[0])[1])>.3*np.linalg.norm(np.cross(P[1]-P[0],P[2]-P[0])) else 0,0],[(0,0)]*3,MI['bay'],1)
    else: N.append((P,U))
TR=N; TR0=list(N)
# ---- places in the picture: along the body in step with the metres, also on the longer one
fit={}
for s in (1,-1):
    X=np.array([(p[0],u[0]) for P,U in TR for p,u in zip(P,U) if (P[:,2].mean()>0)==(s>0)]); fit[s]=np.polyfit(X[:,0],X[:,1],1); print('side',s,'u =',fit[s].round(5),'largest error',abs(np.polyval(fit[s],X[:,0])-X[:,1]).max().round(4))
def ubody(x1,u,row): # x1: new place along the body
    if not LONG: return u
    b,a=fit[row]; return a+b*NOSE+b*K*(x1-(NOSE-DA))
def lay(P,U): row=1 if P[:,2].mean()>0 else -1; return [(ubody(p[0],u[0],row),vcs(u[1])) for p,u in zip(P,U)]
sk=Obj('fuselageskin',30,'a220.png')
if LONG:
    for X0,D_,front in ((XA,DA,True),(XB,DB,False)):
        N=[]; ring=[]
        for P,U in TR:
            h=P[:,0]-X0; h[abs(h)<1e-6]=1e-6
            if (h>0).all() or (h<0).all(): N.append((P,U)); continue
            i=next(i for i in range(3) if (h[i]>0)!=(h[(i+1)%3]>0) and (h[i]>0)!=(h[(i+2)%3]>0)); P,U,h=np.roll(P,-i,0),np.roll(U,-i,0),np.roll(h,-i)
            t1,t2=h[0]/(h[0]-h[1]),h[0]/(h[0]-h[2]); p1,p2=P[0]+(P[1]-P[0])*t1,P[0]+(P[2]-P[0])*t2; u1,u2=U[0]+(U[1]-U[0])*t1,U[0]+(U[2]-U[0])*t2; p1[0]=p2[0]=X0
            N+=[(np.array([P[0],p1,p2]),np.array([U[0],u1,u2])),(np.array([p1,P[1],P[2]]),np.array([u1,U[1],U[2]])),(np.array([p1,P[2],p2]),np.array([u1,U[2],u2]))]
            a,b=((p1,u1),(p2,u2)) if (h[0]>0)==front else ((p2,u2),(p1,u1)); ring.append((a,b)) # a to b: the edge as the piece that stays (the middle one) has it
        TR=N; print('ring of',len(ring),'pieces at',X0)
        for a,b in ring:
            sh=np.array([-D_ if front else D_,0,0]); q=[b[0],a[0],a[0]+sh,b[0]+sh]; w=np.array([b[1],a[1],a[1],b[1]]); u=[(ubody(p[0],0,1 if np.mean([p_[2] for p_ in q])>0 else -1),vcs(v[1])) for p,v in zip(q,w)]
            for t in ((0,1,2),(0,2,3)): sk.add([q[i] for i in t],[u[i] for i in t])
for P,U in TR:
    s=np.array([dx(P[:,0].mean()),0,0]); Q=P+s; sk.add(Q,lay(Q,U))
OUT.append(sk)
IN=.42 # the fan of the source sits almost in the lip of the engine; the real one is more than half a metre inside
# ---- the other parts
FV={}; POST=0
for r in (1,-1):
    X=np.array([(p[1],u[1]) for P,U in TR0 for p,u in zip(P,U) if (P[:,2].mean()>0)==(r>0) and -15.9<P[:,0].mean()<-14 and -2.6<P[:,1].mean()<-.9]); FV[r]=np.polyfit(X[:,0],X[:,1],3); print('height in the picture at the cockpit, largest error',abs(np.polyval(FV[r],X[:,0])-X[:,1]).max().round(4),len(X))
SPAN=lambda z: np.sign(z)*(np.abs(z)+np.clip((np.abs(z)-7)/(17.29-7),0,None)*.25)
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
BAD={}
PLAIN={'body.003':('nosebay','bay'),'apu.chrome':('apu.chrome','chrome'),'engineL.chrome':('engineL.chrome','chrome'),'engineR.chrome':('engineR.chrome','chrome'),'metalframe':('screenframe','frame'),'windows.001':('fairinglens','lens'),'winglts':('tiplens','lens')}
for o in A:
    n=o['name']; tex=o['tex'].split('/')[-1]
    if n in SKIN or n.endswith('int') or n in('interior','cargoboxF','cargoboxR','cockpitwall','cockpitdoor','fuselage','fuselage.001'): continue
    if n=='windows':
        g=Obj('screen',35,''); V=np.array(o['V'],float)
        for c in comps(o):
            if np.mean([V[q[0]][0] for s in c for q in s[2]])>-14: continue
            for a,r in tri(c,V): P=V[[q[0] for q in r]]; g.add(P+[dx(P[:,0].mean()),0,0],[(0,0)]*3,MI['glass'],a&0x20)
        OUT.append(g); continue
    nn,mat=PLAIN.get(n,(n,'white')); g=Obj(nn,o['crease'],'' if n in PLAIN else 'a220.png'); V=np.array(o['V'],float)
    if re.search(r'^(wings|flap|spoiler|aileron|winglts)',n): V[:,2]=SPAN(V[:,2])
    if re.match('gear[LR]U$',n): V[:,1]+=np.clip((V[:,1]+3.45)/.27,0,1)*.16 # the legs stand further out, where the wing is higher
    if MAIN.match(n): V+=[SH[0],0,SH[1]*(1 if 'L' in n else -1)]
    for c in comps(o):
        s=np.array([dx(np.mean([V[q[0]][0] for f in c for q in f[2]])),0,0]) if n not in('wings','Circle') else np.zeros(3)
        for a,r in tri(c,V):
            P=V[[q[0] for q in r]]+s; U=np.array([[q[1],q[2]] for q in r])
            if re.match('engine[LR]$',n) and P[:,0].min()-s[0]<-6.4: continue # the disc behind the fan, and splinters from it to the core: the game puts a new fan there
            if re.match('(fan|spinner)[LR]$',n): P=P+[IN,0,0]
            if n=='metalframe': # the post between the front and the side window has the colour of the body
                c=P.mean(0)-s; A_,B_=np.array([-15.35,-1.793]),np.array([-14.68,-1.263]); e=B_-A_; l=np.hypot(*e); e/=l; w=c[:2]-A_
                if abs(w[0]*e[1]-w[1]*e[0])<.05 and .04*l<w@e<1.12*l:
                    row=1 if c[2]>0 else -1; sk.add(P,[(ubody(p[0],np.polyval(fit[row],p[0]-s[0]),row),vcs(np.polyval(FV[row],p[1]))) for p in P]); POST+=1; continue
            if n in PLAIN: g.add(P,[(0,0)]*3,MI[mat],a&0x20); continue
            if n in('wings','Circle') and inbay(n,P): BAY.add(P,[(0,0)]*3,MI['bay'],1); continue
            if not re.search('gear|wheel|fan|spinner|engine|nacelle|reverser',n): # hidden edges that are smeared over half the picture: one spot of it instead
                L=np.linalg.norm(P-np.roll(P,1,0),axis=1); M=np.linalg.norm(U-np.roll(U,1,0),axis=1)
                if (M>.02+L*.12).any(): BAD[n]=BAD.get(n,0)+1; U=np.repeat(U[:1],3,0)
            if tex=='engines.png': R=P[:,2].mean()<0; fl=np.floor(U[:,0].mean()+.004); u=[(.5*(.012+.976*np.clip(q[0]-fl,-.01,1.01))+(.5 if R else 0),veng(q[1])+(6144/HP if abs(P[:,2].mean())<5.536 else 0)) for q in U] # the side towards the body has a place of its own, or a name on the engine would be mirrored there
            elif n.startswith('geardoorF'): row=1 if P[:,2].mean()>0 else -1; u=[(ubody(p[0],q[0],row),vcs(q[1])) for p,q in zip(P,U)]
            else: u=[(q[0],vcs(q[1])) for q in U]
            if n=='wings' and abs(P[:,2]).min()>15.9: # outer side of the upright wing tips: a place of its own
                k=np.cross(P[1]-P[0],P[2]-P[0]); k/=max(1e-9,np.linalg.norm(k)); sg=np.sign(P[:,2].mean())
                if k[2]*sg>.25 or (k[1]<0 and k[2]*sg>0): u=[((40+(p[0]-1.5)*110+(500 if sg<0 else 0))/4096,(30+(p[1]+1.6+(abs(p[2])-15.9)*.6)*110)/HP) for p in P]
            if n=='Circle' and P[:,2].mean()<0: u=[(q[0]+.495,q[1]) for q in u] # each side of the belly fairing gets a place of its own
            k=np.cross(P[1]-P[0],P[2]-P[0]); k/=max(1e-9,np.linalg.norm(k))
            if n=='Circle' and k[1]<-.75 and P[:,1].max()<-3.9 and abs(P[:,2]).max()<1.4: u=[((40+(p[0]+9.5)*110)/4096,(640+(p[2]+1.4)*110)/HP) for p in P] # the flat belly, which is one thin line in the source's picture
            if n=='wings' and 1.9<abs(P[:,2]).mean()<15.95 and np.cross(P[1]-P[0],P[2]-P[0])[1]<0: u=[(.5+q[0]/2,(24+(q[1]-.26)*2048)/HP) for q in U] # the underside too, or the spoilers would show there
            g.add(P,u,MI['white'],a&0x20)
    if g.F: OUT.append(g)
# ---- cabin windows as small plates: the pipeline paints them (0.30 x 0.43 m)
cs=sorted({round(c,2) for c,_,s in PANES if s>0}); xs=[c+dx(c) for c in cs]
if LONG:
    for lim in (XA,XB):
        a=max(c for c in cs if c<lim); b=min(c for c in cs if c>lim); a+=dx(a); b+=dx(b); k=round((b-a)/.535); xs+=[a+(b-a)*i/k for i in range(1,k)]
print('faces of the post between the windows',POST); print('smeared',BAD); yw=np.mean([y for _,y,_ in PANES])
for s in (1,-1): # the source leaves the outer wall above the leg's slot open: one could look through the aircraft
    q=[np.array([x,y,z*s]) for y,z in ((-3.30,2.00),(-3.10,1.62),(-2.86,1.48)) for x in (-1.85,-.40)] # bent, or it comes through the wing's upper skin at the back
    for t in ((0,1,3),(0,3,2),(2,3,5),(2,5,4)): BAY.add([q[i] for i in t],[(0,0)]*3,MI['bay'],1)
OUT.append(BAY); print('faces in the wheel wells',len(BAY.F)); g=Obj('CabinPane',30,'')
for x in sorted(xs):
    for s in (1,-1): P=[(x-.15,yw-.215,1.65*s),(x+.15,yw-.215,1.65*s),(x+.15,yw+.215,1.66*s),(x-.15,yw+.215,1.66*s)]; g.add(P[:3],[(0,0)]*3,MI['glass']); g.add([P[0],P[2],P[3]],[(0,0)]*3,MI['glass'])
OUT.append(g); print('windows on each side',len(xs),'height',yw.round(3),'gaps',np.diff(sorted(xs)).round(2))
R=['AC3Db']+['MATERIAL "%s" rgb %.3f %.3f %.3f  amb 0.2 0.2 0.2  emis 0 0 0  spec 0.2 0.2 0.2  shi 20  trans 0'%(n,*c) for n,c in MATS]+['OBJECT world','kids %d'%len(OUT)]
for g in OUT:
    R+=['OBJECT poly','name "%s"'%g.n,'crease %s'%g.cr]+(['texture "%s"'%g.tex] if g.tex else [])+['numvert %d'%len(g.V)]+['%.5f %.5f %.5f'%v for v in g.V]+['numsurf %d'%len(g.F)]
    for a,m,r in g.F: R+=['SURF 0x%x'%(0x10|a),'mat %d'%m,'refs %d'%len(r)]+['%d %.6f %.6f'%tuple(q) for q in r]
    R.append('kids 0')
open(H+'xml/%s.ac'%T,'w',encoding='latin-1').write('\n'.join(R)+'\n')
P=np.concatenate([np.array(g.V) for g in OUT]); print(T,'length %.2f span %.2f height %.2f'%tuple(np.ptp(P,0)[[0,2,1]]),'triangles',sum(len(g.F) for g in OUT))
# ---- movements: the source's own for the gear, with places that moved along; the main legs stand 0.365 m further out and 0.15 m further back when they are down
s=re.sub(r'<!--.*?-->','',open(SRC+'.xml',encoding='latin-1').read(),flags=re.S); keep=[]
for a in re.findall(r'<animation>.*?</animation>',s,re.S):
    if not re.search(r'<type>\s*(rotate|translate)',a) or not re.search(r'gear/gear(\[\d\])?/position-norm',a): continue
    keep.append(re.sub(r'(<x[12]?-m>\s*)(-?[\d.]+)(\s*</x[12]?-m>)',lambda m:m[1]+'%.4f'%(float(m[2])+dx(float(m[2])))+m[3],a))
# The model has its wheels where they are when they are down, because everything that measures it looks at them there. On the way up they slide back to where they fit into the source's wells
for i,a in enumerate(keep):
    if re.search(r'<object-name>\s*(wheel|gear)[LR]',a): keep[i]=re.sub(r'(<y-m>\s*)(-?[\d.]+)',lambda m:m[1]+'%.4f'%(float(m[2])+math.copysign(SH[1],float(m[2]))),a)
r=math.hypot(*SH)
own=''.join('<animation><type>translate</type>%s<property>gear/gear[%d]/position-norm</property><factor>%.4f</factor><offset-m>%.4f</offset-m><axis><x>%.4f</x><y>%.4f</y><z>0</z></axis></animation>\n'%(''.join('<object-name>%s</object-name>'%q for q in ('wheel'+l,'gear%sU'%l,'gear%sUdamper'%l,'gear%sD'%l,'gear%sDdamper'%l,'gear%sdoor'%l,'gear%sdoor2'%l)),k,r,-r,SH[0]/r,g*SH[1]/r) for l,k,g in (('L',1,-1),('R',2,1)))
open(H+'xml/%s.xml'%T,'w',encoding='latin-1').write('<PropertyList>\n'+own+'\n'.join(keep)+'\n</PropertyList>\n'); print('movements',len(keep)+2)
