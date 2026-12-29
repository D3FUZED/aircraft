# shape.py: the forms of the PC-24, measured on the source and made smooth (used by prep.py, paint.py and lamps.py; not run by itself).
# The source is coarse and has creases, gaps and holes, so nothing of its mesh is used: rays measure where its skin is, and a smooth surface is laid through those places.
# Axes of the source: x back, y up, z left, metres.
import os,sys,math,bpy,numpy as np
from mathutils.bvhtree import BVHTree
from scipy import sparse
from scipy.sparse.linalg import spsolve
from scipy.interpolate import RectBivariateSpline
HERE=os.path.dirname(os.path.abspath(__file__)); W4=os.path.dirname(os.path.dirname(HERE)); sys.path[:0]=[W4]
from acn import parse
A,_=parse('/work/originals/flightgear/fgaddon/Aircraft/Pilatus-PC-24/Models/pc24.ac'); SRC={o['name']:o for o in A}
def soup(names):
    V=[];F=[]
    for n in names:
        o=SRC[n]; b=len(V); V+=[tuple(v) for v in o['V']]
        for a,m,r in o['S']:
            for k in range(1,len(r)-1): F.append((b+r[0][0],b+r[k][0],b+r[k+1][0]))
    return BVHTree.FromPolygons(V,F)
# ---- the body: how far the skin is from a middle line, for every place along it and every direction (0 up, 90 left, 180 down; the right side is its mirror)
X0,X1=-8.408,6.93; NT=91; TH=np.radians(np.linspace(0,180,NT)); U=np.arange(0,math.sqrt(X1-X0)+1e-6,.0125); U=U*math.sqrt(X1-X0)/U[-1]; XS=X0+U**2
MID=([-8.41,-7.6,-6.5,-5,-3.5,2,4,6.8],[-1.12,-.98,-.72,-.5,-.47,-.42,-.25,.0])
from scipy.interpolate import PchipInterpolator
yc=PchipInterpolator(*MID)
def body():
    f=W4+'/xml/pc24_body.npz'
    if os.path.exists(f) and os.path.getmtime(f)>os.path.getmtime(__file__): return np.load(f)['R']
    T=soup(['fuselage','porteA','porteB','vitres']); R=np.zeros((len(XS),NT)); WT=np.zeros_like(R)
    for i,x in enumerate(XS):
        x=min(max(x,X0+1e-3),X1-1e-3); c=float(yc(x)); wing=-2.15<x<1.3
        for j,t in enumerate(TH):
            v=[]
            for s in(1,-1):
                d=(0,math.cos(t),s*math.sin(t)); h=T.ray_cast((x,c+3.2*d[1],3.2*d[2]),(0,-d[1],-d[2]),3.2)
                if h[0]: v.append(3.2-h[3])
            if not v: continue
            a=math.degrees(t); y=c+max(v)*math.cos(t)
            if x>1.95 and a<30 and max(v)*math.sin(t)<.02+.13*min(1,max(0,x-1.9)): continue # the fin stands here
            if x>1.95 and a<8+18*min(1,max(0,(x-1.95)/2))+22*min(1,max(0,(x-4.4)/2)): continue
            if x>3.6 and a>174: continue # the fin under the tail
            if 2.4<x<5.35 and abs(y+.02)<.24: continue # what holds the engines
            if -8.1<x<-6.4 and a>138: continue # the well of the nose wheel
            if x<-4.8 and len(v)<2: continue
            R[i,j]=sum(v)/len(v); WT[i,j]=1 if x<6.2 else .2
    n,m=R.shape; I=lambda i,j:i*m+j; rows=[];cols=[];vals=[];b=[];k=0
    def eq(q,w,r=0.):
        nonlocal k
        for c,v in q: rows.append(k); cols.append(c); vals.append(v*w)
        b.append(r*w); k+=1
    for i in range(n):
        for j in range(m):
            if WT[i,j]: eq([(I(i,j),1)],WT[i,j],R[i,j])
            low=min(1,max(0,(j*2-88)/14))*min(1,max(0,(XS[i]+4.6)/.6)); kx,kt=2.2+12*low,1.6+1.2*low; tail=min(1,max(0,(XS[i]-4)/1.2))*min(1,max(0,(110-j*2)/40)); kx+=14*tail; kt+=5*tail # the bulge under the wing is where the source is roughest
            if 0<i<n-1: eq([(I(i-1,j),1),(I(i,j),-2),(I(i+1,j),1)],kx)
            a,c=abs(j-1),m-1-abs(m-1-(j+1)); eq([(I(i,a),1),(I(i,j),-2),(I(i,c),1)],kt)
            if i<n-1 and j<m-1: eq([(I(i,j),1),(I(i+1,j),-1),(I(i,j+1),-1),(I(i+1,j+1),1)],1.2)
    for j in range(m): eq([(I(0,j),1)],30,.0)
    M=sparse.csr_matrix((vals,(rows,cols)),(k,n*m)); S=spsolve((M.T@M).tocsc(),M.T@np.array(b)).reshape(n,m); d=np.abs(S-R)[WT>0]; print('body: skin laid through',int((WT>0).sum()),'places, off by',np.percentile(d,[50,90,99,100]).round(4))
    np.savez(f,R=S,W=WT,R0=R); return S
