# bake.py: paints the 747 freighters, every point by its place on the aircraft. Nothing is copied from another picture: all lines, signs and colours are drawn here.
# usage: bake.py <type> <layoutdir> <outdir> [livery ...]. The same file in dev/b74f and dev/b48f. Places in here: s metres behind the nose, y metres to the right, h metres above the ground.
import sys,os,json,math; sys.path.insert(0,'/work'); HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE)
import numpy as np; from PIL import Image,ImageFilter
T,ld,od=sys.argv[1:4]; L=json.load(open(ld+'/layout.json')); W,H=L['W'],L['H']; D=np.load(ld+'/tri.npz'); Z=json.load(open(HERE+'/shape.json')); CFG=json.load(open(f'/work/cfg/{T}.json')); os.makedirs(od,exist_ok=True); SS=int(os.environ.get('SS',3)); F=Z['F']; MID=L['mid']; GR=L['ground']
edge_=np.array(Image.open(ld+'/mask.png').filter(ImageFilter.MinFilter(3)))>0; mix=lambda a,c,t:a*(1-t[...,None])+np.array(c,'f4')*t[...,None]
def bleed(a,m,n=14): # colour runs on past the edge of every piece
    a=a.astype('f4'); m=m.copy(); a[~m]=0
    for _ in range(n):
        s=np.zeros_like(a); c=np.zeros(m.shape,'f4')
        for dy,dx in((0,1),(0,-1),(1,0),(-1,0)): r=np.roll(m,(dy,dx),(0,1)); s+=np.roll(a,(dy,dx),(0,1))*r[...,None]; c+=r
        f=(~m)&(c>0); a[f]=s[f]/c[f][:,None]; m|=f
    a[~m]=225; return a
class Piece: # one piece of the picture at three times its size: place and direction of every point
    def __init__(o,i):
        q=L['isl'][i]; x,y,w,h=q['pos']; g=3; o.tex=q['tex']; o.box=(max(0,x-g),max(0,y-g),min(W,x+w+g),min(H,y+h+g)); x0,y0,x1,y1=o.box; o.w,o.h=(x1-x0)*SS,(y1-y0)*SS; P=np.zeros((o.h,o.w,3),'f4'); N=np.zeros((o.h,o.w,3),'f4'); ok=np.zeros((o.h,o.w),bool); o.own=np.zeros((o.h,o.w),'i2')-1
        for k in np.nonzero(D['I']==i)[0]:
            p=D['P'][k]; u=D['U'][k]; q=np.stack([(u[:,0]*W-x0)*SS-.5,((1-u[:,1])*H-y0)*SS-.5],1); lo=np.floor(q.min(0)-1).astype(int).clip(0); hi=np.ceil(q.max(0)+1).astype(int); hi=np.minimum(hi,[o.w-1,o.h-1])
            if (hi<lo).any(): continue
            X,Y=np.meshgrid(np.arange(lo[0],hi[0]+1),np.arange(lo[1],hi[1]+1)); d=(q[1,1]-q[2,1])*(q[0,0]-q[2,0])+(q[2,0]-q[1,0])*(q[0,1]-q[2,1])
            if abs(d)<1e-9: continue
            a=((q[1,1]-q[2,1])*(X-q[2,0])+(q[2,0]-q[1,0])*(Y-q[2,1]))/d; b=((q[2,1]-q[0,1])*(X-q[2,0])+(q[0,0]-q[2,0])*(Y-q[2,1]))/d; c=1-a-b; e=.8/max(1,math.sqrt(abs(d))); m=(a>=-e)&(b>=-e)&(c>=-e); n=np.cross(p[1]-p[0],p[2]-p[0]); n=n/max(1e-9,np.linalg.norm(n)); ys,xs=Y[m],X[m]
            P[ys,xs]=a[m][:,None]*p[0]+b[m][:,None]*p[1]+c[m][:,None]*p[2]; N[ys,xs]=n; ok[ys,xs]=True
        o.s=P[...,2]+MID; o.y=P[...,0]; o.z=P[...,1]; o.n=N; o.ok=ok; o.a=np.zeros((o.h,o.w,3),'f4')+240
        g0=np.abs(np.gradient(o.s,axis=1))+np.abs(np.gradient(o.s,axis=0)); o.px=.0125
    def line(o,d,w,c,t=1.,where=None): # a line of width w where d is nought
        k=((w/2-np.abs(d))/o.px+.5).clip(0,1)*t
        if where is not None: k=k*where
        o.a=mix(o.a,c,k)
    def fill(o,d,c,t=1.,where=None): # everything where d<0
        k=(.5-d/o.px).clip(0,1)*t
        if where is not None: k=k*where
        o.a=mix(o.a,c,k)
