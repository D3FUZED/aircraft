# copy of dev/b763/prep.py for the 767-300 freighter (other doors, other output names)
# FlightGear's background 767-300 (763.ac, GPL) -> xml/b763.ac + xml/b763.xml: the same body with gear doors cut out of the belly and wing,
# gear bays behind them, the gear taken apart into legs, bogies, wheels, and braces and trunnions added.  Units: FlightGear metres, x back, y right, z up.
import sys,math; W4='/work/w4'; sys.path.insert(0,W4)
import numpy as np, bpy
from mathutils.bvhtree import BVHTree
from acn import parse
SRC='/work/originals/flightgear/fgdata/AI/Aircraft/767/Models/763.ac'; TEX=['763-tex.png','763-wing.png','763-eng.png','763-gear.png','763-door.png']
O,_=parse(SRC); A=np.array
def polys(o): # list of (points Nx3, uv Nx2, component)
    V=A([(v[0],-v[2],v[1]) for v in o['V']]); par=list(range(len(V))); at={}
    def fnd(i):
        while par[i]!=i: par[i]=par[par[i]]; i=par[i]
        return i
    for i,v in enumerate(V): par[fnd(i)]=fnd(at.setdefault(tuple(np.round(v,3)),i))
    for _,_,s in o['S']:
        for q in s[1:]: par[fnd(q[0])]=fnd(s[0][0])
    P=[]; ND={}; k3=lambda v:tuple(np.round(v,3))
    for _,_,s in o['S']: # smooth direction of every corner: the faces around it that do not bend more than 40 degrees
        p=V[[q[0] for q in s]]; n=sum(np.cross(p[k]-p[0],p[k+1]-p[0]) for k in range(1,len(s)-1)); n=n/max(1e-12,np.linalg.norm(n))
        for i in range(len(p)): a,b=p[(i+1)%len(p)]-p[i],p[i-1]-p[i]; ND.setdefault(k3(p[i]),[]).append((n,math.acos(max(-1,min(1,a@b/max(1e-12,np.linalg.norm(a)*np.linalg.norm(b)))))))
    def nof(v,n): q=sum(m*w for m,w in ND[k3(v)] if m@n>.766); l=np.linalg.norm(q); return q/l if l>1e-9 else n
    for _,_,s in o['S']:
        p=V[[q[0] for q in s]]; n=sum(np.cross(p[k]-p[0],p[k+1]-p[0]) for k in range(1,len(s)-1)); n=n/max(1e-12,np.linalg.norm(n)); u=A([[q[1],q[2],*nof(v,n)] for q,v in zip(s,p)]); c=fnd(s[0][0])
        for k in range(1,len(s)-1): P.append((p[[0,k,k+1]],u[[0,k,k+1]],c))
    B={}
    for p,u,c in P: B.setdefault(c,[]).append(p)
    return P,{c:(np.concatenate(l).min(0),np.concatenate(l).max(0),len(l)) for c,l in B.items()}
def nrm(p):
    n=np.cross(p[1]-p[0],p[2]-p[0]); return n/max(1e-12,np.linalg.norm(n))
def cut(poly,n,o): # part of poly with n.p+o>=0, and the rest
    p,u=poly; h=p@A(n,float)+o; I=[];X=[]
    for i in range(len(p)):
        j=(i+1)%len(p); (I if h[i]>=0 else X).append((p[i],u[i]))
        if (h[i]>=0)!=(h[j]>=0):
            t=h[i]/(h[i]-h[j]); q=(p[i]+(p[j]-p[i])*t,u[i]+(u[j]-u[i])*t); I.append(q); X.append(q)
    f=lambda L:(A([q[0] for q in L]),A([q[1] for q in L])) if len(L)>2 else None
    return f(I),f(X)
def carve(poly,planes): # inside all planes, list of outside pieces
    out=[]
    for n,o in planes:
        if poly is None: break
        poly,x=cut(poly,n,o)
        if x is not None: out.append(x)
    return poly,out
def hexa(pts,s): # convex outline in x,|y| -> planes (vertical walls)
    c=A(pts,float).mean(0); R=[]
    for i in range(len(pts)):
        a,b=A(pts[i],float),A(pts[(i+1)%len(pts)],float); n=A([b[1]-a[1],a[0]-b[0]]); n/=np.linalg.norm(n)
        if n@(c-a)<0: n=-n
        R.append(((n[0],n[1]*s,0),-n@a))
    return R
