# usage: paint.py   -> dev/pc12/pc12.png (body and fin) and dev/pc12/pc12w.png (wings and tailplane): a plain white PC-12, drawn from nothing. Every point of a picture knows its place on the aircraft, so all numbers here are metres of the source, like those in prep.py: x back, y up, z left. Run it after prep.py
import sys,numpy as np
from PIL import Image,ImageFilter
from scipy.spatial import cKDTree
H=(__import__('os').path.abspath(__file__).rsplit('/',4)[0]+'/w4/'); sys.path.insert(0,H); sys.path.insert(0,H+'dev/pc12')
from acn import parse
import sheet as SH
A,_=parse(H+'xml/pc12.ac'); WHITE=(241,242,243); BLACK=(25,26,29)
def faces(o): V=np.array(o['V'],float); V[:,0]=SH.unwarp(V[:,0]); r=np.array([[q[0] for q in s[2]] for s in o['S']]); u=np.array([[q[1:] for q in s[2]] for s in o['S']]); return V[r],u
def place(tex,W,Hh,pad=5): # position, direction and object of every point of a picture
    P=np.full((Hh,W,3),np.nan,'f4'); N=np.zeros((Hh,W,3),'f4'); O=np.zeros((Hh,W),'u1'); names=['']
    for o in A:
        if o['tex']!=tex: continue
        names.append(o['name']); T,U=faces(o); n=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]); n/=np.linalg.norm(n,axis=1)[:,None]+1e-12
        for p,u,m in zip(T,U,n):
            x,y=u[:,0]*W-.5,(1-u[:,1])*Hh-.5; d=(y[1]-y[2])*(x[0]-x[2])+(x[2]-x[1])*(y[0]-y[2])
            if abs(d)<1e-6: continue
            x0,x1,y0,y1=max(0,int(x.min())-1),min(W-1,int(x.max())+2),max(0,int(y.min())-1),min(Hh-1,int(y.max())+2); X,Y=np.meshgrid(np.arange(x0,x1+1),np.arange(y0,y1+1)); a=((y[1]-y[2])*(X-x[2])+(x[2]-x[1])*(Y-y[2]))/d; b=((y[2]-y[0])*(X-x[2])+(x[0]-x[2])*(Y-y[2]))/d; c=1-a-b
            h=np.array([np.hypot(x[1]-x[2],y[1]-y[2]),np.hypot(x[2]-x[0],y[2]-y[0]),np.hypot(x[0]-x[1],y[0]-y[1])])/abs(d); k=(a>-.8*h[0])&(b>-.8*h[1])&(c>-.8*h[2]); P[Y[k],X[k]]=a[k][:,None]*p[0]+b[k][:,None]*p[1]+c[k][:,None]*p[2]; N[Y[k],X[k]]=m; O[Y[k],X[k]]=len(names)-1
    return P,N,O,names
def edges(names): # the outlines of some objects, as points 4 mm apart
    R=[]
    for o in A:
        if o['name'] not in names: continue
        T,_=faces(o); E={}; k=lambda p:tuple(np.round(p,4))
        for t in T:
            for i in range(3): E[(k(t[i]),k(t[(i+1)%3]))]=1
        for a,b in E:
            if (b,a) not in E and a!=b: a_,b_=np.array(a),np.array(b); R.append(a_+(b_-a_)*np.linspace(0,1,max(2,int(np.linalg.norm(b_-a_)/.004)))[:,None])
    return cKDTree(np.concatenate(R))
def ends(names,ax,lo,hi,sg,ok=lambda T:T[:,0,0]>-99): # how far some objects reach to the back (sg 1) or to the front (-1), along another axis
    T=np.concatenate([faces(o)[0] for o in A if o['name'] in names]); T=T[ok(T)]; Q=np.linspace(lo,hi,48); F=[]
    for q in Q:
        X=[]
        for i in range(3): a,b=T[:,i],T[:,(i+1)%3]; k=(a[:,ax]-q)*(b[:,ax]-q)<0; t=(q-a[k,ax])/(b[k,ax]-a[k,ax]); X.append(a[k,0]+(b[k,0]-a[k,0])*t)
        X=np.concatenate(X); F.append((X*sg).max()*sg if len(X) else np.nan)
    F=np.array(F); g=~np.isnan(F); return lambda v:np.interp(v,Q[g],F[g])
