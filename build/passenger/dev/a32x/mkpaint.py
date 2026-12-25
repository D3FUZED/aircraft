# mkpaint.py <type> [livery ...]: pictures for the A320 family, 4096 x 4096, in paint/<type>/<livery>.png
# a321, a21n: the A320 pictures of legoboyvdlp/a320-family-liveries on the longer body: colours keep the airline name whole and stretch only plain parts; windows and doors are laid on top at the places of the longer aircraft.
# "ai" liveries: colours from FlightGear's background aircraft (GPL), taken over by place on the body, with sharp windows and lines from the full model.
import sys,os,re,json; D=os.path.dirname(os.path.abspath(__file__)); W=os.path.dirname(os.path.dirname(D)); sys.path[:0]=[W,D]
import numpy as np; from PIL import Image,ImageDraw,ImageFilter
from lay import *; Image.MAX_IMAGE_PIXELS=None
LV='/work/originals/legoboyvdlp/a320-family-liveries/Liveries/'; AI='/work/originals/flightgear/fgdata/AI/Aircraft/'
R0,R1=236,1780; MIR=1770; SPLIT=495; WIN=397 # rows of the body strips; mirror row of the other side; end of the title zone; window row
def rgb(p): 
    im=Image.open(p); im=im.convert('RGBA').convert('RGB') if im.mode in('P','LA') else im.convert('RGB')
    while im.width>S: im=im.reduce(2)
    return np.asarray(im).astype('f4')
