# usage: paint.py  -> dev/dh8a/Default.png: a plain white DHC-8-100 with the lines of its doors, exits and panels, drawn by formula at the places of sheet.py. Nothing of the source's own pictures is used.
import sys,math,numpy as np
from PIL import Image,ImageFilter
H='/work/'; sys.path.insert(0,H); sys.path.insert(0,H+'dev/dh8a')
from sheet import *
S=Sheet(); o=np.full((PY,PX,3),244,'f4'); G=1.86 # the ground lies 1.86 m below the source's zero
def mix(r,c,k,col): o[r,c]=o[r,c]*(1-np.clip(k,0,1)[...,None])+np.array(col,'f4')*np.clip(k,0,1)[...,None]
def ring(x,y,x0,x1,y0,y1,r): dx=abs(x-(x0+x1)/2)-(x1-x0)/2+r; dy=abs(y-(y0+y1)/2)-(y1-y0)/2+r; return np.hypot(np.maximum(dx,0),np.maximum(dy,0))-r+np.minimum(np.maximum(dx,dy),0)
THIN,FAINT=.5,.55 # the real joints are hair lines of 3 to 5 millimetres
def stroke(d,w=.006): return np.clip((w*THIN-abs(d))/.012+.42,0,1)
from acn import parse
A,_=parse(H+'xml/dh8a.ac'); XYZ=np.zeros((PY,PX,3),'f4'); SEEN=np.zeros((PY,PX),bool)
for ob_ in A: # the place on the aircraft of every pixel of the body and the engines
    if ob_['tex'] not in('dh8a.png','dh8a_eng.png') or ob_['name'] in('fin','rudder'): continue
    V=np.array(ob_['V'],float)
    for a_,m_,r_ in ob_['S']:
        p=V[[q[0] for q in r_]]; q=np.array([[u*PX-.5,(1-v)*PY-.5] for _,u,v in r_]); lo=np.floor(q.min(0)-1).astype(int).clip(0); hi=np.minimum(np.ceil(q.max(0)+1).astype(int),[PX-1,PY-1]); x,y=np.meshgrid(np.arange(lo[0],hi[0]+1),np.arange(lo[1],hi[1]+1)); d=(q[1,1]-q[2,1])*(q[0,0]-q[2,0])+(q[2,0]-q[1,0])*(q[0,1]-q[2,1])
        if abs(d)<1e-9: continue
        a=((q[1,1]-q[2,1])*(x-q[2,0])+(q[2,0]-q[1,0])*(y-q[2,1]))/d; b=((q[2,1]-q[0,1])*(x-q[2,0])+(q[0,0]-q[2,0])*(y-q[2,1]))/d; c=1-a-b; e=1.2/max(1,math.sqrt(abs(d))); k=(a>=-e)&(b>=-e)&(c>=-e); ys,xs=y[k],x[k]; XYZ[ys,xs]=a[k][:,None]*p[0]+b[k][:,None]*p[1]+c[k][:,None]*p[2]; SEEN[ys,xs]=True
import bpy; from mathutils.bvhtree import BVHTree; from mathutils import Vector
def tree(ns,s=0): # the shape itself, to lay lines on it
    V_,F_=[],[]
    for ob_ in A:
        if ns(ob_['name']) and (not s or np.mean([v[2] for v in ob_['V']])*s>0): b=len(V_); V_+=[tuple(v) for v in ob_['V']]; F_+=[[b+q[0] for q in r_] for a_,m_,r_ in ob_['S']]
    return BVHTree.FromPolygons(V_,F_)