RIM=np.load(H+'xml/pc12_rims.npz')
def outline(n): q=RIM[n]; return cKDTree(np.concatenate([a+(b-a)*np.linspace(0,1,max(2,int(np.linalg.norm(b-a)/.004)))[:,None] for a,b in zip(q,np.roll(q,-1,0))]))
class Pic:
    def __init__(s,tex,W,Hh): s.P,s.N,s.O,s.names=place(tex,W,Hh); s.ok=~np.isnan(s.P[...,0]); s.x,s.y,s.z=(np.where(s.ok,s.P[...,i],99.) for i in range(3)); s.a=np.empty((Hh,W,3),'f4'); s.a[:]=WHITE; s.tex=tex; s.fine=np.zeros((Hh,W),bool)
    def on(s,*n): return s.ok&np.isin(s.O,[s.names.index(q) for q in n if q in s.names])
    def mix(s,m,c,k): k=np.clip(np.where(m,k,0),0,1)[...,None]; s.a[:]=s.a*(1-k)+np.array(c,'f4')*k
    def line(s,m,d,w=.008,k=.42,c=(120,124,130)): s.mix(m,c,np.clip((w/2+.003-abs(d))/.005,0,1)*k)
    def far(s,m,tree,lim): d=np.full(m.shape,9.,'f4'); d[m]=tree.query(s.P[m],distance_upper_bound=lim)[0]; return np.where(np.isfinite(d),d,9.)
    def save(s):
        a=s.a.clip(0,255); ok=s.ok.copy() # colours run on a little past the edges. The breath of blur takes away what the 2.4 times smaller picture of the game can't show, or its lines get ripples and steps
        for _ in range(10):
            t=np.zeros_like(a); n=np.zeros(ok.shape,'f4')
            for dy,dx in((0,1),(0,-1),(1,0),(-1,0)): r=np.roll(ok,(dy,dx),(0,1)); t+=np.roll(a,(dy,dx),(0,1))*r[...,None]; n+=r
            f=~ok&(n>0); a[f]=t[f]/n[f][:,None]; ok|=f
        im=Image.fromarray(a.round().astype('u1')); so=im.filter(ImageFilter.GaussianBlur(1.25)); so.paste(im.filter(ImageFilter.GaussianBlur(.55)),(0,0),Image.fromarray((s.fine*255).astype('u1'))); so.save(H+'dev/pc12/'+s.tex); print(s.tex,a.shape,'used %.2f'%s.ok.mean())
def box(x,y,x0,x1,y0,y1,r): dx=abs(x-(x0+x1)/2)-(x1-x0)/2+r; dy=abs(y-(y0+y1)/2)-(y1-y0)/2+r; return np.hypot(np.maximum(dx,0),np.maximum(dy,0))-r+np.minimum(np.maximum(dx,dy),0)
seg=lambda v,a,b:(v>a)&(v<b)
# ---- body and fin
B=Pic('pc12.png',SH.W,SH.H); x,y,z=B.x,B.y,B.z; az=abs(z); L,R=B.ok&(z>=0),B.ok&(z<0); bod=B.on('skin','canopy','strip','doorL1','doorC1','geardoorFL','geardoorFR')&(B.O>0); fin=np.zeros_like(bod); fin[:int(SH.H-5.80*SH.K)]=True; fin&=B.ok; bod&=~fin; UPW=B.N[...,1]>.35; DOWN=B.N[...,1]<-.35
INK=(26,27,29); JOINT=(112,116,122)
# joints of the skin
for q,a,b in((-2.93,-.4,1.2),(-3.85,-.4,.9),(-1.46,-.4,1.6),(3.83,-.4,1.6),(4.89,-.2,1.6)): B.line(bod&seg(y,a,b),x-q,.006,.42,JOINT)
for m in(L,R):
    B.line(bod&m&seg(x,-3.85,-2.93),y-.352,.006,.48,JOINT)
    for q in(-3.12,-3.68): B.line(bod&m&seg(y,.325,.385),x-q,.006,.6,(92,96,102))
    m is R and B.line(bod&m&(y>-.3)&(y<.39),x-1.50,.006,.36,JOINT) # on the left the front edge of the cargo door is there
def scoop(m,x0,x1,v,h,small=0): # an air scoop sunk into the cowl: pointed in front, deeper and darker towards its upright back edge; the small ones are black. v = how far from its middle line
    t=np.clip((x-x0)/(x1-x0),0,1); d=np.maximum(abs(v)-(h/2*t+.001),x-x1); k=bod&m&seg(x,x0-.02,x1+.03); edge=np.clip((.002-d)/.004,0,1)
    B.mix(k,(172,175,179),edge*np.clip(t/.8,0,1)**1.3); B.mix(k,INK,edge*np.clip((x-(x1-(.030 if small else .022)))/.006,0,1)); B.line(k&(x<x1+.004)&(t>.12),d,.005,.55,(104,107,112)) # the floor of the ramp has the colour of the skin and lies in its own shade; only the slit at its end is black
