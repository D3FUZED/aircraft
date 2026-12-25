# Airline sheets for the A330 (a332, a333): the colours of FlightGear's background aircraft (fgdata AI/Aircraft/A332 and A333, GPL v2), moved over by position (door to door, window row to window row, fin edge to fin edge),
# then our own drawing of base.py (joints, doors, windows, exhaust, metal) on top. Small captions are set again in our own lettering. No other picture is opened.
# usage: paint.py <type> [livery ...]   -> <type>_<livery>.png     needs base.py <type> first
import sys,os,json,math,numpy as np; H=os.path.dirname(os.path.realpath(__file__)); W4=H+'/../../..'; sys.path[:0]=[H,W4+'/dev']
from PIL import Image,ImageFilter,ImageFont,ImageDraw
from a333_tr import glb,comps
from lay import over
t=sys.argv[1]; only=[a for a in sys.argv[2:] if a[0]!='-']; F='/work/originals/flightgear/fgdata/AI/Aircraft/'; W,HH=4096,2048; S=json.load(open(H+'/paint.json'))[t]
B=np.load(f'{H}/{t}_layers.npz'); lab=B['lab']; PC=json.loads(str(B['pieces'])); D=np.load(f'{W4}/full/{t}/tri.npz'); LAY=json.load(open(f'{W4}/full/{t}/layout.json')); ZE=float(B['ZE']); Z0=float(B['Z0'])
P=D['P'].astype(float)-[0,0,Z0]; O=D['O']; main=np.array([str(s['tex']).endswith('_blank.png') for s in LAY['isl']])[D['I']]; glass=np.array([str(s['tex']).startswith('windshield') for s in LAY['isl']])[D['I']]
eng=np.array([o.startswith(('ge.','rr.','intake')) for o in O]); wing=np.array([o.startswith('winglet') for o in O]); body=~(eng|wing)
def raster(P,V,y1=18.,s=50,sd=1): # side view: values V (per corner) seen at (y,z)
    k=V.shape[2]; w,h=int(66*s),int(y1*s); Zb=np.full((h,w),-1e9,'f4'); I=np.full((h,w,k),np.nan,'f4')
    for p,v in zip(P,V):
        if (p[:,0]*sd).max()<-.02: continue
        px,py=p[:,2]*s,(y1-p[:,1])*s; q=p[:,0]*sd; i0,i1=max(0,int(px.min())),min(w-1,int(px.max())+1); j0,j1=max(0,int(py.min())),min(h-1,int(py.max())+1)
        A,C=np.meshgrid(np.arange(i0,i1+1),np.arange(j0,j1+1)); d=(py[1]-py[2])*(px[0]-px[2])+(px[2]-px[1])*(py[0]-py[2])
        if abs(d)<1e-6 or not A.size: continue
        a=((py[1]-py[2])*(A-px[2])+(px[2]-px[1])*(C-py[2]))/d; b=((py[2]-py[0])*(A-px[2])+(px[0]-px[2])*(C-py[2]))/d; c=1-a-b; e=.6/max(1,math.sqrt(abs(d))); m=(a>=-e)&(b>=-e)&(c>=-e); zz=a*q[0]+b*q[1]+c*q[2]; m&=zz>Zb[j0:j1+1,i0:i1+1]
        Zb[j0:j1+1,i0:i1+1][m]=zz[m]; I[j0:j1+1,i0:i1+1][m]=(a[...,None]*v[0]+b[...,None]*v[1]+c[...,None]*v[2])[m]
    return I
def bil(I,x,y): # bilinear, x y in pixel centres
    h,w=I.shape[:2]; x=x.clip(0,w-1.001); y=y.clip(0,h-1.001); i=x.astype(int); j=y.astype(int); f=(x-i)[...,None]; g=(y-j)[...,None]; return (I[j,i]*(1-f)+I[j,i+1]*f)*(1-g)+(I[j+1,i]*(1-f)+I[j+1,i+1]*f)*g
def grow(a,m,n): # fill unknown places with the mean of their neighbours
    a=np.where(m[...,None],a,0).astype('f4'); m=m.copy()
    for _ in range(n):
        if m.all(): break
        s=np.zeros_like(a); c=np.zeros(m.shape,'f4')
        for dy,dx in((0,1),(0,-1),(1,0),(-1,0)): r=np.roll(m,(dy,dx),(0,1)); s+=np.roll(a,(dy,dx),(0,1))*r[...,None]; c+=r
        f=(~m)&(c>0); a[f]=s[f]/c[f][:,None]; m|=f
    return a,m
