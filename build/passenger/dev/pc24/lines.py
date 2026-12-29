# lines.py: outlines of doors, windows, wells and lamps on the skin, read off the source, the maker's measures and photos. Used by prep.py, paint.py and lamps.py; not run by itself.
# On the body an outline is a list of (x back, y up). On the belly it is (x, z), on the wing (x, z).
import math,numpy as np
import shape as S, places as T
def rounded(x0,x1,y0,y1,r,n=5): # a box with round corners
    r=[r]*4 if np.isscalar(r) else r; c=[(x1-r[0],y1-r[0],0,r[0]),(x0+r[1],y1-r[1],90,r[1]),(x0+r[2],y0+r[2],180,r[2]),(x1-r[3],y0+r[3],270,r[3])]; return np.array([(cx+q*math.cos(math.radians(a+90*k/n)),cy+q*math.sin(math.radians(a+90*k/n))) for cx,cy,a,q in c for k in range(n+1)])
# Places from the maker's straight side picture: x = metres from the nose tip - 8.408, y = metres above or below the middle line of the source
L1=(-4.334,-3.739,-1.119,.227); C1=(.872,2.182,-1.145,.155); RUBBER=.036 # x from, to, y from, to: 1.35 x 0.60 m, and 1.31 x 1.30 m for the way into the hold; round the front door lies a strip of rubber, which stays on the door
DOOR=rounded(*L1,.10); CLOW=[(C1[0],-1.430),(1.115,-1.528),(1.24,-1.538),(2.00,-1.462),(C1[1],-1.440)] # the cargo door takes a piece of the wing's fairing with it: in front its joint goes down through the fairing's edge, then slants back to behind the wing, and runs along the crest of the fairing to the rear
def cargo(n=4): # outline of the cargo door, n: how round its corners are
    x0,x1,y0,y1=C1; return np.array(rounded_poly([(x0,y1),*CLOW,(x1,y1)],[.09,.045,.10,.12,.02,.05,.09],n))
def SEAL(at): a,b,c,d=L1; k=RUBBER*at; return rounded(a-k,b+k,c-k,d+k,.10+k) # the same corners further out
WIN=dict(L=[-3.032,-2.301,-1.571,-.768,-.108,.512],R=[-3.032,-2.301,-1.571,-.768,-.108,.512,1.165]); WY=(-.353,.060); WW=.306; WR=.105
BLIND=dict(L=[0,0,2,0,1,0],R=[0,2,0,0,1,0,0]) # how far each blind is down: 0 open, 1 half, 2 down
EXIT=(-.985,-.525,-.427,.172) # the fourth window sits in the emergency exit
# the fairing round the wing's foot lies on the body with an edge: it begins low under the front door, climbs to the foot of the cargo door and comes down behind it round the belly
FAIR=[(-3.72,-1.262),(-3.45,-1.185),(-3.10,-1.105),(-2.70,-1.040),(-2.08,-.957),(-1.30,-.905),(-.52,-.876),(.20,-.868),(.87,-.868),(1.55,-.870),(2.20,-.884),(2.42,-.903),(2.62,-.938),(2.80,-.988),(2.95,-1.040),(3.06,-1.084)]; FSTEP=.016 # how far it stands off the body
_FS=None
def fair_s(): # the same as (x, length along the skin), on to the middle of the belly
    global _FS
    if _FS is None: a=S.walk(FAIR,.16); a=[(x,float(T.s_of(x,S.at(x,y)))) for x,y in a]; x0=3.06; t0=float(S.at(x0,-1.084)); _FS=np.array(a+[(x0+.27*math.sin(k*math.pi/2),float(T.s_of(x0+.27*math.sin(k*math.pi/2),t0+(math.pi-t0)*k))) for k in(.14,.30,.48,.72,1.)])
    return _FS
def lift(x,s): # how far the fairing stands off the body there: most at its edge, nothing 45 cm further down
    x,s=np.broadcast_arrays(np.asarray(x,float),np.asarray(s,float)); E=fair_s(); P=np.stack([x,s],-1); reg=np.concatenate([E,[(3.33,-4.),(-3.72,-4.)]]); d=S.edge(P,E,False); q=np.clip(d/.45,0,1); a=FSTEP*np.clip((x+3.75)/.7,0,1); on=S.inside(P,reg)|(d<1e-5); return np.where(on,a*(1-q*q*(3-2*q)),0.)
