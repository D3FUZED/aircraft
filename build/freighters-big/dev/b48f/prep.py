# prep.py: finishes what gen.py drew: cuts the nose door, the wheel bays and the gear doors, puts the landing gear in (FGAddon 747-400_gear.ac, GPL) and writes all movements.
# Writes xml/<id>.ac, xml/<id>.xml, xml/<id>_normals.npz, cfg/<id>.json and dev/<id>/shape.json. The same file in dev/b74f and dev/b48f: the folder's name says which one is made.
import sys,os; HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE); sys.path.insert(0,'/work')
import gen; from gen import *; T_=os.path.basename(HERE); globals().update(gen.build(T_))
T=T_
# ================================================= the nose door
KB=below(T_hull,3.5,0); HX,HZ=5.0,7.90; K=(HX-3.5)/(HZ-KB); SL_=lambda h:3.5+(h-KB)*K # the sloped cut: from the hinge down to the belly
nz=[lambda p,u:HZ-p[2],lambda p,u:SL_(p[2])-p[0]]; N1=[]; skin=carveall([q for q in skin if q[0][:,0].min()<HX],nz,N1)+[q for q in skin if q[0][:,0].min()>=HX]
for p,u in N1: put('N1',p,u,'hull.png')
def edges(L): # the open edges of a set of polygons
    cnt={}; k=lambda p:tuple(np.round(p,4))
    for p in L:
        for i in range(len(p)):
            a,b=p[i],p[(i+1)%len(p)]; e=(k(a),k(b))
            if np.linalg.norm(a-b)<1e-4: continue
            if e[::-1] in cnt: cnt.pop(e[::-1])
            else: cnt[e]=(a,b)
    return list(cnt.values())
def inn(p,d): return p-hullnormal(p)*d
TH_=.16
for a,b in edges([p for p,u in N1]): 
    if max(a[0],b[0])<.3: continue
    q=[b,a,inn(a,TH_),inn(b,TH_)]; put('N1',q,None,3)
def edge(th): # where the skin meets the cut, at this angle round the body
    lo,hi=.6,HX
    f=lambda s:min(HZ-(p:=point(s,th)[0])[2],SL_(p[2])-p[0])
    for _ in range(40): m=(lo+hi)/2; lo,hi=(m,hi) if f(m)>0 else (lo,m)
    return lo
TT=np.linspace(0,math.pi,13); FT=[0,.08,.30,.36,.66,.72,1.]; LIN=[]
for t in TT:
    e=edge(max(.0,t)); LIN.append([inn(point(e+(1.30-e)*f,t)[0],TH_-.004 if f in(0,1.) else (.13 if f in(.30,.36,.66,.72) else TH_)) for f in FT])
LIN=A(LIN); LIN[0,:,1]=0; LIN[-1,:,1]=0
for sd in(1,-1):
    for i in range(len(TT)-1):
        for j in range(len(FT)-1):
            q=[LIN[i,j]*[1,sd,1],LIN[i,j+1]*[1,sd,1],LIN[i+1,j+1]*[1,sd,1],LIN[i+1,j]*[1,sd,1]]
            for t in((q[0],q[1],q[2]),(q[0],q[2],q[3])):
                t=A(t); c=A([t[:,0].mean()+.6,0,5.4]); 
                if np.linalg.norm(np.cross(t[1]-t[0],t[2]-t[0]))<1e-6: continue
                put('N1',t if nrm(t)@(c-t.mean(0))>0 else t[::-1],None,18 if j in(2,4) else 17)
        a,b=LIN[i,-1]*[1,sd,1],LIN[i+1,-1]*[1,sd,1]; t=A([a,b,[1.30,0,5.0]]); t[:,0]=1.36; put('N1',t if nrm(t)[0]>0 else t[::-1],None,19)
        for q in((LIN[i,-1],LIN[i+1,-1]),): # from the lining to the plate
            a,b=q[0]*[1,sd,1],q[1]*[1,sd,1]; r=A([a,b,[1.36,b[1],b[2]],[1.36,a[1],a[2]]]); r=r if nrm(r)@(A([1.33,0,5.2])-r.mean(0))>0 else r[::-1]; put('N1',r,None,17)
# ---- the fixed frame behind it (kept as it is at every distance but the largest: "Room" in the name)
IN=[(1.78,FLOOR),(1.82,5.75),(1.72,6.4),(1.50,7.05),(1.26,7.63)] # the opening: half width, height
def wall2(L,mat,name='RoomFrame'): # strips between two lines of (half width out, half width in, height) in the sloped plane
    for (a,b,h),(c,d,g_) in zip(L[:-1],L[1:]):
        for sd in(1,-1):
            q=A([[SL_(h)+.012,sd*b,h],[SL_(h)+.012,sd*a,h],[SL_(g_)+.012,sd*c,g_],[SL_(g_)+.012,sd*d,g_]]); q=q if nrm(q)[0]<0 else q[::-1]; put(name,q,None,mat)
