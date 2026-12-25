# Draws the white paint sheet of the A330-200/-300 (4096x2048, layout of the full model) with our own code, from the 3D shape (full/<type>/tri.npz), the door places in cfg/<type>.json and plain facts
# (window pitch and size, door sizes, joints, exhaust). It opens no picture at all.  usage: base.py <a332|a333>  -> <type>_base.png and <type>_layers.npz (the same drawing in layers, for paint.py)
import sys,json,math,os,numpy as np; H=os.path.dirname(os.path.abspath(__file__)); W4=H+'/../../..'
from PIL import Image
t=sys.argv[1]; NEW=t=='a333'; W,HH=4096,2048; D=np.load(f'{W4}/full/{t}/tri.npz'); LAY=json.load(open(f'{W4}/full/{t}/layout.json')); CUT=json.load(open(f'{W4}/cfg/{t}.json'))['cuts']
O=D['O']; P=D['P'].astype(float); Z0=float(P[:,:,2].min()); P=P-[0,0,Z0]; S=D['S'].astype(float)*[W,HH]; S[:,:,1]=HH-S[:,:,1]; I=D['I']
main=np.array([str(s['tex']).endswith('_blank.png') for s in LAY['isl']])[I] # names only: these islands carry the airline's paint
# ---- which part of the sheet belongs to which piece, and where a texel lies on the aircraft (every piece is a flat side view: across = z from the nose, down = height)
body=np.isin(O,['fuselage','bellyfairing','cylinder'])|(np.char.find(O.astype(str),'Door')>=0); fin=np.isin(O,['vstab','rudder']); eng=np.array([o.startswith(('rr.nac','ge.nac','rr.rev','ge.rev')) for o in O]); wl=np.array([o.startswith('winglet') for o in O]); left=P[:,:,0].mean(1)<0
PC={}; lab=np.zeros((HH,W),'u1')
def add(name,sel,fit=None):
    sel=sel&main; f=sel if fit is None else fit&main; p=P[f].reshape(-1,3); s=S[f].reshape(-1,2); A=np.c_[p[:,2],p[:,1],np.ones(len(p))]; c=np.linalg.lstsq(A,s,rcond=None)[0]; k=len(PC)+1; PC[name]=dict(k=k,c=c)
    for q in S[sel]:
        lo=np.floor(q.min(0)-1).astype(int).clip(0); hi=np.minimum(np.ceil(q.max(0)+1).astype(int),[W-1,HH-1]); X,Y=np.meshgrid(np.arange(lo[0],hi[0]+1)+.5,np.arange(lo[1],hi[1]+1)+.5); d=(q[1,1]-q[2,1])*(q[0,0]-q[2,0])+(q[2,0]-q[1,0])*(q[0,1]-q[2,1])
        if abs(d)<1e-6: continue
        a=((q[1,1]-q[2,1])*(X-q[2,0])+(q[2,0]-q[1,0])*(Y-q[2,1]))/d; b=((q[2,1]-q[0,1])*(X-q[2,0])+(q[0,0]-q[2,0])*(Y-q[2,1]))/d; m=(a>-.02)&(b>-.02)&(a+b<1.02); L=lab[lo[1]:hi[1]+1,lo[0]:hi[0]+1]; L[m&(L==0)]=k
for nm,sd in(('L',left),('R',~left)):
    isl=np.unique(I[main&(O=='fuselage')&sd]); isl=max(isl,key=lambda i:(I[sd&(O=='fuselage')]==i).sum()); on=I==isl; add('body'+nm,body&on,(O=='fuselage')&on&(np.abs(P[:,:,0]).max(1)>1)); fi=I==max(np.unique(I[main&fin&sd]),key=lambda i:(I[sd&fin]==i).sum()); add('fin'+nm,fin&fi)
for i in np.unique(I[main&eng]): q=eng&(I==i); x=np.abs(P[q][:,:,0].mean()); add('eng'+('L' if left[q].mean()>.5 else 'R')+('o' if x>9.36 else 'i'),q,q&np.array(['nac' in o for o in O]))
for i in np.unique(I[main&wl]): q=wl&(I==i); add('wl'+('L' if left[q].mean()>.5 else 'R')+str(i),q)
def spread(L,n): # give the empty places round every piece to that piece, so that nothing foreign shines in at the seams
    for _ in range(n):
        for dy,dx in((0,1),(0,-1),(1,0),(-1,0)): q=np.roll(L,(dy,dx),(0,1)); L=np.where(L==0,q,L)
    return L
