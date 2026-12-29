# usage: prep.py   -> xml/cl60.ac (the whole aircraft), xml/cl60.xml (its movements), xml/cl60_n.npz (exact directions of the skin), dev/cl60/shape.json (places that paint.py, lamps.py and into.py need)
# The Challenger 650, built from numbers read off photographs and the maker's manuals. From the free source models come: the widths of the nose (CRJ700) and the first proportions of engines and gear.
import sys,os,json,math,numpy as np
H=os.path.dirname(os.path.abspath(__file__))+'/'; sys.path.insert(0,H); from kit import *; import body as B, sheet as Q; from body import phi
D2=math.radians; HP=math.pi/2; UVM['chrome']=Q.metal; INFO={}
lin=lambda x,a,b:np.interp(x,a,b)
MATS=dict(white=(.95,.95,.945),glass=(.12,.14,.17),lining=(.77,.745,.70),rim=(.36,.365,.37),step=(.33,.34,.36),steel=(.72,.73,.75),tyre=(.082,.081,.080),leg=(.335,.365,.35),leglight=(.52,.55,.535),yellow=(.80,.66,.16),reflector=(.86,.73,.48),oleo=(.80,.81,.83),bay=(.30,.32,.30),dark=(.13,.13,.14),duct=(.36,.37,.39),frame=(.56,.57,.58),louvre=(.66,.665,.67),chrome=(.78,.80,.83),lens=(.34,.36,.37),lamp=(.93,.90,.80),lensdark=(.10,.10,.11),red=(.72,.10,.08),rubber=(.10,.10,.10),hose=(.17,.17,.17),probe=(.215,.20,.185),amber=(.80,.62,.25),pale=(.83,.835,.83),carpet=(.45,.43,.40),front=(.20,.215,.225),side=(.185,.158,.145),strip=(.80,.735,.55),blind=(.85,.85,.835),pane=(.15,.163,.18),panerim=(.64,.65,.66),cream=(.74,.715,.63),blade=(.135,.137,.145),seam=(.30,.31,.33),soot=(.115,.10,.09),burnt=(.33,.255,.195),lampglass=(.17,.175,.185),darkred=(.33,.07,.06),lit=(1.,.96,.86),inlay=(.27,.225,.145))
def arc(cx,cy,r,a0,a1,n): return [(cx+r*math.cos(a),cy+r*math.sin(a)) for a in np.radians(np.linspace(a0,a1,n))]
def rr(x0,x1,y0,y1,r,n=4,nx=1,ny=1): # rounded rectangle, from below left round
    r=r if isinstance(r,(tuple,list)) else (r,)*4; L=[]
    for (cx,cy,a),q in zip(((x0,y0,180),(x1,y0,270),(x1,y1,0),(x0,y1,90)),r): L+=arc(cx+(q if cx==x0 else -q),cy+(q if cy==y0 else -q),q,a,a+90,n)
    return L
def fine(L,step,closed=True): # more points on long edges
    o=[]; 
    for a,b in zip(L,L[1:]+(L[:1] if closed else [])):
        k=max(1,int(math.ceil(math.hypot((b[0]-a[0]),(b[1]-a[1]))/step))); o+=[(a[0]+(b[0]-a[0])*i/k,a[1]+(b[1]-a[1])*i/k) for i in range(k)]
    return o+([] if closed else [L[-1]])
xy=lambda L:[(round(x,4),float(phi(x,y))) for x,y in L] # height -> direction
def phz(x,z): # direction in which the underside has distance z from the middle
    g=np.radians(np.linspace(-90,-5,400)); Y,Z=B.S(float(x),g); i=int(np.argmax(np.where(Y<1.5,Z,0)))+1; return float(np.interp(z,Z[:i],g[:i])) # only the part below the widest place, or the line runs up the side
xz=lambda L:[(round(x,4),phz(x,z)) for x,z in L]
# ==== the body
ST=[.012,.045,.10,.18,.28,.40,.55,.74,.98,1.23,1.42,1.62,1.92,2.15,2.40,2.70,3.05,3.42,3.8,4.28,4.75,5.225,5.55,5.85,6.15,6.45,6.82,7.2,7.7,8.4,9.1,9.8,10.5,10.95,11.35,11.7,12.06,12.45,12.9,13.4,14.0,14.6,15.2,15.8,16.4,17.0,17.6,18.15,18.5,18.8,19.0,19.1,19.165,19.2]
NOSE=(.62,1.66,2.22); NZ=(.32,.16) # nose gear: from, between the front doors and the bay round the leg, to; half widths (n8)
FEW=set() # stations with points on the lower half only. None: a body with fewer rows than the windows' own net stands inside the round, the panes float before it and the painted windows show beside them
ND=lambda x:float(np.interp(x,[.62,1.42,1.66],[.31,.32,.164])) # the front doors get narrow towards the bay
WELL=(9.97,.48,.41); SLOT=(9.64,10.02) # main wheels when up: middle and radius of the round opening; the leg's opening in the wing
sf=lambda z:float(np.interp(z,[.905,.93,1.03],[9.55,9.555,9.64])); sr=lambda z:float(np.interp(z,[1.02,1.22],[10.09,10.02])) # its front and rear edge further in: the plate on the leg gets wider towards the wheel (a2, a4, pp, s6)
EDGE=[(9.55,.905),(9.72,.79),(9.80,.865),(9.88,.915),(9.97,.955),(10.09,.985)] # the lower end of that plate: slanted in front, then a hollow bow round the tyre
def wing_le(z): return np.where(z<3.9,6.965+.668*(z-1.366),8.6577+.5077*(z-3.9))
def wing_te(z): return np.where(z<3.85,10.985+.044*(z-1.44),11.091+.297*(z-3.85))
# on the ground the wing hangs: .012 lower at 3.9, .065 at 6.5, .095 at 7.9, .12 at the tip than in flight (the tip of the winglet stands 2.78 to 2.90 high on four photos, the tip lamp 1.48 to 1.62; the maker's drawing says .14)
def wing_yl(z): return np.interp(z,[.9,1.37,3.9,6.5,7.9,9.27],[1.285,1.285,1.273,1.404,1.473,1.545])
def wing_yt(z): return np.interp(z,[.9,1.44,3.85,6.5,7.9,9.27],[.925,.950,1.128,1.356,1.475,1.595])
def wing_tc(z): return np.interp(z,[.9,1.4,3.9,9.27],[.135,.135,.118,.100])
def foil(c,t,cam=.016): # thickness and camber line, both as parts of the chord
    c=np.asarray(c,float); return 5*t*(.2969*np.sqrt(c)-.1260*c-.3516*c**2+.2843*c**3-.1036*c**4), cam*4*c*(1-c)*(.55+.9*c)
# at the body the wing is no plain wing shape: its nose is very blunt and its upper side flat (pp, s6, a3 from the side, n8 from below); heights at 1.42 from the middle, by the way back along the wing. This fades out by the kink
_rc=[0,.004,.012,.016,.03,.045,.07,.10,.19,.31,.45,.60,.75,.88,1]; _ru=[1.245,1.355,1.405,1.413,1.44,1.45,1.457,1.46,1.462,1.45,1.412,1.338,1.226,1.10,.953]; _rl=[1.245,1.15,1.10,1.087,1.055,1.035,1.012,.992,.962,.947,.944,.947,.952,.953,.945]
def prof(c,z): # heights of the upper and the lower side above the straight line from the wing's front edge to its rear edge
    c=np.asarray(c,float); L=float(wing_te(z)-wing_le(z)); t,m=foil(c,float(wing_tc(z))); w=float(np.clip((z-1.5)/2.2,0,1)); w=w*w*(3-2*w); q=1.285-.3355*c; k=L/3.96; f=lambda T:np.interp(np.sqrt(c),np.sqrt(_rc),T)-q
    return (1-w)*f(_ru)*k+w*(m+t)*L,(1-w)*f(_rl)*k+w*(m-t)*L