def wo(h): # skin in the sloped plane
    return side(SL_(h)+.012,h)
low_=[KB+.04,KB+.16,KB+.36,4.0,4.35,4.75,FLOOR-.10]; W_=[wo(h) for h in low_]; seal=.05
wall2([(max(.02,w-.012),max(.0,w-seal),h) for w,h in zip(W_,low_)],3); wall2([(max(.0,w-seal),0,h) for w,h in zip(W_,low_)],17)
up_=[FLOOR-.10,FLOOR,5.75,6.4,7.05,7.63]; W2=[wo(h) for h in up_]; I2=[0,*[q[0] for q in IN]]
wall2([(w-.012,w-seal,h) for w,h in zip(W2,up_)],3); wall2([(w-seal,i,h) for w,i,h in list(zip(W2,I2,up_))[1:]],17); wall2([(W2[0]-seal,0,up_[0]),(W2[1]-seal,0,up_[1])],17)
top_=[7.63,7.80,7.885]; W3_=[wo(h) for h in top_]; wall2([(w-.012,w-seal,h) for w,h in zip(W3_,top_)],3); wall2([(w-seal,0,h) for w,h in zip(W3_,top_)],20)
xs_=[3.86,4.0,4.2,4.45,4.7,HX]; hz_=7.885; ww=[max(.02,side(x,hz_)-.012) for x in xs_] # the plate under the cockpit
for (x,w),(y,v) in zip(list(zip(xs_,ww))[:-1],list(zip(xs_,ww))[1:]): q=A([[x,-w,hz_],[x,w,hz_],[y,v,hz_],[y,-v,hz_]]); put('RoomFrame',q if nrm(q)[2]<0 else q[::-1],None,20)
for sd in(1,-1): # two lamps in it, that light the loading
    q=A([[4.30,sd*.38,hz_-.012],[4.30,sd*.62,hz_-.012],[4.46,sd*.62,hz_-.012],[4.46,sd*.38,hz_-.012]]); put('RoomFrame',q if nrm(q)[2]<0 else q[::-1],None,21)
x0_,x1_=SL_(FLOOR)-.42,SL_(FLOOR)+.03; lip=[(x0_,1.40),(x0_+.12,1.72),(x1_,1.72)] # the edge of the floor reaches out in front
for h,up in((FLOOR+.004,1),(FLOOR-.11,-1)): q=A([[x,y,h] for x,y in lip]+[[x,-y,h] for x,y in lip[::-1]]); put('RoomFrame',q if nrm(q)[2]*up>0 else q[::-1],None,22)
pl=[(x1_,1.72),(x0_+.12,1.72),(x0_,1.40),(x0_,-1.40),(x0_+.12,-1.72),(x1_,-1.72)]
for a,b in zip(pl[:-1],pl[1:]): q=A([[*a,FLOOR-.11],[*b,FLOOR-.11],[*b,FLOOR+.004],[*a,FLOOR+.004]]); m_=q.mean(0)-A([x1_,0,FLOOR]); m_[2]=0; put('RoomFrame',q if nrm(q)@m_>0 else q[::-1],None,3)
# ================================================= gear: places of the source moved to ours
GD=NW+21.995; WD=WG-2.085; BD=BG-5.465
B0,B1,B2=MW-3.05,MW+1.18,MW+2.02; BY0,BY1=.28,2.95; RF=4.60 if not F else 4.75 # the bay for the wheels in the belly, front and rear end, the slot of the body legs behind it
LX0,LX1,LY=WG-.62,WG+.64,5.95                               # the leg's way through the wing
SY0,SY1=1.42,2.38
NX0,NX1,NX2,NY,NY2=4.03,NW-.72,NW+.34,.88,.57
T_f=tree([q[0] for q in fair]); T_low=tree([q[0] for q in fair]+[p for p,u,sd,n in flat if n=='wing.png'])
# ---- the fairing and the root of the wing run on inside the body. In front of the bays and behind them the lower holds are there, so what lies deeper than this under the skin goes. Between them the bays cover it
UNDER=.09
def outside(p): l,n,_,d=T_hull.find_nearest(tuple(p)); return d*(1 if A(p)@A(n)-A(l)@A(n)>0 else -1) # metres outside the skin, inside less than nought
def trim(p,u):
    h=[outside(v)+UNDER for v in p]
    if min(h)>=0: return p,u
    if max(h)<=0: return None
    P_=[]; U_=[]
    for i in range(len(p)):
        j=(i+1)%len(p)
        if h[i]>=0: P_.append(p[i]); U_.append(u[i])
        if (h[i]>=0)!=(h[j]>=0): # the place on the edge, found the same way from both sides
            a,b=(i,j) if tuple(p[i])<tuple(p[j]) else (j,i); lo,hi=0.,1.
            for _ in range(24): m=(lo+hi)/2; lo,hi=(m,hi) if (outside(p[a]+(p[b]-p[a])*m)+UNDER>=0)==(h[a]>=0) else (lo,m)
            P_.append(p[a]+(p[b]-p[a])*lo); U_.append(u[a]+(u[b]-u[a])*lo)
    return (A(P_),A(U_)) if len(P_)>2 else None