OBJ={}; KIDS={} # name -> polygons (points, uv or None, material)
def put(name,p,u=None,mat=0): OBJ.setdefault(name,[]).append((A(p,float),u,mat))
body,comp=polys([o for o in O if o['name']=='763'][0]); gear,gcomp=polys([o for o in O if o['name']=='Gear'][0])
def which(lo,hi): # component by its box
    return min(comp,key=lambda c:np.abs(comp[c][0]-A(lo)).sum()+np.abs(comp[c][1]-A(hi)).sum())
FUS=which((-26.91,-2.52,1.79),(27.97,2.52,15.75)); FAIR=which((-9.74,-2.49,1.8),(5.41,2.49,4.18)); WR=which((-8.2,2.47,2.56),(8.33,23.99,5.73)); WL=which((-8.2,-23.99,2.56),(8.33,-2.47,5.73)); assert len({FUS,FAIR,WR,WL})==4
def tree(cs):
    P=[p for p,u,c in body if c in cs]; return BVHTree.FromPolygons([tuple(v) for p in P for v in p],[(3*i,3*i+1,3*i+2) for i in range(len(P))])
T_all=tree(set(comp)); T_wing={1:tree({WR}),-1:tree({WL})}; T_fair=tree({FAIR})
def below(t,x,y,d=2.5): h=t.ray_cast((x,y,-3),(0,0,1),20); return h[0][2] if h[0] else d
def above(t,x,y,d=4.): h=t.ray_cast((x,y,20),(0,0,-1),30); return h[0][2] if h[0] else d
# ---- outlines (x, distance from the middle)
MX=1.62; MY0=.16; wingz=lambda x:2.915+.122*x      # main bay; line where wing meets the fairing
LEG=[(-1.14,5.0),(.35,5.0),(.80,3.9),(.78,3.05),(-.70,3.05),(-1.40,4.1)]; TONGUE=[(-.70,3.05),(.78,3.05),(.78,2.45),(-.70,2.45)]
NX0,NX1,NX2,NY=-25.32,-23.35,-22.05,.66
TC={c:0 if c==FUS or c==FAIR or abs(comp[c][0][1])<2.4 and comp[c][1][0]<0 or comp[c][1][0]<-24 else 2 if comp[c][1][0]<1 and comp[c][0][0]<-8.2 and abs(comp[c][0][1]-comp[c][1][1])<4 else 1 for c in comp}; print('pictures',[(TC[c],comp[c][2]) for c in comp])
rest=[]
for p0,u0,c in body:
    todo=[(p0,u0)]
    for s,side in ((1,'R'),(-1,'L')):
        nxt=[]
        for q in todo:
            p,u=q; n=nrm(p)
            if p[:,1].max()*s<=0 and p[:,1].min()*s<=0: nxt.append(q); continue
            if c==FAIR:
                I,X=carve(q,[((1,0,0),MX),((-1,0,0),MX),((0,s,0),-MY0),((.122,0,-1),2.915)])
                nxt+=X
                if I is not None: put('MainDoor'+side,*I)
                continue
            if c==FUS and p[:,0].max()>-MX and p[:,0].min()<MX and p[:,2].min()<3.9:
                I,X=carve(q,[((1,0,0),MX),((-1,0,0),MX),((0,s,0),-MY0),((-.12,0,-1),3.67)]); nxt+=X; continue # freighter copy: only up to just below the top of the wing (was 3.9: a black slit showed beside the wing root)
            if c==(WR if s>0 else WL) and n[2]<-.2:
                I,X=carve(q,hexa(LEG,s))
                if I is not None: put('LegDoor'+side,*I,1)
                for x in X:
                    I,Y=carve(x,hexa(TONGUE,s)); nxt+=Y
                    if I is not None: put('LegTongueDoor'+side,*I,1)
                continue
            if c==FUS and n[2]<-.2 and p[:,0].min()<NX2 and p[:,0].max()>NX0:
                I,X=carve(q,[((1,0,0),-NX0),((-1,0,0),NX2),((0,s,0),0),((0,-s,0),NY)]); nxt+=X
                if I is not None:
                    F,Z=cut(I,(-1,0,0),NX1)
                    if F is not None: put('NoseDoorF'+side,*F)
                    if Z is not None: # rear doors carry the number, as in the source picture of these doors
                        P=Z[0]; t=(P[:,0]-NX1)/(NX2-NX1); w=np.abs(P[:,1])/NY; uu=.976-.127*t if s>0 else .719+.127*t; put('NoseDoorA'+side,P,np.concatenate([np.stack([uu,.329+.068*w],1),Z[1][:,2:]],1),4)
                continue
            nxt.append(q)
        todo=nxt
    # the fairing's hidden wall where the leg goes through
    for q in todo:
        if c==FAIR:
            pp=[q]
            for s in (1,-1): 
                o=[]
                for r in pp: I,X=carve(r,[((1,0,0),.70),((-1,0,0),.78),((0,s,0),-2.40),((0,0,-1),3.9)]); o+=X
                pp=o
            rest+=[(r,0) for r in pp]
        else: rest.append((q,TC[c]))