def _wing(x,z,i): a,b=float(wing_le(z)),float(wing_te(z)); c=float(np.clip((x-a)/(b-a),0,1)); return float(wing_yl(z)+(wing_yt(z)-wing_yl(z))*c+prof(c,z)[i])
wing_low=lambda x,z:_wing(x,z,1)
wing_up=lambda x,z:_wing(x,z,0)
def belly(x,z): # the underside of the body at distance z from the middle
    g=np.radians(np.linspace(-90,0,400)); Y,Z=B.S(float(x),g); return float(np.interp(z,Z,Y)) if z<Z.max() else 9.
DOOR=(4.21,5.20,1.62,3.53); BAG=(11.38,12.11,1.62,2.45)
GL=dict(front=[(2.300,3.035),(2.605,3.050),(2.235,2.678),(1.655,2.648)],side=[(2.672,3.045),(3.350,3.052),(3.388,3.030),(3.396,2.700),(3.365,2.668),(2.290,2.668)]) # glass, height above ground, from above in front
FR=(3.462,2.606,3.468,3.112) # the rear corners of the metal frame round all windows: straight up
FL=B.FL
def pane(k): # edges of a pane on the skin; the front one keeps a post of .035 m from the middle
    L=fine(GL[k],.16); o=[]
    for x,y in L:
        p=float(phi(x,y)); o.append((round(x,4),p))
    if k=='front': # the inner edge follows the post in the middle of the windscreen, .038 m from the middle
        n=6; X=np.linspace(1.664,2.272,n); q=[(round(float(x),4),math.acos(.038/float(B.half(x)))) for x in X]; o=q+[a for a in o if a[0]>2.24 and a[1]<1.36] if 0 else q+[(round(x,4),float(phi(x,3.035+.015*(x-2.272)/.333))) for x in(2.38,2.49,2.605)]+[(round(x,4),float(phi(x,y))) for x,y in((2.5125,2.957),(2.42,2.864),(2.3275,2.771),(2.235,2.678),(2.10,2.671),(1.96,2.664),(1.83,2.657),(1.735,2.652))]
    return o
def WELLXZ(): # the edge of the wheel's opening in the body: round the wheel, along the slanted corner, up the front edge of the leg's opening; the last point is the rear edge again
    cx,cz,r=WELL; a0=math.degrees(math.acos((sr(.9)-.012-cx)/r)); x1=9.70; a1=180-math.degrees(math.asin(math.sqrt(r*r-(x1-cx)**2)/r)); ring=arc(cx,cz,r,a0,a1-360,17); up=[.93,1.03,1.16,1.32]
    return [(sr(z),z) for z in(1.32,1.22,1.10,1.02)]+ring+[(9.55,.905)]+[(sf(z),z) for z in up]+[(sr(1.32),1.32)]