def shell(L): # polygons with whatever belongs to them
    out=[]
    for p,u,*k in L:
        if min(outside(v) for v in p)>=-UNDER: out.append((p,u,*k)); continue
        front,x=cut((p,u),lambda v,_:B0-.15-v[0]); mid_,back=cut(x,lambda v,_:B2+.15-v[0]) if x is not None else (None,None)
        for q in(front,back):
            q=q and trim(*q)
            if q: out.append((*q,*k))
        if mid_ is not None: out.append((*mid_,*k))
    return out
fair=shell(fair); flat=[q for q in flat if q[3]!='wing.png']+shell([q for q in flat if q[3]=='wing.png'])
rest=[]
for p,u,sd in fair:
    f=lambda v,s=sd:v*[1,s,1]; pool=[(p,u)]
    I=[];pool=carveall(pool,[lambda p,u:p[0]-B0,lambda p,u:B1-p[0],lambda p,u:p[1]*sd-BY0,lambda p,u:BY1-p[1]*sd,lambda p,u:4.3-p[2]],I) # below 4.3 only: farther up the fairing's edge turns in again behind the skin, and a strip of it went along with the door
    J=[];pool=carveall(pool,[lambda p,u:p[0]-LX0,lambda p,u:LX1-p[0],lambda p,u:p[1]*sd-BY1,lambda p,u:4.3-p[2]],J)
    for q in I+[q for q in J if any(v[2]<below(T_wl,v[0],abs(v[1]),9.)-.01 for v in q[0])]: put('MainDoor'+('R' if sd>0 else 'L'),*q,'fair.png')
    I=[];pool=carveall(pool,[lambda p,u:p[0]-B1,lambda p,u:B2-p[0],lambda p,u:p[1]*sd-SY0,lambda p,u:SY1-p[1]*sd],I)
    for q in I: put('BodyDoor'+('R' if sd>0 else 'L'),*q,'fair.png')
    rest+=pool
for p,u in rest: put('Fairing',p,u,'fair.png')
keep=[]
for q in skin: # the round body behind the fairing gives way to the bays; nose doors
    p=q[0]
    if p[:,0].max()>B0 and p[:,0].min()<B2 and p[:,2].min()<RF:
        L_=[q];I=[]; L_=carveall(L_,[lambda p,u:p[0]-B0,lambda p,u:B2-p[0],lambda p,u:RF+.1-p[2],lambda p,u:2.90-abs(p[1])],I); keep+=L_; continue
    if p[:,0].max()>NX0 and p[:,0].min()<NX2 and p[:,2].min()<3.4 and np.abs(p[:,1]).min()<NY+.3:
        sd=1 if p[:,1].mean()>0 else -1; L_=[q];I=[];J=[]; L_=carveall(L_,[lambda p,u:p[0]-NX0,lambda p,u:NX1-p[0],lambda p,u:NY-p[1]*sd,lambda p,u:3.6-p[2]],I); L_=carveall(L_,[lambda p,u:p[0]-NX1,lambda p,u:NX2-p[0],lambda p,u:NY2-p[1]*sd,lambda p,u:3.6-p[2]],J)
        for r in I: put('NoseDoorF'+('R' if sd>0 else 'L'),*r,'hull.png')
        for r in J: put('NoseDoorA'+('R' if sd>0 else 'L'),*r,'hull.png')
        keep+=L_; continue
    keep.append(q)
for p,u in keep: put('Hull',p,u,'hull.png')
wrest=[]
for p,u,sd,n in flat:
    if n!='wing.png': put({'tip.png':'Winglet','stab.png':'Stab','fin.png':'Fin'}[n],p,u,n); continue
    L_=[(p,u)]; I=[]
    L_=carveall(L_,[lambda p,u:p[0]-B0+.1,lambda p,u:B2+.1-p[0],lambda p,u:2.92-p[1]*sd],I) # inside the body nothing of the wing may cross the bay
    if nrm(p)[2]<-.2:
        J=[];L_=carveall(L_,[lambda p,u:p[0]-LX0,lambda p,u:LX1-p[0],lambda p,u:LY-p[1]*sd],J)
        for r in J:
            D_,Z_=cut(r,lambda p,u:p[1]*sd-4.05)
            if D_: put('LegDoor'+('R' if sd>0 else 'L'),*D_,'wing.png')
            if Z_: put('LegTongueDoor'+('R' if sd>0 else 'L'),*Z_,'wing.png')
    wrest+=L_