ENGT={s:tree(lambda n:n.startswith('nacelle') or n[:9] in('geardoorL','geardoorR') and not n.endswith('in'),s) for s in(1,-1)}; WT=tree(lambda n:n in('wings','flaplo')); WB=np.array([(x,h[1]+G) for x in np.arange(9.6,10.9,.05) for h in [WT.ray_cast(Vector((x-7.675,-1,4.42)),Vector((0,1,0)),9)[0]] if h]).T # the underside of the wing beside the engine
LINE=(112,116,122); SOFT=(176,179,184)
class Side: # one side of the body, or of an engine: x and height of every pixel
    def __init__(s,n):
        s.r,s.c,a,b=texels(n); s.x=a+PL[n][4]; L,R=(S.body,RB) if n.startswith('body') else (S.eng,RE); s.t=(b-.08)/R-math.pi/2; c,h,w=L.at(s.x); s.y=c+h*np.sin(s.t); s.z=w*np.cos(s.t); s.on=abs(s.t)<math.pi/2+.05; g=SEEN[s.r,s.c]; T=XYZ[s.r,s.c]; s.x=np.where(g,T[...,0],s.x); s.y=np.where(g,T[...,1],s.y); s.z=np.where(g,abs(T[...,2]) if n.startswith('body') else s.z,s.z)
    def line(s,d,w=.006,k=.6,col=LINE,where=True): mix(s.r,s.c,np.where(where&s.on,stroke(d,w)*k*(1 if w>=.0079 else FAINT),0),col)
    def door(s,x0,x1,y0,y1,r,w=.007,k=.75,col=LINE): s.line(ring(s.x,s.y,x0,x1,y0,y1,r),w,k,col)
    def fill(s,d,col,k=1): mix(s.r,s.c,np.where(s.on,np.clip(.5-d/.012,0,1)*k,0),col)
DARKG=(74,75,77); GREY=(120,124,130)
def dots(p,q,step=.045): # screws along a line of corners
    out=[]
    for a,b in zip(p,p[1:]): l=math.dist(a,b); k=max(1,round(l/step)); out+=[(a[0]+(b[0]-a[0])*t/k,a[1]+(b[1]-a[1])*t/k) for t in range(k)]
    return out