for q,k in rest: put('Body763',*q,k)
# ---- the inside of the doors: a copy a little further in, and a rim
def lining(name,off,mat=2,rim=1):
    L=list(OBJ[name]); off=A(off,float); cnt={}; k=lambda p:tuple(np.round(p,4))
    for p,u,m in L:
        put(name,(p+off)[::-1],None,mat)
        for i in range(len(p)):
            e=(k(p[i]),k(p[(i+1)%len(p)]))
            if e[::-1] in cnt: cnt.pop(e[::-1])
            else: cnt[e]=(p[i],p[(i+1)%len(p)])
    if rim:
        for a,b in cnt.values():
            if np.linalg.norm(a-b)>1e-3: put(name,[a,a+off,b+off,b][::-1] if 0 else [b,a,a+off,b+off][::1],None,3)
for sd,s in (('R',1),('L',-1)):
    lining('MainDoor'+sd,(0,-.045*s,.06)); lining('LegDoor'+sd,(0,0,.05)); lining('LegTongueDoor'+sd,(0,0,.04)); lining('NoseDoorF'+sd,(0,0,.045)); lining('NoseDoorA'+sd,(0,0,.045))
# ---- bays
def face(name,p,c,mat): # wound so that it faces the point c
    p=A(p,float); n=nrm(p); put(name,p if n@(A(c,float)-p.mean(0))>0 else p[::-1],None,mat)
def wall(a,b,zlo,zhi,c,mat=4,n=8): # vertical wall from the skin up, between two points (x,y)
    a,b=A(a,float),A(b,float)
    for i in range(n):
        p,q=a+(b-a)*i/n,a+(b-a)*(i+1)/n; lo=[zlo(*p),zlo(*q)]; hi=[zhi(*p),zhi(*q)]
        if min(hi)-min(lo)>.02: face('Bays',[(*p,lo[0]),(*q,lo[1]),(*q,hi[1]),(*p,hi[0])],c,mat)
for s in (1,-1):
    Y1=2.46; YK=1.95; YL=2.28; hb=lambda x:above(T_wing[s],x,2.55*s,3.8)-.07 # changed for the freighter copy: the roof of the bay comes down to the wing at its outer edge; at full height a black corner stuck out of the body above the wing root
    zf=lambda x,y:below(T_fair,x,y)+.01; zt=lambda x,y:4.15 if abs(y)<=YK else 4.15+(hb(x)-4.15)*min(1,(abs(y)-YK)/(YL-YK)); c=(0,1.3*s,3)
    for x in (MX,-MX): wall((x,MY0*s),(x,Y1*s),zf,zt,c,n=12)
    wall((-MX,MY0*s),(MX,MY0*s),zf,zt,c,n=4)
    zw=lambda x,y:wingz(x)+.01
    wall((-MX,Y1*s),(-.70,Y1*s),zw,zt,c,n=3); wall((.78,Y1*s),(MX,Y1*s),zw,zt,c,n=3)
    face('Bays',[(-MX,MY0*s,4.15),(MX,MY0*s,4.15),(MX,YK*s,4.15),(-MX,YK*s,4.15)],c,4)
    XS=[-MX,-.70,.04,.78,MX]
    for a_,b_ in zip(XS[:-1],XS[1:]): face('Bays',[(a_,YK*s,4.15),(b_,YK*s,4.15),(b_,YL*s,hb(b_)),(a_,YL*s,hb(a_))],c,4); face('Bays',[(a_,YL*s,hb(a_)),(b_,YL*s,hb(b_)),(b_,Y1*s,hb(b_)),(a_,Y1*s,hb(a_))],c,4)
    lo=lambda x,y:below(T_wing[s],x,max(2.5,abs(y))*s,2.9)+.01; hi=lambda x,y:above(T_wing[s],x,max(2.55,abs(y))*s,3.8)-.07; c=(-.1,3.8*s,3.4)
    ring=[(-1.14,5.0),(.35,5.0),(.80,3.9),(.78,3.05),(.78,Y1),(-.70,Y1),(-.70,3.05),(-1.40,4.1)]; ring=[(x,y*s) for x,y in ring]
    for i in range(8):
        if i!=4: wall(ring[i],ring[(i+1)%8],lo,hi,c,n=4)
    m=(-.1,3.9*s,hi(-.1,3.9*s))
    for i in range(8): a,b=ring[i],ring[(i+1)%8]; face('Bays',[(*a,hi(*a)),(*b,hi(*b)),m],(-.1,3.8*s,2),4)
    print('bay roof beside the wing',[round(hb(x),2) for x in XS],'wing line',[round(wingz(x),2) for x in XS])