for p,u in wrest: put('WingRoot' if np.abs(p[:,1]).max()<4.05 else 'Wing',p,u,'wing.png') # the root is not simplified: its line along the body would fray
def loose(L,far=.3): # pieces of a door that lie farther than this from its largest piece: how many faces, and their box
    par={}; key=lambda v:tuple(np.round(v,3))
    def f(a):
        while par.setdefault(a,a)!=a: a=par[a]
        return a
    for p in L:
        for v in p[1:]: par[f(key(v))]=f(key(p[0]))
    G={}
    for p in L: G.setdefault(f(key(p[0])),[]).append(p)
    G=sorted((np.concatenate(g) for g in G.values()),key=len); out=[]
    while len(G)>1: # the small ones join when they are near, until nothing changes
        i=next((i for i,g in enumerate(G[:-1]) if min(np.linalg.norm(G[-1]-v,axis=1).min() for v in g)<far),None)
        if i is None: return [(len(g),g.min(0).round(2).tolist(),g.max(0).round(2).tolist()) for g in G[:-1]]
        G[-1]=np.concatenate([G[-1],G.pop(i)])
    return out
# ---- the inside of the doors: a copy a little further in, and a rim
def lining(name,off,mat=2,rimmat=3):
    L=[q for q in OBJ[name]]; off=A(off,float); E=edges([p for p,u,m in L])
    for p,u,m in L: put(name,(p+off)[::-1],None,mat)
    for a,b in E: put(name,[b,a,a+off,b+off],None,rimmat)
for sd,s in(('R',1),('L',-1)):
    lining('MainDoor'+sd,(0,-.05*s,.07)); lining('BodyDoor'+sd,(0,0,.05)); lining('LegDoor'+sd,(0,0,.05)); lining('LegTongueDoor'+sd,(0,0,.04)); lining('NoseDoorF'+sd,(0,0,.05)); lining('NoseDoorA'+sd,(0,0,.05))
# ---- bays
def face(name,p,c,mat):
    p=A(p,float); n=nrm(p); put(name,p if n@(A(c,float)-p.mean(0))>0 else p[::-1],None,mat)
def wall(a,b,zlo,zhi,c,mat=4,n=8): # upright wall from the skin up, between two points (s,y)
    a,b=A(a,float),A(b,float)
    for i in range(n):
        p,q=a+(b-a)*i/n,a+(b-a)*(i+1)/n; lo=[zlo(*p),zlo(*q)]; hi=[zhi(*p),zhi(*q)]
        if min(hi)-min(lo)>.02: face('Bays',[(*p,lo[0]),(*q,lo[1]),(*q,hi[1]),(*p,hi[0])],c,mat)
for s in(1,-1):
    zf=lambda x,y:below(T_f,x,y)+.01; zt=lambda x,y:RF; c=(MW,1.6*s,3.2); y0,y1=BY0*s,BY1*s
    hw=lambda x,y:above(T_wl,x,max(3.0,abs(y)))-.08
    wall((B0,y0),(B0,y1),zf,zt,c,n=9); wall((B0,y0),(B2,y0),zf,zt,c,n=3)
    wall((B1,y0),(B1,SY0*s),zf,zt,c,n=3); wall((B1,SY1*s),(B1,y1),zf,zt,c,n=2); wall((B1,SY0*s),(B2,SY0*s),zf,zt,(B1+.3,1.9*s,3),n=1); wall((B1,SY1*s),(B2,SY1*s),zf,zt,(B1+.3,1.9*s,3),n=1); wall((B2,SY0*s),(B2,SY1*s),zf,zt,(B1+.3,1.9*s,3),n=2)
    wall((B0,y1),(LX0,y1),zf,zt,c,n=2); wall((LX1,y1),(B1,y1),zf,zt,c,n=3)
    face('Bays',[(B0,y0,RF),(B1,y0,RF),(B1,y1,RF),(B0,y1,RF)],c,4); face('Bays',[(B1,SY0*s,RF),(B2,SY0*s,RF),(B2,SY1*s,RF),(B1,SY1*s,RF)],(B1+.3,1.9*s,3),4)
    zl=lambda x,y:(below(T_wl,x,abs(y)) if abs(y)>3.24 else below(T_low,x,abs(y)))+.01; c=(WG,4.4*s,3.6); R_=[(LX0,y1),(LX0,LY*s),(LX1,LY*s),(LX1,y1)]
    ys_=[BY1,3.06,3.14,3.20,3.25,3.6,4.3,5.1,LY]
    for a,b in zip(ys_[:-1],ys_[1:]): wall((LX0,a*s),(LX0,b*s),zl,hw,c,n=1); wall((LX1,a*s),(LX1,b*s),zl,hw,c,n=1)
    wall(R_[1],R_[2],zl,hw,c,n=3)
    Y_=np.linspace(BY1,LY,5)
    for a,b in zip(Y_[:-1],Y_[1:]): face('Bays',[(LX0,a*s,hw(LX0,a)),(LX1,a*s,hw(LX1,a)),(LX1,b*s,hw(LX1,b)),(LX0,b*s,hw(LX0,b))],(WG,4.4*s,2.5),4)
    a=BY1; face('Bays',[(LX0,y1,hw(LX0,a)),(LX1,y1,hw(LX1,a)),(LX1,y1,RF),(LX0,y1,RF)],(MW,1.6*s,4),4)