RB=body()
_i=int(np.argmin(abs(U-.45))); _a,_b=RB[_i],np.gradient(RB,U,axis=0)[_i-2:_i+3].mean(0); _u=U[:_i,None]; RB=np.concatenate([(3*_a/U[_i]-_b)/2*_u+(_b/U[_i]**2-_a/U[_i]**3)/2*_u**3,RB[_i:]]) # the source comes to a wedge at the very tip; the real nose is a blunt dome, so its first 20 cm are one that runs smoothly into the rest
# Two things that the source has wrong, after the maker's straight side picture: its panes lie 3 cm too deep in front, so the outline from the nose to the roof had a dent; and the side pane is sunk by a centimetre against the posts beside it. The crown also stays level further back
_dx=PchipInterpolator([.0,.25,1.2,1.45,1.70,1.95,2.45,2.62,2.80,3.05,3.25,3.6,9.4,10.0,10.4,10.7,11.4,16.],[0,.012,.012,.012,.026,.030,.031,.014,-.006,-.006,.004,0,0,.008,.020,.022,0,0]); _st=lambda q:(lambda t:t*t*(3-2*t))(np.clip(q,0,1)); _D=np.degrees(TH)
for _j,_x in enumerate(XS):
    _s=_x-X0; RB[_j]+=float(_dx(min(_s,16.)))*_st((64-_D)/(34 if _s<5 else 50))
    _k=float(_st((_s-2.25)/.35)*_st((3.6-_s)/.35))
    if _k>0: _q=[int(np.argmin(abs(_D-d))) for d in(26,34,42,78,84,92)]; _f=np.polyval(np.polyfit(_D[_q],RB[_j][_q],3),_D); _w=_st((_D-40)/8)*_st((80-_D)/8)*_k; RB[_j]=RB[_j]*(1-_w)+np.maximum(RB[_j],_f)*_w
_p=8; _R=np.concatenate([RB[:,_p:0:-1],RB,RB[:,-2:-2-_p:-1]],1); _T=np.concatenate([-TH[_p:0:-1],TH,2*math.pi-TH[-2:-2-_p:-1]]); _S=RectBivariateSpline(U,_T,_R,s=0)
def skin(x,t): # place and direction outwards of the body's skin. t: 0 up, pi/2 left, pi down, negative on the right
    x=np.asarray(x,float); t=np.asarray(t,float); sg=np.where(t<0,-1.,1.); t=np.abs(t); u=np.sqrt(np.clip(x-X0,1e-9,None)); r=_S.ev(u,t); ru=_S.ev(u,t,dx=1); rt=_S.ev(u,t,dy=1); c=yc(x); cx=yc.derivative()(x); s_,c_=np.sin(t),np.cos(t); xu=2*u
    P=np.stack([x+0*r,c+r*c_,sg*r*s_],-1); a=np.stack([xu,cx*xu+ru*c_,ru*s_],-1); b=np.stack([0*r,rt*c_-r*s_,rt*s_+r*c_],-1); n=np.cross(b,a); n/=np.maximum(1e-12,np.linalg.norm(n,axis=-1,keepdims=True)); n[...,2]*=sg
    return P,n