def snap(a,m,n): # fill unknown places ring by ring with the colour that most neighbours have (flat colours stay flat, edges stay sharp)
    a=np.where(m[...,None],a,0).astype('f4'); m=m.copy(); N8=((0,1),(0,-1),(1,0),(-1,0),(1,1),(1,-1),(-1,1),(-1,-1)); wt=(1,1,1,1,.7,.7,.7,.7)
    for _ in range(n):
        u=~m
        if not u.any(): break
        c=np.stack([np.roll(m,d,(0,1)) for d in N8]); f=u&c.any(0); js,is_=np.nonzero(f)
        if not len(js): break
        V=np.stack([a[(js-d[0])%a.shape[0],(is_-d[1])%a.shape[1]] for d in N8],1); K=c[:,js,is_].T*np.array(wt)[None]; sim=(np.abs(V[:,:,None]-V[:,None]).max(-1)<24); score=(sim*K[:,None]).sum(2)*(K>0); b=score.argmax(1); g=sim[np.arange(len(js)),b]*K; a[js,is_]=(V*g[...,None]).sum(1)/g.sum(1)[:,None]; m[js,is_]=True
    return a
def fillnear(a,m,n):
    a=a.copy(); m=m.copy()
    for _ in range(n):
        for dy,dx in((0,1),(0,-1),(1,0),(-1,0)): q=np.roll(m,(dy,dx),(0,1))&~m; a[q]=np.roll(a,(dy,dx),(0,1))[q]; m|=q
    return a