zn=lambda x,y:below(T_all,x,y)+.01; zt=lambda x,y:4.05; c=(-23.6,0,3.3); r=[(NX0,-NY),(NX2,-NY),(NX2,NY),(NX0,NY)]
for i in range(4): wall(r[i],r[(i+1)%4],zn,zt,c,n=10 if i%2==0 else 6)
face('Bays',[(x,y,4.05) for x,y in r],c,4)
# ---- gear: which source piece belongs where
def boxof(c): return gcomp[c]
def tube(name,a,b,r,mat=1,n=10,r2=None):
    a,b=A(a,float),A(b,float); d=(b-a)/np.linalg.norm(b-a); e=np.cross(d,(0,0,1) if abs(d[2])<.9 else (1,0,0)); e/=np.linalg.norm(e); f=np.cross(d,e); r2=r if r2 is None else r2
    R=[(math.cos(2*math.pi*i/n)*e+math.sin(2*math.pi*i/n)*f) for i in range(n)]
    for i in range(n): p,q=R[i],R[(i+1)%n]; put(name,[a+p*r,a+q*r,b+q*r2,b+p*r2][::1] if nrm(A([a+p*r,a+q*r,b+q*r2]))@(p+q)>0 else [b+p*r2,b+q*r2,a+q*r,a+p*r],None,mat)
    for z,rr,sg in ((a,r,-1),(b,r2,1)):
        p=A([z+q*rr for q in R]); put(name,p if nrm(p)@(d*sg)>0 else p[::-1],None,mat)
for p,u,c in gear:
    lo,hi,n=gcomp[c]
    if hi[0]<-20:
        if abs(lo[1])>.7: continue # the source's fixed nose doors
        p=p.copy(); p[:,2]-=.14*np.clip((2.45-p[:,2])/1.2,0,1) if not(hi[2]<1.06 and lo[2]<.2) else .14; put('NoseWheels' if hi[2]<1.06 and lo[2]<.2 else 'NoseLeg',p,u,3)
    else:
        sd='R' if lo[1]>0 else 'L'
        if hi[0]-lo[0]>2 and hi[1]-lo[1]<.4: continue # the source's fixed leg doors
        if hi[2]<1.3: put('Bogie'+sd,p,u,3)
        elif p[:,2].max()<.93: put('Bogie'+sd,p,u,3) # the beam between the axles
        else: put('MainLeg'+sd,p,u,3)
# points of the mechanism
PV=(0,4.35,3.56); TOP=(-.05,3.34,3.33); LUG=(-.05,4.45,1.95); BOG=(-.01,4.6,.585); NP=(-22.5,0,2.66); NT=(-23.15,0,2.78); NL=(-22.52,0,1.52)
for sd,s in (('R',1),('L',-1)):
    m=lambda p:(p[0],p[1]*s,p[2]); L='MainLeg'+sd
    tube(L,m((0,4.585,2.95)),m((0,4.41,3.58)),.17); tube(L,m((-.95,4.35,3.56)),m((.55,4.35,3.56)),.10); tube(L,m((-.85,4.35,3.53)),m((-.05,4.52,2.05)),.055); tube(L,m((-.12,4.55,1.95)),m((.02,4.43,1.95)),.10)
    a,b=A(m(LUG)),A(m(TOP)); d=(b-a)/np.linalg.norm(b-a); l=np.linalg.norm(b-a)
    tube('BraceLow'+sd,a,a+d*l*.55,.062); tube('BraceUp'+sd,b,b-d*l*.55,.085)