def at(x,y,side=1): # direction t at which the skin at x has the height y, on one side
    x,y=np.broadcast_arrays(np.asarray(x,float),np.asarray(y,float)); lo=np.full(x.shape,math.radians(25)); hi=np.full(x.shape,math.radians(172))
    for _ in range(40): m=(lo+hi)/2; h=skin(x,m)[0][...,1]>y; lo=np.where(h,m,lo); hi=np.where(h,hi,m)
    return side*(lo+hi)/2
# ---- a smooth sheet through scattered heights: grid of values, weights, how stiff it is along both ways
def sheet(Z,Wt,ka,kb,fix=(),ring=False): # fix: [(i,j as numbers with a fraction, value, weight)]
    n,m=Z.shape; rows=[];cols=[];vals=[];b=[];k=0; I=lambda i,j:i*m+(j%m if ring else j)
    def eq(q,w,r=0.):
        nonlocal k
        for c,v in q: rows.append(k); cols.append(c); vals.append(v*w)
        b.append(r*w); k+=1
    for i in range(n):
        for j in range(m):
            if Wt[i,j]>0: eq([(I(i,j),1)],Wt[i,j],Z[i,j])
            if 0<i<n-1: eq([(I(i-1,j),1),(I(i,j),-2),(I(i+1,j),1)],ka)
            if ring or 0<j<m-1: eq([(I(i,j-1),1),(I(i,j),-2),(I(i,j+1),1)],kb)
            if i<n-1 and (ring or j<m-1): eq([(I(i,j),1),(I(i+1,j),-1),(I(i,j+1),-1),(I(i+1,j+1),1)],(ka*kb)**.5)
    for i,j,v,w in fix: a,c=int(min(i,n-2)),int(min(j,m-2)); f,g=i-a,j-c; eq([(I(a,c),(1-f)*(1-g)),(I(a+1,c),f*(1-g)),(I(a,c+1),(1-f)*g),(I(a+1,c+1),f*g)],w,v)
    M=sparse.csr_matrix((vals,(rows,cols)),(k,n*m)); return spsolve((M.T@M).tocsc(),M.T@np.array(b)).reshape(n,m)
# ---- fin, the ridge in front of it and the bullet on its top: half its thickness, squared, for every place seen from the side. Squared, because then a round edge is a straight slope
# The outline is read off the maker's straight side picture (s from the nose tip = x + 8.408). _SRC is the top of the source, so that its thickness is looked up at the matching height
_SRC=[(2.22,.668),(2.5,.699),(3,.747),(3.5,.794),(3.9,.832),(4.1,.873),(4.25,.920),(4.35,.970),(4.45,1.056),(4.55,1.163),(4.8,1.431),(5.2,1.861),(5.5,2.177),(5.7,2.384),(5.8,2.488),(5.88,2.562),(5.96,2.620),(6.06,2.663),(6.2,2.689),(6.4,2.696),(7,2.696),(7.6,2.695),(8.2,2.694),(8.34,2.690),(8.385,2.665)]
FIN_TOP=[(2.395,.692),(2.62,.738),(2.89,.770),(3.29,.809),(3.69,.854),(4.0,.886),(4.18,.912),(4.29,.945),(4.39,1.005),(4.49,1.094),(4.69,1.312),(5.09,1.732),(5.49,2.151),(5.69,2.363),(5.79,2.464),(5.89,2.553),(5.96,2.605),(6.04,2.652),(6.14,2.692),(6.26,2.714),(6.42,2.720),(6.75,2.720),(7.10,2.711),(7.5,2.691),(7.9,2.663),(8.28,2.626),(8.335,2.618),(8.362,2.609),(8.381,2.594)]
FIN_END=[(8.389,2.572),(8.386,2.545),(8.374,2.513),(8.355,2.482),(8.330,2.452),(8.300,2.423),(8.262,2.396),(8.22,2.372)]; FIN_LOW=[(7.95,2.300),(7.768,2.246)]; FIN_REAR=[(7.735,2.185),(7.683,2.076),(7.60,1.898),(7.14,.990),(6.72,.160)]
CAP=[(8.345,2.70),(8.300,2.590),(8.268,2.500),(8.240,2.420),(8.205,2.30)] # in front of this line the bullet is painted, behind it is the clear cap with the lamps
BULLET=dict(x=[5.55,5.8,6.05,6.35,7.3,7.7,8.1,8.40],w=[.06,.105,.138,.150,.146,.128,.098,.072],lx=[5.5,6.2,6.64,7.0,7.29,7.61,7.77,7.95,8.22,8.40],low=[2.02,2.04,2.076,2.106,2.155,2.209,2.246,2.300,2.372,2.45]) # the round body on top of the fin: half its width and its lower edge
_BL,_BW=PchipInterpolator(BULLET['lx'],BULLET['low']),PchipInterpolator(BULLET['x'],BULLET['w'])
def roof(x): return skin(x,0*np.asarray(x,float))[0][...,1]
FIN_BASE=[(x,float(roof(x))-(.10 if x<6.5 else .06)) for x in(6.68,6.4,6,5.5,5,4.5,4,3.5,3,2.6,2.33)]; FIN_RAMP=[(2.200,.36),(2.200,.43),(2.187,.500)]; FIN_MOUTH=[(2.187+.208*k,.500+.192*k) for k in(.04,.12,.25,.40,.55,.70,.83,.93,1.)] # the ridge begins with a low scoop: its lip leans back and stands 6 cm above the body; what leads up to it is laid in front of it in prep.py
FIN_OUT=np.array(FIN_TOP+FIN_END+FIN_LOW+FIN_REAR+FIN_BASE+FIN_RAMP+FIN_MOUTH)
def inside(P,O): # places inside an outline
    P=np.asarray(P,float); x,y=P[...,0],P[...,1]; r=np.zeros(x.shape,bool); O=np.asarray(O,float)
    for (a,b),(c,d) in zip(O,np.roll(O,-1,0)): r^=((b>y)!=(d>y))&(x<(c-a)*(y-b)/np.where(d==b,1e-12,d-b)+a)
    return r