scoop(L,-3.76,-3.47,y-.195,.110); scoop(R,-4.17,-3.88,y,.115) # the large ones low on both sides
scoop(L&UPW,-4.135,-4.040,z-.33,.065,1); scoop(R&UPW,-4.135,-4.040,z+.27,.065,1); scoop(UPW&(x<-3),-4.245,-4.155,z-.09,.065,1) # three on top in one row, just ahead of the seam
for m in(L,R): # under the root of each exhaust a narrow upright outlet, at the back of a small ramp
    k=bod&m&~UPW&seg(x,-4.3,-4.0); q=box(x-.18*(y-.30),y,-4.137,-4.112,.265,.335,.006); B.mix(k,(176,179,183),np.clip((x+4.215)/.08,0,1)*np.clip((.032-abs(y-.30))/.006,0,1)*(x<-4.12)*.75); B.mix(k,INK,np.clip((.002-q)/.004,0,1))
q=box(x,z,-3.31,-3.139,-.125,.125,.012); k=bod&DOWN&seg(x,-3.4,-3.0); B.mix(k,INK,np.clip((.002-q)/.004,0,1)); B.line(k,q-.022,.006,.5,JOINT) # the outlet in front of the doors of the nose wheel
for m in(L,R): q=(np.hypot((x+4.395)/.163,(y-.458)/.128)-1)*.143; B.mix(bod&m,(17,17,18),np.clip((.002-q)/.005,0,1)*(az>.22)); B.line(bod&m&(az>.22),q-.004,.005,.35,(120,122,126)) # the oval hole that each exhaust comes out of: a black ring as wide as two fingers shows in front of the pipe and over it
# the ribbed plate of bare metal under the door of the passengers: one steps on it
q=box(x,y,-1.269,-.619,-.062,.068,.012); k=bod&L; B.mix(k,(170,173,176),np.clip((.002-q)/.004,0,1)); u=((y+.062)/.0165)%1; B.mix(k&(q<-.010),(112,115,119),np.clip((.24-abs(u-.5))/.10,0,1)*.8); B.mix(k&(q<-.010),(214,216,218),np.clip((.16-abs(u-.02))/.08,0,1)*.6); B.line(k,q,.006,.7,(92,95,100))
# plates, ports and panels of the nose
q=np.hypot(x+3.055,y-.31); B.mix(bod&L,(214,216,218),np.clip((.066-q)/.004,0,1)); B.line(bod&L,q-.066,.006,.6,(96,99,104)); u=((x+3.055)/.0205+.5)%1; B.mix(bod&L,(38,40,43),np.clip((.054-q)/.004,0,1)*np.clip((.27-abs(u-.5))/.12,0,1)*(abs(x+3.055)<.052)) # a round grille with five upright slats
q=np.hypot(x+3.22,y-.005); B.mix(bod&R,(40,41,43),np.clip((.049-q)/.004,0,1)); B.mix(bod&R,(82,85,88),np.clip((.030-q)/.004,0,1)*.7); B.line(bod&R,q-.056,.006,.5,JOINT)
for a,b in((-2.779,-2.379),(-2.049,-1.649)): B.line(bod&L,box(x,y,a,b,-.262,-.085,.02),.006,.5,JOINT) # two doors for the mechanics, low on the left
for m,a,b in((L,-2.83,-2.63),(R,-2.70,-2.50)): B.line(bod&m&seg(x,a,b),y-.62,.004,.25,JOINT)
# rear panels
B.line(bod&R,box(x,y,3.09,3.82,-.20,.165,.02),.006,.42,JOINT); B.line(bod&R,box(x,y,3.09,3.82,1.165,1.40,.02),.006,.36,JOINT); B.line(bod&L,box(x,y,2.99,3.90,-.9,.34,.03),.006,.42,JOINT); q=box(x,y,4.016,4.126,.21,.29,.008); B.mix(bod&L,(74,77,82),np.clip((.002-q)/.004,0,1)); B.line(bod&L,q+.010,.004,.5,(128,131,136)); B.mix(bod&L,(52,55,60),np.clip((.012-np.hypot(x-4.225,y-.262))/.005,0,1)) # the hatch behind the cargo door, and the square plate over the front end of the left fin, with a dot behind it
t=np.tan(np.radians(12)); a,b=np.cos(np.radians(12)),np.sin(np.radians(12)); u=(x-5.126)*a+(y-.720)*b; v=-(x-5.126)*b+(y-.720)*a; q=box(u,v,-.195,.195,-.050,.050,.012) # the cooling outlet on the right: dark slats in the form of arrows that point forward, flush with the skin
g=((u-abs(v)*.9)/.050)%1; B.mix(bod&R,(34,36,39),np.clip((.002-q)/.004,0,1)*np.clip((.36-abs(g-.5))/.10,0,1))
for q in(4.71,): B.mix(bod,(58,61,66),np.clip((.022-np.hypot(x-q,y-.50))/.006,0,1)*.9)
B.mix(bod&R,(120,124,130),np.clip((.018-np.hypot(x+1.40,y-.62))/.006,0,1)*.7) # a port for the pressure of the air
# under the body behind the wing: two flat aerials, and the grille in front of the fins
k=bod&DOWN&(x>2.9); q=(np.hypot((x-3.256)/.135,z/.070)-1)*.09; B.mix(k,(216,211,190),np.clip((.002-q)/.004,0,1)); B.line(k,q,.006,.6,(122,122,116)); q=np.hypot(x-3.541,z)-.080; B.mix(k,(216,211,190),np.clip((.002-q)/.004,0,1)); B.line(k,q,.006,.6,(122,122,116))
q=box(x,z,4.461,4.741,-.215,.215,.012); B.mix(k,(150,152,155),np.clip((.002-q)/.004,0,1)); u=(z/.033)%1; B.mix(k&(q<-.012),(70,73,77),np.clip((.22-abs(u-.5))/.10,0,1)*.85); B.line(k,q,.007,.7,(92,95,100))
# doors
D1=outline('L1'); d=B.far(bod&L&seg(x,-1.35,-.5)&~(seg(y,-.062,.068)&seg(x,-1.24,-.63)),D1,.05); B.line(bod&L,d,.0065,.60,(84,87,92))
D2=outline('C1'); low=(y<.36)&(x<2.75); m=bod&L&seg(x,1.5,3.15); d=B.far(m&~low,D2,.05); B.line(m&~low,d,.0065,.60,(84,87,92))
from scipy.ndimage import distance_transform_edt as edt,binary_opening
o1=binary_opening(B.on('doorC1'),iterations=4); o2=binary_opening(B.on('skin'),iterations=4); d=np.maximum(edt(~o1),edt(~o2))/SH.K; B.line(m&low&seg(x,1.58,2.80),d*.8,.005,.50,(84,87,92)) # low down the tail of the wing's fairing belongs to the door: there the line runs where the two sheets meet
B.line(bod&R,box(x,y,.02,.54,.64,1.32,.09),.009,.75,(82,85,90)); B.mix(bod&R,(168,52,46),np.clip((.004-box(x,y,.235,.325,1.225,1.25,.01))/.005,0,1)*.9) # the way out over the wing and its handle
B.mix(bod&L,(150,153,158),np.clip((.004-box(x,y,-1.125,-.735,.440,.522,.03))/.006,0,1)*.75); B.mix(bod&L,(206,208,211),np.clip((.004-box(x,y,-1.105,-.80,.458,.504,.018))/.006,0,1)); B.mix(bod&L,(120,124,130),np.clip((.018-np.hypot(x+.885,y-.485))/.006,0,1)*.8)
S_=lambda a:MIDX-a+.05 # metres ahead of the middle of the aircraft -> x here
MIDX=1.691; t=np.clip((y-.25)/.27,0,1); q=np.minimum(np.hypot(x-2.352,y-.552)-.033,np.maximum(abs(x-2.340-.012*t)-(.0155-.004*t),np.maximum(.235-y,y-.55))); B.line(bod&L,q,.005,.55,(108,111,116)) # the handle of the cargo door: only its outline shows, round at the top with a long narrow neck
for a,u in((.02,1.66),(-.09,1.55),(-.60,1.43),(-1.10,1.39),(-1.18,1.65)): q=np.hypot(x-S_(a),y-u+1.2305); B.mix(bod&L,(206,208,211),np.clip((.020-q)/.004,0,1)); B.line(bod&L,q-.019,.005,.6,(120,123,128)); B.mix(bod&L,(48,50,54),np.clip((.0085-np.hypot(x-S_(a)-.004,y-u+1.2305-.002))/.004,0,1)) # five round covers of its latches
q=np.hypot(x-S_(-.73),y-1.78+1.2305); B.mix(bod&L,(52,55,60),np.clip((.011-q)/.004,0,1)); B.line(bod&L,q-.017,.004,.35) # and its key
D3=edges(['geardoorFL','geardoorFR']); m=bod&(y<-.2)&seg(x,-3.1,-1.55)&(az>.012); B.line(m,B.far(m,D3,.03),.009,.7,(78,81,86))
# a breath of soot behind the exhausts
for m in(L,R): B.mix(bod&m,(150,148,146),np.exp(-((y-.45+.02*(x+3.6))/.10)**2)*np.clip((x+3.98)/.25,0,1)*np.exp(-np.maximum(x+3.8,0)/.8)*.16)
# fin and rudder: the gap at the hinge, the joints, the ribs as rows of fine rivets
RIB=(150,153,158)
f=fin&B.on('skin'); r=fin&B.on('rudder'); XF=ends(['skin'],1,.75,2.70,1,lambda T:(T.mean(1)[:,0]>6.0)&(abs(T.mean(1)[:,2])<.2)&(T.mean(1)[:,1]>.6)); a_,b_=float(XF(1.3)),float(XF(2.3)); yy=np.where(y<20,y,1.); d=x-(a_+(b_-a_)*(yy-1.3)) # the back edge of the fin is straight
TR=np.concatenate([faces(o)[0] for o in A if o['name']=='rudder']); X_=TR.reshape(-1,3); X_=X_[X_[:,1]>2.4]; hull=sorted((round(float(p[0]),2),float(p[1])) for p in X_); hx=sorted({a for a,_ in hull}); hy=[max(b for a,b in hull if abs(a-q)<.03) for q in hx]; print('upper edge of the rudder',[(a,round(b,3)) for a,b in zip(hx,hy)][::4])
GAP=(24,25,28); LIP=lambda d:np.clip((d+.020)/.020,0,1)*.40; B.mix(f&seg(y,.9,2.62)&(d<.03),(120,124,130),LIP(d)); B.mix(r,GAP,np.clip((.032-d)/.005,0,1)); B.mix(r,(176,179,183),np.clip((.062-d)/.034,0,1)*.45) # the gap in front of the rudder, black and two fingers wide, and the shade on the round behind it
yt=np.interp(x,[a for a in hx],hy); B.mix(r&(y>2.45),GAP,np.clip((y-yt+.016)/.004,0,1)) # and the one over it
tx=lambda y:7.845+.4333*(np.clip(y,1.2,2.4)-1.40); q=box(x,y+.30*(x-8.17),8.090,8.245,2.340,2.374,.004); B.mix(r,GAP,np.clip((.002-q)/.004,0,1)) # the black slot at the upper end of the trim tab
B.line(r&seg(y,1.335,2.33),x-tx(y),.007,.65,(96,99,104))
for q in np.linspace(1.40,2.06,6): u=box(x-tx(y),y,-.012,.062,q-.030,q+.030,.004); B.mix(r,(222,224,226),np.clip((.002-u)/.003,0,1)*.8); B.line(r,u,.005,.5,(110,113,118)); B.mix(r&seg(x-tx(y),-.012,.062),(84,87,92),np.clip((.005-abs(y-q-.033))/.003,0,1)*.8) # the covers over its hinges, with a shade above them
def rivets(m,d,s,k=.42): B.mix(m,(136,140,146),np.clip((.0042-np.hypot(d,((s/.026)%1-.5)*.026))/.003,0,1)*k) # rows of small rivets: only the rudder has them
for q in(1.02,1.24,1.46,1.68,1.90,2.12,2.34): rivets(r&(d>.06)&(x<np.where(y>1.29,tx(y)-.02,9.)),y-q-.03*(x-7.4),x)
rivets(r&(d>.03)&(y<2.55),d-.085,y); rivets(r&seg(y,1.33,2.34),x-tx(y)+.028,y)
B.line(f&seg(y,1.36,2.02),x-6.42,.006,.45,JOINT); B.line(f,y-2.66,.006,.42,JOINT); B.line(f&(x<6.42),y-np.interp(x,[3.2,4,5,6,6.42],[1.54,1.535,1.48,1.40,1.385]),.006,.42,JOINT)
B.line(fin&B.on('bullet'),x-7.32,.006,.42,JOINT); B.mix(fin&B.on('bullet')&(x>8.885),(70,73,78),.5); B.save()
# ---- wings and tailplane
w=Pic('pc12w.png',SH.WW,SH.HW); x,y,z=w.x,w.y,w.z; az=abs(z); sk=w.on('skinw'); tip=w.on('wingtipw','radarpodw'); ail=w.on('aileronLw','aileronRw'); wg=sk|tip; top=w.N[...,1]>0; azc=np.where(az<20,az,0)
E1=ends(['skinw'],2,1.05,7.56,-1); E2=ends(['hstabw'],2,.35,2.3,-1); print('front edges',[round(float(E1(q)),3) for q in(1.05,1.2,3,5,7.4)],[round(float(E2(q)),3) for q in(.4,1.4,2.3)])
WGL=lambda m,c,dep,k:w.mix(m,(92,99,108),np.exp(-((c-.42*dep)/(.13*dep))**2)*k) # rubber shines: the bright sky as a soft line along it
SEAM=7.46; c=x-E1(azc); boot=wg&seg(az,.99,SEAM); depth=np.where(top,.150,.185)*np.interp(az,[1,7.2],[1.12,.86])
w.mix(boot,BLACK,np.clip((depth-c)/.004+.5,0,1)*np.clip((np.minimum(az-1.02,SEAM-az))/.004+.5,0,1)) # the black rubber on the front edge, from beside the body to the seam of the tip
WGL(boot&top&(c<depth),c,depth,.55)
for q in(3.05,4.98): w.line(boot&(c<depth),az-q,.008,.6,(92,94,98))
w.mix(boot&(((c<.105)&~top)|((c<.030)&top)),(222,224,226),np.clip((.050-abs(az-6.15))/.004+.5,0,1)) # the heated plate of the stall warning
w.line(wg,az-SEAM,.008,.62,(92,95,100)) # the seam of the tip
for q in(1.92,3.90,5.72): w.line(wg&(c>depth),az-q,.006,.34,JOINT)
fl=sk&seg(az,.95,5.675); xu,xl=1.4734-.10164*azc,1.0026-.0707*azc; w.line(fl&top,x-xu,.011,.75,(74,77,82)); w.line(fl&~top,x-xl,.011,.85,(58,61,66)); w.line(sk&(az>5.6)&(az<5.75)&(x>np.where(top,xu,xl)),az-5.677,.010,.75,(74,77,82)) # the gap round the flap
q=np.clip(azc,5.68,7.5); d=x-np.where(top,.6347-.0855*(q-5.8),.6025-.0698*(q-5.8)); m=seg(az,5.70,7.54); w.line(sk&m,d+.003,.011,.75,(74,77,82)); w.mix(ail&m,GAP,np.clip((-.004-d)/.008,0,1)) # the gap in front of the aileron: as thin as the one round the flap. The lower skin ends 3 cm before the upper one
w.line(sk&seg(az,1.05,7.55),x-(E1(azc)+.52*np.interp(az,[1,7.5],[1.12,.84])),.006,.34,JOINT)
for q in np.arange(1.40,7.3,.42): w.line(sk&(c>depth+.02),az-q,.004,.16,RIB)
m=wg&top; d=np.hypot(x-.211,az-5.46); w.line(m,d-.058,.009,.75,(78,81,86)); w.mix(m,(172,175,179),np.clip((.050-d)/.005,0,1)*.85); w.line(m&(d<.046),(x-.211)*.5+(az-5.46)*.87,.010,.6,(96,99,104)); w.mix(m,(96,99,104),np.clip((.012-np.hypot(x-.211,az-5.02))/.004,0,1)) # the filler of the tank, and the point for the earthing cable
m=wg&~top # drains and small screws under the tanks
for a,b in((.30,1.30),(.33,2.75),(.35,4.05),(.33,5.30),(.05,3.55),(.02,5.15)): w.mix(m,(120,123,128),np.clip((.011-np.hypot(x-a,az-b))/.004,0,1)*.8)
D5=edges(['geardoorLw','geardoorRw']); m=sk&~top&seg(x,-.05,.95)&seg(az,1.4,2.5); w.line(m,w.far(m,D5,.03),.009,.75,(74,77,82))
h=w.on('hstabw'); e=w.on('elevatorw'); c=x-np.where(az<20,E2(np.minimum(az,2.4)),0); m=h&seg(az,.22,2.36); w.mix(m,BLACK,np.clip((.115-c)/.004+.5,0,1)); w.line(m&(c<.115),az-1.3,.008,.6,(92,94,98))
XE=ends(['hstabw'],2,.30,2.47,1); d=x-XE(np.clip(azc,.30,2.47)); w.mix(h&seg(az,.2,2.6),(120,124,130),LIP(d)); w.mix(e&(az<2.2),GAP,np.clip((.013-d)/.005,0,1)); WGL(m&(c<.115)&(w.N[...,1]>0),c,.115,.55) # the gap in front of the elevator
for q in(.62,1.02,1.42,1.82): w.line((h&(c>.125))|e,az-q,.005,.24,RIB)
w.line(e&seg(az,.55,1.55),x-(8.40-.052*(azc-.6)),.006,.5,JOINT)
# ---- polished metal, painted as what it mirrors: the sky above, a dark line of trees and houses, the ground below. How high the mirrored place lies follows from the direction of the metal
def smoothed(names): # directions of the corners, without the edges between the flat faces
    S={}; T=[]
    for o in A:
        if o['name'] in names: t,u=faces(o); n=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]); T.append((t,u,n)); [S.__setitem__(tuple(np.round(p,3)),S.get(tuple(np.round(p,3)),0)+m) for q,m in zip(t,n) for p in q]
    return T,S
