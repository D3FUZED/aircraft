# sheet.py <300|200> [livery ...] : one flat picture per airline for the sheet of prep.py
# AirFrance and white: from the 777-VMD's own pictures. The others: from FlightGear's background 777 (a side projection, 13.7 px per metre), its windows and doors
# taken out, enlarged four times with sharp edges, laid over the white 777-VMD paint so that panel lines, door signs and engine markings stay.
import sys,json,math,pickle,os; import numpy as np
from PIL import Image, ImageFilter, ImageDraw; Image.MAX_IMAGE_PIXELS=None
HD='/work/w4/dev/b77w/'; v=sys.argv[1]; J=json.load(open(HD+v+'.json')); SW,SH=4096,J['SHH']; PX=J['PX']
SRC='/work/originals/franck-vmd/boeing-777-flightgear/777-VMD/Models/Liveries-%sER/'%v; AI='/work/originals/flightgear/fgdata/AI/Aircraft/777/Textures/'
RAD=3.1; ROW,HB,FW,EW,EH,X0=(J[k] for k in('ROW','HB','FW','EW','EH','X0'))
# where the door panels of the source are, so that their signs can be drawn into the closed skin
sys.path.insert(0,HD); from lib import *; O,_=parse('/work/originals/franck-vmd/boeing-777-flightgear/777-VMD/Models/Liveries-%s.ac'%({'300':'300ER/777-300','200':'200ER/777-200'}[v])); by={o['name']:o for o in O}
sys.path.insert(0,HD); T=pickle.load(open(HD+v+'.pkl','rb')); WARP=json.load(open(HD+'warp%s.json'%v)); warp=lambda x: np.interp(np.asarray(x)-X0,WARP[0],WARP[1])+X0
mz=json.load(open(HD+'warp%s.json'%v))[2]; mid=lambda x: np.interp(np.asarray(x)-X0,mz[0],mz[1])
TX={}
def tex(n,red=2):
    if (n,red) not in TX:
        im=Image.open(SRC+n).convert('RGB'); im=im.reduce(red) if red>1 and im.width>2048 else im; TX[(n,red)]=np.asarray(im).astype('f4')
    return TX[(n,red)]
def bil(a,u,w): # u,w in 0..1, w up
    h,W=a.shape[:2]; x=(np.asarray(u)%1.0000001*W-.5).clip(0,W-1.01); y=((1-np.asarray(w)%1.0000001)*h-.5).clip(0,h-1.01); i,j=x.astype(int),y.astype(int); fx,fy=(x-i)[...,None],(y-j)[...,None]
    return (a[j,i]*(1-fx)+a[j,i+1]*fx)*(1-fy)+(a[j+1,i]*(1-fx)+a[j+1,i+1]*fx)*fy
def tri(p): # texels inside a triangle of sheet points
    p=np.array(p,float)-.5; lo=np.floor(p.min(0)-.6).astype(int).clip(0); hi=np.ceil(p.max(0)+.6).astype(int); hi=np.minimum(hi,[SW-1,SH-1])
    if (hi<lo).any(): return None
    X,Y=np.meshgrid(np.arange(lo[0],hi[0]+1),np.arange(lo[1],hi[1]+1)); d=(p[1,1]-p[2,1])*(p[0,0]-p[2,0])+(p[2,0]-p[1,0])*(p[0,1]-p[2,1])
    if abs(d)<1e-7: return None
    a=((p[1,1]-p[2,1])*(X-p[2,0])+(p[2,0]-p[1,0])*(Y-p[2,1]))/d; b=((p[2,1]-p[0,1])*(X-p[2,0])+(p[0,0]-p[2,0])*(Y-p[2,1]))/d; c=1-a-b; e=.75/max(1,math.sqrt(abs(d))); m=(a>=-e)&(b>=-e)&(c>=-e)
    return Y[m],X[m],a[m],b[m],c[m]