def rrect(u,v,u0,u1,v0,v1,r): return np.hypot(np.maximum(np.abs(u-(u0+u1)/2)-((u1-u0)/2-r),0),np.maximum(np.abs(v-(v0+v1)/2)-((v1-v0)/2-r),0))-r+np.minimum(0,np.maximum(np.abs(u-(u0+u1)/2)-((u1-u0)/2-r),np.abs(v-(v0+v1)/2)-((v1-v0)/2-r)))
def seg(u,v,a,b): # distance to a stretch
    ax,ay=a;bx,by=b; dx,dy=bx-ax,by-ay; t=(((u-ax)*dx+(v-ay)*dy)/max(1e-9,dx*dx+dy*dy)).clip(0,1); return np.hypot(u-ax-t*dx,v-ay-t*dy)
rs=np.random.default_rng(7); LN=(150,154,158); SOFT=(196,199,202); RED=(196,62,56); DARKL=(112,116,120)
PL=lambda s:s+sum(d for a,d in Z['plug'] if s>a) # from the short to the long body
ip=lambda t,y:np.interp(y,t[0],t[1])
WHITE=(247,248,249)
def sc_line(o): # the joint of the nose door, as a distance
    hx,hz,kb,k=Z['n1']; c=1/math.hypot(1,k); a=(hz-o.z); b=((3.5+(o.z-kb)*k)-o.s)*c; return np.minimum(a,b)