for n in('bodyL','bodyR'): # places: S metres behind the nose, V metres above the ground, measured on photos of the two aircraft
    q=Side(n); left=n=='bodyL'; X_,V_=q.x+7.675,q.y+G; arc=q.t*1.33
    box=lambda x0,x1,y0,y1,r=.04,w=.005,k=.5,col=LINE,where=True: q.line(ring(X_,V_,x0,x1,y0,y1,r),w,k,col,where)
    spot=lambda x,y,r,col,k=1: q.fill(np.hypot(X_-x,V_-y)-r,col,k)
    bar=lambda x,y,a,b,col=DARKG,k=.9: q.fill(ring(X_,V_,x-a/2,x+a/2,y-b/2,y+b/2,min(a,b)*.4),col,k)
    screws=lambda P,step=.05,k=.45,r=.0045: [q.fill(np.hypot(X_-x,V_-y)-r,GREY,k) for x,y in dots(P,q,step)]
    for x,k in((.60,.46),(1.41,.12),(10.535,.22),(12.295,.34),(16.975,.36),(19.395,.36)): q.line(X_-x,.005,k,SOFT if x>.7 else LINE) # joints of the body's parts
    q.line(V_-1.0,.004,.22,SOFT,(X_>4.05)&(X_<12.2)); q.line(V_-1.34,.004,.30,SOFT,(X_>7.6)&(X_<11.75)); q.line(V_-1.25,.004,.26,SOFT,(X_>7.6)&(X_<11.75)); q.line(V_-1.46,.004,.35,SOFT,(X_>2.80)&(X_<3.92))
    q.line(X_-5.97,.004,.35,SOFT,(V_>2.40)); box(5.86,6.20,1.90,2.37,.13,.005,.42,LINE,(X_>6.04)&(V_>1.96)); q.line(X_-6.16,.004,.35,SOFT,(V_<1.97)&(V_>1.44)); q.line(V_-1.44,.004,.40,SOFT,(X_>6.16)&(X_<6.98)); q.line(X_-7.15,.004,.35,SOFT,(V_<2.5)&(V_>1.45))
    # the nose: its first piece is a cap of its own, a little warmer and duller; the lamp behind glass on the middle line (close up it is a piece with a picture of its own, extras.py), and two hatches on each side
    q.fill(X_-.16,(231,229,222),.62); q.line(X_-.16,.005,.30,SOFT)
    q.fill((np.hypot((X_-.83)/.125,q.z/.115)-1)*.1,(92,94,87),(q.t>0)*1.)
    def corners(P,r=.045): # a shape with straight sides and round corners, in S and H
        P=np.array(P,float); a=np.roll(P,-1,0)-P; n_=np.stack([a[:,1],-a[:,0]],1)/np.linalg.norm(a,axis=1)[:,None]; c_=P.mean(0); n_=np.where(((c_-P)*n_).sum(1)[:,None]<0,n_,-n_); h=[(X_-p[0])*m[0]+(V_-p[1])*m[1]+r for p,m in zip(P,n_)]; m_=np.maximum.reduce(h); return np.sqrt(sum(np.maximum(v,0)**2 for v in h))-r+np.minimum(m_,0)
    q.line(corners([(1.28,1.43),(1.265,1.70),(1.235,1.91),(.76,1.64),(.86,1.43)]),.005,.62,LINE,q.t>-.3); box(.75,1.25,.90,1.33,.05,.005,.60)
    if left: # the yellow mark, the ports and the two covers with a latch stand on the left side only
     q.fill(ring(X_,V_,1.415,1.505,1.272,1.348,.008),(206,164,30)); q.fill(np.maximum(ring(X_,V_,1.42,1.50,1.277,1.343,.004),abs(((X_-V_)*24)%1-.5)/24-.0085),(40,40,40))
     q.line(np.hypot(X_-1.50,V_-1.20)-.034,.0045,.55); bar(1.505,1.20,.055,.018); box(1.425,1.575,1.062,1.118,.027,.0045,.5); bar(1.535,1.09,.055,.018); q.line(np.hypot(X_-1.447,V_-1.09)-.012,.004,.5)
     for x0,x1,y0,y1 in((2.08,2.38,.80,1.13),(2.81,3.10,.77,1.08)): box(x0,x1,y0,y1,.04,.0045,.45); screws([(x0+.03,y0+.03),(x1-.03,y0+.03),(x1-.03,y1-.03),(x0+.03,y1-.03),(x0+.03,y0+.03)],.06); bar((x0+x1)/2,(y0+y1)/2-.02,.055,.022,DARKG,.8)
    else: spot(1.41,1.42,.011,DARKG,.6)
    # screws around the panes of the cockpit
    screws([(2.24,2.185),(3.56,2.185),(3.56,2.36),(3.52,2.58),(3.42,2.725),(2.72,2.725),(2.30,2.28)],.045,.36); screws([(2.30,2.76),(3.46,2.76)],.045,.26)
    q.line(ring(X_,np.where(q.t>0,q.z,9),2.90,3.60,-.30,.30,.11),.006,.55) # the hatch in the roof
    # windows: four on each side are covered from inside with a white plug, the others are glass (prep.py) in a thin frame
    for x in(6.03,7.53,9.90,12.04): d=ring(X_,V_,x-.13,x+.13,1.95,2.31,.09); q.fill(d,(232,232,229)); q.fill(np.maximum(d,-ring(X_,V_,x-.150,x+.105,1.955,2.305,.09)),(96,96,94),.85); q.line(d,.008,.95,(70,70,69))
    for x in(8.12,8.90,10.39,11.52)+(() if left else (5.28,)): q.line(ring(X_,V_,x-.142,x+.142,1.938,2.322,.10),.005,.45)
    # behind the glass the skin is dark: the farthest shape has no panes any more, and shows this instead
    for x in(8.12,8.90,10.39,11.52)+(() if left else (5.28,)): q.fill(ring(X_,V_,x-.115,x+.115,1.965,2.295,.08),(58,60,62))
    q.fill(ring(X_,V_,6.345,6.685,1.835,2.265,.04),(58,60,62))
    box(6.255,6.775,1.72,2.345,.05,.005,.65); screws([(6.285,1.75),(6.745,1.75),(6.745,2.315),(6.285,2.315),(6.285,1.75)],.075,.6,.006); box(6.10,7.10,1.53,2.42,.08,.004,.22,SOFT)
    # the emergency exit under the propeller's back edge, with its handle
    q.door(.18,.74,-.27,.69,.13); bar(8.12,1.862,.17,.055,(150,152,155)); bar(8.13,1.862,.13,.028); bar(8.12,1.76,.035,.022,(176,140,50),.8)
    if left:
        q.door(-3.115,-2.353,-.80,.88,.17); q.door(4.96,6.23,-.72,.80,.17); box(4.405,4.455,1.30,1.71,.02,.005,.45); bar(4.43,1.40,.022,.10); q.line(ring(X_,V_,13.20,13.46,1.53,1.59,.02),.006,.7); bar(13.33,1.56,.13,.028)
    else: q.door(-2.63,-2.11,-.74,.66,.14); box(3.955,4.415,.81,1.14,.03,.005,.28)
    q.fill(np.maximum(abs(X_-17.0)-.12,q.z-.062),(60,61,62),(q.t<-.9)*.9) # a flat window under the rear body
    box(14.55,14.90,1.95,2.22,.04,.004,.25,SOFT); q.fill(np.hypot(X_-9.60,V_-1.03)-.022,(48,48,47),.9)