tight=lab.copy(); lab=spread(lab,40)
# ---- layers
J=np.zeros((HH,W),'f4'); DR=np.zeros((HH,W),'f4'); OC=np.zeros((HH,W,3),'f4'); OA=np.zeros((HH,W),'f4')
class Side: # one flat piece: drawing in metres
    def __init__(s,name):
        q=PC[name]; s.name=name; s.k=q['k']; (az,ay),(bz,by),(cz,cy)=q['c']; s.z=(np.arange(W)+.5-cz)/az; s.y=(np.arange(HH)+.5-cy)/by; s.px=1/abs(az); s.py=1/abs(by); s.on=lab==s.k
    def win(s,z0,z1,y0,y1,pad=.08):
        i=np.nonzero((s.z>z0-pad)&(s.z<z1+pad))[0]; j=np.nonzero((s.y>y0-pad)&(s.y<y1+pad))[0]
        if not len(i) or not len(j): return None
        sl=(slice(j[0],j[-1]+1),slice(i[0],i[-1]+1)); return sl,s.z[sl[1]][None],s.y[sl[0]][:,None]
    def cov(s,d): return np.clip(.5-d/max(s.px,s.py),0,1)
    def put(s,L,sl,a): v=L[sl]; m=s.on[sl]; v[m]=np.maximum(v,a)[m]
    def fill(s,sl,a,col): # opaque colour
        a=a*s.on[sl]; o=OA[sl]; c=np.asarray(col,'f4'); c=c if c.ndim==3 else c[None,None]; n=a+o*(1-a); OC[sl]=np.where(n[...,None]>1e-6,(c*a[...,None]+OC[sl]*(o*(1-a))[...,None])/np.maximum(n,1e-6)[...,None],OC[sl]); OA[sl]=n
    def rr(s,Z,Y,b,r): # distance to a rectangle with round corners (z0 z1 y0 y1)
        z0,z1,y0,y1=b; a=np.abs(Z-(z0+z1)/2)-(z1-z0)/2+r; c=np.abs(Y-(y0+y1)/2)-(y1-y0)/2+r; return np.hypot(np.maximum(a,0),np.maximum(c,0))+np.minimum(np.maximum(a,c),0)-r
    def frame(s,L,b,r,w,k): q=s.win(*b); q and s.put(L,q[0],s.cov(np.abs(s.rr(q[1],q[2],b,r))-w/2)*k)
    def plate(s,b,r,col,k=1.): q=s.win(*b); q and s.fill(q[0],s.cov(s.rr(q[1],q[2],b,r))*k,col)
    def line(s,L,pts,w,k): # broken line through points (z,y)
        p=np.asarray(pts,float); q=s.win(p[:,0].min(),p[:,0].max(),p[:,1].min(),p[:,1].max())
        if q is None: return
        sl,Z,Y=q; d=np.full(np.broadcast(Z,Y).shape,9.)
        for a,b in zip(p[:-1],p[1:]): e=b-a; u=(((Z-a[0])*e[0]+(Y-a[1])*e[1])/max(1e-9,e@e)).clip(0,1); d=np.minimum(d,np.hypot(Z-a[0]-u*e[0],Y-a[1]-u*e[1]))
        s.put(L,sl,s.cov(d-w/2)*k)
    def disc(s,z,y,r,col,k=1.): q=s.win(z-r,z+r,y-r,y+r); q and s.fill(q[0],s.cov(np.hypot(q[1]-z,q[2]-y)-r)*k,col)
    def ring(s,L,z,y,r,w,k): q=s.win(z-r,z+r,y-r,y+r); q and s.put(L,q[0],s.cov(np.abs(np.hypot(q[1]-z,q[2]-y)-r)-w/2)*k)
def smooth(x): x=np.clip(x,0,1); return x*x*(3-2*x)
# ---- plain facts of the two lengths
ZE=float(P[O=='fuselage'][:,:,2].max()); PIT=.5334
ROW={'a332':[(10.21,12),(15.85,1),(18.25,6),(26.20,22),(38.86,20)],'a333':[(11.37,17),(20.69,8),(28.45,20),(42.55,24)]}[t]; WY=6.72; D3={'a332':32.53,'a333':35.30}[t]; RISE=(40.2,44.0) if t=='a332' else (44.6,48.7)
wins=[c+(i-(n-1)/2)*PIT for c,n in ROW for i in range(n)]; wy=lambda z:WY+.17*smooth((z-RISE[0])/(RISE[1]-RISE[0]))
def gap(z): # a joint never runs through a window: move it to the middle between two frames
    for w in wins:
        if abs(z-w)<.2: return w+math.copysign(.2667,z-w)
    return z