def half_body(s):
    loops={}; opens=[]
    loops['pane1']=pane('front'); loops['pane2']=pane('side')
    if s>0: loops['L1']=xy(fine(rr(*DOOR,(.07,.07,.06,.06),3),.20)); loops['C1']=xy(fine(rr(*BAG,.14,3),.20))
    x0,x1,x2=NOSE; z0,z1=NZ
    mid=lambda a,b,n:[(x,-HP) for x in sorted({round(float(q),4) for q in np.linspace(a,b,n)}|{q for q in ST if a<q<b},reverse=True)] # along the middle of the belly the edge has all points of the skin, or a strip of skin stays between the doors
    d=[(round(x,4),phz(x,ND(x))) for x in(x0,.80,.98,1.16,1.30,1.42,1.54,x1)]+mid(x0,x1,7); loops['nd']=d
    h=[(round(x,4),phz(x,z1)) for x in np.linspace(x1,x2,4)]+mid(x1,x2,4); loops['nh']=h
    # the opening for wheel and leg
    well=WELLXZ(); f_=lambda x,z:(round(x,4),phz(x,z)); rim=[f_(x,z) for x,z in well]; e0,e1=sf(1.4),sr(1.4); well=rim[:-1]+[(e0,float(phi(e0,y))) for y in(1.0,1.08)]+[((e0+e1)/2,float(phi((e0+e1)/2,1.08)))]+[(e1,float(phi(e1,y))) for y in(1.08,1.0)]; loops['well']=well; INFO.setdefault('well',well)
    KX=[5.2,5.33,5.48,5.65,5.86,6.08,6.3,6.52,6.70]; KR=[10.94,11.05,11.2,11.38,11.6,11.85,12.08,12.3,12.5,12.7,12.9,13.1]; KE=[phz(B.XE,z) for z in(.2,.4,.6,.78,.9,1.0,1.1,1.19)]; kr=lambda L,d:[(x,B.crease(x)+d) for x in L] # the sharp lines where the fairing leaves the round body, in front of the wing and behind it
    fr=[]
    def root(x,up=1): # where the wing's upper side (or its underside) comes out of the body
        z=1.42
        for _ in range(12):
            y=_wing(x,z,0 if up>0 else 1); z=.5*z+.5*float(B.S(x,np.array([float(phi(x,y))]))[1][0])
        return (round(x,4),float(phi(x,y)))
    fr+=[[root(x,-1) for x in(7.05,7.10,7.18,7.30,7.45,7.65,7.90,8.20,8.55,8.90,9.22)]]
    fr+=[[root(x) for x in(7.03,7.07,7.12,7.20,7.30,7.42,7.60,7.80,8.02,8.26,8.54,8.82,9.12,9.42,9.72,10.02,10.27,10.52,10.76)],kr(KX,0),kr(KR,0),kr(KX[1:],-.045),kr(KX[2:],-.11),kr(KX[2:],-.19),kr(KX[2:],-.28),kr(KX[2:-1],-.38),kr(KX[2:-1],-.50),kr(KR[:-1],-.04),kr(KR[:-2],-.11),kr(KR[:-3],-.20),[(B.XE,-HP)]+[(B.XE,p) for p in KE]] # the last one: the crisp front edge of the flat underside
    yh=lambda x:float(np.interp(x,[6.86,7.03,7.2,8.0,8.5,9.0,9.5,10.0,10.5,10.8,10.9],[1.40,1.47,1.50,1.50,1.485,1.42,1.33,1.23,1.10,1.02,1.0])); XH=[6.86,7.0,7.17,7.42,7.8,8.35,9.0,9.6,10.1,10.55,10.88]; hollow=lambda x,k:(x,float(phi(x,yh(x)+k*(float(FL(x))+.14-yh(x))))) # the soft hollow above the wing gets a regular net of points
    fr+=[[hollow(x,k) for x in XH] for k in(.04,.24,.44,.64,.84,1.)]+[[hollow(x,k) for k in(.04,.24,.44,.64,.84,1.)] for x in XH]
    cons=[L+L[:1] for L in loops.values()]+fr; pts=[]
    def scale(x): return max(.03,float(B.half(x)))
    gx=np.linspace(0,B.LEN,600); gu=np.r_[0,np.cumsum(np.hypot(np.diff(gx),np.hypot(np.diff(B.half(gx)),np.diff((B.top(gx)-B.bot(gx))/2))))]; U=lambda x,p:(float(np.interp(x,gx,gu)),p*scale(x))
    sx=np.array(sorted({*ST,x0,x1,x2})); low=sorted({x for L in loops.values() for x,p in L if p<-HP+1e-6}); 
    E=np.array([(*U(*a),*U(*b)) for L in cons for a,b in zip(L,L[1:])])
    def near(p): q=np.array(U(*p)); a,b=E[:,:2],E[:,2:]; d=b-a; t=np.clip(((q-a)*d).sum(1)/np.maximum(1e-12,(d*d).sum(1)),0,1); return np.linalg.norm(a+d*t[:,None]-q,axis=1).min()
    for i,x in enumerate(sx):
        few=round(float(x),4) in FEW
        n=8 if x<.05 else 12 if x<.5 else 16 if x<18.6 else 10 if x<19.1 else 8; gap=.34*scale(x)*math.pi/n
        rows=np.linspace(-HP,HP,n+1)[1:-1]+(math.pi/n/2 if (i%2 and n==16 and 5.6<x<17) else 0)
        if 4.3<x<12.4: rows=np.r_[rows[rows<-.02],[.065,.235,.385,.55,.75,.955,1.165,1.38]] # along the cabin windows (two rows behind the glass, .235 and .385) the points stand in rows: so the skin is nowhere more than 5 mm inside the round on which the loose panes lie
        for p in rows:
            if p<HP-.05 and not(few and p>.12) and near((x,p))>max(.012,min(.07,gap)): pts.append((x,float(p)))
    pts+=[(x,p) for x in(2.55,2.88,3.23,3.60) for p in(1.22,1.40) if near((x,p))>.03] # a rounder outline above the cockpit
    edge=lambda q:[(x,q) for x in sorted({*(v for v in sx if q<0 or round(float(v),4) not in FEW),*((.028,.07,.14,.23,.34,.475,.635,.80,.965,1.14,1.325,1.52,1.77,2.03,2.27,2.55,2.88,3.23,3.60) if q>0 else (.028,.07,.14,.23,.34,.475)),*[a for L in loops.values() for a,p in L if abs(p-q)<1e-6]})]
    cons+=[edge(-HP),edge(HP),[(sx[0],float(p)) for p in np.linspace(-HP,HP,9)],[(sx[-1],float(p)) for p in np.linspace(-HP,HP,9)]]
    V,T=cdt(pts,cons,U); X=np.array(V); PP=B.P(X[:,0],X[:,1]); NN_=B.N(X[:,0],X[:,1])
    if s<0: PP[:,2]*=-1; NN_[:,2]*=-1
    LU={k:[U(*p) for p in L] for k,L in loops.items()}; XU=np.array([U(*v) for v in V]); skin=ob('fuselageskin','cl60.png',60); nose_=ob('noseskin','cl60.png',60); fair_=ob('fairskin','cl60.png',60); soft_=ob('fairtop','cl60.png',60); at_={k:i for i,k in enumerate(V)}; KN={}
    for x,p in fr[0]: i=at_[(round(float(x),6),round(float(p),6))]; NN_[i]=B.N(np.array([x]),np.array([phz(x,1.22)]))[0]*[1,1,s] # where the wing's underside comes out of the flat belly both look the same way; the round corner behind that line is inside the wing and must not lend its light
    for x,p in kr(KX,0)+kr(KR,0): KN[at_[(round(float(x),6),round(float(p),6))]]=[B.N(np.array([x]),np.array([p+d]))[0]*[1,1,s] for d in(.02,-.02)]
    for k_,p in enumerate([-HP]+KE): # the crisp edge under the wing's nose: the direction in front of it and behind it; it fades out where it meets the wing
        u,v=(B.N(np.array([B.XE+d]),np.array([p if k_ or d<0 else -HP+.04]))[0]*[1,1,s] for d in(-.02,.02)); f_=max(0,k_-6)/2*.5; KN[at_[(round(B.XE,6),round(-HP if k_==0 else p,6))]]=[unit((1-f_)*u+f_*v),unit((1-f_)*v+f_*u),'x']
    for i,(x,p) in enumerate(V): # the shoes in front of the wing: where they begin the skin still has the direction of the round body; further back the direction is a mean of the near surroundings, or the light shows every row of points
        if i not in KN and 10.55<x<11.3 and abs(p-B.crease(max(x,KR[0])))<.3: # the same where the line behind the wing begins
            c=B.crease(max(x,KR[0])); w_=[(dx,dp,math.exp(-(dx/.09)**2-(dp/.07)**2)) for dx in(-.10,-.05,0,.05,.10) for dp in(-.10,-.05,0,.05,.10) if x+dx<KR[0]-.02 or (p>c)==(p+dp>B.crease(max(x+dx,KR[0])))]; NN_[i]=unit(sum(B.N(np.array([x+dx]),np.array([p+dp]))[0]*k for dx,dp,k in w_))*[1,1,s]
        if i in KN or not 4.95<x<6.78: continue
        c=B.crease(max(x,KX[0]))-p
        if x<5.3: a_,h_=float(B.half(x)),float(B.top(x)-B.bot(x))/2; NN_[i]=unit([0,math.sin(p)/h_,math.cos(p)/a_*s])
        elif .02<c<.62: w_=[(dx,dp,math.exp(-(dx/.09)**2-(dp/.07)**2)) for dx in(-.10,-.05,0,.05,.10) for dp in(-.10,-.05,0,.05,.10) if B.crease(min(max(x+dx,KX[0]),6.79))-p-dp>.008 and x+dx<6.80]; NN_[i]=unit(sum(B.N(np.array([x+dx]),np.array([p+dp]))[0]*k for dx,dp,k in w_))*[1,1,s]
    for i,(x,p) in enumerate(V): # the middle of the flat underside is the lowest line of a shallow V: each side has its own direction
        if p<-HP+1e-6 and B.XE<x<B.XW: NN_[i]=B.N(np.array([x]),np.array([-HP+.04]))[0]*[1,1,s]
    for x,w in((KX[0],1),(KX[1],.5),(KX[2],.3),(KX[3],.15),(KX[-1],.7),(KR[0],1),(KR[1],.35),(KR[-2],.4),(KR[-1],1)): u=KN[at_[(round(x,6),round(float(B.crease(x)),6))]]; u[1]=unit((1-w)*u[1]+w*u[0]) # both ends of a line fade into the body
    # on such a line the skin has two directions: that of the body and that of the fairing
    ow=dict(pane1=ob('screenF','',60),pane2=ob('screenS','',60),nd=ob('geardoorF'+'LR'[s<0],'cl60.png',40),L1=ob('doorL1','cl60.png',40),C1=ob('doorC1','cl60.png',40))
    for t in T:
        c=XU[list(t)].mean(0); k=next((k for k,L in LU.items() if inpoly(*c,L)),None)
        if k in('nh','well'): continue
        g=X[list(t)].mean(0); kc=B.crease(min(max(g[0],KX[0]),KR[-1])) if any(i in KN for i in t) else 0; o=ow.get(k,(fair_ if (5.15<g[0]<6.95 or 10.92<g[0]<13.12) and -.60<g[1]-B.crease(min(max(g[0],KX[0]),KR[-1]))<.03 or 6.6<g[0]<7.02 and g[1]<phz(B.XE,1.18) else soft_ if XH[0]<g[0]<XH[-1] and hollow(g[0],.0)[1]<g[1]<hollow(g[0],1.)[1] else skin) if g[0]>3.62 else nose_); p=[PP[i] for i in t]; n=[KN[i][int(g[0]>B.XE) if len(KN[i])>2 else 0 if g[1]>kc else 1] if i in KN else NN_[i] for i in t]; u=[Q.body(s,*V[i]) for i in t]
        if np.cross(p[1]-p[0],p[2]-p[0])@sum(n)<0: p,n,u=p[::-1],n[::-1],u[::-1]
        o.tri(p,u,{'pane1':'front','pane2':'side'}.get(k,'white'),n if o.tex else None)
    for x,e in((sx[0],0),(sx[-1],B.LEN)): # both ends come together in one point
        g=np.linspace(-HP,HP,9); R_=B.P(np.full(9,x),g); nr=B.N(np.full(9,x),g); tip=np.array([e,(B.top(e)+B.bot(e))/2,0]); R_[:,2]*=s; nr[:,2]*=s; nt=np.array([-1. if e==0 else 1.,0,0])
        for i in range(8):
            p,n,u=[tip,R_[i],R_[i+1]],[nt,nr[i],nr[i+1]],[Q.body(s,e,0),Q.body(s,x,g[i]),Q.body(s,x,g[i+1])]
            if np.cross(p[1]-p[0],p[2]-p[0])@nt<0: p,n,u=p[::-1],n[::-1],u[::-1]
            (nose_ if e==0 else skin).tri(p,u,'white',n)
    return loops