def mirror(n,bronze=0.,shade=None): # n: directions (x back, y up, z left)
    e=np.arcsin(np.clip(n[...,1],-1,1)); az_=np.arctan2(n[...,2],-n[...,0]); r=np.degrees(e)*2+3.5*np.sin(az_*3+.6)+2.2*np.sin(az_*7+2.); at=lambda *k:np.stack([np.interp(r,[a for a,_ in k],[c[i] for _,c in k]) for i in range(3)],-1)
    c=at((-180,(152,151,148)),(-120,(134,133,130)),(-60,(112,112,110)),(-22,(92,93,92)),(-9,(74,77,76)),(-4,(58,62,60)),(2,(64,69,68)),(5,(196,203,208)),(12,(234,238,241)),(40,(214,224,234)),(80,(168,190,214)),(130,(150,176,206)),(180,(186,204,222)))
    if bronze: g=c.mean(-1,keepdims=True)/255; c=(np.array([62,38,26])*(1-g)+np.array([252,206,164])*g)*1.0
    return c
def metal(names,bronze=0.,then=None):
    T,S=smoothed(names)
    for t,u,_ in T:
        for p,q in zip(t,u):
            X,Y=q[:,0]*SH.WW-.5,(1-q[:,1])*SH.HW-.5; d=(Y[1]-Y[2])*(X[0]-X[2])+(X[2]-X[1])*(Y[0]-Y[2])
            if abs(d)<1e-6: continue
            x0,x1,y0,y1=max(0,int(X.min())-2),min(SH.WW-1,int(X.max())+3),max(0,int(Y.min())-2),min(SH.HW-1,int(Y.max())+3); gx,gy=np.meshgrid(np.arange(x0,x1+1),np.arange(y0,y1+1)); a=((Y[1]-Y[2])*(gx-X[2])+(X[2]-X[1])*(gy-Y[2]))/d; b=((Y[2]-Y[0])*(gx-X[2])+(X[0]-X[2])*(gy-Y[2]))/d; k=(a>-.06)&(b>-.06)&(1-a-b>-.06)
            if not k.any(): k=(a>-.6)&(b>-.6)&(1-a-b>-.6)
            N=np.array([S[tuple(np.round(v,3))] for v in p]); N=N/np.linalg.norm(N,axis=1)[:,None]; n=a[k][:,None]*N[0]+b[k][:,None]*N[1]+(1-a[k]-b[k])[:,None]*N[2]; n/=np.linalg.norm(n,axis=1)[:,None]+1e-9; c=mirror(n,bronze); c=c if then is None else then(c,gx[k]/SH.KW,(SH.HW-gy[k]-.5)/SH.KW-SH.ROWS['metal']); w.a[gy[k],gx[k]]=c