for n in('finL','finR'):
    r,c,a,b=texels(n); X0=a+PL[n][4]; y=b+1.0; x=finfrom(X0,y); f=.9693; ys=1.2+(y-1.2)/f # height in the source
    def ln(d,w=.006,k=.55,where=True): mix(r,c,np.where(where,stroke(d,w)*k*FAINT,0),LINE)
    le=8.854+(ys-1.2)*.6635; hinge=11.93+(ys-1.2)*.404; fore=12.60+(ys-1.36)*.391
    up=(ys>1.3)&(ys<5.45)
    ln(x-hinge+.02,.010,.80,up); ln(x-fore,.008,.66,up); ln((x-(le+(hinge-le)*.42)),.004,.4,up&(ys>2.45)); ln((x-(le+(hinge-le)*.16))-.12,.004,.35,up&(ys>2.45))
    for yy in(2.45,3.45,4.45): ln((ys-yy),.004,.16,(x>le)&(x<hinge))
    ln(X0-7.35,.004,.3,(ys<1.95)&(ys>1.35))
    for x0,y0,a_,b_ in((11.35,3.95,.10,.16),(11.62,4.75,.09,.15),(11.95,4.85,.13,.20)): ln((np.hypot((x-x0)/a_,(ys-y0)/b_)-1)*.1,.004,.20) # oval covers
    for S_,H_,a_,b_ in((20.92,6.79,.022,.030),(21.32,6.61,.050,.018),(19.70,3.60,.030,.026)): mix(r,c,np.clip(.5-np.maximum(abs(X0+7.675-S_)-a_,abs(y+G-H_)-b_)/.012,0,1)*.9,DARKG) # hinge pieces of the rudder
    mix(r,c,np.clip(.5-np.maximum(abs(X0-7.95)-.014,abs(ys-1.62)-.05)/.012,0,1)*.85,DARKG) # a small black mark at the fin's root