LOOP={s:half_body(s) for s in(1,-1)}
INFO['loops']={k:[(round(a,4),round(b,5)) for a,b in L] for k,L in LOOP[1].items()}
def inner(name,src,off,mat): # the inside of a door: the same sheet a little further in, and the edge all round
    o=ob(name,'',40); S_=OUT[src]; n={}; F=[[S_.V[q[0]] for q in f[2]] for f in S_.F]
    for f in F:
        a=np.array(f); m=np.cross(a[1]-a[0],a[2]-a[0])
        for p in f: n[p]=n.get(p,0)+m
    ins={p:np.array(p)-unit(v)*off for p,v in n.items()}; E={}
    for f in F:
        o.tri([ins[f[2]],ins[f[1]],ins[f[0]]],None,mat)
        for a,b in zip(f,f[1:]+f[:1]):
            if (b,a) in E: E.pop((b,a))
            else: E[(a,b)]=1
    c=np.mean([p for f in F for p in f],0)
    for a,b in E: o.quad([a,b,ins[b],ins[a]],'rim',(np.array(a)+b)/2-c)
    return ins
inner('doorL1in','doorL1',.075,'lining'); inner('doorC1in','doorC1',.06,'lining')
exec(open(H+'close.py').read())
# ==== wings
CH=[0,.004,.016,.045,.10,.19,.31,.45,.60,.75,.88,1.]
ZS=[1.10,1.36,1.46,1.72,1.84,2.3,2.9,3.875,3.965,4.5,5.0,6.5,7.9,9.27] # 4.5 and 5.0 change nothing of the shape: they give the outer spoiler points enough to be cut out (kept close up by cfg.py)
NOTCH=(10.645,10.495); IN=7 # the open gap between inner and outer flap, .09 wide: where it begins above and below; its row in ZS
FU=lambda z:float(np.interp(z,[1.47,3.88],[10.40,10.50]) if z<3.92 else np.interp(z,[3.96,7.55],[10.50,11.93])) # where the wing's underside ends in front of the flaps, the same as in into.py
def section(z,ch=CH): # upper from the back to the nose, lower back again
    a,b=float(wing_le(z)),float(wing_te(z)); y0,y1=float(wing_yl(z)),float(wing_yt(z)); cu=np.array(ch,float); cl=cu.copy()
    if z<1.75: cu[8:10]=cl[8:10]=[(q-a)/(b-a) for q in SLOT] # the leg's opening has straight sides
    if abs(z-3.92)<.05: cu[10],cl[9]=[(q-a)/(b-a) for q in NOTCH]
    f=lambda c,i,t:np.stack([a+c*(b-a),y0+(y1-y0)*c+prof(c,z)[i]+t*c,np.full_like(c,z)],1); up,lo=f(cu,0,.003),f(cl,1,-.003); return np.r_[up[::-1],lo[1:]]
# the wing's end: its front edge bends back in a bow, and from the sharp corner at 12.10 on the front edge of the winglet is straight. Front edge, rear edge, how far it leans
TIP=[((11.46,1.556,9.38),(12.735,1.606,9.37),6),((11.55,1.562,9.47),(12.765,1.608,9.455),20),((11.70,1.568,9.545),(12.795,1.611,9.525),42),((11.93,1.575,9.595),(12.825,1.616,9.565),60),((12.10,1.590,9.612),(12.848,1.625,9.585),72),((12.19,1.715,9.630),(12.888,1.715,9.601),81),((12.97,2.800,9.786),(13.256,2.800,9.786),81),((13.0,2.846,9.793),(13.268,2.846,9.793),81)]
TC=[.092,.092,.090,.088,.085,.082,.080,.05]
def tipsec(a,b,tilt,tc,c=None): # c: other places than CH, below the front edge negative
    a,b=np.array(a),np.array(b); d=np.array([0,math.cos(D2(tilt)),-math.sin(D2(tilt))]); L=np.linalg.norm(b-a)
    if c is not None: c=np.asarray(c,float); t,m=foil(abs(c),tc,.008); return a+(b-a)*abs(c)[:,None]+d*((m+np.sign(c)*t)*L)[:,None]
    c=np.array(CH); t,m=foil(c,tc,.008); ce=a+(b-a)*c[:,None]; up=ce+d*((m+t)*L)[:,None]; lo=ce+d*((m-t)*L)[:,None]; return np.r_[up[::-1],lo[1:]]
def tipglass(s): # the glass over the lamps in the bow of the wing's end: a dark oval .44 long and .115 high. It is cut out of the triangles of the skin itself and lies .005 above them, so nothing comes through
    o=ob('lamps','',40); m=np.array([1,1,s]); R=[tipsec(a,b,t,q) for (a,b,t),q in zip(TIP[:5],TC)]; j0=len(CH)-1; L=[]; NV=[]
    for g in R: h=np.r_[0,np.cumsum(np.linalg.norm(np.diff(g,axis=0)[:,1:],axis=1))]; L.append(np.stack([g[:,0],h[j0]-h],1)) # how far back, and how far above or below the front edge, measured along the skin
    G=np.array(R); q=np.zeros_like(G); du=np.gradient(G,axis=0); dv=np.gradient(G,axis=1); q=unit(np.cross(du,dv)); mid=G.mean(1,keepdims=True); q=np.where(((q*(G-mid)).sum(-1,keepdims=True))<0,-q,q)
    ov=[(11.685+.225*math.cos(t),.0575*math.copysign(abs(math.sin(t))**.8,math.sin(t))) for t in np.linspace(0,2*math.pi,25)[:-1]]
    def clip(P): # P: corners with (x,h) in front; what of it lies inside the oval
        for (ax,ay),(bx,by) in zip(ov,ov[1:]+ov[:1]):
            f=lambda v:(bx-ax)*(v[1]-ay)-(by-ay)*(v[0]-ax); N=[]
            for u,v in zip(P,P[1:]+P[:1]):
                fu,fv=f(u),f(v)
                if fu>=0: N.append(u)
                if (fu>0)!=(fv>0) and abs(fu-fv)>1e-15: N.append(u+(v-u)*(fu/(fu-fv)))
            P=N
            if len(P)<3: return []
        return [p for k,p in enumerate(P) if np.linalg.norm(p[:2]-P[k-1][:2])>1e-4]
    for i in range(4):
        for j in range(j0-7,j0+7):
            c=[(i,j),(i,j+1),(i+1,j+1),(i+1,j)]; A=[G[k] for k in c]; d=np.linalg.norm(A[0]-A[2])<=np.linalg.norm(A[1]-A[3])
            for k in((0,1,2),(0,2,3)) if d else((0,1,3),(1,2,3)): # cut along the same diagonal as grid() does
                P=clip([np.r_[L[c[e][0]][c[e][1]],G[c[e]],q[c[e]]] for e in k]); W=[(p[2:5]+unit(p[5:8])*.005)*m for p in P]
                for e in range(1,len(W)-1):
                    t=[W[0],W[e],W[e+1]]; n=np.cross(t[1]-t[0],t[2]-t[0])
                    if np.linalg.norm(n)>1e-9: o.tri(t if n@(P[0][5:8]*m)>0 else t[::-1],None,'lensdark')
    X=[g[j0,0] for g in R]
    for x,r in((11.61,.024),(11.765,.024)): # two small lamps inside
        p,n=(np.array([np.interp(x,X,T[:,j0,k]) for k in range(3)]) for T in(G,q)); n=unit(n); p=p+n*.012; INFO.setdefault('tiplamps',[]).append(p.tolist()) if s>0 else 0; disc(o,p*m,r,n*m,'pale',8); disc(o,(p+n*.003)*m,r*.5,n*m,'lamp',6)