def side_s(L,x_step=.05): # (x,y) on the side of the body -> (x, length along the skin)
    P=S.walk([tuple(p) for p in L],x_step,True); return np.stack([P[:,0],T.s_of(P[:,0],S.at(P[:,0],P[:,1]))],1)
def belly_t(x,z): # direction in which the underside of the body is z metres from the middle
    x,z=np.broadcast_arrays(np.asarray(x,float),np.abs(np.asarray(z,float))); lo=np.full(x.shape,math.radians(118)); hi=np.full(x.shape,math.pi)
    for _ in range(40): m=(lo+hi)/2; h=np.abs(S.skin(x,m)[0][...,2])>z; lo=np.where(h,m,lo); hi=np.where(h,hi,m)
    return (lo+hi)/2
def belly_s(P): P=np.asarray(P,float); return np.stack([P[:,0],T.s_of(P[:,0],belly_t(P[:,0],P[:,1]))],1)
# wells
NOSE=[(-7.985,0.),(-7.985,.105),(-7.965,.146),(-7.925,.172),(-7.80,.185),(-6.890,.124),(-6.750,.118),(-6.735,.203),(-6.505,.205),(-6.505,0.)] # half of it, left side. The small door behind the leg is wider at its hinge
MIDDOOR=-6.890; NOSEW=lambda x:float(np.interp(x,[p[0] for p in NOSE[1:-1]],[p[1] for p in NOSE[1:-1]])) # the two long doors reach up to here, the small one is behind it
WHEEL=(.16,.460,.338) # round place of the main wheels: x, z, radius
SLOT=(-.232,.212,1.640) # and the way of the leg out to under the wing: x from, to, z to
SLOTIN=.875; FOOT=.03 # it ends here, short of the round place, and is narrower there: the leg's door has a foot that is cut round the tyre
def round_well(n=26,r=None): x0,z0,r0=WHEEL; r=r or r0; return [(x0+r*math.cos(t),z0+r*math.sin(t)) for t in np.linspace(0,2*math.pi,n,endpoint=False)]
def rear(z): # the rear edge of the leg's door: straight along the leg, further in it sweeps back to a point over the wheel's cover and narrows to its foot (z out from the middle, when it is shut)
    a,b,_=SLOT; return np.interp(z,[SLOTIN,.93,1.00,1.05,1.10,1.15,1.18],[.050,.085,.150,.225,.318,.232,b])
def leg_well(zmax): a,b,_=SLOT; return [(a,zmax),(a,1.115),(a,1.06),(a,1.0),(a,.94),(a,SLOTIN)]+[(float(rear(z)),z) for z in(SLOTIN,.93,1.0,1.05,1.10,1.15,1.18)]+([(b,zmax)] if zmax>1.18 else [])
EYE=[(-3.722,.352),(-3.728,.385),(-3.640,.470),(-3.500,.545),(-3.380,.590),(-3.250,.624),(-3.130,.642),(-3.092,.634),(-3.080,.600),(-3.118,.530),(-3.170,.445),(-3.222,.383),(-3.262,.362),(-3.450,.342),(-3.640,.334)] # the glass over the landing lamps, as (x, distance from the middle): a point in front near the middle, a slanting rear edge. Its rear edge and height from the maker's side picture, how far it reaches under the belly from the front pictures
EYES=[(-3.288+.153*k,.375+.225*k) for k in(.02,.25,.49,.73,.97)] # the five lamps in it, side by side along the rear edge
VENT=[(2.735,-.676,.125,1),(2.735,-.676,.125,-1),(3.522,-.945,.115,-1)] # round grilles behind the wing: x, height, radius, side. Only the right side has the lower one
DOMES=((-4.58,-4.31,.085,.032,12),(-3.52,-3.39,.062,.022,9),(-3.11,-2.98,.062,.022,9),(-2.40,-2.28,.055,.020,9),(-.05,.07,.055,.020,9),(.98,1.10,.055,.020,9)) # flat covers on the roof: x from, to, half their width, height, how many sides
HANDLE=(1.497,1.587,-.866,-.566) # of the cargo door: x from, to, y from, to
GPU=(2.445,.55,.065,.048) # lid of the socket for ground power, left, under the rear end of the wing fairing: x, z, half length, half width
HATCH=((8.97,-.20),(8.99,.30),(9.15,.65)) # round hatched places under the belly: metres from the nose tip, to the left
# cockpit glass, as (x, direction) of the left side; taken from the source, which fits the photos
def glass():
    o=S.SRC['vitres']; V=np.array(o['V'],float); r=[]
    from collections import defaultdict
    par=list(range(len(V)))
    def f(i):
        while par[i]!=i: i=par[i]
        return i
    at={}; E={}; k=lambda i:tuple(V[i].round(3))
    for i in range(len(V)): par[f(i)]=f(at.setdefault(k(i),i))
    for a,m,q in o['S']:
        for p in q[1:]: par[f(p[0])]=f(q[0][0])
    G=defaultdict(list)
    for a,m,q in o['S']: G[f(q[0][0])].append([p[0] for p in q])
    for F in G.values():
        P=V[[i for q in F for i in q]]
        if P[:,0].max()>-4.9 or P[:,2].mean()<0: continue
        E={}
        for q in F:
            for i in range(len(q)): E[(k(q[i]),k(q[(i+1)%len(q)]))]=1
        n={a:b for a,b in E if (b,a) not in E and a!=b}; s=c=next(iter(n)); L=[]
        while True:
            L.append(c); c=n[c]
            if c==s: break
        L=np.array(L); r.append(np.stack([L[:,0],np.arctan2(L[:,2],L[:,1]-S.yc(L[:,0]))],1))
    return sorted(r,key=lambda L:L[:,0].min())