def hull(o):
    s,y,z=o.s,o.y,o.z; R=y>0; right=(y>.02); left=(y<-.02); o.a[:]=WHITE; o.px=.0125
    # soft shade towards the keel, so that the round belly shows
    o.a*=(1-.035*np.clip((3.4-z)/1.4,0,1))[...,None]
    # joints of the skin: rings and long lines
    rings=[2.0,8.45,12.1,17.4,21.3,26.0,30.6,35.4,41.8,47.6,52.4,57.2,61.0,64.6] if not F else [2.0,8.45,12.1,17.4,21.3,26.0,30.1,34.8,39.5,44.3,46.0,53.4,58.1,62.6,66.6,70.1]
    for i,q in enumerate(rings): o.line(s-q,.022,LN,.42)
    ends=lambda a,b:((s>PL(a))&(s<PL(b))).astype('f4')
    for h,a,b in((7.62,9,58),(6.48,12.1,61),(4.70,8.45,30.6),(4.70,35.4,57),(3.85,8.45,17.4),(3.55,41.8,52.4),(8.72,21.3,55)): o.line(z-h,.02,LN,.33,ends(a,b))
    # the nose door
    d=sc_line(o); o.line(d,.03,(120,124,128),.8,(s<5.05).astype('f4')); o.line(s-2.0,.02,LN,.2,(s<3).astype('f4'))
    # doors. frame, sill plate, small handle, for the crew doors a small window
    def door(x0,x1,z0,z1,r,sg,w=.026,c=(118,122,126),t=.95): sd=right if sg>0 else left; q=rrect(s,z,x0,x1,z0,z1,r); o.line(q,w,c,t,sd); return sd
    C=Z['cuts']
    for n,c in C.items():
        x0,x1=c['z']; z0,z1=c['y']; sd=door(x0,x1,z0,z1,c['r'],c['side'])
        if n=='L1': o.fill(rrect(s,z,(x0+x1)/2-.10,(x0+x1)/2+.10,z0+1.24,z0+1.50,.09),(44,50,58),1,sd); o.line(rrect(s,z,(x0+x1)/2-.10,(x0+x1)/2+.10,z0+1.24,z0+1.50,.09)-.02,.025,(160,164,168),.8,sd); o.fill(rrect(s,z,x0+.14,x0+.46,z0+.86,z0+.95,.03),(150,154,158),.9,sd); o.line(z-(z0-.045),.03,(140,144,148),.8,sd*(s>x0-.04)*(s<x1+.04))
        if n=='M1': # hinges along the top edge, latches and their small windows along the bottom
            o.line(z-(z1+.05),.045,(166,170,174),.75,sd*(s>x0+.05)*(s<x1-.05))
            for q in np.linspace(x0+.25,x1-.25,9): o.line(s-q,.022,(140,144,148),.7,sd*(z>z1+.02)*(z<z1+.085)); o.fill(rrect(s,z,q-.035,q+.035,z0+.10,z0+.17,.02),(150,154,158),.85,sd)
            o.fill(rrect(s,z,x1-.62,x1-.30,z0+.36,z0+.56,.03),(214,217,220),1,sd); o.line(rrect(s,z,x1-.62,x1-.30,z0+.36,z0+.56,.03),.018,(130,134,138),.8,sd); o.line(z-(z0-.06),.04,(150,154,158),.7,sd*(s>x0-.05)*(s<x1+.05))
        if n in('C1','C2'):
            for q in np.linspace(x0+.2,x1-.2,7): o.fill(rrect(s,z,q-.03,q+.03,z0+.09,z0+.15,.02),(150,154,158),.8,sd)
            o.fill(rrect(s,z,(x0+x1)/2-.13,(x0+x1)/2+.13,z0+.42,z0+.55,.03),(158,162,166),.85,sd); o.line(z-(z1+.04),.04,(166,170,174),.7,sd*(s>x0+.05)*(s<x1-.05)); o.fill(rrect(s,z,x1+.26,x1+.50,z0+.5,z0+.74,.03),(216,219,222),1,sd); o.line(rrect(s,z,x1+.26,x1+.50,z0+.5,z0+.74,.03),.016,(140,144,148),.8,sd)
        if n=='C3': o.fill(rrect(s,z,(x0+x1)/2-.11,(x0+x1)/2+.11,z0+.3,z0+.42,.03),(158,162,166),.85,sd)
    x=PL(55.0); fl=Z['floor']; sd=door(x-.535,x+.535,fl,fl+1.93,.17,-1,c=(150,154,158),t=.8); o.fill(rrect(s,z,x-.10,x+.10,fl+1.24,fl+1.50,.09),(60,66,74),.9,sd) # the rear door, only painted
    sd=door(7.55,8.12,7.35,8.52,.12,1,c=(140,144,148),t=.85); o.fill(rrect(s,z,7.75,7.92,8.12,8.33,.07),(52,58,66),.9,sd) # hatch of the upper deck
    for sg,sd in((1,right),(-1,left)): # small windows get a frame
        for x,h in Z['windows']: o.line(rrect(s,z,x-.145,x+.145,h-.205,h+.205,.12),.05,(196,200,204),.9,sd)
    # small covers, valves and signs
    for x,h,w,g_,sg,c in((6.35,4.4,.22,.16,1,LN),(6.35,4.4,.22,.16,-1,LN),(9.6,3.6,.34,.26,-1,LN),(11.0,3.3,.42,.30,-1,LN),(15.9,3.45,.30,.30,-1,LN),(18.3,3.9,.24,.18,1,LN),(10.4,3.7,.26,.20,1,LN),(16.6,3.6,.3,.24,1,LN),(38.2,3.3,.34,.26,-1,LN),(40.6,3.7,.5,.34,-1,LN),(43.4,3.3,.3,.3,-1,LN),(46.2,3.5,.36,.24,-1,LN),(50.4,4.1,.3,.24,1,LN),(51.6,4.4,.3,.24,-1,LN),(59.6,6.0,.4,.3,1,LN),(59.6,6.0,.4,.3,-1,LN),(5.6,3.9,.30,.22,1,RED),(5.6,3.9,.30,.22,-1,RED),(39.6,4.4,.30,.22,1,RED)):
        q=PL(x); o.line(rrect(s,z,q-w/2,q+w/2,h-g_/2,h+g_/2,.04),.018,c,.75 if c is LN else .8,right if sg>0 else left)
    for x in(6.7,6.9,7.1): o.fill(np.hypot(s-x,z-4.72)-.035,(120,124,128),.9) # static ports
    for i in range(3): o.fill(rrect(s,z,5.55+.05*i,5.85+.05*i,5.02-.24*i,5.06-.24*i,.018),(110,114,118),.9) # pitot tubes
    for i in range(9): o.fill(rrect(s,z,PL(37.0)+i*.13,PL(37.0)+i*.13+.05,3.35,3.95,.02),(150,154,158),.8,left) # outlets of the air conditioning
    # tail: rub strip, the slot of the tailplane, the end in bare metal
    a,b=(60.2,67.6) if not F else (65.8,73.2); zc=lambda q:np.interp(q,[a,b],[7.32,7.42])+(.28 if F else .06)
    o.fill(rrect(s,z-zc(s),a,b,-.62,.80,.5),(206,209,212),.9,np.abs(y)>.3); o.line(rrect(s,z-zc(s),a,b,-.62,.80,.5),.02,LN,.5,np.abs(y)>.3)
    e=Z['len']-(2.55 if not F else 2.5); o.fill(e-s,(150,148,144),.75)
    # nose wheel bay: edges of the doors
    x0,x1,x2,w1,w2=Z['nbay']; u=(z<3.7)
    o.line(rrect(s,y,x0,x1,-w1,w1,.01),.028,DARKL,.8,u); o.line(rrect(s,y,x1,x2,-w2,w2,.01),.028,DARKL,.8,u); o.line(y,.03,DARKL,.8,u*(s>x0)*(s<x2))