zn=lambda x,y:below(T_hull,x,y,3.)+.01; NR=4.72; c=(5.6,0,3.8)
wall((NX0,-NY),(NX0,NY),zn,lambda x,y:NR,c,n=6); wall((NX2,-NY2),(NX2,NY2),zn,lambda x,y:NR,c,n=4)
for s in(1,-1): wall((NX0,NY*s),(NX1,NY*s),zn,lambda x,y:NR,c,n=5); wall((NX1,NY*s),(NX1,NY2*s),zn,lambda x,y:NR,c,n=1); wall((NX1,NY2*s),(NX2,NY2*s),zn,lambda x,y:NR,c,n=2)
face('Bays',[(NX0,-NY,NR),(NX2,-NY,NR),(NX2,NY,NR),(NX0,NY,NR)],c,4)
# ---- the legs. The wing legs hang this much higher than on the source, so that they lie behind their doors when they are up
LZ=.11 if not F else .36
def tube(name,a,b,r,mat=1,n=10,r2=None,caps=(1,1)):
    a,b=A(a,float),A(b,float); d=(b-a)/np.linalg.norm(b-a); e=np.cross(d,(0,0,1) if abs(d[2])<.9 else (1,0,0)); e/=np.linalg.norm(e); f=np.cross(d,e); r2=r if r2 is None else r2
    R=[(math.cos(2*math.pi*i/n)*e+math.sin(2*math.pi*i/n)*f) for i in range(n)]
    for i in range(n): p,q=R[i],R[(i+1)%n]; t=A([a+p*r,a+q*r,b+q*r2,b+p*r2]); put(name,t if nrm(t)@(p+q)>0 else t[::-1],None,mat)
    for z,rr,sg,k in((a,r,-1,caps[0]),(b,r2,1,caps[1])):
        if not k: continue
        p=A([z+q*rr for q in R]); put(name,p if nrm(p)@(d*sg)>0 else p[::-1],None,mat)
def block(name,lo,hi,mat=1): # box
    (a,b,c),(d,e,f)=lo,hi; m=(A(lo)+A(hi))/2
    for q in(((a,b,c),(d,b,c),(d,b,f),(a,b,f)),((a,e,c),(d,e,c),(d,e,f),(a,e,f)),((a,b,c),(a,e,c),(a,e,f),(a,b,f)),((d,b,c),(d,e,c),(d,e,f),(d,b,f)),((a,b,c),(d,b,c),(d,e,c),(a,e,c)),((a,b,f),(d,b,f),(d,e,f),(a,e,f))):
        q=A(q); put(name,q if nrm(q)@(q.mean(0)-m)>0 else q[::-1],None,mat)
WR=.618; WP=[(-.25,0),(-.255,.353),(-.205,.565),(-.10,.618),(.10,.618),(.205,.565),(.255,.353),(.15,.29),(.12,.12),(.18,0)] # the source's tyre with fewer rings; the hollow of the rim is ours. From the leg's side outwards
WM=[23,15,15,15,15,15,16,16,24]
def wheel(name,x,y,h,out,n=18): # out: side that faces away from the leg
    for i in range(n):
        a,b=2*math.pi*i/n,2*math.pi*(i+1)/n
        for (y0,r0),(y1,r1),m in zip(WP[:-1],WP[1:],WM):
            q=[[x+r0*math.cos(a),y+y0*out,h+r0*math.sin(a)],[x+r0*math.cos(b),y+y0*out,h+r0*math.sin(b)],[x+r1*math.cos(b),y+y1*out,h+r1*math.sin(b)],[x+r1*math.cos(a),y+y1*out,h+r1*math.sin(a)]]
            q=A([q[0],q[2],q[3]] if r0<1e-6 else [q[0],q[1],q[2]] if r1<1e-6 else q); d=A([(r0+r1)/2*math.cos((a+b)/2)*0,0,0]); nn=A([(y1-y0)*out*math.cos((a+b)/2),-(r1-r0)*out*out,(y1-y0)*out*math.sin((a+b)/2)]); nn=A([(y1-y0)*math.cos((a+b)/2),-(r1-r0)*out,(y1-y0)*math.sin((a+b)/2)])
            put(name,q if nrm(q)@nn>0 else q[::-1],None,m)
Og,_=parse(SRC+'fgaddon/747-400/Models/747-400_gear.ac')
def take(src,name,shift,mat=1,sy=1): # a piece of the source's gear
    for o in Og:
        if o['name']!=src: continue
        V=A([(v[0],-v[2],v[1]) for v in o['V']])+A(shift)
        for _,_,q in o['S']:
            if len(q)>2: p=V[[r[0] for r in q]]*[1,sy,1]; put(name,p[::sy],None,mat)