# ---- where every point of our sheet lies on the background aircraft (geometry only; kept in <type>_map.npz)
ck=f'{H}/{t}_map.npz'; TP,TU=glb(f'{W4}/glb/fgai/{t}.glb'); TP[:,:,2]-=TP[:,:,2].min(); cc=comps(TP); size={k:np.ptp(TP[cc==k].reshape(-1,3),0) for k in np.unique(cc)}
def places(k): c=np.array(k['c']); return (np.arange(W)+.5-c[2,0])/c[0,0],(np.arange(HH)+.5-c[2,1])/c[1,1]
if os.path.exists(ck) and '-f' not in sys.argv: UV=np.load(ck)['UV']
else:
    UV=np.zeros((HH,W,2),'f4'); side=np.array([size[c][2]>10 and size[c][0]<6.5 for c in cc]); s=50; top=18.
    sel=(main&body)|glass; mb=raster(np.concatenate([P[sel],P[sel]*[-1,1,1]]),np.ones((sel.sum()*2,3,1))); tb=raster(TP[side],np.ones((side.sum(),3,1))); ys=top-np.arange(mb.shape[0])/s
    mm,tm=~np.isnan(mb[...,0]),~np.isnan(tb[...,0]); cr_m,cr_t=S['crown']; fz=lambda v:np.where(np.isnan(v),np.interp(np.arange(len(v)),np.nonzero(~np.isnan(v))[0],v[~np.isnan(v)]),v)
    def kz(m,c): q=m&(ys<c)[:,None]; an=q.any(0); lo=np.where(an,ys[len(ys)-1-q[::-1].argmax(0)],np.nan); hi=np.where(an,ys[q.argmax(0)],np.nan); return fz(lo),fz(hi)
    soft=lambda v,w:np.convolve(np.pad(v,w,mode='edge'),np.hanning(2*w+3)[1:-1]/np.hanning(2*w+3)[1:-1].sum(),'valid'); at=lambda v,q:np.interp(q*s,np.arange(len(v)),v) # outlines without pixel steps, read in between
    mlo,mhi=[soft(v,20) for v in kz(mm,cr_m+.03)]; tlo,thi=[soft(v,20) for v in kz(tm,cr_t+.03)]; a,b=np.array(S['z']).T; wy=S['window'][0]
    def edges(m): r=[np.nonzero(m[j,int(40*s):])[0] for j in range(m.shape[0])]; return fz(np.array([q.min()/s+40 if len(q) else np.nan for q in r])),fz(np.array([q.max()/s+40 if len(q) else np.nan for q in r]))
    ml,mt=[soft(v,12) for v in edges(mm)]; tl,tt=[soft(v,12) for v in edges(tm)]; ytop_m=ys[np.nonzero(mm.any(1))[0].min()]; ytop_t=ys[np.nonzero(tm.any(1))[0].min()]
    for sd,n in((1,'R'),(-1,'L')):
        sc=80; R=raster(TP[side],TU[side],sd=sd,s=sc); k_=~np.isnan(R[...,0]); R=fillnear(np.where(k_[...,None],R,0),k_,30)
        for pc in('body','fin'):
            q=lab==PC[pc+n]['k']; js,is_=np.nonzero(q); zc,yc=places(PC[pc+n]); z,y=zc[is_],yc[js]; zt=np.interp(z,a,b); MLO,MHI,TLO,THI=at(mlo,z),at(mhi,z),at(tlo,zt),at(thi,zt)
            if pc=='body': # by height between belly and roof, the window row goes on the window row
                f=((y-MLO)/np.maximum(.2,MHI-MLO)).clip(.035,.985); yt=TLO+f*(THI-TLO); wz=np.clip((z-3)/2,0,1)*np.clip((S['z'][4][0]+2-z)/4,0,1); lin=TLO+(wy-MLO)/np.maximum(.2,MHI-MLO)*(THI-TLO); tri=np.where(y<wy,(y-MLO)/np.maximum(.1,wy-MLO),(MHI-y)/np.maximum(.1,MHI-wy)).clip(0,1); yy=yt+(S['window'][1]-lin)*tri*wz; zz=zt
            else: # fin: by height and by place between the leading and the trailing edge
                yf=cr_t+(y-cr_m)/(ytop_m-cr_m)*(ytop_t-cr_t); yf=np.minimum(yf,ytop_t-.04); ML,MT,TL,TT=at(ml,top-y),at(mt,top-y),at(tl,top-yf),at(tt,top-yf); g=(z-ML)/np.maximum(.3,MT-ML); zf=TL+g.clip(.015,.985)*(TT-TL); w=np.clip((y-cr_m-.02)/1.6,0,1); w=w*w*(3-2*w); zz=zt*(1-w)+zf*w; yy=np.maximum(yf,cr_t+.03)
            x=(zz*sc).clip(0,R.shape[1]-2); v=((top-yy)*sc).clip(0,R.shape[0]-2); i=x.astype(int); j=v.astype(int); c4=np.stack([R[j,i],R[j,i+1],R[j+1,i],R[j+1,i+1]],1); ok=np.ptp(c4,axis=1).max(1)<.004; r=bil(R,x,v); r[~ok]=R[v.round().astype(int),x.round().astype(int)][~ok]; UV[js,is_]=r
    import bpy; from mathutils import Vector; from mathutils.bvhtree import BVHTree; from mathutils.interpolate import poly_3d_calc
    def bvh(sel): Q=TP[sel]; return BVHTree.FromPolygons([tuple(v) for v in Q.reshape(-1,3)],[(i*3,i*3+1,i*3+2) for i in range(len(Q))]),Q,TU[sel]
    def on(name,fun,st=4): # place by place on every fourth point, smooth in between
        q=lab==PC[name]['k']; js,is_=np.nonzero(q); j0,j1,i0,i1=js.min()//st*st,js.max()+st+1,is_.min()//st*st,is_.max()+st+1; gj=np.arange(j0,j1+st,st); gi=np.arange(i0,i1+st,st); G=np.zeros((len(gj),len(gi),2),'f4'); K=np.zeros(G.shape[:2],bool)
        for a,j in enumerate(gj):
            for b,i in enumerate(gi):
                r=fun(i+.5,j+.5)
                if r is not None: G[a,b]=r; K[a,b]=True
        G,_=grow(G,K,60); UV[js,is_]=bil(G,(is_-gi[0])/st,(js-gj[0])/st)
    E=S['engine']; big=np.array([size[c][0]<3.5 and size[c][2]>5 and size[c][1]>2.5 for c in cc]); bv,Q,QU=bvh(big)
    for n in('Lo','Li','Ro','Ri'): # engine covers: by angle and by place between inlet and end of the cover
        k=PC['eng'+n]; c=np.array(k['c']); sg=1 if n[0]=='R' else -1; hv=1 if n[1]=='o' else -1; oc=np.array([o.startswith(('rr.nac','ge.nac')) for o in O]); yb,yt=P[oc][:,:,1].min(),P[oc][:,:,1].max(); rad=(yt-yb)/2; my=(yt+yb)/2
        def f(u,v):
            z=(u-c[2,0])/c[0,0]; y=(v-c[2,1])/c[1,1]; dy=(y-E['my'])/rad; dy=float(np.clip(dy,-.985,.985)); dx=math.sqrt(1-dy*dy)*sg*hv; zq=float(np.interp(z,E['mz'],E['tz'])); h=bv.ray_cast(Vector((sg*E['tx']+dx*2.6,E['ty']+dy*2.6,zq)),Vector((-dx,-dy,0)),2.4)
            if h[0] is None: return None
            w_=poly_3d_calc([Vector(v) for v in Q[h[2]]],h[0]); return sum(w_[i]*QU[h[2]][i] for i in range(3))
        on('eng'+n,f)
    tw=np.array([size[c][0]<1.2 and np.abs(TP[cc==c][:,:,0]).max()>28 for c in cc])&(TU[:,:,1].min(1)>S['nomask'][0][2])&(np.linalg.norm(np.cross(TP[:,1]-TP[:,0],TP[:,2]-TP[:,0]),axis=1)>1e-3); tn=np.cross(TP[:,1]-TP[:,0],TP[:,2]-TP[:,0]); outer=tn[:,0]*TP[:,:,0].mean(1)>0; BV={o:bvh(tw&(outer==o)) for o in(True,False)}; Q=TP[tw]; q=Q[:,:,1],Q[:,:,2]; mw=P[wing]
    for n,k in PC.items():
        if not n.startswith('wl'): continue
        c=np.array(k['c']); Mi=np.linalg.inv(c[:2].T); sg=1 if n[2]=='R' else -1; tri=wing&(D['I']==int(n[3:])); p=P[tri]; nx=np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0])[:,0].sum(); nn=1 if nx>0 else -1; bw,Qw,QUw=BV[nn*sg>0]
        def f(u,v):
            z,y=Mi@np.array([u-c[2,0],v-c[2,1]]); ty=float(np.interp(y,[mw[:,:,1].min()+.35,mw[:,:,1].max()],[q[0].min()+.12,q[0].max()-.01])); tz=float(np.interp(z,[mw[:,:,2].min(),mw[:,:,2].max()],[q[1].min(),q[1].max()])); h=bw.ray_cast(Vector((sg*29.2+nn*2,ty,tz)),Vector((-nn,0,0)),4)
            if h[0] is None: h=bw.find_nearest(Vector((sg*29.2,ty,tz)))
            w_=poly_3d_calc([Vector(v) for v in Qw[h[2]]],h[0]); return sum(w_[i]*QUw[h[2]][i] for i in range(3))
        on(n,f)
    np.savez_compressed(ck,UV=UV); print('mapped',t,flush=True)