DOORPIC='AFR4.png'
def base(blank): # the 777-VMD paint, unrolled
    im=np.full((SH,SW,3),255,'f4'); ok=np.zeros((SH,SW),bool); sw=lambda n: n.replace('AFR1.png','AFR1blanc.png').replace('AFR4.png','AFR4blanc.png').replace('AFR5.png','AFR5blanc.png') if blank else n
    for uvp,t,suv,pos,cls in T:
        if not t: continue
        r=tri(uvp)
        if r is None: continue
        y,x,a,b,c=r; u=a*suv[0][0]+b*suv[1][0]+c*suv[2][0]; w=a*suv[0][1]+b*suv[1][1]+c*suv[2][1]; n=~ok[y,x]|True; im[y,x]=bil(tex(sw(t)),u,w); ok[y,x]=True
    # door panels
    for n in ['entry%d%s'%(i,s) for i in(1,2,3,4,5) for s in 'lr']+['entry5r.001']:
        o=by.get(n)
        if not o or (n=='entry5r' and v=='300' and 'entry5r.001' in by): continue
        for c in groups(o,True):
            lo,hi,_,_=box(o,c)
            if not(15<len(c) and hi[0]-lo[0]>1.1 and hi[2]-lo[2]>1.9): continue
            if len(c)<60 or len(c)>140: continue
            sd=-1 if lo[1]+hi[1]<0 else 1
            for sf in c:
                P=[(o['V'][q[0]][0],-o['V'][q[0]][2],o['V'][q[0]][1],q[1],q[2]) for q in sf[2]]; nn=np.cross(np.subtract(P[1][:3],P[0][:3]),np.subtract(P[2][:3],P[0][:3])) if len(P)>2 else [0,0,0]
                if nn[1]*sd<=0 or abs(nn[1])<.5*np.linalg.norm(nn): continue
                U=[]
                for p in P: rr=math.atan2(p[1]*sd,-(p[2]-float(mid(p[0])))); U.append(((float(warp(p[0]))-X0)*PX+6,(0 if sd<0 else ROW)+8+(math.pi-rr)*RAD*PX))
                for k in range(1,len(P)-1):
                    r=tri([U[0],U[k],U[k+1]])
                    if r is None: continue
                    y,x,a,b,c_=r; t=o['tex'].split('/')[-1]; t='AFR4.png' if t=='AFR1rac.png' and blank else t; im[y,x]=bil(tex(sw(t),8),a*P[0][3]+b*P[k][3]+c_*P[k+1][3],a*P[0][4]+b*P[k][4]+c_*P[k+1][4]); ok[y,x]=True
    return im,ok
def spread(im,ok,n=60): # fill what has no paint from its surroundings
    im=im.copy(); ok=ok.copy(); im[~ok]=0
    for _ in range(n):
        if ok.all(): break
        s=np.zeros_like(im); c=np.zeros(ok.shape,'f4')
        for d in ((0,1),(0,-1),(1,0),(-1,0)): r=np.roll(ok,d,(0,1)); s+=np.roll(im,d,(0,1))*r[...,None]; c+=r
        f=~ok&(c>0); im[f]=s[f]/c[f][:,None]; ok|=f
    im[~ok]=255; return im
def pos(): # position of every texel of the sheet
    Y,X=np.mgrid[0:SH,0:SW]; x=(X+.5-6)/PX+X0; P=np.zeros((SH,SW,3),'f4'); kind=np.zeros((SH,SW),'i1')
    for i,sd in ((0,-1),(1,1)):
        m=(Y>=i*ROW)&(Y<(i+1)*ROW); r=math.pi-(Y+.5-8-i*ROW)/PX/RAD; P[...,0][m]=x[m]; P[...,1][m]=(sd*RAD*np.sin(r))[m]; P[...,2][m]=(-RAD*np.cos(r))[m]; kind[m]=1 # height on the round body; tail and nose are corrected below
    return P,kind,X,Y
def dil(m,n=1):
    for _ in range(n): m=m|np.roll(m,1,0)|np.roll(m,-1,0)|np.roll(m,1,1)|np.roll(m,-1,1)
    return m