def edge(P,O,closed=True): # distance to a line of points
    P=np.asarray(P,float); O=np.asarray(O,float); A_,B_=(O,np.roll(O,-1,0)) if closed else (O[:-1],O[1:]); r=np.full(P.shape[:-1],9e9)
    for a,b in zip(A_,B_): d=b-a; t=np.clip(((P-a)@d)/max(1e-12,d@d),0,1)[...,None]; r=np.minimum(r,np.linalg.norm(P-a-t*d,axis=-1))
    return r
def walk(O,step,closed=False): # the same line with a point every `step` metres; corners stay
    O=[np.array(p,float) for p in O]; R=[O[0]]
    for a,b in zip(O,O[1:]+([O[0]] if closed else [])): n=max(1,int(round(np.linalg.norm(b-a)/step))); R+=[a+(b-a)*k/n for k in range(1,n+1)]
    return np.array(R[:-1] if closed else R)
FX=np.arange(2.05,8.56,.05); FY=np.arange(.10,2.82,.04)
def _fin():
    T=soup(['fuselage','direction']); X,Y=np.meshgrid(FX,FY,indexing='ij'); top=np.interp(X,*zip(*FIN_TOP)); src=np.interp(X,*zip(*_SRC)); b0=np.where(X<4.6,roof(X),1.5); YS=Y+(src-top)*np.clip((Y-b0)/np.maximum(.1,top-b0),0,1); Z=np.zeros(X.shape); Wt=np.zeros(X.shape); P=np.stack([X,Y],-1); ok=inside(P,FIN_OUT); e=edge(P,FIN_OUT)
    for i,j in zip(*np.nonzero(ok)):
        h=T.ray_cast((X[i,j],YS[i,j],3),(0,0,-1),3.001)
        if not h[0]: continue
        w=h[0][2]
        if Y[i,j]>2.05 and X[i,j]>5.9: w=min(w,.10) # the bullet is laid over it below
        if Y[i,j]<float(roof(X[i,j]))+.10 : w=min(w,.17)
        Z[i,j]=w*w; Wt[i,j]=1 if e[i,j]>.03 else .3
    fix=[((x-FX[0])/.05,(y-FY[0])/.04,0.,6.) for x,y in walk(FIN_TOP+FIN_END+FIN_LOW+FIN_REAR,.03)]
    for _ in range(3): G=sheet(Z,Wt,2.4,2.4,fix); d=np.sqrt(np.maximum(G,0))-np.sqrt(Z); Wt=np.where((Wt>0)&(np.abs(d)>.012)&(d>0),.05,Wt) # places in the slot in front of the rudder
    d=np.abs(d)[Wt>.5]; print('fin: off by',np.percentile(d,[50,90,99]).round(4)); return G