for n in('engLO','engLI','engRO','engRI'):
    q=Side(n)
    X_,V_=q.x+7.675,q.y+G; c0,h0,_=S.eng.at(q.x); A=q.t*h0
    def up(x,v): c_,h_,_=S.eng.at(x-7.675); return math.asin(max(-1,min(1,(v-G-c_)/h_)))*h_ # laid around the skin, so that lines stay straight over the facets
    sd,o_s=(1 if n[3]=='L' else -1),(1 if n[4]=='O' else -1); T3=XYZ[q.r,q.c]; near=lambda x,v:ENGT[sd].ray_cast(Vector((x-7.675,v-G,sd*3.9547+sd*o_s*2)),Vector((0,0,-sd*o_s)),2.2)[0]
    def path(P,w=.005,k=.55,col=LINE,close=False): # along the skin itself, so that a line stays straight and thin over the facets
        P=P+P[:1] if close else P; L=[]; d=np.full(X_.shape,9.)
        for (a,b),(e,f) in zip(P,P[1:]):
            m=max(1,round(math.hypot(e-a,f-b)/.04)); L+=[near(a+(e-a)*t/m,b+(f-b)*t/m) for t in range(m+1)]+[None]
        for a,b in zip(L,L[1:]):
            if a is None or b is None or (b-a).length<1e-6: continue
            a,b=np.array(a),np.array(b); k_=(abs(T3[...,0]-a[0])<.09)&(abs(T3[...,1]-a[1])<.09)
            if k_.any(): p=T3[k_]; t=np.clip((p-a)@(b-a)/((b-a)@(b-a)),0,1)[:,None]; d[k_]=np.minimum(d[k_],np.linalg.norm(p-a-(b-a)*t,axis=1))
        mix(q.r,q.c,np.where(q.on,np.clip(1-abs(d)/.0145,0,1)*k*.52,0),col) # soft, so that a slanting line makes no steps
    latch=lambda x,v,a,b,col=(62,62,63),k=.92: q.fill(np.maximum(abs(X_-x)-a/2,abs(A-up(x,v))-b/2),col,k)
    # the large cover of the engine: its lower front corner is cut off at a slant; small dark latches hold it
    path([(6.90,3.36),(6.90,2.73),(7.98,2.31),(8.49,2.31),(8.49,3.05),(8.40,3.20),(6.90,3.20)],.0075,.62); path([(8.08,3.20),(8.08,2.31)],.0075,.60); path([(7.40,3.12),(7.40,2.63)],.0075,.41); path([(7.40,2.63),(7.58,2.56)],.0075,.33)
    q.line(X_-6.78,.0045,.35,LINE,V_>2.85); path([(6.40,2.74),(6.62,3.02),(6.90,3.02)],.0075,.33); path([(7.0,3.40),(8.05,3.40)],.0075,.31); q.line(X_-8.49,.0045,.42,LINE,V_<2.31)
    for x,v,a,b in((7.95,3.27,.115,.032),(8.20,3.07,.115,.032),(7.02,2.80,.115,.032),(7.25,2.71,.030,.125),(7.98,2.73,.115,.032),(8.23,2.71,.115,.032),(7.84,2.48,.030,.125),(8.24,2.36,.115,.032),(6.73,3.02,.030,.125),(6.43,2.77,.032,.13),(8.62,2.44,.10,.028)): latch(x,v,a,b)
    latch(7.53,2.78,.11,.06,(128,126,116),.8); latch(7.57,2.93,.022,.022); latch(7.58,2.64,.022,.022)
    for k in range(4): latch(8.188+.028*k,2.50,.016,.11) # a small grille
    q.fill(np.hypot(X_-7.67,A-up(7.67,2.29))-.034,(200,200,198)); q.fill(np.hypot(X_-7.67,A-up(7.67,2.29))-.022,(48,48,49)); latch(7.64,3.53,.13,.05,(120,112,92),.7)
    path([(10.585,2.00),(10.585,2.225),(11.49,2.315),(11.40,2.08)],.0075,.62); path([(8.66,1.985),(8.66,2.10),(9.88,2.035)],.0075,.25); path([(9.88,2.035),(10.585,2.045)],.0075,.45); path([(9.88,2.035),(9.88,1.99)],.0075,.40) # the outlines of the doors of the wheels
    path([(10.92,3.10),(11.28,3.00),(11.70,2.93),(12.06,2.87),(12.44,2.79)],.0075,.62); latch(11.93,2.94,.05,.034,(52,51,50),.95); q.fill(np.hypot(X_-11.30,A-up(11.30,3.09))-.034,(214,213,208),.9); q.line(X_-12.56,.006,.60); path([(10.73,3.26),(10.73,3.05)],.0075,.55)
    hb=np.interp(X_,WB[0],WB[1]); q.fill(np.maximum.reduce([hb-np.interp(X_,[9.76,10.0,10.3,10.58,10.66,10.72],[-.02,.03,.065,.075,.15,.16])-V_,V_-hb-np.interp(X_,[9.76,10.2,10.6,10.72],[.15,.08,.015,0]),9.76-X_,X_-10.72]),(46,45,44),.92) # the dark slot between the engine and the flap
    for x,y in((.985,.13),(2.205,.13),(2.91,.14)): q.line(q.x-x,.006,.5,LINE,q.y<y) # where the doors of the wheels meet, underneath
    if n=='engRO': q.door(4.15,4.51,.30,.55,.03,.006,.35); # the fuel panel is in the right engine; photos hardly show it