TT={'300':'77W','200':'77L'}[v]; k_,uL,vL,uR,vR,LN={'300':(.01333,.5087,.7205,.4911,-.0081,37.15),'200':(.01539,.5043,.7035,.4955,-.0209,31.77)}[v]
ACT={'300':([0,6.8,17.1,32.68,46.58,59.64,72.6],[0,6.8,17.1,32.9,46.45,59.64,73.0]),'200':J.get('act') or ([0,1],[0,1])}[v] # our metres from the nose -> theirs
def clean(name):
    f=lambda n: np.asarray(Image.open(AI+n+'/%s-tex.png'%TT).convert('RGB')).astype('f4'); a,d=f(name),f('Default'); H,W=a.shape[:2]; yy=np.arange(H)[:,None]; z=lambda v0:((1-(yy+.5)/H)-v0)/k_-5.73
    strip=np.zeros((H,W),bool); band=strip.copy()
    for v0 in (vL,vR): zz=np.broadcast_to(z(v0),(H,W)); strip|=(zz>-3.9)&(zz<13.5); band|=(zz>.28)&(zz<.90)
    m=dil((np.abs(d-230).max(2)>7)&strip,1); lum=a.mean(2); sat=np.ptp(a,axis=2); w=band&(lum<165)&(sat<46); m|=dil(w,1)
    b=spread(a,~m,40); b[~m]=a[~m]
    I=Image.fromarray(b.clip(0,255).astype('u1')); up=np.asarray(I.resize((W*4,H*4),Image.BICUBIC)).astype('f4') # four times larger, edges made sharp again
    U=Image.fromarray(up.astype('u1')); mn=np.asarray(U.filter(ImageFilter.MinFilter(7))).astype('f4'); mx=np.asarray(U.filter(ImageFilter.MaxFilter(7))).astype('f4'); t=(up-mn)/np.maximum(mx-mn,1); t=((t-.5)*2.4+.5).clip(0,1); t=t*t*(3-2*t); r=np.where(mx-mn>10,mn+(mx-mn)*t,up)
    lo=r.min(2,keepdims=True); g=((lo-150)/70).clip(0,1); return r*(1+g*(250/230-1)),b
def positions():
    P=np.zeros((SH,SW,3),'f4'); K=np.zeros((SH,SW),'i1'); 
    for uvp,t,suv,pos,cls in T:
        r=tri(uvp)
        if r is None: continue
        y,x,a,b,c=r; p=np.array(pos,'f4'); P[y,x]=a[:,None]*p[0]+b[:,None]*p[1]+c[:,None]*p[2]; K[y,x]={'body':1,'fin':2,'eng':3}[cls]
    return P,K