a,b=A(NL),A(NT); d=(b-a)/np.linalg.norm(b-a); l=np.linalg.norm(b-a); tube('NoseBraceLow',a,a+d*l*.6,.035); tube('NoseBraceUp',b,b-d*l*.55,.05)
tube('NoseLeg',(-22.5,0,2.35),(-22.49,0,2.68),.085); tube('NoseLeg',(-22.5,-.42,2.66),(-22.5,.42,2.66),.06)
# ---- movement
S=lambda t:t*t*(3-2*t)
def leg(pos,full,a=.10,b=.88): return full*S(min(1,max(0,((1-pos)-a)/(b-a)))) # pos 1 = down
N=24; PS=[i/N for i in range(N+1)]; TH=92.; NTH=109.
X=[]
def rot(names,prop,ent,axis=None,cen=None,line=None):
    e=''.join(f'<entry><ind>{i:.4f}</ind><dep>{d:.3f}</dep></entry>' for i,d in ent)
    ax=('<axis>'+''.join(f'<{q}{k}-m>{v:.5f}</{q}{k}-m>' for k,p in ((1,line[0]),(2,line[1])) for q,v in zip('xyz',p))+'</axis>') if line else '<axis>'+''.join(f'<{q}>{v:.5f}</{q}>' for q,v in zip('xyz',axis))+'</axis><center>'+''.join(f'<{q}-m>{v:.5f}</{q}-m>' for q,v in zip('xyz',cen))+'</center>'
    X.append('<animation><type>rotate</type>'+''.join(f'<object-name>{n}</object-name>' for n in names)+f'<property>{prop}</property><interpolation>{e}</interpolation>{ax}</animation>')
ang=lambda v:math.degrees(math.atan2(v[1],v[0]))
def wrap(a): return (a+180)%360-180
G='gear/gear[%d]/position-norm'
for sd,s,k in (('R',1,2),('L',-1,1)):
    m=lambda p:(p[0],p[1]*s,p[2]); g=G%k; P=m(PV)
    rot(['mainR' if s>0 else 'mainL'],g,[(p,leg(p,TH)) for p in PS],(-s,0,0),P)
    rot(['Bogie'+sd],g,[(0,9),(.90,9),(1,0)],(0,1,0),m(BOG))  # the 767's bogie hangs with the front wheels low
    # brace: both halves always point at each other. work in the right-hand y,z plane
    low=[];up=[]
    for p in PS:
        t=math.radians(leg(p,TH)); r=A([LUG[1]-PV[1],LUG[2]-PV[2]]); q=A([PV[1]+r[0]*math.cos(t)+r[1]*math.sin(t),PV[2]-r[0]*math.sin(t)+r[1]*math.cos(t)]); T=A(TOP[1:]); L=A(LUG[1:])
        a0=ang(T-L); a1=ang(T-q); low.append((p,wrap(a1-a0+math.degrees(t)))); up.append((p,wrap(ang(q-T)-ang(L-T))))
    un=lambda e:[(p,a) for p,a in e]
    rot(['BraceLow'+sd],g,un(low),(s,0,0),m(LUG)); rot(['BraceUp'+sd],g,un(up),(s,0,0),m(TOP))
    hz=lambda x,y:below(T_wing[s],x,y*s)
    slope=math.degrees(math.atan2(hz(-.2,5.0)-hz(-.2,3.05),1.95)); full=90-slope-1.5
    rot(['legdoor'+sd],g,[(p,full*(1-leg(p,TH)/TH)) for p in PS],line=[(-1.14*1,5.0*s,hz(-1.14,5.0)),(.35,5.0*s,hz(.35,5.0))] if s>0 else [(.35,-5.0,hz(.35,5.0)),(-1.14,-5.0,hz(-1.14,5.0))])
    rot(['LegTongueDoor'+sd],g,[(0,0),(.62,0),(.86,-172),(1,-172)],line=[(-.70,3.05*s,hz(-.70,3.05)+.06),(.78,3.05*s,hz(.78,3.05)+.06)][::s])
    zk=below(T_fair,0,MY0*s); rot(['MainDoor'+sd],'gear/main-door-pos',[(0,0),(1,87)],(-s,0,0),(0,MY0*s,zk))
    ln=[(NX0,NY*s,zn(NX0,NY)),(NX1,NY*s,zn(NX1,NY))][::s]; rot(['NoseDoorF'+sd],'gear/nose-door-pos',[(0,0),(1,96)],line=ln)
    ln=[(NX1,NY*s,zn(NX1,NY)),(NX2,NY*s,zn(NX2,NY))][::s]; rot(['NoseDoorA'+sd],G%0,[(0,0),(.05,0),(.30,96),(1,96)],line=ln)