def depth(sel,z0,z1,y0,y1,sd,s=50): # how far the skin sticks out sideways, seen from the side
    w,h=int((z1-z0)*s),int((y1-y0)*s); R=np.full((h,w),-9.)
    for p in P[sel]:
        x,y,q=(p[:,2]-z0)*s-.5,(y1-p[:,1])*s-.5,p[:,0]*sd; i0,i1=max(0,int(x.min())),min(w-1,int(x.max())+1); j0,j1=max(0,int(y.min())),min(h-1,int(y.max())+1); d=(y[1]-y[2])*(x[0]-x[2])+(x[2]-x[1])*(y[0]-y[2])
        if i1<i0 or j1<j0 or abs(d)<1e-6: continue
        A,B=np.meshgrid(np.arange(i0,i1+1),np.arange(j0,j1+1)); a=((y[1]-y[2])*(A-x[2])+(x[2]-x[1])*(B-y[2]))/d; b=((y[2]-y[0])*(A-x[2])+(x[0]-x[2])*(B-y[2]))/d; c=1-a-b; m=(a>=-.01)&(b>=-.01)&(c>=-.01); o=R[j0:j1+1,i0:i1+1]; o[m]=np.maximum(o,a*q[0]+b*q[1]+c*q[2])[m]
    return R
