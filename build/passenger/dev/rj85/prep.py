# usage: prep.py   -> xml/rj85.ac, xml/rj85.xml
# Avro RJ85 from the BAe 146 of FlightGear's collection (fgaddon, trunk/Aircraft/BAe-146, revision 22033, GPL 2, by Emmanuel Baranger). That one is the short 146-100:
# 1.3 percent more length (its windows are 47 cm apart, the real frames 47.8), two frames more in front of the wing and three behind it, the nose wheel 26 cm further back (11.20 m from the main wheels, as the type certificate says),
# closed doors and cabin windows (full2.py cuts the doors and the holds anew, windows are painted), the wing 0.24 m wider at each tip lights excluded. Axes of the .ac file: x back, y up, z left. Of the movements (FlightGear): x back, y right, z up.
import sys,re,math,numpy as np,bpy
from collections import defaultdict
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.geometry import tessellate_polygon
H='/work/w4/'; sys.path.insert(0,H); sys.path.insert(0,H+'dev/rj85')
from acn import parse
import sheet as SH
SRC='/work/originals/flightgear/fgaddon/Aircraft/BAe-146/Models/'; TEX='rj85.png'; A,ma=parse(SRC+'bae146.ac'); D={o['name']:o for o in A}
SX=1.0131; PITCH=.47*SX; XA,XB=-5.325*SX,2.195*SX; DA,DB=2*PITCH,3*PITCH; D0=.2557 # metres of the source that the nose wheel goes back
MATS=[('white',(.93,.94,.95)),('chrome',(.74,.75,.77)),('bay',(.21,.22,.23)),('frame',(.17,.18,.19)),('glass',(.12,.15,.18)),('lens',(.80,.83,.86)),('tyre',(.12,.12,.13)),('steel',(.60,.62,.64)),('dark',(.10,.10,.11)),('leg',(.80,.81,.82)),('hot',(.42,.41,.40)),('metal',(.66,.67,.68))]; MI={n:i for i,(n,_) in enumerate(MATS)}
dx=lambda x:-DA if x<XA else DB if x>XB else 0.
class Obj:
    def __init__(s,n,cr,tex): s.n,s.cr,s.tex=n,cr,tex; s.V=[]; s.F=[]; s.at={}
    def v(s,p):
        k=tuple(np.round(p,5))
        if k not in s.at: s.at[k]=len(s.V); s.V.append(tuple(map(float,p)))
        return s.at[k]
    def add(s,P,U,m='white',two=0): s.F.append((0x20 if two else 0,MI[m],[(s.v(p),float(u[0]),float(u[1])) for p,u in zip(P,U)]))
    def quad(s,q,m,ref):
        q=[np.array(x,float) for x in q]; n=np.cross(q[1]-q[0],q[2]-q[0]); q=q if n@np.array(ref,float)>=0 else q[::-1]; s.add([q[0],q[1],q[2]],[(0,0)]*3,m); s.add([q[0],q[2],q[3]],[(0,0)]*3,m)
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
key=lambda p:tuple(np.round(p,3)); UP=np.array([SX,1,1])
# ---- one closed skin: the doors of the source go away, their holes and those of the windows are closed with strips that keep it round
TR=[P for P,U in tris(D['fuselage'])]
def holes(TR,want):
    E={}
    for P in TR:
        for i in range(3): E[(key(P[i]),key(P[(i+1)%3]))]=P[i]
    nxt=defaultdict(list); pt={}
    for (a,b),p in E.items():
        if (b,a) not in E and a!=b and want(a) and want(b): nxt[b].append(a); pt[a]=p
    out=[]
    while nxt:
        s=c=next(iter(nxt)); L=[]
        while c in nxt:
            a=nxt[c].pop(); 
            if not nxt[c]: del nxt[c]
            L.append(a); c=a
            if c==s: break
        out.append((L,c==s))
    return out,pt