# ---- the airline's colours without the windows, doors and small marks that are drawn into them
def traffic(l,gaps): # the plain (Default) sheet tells where marks are drawn into every sheet of fgdata and how dark they are; what lies under them is taken back only where the result is a colour found close by, the rest is filled
    d=t.upper(); T=np.asarray(Image.open(F+f'{d}/Textures/{l}/{d}-tex.png').convert('RGB')).astype('f4'); K=np.asarray(Image.open(F+f'{d}/Textures/Default/{d}-tex.png').convert('RGB')).astype('f4'); h,w=T.shape[:2]; ink=np.abs(K-230).max(2)>3
    for u0,u1,v0,v1 in S['nomask']: ink[int((1-v1)*h):int((1-v0)*h)+1,int(u0*w):int(u1*w)+1]=False
    wide=np.asarray(Image.fromarray(ink.astype('u1')*255).filter(ImageFilter.MaxFilter(3)))>0; known=~wide; a=np.where(known[...,None],T,0); km=K.min(2); q=np.where((km>=222)[...,None],T,T*230/np.maximum(K,1)); pane=np.asarray(Image.fromarray((ink&(km<120)).astype('u1')*255).filter(ImageFilter.MaxFilter(5)))>0; flat=known&(np.stack([np.ptp(np.stack([np.roll(T[...,i],(y,x),(0,1)) for y in(-1,0,1) for x in(-1,0,1)]),0) for i in range(3)]).max(0)<14); js,is_=np.nonzero(wide&(km>95)&~(pane&(km<222))); best=np.full(len(js),1e9,'f4'); col=np.zeros((len(js),3),'f4'); v=q[js,is_]
    for dy in range(-6,7):
        for dx in range(-6,7): jj,ii=(js+dy)%h,(is_+dx)%w; e=np.where(flat[jj,ii],np.abs(T[jj,ii]-v).max(1)+.15*math.hypot(dx,dy),1e9); g=e<best; best[g]=e[g]; col[g]=T[jj,ii][g]
    
    if gaps: pal=main_colours(T[known]); e=np.abs(v[:,None]-pal[None]).max(2); g=(best>=11)&(km[js,is_]>=222)&(e.min(1)<9); col[g]=pal[e.argmin(1)[g]]; best[g]=0 # the paint between the windows, where the sheet kept it clean
    g=best<11; a[js[g],is_[g]]=col[g]; known=known.copy(); known[js[g],is_[g]]=True
    fin=np.zeros((h,w),bool) # on the fin there is only the thin rudder line, pale enough to be divided out everywhere: the airline's mark stays whole
    for n in'LR': u=UV[lab==PC['fin'+n]['k']]; fin[((1-u[:,1])*h).astype(int).clip(0,h-1),(u[:,0]*w).astype(int).clip(0,w-1)]=True
    fin=(np.asarray(Image.fromarray(fin.astype('u1')*255).filter(ImageFilter.MaxFilter(5)))>0)&(km>120); cl=~ink[...,None]; near=lambda v:np.stack([np.roll(np.where(cl,T,v),(y,x),(0,1)) for y in range(-2,3) for x in range(-2,3)]); lo,hi=near(255).min(0),near(0).max(0); a[fin]=np.clip(T*230/np.maximum(K,1),lo-2,hi+2)[fin]; known|=fin # never brighter or darker than the paint beside the line
    return Image.fromarray(skin(a,known).round().clip(0,255).astype('u1'))
def main_colours(v): # the flat colours a sheet is made of, most used first
    key=(v/16).astype(int)@[256,16,1]; u,c=np.unique(key,return_counts=True); pal=[]
    for k in u[np.argsort(-c)][:40]:
        m=v[key==k].mean(0)
        if len(pal)<14 and all(np.abs(m-p).max()>26 for p in pal): pal.append(m)
    return np.array(pal)