for sd,s in(('R',1),('L',-1)):
    m=lambda x,y,h:(x,y*s,h); ML,BO='WingLeg'+sd,'WingBogie'+sd; x=WG; y=5.50
    tube(ML,m(x,y,1.36),m(x,y,3.35+LZ),.205,1,12); tube(ML,m(x,y,.60),m(x,y,1.40),.145,25,12); tube(ML,m(x,y,1.33),m(x,y,1.45),.225,1,12); tube(ML,m(x-.75,y-.03,3.62+LZ),m(x+.75,y-.03,3.62+LZ),.11); tube(ML,m(x,y,3.2+LZ),m(x,y-.03,3.72+LZ),.19,1,10); tube(ML,m(x-.66,y-.03,3.58+LZ),m(x-.05,y,2.05),.07,1,8); tube(ML,m(x+.17,y-.28,2.2),m(x+.17,y-.28,3.3+LZ),.05,25,8)
    tube(ML,m(x-.12,y-.12,1.80),m(x+.12,y-.12,1.80),.10,1,8)
    for k,xx,yy,LG,BB in((0,WG,5.50,ML,BO),(1,BG,1.91,'BodyLeg'+sd,'BodyBogie'+sd)):
        block(BB,m(xx-.92,yy-.13*s*s,.50),m(xx+.92,yy+.13,.80)) if s>0 else block(BB,(xx-.92,-yy-.13,.50),(xx+.92,-yy+.13,.80))
        for ax in(-.80,.80):
            tube(BB,m(xx+ax,yy-.62,WR),m(xx+ax,yy+.62,WR),.085,25,8); wheel(BB,xx+ax,(yy+.5525)*s,WR,s); wheel(BB,xx+ax,(yy-.5525)*s,WR,-s)
        tube(BB,m(xx-.70,yy+.20,.92),m(xx+.70,yy+.20,.92),.035,1,6) # brake rod
        # torque links behind the leg
        for za,xa,zb,xb in((1.50,.18,1.18,.62),(.86,.16,1.18,.62)):
            for q in(-.11,.11): a,b=A(m(xx+xa,yy+q,za)),A(m(xx+xb,yy+q*.35,zb)); tube(LG if za>1.2 else LG,a,b,.055,1,6)
    x=BG;y=1.91; BL='BodyLeg'+sd
    tube(BL,m(x,y,1.36),m(x,y,3.60),.205,1,12); tube(BL,m(x,y,.60),m(x,y,1.40),.145,25,12); tube(BL,m(x,y,1.33),m(x,y,1.45),.225,1,12); tube(BL,m(x,y-.44,3.66),m(x,y+.42,3.66),.12); tube(BL,m(x+.19,y-.2,2.0),m(x+.19,y-.2,3.2),.05,25,8)
# nose leg: the source's torque links, the rest again
sh=(GD,0,5.62); NL_='NoseLeg'
tube(NL_,(NW,0,1.90),(NW,0,3.62),.19,1,12); tube(NL_,(NW,0,WR),(NW,0,1.95),.125,25,12); tube(NL_,(NW,0,1.86),(NW,0,1.98),.21,1,12); tube(NL_,(NW,-.50,3.62),(NW,.50,3.62),.09); tube(NL_,(NW,-.66,WR),(NW,.66,WR),.075,25,8)
for n in('GearNoseTorqueLinkUp','GearNoseTorqueLinkLow_1'): take(n,NL_,sh)
tube(NL_,(NW-.58+0,-.09,1.05+.40),(NW-.58,.09,1.45),.05,1,8)
block(NL_,(NW-.46,-.21,2.02),(NW-.15,.21,2.42)); 
for s in(1,-1): tube(NL_,(NW+.02,s*.18,2.42),(NW+.02,s*.46,3.55),.055,1,8); tube(NL_,(NW-.46,s*.12,2.24),(NW-.52,s*.12,2.24),.10,21,10); wheel(NL_,NW,s*.5525,WR,s) # braces, two lamps, wheels
# ---- movement
def leg(pos,full,a=.10,b=.88): return full*S(min(1,max(0,((1-pos)-a)/(b-a)))) # pos 1 = down
N=24; PS=[i/N for i in range(N+1)]; TH_W=86.; TH_B=88.; TH_N=101.
X=[]
def rot(names,prop,ent,axis=None,cen=None,line=None):
    e=''.join(f'<entry><ind>{i:.4f}</ind><dep>{d:.3f}</dep></entry>' for i,d in ent)
    ax=('<axis>'+''.join(f'<{q}{k}-m>{v:.5f}</{q}{k}-m>' for k,p in((1,line[0]),(2,line[1])) for q,v in zip('xyz',p))+'</axis>') if line else '<axis>'+''.join(f'<{q}>{v:.5f}</{q}>' for q,v in zip('xyz',axis))+'</axis><center>'+''.join(f'<{q}-m>{v:.5f}</{q}-m>' for q,v in zip('xyz',cen))+'</center>'
    X.append('<animation><type>rotate</type>'+''.join(f'<object-name>{n}</object-name>' for n in names)+f'<property>{prop}</property><interpolation>{e}</interpolation>{ax}</animation>')