def close(L): # a hole in a round side: level strips
    P=np.array(L,float); s=np.sign(P[:,2].mean()); top=int(P[:,1].argmax()); L=L[top:]+L[:top]; bot=min(range(len(L)),key=lambda i:L[i][1]); l=L[:bot+1]; r=[L[0]]+L[:bot-1:-1]; i=j=0; R=[]
    while i<len(l)-1 or j<len(r)-1:
        if j==len(r)-1 or (i<len(l)-1 and l[i+1][1]>=r[j+1][1]): t=(l[i],l[i+1],r[j]); i+=1
        else: t=(l[i],r[j+1],r[j]); j+=1
        Q=np.array(t,float); k=np.cross(Q[1]-Q[0],Q[2]-Q[0])
        if np.linalg.norm(k)<1e-9: continue
        R.append(Q[::-1] if k[2]*s<0 else Q)
    return R

PANES=[]; H_,_=holes(TR,lambda p:-9.4<p[0]<6.7 and -2.8<p[1]<-.55 and abs(p[2])>.9); nd=0
for L,c in H_:
    P=np.array(L); lo,hi=P.min(0),P.max(0)
    if c and len(L)==18: PANES.append(((lo[0]+hi[0])/2,(lo[1]+hi[1])/2,float(np.sign(P[:,2].mean())),*(hi-lo)[:2],abs(P[:,2]).max())); TR+=close(L)
    elif c and hi[1]-lo[1]>1.5: nd+=1; TR+=close(L)
print('cabin windows closed',len(PANES),'doors closed',nd); assert nd==4 and len(PANES)%2==0
# ---- the nose wheel's bay moves back along the belly
ZZ=[]
def _tree():
    VV=[];FF=[]
    for P in TR+[P for n in('porteA','porteAG','porteAD') for P,U in tris(D[n])]:
        if P[:,0].max()<-9: b=len(VV); VV+=[tuple(p) for p in P]; FF.append((b,b+1,b+2))
    return BVHTree.FromPolygons(VV,FF)
BV=_tree(); sm=lambda t:(lambda q:q*q*(3-2*q))(min(1,max(0,t)))
def _round(): # the nose as smooth formulas: how high its middle lies, half its height and half its width
    X=np.arange(-12.95,-9.7,.05); R=[]; far=lambda o,d:(lambda h:h[0])(BV.ray_cast(Vector(o),Vector(d)))
    for x in X:
        lo,hi=[far((x,-9*q,.12),(0,q,0)) for q in(1,-1)]; w=max((abs(h.z) for y in np.arange(-3.4,-.9,.05) for h in[far((x,y,9),(0,0,-1))] if h is not None),default=np.nan); R.append((lo.y if lo else np.nan,hi.y if hi else np.nan,w))
    R=np.array(R); F=[]
    for y in((R[:,0]+R[:,1])/2,(R[:,1]-R[:,0])/2,R[:,2]):
        k=np.isfinite(y)
        for _ in range(4): c=np.polyfit(X[k]+11.3,y[k],7); e=abs(np.polyval(c,X+11.3)-y); k=np.isfinite(y)&(e<max(.02,2.5*np.nanmedian(e)))
        print('nose formula: worst',np.nanmax(e[k]).round(3),'left out',(~k).sum(),'of',len(k)); F.append(c)
    return lambda x:[float(np.polyval(c,x+11.3)) for c in F]
RND=_round()
def warp(p,deep=False): # along the body, and in step with how thick the nose is there
    x,y,z=p
    if not(-13<x<-9.9): return p
    w=(sm((x+13)/.54) if x<-12.46 else 1 if x<-11.07 else sm((-9.9-x)/1.17))*D0; a=RND(x)
    if not deep: w*=sm((-.05-(y-a[0])/a[1])/.6)
    if w<1e-5: return p
    b=RND(x+w); return np.array([x+w,b[0]+(y-a[0])*b[1]/a[1],z*(1+(b[2]/a[2]-1)*sm((abs(z)-.29)/.2))])