metal(['spinner']); metal(['inletlip'],0,lambda c,u,v:c*np.array([1.,.965,.90])) # the lip gets a breath of gold from the heat that keeps it free of ice
metal(['radarcap'],0,lambda c,u,v:np.array([15,16,18])+c*np.array([.20,.21,.23])) # glossy black mirrors a little of the same
def heat(c,u,v): # the exhausts: bronze with long bright and dark lines along the pipe, darker towards the open end: brown, purple, blue
    g=c.mean(-1,keepdims=True)/255; a=(u-np.where(u<SH.MPIPE[1]-.05,*SH.MPIPE))*2*np.pi/.66; li=.5+.5*np.sin(a*5+1.1+1.3*np.sin(v*7))*np.sin(a*3+.4-2*v)+.22*np.sin(a*13+3*v); li=np.clip(li,0,1)[:,None]; c=(np.array([34,19,11])*(1-g)+np.array([218,160,104])*g)*(.52+.66*li); c=c+np.array([84,68,46])*np.clip(li-.78,0,1)*3*np.clip(g,0,1)
    t=np.clip((v-.24)/.26,0,1)[:,None]; e=np.array([54,34,40])*(1-t)+np.array([42,44,66])*t; return c*(1-.80*t)+(e*(.45+.9*li))*.80*t