def grow(m,n): return np.asarray(Image.fromarray(m.astype('u1')*255).filter(ImageFilter.MaxFilter(2*n+1)))>0
def fill(a,ok): # push-pull: holes take the colour of their surroundings
    L=[]; c=a*ok[...,None]; w=ok.astype('f4')
    while min(w.shape)>2:
        L.append((c,w)); h,v=w.shape; h2,v2=(h+1)//2*2,(v+1)//2*2; c=np.pad(c,((0,h2-h),(0,v2-v),(0,0))); w=np.pad(w,((0,h2-h),(0,v2-v)))
        c=c.reshape(h2//2,2,v2//2,2,3).sum((1,3)); w=w.reshape(h2//2,2,v2//2,2).sum((1,3)); k=np.maximum(1,w); c=c/k[...,None]; w=np.minimum(1,w)
    x=c/np.maximum(w,1e-6)[...,None]
    for c,w in reversed(L):
        h,v=w.shape; u=np.stack([np.asarray(Image.fromarray(x[...,i].astype('f4'),'F').resize((x.shape[1]*2,x.shape[0]*2),Image.BILINEAR))[:h,:v] for i in range(3)],-1); x=c+u*(1-w[...,None])
    return x
def runs(m): # for every masked point the nearest free point before and after it in its row (axis 1)
    n=m.shape[1]; X=np.arange(n)[None]*np.ones(m.shape[0],int)[:,None]; return np.maximum.accumulate(np.where(m,-1,X),1),np.minimum.accumulate(np.where(m,n,X)[:,::-1],1)[:,::-1]
def nobar(I): # the dark bar painted at the rear end of the belly fairing looks like a hole next to the closed cargo door
    I=I.copy(); a,b=2350,2367; t=((np.arange(a,b)-a+1)/(b-a+1))[None,:,None]; r=slice(973,1150); I[r,a:b]=I[r,a-1][:,None]*(1-t)+I[r,b][:,None]*t; return I
BL=nobar(rgb(D+'/blank320.png'))
def lettering(parts,cap,length): # words next to each other, turned to read upwards
    import subprocess; from PIL import ImageFont; W_=[]
    for t,f in parts:
        fn=subprocess.run(['fc-match','-f','%{file}\n%{index}\n%{variable}',f],capture_output=True,text=True).stdout.split('\n'); ft=ImageFont.truetype(fn[0],400,index=int(fn[1])&0xffff)
        try: ft.set_variation_by_name(f.split('=')[1])
        except Exception: pass
        b=ft.getbbox('H'); im=Image.new('L',(int(ft.getlength(t))+20,b[3]-b[1]+40)); ImageDraw.Draw(im).text((0,20-b[1]),t,font=ft,fill=255); W_.append(np.asarray(im)); W_.append(np.zeros((im.height,40),'u1'))
    h=min(w.shape[0] for w in W_); a=np.concatenate([w[:h] for w in W_[:-1]],1); xs=np.nonzero(a.max(0)>20)[0]; a=a[:,xs[0]:xs[-1]+1]; k=cap/(h-40); a=np.asarray(Image.fromarray(a).resize((length,round(h*k)),Image.LANCZOS)); return np.rot90(a)/255.
def pic(l): # an airline's A320 picture, with its mistakes put right
    I=nobar(rgb(LV+l['p']))
    if l.get('fix')=='TAP': # AIR PORTUGAL on the left of the fin is in mirror writing in the original
        ys,xs=slice(2005,2575),slice(3752,3840); b=I[ys,xs].copy(); ln=grow(BL[ys,xs].min(2)<235,5); al=np.clip((b.min(2)-45)/160,0,1); al[ln]=0; hole=grow(al>.06,2)|ln; bg=b.copy(); L_,R_=runs(hole); n=hole.shape[1]; Y,X=np.mgrid[:hole.shape[0],:n]
        k=np.where(L_<0,1.,np.where(R_>=n,0.,(X-L_)/np.maximum(1,R_-L_)))[...,None]; bg=np.where(hole[...,None],b[Y,L_.clip(0)]*(1-k)+b[Y,R_.clip(0,n-1)]*k,b); t=lettering([('AIR','Inter:style=Bold'),('PORTUGAL','Inter:style=Light')],58,542); af=np.zeros(hole.shape,'f4'); h,w=t.shape; af[2560-2005-h:2560-2005,1:1+w]=t; core=grow(BL[ys,xs].min(2)<235,2)
        I[ys,xs]=np.where(core[...,None],b,bg*(1-af[...,None])+214*af[...,None])
    if l.get('fix')=='EWE': # a stray pink patch on the belly fairing
        r=(slice(515,625),slice(1935,2120)); m=grow((I[r][...,0]-I[r][...,1])>25,2); I[r]=np.where(m[...,None],BL[r]*(I[700,1500]/np.maximum(1,BL[700,1500])),I[r])
    return I
L3=np.load(D+'/layout321.npz'); up=lambda m:np.asarray(Image.fromarray(m.astype('u1')*255).resize((S,S),Image.NEAREST))>0
OLD,NEW,REST=up(L3['old']),up(L3['strip']),up(L3['rest'])
BLx=BL.copy(); DI=np.zeros((S,S),bool) # the grey patch round the tailplane root is colour, not detail: every airline's picture has its own
for a_,b_ in ((300,450),(MIR-450,MIR-300)): q_=(BL[a_:b_,3440:3740].min(2)<232)&(BL[a_:b_,3440:3740].min(2)>205); DI[a_:b_,3440:3740]=q_
DI=grow(DI,2); BLx[DI]=255.
detail=grow(BLx.min(2)<248,1)&OLD
col=lambda x:(U0+K0*np.asarray(x))*S-.5 # picture column of a place on the A320
XP=((np.arange(S)+.5)/S-U0)/K1+MID         # place on the long body of every new column
def take(a,xs): # columns of a at places xs (A320 metres), linear
    c=np.clip(col(xs),0,S-1.01); i=c.astype(int); f=(c-i)[None,:,None]; return a[:,i]*(1-f)+a[:,i+1]*f
def box(img,rows,x0,x1,r0,r1,rad,line,val): # rounded outline: x in long-body metres, r in rows
    X=XP[None,:]; Y=np.arange(rows[0],rows[1])[:,None]*1.; px=S*K1; cx,cy=(x0+x1)/2,(r0+r1)/2; dx=np.abs(X-cx)*px-((x1-x0)/2*px-rad); dy=np.abs(Y-cy)-((r1-r0)/2-rad); d=np.hypot(np.maximum(dx,0),np.maximum(dy,0))+np.minimum(np.maximum(dx,dy),0)-rad
    t=np.clip(line/2+.5-np.abs(d),0,1)[...,None]; img[rows[0]:rows[1]]=img[rows[0]:rows[1]]*(1-t)+val*t
# ---- windows and doors of the long body. Metres from the nose (as FlightGear's A321 picture has them); L1/R1, L2/R2 and the cargo doors belong to the model
NOSE=-23.07
wx=lambda *r:[NOSE+a+(b-a)*i/(n-1) for a,b,n in r for i in range(n)]
A320W=[313.3+26.85*i for i in range(15)] # window columns of the A320 in a 1900 picture
LAYOUT={'ceo':dict(win=wx((6.08,12.53,13),(14.60,17.77,7),(18.56,18.56,2),(19.35,19.35,2),(20.0,23.70,8),(25.40,34.30,18)),doors=[(13.76,.96),(24.52,.94)],exits=[],plugs=[]),
        'acf':dict(win=wx((6.08,17.77,23),(20.0,25.72,12),(27.85,33.74,12)),doors=[],exits=[18.52,19.36],plugs=[(26.57,.92)])}
def details(kind,BL=BLx): # what lies on top of the colours, white = nothing
    Q=LAYOUT[kind]; geo=uncut(XP); z=(XP>CUT[1][1])&(XP<CUT[1][2]); geo=np.where(z,-9.0,geo); z=(XP>CUT[1][3])&(XP<CUT[1][4]); geo=np.where(z,2.6,geo); out=take(BL,geo); plain=BL[:,int(col(-8.40))][:,None] # between two windows
    b=(XP>cut(-13.05))&(XP<cut(10.2)); 
    for lo,hi in ((335,470),(MIR-470,MIR-335)): out[lo:hi,b]=np.where(np.abs(np.arange(lo,hi)-(445 if lo<900 else MIR-445))[:,None,None]<4,plain[lo:hi],255.)
    src=[A320W[i]/1900 for i in (1,2,4,5,6,8,9,10,12,13)]
    def stamp(x0,half,rows,us): # copy a piece of the A320 picture so that its middle comes to x0
        m=np.abs(XP-x0)<half; o=take(BL,(us-U0)/K0+(XP[m]-x0)); 
        for lo,hi in rows: out[lo:hi,m]=o[lo:hi]
    wr=[(WIN-26,WIN+26),(MIR-WIN-26,MIR-WIN+26)]
    done=[]
    for i,x in enumerate(sorted(set(round(v,3) for v in Q['win']))): stamp(x,.21,wr,src[i*7%len(src)])
    for x in Q['exits']: stamp(NOSE+x,.30,[(340,468),(MIR-468,MIR-340)],730/1900)
    for x,w in Q['doors']: # type C door, floor level as the other doors, no window but a small port hole
        for s in (0,1):
            f=lambda r:MIR-r if s else r; a,b_=sorted((f(292),f(482))); box(out,(a-12,b_+12),NOSE+x-w/2,NOSE+x+w/2,a,b_,14,3.2,150.); X=(XP-(NOSE+x+.2))*S*K1; Y=np.arange(R0,R1)[:,None]-f(392); t=np.clip(8.5-np.hypot(X[None],Y),0,1)[...,None]; out[R0:R1]=out[R0:R1]*(1-t)+50*t
    for x,w in Q['plugs']:
        for s in (0,1): f=lambda r:MIR-r if s else r; a,b_=sorted((f(340),f(490))); box(out,(a-12,b_+12),NOSE+x-w/2,NOSE+x+w/2,a,b_,14,3.,160.)
        stamp(NOSE+x,.21,wr,src[3])
    return out
def lay_on(c,d): # colours c with details d on top: windows and grey lines cover, faint lines darken
    lum=d.mean(2,keepdims=True)/255; a=np.clip((.88-lum)/.2,0,1); return c*(d/255)*(1-a)+d*a
def bridge(I,slope=0): # A320 picture without its windows and lines. Thin upright lines are closed from left and right, windows from above and below (letters keep their strokes) or along a slanting stripe
    I=I[:R1].copy(); d=(grow(detail,2)&OLD if slope else detail)[:R1].copy(); c0,c1=int(col(-13.0)),int(col(9.6))
    for r0,r1,sg in ((WIN-75,WIN+110,1),(MIR-WIN-110,MIR-WIN+75,-1)):
        m=d[r0:r1,c0:c1].copy(); b=I[r0:r1,c0:c1]; h,n=m.shape; Y=np.arange(h)[:,None]*np.ones(n,int)[None]; X=np.arange(n)[None]*np.ones(h,int)[:,None]
        l,r=runs(m); hr=r-l-1; q=[a.T for a in runs(m.T)]; vr=q[1]-q[0]-1; good=(l>=0)&(r<n); vg=(q[0]>=0)&(q[1]<h); H=m&good&(hr<=(60 if slope else 14)); VV=m&~H&vg&(vr<=70)&(not slope)
        k=sg*slope; ya=np.clip(Y-(X-l)*k,0,h-1.01); yb=np.clip(Y+(r-X)*k,0,h-1.01); L_=l.clip(0); R_=r.clip(0,n-1); f=lambda y,x:b[y.astype(int),x]*(1-(y%1)[...,None])+b[y.astype(int)+1,x]*(y%1)[...,None]
        t=((X-l)/np.maximum(1,r-l))[...,None]; v=f(ya,L_)*(1-t)+f(yb,R_)*t; ab,be=q; t2=np.clip(((Y-ab)/np.maximum(1,be-ab)-.5)*5+.5,0,1)[...,None]; w=b[ab.clip(0),X]*(1-t2)+b[be.clip(0,h-1),X]*t2
        o=b.copy(); o[H]=v[H]; o[VV]=w[VV]; rest=m&~H&~VV # what is left (corners of door lines): the nearest free point
        dd=np.stack([np.where(l>=0,X-l,9999),np.where(r<n,r-X,9999),np.where(ab>=0,Y-ab,9999),np.where(be<h,be-Y,9999)]); k_=dd.argmin(0); near=(dd.min(0)<16)&rest&(not slope); ny=np.choose(k_,[Y,Y,ab.clip(0),be.clip(0,h-1)]); nx=np.choose(k_,[L_,R_,X,X]); o[near]=b[ny[near],nx[near]]; b[:]=o; d[r0:r1,c0:c1]=rest&~near
    return I,d
def longer(I,kind,lp): # A320 picture -> long body
    C,bad=bridge(I,lp.get('slope',0)); C=np.concatenate([fill(C,OLD[:R1]&~bad),I[R1:]]); x0,x1=lp.get('name',0),lp.get('rear',5.5); um=np.interp(XP,*(lp['um'] if 'um' in lp else [[-40,x0-4.27,x1+2.67,60],[-40+4.27,x0,x1,60-2.67]])); gm=um if lp.get('all') else uncut(XP)
    n=C.copy(); a=take(C,um); b=take(C,gm); n[:SPLIT]=a[:SPLIT]; n[SPLIT:MIR-SPLIT]=b[SPLIT:MIR-SPLIT]; n[MIR-SPLIT:R1]=a[MIR-SPLIT:R1]
    return place(I,lay_on(n[:R1],details(kind)[:R1]))
def place(I,strips): # strips onto the picture, other pieces of the picture on top, some of them in a new place
    N=I.copy(); m=grow(NEW,6)&~REST; m[R1:]=False; m[:R1]&=True; N[:R1][m[:R1]]=strips[m[:R1]]
    P=Image.fromarray(I.round().clip(0,255).astype('u1')); o=Image.fromarray(N.round().clip(0,255).astype('u1'))
    for a,b,c,d,x,y,w,h in L3['moved']*2: o.paste(P.crop((a,b,c,d)).resize((w,h),Image.LANCZOS),(x,y))
    return o
# ---- colours from FlightGear's background aircraft
OLDAI=('UralAirlines','UzbekistanAirways')
def ai(tid,name,T=None): # tid a320 or a321 (own layout each)
    import bpy; from mathutils.bvhtree import BVHTree; from mathutils import Vector; from mathutils.interpolate import poly_3d_calc; import mkbody
    ck=f'{D}/ai_{tid}.npz'; lg=tid=='a321'; q=2; M=S//q
    if not os.path.exists(ck):
        ns={'json':json,'np':np}; exec(re.search(r'def glbtri.*?(?=\ndef crown)',open(W+'/bake.py').read(),re.S)[0],ns); SP,SS=ns['glbtri'](f'{W}/glb/fgai/{tid}.glb'); SP=SP[np.abs(SP[:,:,0]).max(1)<2.6]; 
        P0,U0_=ns['glbtri'](f'{W}/glb/fgai/{tid}.glb'); SS=U0_[np.abs(P0[:,:,0]).max(1)<2.6]
        _,F=mkbody.scan(D+'/A321-body.ac' if lg else SRC+'A320-216.ac'); bv=BVHTree.FromPolygons([tuple(map(float,v)) for v in SP.reshape(-1,3)],[(i*3,i*3+1,i*3+2) for i in range(len(SP))])
        pos=np.zeros((M,M,3),'f4'); nor=np.zeros((M,M,3),'f4'); ok=np.zeros((M,M),bool); T_=[]
        for f in F:
            p=np.array(f['p']); 
            if np.abs(p[:,1]).max()>2.3 or f['o'].endswith('Inner') or re.search('Antenna|Wiper|Sensor|Fairing|Gear.*Inner',f['o']): continue
            if lg: p=np.stack([cut(p[:,0])-MID,p[:,1],p[:,2]],1)
            for k in range(1,len(p)-1): T_.append((p[[0,k,k+1]],np.array([[f['r'][j][1]*M-.5,(1-f['r'][j][2])*M-.5] for j in (0,k,k+1)])))
        T_=[t for t in T_ if np.ptp(t[1][:,0])<M*.6]; tb=BVHTree.FromPolygons([(float(v[1]),float(v[2]),float(v[0])) for t in T_ for v in t[0]],[(i*3,i*3+1,i*3+2) for i in range(len(T_))])
        cr=lambda b:float(np.median([h[1] for h in [b.ray_cast((.12,30,z/2),(0,-1,0),60)[0] for z in range(-12,9)] if h])); dy=cr(tb)-cr(bv); print('triangles',len(T_),'height shift',round(dy,2))
        for p,u in T_:
            n=np.cross(p[1]-p[0],p[2]-p[0]); l=np.linalg.norm(n); det=(u[1,1]-u[2,1])*(u[0,0]-u[2,0])+(u[2,0]-u[1,0])*(u[0,1]-u[2,1])
            if l<1e-9 or abs(det)<1e-9: continue
            n=n/l
            lo=np.floor(u.min(0)-1).astype(int).clip(0); hi=np.minimum(np.ceil(u.max(0)+1).astype(int),M-1)
            if (hi<lo).any(): continue
            X,Y=np.meshgrid(np.arange(lo[0],hi[0]+1),np.arange(lo[1],hi[1]+1)); a=((u[1,1]-u[2,1])*(X-u[2,0])+(u[2,0]-u[1,0])*(Y-u[2,1]))/det; b=((u[2,1]-u[0,1])*(X-u[2,0])+(u[0,0]-u[2,0])*(Y-u[2,1]))/det; c=1-a-b; e=1.2/max(1,abs(det)**.5); m=(a>=-e)&(b>=-e)&(c>=-e)
            pos[Y[m],X[m]]=a[m][:,None]*p[0]+b[m][:,None]*p[1]+c[m][:,None]*p[2]; nor[Y[m],X[m]]=n; ok[Y[m],X[m]]=True
        ys,xs=np.nonzero(ok); uv=np.zeros((M,M,2),'f4'); gd=np.zeros((M,M),bool); print('points',len(ys),flush=True)
        for y,x in zip(ys,xs):
            p=pos[y,x]; n=nor[y,x]; o=Vector((float(p[1]),float(p[2])-dy,float(p[0]))); d=Vector((float(n[1]),float(n[2]),float(n[0]))); h=bv.ray_cast(o+d*.6,-d,1.6)
            if h[0] is None or h[1].dot(d)<.3: h=bv.find_nearest(o)
            if h[0] is None: continue
            w=poly_3d_calc([Vector(v.tolist()) for v in SP[h[2]]],h[0]); s=SS[h[2]]; uv[y,x]=w[0]*s[0]+w[1]*s[1]+w[2]*s[2]; gd[y,x]=True
        np.savez_compressed(ck,uv=uv,ok=gd)
    z=np.load(ck); uv,ok=z['uv'],z['ok']; T=tid.upper(); df=rgb(f'{AI}{T}/Textures/Default/{T}-tex.png'); a=rgb(f'{AI}{T}/Textures/{name}/{T}-tex.png'); wh=230.
    k=a.shape[0]//df.shape[0]; bad=grow((np.abs(df-wh).max(2)>10),1); 
    if name in OLDAI: q1,q2=(rgb(f'{AI}{T}/Textures/{n_}/{T}-tex.png') for n_ in OLDAI); bad=grow((np.abs(q1-q2).max(2)<14)&(np.abs(q2-wh).max(2)>7),1) # an older template with windows and doors in other places: what the two pictures have in common
    bad=np.repeat(np.repeat(bad,k,0),k,1) if k>1 else bad; 
    # stripes run along the body: small holes outside the window rows take a mix of the colours to their left and right
    st=(bad[:,1:]&~bad[:,:-1]).sum(1); rows=(st<18)[:,None]; l,r=runs(bad); hw=r-l-1; H=bad&rows&(l>=0)&(r<bad.shape[1])&(hw<=26*k); X=np.arange(bad.shape[1])[None]; Y=np.arange(bad.shape[0])[:,None]*np.ones_like(l); t=((X-l)/np.maximum(1,r-l))[...,None]; v=a[Y,l.clip(0)]*(1-t)+a[Y,r.clip(0,bad.shape[1]-1)]*t; a=a.copy(); a[H]=v[H]; bad=bad&~H
    a=fill(a,~bad); a=(a*(252/wh)).clip(0,255); h,w=a.shape[:2]; ux=(uv[...,0]*w-.5).clip(0,w-1.01); uy=((1-uv[...,1])*h-.5).clip(0,h-1.01); x0,y0=ux.astype(int),uy.astype(int); fx,fy=(ux-x0)[...,None],(uy-y0)[...,None]
    c=(a[y0,x0]*(1-fx)+a[y0,x0+1]*fx)*(1-fy)+(a[y0+1,x0]*(1-fx)+a[y0+1,x0+1]*fx)*fy; c=fill(c,ok); C=np.stack([np.asarray(Image.fromarray(c[...,i].astype('f4'),'F').resize((S,S),Image.BICUBIC)) for i in range(3)],-1).clip(0,255); return C,up(grow(ok,1))
def ai_paint(tid,layout,name): # layout: None = A320 picture, else window layout of the long body
    lg=layout is not None; C,ok=ai('a321' if lg else 'a320',name); base=BL*(252/255)
    if lg: d=np.full_like(BL,255.); d[:R1]=details(layout,BL)[:R1]; d[R1:]=BL[R1:]; I=np.asarray(place(base,lay_on(C[:R1],d[:R1]))).astype('f4')
    else: d=BL; I=base.copy(); s=grow(OLD,5)&~REST; I[s]=lay_on(C,d)[s]
    m=ok.copy(); m[:R1]=False; I[m]=lay_on(C,BL)[m]; return Image.fromarray(I.round().clip(0,255).astype('u1'))
def tips(im,c): # sharklets in the airline's colour
    import mkbody; _,F=mkbody.scan(SRC+'A320-216.ac'); m=Image.new('L',(S,S)); d=ImageDraw.Draw(m)
    for f in F:
        if f['o']=='Sharklet' and np.mean([q[2] for q in f['p']])>.62: u=[(r[1]*S,(1-r[2])*S) for r in f['r']]; d.polygon(u,fill=255); d.line(u+[u[0]],fill=255,width=7)
    a=np.asarray(im).astype('f4'); lum=BL.mean(2,keepdims=True)/255; return Image.fromarray(np.where((np.asarray(m)>0)[...,None],np.array(c,'f4')*lum.clip(.55,1),a).round().astype('u1'))
def engine(n,c): # CFM56 covers in one colour: where Delta's picture is blue
    a=rgb(LV+'CFM/2k/DAL-engine.png'); w=rgb(LV+'CFM/2k/CFM56-white.png'); m=(np.abs(a-w).max(2)>40)&((a[...,2]-a[...,0])>18); os.makedirs(D+'/paint/engine',exist_ok=True)
    Image.fromarray(np.where(m[...,None],w/255*np.array(c,'f4'),w).round().astype('u1')).save(f'{D}/paint/engine/{n}.png')
if __name__=='__main__':
    J=json.load(open(D+'/liveries.json')); t=sys.argv[1]; only=sys.argv[2:]; os.makedirs(f'{D}/paint/{t}',exist_ok=True)
    for n,l in J[t].items():
        if only and n not in only: continue
        if 'ai' in l: im=ai_paint(t,l.get('layout'),l['ai'])
        elif 'ai320' in l: im=longer(np.asarray(ai_paint(t,None,l['ai320'])).astype('f4'),l['layout'],l)
        elif 'plain' in l: im=longer(BL*(l['plain']/255),l['layout'],dict(name=-9)) if 'layout' in l else Image.fromarray((BL*(l['plain']/255)).astype('u1'))
        elif 'p' in l and 'layout' in l: im=longer(pic(l),l['layout'],l)
        else: im=Image.fromarray(pic(l).round().clip(0,255).astype('u1'))
        if isinstance(l.get('engine'),list): engine(n,l['engine'])
        if im is None: continue
        if 'tip' in l: im=tips(im,l['tip'])
        im.save(f'{D}/paint/{t}/{n}.png',compress_level=3); print(t,n,flush=True)