def wing(s):
    w=ob('wings','cl60w.png',40); wl=ob('winglets','cl60w.png',40); tp=ob('wingtips','cl60w.png',40); M=ob('wingmetal','cl60m.png',40); G_=ob('lamps','',40); m=np.array([1,1,s]); R1=[section(z) for z in ZS]; R2=[tipsec(a,b,t,q) for (a,b,t),q in zip(TIP,TC)]; G=np.array(R1+R2)*m; nr=len(ZS); nc=len(CH); L0=nc-1; ns=nr+4
    ins=np.array([[g[:,0].mean(),(g[L0,1]+g[0,1])/2,g[:,2].mean()] for g in G])
    def uvw(p,n): return Q.wing(s,n[1]>0,p[0],abs(p[2]))
    def uvl(p,n): return Q.winglet(s,n[2]*s<0,p[0],p[1])
    def mats(i,j):
        k=j-L0+.5 # strips below the nose of the wing are positive
        if k in(.5,1.5) and i in(2,3): return (G_,'inlay') # the landing lamps' window at the root, in the metal nose of the wing
        if abs(k)<3 and i>=2 and not nr-1<=i<ns: return (M,'chrome')
        return ((tp if i>=nr-1 else w) if i<ns else wl,'white') # the end of the wing stays as it is made: the glass lies on it
    def skip(i,j): return (i<3 and G[i+1][0][2]*s<=1.7201 and nc-1+8<=j<nc-1+9) or (i==IN and (j==0 or j>=nc-1+9))
    grid(w,G[:ns+1],uvw,mats=lambda i,j:mats(i,j),inside=ins[:ns+1],skip=skip,breaks=(IN,IN+1))
    grid(wl,G[ns:],uvl,mats=lambda i,j:mats(i+ns,j),inside=ins[ns:])
    e=G[-1]; 
    for j in range(nc-1): wl.quad([e[j],e[j+1],e[2*nc-3-j],e[2*nc-2-j]] if j<nc-2 else [e[j],e[j+1],e[j+1],e[j+2]],'white',(0,1,0),U=[uvl(q,(0,1,-s)) for q in([e[j],e[j+1],e[2*nc-3-j],e[2*nc-2-j]] if j<nc-2 else [e[j],e[j+1],e[j+1],e[j+2]])])
    te=[(G[i][0],G[i][-1]) for i in range(len(G))]
    for i,((a,b),(c,d)) in enumerate(zip(te,te[1:])): 
        if i!=IN: (w if i<ns else wl).quad([a,b,d,c],'white',(1,0,0),U=[(uvw if i<ns else uvl)(q,(0,1,-s)) for q in(a,b,d,c)])
    A,B_=G[IN],G[IN+1] # the walls of the gap between the flaps: the ends of both flaps and the wing's rear wall
    for g,d in((A,1),(B_,-1)): p=[g[1],g[0],g[2*nc-2],g[2*nc-3],g[2*nc-4]]; [G_.quad([p[0],p[k],p[k+1],p[k+1]],'frame',(0,0,d*s)) for k in(1,2,3)]
    G_.quad([A[1],B_[1],B_[2*nc-4],A[2*nc-4]],'dark',(1,0,0))
    wl=ob('tooth','cl60w.png',40)
    # the foot of the winglet runs out to the rear in a hollow curve and ends in a pointed tooth
    xl=lambda y:12.90+.339*(y-1.75); yy=np.linspace(1.83,1.632,11); co=[(xl(y)+.117*((1.83-y)/.198)**2.4-.018*max(0,1-5*(1.83-y)/.198),y) for y in yy]; zc=lambda y:9.585+.178*(y-1.625); n_=np.array([0,.17,1.])
    for d in(1,-1):
        f=lambda x,y,k=1.:np.array([x,y,zc(y)+d*.006*k])*m
        for (x0,y0),(x1,y1) in zip(co,co[1:]): q=[f(min(xl(y0),xl(1.62))-.035,y0,2.2),f(x0,y0),f(x1,y1),f(min(xl(y1),xl(1.62))-.035,y1,2.2)]; wl.quad(q,'white',(0,-d*.17,d*s),U=[uvl(p,(0,0,d*s)) for p in q])
    e=[np.array([x,1.632,zc(1.632)+d*t])*m for x,d,t in((co[-1][0],1,.006),(co[-1][0],-1,.006),(xl(1.62)-.035,-1,.0132),(xl(1.62)-.035,1,.0132))] # closed below, flush with both sides; wl.quad(e,'white',(0,-1,0),U=[uvl(p,(0,0,s)) for p in e])
    for a,b in zip(co,co[1:]): q=[np.array([x,y,zc(y)+d*.006])*m for (x,y),d in((a,1),(a,-1),(b,-1),(b,1))]; wl.quad(q,'white',(1,.3,0),U=[uvl(p,(0,0,s)) for p in q])
    tipglass(s)
    for z in(1.585,1.745): # two large round lamps close together in the window at the root
        q=section(z); a,b=q[nc-1],q[nc-1+2]; c=(a+b)/2*m; t=unit(b-a); n_=unit(np.cross(t,[.5,0,1.]))*m; n_=n_ if n_[0]<0 else -n_; INFO.setdefault('rootlamps',[]).append(c.tolist()) if s>0 else 0; disc(G_,c+n_*.030,.034,n_,'lit',8); disc(G_,c+n_*.027,.068,n_,'reflector',12)
    # ---- covers of the flaps' arms, read off b4 (flaps in) and n8 and pp (flaps out). In front, fixed to the wing, a deep wedge with a steep dark rear end; behind a gap with the dark arm in it a short plate that turns with the flap (wings/cut.ts finds it: a piece of its own behind the cut)
    f=ob('flapfairings','cl60w.png',30)
    for z,x0,xl_,d in((2.12,9.63,10.65,.34),(3.42,9.83,10.69,.34),(4.70,10.06,10.98,.30),(5.78,10.50,11.36,.27),(6.90,10.95,11.76,.26)):
        J=FU(z); sl=0 if z<3.9 else .398; T_=float(wing_te(z)); xe=T_+.005; yl=lambda x:wing_low(min(x,T_-.01),z); yt=float(wing_yt(z)); ylow=yt-d; yb=lambda x:yl(x0)+(ylow-yl(x0))*(x-x0)/(xl_-x0); fu=lambda q,x0=x0:Q.wing(s,False,x0+.5*(q[0]-x0),abs(q[2]))
        def ring(x,wt,wb,b,up=.02,lean=0): t=yl(x)+up; h=min(.03,(t-b)*.4); return np.array([(x+sl*dz+lean*(1 if k in(0,4) else .3 if k in(1,3) else 0),y,z+dz) for k,(y,dz) in enumerate(((t,wt),(b+h,wb),(b,0),(b+h,-wb),(t,-wt)))])*m
        A=[ring(x0,.004,.004,yl(x0)-.004),ring(x0+.38*(J-x0),.047,.034,yb(x0+.38*(J-x0))),ring(J+.003,.058,.040,yb(J+.003),lean=.010)]
        K=[ring(J+.027,.0565,.038,yb(J+.027),lean=.010),ring(max(xl_,J+.10),.052,.030,ylow),ring(xe,.018,.012,yt-.055,.004)]
        for r_ in(A,K): r_=np.array(r_); grid(f,r_,lambda p,n:fu(p),'white',inside=r_.mean(1))
        for r_,d_,mt in((A[-1],1,'step'),(K[0],-1,'step'),(K[-1],1,'white')): [(G_ if mt=='step' else f).tri(t if np.cross(t[1]-t[0],t[2]-t[0])[0]*d_>0 else [t[0],t[2],t[1]],None if mt=='step' else [fu(q) for q in t],mt) for t in([r_[0],r_[k],r_[k+1]] for k in(1,2,3))]
        back=.185 if z<5 else .085; [G_.quad([np.array([J+.015+(a*.085 if a<0 else back),yl(J)-.17+b*.028,z*s+c*.012]) for a,b in((-1,-1),(1,-1),(1,1),(-1,1))],'dark',(0,0,c)) for c in(1,-1)]; G_.quad([np.array([J+.015+(a*.085 if a<0 else back),yl(J)-.198,z*s+c*.012]) for a,c in((-1,-1),(1,-1),(1,1),(-1,1))],'dark',(0,-1,0)); INFO.setdefault('fairings',[]).append([z,x0,J,xe]) if s>0 else 0