ang=lambda v:math.degrees(math.atan2(v[1],v[0])); wrap=lambda a:(a+180)%360-180
G='gear/gear[%d]/position-norm'; PV=(WG,5.47,3.62+LZ); LUG=(WG,5.38,1.80); TOP=(WG,3.72,3.55+LZ); BP=(BG,1.91,3.66)
def brace(low,up,a,b,r1,r2,k=.55): # two halves that slide into each other between two points
    a,b=A(a),A(b); d=(b-a)/np.linalg.norm(b-a); l=np.linalg.norm(b-a); tube(low,a,a+d*l*k,r1,25,8); tube(up,b,b-d*l*k,r2,1,8)
for sd,s,k in(('R',1,2),('L',-1,1)):
    m=lambda p:(p[0],p[1]*s,p[2]); g=G%k; brace('BraceLow'+sd,'BraceUp'+sd,m(LUG),m(TOP),.065,.095)
    rot(['wing'+sd],g,[(p,leg(p,TH_W)) for p in PS],(-s,0,0),m(PV)); rot(['WingBogie'+sd],g,[(0,7),(.9,7),(1,0)],(0,1,0),m((WG,5.5,WR))); rot(['body'+sd],G%(k+2),[(p,leg(p,TH_B)) for p in PS],(0,1,0),m(BP)); rot(['BodyBogie'+sd],G%(k+2),[(0,-7),(.9,-7),(1,0)],(0,1,0),m((BG,1.91,WR)))
    low=[];up=[]
    for p in PS:
        t=math.radians(leg(p,TH_W)); r=A([LUG[1]-PV[1],LUG[2]-PV[2]]); q=A([PV[1]+r[0]*math.cos(t)+r[1]*math.sin(t),PV[2]-r[0]*math.sin(t)+r[1]*math.cos(t)]); T_=A(TOP[1:]); L_=A(LUG[1:]); a0=ang(T_-L_); a1=ang(T_-q); low.append((p,wrap(a1-a0+math.degrees(t)))); up.append((p,wrap(ang(q-T_)-ang(L_-T_))))
    rot(['BraceLow'+sd],g,low,(s,0,0),m(LUG)); rot(['BraceUp'+sd],g,up,(s,0,0),m(TOP))
    hz=lambda x,y:below(T_wl,x,y); slope=math.degrees(math.atan2(hz(WG,LY)-hz(WG,4.05),LY-4.05)); full=90-slope-2
    ln=[(LX0,LY*s,hz(LX0,LY)),(LX1,LY*s,hz(LX1,LY))]; rot(['legdoor'+sd],g,[(p,full*(1-leg(p,TH_W)/TH_W)) for p in PS],line=ln if s>0 else ln[::-1])
    ln=[(LX0,4.05*s,hz(LX0,4.05)+.06),(LX1,4.05*s,hz(LX1,4.05)+.06)]; rot(['LegTongueDoor'+sd],g,[(0,0),(.62,0),(.86,-172),(1,-172)],line=ln[::s])
    zk=below(T_f,MW,BY0); rot(['MainDoor'+sd],'gear/main-door-pos',[(0,0),(1,84)],(-s,0,0),(0,BY0*s,zk))
    zk=below(T_f,B1+.3,SY1); ln=[(B1,SY1*s,zk),(B2,SY1*s,zk)][::s]; rot(['BodyDoor'+sd],G%(k+2),[(0,0),(.05,0),(.30,92),(1,92)],line=ln)
    z_=lambda x,y:below(T_hull,x,y,3.); ln=[(NX0,NY*s,z_(NX0,NY)),(NX1,NY*s,z_(NX1,NY))][::s]; rot(['NoseDoorF'+sd],'gear/nose-door-pos',[(0,0),(1,94)],line=ln)
    ln=[(NX1,NY2*s,z_(NX1,NY2)),(NX2,NY2*s,z_(NX2,NY2))][::s]; rot(['NoseDoorA'+sd],G%0,[(0,0),(.05,0),(.30,98),(1,98)],line=ln)
rot(['nose'],G%0,[(p,leg(p,TH_N)) for p in PS],(0,1,0),(NW,0,3.62))
NLUG=(NW,0,2.30); NTOP=(NW+.95 if 0 else NW-1.10,0,3.75); brace('NoseBraceLow','NoseBraceUp',NLUG,NTOP,.045,.065,.6); low=[];up=[]
for p in PS:
    t=math.radians(leg(p,TH_N)); PN_=(NW,3.62); r=A([NLUG[0]-PN_[0],NLUG[2]-PN_[1]]); q=A([PN_[0]+r[0]*math.cos(t)+r[1]*math.sin(t),PN_[1]-r[0]*math.sin(t)+r[1]*math.cos(t)]); T_=A([NTOP[0],NTOP[2]]); L_=A([NLUG[0],NLUG[2]]); a0=ang(T_-L_); a1=ang(T_-q); low.append((p,-wrap(a1-a0+math.degrees(t)))); up.append((p,-wrap(ang(q-T_)-ang(L_-T_))))