def skin(a,known,n=150): # fill unknown places so that the edges between flat colours run on smoothly: every colour spreads in from the border like heat, the strongest one wins
    pal=main_colours(a[known]); g=snap(a,known,60); u=~known; h,w=u.shape; js,is_=np.nonzero(u); num=np.full((h,w),-1); ring=u.copy()
    for d in((0,1),(0,-1),(1,0),(-1,0)): ring|=np.roll(u,d,(0,1))
    jr,ir=np.nonzero(ring); num[jr,ir]=np.arange(len(jr)); T=g[jr,ir]; near=np.abs(T[:,None]-pal[None]).max(2).argmin(1); M=np.zeros((len(jr),len(pal),4),'f4'); M[np.arange(len(jr)),near,0]=1; M[np.arange(len(jr)),near,1:]=T; me=num[js,is_]; nb=[num[(js+y)%h,(is_+x)%w] for y,x in((0,1),(0,-1),(1,0),(-1,0))]
    for _ in range(n): M[me]=(M[nb[0]]+M[nb[1]]+M[nb[2]]+M[nb[3]])*.25
    b=M[me,:,0].argmax(1); r=M[me,b]; g[js,is_]=r[:,1:]/np.maximum(r[:,:1],1e-6); return g
def crisp(T,k=4): # enlarge flat artwork: smooth the pixel steps, then make the edges sharp again, without halos
    w,h=T.size; big=T.resize((w*k,h*k),Image.BICUBIC); lo=np.asarray(T.filter(ImageFilter.MinFilter(3)).resize((w*k,h*k),Image.BILINEAR)).astype('f4'); hi=np.asarray(T.filter(ImageFilter.MaxFilter(3)).resize((w*k,h*k),Image.BILINEAR)).astype('f4')
    a,b=(np.asarray(big.filter(ImageFilter.GaussianBlur(k*r))).astype('f4') for r in(.5,1.1)); return np.clip(a+(a-b)*3.2,lo,hi)