for s in(1,-1): wing(s)
# ==== tail
def fin_():
    yy=[2.70,2.95,3.72,5.45,5.72,5.83,5.92,6.02,6.10,6.18,6.26,6.33,6.385,6.422,6.443,6.45]
    le=lambda y:float(np.interp(y,[2.7,3.71,5.83,5.835,5.92,6.02,6.10,6.18,6.26,6.33,6.385,6.422,6.443,6.45],[14.39,15.37,17.423,17.424,17.503,17.592,17.668,17.750,17.846,17.955,18.075,18.190,18.300,18.385]))
    te=lambda y:float(np.interp(y,[2.70,2.95,5.55,5.83,5.92,5.98,6.02,6.05,6.10,6.18,6.26,6.33,6.385,6.422,6.443,6.45],[18.053,18.21,19.84,20.03,20.03,19.98,19.80,19.60,19.32,19.115,18.965,18.830,18.715,18.615,18.515,18.425]))
    th=lambda y:float(np.interp(y,[2.7,3.7,5.45,5.83,6.02,6.10,6.18,6.26,6.33,6.385,6.422,6.443,6.45],[.190,.170,.145,.152,.156,.154,.146,.131,.109,.082,.055,.028,.004])) # half thickness
    c=[0,.004,.018,.05,.12,.24,.40,.60,.80,1.]; hi={}
    def row(y):
        a,b=le(y),te(y); q=np.array(c); t,_=foil(q,1.); t=t/.5*1.0; t[-1]=.02; 
        w=np.clip((y-5.80)/.3,0,1); e=np.sqrt(np.clip(1-(2*q-1)**2,0,1)); t=t*(1-w)+(.55*t+.45*e)*w # the cap is rounder than a wing
        return np.array([(a+(b-a)*k,y,th(y)*v) for k,v in zip(q,t)])
    f=ob('fin','cl60.png',40); M=ob('finmetal','cl60m.png',40)
    G=np.array([row(y) for y in yy]); w_=G[5,1:4,0]-G[5,0,0]; G[5,1:4,0]=G[5,0,0]+w_*.54; G[5,1:4,1]-=w_*.50 # the metal of the front edge ends square to that edge
    R_=np.concatenate([G[:,::-1],(G*[1,1,-1])[:,1:]],1); n=len(c); ins=np.array([[r[:,0].mean(),r[0,1],0] for r in G])
    grid(f,R_,lambda p,q:Q.fin(1 if q[2]>=0 else -1,p[0],p[1]),inside=ins,mats=lambda i,j:(M,'chrome') if 2<=i<5 and abs(j-(n-1)+.5)<3 else (f,'white'))
    for a,b in zip(G,G[1:]): p,q=a[-1],b[-1]; f.quad([p,p*[1,1,-1],q*[1,1,-1],q],'white',(1,0,0),U=[Q.fin(1,p[0]-.01,p[1])]*2+[Q.fin(1,q[0]-.01,q[1])]*2)
    global FINZ; FINZ=lambda x,y:th(y)*float(np.interp((x-le(y))/(te(y)-le(y)),c,[v[2]/th(y) for v in row(y)])) # half the fin's thickness at a place
    INFO['fin']=dict(y=yy,le=[le(y) for y in yy],te=[te(y) for y in yy],half=[th(y) for y in yy])
    # the ridge in front of the fin, with the air intake
    d=ob('dorsal','cl60.png',35); xs=[14.17,14.178,14.198,14.24,14.7,15.10,15.16,15.21,15.255,15.295,15.33,15.362,15.392,15.45,15.6,15.95,16.6]; yt=[3.566,3.590,3.608,3.621,3.622,3.622,3.626,3.634,3.645,3.660,3.680,3.704,3.732,3.74,3.70,3.55,3.2]; hw=[.122,.133,.139,.142,.142,.140,.138,.135,.131,.126,.120,.113,.105,.105,.118,.135,.15]; an=np.radians([0,20,42,66,90,114,138,160,180]); rows=[]
    for x,y,w in zip(xs,yt,hw): yb=float(B.top(x))-(.06 if x>14.25 else .0); hh=y-yb; rr_=min(.085,hh*.5); sl=lambda v,x=x:x+.045*max(0,1-(x-14.17)/.10)*(y-v)/hh; rows.append([(sl(yb),yb,w*.86)]+[(sl(v),v,h) for v,h in [(y-rr_+rr_*math.sin(a),w*(math.copysign(abs(math.cos(a))**.6,math.cos(a)))) for a in an]]+[(sl(yb),yb,-w*.86)]) # a flat oval, nearly upright: its lower lip lies a little further back (pp)
    rows=np.array(rows); grid(d,rows,lambda p,q:Q.fin(1 if p[2]>=0 else -1,p[0],p[1]),inside=np.array([[x,float(B.top(x))-.05,0] for x in xs]))
    r=rows[0]; c0=r.mean(0); q=c0+(r-c0)*[1,.42,.46]-[.004,0,0]; dk=ob('intakehole','',30); m_=c0+[.17,0,0] # the front is closed and round; in its middle a small black mouth, .10 wide and .07 high (a1, a3)
    for i in range(len(r)): j=(i+1)%len(r); d.quad([r[i],r[j],q[j],q[i]],'white',(-1,0,0),U=[Q.fin(1,14.2,3.5)]*4); b=[p*[0,1,1]+[p[0]+.15,0,0] for p in(q[i],q[j])]; dk.quad([q[i],q[j],b[1],b[0]],'dark',c0-(q[i]+q[j])/2); dk.tri([b[0],b[1],m_] if np.cross(b[1]-b[0],m_-b[0])[0]<0 else [b[1],b[0],m_],None,'dark')