_G=None
def _soft(a,b,k): return (a+b+np.sqrt((a-b)**2+k**2))/2 # the larger of two, without a corner
def _bullet(x,y): # half thickness, squared, of the round body on the fin's top; it ends round
    x=np.asarray(x,float); y=np.asarray(y,float); t=np.interp(x,*zip(*FIN_TOP)); t=np.where(x>8.382,2.595,t); l=_BL(np.clip(x,5.5,8.40)); w=_BW(np.clip(x,5.55,8.40)); m,h=(t+l)/2,(t-l)/2; v=np.clip(np.abs((y-m)/np.maximum(h,1e-3)),0,1.4); g=w*w*np.sign(1-v**2.3)*np.abs(1-v**2.3)**.87
    e=edge(np.stack([x,y],-1),np.array(FIN_TOP[-3:]+FIN_END),False); r=np.clip(e/.045,0,1); return np.where(x>8.1,g*(1-(1-r)**2),g)*np.clip((x-5.45)/.35,0,1)
def _g(x,y): # half the thickness, squared; the ridge gets its round back and the oval at its front, which the source has not
    g=_G.ev(x,y); P=np.stack([x,y],-1); tx_,ty_=zip(*FIN_TOP); c=np.interp(x,tx_[:8],ty_[:8])-.150; f=np.clip((x-2.9)/1.1,0,1); f=1-f*f*(3-2*f); e=.108**2*(1-np.clip((y-c)/.150,0,1.3)**2)*f; k=1e-3*np.clip(e/.004,0,1); g=np.where(x<4.05,(g+e+np.sqrt((g-e)**2+k**2))/2,g)
    near=x<2.75; a=np.array(FIN_MOUTH[-1])-np.array(FIN_RAMP[-1]); s=((P-np.array(FIN_RAMP[-1]))@a)/(a@a); d=((P-np.array(FIN_RAMP[-1]))@np.array([a[1],-a[0]]))/np.linalg.norm(a); o=np.clip(1-np.clip((s-.30)/.70,0,1)**2.2,0,1)*np.where(s<.30,1-.35*np.clip((.14-s)/.14,0,1)**2,1)*.082**2; q=np.clip(d/.40,0,1); q=q*q*(3-2*q); g=np.where(near,o*(1-q)+g*q,g) # its mouth is a rounded triangle, wide below
    b=_bullet(x,y); g=np.where(x>5.45,_soft(g,b,1.2e-3*np.clip(b/.004,0,1)),g)
    r=roof(np.clip(x,X0+1,X1)); z=np.clip(1-(y-(r-.045))/np.where(x<4.2,.105,.16),0,1); am=np.interp(x,[2.15,2.6,4.2,5.0,6.3,6.75],[.055,.085,.095,.085,.07,.03]); h=np.sqrt(np.maximum(g,0))+am*z*z; return np.where(z>0,h*h,g) # its foot spreads over the body
def fin(x,y,flat=False): # half the thickness of the fin and the direction of its left side
    global _G
    if _G is None: _G=RectBivariateSpline(FX,FY,_fin(),s=0)
    x,y=np.broadcast_arrays(np.asarray(x,float),np.asarray(y,float)); e=.006; h=np.sqrt(np.maximum(_g(x,y),0)); n=np.stack([-(_g(x+e,y)-_g(x-e,y))/(4*e),-(_g(x,y+e)-_g(x,y-e))/(4*e),np.maximum(h,1e-4)],-1); return h,n/np.maximum(1e-9,np.linalg.norm(n,axis=-1,keepdims=True))