for n in('wingLT','wingRT','wingLB','wingRB'):
    r,c,a,b=texels(n); z=a; x=b+PL[n][4]
    def ln(d,w=.006,k=.55,where=True): mix(r,c,np.where(where,stroke(d,w)*k*FAINT,0),LINE)
    te=3.265-(np.clip(z,4.35,99)-4.35)*.0587; le=.756+(np.clip(z,5.1,99)-5.1)*.0925; hng=np.where(z<3.43,2.30,2.40)
    if n[-1]=='T': # where one may walk, between the engine and the first spoiler, the wing is a shade greyer (measured on two photos)
        d=np.maximum.reduce([4.36-z,z-6.20,(le+.44)-x,x-2.165]); mix(r,c,np.clip(.5-d/.012,0,1)*.8,(213,215,219))
    ln(x-hng,.009,.7,(z<10.17)&(n[-1]=='T')); ln(x-2.12,.009,.7,(z<3.5)&(n[-1]=='B')); ln(z-10.17,.009,.7,x>1.95); ln(x-2.245,.009,.7,(z>10.17)&(z<12.9))
    ln(x-(le+.42),.004,.35,z>4.4)
    for zz in(5.06,6.5,8.0,9.5,11.0,12.5): ln(z-zz,.004,.32,(x<2.2))
    if n[-1]=='T':
        for z0,z1 in((6.58,8.365),(8.375,10.165)): ln(ring(x,z,2.17,2.39,z0,z1,.01),.006,.6)
        ln(ring(x,z,2.16,2.38,1.55,3.25,.01),.006,.55); ln(ring(x,z,1.62,1.84,9.46,9.70,.10),.005,.6) # the fuel cap
for n in('tailLT','tailRT','tailLB','tailRB'):
    r,c,a,b=texels(n); z=a; x=b+PL[n][4]
    def ln(d,w=.006,k=.55,where=True): mix(r,c,np.where(where,stroke(d,w)*k*FAINT,0),LINE)
    x=x+FWD['tail']; ln(x-13.36,.010,.72,(z<3.56)&(z>.12)); ln(x-13.985,.007,.6,z<3.55) # its horn's slot is a piece of its own (extras.py)
    for zz in(1.2,2.45): ln(z-zz,.004,.35,x<13.3)
for n in('fairL','fairR'): # the skin over the body: three shallow round covers on each side of its front (measured on three photos)
    r,c,a,b=texels(n); T=XYZ[r,c]; sg=1 if n=='fairL' else -1; k_=SEEN[r,c]&(T[...,0]<1.2)&(T[...,1]>.9); w=T[k_]
    for S_,H_,z_,R_ in((7.45,3.10,.71,.082),(7.77,3.17,.76,.080),(8.13,3.27,.84,.074)): p=w[np.argmin(np.linalg.norm(w-[S_-7.675,H_-1.86,sg*z_],axis=1))]; d=np.linalg.norm(T-p,axis=-1)-R_; mix(r,c,np.clip((.0035-abs(d))/.012+.42,0,1)*.42*SEEN[r,c],LINE)
Image.fromarray(o.round().clip(0,255).astype('u1')).save(H+'dev/dh8a/Default.png'); print('picture',PX,PY)