fin_()
def tail(s):
    h=ob('tailplane','cl60w.png',40); M=ob('tailmetal','cl60m.png',40); m=np.array([1,1,s]); Z=[.05,1.2,2.42,2.90]; L=[((17.88+.662*(z-.05)+.0,5.752+.057*(z-.05),z),(19.80+.306*(z-.05),5.842+.040*(z-.05),z)) for z in Z]; c=np.array([0,.004,.018,.05,.13,.27,.45,.68,1.]); L+=[((19.93,5.921,3.02),(20.83,5.965,3.01)),((20.20,5.934,3.092),(20.85,5.966,3.082)),((20.52,5.946,3.10),(20.852,5.966,3.10))]
    def sec(a,b,tc): a,b=np.array(a),np.array(b); t,_=foil(c,tc); w=np.linalg.norm(b-a); ce=a+(b-a)*c[:,None]; u=ce+[0,1,0]*(t*w+.003*c)[:,None]; l=ce-[0,1,0]*(t*w+.003*c)[:,None]; return np.r_[u[::-1],l[1:]]
    G=np.array([sec(a,b,.098 if i<4 else .085 if i<6 else .03) for i,(a,b) in enumerate(L)])*m; n=len(c); uv=lambda p,q:Q.tail(s,q[1]>0,p[0],abs(p[2]))
    grid(h,G,uv,inside=G.mean(1),mats=lambda i,j:(M,'chrome') if abs(j-(n-1)+.5)<3 and i<2 else (h,'white'))
    for a,b in zip(G,G[1:]): h.quad([a[0],a[-1],b[-1],b[0]],'white',(1,0,0),U=[uv(q,(0,1,0)) for q in(a[0],a[-1],b[-1],b[0])])
    e=G[-1]; [h.quad([e[j],e[j+1],e[2*n-3-j],e[2*n-2-j]],'white',(0,0,s),U=[uv(q,(0,1,0)) for q in(e[j],e[j+1],e[2*n-3-j],e[2*n-2-j])]) for j in range(n-2)]
    INFO['tail']=dict(le=[q[0] for q in L],te=[q[1] for q in L])
    # the cover round the tailplane's root: it grows softly out of the fin, below and above the tailplane, and its back end hangs over the rudder
    b=ob('tailbulge','cl60.png',42); rows=[]
    for x,yb,w,yt in((17.88,5.76,.0,5.90),(17.95,5.665,.008,5.95),(18.04,5.535,.018,5.99),(18.18,5.405,.034,6.02),(18.36,5.362,.052,6.04),(18.55,5.360,.065,6.05),(18.79,5.408,.080,6.05),(18.97,5.470,.092,6.045),(19.3,5.550,.112,6.03),(19.6,5.612,.122,6.01),(19.85,5.670,.112,5.985),(20.03,5.728,.086,5.945),(20.14,5.762,.060,5.905)):
        fz=lambda y,x=x:FINZ(x,y) if x<19.95 else .02; m_=5.79 if x<20.1 else 5.83; q=[(yb,fz(yb)-.012),(yb+min(.03,(m_-yb)*.3),fz(yb)+w*.10+(.004 if x>18 else 0)),(yb+(m_-yb)*.36,fz(5.6)+w*.24),(yb+(m_-yb)*.68,fz(5.7)+w*.50),(m_-(m_-yb)*.05,fz(5.8)+w),(m_+(yt-m_)*.35,fz(5.85)+w*.62),(m_+(yt-m_)*.68,fz(5.92)+w*.26),(yt-.02,fz(min(yt,5.97))+w*.10),(yt,fz(min(yt,5.97))-.012)]
        rows.append([(x+(.62*(y-yb) if x>20.1 else 0),y,z) for y,z in q]) # the rear end is cut off flat and slanting
    rows=np.array(rows)*m; grid(b,rows,lambda p,q:Q.fin(s,p[0],p[1]),inside=np.array([[r[0][0],5.79,0] for r in rows]))
    e=rows[-1]; f_=[e[0]*[1,1,0],*e,e[-1]*[1,1,0]]; c_=(f_[0]+f_[-1])/2
    for k in range(1,len(f_)-2): b.tri([f_[0],f_[k],f_[k+1]] if np.cross(f_[k]-f_[0],f_[k+1]-f_[0])[0]>0 else [f_[0],f_[k+1],f_[k]],[Q.fin(s,20.2,5.80)]*3)
    b.tri([f_[0],f_[-2],f_[-1]] if np.cross(f_[-2]-f_[0],f_[-1]-f_[0])[0]>0 else [f_[0],f_[-1],f_[-2]],[Q.fin(s,20.2,5.80)]*3)
    for i in(10,11): b.quad([rows[i][0],rows[i+1][0],rows[i+1][0]*[1,1,0],rows[i][0]*[1,1,0]],'white',(0,-1,0),U=[Q.fin(s,20.1,5.72)]*4); b.quad([rows[i][-1],rows[i+1][-1],rows[i+1][-1]*[1,1,0],rows[i][-1]*[1,1,0]],'white',(0,1,0),U=[Q.fin(s,20.1,5.9)]*4)
    # the small louvre under it stands out of the fin at its rear edge
    L=[(17.85,5.062),(18.10,5.056),(18.225,4.970),(17.975,4.970)]; o_=[.012,.026,.026,.012]; g=[np.array([x,y,FINZ(x,y)-.004])*m for x,y in L]; t_=[np.array([x,y,FINZ(x,y)+d])*m for (x,y),d in zip(L,o_)]; lv=ob('louvre','',30); c=sum(t_)/4; lv.quad(t_,'louvre',(0,0,s))
    for k in range(4): j=(k+1)%4; lv.quad([g[k],g[j],t_[j],t_[k]],'dark',((t_[k]+t_[j])/2-c)*[1,1,0])
    for k in(.3,.62): a_,b_,c2,d_=[t_[0]*(1-k)+t_[3]*k,t_[1]*(1-k)+t_[2]*k,t_[1]*(1-k-.1)+t_[2]*(k+.1),t_[0]*(1-k-.1)+t_[3]*(k+.1)]; lv.quad([q+[0,0,s*.002] for q in(a_,b_,c2,d_)],'step',(0,0,s))