metal(['exhaust'],0,heat)
# ---- the panes of the cockpit: a dark seal, a grey-black frame, on the windscreen the bright strips of the heating, and glass that mirrors the sky above and lets one guess at the seats
gx=(np.arange(SH.WW)+.5)/SH.KW-SH.GLASS[0]; gy=(SH.HW-np.arange(SH.HW)-.5)/SH.KW-SH.ROWS['metal']-.08-SH.GLASS[1]; GA,GX=np.meshgrid(gx,gy); sc=w.on('screenw'); PZ=np.load(H+'xml/pc12_panes.npz')
def inner(P,x,a): # how far inside the edge of a pane; outside less than 0
    d=np.full(x.shape,9.); s=np.zeros(x.shape,bool)
    for p,q in zip(P,np.roll(P,-1,0)):
        e=q-p; t=np.clip(((x-p[0])*e[0]+(a-p[1])*e[1])/(e@e+1e-12),0,1); d=np.minimum(d,np.hypot(x-p[0]-t*e[0],a-p[1]-t*e[1])); c=(p[1]>a)!=(q[1]>a); s^=c&(x<(q[0]-p[0])*(a-p[1])/(e[1] if abs(e[1])>1e-12 else 1)+p[0])
    return np.where(s,d,-d)
Y0,Y1=np.where(sc.any(1))[0][[0,-1]]; X0_,X1_=np.where(sc.any(0))[0][[0,-1]]; cut=(slice(Y0,Y1+1),slice(X0_,X1_+1)); gX,gA,ok=GX[cut],GA[cut],sc[cut]; col=np.empty(gX.shape+(3,)); col[:]=(34,36,39)
for i in range(5):
    P=PZ['p%d'%i]; d=inner(P,gX,gA); a0,a1=P[:,1].min(),P[:,1].max(); x0,x1=P[:,0].min(),P[:,0].max()
    if i<2: h=np.clip((gX-x0)/(x1-x0),0,1) # 0 at the foot of the windscreen, 1 at its top
    else: up_=gA if i>2 else np.pi*SH.R-gA; lo_=min(a0,a1) if i>2 else np.pi*SH.R-a1; h=np.clip((up_-lo_)/(a1-a0),0,1)
    g=np.array([36,43,52])*(1-h[...,None])+np.array([98,113,131])*h[...,None]; g=g+np.array([26,30,33])*np.clip(.5+.5*np.sin((gX*1.0+gA*.8)*9+i),0,1)[...,None]**3 # a slanting shine
    g=g-np.array([20,22,24])*np.exp(-((h-.10)/.16)**2)[...,None] # the hood over the instruments, or the dark side wall
    m=ok&(d>-.003)
    if i<2:
        q=((abs(gA-np.pi/2*SH.R)-.40)/.10)**2+((h-.55)/.24)**2; g=g+np.array([20,18,14])*np.clip(1.2-q,0,1)[...,None]**.8 # a head rest behind the glass, hardly more than a guess
    k=np.clip((d-.012)/.004,0,1)[...,None]; col=np.where(m[...,None],col*(1-k)+g*k,col); k=np.clip((.0035-abs(d-.0135))/.0025,0,1)[...,None]*(.45 if i<2 else .75); col=np.where(m[...,None],col*(1-k)+np.array([150,154,158])*k,col) # a thin bright line where the glass meets its seal
    if i<2:
        ac=abs(gA-np.pi/2*SH.R); e=np.array([[p,q] for p,q in zip(P,np.roll(P,-1,0))]); ds=np.full(gX.shape,9.)
        for p,q in e:
            v=q-p
            if abs(v[1])<.70*np.linalg.norm(v) and np.linalg.norm(v)>.06: t=np.clip(((gX-p[0])*v[0]+(gA-p[1])*v[1])/(v@v),0,1); ds=np.minimum(ds,np.hypot(gX-p[0]-t*v[0],gA-p[1]-t*v[1])) # only the edges that run up, not the foot and the top
        for at_,k_ in((.040,.75),(.056,.35)): k=np.clip((.0045-abs(ds-at_))/.003,0,1)*(d>.030)*k_; col=np.where((m&(k>0))[...,None],col*(1-k[...,None])+np.array([176,182,188])*k[...,None],col)