rot(['nose'],G%0,[(p,leg(p,NTH)) for p in PS],(0,1,0),NP)
low=[];up=[]
for p in PS:
    t=math.radians(leg(p,NTH)); r=A([NL[0]-NP[0],NL[2]-NP[2]]); q=A([NP[0]+r[0]*math.cos(t)+r[1]*math.sin(t),NP[2]-r[0]*math.sin(t)+r[1]*math.cos(t)]); T=A([NT[0],NT[2]]); L=A([NL[0],NL[2]])
    a0=ang(T-L); a1=ang(T-q); low.append((p,-wrap(a1-a0+math.degrees(t)))); up.append((p,-wrap(ang(q-T)-ang(L-T))))
rot(['NoseBraceLow'],G%0,low,(0,1,0),NL); rot(['NoseBraceUp'],G%0,up,(0,1,0),NT)
# ---- passenger and cargo doors get their movement through a small triangle inside the door (the door itself is cut by full.py)
exec(open(W4+'/dev/b76f/doors.py').read())
open(W4+'/xml/b76f.xml','w').write('<?xml version="1.0"?>\n<!-- made by dev/b76f/prep.py -->\n<PropertyList>\n'+'\n'.join(X)+'\n</PropertyList>\n')
# ---- write
MAT=[('paint',1,1,1),('leg',.66,.68,.70),('lining',.62,.63,.60),('rim',.42,.43,.44),('bay',.30,.31,.32)]
out=['AC3Db']+[f'MATERIAL "{n}" rgb {r} {g} {b}  amb 1 1 1  emis 0 0 0  spec 0 0 0  shi 0  trans 0' for n,r,g,b in MAT]
def obj(name):
    L=OBJ[name]; V=[];ix={};F=[]
    tex=any(u is not None for _,u,_ in L)
    for p,u,mt in L:
        ids=[]
        for v in p:
            k=tuple(np.round(v,5)); 
            if k not in ix: ix[k]=len(V); V.append(k)
            ids.append(ix[k])
        F.append((ids,u,mt))
    r=[]
    n_=0
    for tx in [0,1,2,3,4,None]: # one object per picture, same name
        S=[f for f in F if (f[1] is None if tx is None else f[1] is not None and f[2]==tx)]
        if not S: continue
        n_+=1; r+=['OBJECT poly',f'name "{name}"']+([f'texture "{TEX[tx]}"'] if tx is not None else [])+['crease 40',f'numvert {len(V)}']+['%.5f %.5f %.5f'%(x,z,-y) for x,y,z in V]+[f'numsurf {len(S)}']
        for ids,u,mt in S: r+=['SURF 0x10',f'mat {mt if u is None else 0}',f'refs {len(ids)}']+['%d %.6f %.6f'%(i,*(u[k][:2] if u is not None else (0,0))) for k,i in enumerate(ids)]
        r+=['kids 0']
    return r,n_
TREE={'':['Body763','Bays','NoseDoorFR','NoseDoorFL','NoseDoorAR','NoseDoorAL','MainDoorR','MainDoorL','BraceUpR','BraceUpL','NoseBraceUp']+DUMMY,'mainR':['MainLegR','BraceLowR','BogieR'],'mainL':['MainLegL','BraceLowL','BogieL'],'legdoorR':['LegDoorR','LegTongueDoorR'],'legdoorL':['LegDoorL','LegTongueDoorL'],'nose':['NoseLeg','NoseWheels','NoseBraceLow']}
top=[];nt=0
for g,L in TREE.items():
    r=[];n=0
    for x in L: a,b=obj(x); r+=a; n+=b
    if g: top+=['OBJECT group',f'name "{g}"',f'kids {n}']+r; nt+=1
    else: top+=r; nt+=n
open(W4+'/xml/b76f.ac','w').write('\n'.join(out+['OBJECT world',f'kids {nt}']+top)+'\n')
SP=[(v,q[2:]) for k,L in OBJ.items() for p,u,_ in L if u is not None for v,q in zip(p,u)]; np.savez_compressed(W4+'/xml/b76f_normals.npz',p=A([q[0] for q in SP],'f4'),n=A([q[1] for q in SP],'f4'))
print({k:len(v) for k,v in OBJ.items()})