# The frame is one black band round the front with straight edges: level below, one arc above. Corners read off the maker's side and front pictures, in metres
def xat(y,t): # how far back the body is as high as y, in this direction
    lo,hi=-8.2,-4.4
    for _ in range(40):
        m=(lo+hi)/2; lo,hi=(m,hi) if float(S.skin(m,t)[0][1])<y else (lo,m)
    return (lo+hi)/2
def _up(x,y): # direction at which the skin is as high as y, near the top as well
    lo,hi=0.,math.radians(172)
    for _ in range(44):
        m=(lo+hi)/2; lo,hi=(m,hi) if float(S.skin(x,m)[0][1])>y else (lo,m)
    return (lo+hi)/2
def _side(P,n=8): return [(x,_up(x,y)) for a,b in zip(P,P[1:]) for x,y in [(a[0]+(b[0]-a[0])*k/n,a[1]+(b[1]-a[1])*k/n) for k in range(n)]]
def _low(y,z0,x1,n): # along the front at one height, from z metres beside the middle back to x1
    x0=xat(y,0.) if z0<=0 else None
    if z0>0: # find where the skin at this height is z0 from the middle
        t=.02
        for _ in range(60): x0=xat(y,t); t=.5*t+.5*math.atan2(z0,max(.02,y-float(S.yc(x0))))
        t0=t
    else: t0=0.
    t1=_up(x1,y); return [(xat(y,t0+(t1-t0)*k/n),t0+(t1-t0)*k/n) for k in range(n)]+[(x1,t1)]
FY0,FY1,PY0=-.250,.234,-.203 # the frame's lower edge, its top on the middle line, and the lower edge of the panes
def top_arc(x): return FY1-.110*np.clip((np.asarray(x,float)+5.765)/.831,0,1)**1.08 # its upper edge, seen from the side
def cockpit(n=9): # the frame and its two panes on one side, as (x, direction)
    xs=-5.765+.831*np.linspace(0,1,n+1)**1.5; up=[(xat(FY1,0.),0.) if i==0 else (float(x),_up(float(x),float(top_arc(x)))) for i,x in enumerate(xs)]
    frame=_low(FY0,0,-5.064,14)+_side([(-5.064,FY0),(-4.934,.124)],4)+up[::-1]
    post=.036; f1=_low(PY0,post,-6.07,8); a,b=(-6.07,PY0),(-5.612,.146); xb=[-5.612-(.835-.612)*k for k in np.linspace(0,1,6)]; hi=[(x,_up(x,.146+(.200-.146)*k)) for x,k in zip([-5.612-.223*k for k in np.linspace(.12,.86,4)],np.linspace(.12,.86,4))]
    # up along the middle post at its own distance from the middle
    x2=xat(.198,.06); end=[(xat(y,0)*0+x,math.atan2(post,y-float(S.yc(x)))) for y in(.198,.06,-.07) for x in[xat(y,.06)]]
    front=f1+_side([a,b],5)[1:]+[(b[0],_up(*b))]+hi+end
    sidep=rounded_poly([(-5.952,PY0),(-5.118,-.198),(-5.012,.082),(-5.532,.150)],[.012,.075,.055,.030]); rear=[(x,_up(x,y)) for x,y in sidep]
    return frame,front,rear