# ---- fuselage
METAL=(150,154,158)
for nm,sd in(('L',-1),('R',1)):
    s=Side('body'+nm); doors={k:c for k,c in CUT.items() if c['side']==sd}; pax=[(c['z'],c['y']) for k,c in doors.items() if c['kind']=='slide']
    if sd==1: z=CUT['L2']['z']; pax.append((z,CUT['R1']['y'])) # second door on the right: painted only
    ex=((D3-.40,D3+.40),(5.66,7.46)) # overwing exit, painted only
    # thin joints: rings round the body and long joints, set off against each other from section to section
    ring=[1.50,4.38,gap(7.0),gap(11.2 if t=='a332' else 13.6),gap(16.3 if t=='a332' else 19.9),gap(23.4 if t=='a332' else 26.2),gap(29.7 if t=='a332' else 31.6),gap(35.4 if t=='a332' else 38.6),gap(40.6 if t=='a332' else 44.0),ZE-10.35,ZE-7.3,ZE-3.55]
    for i,z in enumerate(ring): s.line(J,[(z+.03,2.0),(z,5.0),(z-(.10 if i==0 else 0),9.4)],.016,.30 if i in(0,11) else .20)
    lap=[(7.92,1,5),(5.02,2,4),(7.62,5,8),(8.02,8,10),(4.86,8,10),(3.74,1,3),(4.02,9,10),(6.12,10,11),(7.9,0,1),(4.72,0,1)]
    for y,a,b in lap: s.line(J,[(ring[a]+.02,y),(ring[b]-.02,y)],.014,.17)
    # belly fairing: the joint follows the place where the fairing comes out of the skin
    fz=P[O=='bellyfairing'][:,:,2]; a0,a1=fz.min()-.1,fz.max()+.1; F,B=depth(O=='fuselage',a0,a1,2.2,5.9,sd),depth(O=='bellyfairing',a0,a1,2.2,5.9,sd); R=(B>F)&(B>-8); col=np.nonzero(R.any(0))[0]; col=col[(col>=col[0])&(col<=col[-1])]; top=np.array([5.9-(np.nonzero(R[:,i])[0].min()+.5)/50 for i in col]); zz=a0+(col+.5)/50
    n=31; tp=np.convolve(np.pad(top,(n//2,n//2),'edge'),np.ones(n)/n,'valid'); e=np.minimum(np.arange(len(top)),np.arange(len(top))[::-1]).clip(0,n)/n; tp=tp*e+top*(1-e); k=np.unique(np.r_[np.arange(0,len(tp),6),len(tp)-1]); pts=list(zip(zz[k],tp[k])); pts=[(pts[0][0]-.05,2.2)]+pts+[(pts[-1][0]+.05,2.2)]
    s.line(J,pts,.026,.62); fair=(zz,tp)
    for f in(.13,.30,.47,.66,.83): z=zz[0]+f*(zz[-1]-zz[0]); y=float(np.interp(z,zz,tp)); s.line(J,[(z,2.2),(z,y-.03)],.014,.20)
    s.line(J,[(zz[0]+.16*(zz[-1]-zz[0]),4.12),(zz[0]+.86*(zz[-1]-zz[0]),4.12)],.014,.18)
    # passenger doors
    for (z0,z1),(y0,y1) in pax:
        s.frame(DR,(z0,z1,y0,y1),.14,.026,.62); s.plate((z0-.05,z1+.05,y0-.062,y0-.014),.012,METAL,.85); c=(z0+z1)/2; s.plate((c-.105,c+.105,y0+1.18,y0+1.46),.085,(98,104,111)); s.plate((c-.082,c+.082,y0+1.205,y0+1.435),.07,(42,50,59))
        s.frame(DR,(c-.17,c+.17,y0+.80,y0+.92),.03,.016,.34); s.plate((c-.10,c+.10,y0+.838,y0+.878),.015,(130,134,139),.8)
    (z0,z1),(y0,y1)=ex; s.frame(DR,(z0,z1,y0,y1),.12,.026,.58); s.plate((D3-.10,D3+.10,y0+1.0,y0+1.27),.08,(98,104,111)); s.plate((D3-.078,D3+.078,y0+1.024,y0+1.246),.065,(42,50,59)); s.frame(DR,(D3-.13,D3+.13,y0+.62,y0+.73),.03,.016,.30)
    # cargo doors (right side only). Their outline is laid on by bake.py exactly along the cut; here only the hinge joint, the latches and the handle
    for k,c in doors.items():
        if c['kind']!='cargo': continue
        (z0,z1),(y0,y1)=c['z'],c['y']; big=z1-z0>1.5
        if big:
            s.line(J,[(z0+.09,y1-.13),(z1-.09,y1-.13)],.014,.38); [s.line(J,[(z0+.2+i*(z1-z0-.4)/7,y1-.12),(z0+.2+i*(z1-z0-.4)/7,y1-.02)],.012,.30) for i in range(8)]
            [s.frame(J,(z-.06,z+.06,y0+.07,y0+.15),.015,.012,.34) for z in np.linspace(z0+.3,z1-.3,6)]; s.frame(J,(z1-.52,z1-.26,y0+.36,y0+.50),.03,.014,.42)
        else: s.frame(J,((z0+z1)/2-.12,(z0+z1)/2+.12,y0+.16,y0+.26),.025,.014,.42)
    # cabin windows: pane with a thin frame
    for z in wins:
        y=float(wy(z)); q=s.win(z-.2,z+.2,y-.26,y+.26); s.fill(q[0],s.cov(s.rr(q[1],q[2],(z-.155,z+.155,y-.215,y+.215),.135))*.42,(172,177,183)); g=((q[2]-y)/.19).clip(-1,1); col=np.broadcast_to(np.stack([47-9*g,57-10*g,68-11*g],-1),np.broadcast(q[1],q[2]).shape+(3,)); s.fill(q[0],s.cov(s.rr(q[1],q[2],(z-.133,z+.133,y-.193,y+.193),.115)),col)
    # small things: static ports, service flaps, probes' plates, ground power flap
    for z,y in((8.62,4.72),(9.14,4.72)) if sd<0 else((6.92,4.42),(7.30,4.42)): s.disc(z,y,.075,(196,200,204)); s.ring(J,z,y,.085,.016,.5); s.disc(z,y,.02,(70,74,80))
    flaps=[(3.62,4.02,3.86,4.14),(12.1,12.62,3.62,3.98),(ZE-13.2,ZE-12.75,4.3,4.62),(ZE-8.6,ZE-8.1,5.0,5.3)] if sd<0 else [(3.62,4.02,3.86,4.14),(12.4,13.0,3.7,4.06),(ZE-9.2,ZE-8.75,4.78,5.1)]
    for b in flaps: s.frame(J,b,.05,.014,.34); s.plate((b[0]+.05,b[0]+.09,(b[2]+b[3])/2-.04,(b[2]+b[3])/2+.04),.01,(120,124,130),.6)
    for z in(2.62,2.98): s.disc(z,4.42 if sd<0 else 4.36,.035,(120,125,131),.8)
    for z in(ZE-6.2,ZE-5.7): s.disc(z,8.18,.03,(120,125,131),.7)
    # tail plane plate: flat metal field in which the tail plane tilts
    h=P[(O=='hstab')]; zr=(51.2,55.54) if t=='a332' else (55.87,60.22); a,b=zr[0]-.30,zr[1]+.12; cy=7.54
    def plate(g): # outline, grown by g metres
        u=np.linspace(0,1,60)**1.6; f=np.where(u<.34,np.sqrt(np.clip(1-((.34-u)/.34)**2,0,1)),1-((np.clip(u-.34,0,1))/.66)**1.75); return u*(b-a)+a,f*.55
    zp,hp=plate(0); q=s.win(a,b,cy-.7,cy+.7); hh=np.interp(q[1],zp,hp); sl=np.gradient(hh[0],q[1][0]); nrm=np.sqrt(1+np.clip(sl,-6,6)**2)[None]; d=(np.abs(q[2]-(cy+.05*(q[1]-a)/(b-a)))-hh)/nrm; d=np.where((q[1]<a)|(q[1]>b),.5,d)
    v=((q[2]-cy)/.66).clip(-1,1); u=((q[1]-a)/(b-a)).clip(0,1); arcs=.5+.5*np.sin((np.hypot((q[1]-b)*1.0,q[2]-cy))*21); shade=178+10*v-9*(1-u)-5*arcs*(1-u); col=np.stack([shade,shade+2.5,shade+5],-1); s.fill(q[0],s.cov(d),col); s.fill(q[0],s.cov(np.abs(d+.012)-.016)*.75,(92,96,102))
    # tail cone: bare metal round the exhaust of the small engine, dark mouth. The places behind it on the sheet are used by engine parts (dark)
    zs=ZE-1.02; q=s.win(zs-.1,ZE+1.6,6.2,9.2); u=((q[1]-zs)/1.02).clip(0,1); v=((q[2]-(7.98+.0*u))/.55).clip(-1.2,1.2); m=158-52*u**2+26*np.exp(-((v-.35)/.33)**2)-16*np.clip(-v,0,1)-10*np.clip(v-.7,0,1); col=np.stack([m,m*1.0+1,m*1.0+2.5],-1); s.fill(q[0],s.cov(zs-q[1]+0*q[2]),col); s.fill(q[0],s.cov(np.abs(q[1]-zs)-.013+0*q[2])*.7,(70,73,78)); s.fill(q[0],s.cov(np.abs(q[1]-zs-.52)-.008+0*q[2])*.35,(70,73,78)); s.fill(q[0],s.cov(ZE-.10-q[1]+0*q[2]),(30,32,35))
# ---- fin
for nm in 'LR':
    s=Side('fin'+nm); sel=lab==s.k; v=P[fin]; g=np.arange(v[:,:,2].min()+.02,v[:,:,2].max(),.04); topy=np.full(len(g),-9.)
    for p in v:
        for a,b in((0,1),(1,2),(2,0)):
            u,w=p[a],p[b]; k=(g>min(u[2],w[2]))&(g<=max(u[2],w[2])); topy[k]=np.maximum(topy[k],u[1]+(g[k]-u[2])/(w[2]-u[2])*(w[1]-u[1]))
    ytip=v[:,:,1].max(); i1=int(np.nonzero(topy>ytip-.10)[0][0]); le=np.c_[g[:i1+1],topy[:i1+1]]; le=np.r_[[[le[0,0]-.6,le[0,1]-.02]],le[::3],le[-1:]]; q=s.win(le[0,0],v[:,:,2].max(),8.4,ytip,.3); sl,Z,Y=q; d=np.full(np.broadcast(Z,Y).shape,9.)
    for a,b in zip(le[:-1],le[1:]): e=b-a; u=(((Z-a[0])*e[0]+(Y-a[1])*e[1])/max(1e-9,e@e)).clip(0,1); d=np.minimum(d,np.hypot(Z-a[0]-u*e[0],Y-a[1]-u*e[1]))
    k=(le[:,1]>ytip-4.5)&(le[:,1]<ytip-1.1); b=np.polyfit(le[k,1],le[k,0],1); d=np.where(Y>ytip-1.5,((Z-np.polyval(b,Y))/math.hypot(1,b[0])).clip(0),d) # at the top the rear edge of the strip runs on straight and out at the upper edge, it does not follow the round corner
    wd=.17+.14*smooth((Y-8.8)/1.6); r=(d/wd).clip(0,1); m=138+42*r-16*np.exp(-((r-.0)/.25)**2); s.fill(sl,s.cov(d-wd),np.stack([m,m+3,m+7],-1)); s.put(J,sl,s.cov(np.abs(d-wd)-.009)*.45)
    ru=P[O=='rudder']; ys=np.arange(ru[:,:,1].min()+.05,ytip-.05,.25); hin=[]
    for y in ys: z=[(u+(y-u[1])/(w[1]-u[1])*(w-u))[2] for p in ru for u,w in((p[0],p[1]),(p[1],p[2]),(p[2],p[0])) if (u[1]-y)*(w[1]-y)<0]; hin.append((min(z),y,max(z)))
    hz=np.array(hin); A=np.polyfit(hz[2:-2,1],hz[2:-2,0],1); fr=lambda f,y:(hz[:,0]+f*(hz[:,2]-hz[:,0]))[np.abs(hz[:,1]-y).argmin()]; hl=lambda y:float(np.polyval(A,y)); lz=lambda y:float(np.interp(y,le[1:,1],le[1:,0])); s.line(J,[(hl(ys[0])+.02,ys[0]-.05),(hl(ys[-1])+.02,ytip)],.022,.55)
    for f in(.36,.68): y=ys[0]+f*(ytip-ys[0]); s.line(J,[(hl(y)+.05,y),(fr(1,y),y+.02)],.014,.22) # rudder: two joints
    for y in(10.05,ytip-.62): s.line(J,[(lz(y)+.42,y-.06),(hl(y)-.04,y)],.014,.26)
    s.line(J,[(lz(10.05)*.45+hl(10.05)*.55,10.02),(lz(ytip-.62)*.45+hl(ytip-.62)*.55,ytip-.64)],.014,.18)
    for f in(.30,.52,.74): y=10.05+f*(ytip-10.7); z=hl(y)-.12; s.frame(J,(z-.62,z-.12,y-.17,y+.17),.05,.013,.24)
# ---- engine covers
RED=(188,38,44)
for nm in('Lo','Li','Ro','Ri'):
    s=Side('eng'+nm); out=nm[1]=='o'; q0=P[eng&(O==('rr.nacelle0' if not NEW else 'ge.nacelle0'))]; zf=float(q0[:,:,2].min()); cy=float((q0[:,:,1].min()+q0[:,:,1].max())/2); yb=float(q0[:,:,1].min())
    if NEW: # CF6: bare lip, inlet, fan cover, thrust reverser
        zr=25.44; ze=27.16; q=s.win(zf-1.2,zf,1.0,5.0,.0); v=((q[2]-cy)/1.6).clip(-1,1); m=168+34*np.exp(-((v-.45)/.28)**2)-34*np.clip(-v,0,1); s.fill(q[0],s.cov(q[1]-zf-.02+0*q[2]),np.stack([m,m+3,m+6],-1)); zj=[zf+.72,zr,ze-.52]
        s.line(J,[(zr+.86,1.0),(zr+.86,5)],.014,.24)
    else: # Trent 700: inlet, fan cover, four reverser doors, common nozzle
        zj=[21.34,22.50,24.62]; lip=20.98
        for u in('ul','ur','dl','dr'):
            p=[P[O==f'rr.reverser.{u}{k}'] for k in(0,1)]; p=[a for a in p if len(a) and (a[:,:,0].mean()<0)==(nm[0]=='L') and ((abs(a[:,:,0].mean())>9.31)==out)]
            for a in p: b=a.reshape(-1,3); s.frame(DR,(b[:,2].min()+.01,b[:,2].max()-.01,b[:,1].min()+.02,b[:,1].max()-.02),.07,.018,.40)
    for z in zj: s.line(J,[(z,.8),(z,5.2)],.018,.42)
    a,b=zj[0],zj[1]; s.frame(J,(a+.22,a+.56,cy+.42,cy+.72),.05,.014,.36); s.plate((a+.26,a+.31,cy+.53,cy+.61),.012,(118,122,128),.7) # oil flap
    s.frame(J,(b-.52,b-.18,cy-.78,cy-.52),.05,.014,.32)
    [s.plate((z-.055,z+.055,yb+.20,yb+.245),.012,(122,126,132),.75) for z in np.linspace(a+.2,b-.2,4)] # latches along the lower edge
    [s.plate((z-.055,z+.055,yb+.24,yb+.285),.012,(122,126,132),.65) for z in np.linspace(b+.25,(ze if NEW else 24.62)-.25,4)]
    s.plate((a+.075,a+.098,cy-.62,cy+.05),.008,RED,.85); s.plate((a+.16,a+.36,cy-.60,cy-.53),.01,RED,.55); s.plate((a+.16,a+.31,cy-.68,cy-.645),.008,(110,114,120),.6)
    for z,y in((zj[1]+.35,cy+.86),((zj[2]+(ze if NEW else 25.8))/2,cy+.1)): s.ring(J,z,y,.05,.014,.4)
# ---- winglets stay plain. Inside of the engine intake and the engine's own nozzle use a corner behind the tail cone: light at the lip, dark at the fan
for o,(c0,c1) in ({'rr.exhaust':((74,75,78),(40,41,44))} if not NEW else {}).items():
    q=S[main&(O==o)].reshape(-1,2); x0,y0=np.floor(q.min(0)-14).astype(int).clip(0); x1,y1=np.ceil(q.max(0)+14).astype(int); x1=min(x1,W); u=np.linspace(0,1,x1-x0)[None,:,None]; keep=~(tight[y0:y1,x0:x1]>0); a=np.asarray(c0,'f4')*(1-u)+np.asarray(c1,'f4')*u; OC[y0:y1,x0:x1]=np.where(keep[...,None],a,OC[y0:y1,x0:x1]); OA[y0:y1,x0:x1]=np.where(keep,1,OA[y0:y1,x0:x1])
if NEW: # bare metal lip of the CF6: a strip of its own beside the cover
    q=S[main&np.isin(O,['ge.rim0','ge.rim1'])&(S[:,:,0].min(1)>.5*W)].reshape(-1,2); x0,y0=np.floor(q.min(0)-14).astype(int); x1,y1=np.ceil(q.max(0)+14).astype(int); v=np.interp(np.arange(y0,y1)+.5,[q[:,1].min(),q[:,1].max()],[1,-1])[:,None]; m=172+30*np.exp(-((v-.45)/.28)**2)-30*np.clip(-v,0,1); keep=~(tight[y0:y1,x0:x1]>0); OC[y0:y1,x0:x1]=np.where(keep[...,None],np.stack([m,m+3,m+6],-1),OC[y0:y1,x0:x1]); OA[y0:y1,x0:x1]=np.where(keep,1,OA[y0:y1,x0:x1])
q=S[main&np.isin(O,['intake','ge.rim0','ge.rim1'])&(S[:,:,0].max(1)<.05*W)].reshape(-1,2); x0,y0=np.floor(q.min(0)-14).astype(int).clip(0); x1,y1=np.ceil(q.max(0)+14).astype(int); u=((np.arange(x0,x1)+.5-q[:,0].min())/np.ptp(q[:,0])).clip(0,1)[None,:,None]; keep=~(tight[y0:y1,x0:x1]>0)
a=np.where(u<.5,205-250*u,80-80*(u-.5))+np.array([0,1,3]); OC[y0:y1,x0:x1]=np.where(keep[...,None],a,OC[y0:y1,x0:x1]); OA[y0:y1,x0:x1]=np.where(keep,1,OA[y0:y1,x0:x1]); print('intake inside',q.min(0),q.max(0),'free',keep.mean().round(2))
np.savez_compressed(f'{H}/{t}_layers.npz',J=(J*255).round().astype('u1'),D=(DR*255).round().astype('u1'),C=OC.round().clip(0,255).astype('u1'),A=(OA*255).round().clip(0,255).astype('u1'),lab=lab,tight=tight,pieces=json.dumps({k:dict(k=v['k'],c=v['c'].tolist()) for k,v in PC.items()}),wins=np.array([(z,wy(z)) for z in wins]),Z0=Z0,ZE=ZE,D3=D3)
sys.path.insert(0,H); from lay import over
Image.fromarray(over(np.full((HH,W,3),253.,'f4'),J,DR,OC,OA)).save(f'{H}/{t}_base.png'); print(t,'pieces',list(PC),'windows',len(wins))