def fairing(o):
    s,y,z=o.s,np.abs(o.y),o.z; o.a[:]=(236,238,240); o.a*=(1-.05*np.clip((2.6-z)/.6,0,1))[...,None]
    b0,b1,b2,w0,w1=Z['bay']
    for q in np.arange(PL(18.4)+.6,PL(40.),1.85): o.line(s-q,.02,LN,.38,(s<b0-.2)|(s>b2+.2))
    for q in(1.15,2.2): o.line(y-q,.02,LN,.3,(s<b0-.2)|(s>b2+.2))
    o.line(z-3.35,.02,LN,.3); o.line(rrect(s,y,b0,b1,w0,w1,.02),.03,DARKL,.85,z<4); o.line(rrect(s,y,b1,b2,1.42,2.38,.02),.028,DARKL,.8); o.line(rrect(s,y,Z['wg']-.62,Z['wg']+.64,w1,5,.01),.028,DARKL,.85)
    q=PL(19.6); o.fill(rrect(s,y,q,q+.9,.75,1.35,.10),(96,100,104),.9); q=PL(20.9); o.fill(rrect(s,y,q,q+.55,1.5,1.9,.06),(110,114,118),.85) # intakes of the air conditioning
    for x,w in((23.4,1.7),(25.2,1.0),(27.8,1.6),(36.6,1.2),(38.1,1.6)): q=PL(x); o.line(rrect(s,y,q,q+.45,w-.2,w+.2,.05),.018,LN,.6)