rot(['NoseBraceLow'],G%0,low,(0,1,0),NLUG); rot(['NoseBraceUp'],G%0,up,(0,1,0),NTOP)
rot(['N1'],'door-N1',[(0,0),(.12,72*S(.12)),(.25,72*S(.25)),(.4,72*S(.4)),(.5,36),(.6,72*S(.6)),(.75,72*S(.75)),(.88,72*S(.88)),(1,72)],(0,1,0),(HX,0,HZ))
exec(open(HERE+'/doors.py').read())
open(W4+f'/xml/{T}.xml','w').write('<?xml version="1.0"?>\n<!-- made by dev/%s/prep.py -->\n<PropertyList>\n'%T+'\n'.join(X)+'\n</PropertyList>\n')
# ---- write
MAT=[('paint',1,1,1),('leg',.70,.72,.73),('lining',.70,.72,.68),('rim',.38,.39,.40),('bay',.27,.28,.27),('tailend',.30,.29,.28),('glass',.115,.135,.165),('tips',.73,.75,.77),('lip',.80,.81,.82),('duct',.60,.62,.64),('dark',.17,.17,.18),*((('core',.56,.555,.54),('plug',.46,.385,.32)) if F else (('core',.33,.325,.32),('plug',.36,.34,.32))),('spinner',.22,.225,.24),('under',.64,.66,.68),
 ('tyre',.165,.165,.17),('hub',.74,.755,.77),('nosein',.78,.79,.74),('rib',.86,.865,.82),('plate',.70,.72,.69),('ceiling',.72,.74,.72),('lamp',.98,.97,.92),('lip2',.52,.54,.56),('hubback',.45,.46,.47),('hubcap',.66,.675,.69),('chrome',.80,.82,.84),('white',.90,.905,.91),('red',.80,.10,.07)]
out=['AC3Db']+[f'MATERIAL "{n}" rgb {r} {g} {b}  amb 1 1 1  emis 0 0 0  spec 0 0 0  shi 0  trans 0' for n,r,g,b in MAT]
def obj(name):
    L=OBJ[name]; V=[];ix={};F_=[]
    for p,u,mt in L:
        ids=[]
        for v in p:
            k=tuple(np.round(v,5))
            if k not in ix: ix[k]=len(V); V.append(k)
            ids.append(ix[k])
        F_.append((ids,u,mt))
    r=[];n_=0; tx=sorted({f[2] for f in F_ if f[1] is not None})+[None]
    for t in tx: # one object per picture, same name
        Q=[f for f in F_ if (f[1] is None if t is None else f[1] is not None and f[2]==t)]
        if not Q: continue
        n_+=1; r+=['OBJECT poly',f'name "{name}"']+([f'texture "{t}"'] if t else [])+['crease 40',f'numvert {len(V)}']+['%.5f %.5f %.5f'%(x,z,-y) for x,y,z in V]+[f'numsurf {len(Q)}']
        for ids,u,mt in Q: r+=['SURF 0x10',f'mat {mt if u is None else 0}',f'refs {len(ids)}']+['%d %.6f %.6f'%(i,*(u[k][:2] if u is not None else (0,0))) for k,i in enumerate(ids)]
        r+=['kids 0']
    return r,n_
TREE={}
for sd in 'RL': TREE['wing'+sd]=['WingLeg'+sd,'WingBogie'+sd,'BraceLow'+sd]; TREE['body'+sd]=['BodyLeg'+sd,'BodyBogie'+sd]; TREE['legdoor'+sd]=['LegDoor'+sd,'LegTongueDoor'+sd]
TREE['nose']=['NoseLeg','NoseBraceLow']; used={x for L in TREE.values() for x in L}; TREE['']=[k for k in OBJ if k not in used]
top=[];nt=0
for g,L in TREE.items():
    r=[];n=0
    for x in L: a,b=obj(x); r+=a; n+=b
    if g: top+=['OBJECT group',f'name "{g}"',f'kids {n}']+r; nt+=1
    else: top+=r; nt+=n
open(W4+f'/xml/{T}.ac','w').write('\n'.join(out+['OBJECT world',f'kids {nt}']+top)+'\n')
SP=[(v,q[2:]) for k,L in OBJ.items() for p,u,_ in L if u is not None for v,q in zip(p,u)]; np.savez_compressed(W4+f'/xml/{T}_normals.npz',p=A([q[0] for q in SP],'f4'),n=A([q[1] for q in SP],'f4'))
# ---- every moving door has to hang together
for n_ in OBJ:
    if 'Door' in n_:
        g_=loose([p for p,_,_ in OBJ[n_]]); assert not g_,(n_,'has loose pieces',g_)
if __name__=='__main__': print({k:sum(len(p)-2 for p,_,_ in v) for k,v in OBJ.items()}); print('all triangles',sum(len(p)-2 for v in OBJ.values() for p,_,_ in v))