LI='/usr/share/fonts/truetype/liberation/LiberationSans-'; IN='/usr/share/fonts/opentype/inter/Inter-'; FO={'sans':LI+'Regular.ttf','bold':LI+'Bold.ttf','italic':LI+'BoldItalic.ttf','inter':IN+'SemiBold.otf','interb':IN+'Bold.otf','interx':IN+'ExtraBold.otf','cjk':'/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc'}
SS=5
class Skin: # one side of the body or of the fin, in metres along the aircraft (z, from the nose) and above the ground (y)
    def __init__(s,part,n): s.k=PC[part+n]; s.z,s.y=places(s.k); s.on=lab==s.k['k']; s.part=part; s.sd=n; s.dir=1 if s.z[1]>s.z[0] else -1; s.px=1/abs(s.z[1]-s.z[0]); s.py=1/abs(s.y[1]-s.y[0])
    def cut(s,z0,z1,y0,y1): i=np.nonzero((s.z>z0)&(s.z<z1))[0]; j=np.nonzero((s.y>y0)&(s.y<y1))[0]; return (slice(j[0],j[-1]+1),slice(i[0],i[-1]+1)) if len(i) and len(j) else (slice(0,0),slice(0,0))
    def fill(s,p,b,col): sl=s.cut(*b); p[sl]=np.where(s.on[sl][...,None],np.array(col,'f4'),p[sl])
    def wipe(s,p,b): # old caption away: every height takes the colours found at both ends of the box
        sl=s.cut(*b); q=p[sl]; l=np.median(q[:,:5],1,keepdims=True); r=np.median(q[:,-5:],1,keepdims=True); u=np.linspace(0,1,q.shape[1])[None,:,None]; p[sl]=np.where(s.on[sl][...,None],l*(1-u)+r*u,q)
    def draw(s,p,b,f): # f draws on a canvas in metres, five times as fine as the sheet
        sl=s.cut(*b); h,w=sl[0].stop-sl[0].start,sl[1].stop-sl[1].start
        if not h or not w: return
        K=s.px*SS; za=s.z[sl[1].start]-s.dir*.5/s.px; ya=s.y[sl[0].start]+.5/s.py; W_,H_=int(round(w*SS)),int(round(h/s.py*K)); M=Image.new('RGBA',(W_,H_),(0,0,0,0)); f(ImageDraw.Draw(M),lambda z,y:((z-za)*s.dir*K,(ya-y)*K),K); a=np.asarray(M.resize((w,h),Image.BOX)).astype('f4'); m=a[...,3:]/255*s.on[sl][...,None]; p[sl]=p[sl]*(1-m)+a[...,:3]*m
    def poly(s,p,pts,col): q=np.array(pts,float); s.draw(p,(q[:,0].min()-.1,q[:,0].max()+.1,q[:,1].min()-.1,q[:,1].max()+.1),lambda d,X,K:d.polygon([X(*v) for v in pts],fill=tuple(col)))
    def text(s,p,o): # words with their middle at z and their foot at y; h = height of the capitals; w = whole length, reached by the space between the letters, never by stretching
        z,y,txt=o['at']; h=o['h']; fp=FO[o.get('font','interb')]; ch=-ImageFont.truetype(fp,400).getbbox('H',anchor='ls')[1]
        def f(d,X,K):
            F_=ImageFont.truetype(fp,int(round(h*K*400/ch))); L=F_.getlength(txt); x0,_,x1,_=F_.getbbox(txt,anchor='ls'); gap=0 if 'w' not in o else max(0,(o['w']*K-(x1-x0))/max(1,len(txt)-1)); x,yy=X(z,y); x-=(x1+x0+gap*(len(txt)-1))/2
            for i,c in enumerate(txt): d.text((x+F_.getlength(txt[:i+1])-F_.getlength(c)+gap*i,yy),c,font=F_,fill=tuple(o['col']),anchor='ls')
        r=max(o.get('w',0),h*len(txt))/2+.4; s.draw(p,(z-r,z+r,y-h*.6,y+h*1.6),f)
    def band(s,p,o): # stripes that follow one line; layer = [top, foot, z from, z to, slant of the ends, colour]
        l=np.array(o['line'],float); zz=np.arange(-1,66,.25); yy=np.interp(zz,l[:,0],l[:,1]); k=np.hanning(23); yy=np.convolve(np.pad(yy,11,mode='edge'),k/k.sum(),'valid'); at=lambda z:float(np.interp(z,zz,yy))
        for a,b,z0,z1,sl,col in o['layers']: m=[z for z in np.arange(-1,65,.25) if z0+.01<z<z1-abs(sl*(a-b))-.01]; q=[z0]+m; s.poly(p,[(z,at(z)+a) for z in q+[z1]]+[(z,at(z)+b) for z in [z1+sl*(a-b)]+q[::-1]],col)
    def curve(s,p,o): # outline through the given points, smooth between the corners
        P_=[np.array(v,float) for v in o['pts']]; n=len(P_); out=[]
        for i in range(n):
            a,b,c,d=P_[i-1],P_[i],P_[(i+1)%n],P_[(i+2)%n]
            if i in o['corners']: a=b
            if (i+1)%n in o['corners']: d=c
            for q in np.linspace(0,1,8,endpoint=False): out.append(.5*(2*b+(c-a)*q+(2*a-5*b+4*c-d)*q*q+(3*b-a-3*c+d)*q**3))
        s.poly(p,[tuple(v) for v in out],o['col'])
    def logo(s,p,o): # a title in our own outlines of the airline's letters (paint.json 'letters'); at = where the word begins and its foot, h = metres per unit
        z,y=o['at']; h=o['h']; out=[]
        for ch,x0 in zip(o['word'],o['x']):
            for c in LET[o['set']][ch]:
                Q=[np.array(v[:2],float) for v in c]; k=[len(v)>2 for v in c]; n=len(Q); r=[]
                for i in range(n):
                    a,b,e,d=Q[i-1],Q[i],Q[(i+1)%n],Q[(i+2)%n]
                    if k[i]: a=b
                    if k[(i+1)%n]: d=e
                    r+=[.5*(2*b+(e-a)*q+(2*a-5*b+4*e-d)*q*q+(3*b-a-3*e+d)*q**3) for q in (np.linspace(0,1,10,endpoint=False) if not(k[i] and k[(i+1)%n]) else (0,))]
                r=np.array(r); w=np.roll(r,-1,0); hole=(r[:,0]*w[:,1]-w[:,0]*r[:,1]).sum()>0; out.append((hole,[(z+s.dir*(v[0]+x0)*h,y+v[1]*h) for v in r])) # outlines run clockwise, holes the other way
        q=np.array([v for _,c in out for v in c]); s.draw(p,(q[:,0].min()-.1,q[:,0].max()+.1,q[:,1].min()-.1,q[:,1].max()+.1),lambda d,X,K:[d.polygon([X(*v) for v in c],fill=(0,0,0,0) if g else tuple(o['col'])) for g,c in sorted(out,key=lambda v:v[0])])
    def stroke(s,p,o): # line of changing width [z, y, width]
        q=np.array(o['pts'],float); n=np.arange(len(q)); m=np.linspace(0,len(q)-1,len(q)*8); L=np.stack([np.interp(m,n,q[:,i]) for i in range(3)],1); k=np.hanning(13)[1:-1]; k/=k.sum(); L=np.stack([np.convolve(np.pad(L[:,i],5,mode='edge'),k,'valid') for i in range(3)],1); d=np.gradient(L[:,:2],axis=0); d/=np.hypot(*d.T)[:,None]; w=L[:,2:]/2*np.stack([-d[:,1],d[:,0]],1); s.poly(p,[tuple(v) for v in np.concatenate([L[:,:2]+w,(L[:,:2]-w)[::-1]])],o['col'])
    def flag(s,p,kind,b): # simple flags, the pole side towards the nose
        z0,z1,y0,y1=b; w,h=z1-z0,y1-y0; P_=lambda u,v:(z0+u*w,y0+v*h); box=lambda d,X,u0,u1,v0,v1,c:d.polygon([X(*P_(u0,v0)),X(*P_(u1,v0)),X(*P_(u1,v1)),X(*P_(u0,v1))],fill=c); disc=lambda d,X,K,u,v,r,c:d.ellipse([X(*P_(u,v))[0]-r*h*K,X(*P_(u,v))[1]-r*h*K,X(*P_(u,v))[0]+r*h*K,X(*P_(u,v))[1]+r*h*K],fill=c)
        def f(d,X,K):
            if kind=='nl': [box(d,X,0,1,i/3,(i+1)/3,c) for i,c in enumerate(((33,70,139),(255,255,255),(200,16,46)))]
            if kind=='eu': box(d,X,0,1,0,1,(0,51,153)); [disc(d,X,K,.5+.33*h/w*math.cos(i*math.pi/6),.5+.33*math.sin(i*math.pi/6),.06,(255,204,0)) for i in range(12)]
            if kind=='us': [box(d,X,0,1,i/13,(i+1)/13,(178,34,52) if i%2==0 else (255,255,255)) for i in range(13)]; box(d,X,0,.42,6/13,1,(38,50,100)); [disc(d,X,K,.05+.08*i,.52+.13*j,.022,(255,255,255)) for i in range(5) for j in range(4)]
            if kind=='ca': box(d,X,0,1,0,1,(255,255,255)); box(d,X,0,.25,0,1,(216,30,40)); box(d,X,.75,1,0,1,(216,30,40)); L_=[(0,.36),(.07,.22),(.16,.26),(.13,.08),(.26,.14),(.36,.1),(.32,-.02),(.38,-.07),(.2,-.2),(.2,-.26),(.02,-.24),(.02,-.4)]; c=h/w; d.polygon([X(*P_(.5+x*c,.5+y)) for x,y in L_]+[X(*P_(.5-x*c,.5+y)) for x,y in L_[::-1]],fill=(216,30,40))
            if kind=='tr': box(d,X,0,1,0,1,(227,10,23)); disc(d,X,K,.36,.5,.25,(255,255,255)); disc(d,X,K,.36+.0625*h/w*1.0,.5,.2,(227,10,23)); c=h/w; d.polygon([X(*P_(.36+.33*c+r*c*math.cos(math.pi+i*math.pi/5),.5+r*math.sin(math.pi+i*math.pi/5))) for i in range(10) for r in((.13,.052)[i%2],)],fill=(255,255,255))
            if kind=='hi': # Hawaii
                [box(d,X,0,1,i/8,(i+1)/8,c) for i,c in enumerate(((200,16,46),(255,255,255),(0,40,104),(200,16,46),(255,255,255),(0,40,104),(200,16,46),(255,255,255)))]; box(d,X,0,.5,.5,1,(0,40,104)); wd=lambda t:max(1,int(t*h*K)); [d.line([X(*P_(*a)),X(*P_(*b))],fill=c,width=wd(t)) for c,t in(((255,255,255),.12),((200,16,46),.05)) for a,b in(((0,.5),(.5,1)),((0,1),(.5,.5)))]; [(box(d,X,0,.5,.75-t,.75+t,c),box(d,X,.25-t*h/w,.25+t*h/w,.5,1,c)) for t,c in((.08,(255,255,255)),(.045,(200,16,46)))]
        s.draw(p,(z0-.05,z1+.05,y0-.05,y1+.05),f)
    def mark(s,p,kind,z,y,r,col): # small round marks in our own simple drawing
        D_=s.dir; pt=lambda X,a,q:X(z+D_*q*math.cos(math.radians(a)),y+q*math.sin(math.radians(a))); col=tuple(col)
        def f(d,X,K):
            if kind=='star': [d.polygon([pt(X,90+72*i,r),pt(X,90+72*i+22,r*.72),pt(X,90+72*i,r*.4),pt(X,90+72*i-22,r*.72)],fill=col) for i in range(5)]
            if kind=='ring':
                for i,a in enumerate(np.linspace(62,208,8)): x,v=pt(X,a,r*.88); q=r*K*(.13-.009*i); d.ellipse([x-q,v-q,x+q,v+q],fill=col)
                A=np.linspace(35,-125,40); d.polygon([pt(X,a,r) for a in A]+[pt(X,a,r-r*.22*math.sin(math.pi*(i+.5)/40)) for i,a in list(enumerate(A))[::-1]],fill=col); S_=[(-.62,.02),(-.2,.1),(.1,.42),(.3,.3),(.6,.02),(.25,-.06),(-.05,-.42),(-.3,-.36),(-.2,-.12)]; d.polygon([X(z+D_*a*r,y+b*r) for a,b in S_],fill=col)
            if kind=='klm': # the three letters
                q=lambda v:[X(z+D_*a*r,y+b*r) for a,b in v]; [d.polygon(q(v),fill=col) for v in(((-1,-.258),(-1,.258),(-.828,.258),(-.828,-.258)),((-.86,.02),(-.62,.258),(-.42,.258),(-.665,.03),(-.41,-.258),(-.62,-.258),(-.80,-.05)),((-.375,-.258),(-.375,.258),(-.2,.258),(-.2,-.13),(.13,-.13),(.13,-.258)),((.19,-.258),(.19,.258),(.42,.258),(.595,-.02),(.77,.258),(1,.258),(1,-.258),(.83,-.258),(.83,.09),(.64,-.2),(.55,-.2),(.36,.09),(.36,-.258)))]
            if kind=='widget': # four facets: two above, two below a white gap
                q=lambda *v:[X(z+D_*a*r,y+b*r) for a,b in v]; R1,R2=(227,24,40),(155,20,45); d.polygon(q((0,1),(-1,-.36),(0,.02)),fill=R1); d.polygon(q((0,1),(1,-.36),(0,.02)),fill=R2); d.polygon(q((0,-.2),(-1,-.62),(0,-.62)),fill=R1); d.polygon(q((0,-.2),(1,-.62),(0,-.62)),fill=R2)
        s.draw(p,(z-r*1.2,z+r*1.2,y-r*1.2,y+r*1.2),f)
    def fade(s,p,o): zz=s.z[None,:]; yy=s.y[:,None]; q=((zz-o['slope']*yy-o['from'])/(o['to']-o['from'])).clip(0,1); q=(q*q*(3-2*q))[...,None]; m=s.on&(zz>o['z']); p[m]=(np.array(o['a'],'f4')*(1-q)+np.array(o['b'],'f4')*q)[m]
    def do(s,p,o):
        if o.get('part','body')!=s.part or o.get('side',s.sd)!=s.sd: return
        k=o['op']; {'fill':lambda:s.fill(p,o['box'],o['col']),'wipe':lambda:s.wipe(p,o['box']),'text':lambda:s.text(p,o),'band':lambda:s.band(p,o),'flag':lambda:s.flag(p,o['kind'],o['box']),'mark':lambda:s.mark(p,o['kind'],*o['at'],o['r'],o.get('col',[0,0,0])),'fade':lambda:s.fade(p,o),'poly':lambda:s.poly(p,o['pts'],o['col']),'curve':lambda:s.curve(p,o),'stroke':lambda:s.stroke(p,o),'logo':lambda:s.logo(p,o)}[k]()