WG=(178,183,188); WG2=(166,171,176); METAL=(205,208,211)
def surface(o,kind):
    s,y,z=o.s,np.abs(o.y),o.z; up=o.n[...,1]>0; o.px=.02
    if kind=='wing': le,te=ip(Z['le'],y),ip(Z['te'],y)
    else: le,te=[np.interp(y,Z[k][0],Z[k][1])+np.where(y<Z[k][0][0],(y-Z[k][0][0]),np.where(y>Z[k][0][1],y-Z[k][0][1],0))*(Z[k][1][1]-Z[k][1][0])/(Z[k][0][1]-Z[k][0][0]) for k in('sl','st')]
    c=(s-le)/(te-le); m=te-le; o.a[:]=WG if kind=='wing' else (226,229,231); half=32.2 if not F else 34.2
    if kind=='wing':
        o.a=np.where(up[...,None],o.a,np.array(WG2,'f4')); box=(c>.155)&(c<.62); o.a=mix(o.a,(168,173,179),(box&up)*.8)
        for r in(.155,.40,.62): o.line((c-r)*m,.028,(128,133,138),.55 if r!=.4 else .3)
        for q in np.arange(4.2,half-1.2,1.55 if up.mean()>.5 else 1.9): o.line(y-q,.026,(134,139,144),.34,(c>.155)&(c<.62))
        sl=[(4.6,10.2),(13.2,19.4),(22.3,half-1.6)] if not F else [(4.6,10.6),(13.4,19.8),(22.6,31.0)] # leading edge: metal, with the joints of the slats
        o.fill((c-.085)*m,METAL,.95); o.fill((c-.012)*m,(228,230,232),.8)
        for q in np.arange(4.6,half-1.5,2.15): o.line(y-q,.028,(120,125,130),.6,c<.10)
        fl=Z['flaps']['flap'] # flaps, ailerons, spoilers
        for a,b,r0,r1 in fl: r=r0+(r1-r0)*((y-a)/(b-a)).clip(0,1); o.line((c-r)*m,.05,(96,101,106),.85,(y>a)&(y<b)); o.line((c-(r+.11))*m,.028,(122,127,132),.55,(y>a)&(y<b)); [o.line(y-q,.04,(96,101,106),.85,c>r) for q in(a,b)]
        for a,b,r in Z['flaps']['aileron']: o.line((c-r)*m,.04,(104,109,114),.8,(y>a)&(y<b)); [o.line(y-q,.04,(104,109,114),.8,c>r) for q in(a,b)]
        for (a,b,n),(fa,fb,r0,r1) in zip(Z['flaps']['spoiler'],fl):
            for k in range(n+1): o.line(y-(a+(b-a)*k/n),.032,(112,117,122),.75,up&(c>.63)&(c<r0+(r1-r0)*((y-fa)/(fb-fa)).clip(0,1)))
            o.line((c-.63)*m,.032,(112,117,122),.75,up&(y>a)&(y<b))
        for q in np.arange(5.5,half-3,1.55): o.line(np.hypot((s-le-.30*m)/1.5,y-q)*1.-.13,.024,(128,133,138),.55,~up) # covers of the tanks
        o.fill(rrect(s,y,Z['wg']-.62,Z['wg']+.64,3.2,5.95,.02)*-1,(0,0,0),0.); o.line(rrect(s,y,Z['wg']-.62,Z['wg']+.64,3.2,5.95,.02),.03,(100,104,108),.8,~up); o.line(y-4.05,.028,(100,104,108),.7,(~up)&(np.abs(s-Z['wg'])<.63))
    else:
        o.fill((c-.07)*m,METAL,.9); o.line((c-.07)*m,.022,(150,154,158),.5); o.line((c-.70)*m,.045,(120,125,130),.8); o.line(y-5.9,.035,(120,125,130),.8,c>.70)
        for q in(2.6,4.2,7.6,9.3): o.line(y-q,.022,LN,.4,(c>.07)&(c<.70))
        o.line((c-.32)*m,.022,LN,.35)
def fin(o):
    s,z=o.s,o.z; Q=np.array(Z['fin']); le,te=np.interp(z,Q[:,0],Q[:,1]),np.interp(z,Q[:,0],Q[:,2]); m=te-le; c=(s-le)/m; o.a[:]=WHITE; o.px=.0145
    lc=np.interp(z,[10.5,19.2],[.70,.665]); o.line((c-lc)*m,.05,(140,144,148),.75,z>9.7); o.line(z-14.1,.035,(140,144,148),.7,c>lc); o.line(z-9.72,.035,(140,144,148),.7,c>lc)
    k=np.interp(z,[9.6,10.9],[0,1]); o.fill((c-.055)*m,METAL,.85,k); o.line((c-.055)*m,.02,LN,.5,k)
    for q in(11.3,13.0,15.6,17.4): o.line(z-q,.02,LN,.38,(c>.055)&(c<lc))
    o.line((c-.30)*m,.02,LN,.3,z>10.6); o.line(z-18.55,.024,LN,.5)
    for q in(10.6,12.3,15.0,17.0): o.fill(rrect(s-(le+lc*m),z,-.16,.10,q-.05,q+.05,.04),(200,203,206),.9) # hinge covers of the rudder