# ---- wing sections: a round front edge and a smooth back, as a sum of a few curves (c from 0 front to 1 back, in parts of the chord)
from math import comb
def _cst(c,n): return np.stack([np.sqrt(np.maximum(c,0))*(1-c)*comb(n,i)*c**i*(1-c)**(n-i) for i in range(n+1)],-1)
def _section(T,z,x0,x1,y0,y1,skip=(),n=4):
    c=np.concatenate([np.linspace(.004,.06,16),np.linspace(.07,.985,80)]); r=[]
    for s in(1,-1):
        A_=[];B_=[]
        for q in c:
            h=T.ray_cast((x0+(x1-x0)*q,s*3,z),(0,-s,0),9)
            if h[0] and not any(a<q<b for a,b in skip): A_.append(_cst(np.array(q),n)); B_.append((h[0][1]-(y0+(y1-y0)*q))/(x1-x0))
        A_,B_=np.array(A_),np.array(B_); w=np.ones(len(B_))
        for _ in range(6): a=np.linalg.lstsq(A_*w[:,None],B_*w,rcond=None)[0]; d=np.abs(A_@a-B_); w=1/(1+(d/.003)**2) # gaps count for nothing
        r.append(a)
    return np.array(r)
XLE=lambda z:np.where(z<2.7,-1.93+(z-1.05)*.4186,np.where(z>3.7,-.905+(z-3.7)*.2515,0))
def xle(z): # front edge of the wing; the kink is rounded
    z=np.asarray(z,float); a=-1.93+(z-1.05)*.4186; b=-1.03+(z-3.2)*.2515; t=np.clip((z-2.7)/1.,0,1); return np.where(z<=2.7,a,np.where(z>=3.7,b,a+(b-a)*0+(-.1671)*.5*t*t))
def xte(z): z=np.asarray(z,float); return .84+(z-1.05)*.0417+.10*np.clip((z-8.16)/.34,0,1)**2.2 # the tip ends in a point that sweeps back
yle=lambda z:-1.5115+.0817*(np.asarray(z,float)-1.05); yte=lambda z:-1.592+.0880*(np.asarray(z,float)-1.05)
HALF=8.50
def _wing():
    T=soup(['ailes','aileronG','voletG1','voletG2','intvoletG2','freinG1','freinG2','freinG3']); zs=[1.6,2.3,3.2,4.2,5.2,6.2,7.2,8.0]; A_=[]
    for z in zs: A_.append(_section(T,z,float(xle(z)),float(xte(z)),float(yle(z)),float(yte(z)),[(.55,.75)] if z>6.2 else [(.3,.45),(.55,.75)]))
    A_=np.array(A_); return np.array([[np.polyfit(zs,A_[:,s,i],2) for i in range(5)] for s in(0,1)])
_WC=None
_tip=PchipInterpolator([8.10,8.16,8.24,8.30,8.34,8.38,8.42,8.46,8.485,8.50],[0,.006,.028,.075,.175,.360,.57,.77,.90,.985]) # how far back the front edge has gone at the raked tip, in parts of the chord
def wing(c,z,low): # place on the wing's skin: c from the front edge (0) to the back edge (1)
    global _WC
    if _WC is None: _WC=_wing()
    c,z=np.broadcast_arrays(np.asarray(c,float),np.asarray(z,float)); zz=np.clip(z,1.0,8.2); x0,x1=xle(z),xte(z); L=x1-x0; t=np.where(z>8.10,_tip(np.clip(z,8.10,8.5)),0.); a=np.stack([np.polyval(_WC[1 if low else 0,i],zz) for i in range(5)],-1)
    q=t+(1-t)*c; y=(_cst(q,4)*a).sum(-1); m=0.
    if (t>0).any(): # the tip: the same skin, but it closes along the raked edge
        b=np.stack([np.polyval(_WC[0 if low else 1,i],zz) for i in range(5)],-1); o=(_cst(q,4)*b).sum(-1); mid=(y+o)/2; f=np.sqrt(np.clip(1-(1-np.clip(c/np.maximum(.02,.55*t+.02),0,1))**2,0,1)); y=np.where(t>0,mid+(y-mid)*f*np.clip((8.5-z)/.10,0,1)**.5,y)
    return np.stack([x0+L*q,yle(z)+(yte(z)-yle(z))*q+y*L+.065*np.clip((z-8.14)/.36,0,1)**2,z],-1) # and bends up
# ---- tailplane
def _tailwing():
    T=soup(['ailes2','profondeurG']); zs=[.4,1,1.6,2.2,2.8,3.05]; A_=np.array([_section(T,z,*_tx(z),2.302,2.262+.006*z,[(.44,.62)]) for z in zs]); return np.array([[np.polyfit(zs,A_[:,s,i],1) for i in range(5)] for s in(0,1)])