WARP=lambda P,deep=False:np.array([warp(p,deep) for p in P])
# ---- lengthen: cut across the body and put plain rings in
def lengthen(TR,X0,D_,front):
    N=[]; ring=[]
    for P in TR:
        h=P[:,0]-X0; h[abs(h)<1e-6]=1e-6
        if (h>0).all() or (h<0).all(): N.append(P); continue
        i=next(i for i in range(3) if (h[i]>0)!=(h[(i+1)%3]>0) and (h[i]>0)!=(h[(i+2)%3]>0)); P,h=np.roll(P,-i,0),np.roll(h,-i)
        t1,t2=h[0]/(h[0]-h[1]),h[0]/(h[0]-h[2]); p1,p2=P[0]+(P[1]-P[0])*t1,P[0]+(P[2]-P[0])*t2; p1[0]=p2[0]=X0
        N+=[np.array([P[0],p1,p2]),np.array([p1,P[1],P[2]]),np.array([p1,P[2],p2])]; ring.append((p1,p2) if (h[0]>0)==front else (p2,p1))
    print('ring of',len(ring),'pieces at',round(X0,2)); R=[]
    for a,b in ring: s=np.array([-D_ if front else D_,0,0]); R+=[np.array([b,a,a+s]),np.array([b,a+s,b+s])]
    return N,R
TR=[WARP(P)*UP for P in TR]; TR,R1=lengthen(TR,XA,DA,True); TR,R2=lengthen(TR,XB,DB,False)
TR=[P+[dx(P[:,0].mean()),0,0] for P in TR]+R1+R2; TR=[P for P in TR if np.linalg.norm(np.cross(P[1]-P[0],P[2]-P[0]))>1e-7]
PN=[(x*SX+dx(x*SX),y,s,w*SX,h,z) for x,y,s,w,h,z in PANES]; ym=np.median([p[1] for p in PN]); one=PN[0]
for s in(1.,-1.):
    for x in[XA-DA+PITCH*(i+.5) for i in range(2)]+[XB+PITCH*(i+.5) for i in range(3)]: PN.append((x,ym,s,one[3],one[4],1.75))