def winglet(o): o.a[:]=(240,242,244); s,z=o.s,o.z; f=np.interp(z,[5.4,7.4],[45.9,49.0]); o.fill(s-f-.12,METAL,.9)
def cowl(o):
    s,y,z=o.s,o.y,o.z; o.a[:]=(244,245,246); o.px=.012; d=9e9*np.ones(s.shape); X=np.zeros(s.shape); Y_=np.zeros(s.shape); ZC=np.zeros(s.shape)
    R=max(q[1] for q in Z['cowl'])
    for ey,cl,ef in Z['eng']:
        for sg in(1,-1): q=np.hypot(y-sg*ey,z-cl-R); n=(q<d)&(np.abs(s-ef-2)<3.2); d=np.where(n,q,d); X=np.where(n,s-ef,X); Y_=np.where(n,(y-sg*ey)*sg,Y_); ZC=np.where(n,z-cl-R,ZC)
    an=np.degrees(np.arctan2(Y_,-ZC)) # 0 straight down, 180 up
    cuts=(1.05,2.62) if not F else (1.15,2.95)
    for q in cuts: o.line(X-q,.03,(140,144,148),.75)
    o.line(X-.42,.022,LN,.5); o.line(X-(3.55 if not F else 4.2),.022,LN,.45)
    o.line(np.radians(an)*R,.028,(140,144,148),.7,(X>cuts[0])&(np.abs(an)<30)); o.line(np.radians(np.abs(an)-152)*R,.026,LN,.6,X>cuts[0])
    for k in range(4): o.fill(rrect(X,np.radians(an)*R,cuts[0]+.2+.36*k,cuts[0]+.34+.36*k,-.05,.05,.02),(158,162,166),.85)
    for a,x,w,h in((58,1.6,.36,.26),(-52,1.9,.30,.30),(70,3.1,.30,.2),(-75,.72,.24,.2),(35,.70,.2,.2)): o.line(rrect(X,np.radians(an-a)*R,x-w/2,x+w/2,-h/2,h/2,.05),.018,LN,.8)
    o.line(X-.60,.03,RED,.6,(np.abs(an)>40)&(np.abs(an)<140)); o.fill(rrect(X,np.radians(np.abs(an)-90)*R,1.26,1.46,-.055,.055,.02),(214,90,80),.45) # warning line and sign by the intake
def pylon(o): s=o.s; o.a[:]=(236,238,240); [o.line(s-q,.024,LN,.5) for q in np.arange(18,64,1.3)]; o.a=mix(o.a,(206,209,212),np.clip((o.z-3.9)/.2,0,1)*0)
def fan(o):
    y,z=o.y,o.z; R=max(q[1] for q in Z['cowl']); d=9e9*np.ones(y.shape); A_=np.zeros(y.shape)
    for ey,cl,ef in Z['eng']:
        for sg in(1,-1): q=np.hypot(y-sg*ey,z-cl-R); n=q<d; d=np.where(n,q,d); A_=np.where(n,np.arctan2(y-sg*ey,z-cl-R),A_)
    n=18 if F else 38; t=((A_/(2*np.pi)*n+d*(.5 if F else .9))%1); v=34+58*t**1.5; o.a=np.repeat(v[...,None],3,2)*np.array([1,1.01,1.05]); o.a*=np.clip(1.15-.35*d/R,0,1.2)[...,None]
DO={'hull.png':hull,'fair.png':fairing,'wing.png':lambda o:surface(o,'wing'),'stab.png':lambda o:surface(o,'stab'),'fin.png':fin,'tip.png':winglet,'cowl.png':cowl,'pylon.png':pylon,'fan.png':fan}
def white(): return [(o,DO[o.tex](o),o.a)[0] for o in (Piece(i) for i in range(len(L['isl'])))]
def write(PS,name):
    a=np.full((H,W,3),225,'f4'); wsum=np.zeros((H,W),'f4'); acc=np.zeros((H,W,3),'f4')
    for o in PS:
        x0,y0,x1,y1=o.box; h,w=y1-y0,x1-x0; k=o.ok.reshape(h,SS,w,SS).astype('f4'); c=(o.a*o.ok[...,None]).reshape(h,SS,w,SS,3).sum((1,3)); n=k.sum((1,3)); acc[y0:y1,x0:x1]+=c; wsum[y0:y1,x0:x1]+=n
    m=wsum>0; a[m]=acc[m]/wsum[m][:,None]; a=bleed(a,m,8).round().clip(0,255).astype('u1')
    for i,c in enumerate(L['swatches']): a[H-16:,i*16:i*16+16]=c
    im=Image.fromarray(a); im.save(f'{od}/{name}.png'); im.save(f'{od}/{name}.webp',quality=92,method=5); print(T,name,os.path.getsize(f'{od}/{name}.webp')//1024,'KB',flush=True)
if __name__=='__main__':
    PS=white(); base=[o.a.copy() for o in PS]
    for liv in(sys.argv[4:] or list(CFG['liveries'])):
        for o,b in zip(PS,base): o.a=b.copy()
        if liv!='Default':
            import paint; paint.LIV[liv](PS,Z,mix,rrect,seg,CFG)
        write(PS,liv)