def tip(p,n,c): # winglets: plain colour, few flat colours, or the plain colour outside a frame round the emblem (parts of length and height, from the rear and from the foot)
    k=PC[n]; q=lab==k['k']; js,is_=np.nonzero(q); v=p[js,is_]
    if 'colours' in c: C_=np.array(c['colours'],'f4'); v=C_[np.abs(v[:,None]-C_[None]).sum(2).argmin(1)]
    if 'frame' in c:
        a,b=np.nonzero(B['tight']==k['k']); Mi=np.linalg.inv(np.array(k['c'])[:2].T); zy=lambda i,j:(Mi@(np.stack([i+.5,j+.5]).astype(float)-np.array(k['c'])[2][:,None])); t_=zy(b,a); z,y=zy(is_,js); u=1-(z-t_[0].min())/np.ptp(t_[0]); w=(y-t_[1].min())/np.ptp(t_[1]); u0,u1,w0,w1=c['frame']; v[~((u>u0)&(u<u1)&(w>w0)&(w<w1))]=c['base']
    p[js,is_]=v
SK=[Skin(a,n) for a,b in(('body','LR'),('fin','LR'),('eng',('Lo','Li','Ro','Ri'))) for n in b]; ALL,LET=[json.load(open(H+'/paint.json'))[k] for k in('all','letters')]
for n,c in S['liveries'].items():
    if c is None or (only and n not in only): continue
    ck=f'{H}/{t}_{n}_clean.png'
    if '-f' in sys.argv or not os.path.exists(ck): traffic(c['traffic'],c.get('gaps')).save(ck)
    T=crisp(Image.open(ck)); hh,ww=T.shape[:2]; p=np.full((HH,W,3),255.,'f4'); m=(lab>0)&(UV[...,0]>0); p[m]=bil(T,UV[m][:,0]*ww-.5,(1-UV[m][:,1])*hh-.5)
    lo=p.min(2,keepdims=True); k=((lo-190)/38).clip(0,1); p=np.where(lo>150,np.minimum(255,p*(1+k*(253/230.-1))),p) # their white is a light grey
    for q,v in PC.items():
        on_=lab==v['k']
        if q.startswith('wl') and 'winglet' in c: p[on_]=c['winglet']
        if q.startswith('eng') and 'engine' in c: p[on_]=c['engine']
        if q.startswith('wl') and 'wlow' in c: js=np.nonzero((B['tight']==v['k']).any(1))[0]; low=np.arange(HH)[:,None]>js[-1]-c['wlow']*(js[-1]-js[0]); p[on_&low]=253
    for q in PC:
        if q.startswith('wl') and 'tip' in c: tip(p,q,c['tip'])
    for col in [[253,253,253]]+c.get('flat',[]): p[np.abs(p-np.array(col,'f4')).max(2)<(11 if col[0]>250 else c.get('tol',11))]=col # no ghosts of old marks in the plain colours
    for s in SK:
        for o in ALL+c.get('do',[]): s.do(p,o)
    if '-raw' in sys.argv: Image.fromarray(p.clip(0,255).astype('u1')).save(f'{H}/raw_{t}_{n}.png')
    Image.fromarray(over(p,B['J']/255.,B['D']/255.,B['C'],B['A']/255.)).save(f'{H}/{t}_{n}.png'); print(t,n,flush=True)