print('windows on each side',len(PN)//2,[round(x+13.0411*SX+DA,2) for x,_,s,*_ in sorted(PN) if s>0])
pn=ob('CabinPane',30,'')
for x,y,s,w,h,z in PN: q=s*(z+.05); pn.quad([(x-w/2,y-h/2,q),(x+w/2,y-h/2,q),(x+w/2,y+h/2,q),(x-w/2,y+h/2,q)],'glass',(0,0,s))
# ---- skin and fin. The fin is what stands on the narrow ridge of the tail
TOP=lambda x:np.interp(x,[5.4,6.3,7,8,9,10,12.6],[-.28,-.40,-.48,-.58,-.67,-.76,-.9]) # metres of the source: top of the round tail
FA=5.9*SX+DB
for P in TR:
    c=P.mean(0); isfin=c[0]>FA and abs(P[:,2]).max()<.30 and P[:,1].min()>TOP((c[0]-DB)/SX)-.06 and c[1]>TOP((c[0]-DB)/SX)
    if isfin: ob('fin').add(P,SH.fin(P))
    else: ob('fuselageskin').add(P,SH.body(P))
def move(P,x=None): return P*UP+[dx((P[:,0].mean() if x is None else x)*SX),0,0]
def put(src,dst,mat=None,cr=30,keep=lambda P,U:True,lay=None,at=None):
    g=ob(dst,cr,'' if mat else TEX); L=[(P,U) for P,U in tris(D[src]) if keep(P,U)]; xm=np.concatenate([P for P,_ in L])[:,0].mean()
    for P,U in L:
        P=move(at(P) if at else P,xm); g.add(P,lay(P) if lay else SH.rest(U) if not mat else [(0,0)]*3,mat or 'white')
for n in('spoilerG','spoilerD'): put(n,'airbrake'+('L' if n[-1]=='G' else 'R'),keep=lambda P,U:U[:,1].min()>.55,lay=SH.body)
put('direction','rudder',lay=SH.fin); put('vitres','screen','glass',keep=lambda P,U:P[:,0].mean()<-9.7)
for n in('ailes','aileronG','aileronD','slatG','slatD','spoilerG1','spoilerG2','spoilerG3','spoilerD1','spoilerD2','spoilerD3','spoilerollG','spoilerollD',*('flaps%s%d'%(s,i) for s in 'GD' for i in(1,2,3))): put(n,'wings' if n=='ailes' else n)
put('ailes2','hstab'); put('profondeurG','elevatorL'); put('profondeurD','elevatorR'); put('pylones','pylons')
# ---- engines. Each side of each cover has a place of its own in the picture, laid out round the engine
ENG=[]
for c in comps(D['moteurs']):
    V=np.array(D['moteurs']['V'],float); P=np.array([V[q[0]] for s in c for q in s[2]]); lo,hi=P.min(0),P.max(0); ENG.append(((lo+hi)/2,lo,hi,c))
ENG.sort(key=lambda e:-e[0][2]); NAMES=['LO','LI','RI','RO'] # from the left tip to the right one
for i,(m,lo,hi,c) in enumerate(ENG):
    n=NAMES[i]; ax=move(np.array([[m[0],m[1],m[2]]]))[0]
    for P,U in tris(D['moteurs'],c):
        P=move(P); w=P.mean(0); k=np.cross(P[1]-P[0],P[2]-P[0]); lip=(w[0]-(lo[0]*SX))<.10; r=math.hypot(w[1]-ax[1],w[2]-ax[2])
        if lip: ob('intake'+n,40,'').add(P,[(0,0)]*3,'chrome'); continue
        ob('nacelle'+n,40).add(P,SH.nac(i,P,ax,lo[0]*SX))
    disc=[o for o in('heliceGE','heliceGI','heliceDI','heliceDE')][i]; V=np.array(D[disc]['V'],float); fx=V[:,0].min(); a=np.array([fx,(V[:,1].min()+V[:,1].max())/2,(V[:,2].min()+V[:,2].max())/2]); r=np.ptp(V[:,1])/2*.985; print('fan',n,(a*UP).round(3),'r',round(r,3))
    g=ob('disc'+n,30,''); N=20
    for j in range(N): p=[a+[0,r*math.cos(t),r*math.sin(t)] for t in(2*math.pi*j/N,2*math.pi*(j+1)/N)]; q=np.array([p[0],p[1],a])*UP; q=q if np.cross(q[1]-q[0],q[2]-q[0])[0]<0 else q[::-1]; g.add(q,[(0,0)]*3,'dark')
put('moteurs2','nozzle','hot',40)
V=np.array(D['moteurs2']['V'],float)
for c in comps(D['moteurs2']): # the end of each exhaust pipe is closed, a little inside
    P=np.array([V[q[0]] for t in c for q in t[2]]); x=P[:,0].max(); R=P[P[:,0]>x-.02]
    if len({tuple(q.round(3)) for q in R})<12 or np.ptp(R[:,1])>.7: continue
    a=np.array([x-.06,(R[:,1].min()+R[:,1].max())/2,(R[:,2].min()+R[:,2].max())/2]); r=np.ptp(R[:,1])/2*1.02
    for j in range(16): p=[a+[0,r*math.cos(t),r*math.sin(t)] for t in(2*math.pi*j/16,2*math.pi*(j+1)/16)]; q=move(np.array([p[0],p[1],a]),x); q=q if np.cross(q[1]-q[0],q[2]-q[0])[0]>0 else q[::-1]; ob('nozzle',40,'').add(q,[(0,0)]*3,'dark')
def spar(n,ax,levels): # a dark wall across the open rear edge, behind the elevators and the rudder: without it one looks through the gap
    o=OUT[n]; M=np.array(o.V); E=[]
    for l in levels:
        X=[]
        for _,_,r in o.F:
            for i in range(3):
                p,q=M[r[i][0]],M[r[(i+1)%3][0]]
                if (p[ax]-l)*(q[ax]-l)<0: X.append(p+(l-p[ax])/(q[ax]-p[ax])*(q-p))
        X=np.array(X); b=X[X[:,0]>X[:,0].max()-.03]; k=1 if ax==2 else 2; E.append((b[b[:,k].argmin()]-[.012,0,0],b[b[:,k].argmax()]-[.012,0,0]))
    for (a0,a1),(b0,b1) in zip(E,E[1:]): ob('tailwall',30,'').quad([a0,a1,b1,b0],'frame',[1,0,0])
for s_ in(1,-1): spar('hstab',2,[s_*q for q in(.52,1.4,2.8,4.2,5.4)])
spar('fin',1,[-.72,.3,1.3,2.3,3.2])
for c in comps(D['trous']):
    V=np.array(D['trous']['V'],float); P0=np.array([V[q[0]] for s in c for q in s[2]]); x0,x1=P0[:,0].min(),P0[:,0].max(); m=P0.mean(0)
    if len(c)==128: dst,mat='duct','dark'
    elif x1<-10.9: dst,mat='nosebay','bay'
    elif x1<-4: dst,mat='rootduct','dark'
    elif x1<0 and m[1]<-2.5: dst,mat='mainbay','bay'
    else: continue # the hollows behind flaps, rudder and ailerons: nobody sees them
    for P,U in tris(D['trous'],c):
        if dst=='duct' and P[:,0].mean()*SX+dx(P[:,0].mean()*SX)>-3.3: continue # it lies in the wall of the exhaust there
        P=move(WARP(P,True) if dst=='nosebay' else P,m[0]); ob(dst,30,'').add(P,[(0,0)]*3,mat)
for c in comps(D['antennes']):
    if len(c)>300: continue # four air probes of 455 faces each
    V=np.array(D['antennes']['V'],float); m=np.mean([V[q[0]][0] for s in c for q in s[2]])
    for P,U in tris(D['antennes'],c): ob('aerials',30,'').add(move(P,m),[(0,0)]*3,'white')
# ---- landing gear: legs of the source, wheels turned anew (the source's have 1600 faces each)
OUTW=.095 # each main wheel this much further out: 4.72 m between the legs
nose=lambda P:P+[D0,0,0]; main=lambda s:lambda P:P+[0,0,s*OUTW]
for n in('axeAB','axeAH','articuleB','articuleH'): put(n,'gearF','leg',40,at=nose)
put('porteA','geardoorFC',at=lambda P:WARP(P,True),lay=SH.body)
for a,b,s in(('G','L',1),('D','R',-1)):
    put('axe%s1'%a,'gear%sbogie'%b,'leg',40,at=main(s)); put('axe%s2'%a,'gear'+b,'leg',40,at=main(s)); put('porte'+a,'geardoor'+b,lay=SH.body); put('porteA'+a,'geardoorF'+b,at=lambda P:WARP(P,True),lay=SH.body)
def wheel(n,c,r,w,hub): # c: middle, r: radius, w: width, hub: radius of the rim
    prof=[(hub,-.36),(hub+.35*(r-hub),-.5),(hub+.8*(r-hub),-.46),(r,-.28),(r,.28),(hub+.8*(r-hub),.46),(hub+.35*(r-hub),.5),(hub,.36)]; N=26; A=[2*math.pi*i/N for i in range(N+1)]; at=lambda q,a:np.array(c)+[q[0]*math.cos(a),q[0]*math.sin(a),q[1]*w]
    for q0,q1 in zip(prof,prof[1:]):
        for a0,a1 in zip(A,A[1:]): m=(a0+a1)/2; e=np.array([q1[1]-q0[1],(q0[0]-q1[0])/w]); ob(n,40,'').quad([at(q0,a0),at(q0,a1),at(q1,a1),at(q1,a0)],'tyre',[math.cos(m)*e[0],math.sin(m)*e[0],e[1]])
    for s in(1,-1): # the rim: a ring that goes in, and a cap
        rim=[(hub,.36*s),(hub*.80,.30*s),(hub*.42,.22*s),(hub*.34,.42*s),(.001,.44*s)]
        for q0,q1 in zip(rim,rim[1:]):
            for a0,a1 in zip(A[::2],A[2::2]): ob(n+'hub',40,'').quad([at(q0,a0),at(q0,a1),at(q1,a1),at(q1,a0)],'steel',[0,0,s])
for src,n,s,hub in(('roueA','wheelF',0,.145),('roueG','wheelL',1,.235),('roueD','wheelR',-1,.235)):
    V=np.array(D[src]['V'],float); 
    for c in ([V[V[:,2]>0],V[V[:,2]<0]] if s==0 else [V[abs(V[:,2])>2.27],V[abs(V[:,2])<2.27]]):
        lo,hi=c.min(0),c.max(0); m=(lo+hi)/2; m=move(np.array([m+([D0,0,0] if s==0 else [0,0,s*OUTW])]))[0] if s==0 else (m+[0,0,s*OUTW])*UP; wheel(n,m,(hi[1]-lo[1])/2,hi[2]-lo[2],hub); print(n,m.round(3),'r',round((hi[1]-lo[1])/2,3),'w',round(hi[2]-lo[2],3))
def dump():
    f=open(H+'xml/rj85.ac','w'); f.write('AC3Db\n')
    for n,c in MATS: f.write('MATERIAL "%s" rgb %.3f %.3f %.3f  amb 1 1 1  emis 0 0 0  spec 0.2 0.2 0.2  shi 10  trans 0\n'%(n,*c))
    L=[o for o in OUT.values() if o.F]; f.write('OBJECT world\nkids %d\n'%len(L))
    for o in L:
        f.write('OBJECT poly\nname "%s"\n'%o.n+('texture "%s"\n'%o.tex if o.tex else '')+'crease %.1f\nnumvert %d\n'%(o.cr,len(o.V))); f.writelines('%.5f %.5f %.5f\n'%v for v in o.V); f.write('numsurf %d\n'%len(o.F))
        for a,m,r in o.F: f.write('SURF 0x%x\nmat %d\nrefs %d\n'%(0x10|a,m,len(r))); f.writelines('%d %.6f %.6f\n'%q for q in r)
        f.write('kids 0\n')
    f.close(); V=np.concatenate([o.V for o in L]); print('objects',len(L),'triangles',sum(len(o.F) for o in L),'from',V.min(0).round(3),'to',V.max(0).round(3),'size',np.ptp(V,0).round(2)); print({o.n:len(o.F) for o in L})
dump()
# ---- movements, read off the source's file
an=[]; GX=lambda x:x*SX+dx(x*SX)
def rot(names,prop,ent,cen,ax): an.append('<animation><type>rotate</type>'+''.join('<object-name>%s</object-name>'%n for n in names)+'<property>%s</property><interpolation>'%prop+''.join('<entry><ind>%g</ind><dep>%g</dep></entry>'%e for e in ent)+'</interpolation><center><x-m>%.4f</x-m><y-m>%.4f</y-m><z-m>%.4f</z-m></center><axis><x>%.5f</x><y>%.5f</y><z>%.5f</z></axis></animation>'%(GX(cen[0]),*cen[1:],*ax))
P_=lambda i:'gear/gear[%d]/position-norm'%i
rot([n for n in OUT if n=='gearF' or n.startswith('wheelF')],P_(0),[(0,105),(1,0)],(-11.24484+D0,0,-3.08502),(0,1,0)); rot(['geardoorFC'],P_(0),[(0,0),(1,-105)],(-11.23484+D0,0,-3.23503),(0,1,0))
def hinge(a,b): a,b=[warp(np.array([q[0],q[2],-q[1]]),True) for q in(a,b)]; return (a[0],-a[2],a[1]),((b[0]-a[0])*SX,-(b[2]-a[2]),b[1]-a[1])
for n,a,b in(('L',(-11.88215,-.27859,-3.21326),(-11.48175,-.27859,-3.30685)),('R',(-11.48175,.27859,-3.30685),(-11.88215,.27859,-3.21326))): c,ax=hinge(a,b); rot(['geardoorF'+n],P_(0),[(0,0),(.1,-100),(.8,-100),(1,0)],c,ax)
for n,s,i in(('L',-1,1),('R',1,2)): # FlightGear's y is to the right
    rot(['geardoor'+n],P_(i),[(0,0),(1,110*s)],(-.84147,1.58855*s,-2.7024),(1,0,0)); leg=[q for q in OUT if re.match('(gear%s|wheel%s)'%(n,n),q)]; low_=[q for q in leg if q!='gear'+n]
    rot(leg,P_(i),[(0,-115*s),(1,0)],(-1.20342,1.50429*s,-2.74854),(1,0,0)); rot(low_,P_(i),[(0,-50),(1,0)],(-1.34535,(2.26572+OUTW)*s,-3.85033),(0,1,0))
open(H+'xml/rj85.xml','w').write('<?xml version="1.0"?>\n<PropertyList>\n'+'\n'.join(an)+'\n</PropertyList>\n')