b=w.a[cut]; b[ok]=col[ok]; w.a[cut]=b; w.fine[cut]=True
# ---- the cabin windows: .275 x .36 m of glass with a fine dark seal, the pale frame of the inside behind it, sky and horizon in the glass
pn=w.on('pane','doorC1pane'); LX=(np.arange(SH.WW)+.5)/SH.KW-7.30; LY=(SH.HW-np.arange(SH.HW)-.5)/SH.KW-SH.ROWS['metal']-.31
for k_ in range(len(SH.PANES)):
    i0,i1=int((7.30+.40*k_)*SH.KW),int((7.30+.40*k_+.39)*SH.KW); j=np.where(abs(LY)<.24)[0]; cut=(slice(j[0],j[-1]+1),slice(i0,i1)); X_,Y_=np.meshgrid(LX[i0:i1]-.40*k_-.19,LY[j]); d=box(X_,Y_,-.1375,.1375,-.18,.18,.128); c=w.a[cut]; c[:]=WHITE; mx=lambda c,k,q:c*(1-np.clip(k,0,1)[...,None])+np.array(q)*np.clip(k,0,1)[...,None]
    c=mx(c,np.clip((.0035-abs(d-.014))/.003,0,1)*.26,JOINT); c=mx(c,np.clip((.0065-d)/.003,0,1),(44,46,50)); c=mx(c,np.clip((-.003-d)/.003,0,1),(196,198,200))
    XX=X_*SH.PANES[k_][1]; d2=box(XX+.006,Y_-.002,-.1375+.013,.1375-.019,-.18+.016,.18-.016,.112); t=np.clip((Y_+.18)/.36,0,1); hz=.30+.02*np.sin(X_*23+k_*1.7)+.012*np.sin(X_*61+k_); g=np.where((t>hz)[...,None],np.array([112,122,134])*(1-np.clip((t-hz)/.7,0,1)[...,None])+np.array([86,103,127])*np.clip((t-hz)/.7,0,1)[...,None],np.array([38,42,46])); q=np.clip((t-hz)/.02+.5,0,1)[...,None]; g=np.array([38,42,46])*(1-q)+np.where((t>hz)[...,None],g,np.array([112,122,134]))*q; k=np.clip((.001-d2)/.0035,0,1)[...,None]; c=c*(1-k)+g*k
    w.a[cut]=c; w.fine[cut]=True
w.save()