def livery(name,P,K,only=None): # colours of the background aircraft on our sheet; 255 = nothing
    up,_=clean(name); out=np.full((SH,SW,3),255,'f4')
    for kd in (1,2,3):
        if only and kd not in only: continue
        m=K==kd; x,y,z=P[m].T
        if kd<3:
            s=(np.interp(x-X0,WARP[0],WARP[1]) if kd==1 else x-X0+J['dt']); xa=np.interp(s,*ACT)-LN; za=z+5.73+(0 if kd==1 else (z-2.4)*.013); l=y<0; Y=np.nonzero(m); l=(Y[0]<ROW) if kd==1 else (Y[1]<FW)
            u=np.where(l,k_*xa+uL,-k_*xa+uR); w=k_*za+np.where(l,vL,vR)
        else:
            xa=-11.60+(x+5.31)/5.62*5.33; za=z+5.73; Y,X=np.nonzero(m); q=((X-2*FW-8)//EW)+2*((Y-HB-4)//EH); u=np.where((q==0)|(q==2),.02745*xa+.7978,-.02745*xa+.0870); w=.02747*za+np.where(q<2,.2665,.1365)
        out[m]=bil(up,u.clip(.002,.998),w.clip(.002,.998))
    return out
def rect(s0,s1,z0,z1,sd): # sheet box of a place on the body: metres from the nose (source), height from the axis
    r=lambda z: (math.pi-math.acos(max(-1,min(1,-z/RAD))))*RAD*PX; ys=sorted((r(z0),r(z1))); o=(0 if sd<0 else ROW)+8; xs=[(float(warp(s+X0))-X0)*PX+6 for s in(s0,s1)]; return int(xs[0]),int(o+ys[0]),int(xs[1])+1,int(o+ys[1])+1

DR={'300':[(-24.38,-22.87),(-13.79,-12.30),(1.87,3.13),(16.02,17.28),(29.01,30.48)],'200':J.get('doors') or []}[v]
def tidy(im,ok): # door frames become skin again, the outflow valves get a plain cover, door windows become dark
    ok=ok.copy(); win=[]
    for i,(a,b) in enumerate(DR):
        c=(a+b)/2-X0
        for sd in (-1,1):
            x0,y0,x1,y1=rect(c-.80,c+.80,1.88,-.72,sd); q=rect(c-.605,c+.605,1.615,-.455,sd); keep=np.zeros_like(ok); keep[q[1]:q[3],q[0]:q[2]]=True; R=np.zeros_like(ok); R[y0:y1,x0:x1]=True; ok[R&~keep]=False
            for z in (0.665,): win.append((c+.375,z,sd))
    for s0,s1,z0,z1 in VAL:
        for sd in (-1,1): x0,y0,x1,y1=rect(s0,s1,z0,z1,sd); ok[y0:y1,x0:x1]=False
    im=spread(im,ok,45); I=Image.fromarray(im.clip(0,255).astype('u1')); d=ImageDraw.Draw(I)
    for s0,s1,z0,z1 in VAL:
        for sd in (-1,1): x0,y0,x1,y1=rect(s0+.06,s1-.06,z0-.05,z1+.05,sd); d.rectangle([x0,y0,x1,y1],outline=(150,152,155),width=2)
    return np.asarray(I).astype('f4'),win
def windows(im,win):
    I=Image.fromarray(im.clip(0,255).astype('u1')); d=ImageDraw.Draw(I)
    for s,z,sd in win: x0,y0,x1,y1=rect(s-.115,s+.115,z+.235,z-.235,sd); d.rounded_rectangle([x0,y0,x1,y1],6,fill=(150,154,160)); d.rounded_rectangle([x0+2,y0+2,x1-2,y1-2],5,fill=(36,42,50))
    return I
VAL={'300':[(7.05,7.75,-1.93,-2.56),(60.72,61.28,-1.12,-1.60)],'200':J.get('val') or []}[v]
REG={'300':(55.5,60.2),'200':(45,50.2)}[v]
def deblue(im,boxes): # take the maker's name and the registration off the white aircraft
    r,g,b=im[...,0],im[...,1],im[...,2]; m=np.zeros(im.shape[:2],bool); n=(b>r+14)&(r<225)
    for q in boxes: x0,y0,x1,y1=q; m[y0:y1,x0:x1]=n[y0:y1,x0:x1]
    return spread(im,~dil(m,3),20)
if __name__=='__main__':
    import time; want=sys.argv[2:]; OUT=HD+'paint%s/'%v; os.makedirs(OUT,exist_ok=True); t0=time.time(); ck=HD+'base%s.npz'%v
    if not os.path.exists(ck) or os.path.getmtime(ck)<max(os.path.getmtime(HD+v+'.pkl'),os.path.getmtime(HD+'sheet.py')):
        w,ok=base(1); w,win=tidy(w,ok); w=deblue(w,[rect(1.0,9.5,.3,-2.95,s) for s in(-1,1)]+[rect(*REG,1.9,.6,s) for s in(-1,1)])
        a,ok=base(0); a,_=tidy(a,ok); P,K=positions(); np.savez(ck,w=w.astype('u1') if 0 else w.clip(0,255).astype('u1'),a=a.clip(0,255).astype('u1'),win=np.array(win),P=P,K=K); print('base',round(time.time()-t0),'s')
    Z=np.load(ck); w,a,win,P,K=Z['w'].astype('f4'),Z['a'].astype('f4'),Z['win'],Z['P'],Z['K']
    for n in want or ['Default']:
        if n=='Default': im=w
        elif n=='AirFrance': c=livery('AirFrance',P,K,(3,)); im=np.where((K==3)[...,None],w*c/250,a)
        else: c=livery(n,P,K); im=w*c/250
        windows(im,win).save(OUT+n+'.png'); print(n,round(time.time()-t0),'s',flush=True)