def rounded_poly(P,r,n=3): # corners cut round, each with its own radius
    P=np.array(P,float); o=[]
    for i in range(len(P)):
        p=P[i]; a=P[i-1]-p; b=P[(i+1)%len(P)]-p; a/=np.linalg.norm(a); b/=np.linalg.norm(b); q=math.acos(np.clip(a@b,-1,1))/2; d=min(r[i]/math.tan(q),.4*np.linalg.norm(P[i-1]-p)); A_,B_=p+a*d,p+b*d; o+=[tuple((1-t)**2*A_+2*t*(1-t)*p+t*t*B_) for t in np.linspace(0,1,n+1)]
    return o
# ---- how it stands: middle of the wheels (x, y, z), half their height and width, and how far the two of a pair are from their middle
NOSE_W=(-6.72,-2.115,0.); NR,NHW=.225,.095; MAIN_W=(.32,-2.168,1.483); MR,MHW,PAIR=.305,.098,.17
DOWN=math.atan2((MAIN_W[1]-MR)-(NOSE_W[1]-NR),MAIN_W[0]-NOSE_W[0]) # the body leans forward by this much (negative)
GROUND=MAIN_W[0]*math.sin(-DOWN)+(MAIN_W[1]-MR)*math.cos(DOWN) # height of the ground once the wheels are level
def y_at(s,up): x=s-8.408; return (up+GROUND-x*math.sin(-DOWN))/math.cos(DOWN) # height above the ground, s metres behind the nose tip -> y
# ---- what is cut out of the skin with an edge of its own, because it is looked at from close by. Each has a place in the picture with more pixels (BIT), or one even colour (CELL)
FUEL=(5.74,1.02,.41,.30); TOILET=(4.59,1.31,.29,.20); POWER=(9.535,1.15,.33,.20) # the last one on the right, just behind the wing. Middle: metres from the nose tip and above the ground; length and height
def panel(s,up,l,h,r=.025,n=2): x=s-8.408; q=float(T.s_of(x,S.at(x,y_at(s,up)))); return rounded(x-l/2,x+l/2,q-h/2,q+h/2,r,n)
def circle(x,y,r,n=16): q=float(T.s_of(x,S.at(x,y))); return np.array([(x+r*math.cos(t),q+r*math.sin(t)) for t in np.linspace(0,2*math.pi,n,endpoint=False)])
LOUVRE=(2.302,2.602,.195,.325) # x from, to, and how far right of the middle
def past(h): # the cockpit frame up to the middle line of the body and a little further: a straight end would leave a white sliver on the post, because that line is a curve in the picture
    x=np.linspace(h[-1][0],h[0][0],24); return np.concatenate([h,np.stack([x,T.s_of(x,0.)+.04],1)])
_RG={}
def regions(sd): # (name, outline as (x, length along the skin)); a later one lies on top of an earlier one
    if sd in _RG: return _RG[sd]
    R=[]; f,a,b=cockpit(); q=lambda g:np.array([(x,float(T.s_of(x,t))) for x,t in g]); R+=[('black',q(f)),('pane_f',q(a)),('pane_s',q(b))]
    if sd>0: R.append(('rubber',side_s(SEAL(1.),.14)))
    k='L' if sd>0 else 'R'
    for x,o in zip(WIN[k],BLIND[k]): R.append(('win%d'%o,side_s(rounded(x-WW/2,x+WW/2,*WY,WR,3),.5)))
    R+=[('grille' if e>0 else 'grille2',circle(x,y,r)) for x,y,r,e in VENT if e==sd]; R.append(('eye',belly_s(EYE))); R.append(('fuel',panel(*FUEL)))
    if sd<0: R.append(('power',panel(*POWER))); R.append(('toilet',panel(*TOILET))); a,b,c,d=LOUVRE; R.append(('louvre',belly_s(rounded(a,b,c,d,.02,2))))
    _RG[sd]=R; return R
def inbox(P,h): # place inside the box round an outline: 0 to 1 from the front, and from its top
    h=np.asarray(h); lo,hi=h.min(0),h.max(0); return (np.asarray(P)[...,0]-lo[0])/(hi[0]-lo[0]),(hi[1]-np.asarray(P)[...,1])/(hi[1]-lo[1])