for s in(1,-1): tail(s)
# ==== engines
EY=lambda x:float(np.interp(x,[11.04,11.15,11.4,11.8,12.3,12.8,13.2,14.8],[2.982,2.967,2.940,2.900,2.878,2.868,2.862,2.803])); EZ=2.21; END=14.805
def engine(s):
    n='LR'[s<0]; N=36; tilt=lambda x:.080*max(0,1-(x-11.04)/.9)
    def ring(x,r,k=N,yc=None): yc=EY(x) if yc is None else yc; return [(x+tilt(x)*r*math.sin(a),yc+r*math.sin(a),s*(EZ+r*math.cos(a))) for a in np.linspace(-math.pi,math.pi,k+1)]
    c=ob('nacelle'+n,'cl60n.png',40); M=ob('intake'+n,'cl60m.png',50); C_=ob('nozzle'+n,'cl60m.png',50); d=ob('duct'+n,'',50); D=ob('lining'+n,'cl60d.png',50); mids=lambda P_:np.array([(q[0],EY(q[0]),s*EZ) for q in P_])
    out=[(11.095,.590),(11.155,.6175),(11.255,.6455),(11.43,.6715),(11.8,.6965),(12.3,.702),(12.75,.680),(13.0,.6545),(13.2,.624)]; G=np.array([ring(*q) for q in out]); a_=np.linspace(-math.pi,math.pi,N+1)
    for lo,hi in((0,N//2),(N//2,N)): # in two halves: at the seam under the pylon one point of the ring has two places in the picture
        at={tuple(np.round(G[i,j],5)):(out[i][0],a_[j]) for i in range(len(out)) for j in range(lo,hi+1)}; uv=lambda p,q:Q.nac(s,*at[tuple(np.round(p,5))]); grid(c,G,uv,inside=mids(out),close=True,skip=lambda i,j,lo=lo,hi=hi:not lo<=j<hi)
    # the polished lip: .095 outside, .065 inside
    lip=[(11.105,.5265),(11.050,.5350),(11.029,.5530),(11.045,.5745),(11.095,.590)]; grid(M,[ring(x,r) for x,r in lip],Q.metal,'chrome',inside=np.array([ring(11.11,.557)]*len(lip)),close=True)
    # behind it the dark lining with its rows of holes, a cream ring, and the dark in front of the fan; the last piece runs on past the place where the game cuts its own fan in
    inn=[(11.105,.5265),(11.21,.5240),(11.57,.5575)]; g=np.array([ring(*q) for q in inn])
    for i in range(2):
        for j in range(N): u0,u1=(j%6)/6,(j%6+1)/6; v0,v1=[(q[0]-11.105)/.465 for q in(inn[i],inn[i+1])]; D.quad([g[i,j],g[i,j+1],g[i+1,j+1],g[i+1,j]],'white',np.array([0,EY(11.3),s*EZ])*[0,1,1]-(g[i,j]+g[i+1,j+1])/2*[0,1,1],U=[Q.lin(u0,v0),Q.lin(u1,v0),Q.lin(u1,v1),Q.lin(u0,v1)])
    in2=[(11.57,.5575),(11.68,.5585),(12.22,.5585)]; grid(d,[ring(x,r) for x,r in in2],None,'dark',mats=lambda i,j:'cream' if i==0 else 'dark',inside=mids(in2),close=True,flip=True,normals=False)
    fy=EY(11.88); disc(d,(11.99,fy,s*EZ),.558,(-1,0,0),'dark',12)
    fs=ob('spinner'+n,'',50); lathe(fs,[(11.690,.002),(11.750,.070),(11.845,.135)],(0,fy,s*EZ),12,mat='blade',normals=False); lathe(fs,[(11.848,.134),(11.858,.190)],(0,fy,s*EZ),12,mat='dark',normals=False) # small, pointed, dark, with a flat dark ring round its foot
    for k in range(28): # blades, for the test page and from far away; the game puts its own in their place
        a=2*math.pi*k/28; p=[(x,fy+r*math.sin(a+t),s*(EZ+r*math.cos(a+t))) for x,r,t in((11.88,.18,-.07),(11.87,.548,-.055),(11.96,.548,.075),(11.96,.18,.05))]; fs.quad(p,'blade',(-1,0,0))
    lp=ob('lip'+n,'',50); e2=[(13.2,.624),(13.04,.533)]; grid(lp,[ring(x,r) for x,r in e2],None,'dark',inside=mids(e2),close=True,flip=True,normals=False)
    # the hot nozzle: polished, with one fine seam
    co=[(13.04,.533),(13.25,.512),(13.5,.468),(13.748,.4192),(13.752,.4184),(14.3,.3145),(END,.2315)]; grid(C_,[ring(x,r,30) for x,r in co],Q.metal,'chrome',mats=lambda i,j:(lp,'seam') if i==3 else 'chrome',inside=mids(co),close=True)
    e3=[(END,.2315),(14.45,.215)]; grid(lp,[ring(x,r,30) for x,r in e3],None,'soot',mats=lambda i,j:'dark',inside=mids(e3),close=True,flip=True,normals=False); disc(lp,(14.45,EY(14.45),s*EZ),.215,(1,0,0),'dark',12)
    for x,a,l,h in((13.75,-35,.050,.016),(13.75,20,.050,.016),(13.75,150,.050,.016),(13.42,-24,.013,.013),(13.62,-52,.013,.013),(13.62,205,.013,.013),(13.95,-14,.022,.018)): # latches on the joint, drain holes and a small outlet in the nozzle (a2, a3, n8)
        r=float(np.interp(x,*zip(*co)))+.0025; a=math.radians(a); f_=lambda dx,da:np.array([x+dx,EY(x)+(r-.189*dx)*math.sin(a+da/r),s*(EZ+(r-.189*dx)*math.cos(a+da/r))]); lp.quad([f_(-l/2,-h),f_(l/2,-h),f_(l/2,h),f_(-l/2,h)],'step',(0,math.sin(a),s*math.cos(a)))
    # ---- pylon: a thick board like a piece of wing. Its front edge starts behind the lip and is blunt, the top climbs behind it, it runs into the cover without a gap and ends in a long point behind the nozzle
    p_=ob('pylons','cl60w.png',45); cc=np.array([0,.004,.014,.035,.075,.14,.24,.40,.52,.66,.82,1.]); up=np.interp(cc,[0,.004,.014,.035,.075,.14,.24,.40,.60,.80,1.],[2.775,2.810,2.845,2.890,2.955,3.050,3.165,3.225,3.075,2.820,2.535]); lo=np.interp(cc,[0,.004,.014,.035,.075,.14,.24,.40,.60,.80,1.],[2.775,2.715,2.640,2.570,2.535,2.525,2.520,2.510,2.490,2.478,2.515]); lof=np.interp(cc,[0,.004,.014,.035,.075,.14,.24,1.],[0,.02,.055,.085,.075,.03,0,0]); lor=np.interp(cc,[0,.30,.40,.52,.64,.80,.95,1.],[0,0,-.06,-.235,-.18,-.085,-.02,0]) # below, the front is steep at the body and slants at the engine (n8)
    x0=lambda z:11.265+.06*(z-1.22); x1=lambda z:15.56-.52*(z-.8); rm=lambda x:float(np.interp(x,[11.0,11.12,11.4,11.8,12.3,13.0,13.17,13.24,13.5,13.86,14.3,END,15.5],[.575,.60,.635,.660,.665,.625,.600,.500,.455,.385,.300,.215,.20]))
    def endz(x,y): R=rm(x); e=y-EY(x); return EZ-math.sqrt(max(R*R-e*e,(.55*R)**2)) # just inside the cover, or the nozzle
    def startz(x,y): return max(.25,float(B.S(x,np.array([float(phi(x,y))]))[1][0])-.05) # just inside the body
    edge=[]; F=(0,.30,.65,1.)
    for ys in(up,lo):
        rows=[]
        for f in F:
            r=[]; ys_=ys+(f*lof+f*f*lor if ys is lo else 0)
            for c_,y in zip(cc,ys_):
                z=1.4
                for _ in range(14): x=x0(z)+(x1(z)-x0(z))*c_; a_z,b_z=startz(x,y),endz(x,y); z=.4*z+.6*(a_z+(max(b_z,a_z+.02)-a_z)*f)
                r.append((x,y+.095*f*max(0,1-c_/.30),z)) # at the engine the front edge lies a little higher
            rows.append(r)
        edge.append(np.array(rows))
    U_,L_=edge; R_=np.array([np.r_[u[::-1],l[1:]] for u,l in zip(U_,L_)])*[1,1,s]; uvp=lambda p,q:Q.pyl(s,q[1]>0,p[0],abs(p[2])); nk=len(cc)-1; grid(p_,R_,uvp,inside=R_.mean(1),mats=lambda i,j:'white' if abs(j-nk+.5)<nk-1 or i<1 else (lp,'frame')) # its long point behind the nozzle is grey
    u,l=U_[-1]*[1,1,s],L_[-1]*[1,1,s] # closed at its outer end too
    for k in range(len(cc)-1): p_.quad([u[k],u[k+1],l[k+1],l[k]],'white' if k<5 else 'dark',(0,0,s),U=[Q.pyl(s,False,q[0],abs(q[2])) for q in(u[k],u[k+1],l[k+1],l[k])]) # at the back it shows as a dark slot under the nozzle
    INFO['engine']=dict(z=EZ,lip=11.03,y=EY(11.88),end=END,cover=13.2,r=.702)
for s in(1,-1): engine(s)
def drain(s): # a thin white fin under the back of the cover
    o=ob('mastL' if s>0 else 'mastR','',30); f=[(13.02,2.262),(13.24,2.246),(13.43,2.175),(13.22,2.170)]; c=(13.20,2.225)
    for t in(1,-1):
        for a,b in zip(f,f[1:]+f[:1]): q=[(*a,s*2.16),(*b,s*2.16),(*c,s*2.16+t*.011)]; o.tri(q if np.cross(np.subtract(q[1],q[0]),np.subtract(q[2],q[0]))[2]*t>0 else q[::-1],None,'white')
for s in(1,-1): drain(s)
def apu(): # the exhaust of the small engine in the tail, on the right: a round black pipe that looks out and back, and behind it an open trough of burnt metal that ends at x 13.87 (a3; longer on the older aircraft of c27)
    o=ob('apu','',35); s=-1; x,y=13.50,2.262; z=float(B.S(x,np.array([float(phi(x,y))]))[1][0]); d=unit([.42,-.02,.91*s]); at=np.array([x,y,s*z]); prof=[(-.16,.150),(.078,.152),(.088,.130),(.050,.122)]
    lathe(o,prof,at,14,mat='soot',axis=d,normals=False); disc(o,at+d*.052,.123,d,'soot',16)
    Y=[(-.205,-.006),(-.170,.012),(-.145,.022),(-.105,.020),(-.035,.008),(.035,.008),(.105,.018),(.140,.036),(.160,.036),(.172,-.01)]; X=[13.56,13.64,13.72,13.80,13.87]; G=[]
    for x in X:
        r=[]
        for dy,h in Y: q=2.262-.01*(x-13.5)+dy*(1-.05*(x-13.6)); p=float(phi(x,q)); r.append(B.P(np.array([x]),np.array([p]))[0]*[1,1,s]+B.N(np.array([x]),np.array([p]))[0]*[1,1,s]*h)
        G.append(r)
    G=np.array(G); grid(o,G,None,'burnt',mats=lambda i,j:'burnt' if j in(0,8) else ('soot','soot','burnt','burnt')[i] if 2<=j<7 else ('soot','burnt','burnt','burnt')[i],inside=np.array([[x,2.26,0] for x in X]),normals=False)
    e=G[-1]; o.quad([e[1],e[2],e[2]-[.0,.0,s*.05],e[0]],'burnt',(1,0,0)); o.quad([e[8],e[7],e[7]-[.0,.0,s*.05],e[9]],'burnt',(1,0,0))
apu()
exec(open(H+'gear.py').read())
exec(open(H+'extras.py').read())
exec(open(H+'move.py').read())