_tx=lambda z:(5.843+.4365*z,7.487+.1655*z) # the source
tx=lambda z:(5.933+.4365*np.asarray(z,float),7.577+.1655*np.asarray(z,float)+.05*np.clip((np.asarray(z,float)-3.14)/.26,0,1)**2)
_TC=None; _ttip=PchipInterpolator([3.10,3.22,3.28,3.32,3.345,3.365,3.38,3.392,3.40],[0,.004,.015,.04,.08,.155,.36,.70,.985])
def tail(c,z,low):
    global _TC
    if _TC is None: _TC=_tailwing()
    c,z=np.broadcast_arrays(np.asarray(c,float),np.asarray(z,float)); x0,x1=tx(z); L=x1-x0; t=np.where(z>3.10,_ttip(np.clip(z,3.10,3.40)),0.); zz=np.clip(z,.3,3.1); a=np.stack([np.polyval(_TC[1 if low else 0,i],zz) for i in range(5)],-1); q=t+(1-t)*c; y=(_cst(q,4)*a).sum(-1); b=np.stack([np.polyval(_TC[0 if low else 1,i],zz) for i in range(5)],-1); o=(_cst(q,4)*b).sum(-1); mid=(y+o)/2; f=np.sqrt(np.clip(1-(1-np.clip(c/np.maximum(.02,.5*t+.02),0,1))**2,0,1)); y=np.where(t>0,mid+(y-mid)*f*np.clip((3.40-z)/.09,0,1)**.5,y)
    return np.stack([x0+L*q,2.352+(-.04+.006*z)*q+y*L+.045*np.clip((z-3.08)/.32,0,1)**2,z],-1)
# ---- engine cover: how far its skin is from the middle, by place and by angle (0 away from the body, up is positive)
EY,EZ=-.02077,1.4588; NXS=np.arange(2.30,5.101,.05); NAS=np.radians(np.arange(-180,180,10))
_N=None
def _nac():
    T=soup(['moteurs']); Z=np.zeros((len(NXS),36)); Wt=np.zeros_like(Z)
    for i,x in enumerate(NXS):
        for j,a in enumerate(NAS):
            d=(0,math.sin(a),math.cos(a)); h=T.ray_cast((x,EY+d[1]*.9,EZ+d[2]*.9),(0,-d[1],-d[2]),.68)
            if h[0]: r=.9-h[3]; Z[i,j]=r; Wt[i,j]=1
    med=np.array([np.median(z[w>0]) if (w>0).any() else np.nan for z,w in zip(Z,Wt)]); Wt[(Z<med[:,None]*.86)]=0
    return sheet(Z,Wt,1.2,.9,ring=True)
def nacelle(x,a): # 8 cm further back than in the source, hangs a little lower, and gets narrow below towards its end
    global _N
    if _N is None: Z=_nac(); q=4; _N=RectBivariateSpline(NXS,np.concatenate([NAS[-q:]-2*math.pi,NAS,NAS[:q+1]+2*math.pi]),np.concatenate([Z[:,-q:],Z,Z[:,:q+1]],1),s=0)
    x,a=np.broadcast_arrays(np.asarray(x,float),(np.asarray(a,float)+math.pi)%(2*math.pi)-math.pi); u=np.interp(x,[2.35,3.40,5.18],[2.272,3.322,5.09]); r=_N.ev(np.clip(u,NXS[0],NXS[-1]),a); lo=np.clip(-np.sin(a),0,1); k=np.clip((x-3.7)/1.26,0,1.15); q=np.clip((x-2.46)/.5,0,1)
    return r*(1-.385*k**1.7*lo**1.6)+.030*q*q*(3-2*q)*(1-k.clip(0,1))*lo**1.3
_NY,_NX=[-.21,-.05,.02,.08,.137,.200,.235,.30],[4.962,4.958,4.972,5.020,5.072,5.142,5.168,5.176] # the pipe's rear edge, seen from the side, is a line like an S: height -> how far back
_NE=PchipInterpolator(_NY,_NX)
def NOZZLE(a):
    a=np.asarray(a,float); x=np.full(a.shape,5.06)
    for _ in range(40): x=.5*x+.5*_NE(np.clip(EY+nacelle(x,a)*np.sin(a),-.21,.30))
    return x
