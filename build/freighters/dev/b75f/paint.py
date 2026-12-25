# 757 freighters: copy of dev/b752/paint.py for FlightGear's cargo airlines (no windows, no passenger doors, main cargo door outline taken out of the paint because the model has its own).
# FlightGear's background 757-200 paint (fgdata/AI/Aircraft/757, 1024 px, GPL) -> one 4096x2048 picture per airline in the layout of geo.py, placed by real door positions
import sys,os; W4='/work/w4'; sys.path[:0]=[W4,W4+'/dev/b752']
import numpy as np; from PIL import Image,ImageFilter; from geo import *
A_='/work/originals/flightgear/fgdata/AI/Aircraft/757/Textures/%s/757-200-tex.png'; B='/work/originals/fgmembers/757-200/Models/'; OUT=W4+'/dev/b75f/paint/'; os.makedirs(OUT,exist_ok=True)
src=open(W4+'/dev/b763/paint.py').read(); exec(src[src.index('def crisp'):src.index('def clean')]) # the sharpener of the 767
u2x=lambda u,r:(.504002-u)/.020614 if r else (u-.501200)/.020614
NOM=[-18.94,-12.65,8.94]; NOM0={'DHL':-18.42} # FlightGear metres of front door, front cargo door, rear cargo door in this picture
RE=[5.05,10.95,31.78]
v2z=lambda v,r:(v-(.4691 if r else .7172))/.020614
def sample(im,x,z,r): # colour at (metres aft of FlightGear's middle, height), hull and fin share one side view
    h,w=im.shape[:2]; u=(.504002-.020614*x) if r else (.5012+.020614*x); v=.020614*z+(.4691 if r else .7172)
    px=(u*w-.5).clip(0,w-1.01); py=((1-v)*h-.5).clip(0,h-1.01); a=px.astype(int); b=py.astype(int); f=(px-a)[...,None]; g=(py-b)[...,None]
    return (im[b,a]*(1-f)+im[b,a+1]*f)*(1-g)+(im[b+1,a]*(1-f)+im[b+1,a+1]*f)*g
Z_,ZA=[-1.6,-1.01,.62,2.45,3.12,3.3],[1.6,2.08,3.557,5.366,5.98,6.1]
LEf=lambda z:X(37.94+(z-4.4)*(42.99-37.94)/5.2); TEf=lambda z:X(43.61+(z-4.4)*(45.62-43.61)/5.2)
LEa=lambda z:15.16+(z-6.8)*(21.26-15.16)/6.; TEa=lambda z:21.61+(z-6.8)*(23.68-21.61)/6.
def clean(im,air): # windscreen, cargo doors, main cargo door outline and passenger door outlines go: the model has its own.  Numbers are pixels of the 1024 px picture
    a=np.asarray(im).astype('f4').copy(); f=a.shape[0]//1024; o=a.copy(); n=lambda v:int(round(v*f))
    def across(x0,x1,y0,y1):
        x0,x1,y0,y1=map(n,(x0,x1,y0,y1)); t=np.linspace(0,1,x1-x0)[None,:,None]; a[y0:y1,x0:x1]=a[y0:y1,x0-1][:,None]*(1-t)+a[y0:y1,x1][:,None]*t
    def down(x0,x1,y0,y1):
        x0,x1,y0,y1=map(n,(x0,x1,y0,y1)); t=np.linspace(0,1,y1-y0)[:,None,None]; a[y0:y1,x0:x1]=a[y0-1,x0:x1][None]*(1-t)+a[y1,x0:x1][None]*t
    def copy(x0,x1,y0,y1,dx,dy,src): x0,x1,y0,y1,dx,dy=map(n,(x0,x1,y0,y1,dx,dy)); a[y0:y1,x0:x1]=src[y0+dy:y1+dy,x0+dx:x1+dx]
    fill=lambda x0,x1,y0,y1,c: a.__setitem__((slice(n(y0),n(y1)),slice(n(x0),n(x1))),c); bg=a[2,2].copy(); main=np.array((255,204,0),'f4') if air=='DHL' else bg; tail={'FedEx':(42,0,120),'UPS':(36,18,1),'DHL':(255,204,0)}[air]
    for x0,x1,y0,y1 in ((33,83,187,209),(939,998,444,465)): fill(x0,x1,y0,y1,main)
    fill(136,144,165,175,main); fill(885,894,419,429,main) # green marks
    def swap(x0,x1,y0,y1,c): q=a[n(y0):n(y1),n(x0):n(x1)]; q[np.abs(q-bg).max(2)<9]=c
    if air=='DHL': swap(0,1024,120,236,main); swap(0,1024,370,490,main)
    swap(955,1024,150,205,tail); swap(0,64,405,458,tail)
    e=1 if f==1 else .5
    if air=='UPS': across(181,182.5,168,223); across(270.25,271.75,168,223); fill(178,275,168,175,bg); fill(178,275,215.5,222.5,bg)
    else:
        fill(178,275,167,178,main)
        if air=='FedEx': copy(173,298,176,217,556,253,o); down(178,243,217,223); down(243,275,217,221); a[n(221):n(236),n(180):n(243)]=a[2,2]; copy(799,803,474,489,-556,-253,o); fill(761,799,469,497,bg); a[n(489):n(496),n(799):n(804)]=a[2,2]; a[n(469):n(474),n(799):n(804)]=a[2,2]
        else: copy(136,308,180,217,577,253,o); across(180,184,217,223); across(269,273,217,223); down(178,275,215,218)
    if air!='FedEx': across(762.5,803,469.5,496)
    across(303,349,469.5,496); across(103.5 if air!='DHL' else 114,123.5 if air!='DHL' else 134.5,173,219)
    if air=='FedEx': fill(903,928,425,474,bg)
    return Image.fromarray(a.round().clip(0,255).astype('u1'))
KX=X(np.array([-.44,-.2,.5,1.1,2,4,5.6,7.1,21,25,33,34.1,35.6,37.1,38.6,40.1,41.6,43.1,44.6,45.38])); KF=np.array([.3,.0,-.4,-.65,-.75,-.85,-.90,-.92,-.92,-1.,-1.,-.89,-.71,-.49,-.21,.07,.36,.67,1.12,1.39])
from uvfit import load,comps
_a=[o for o in load('/work/originals/flightgear/fgdata/AI/Aircraft/757/Models/757-200.ac') if o['name']=='airframe'][0]; _V,_G=comps(_a); _L=[l for l in _G.values() if len(l)==218][0]; _P=np.array([_V[q[0]] for s in _L for q in s]); _x=np.unique(_P[:,0].round(2)); KA=(_x,np.array([_P[np.abs(_P[:,0]-x)<.02][:,2].min() for x in _x])); print('keel of the paint source',[(float(a),round(float(b),2)) for a,b in zip(*KA)])
def paste(o,p,im): o[p[1]:p[1]+im.shape[0],p[0]:p[0]+im.shape[1]]=im
ual=np.asarray(Image.open(B+'Liveries/UAL.png').convert('RGB')).astype('f4')
for air in sys.argv[1:] or ['FedEx','UPS','DHL']:
    raw=Image.open(A_%air).convert('RGB'); ra=np.asarray(raw).astype('f4'); im=np.asarray(crisp(clean(raw,air)) if raw.width<2000 else clean(raw,air)).astype('f4'); FF=raw.width//1024; white=ra[2,2].copy(); o=np.zeros((H,W,3),'f4')+white
    for r in (1,0):
        k='R' if r else 'L'; xs=[0.]+RE+[46.85]; xa=[-23.49,NOM0.get(air,NOM[0]),*NOM[1:],23.51]; print(air,k,[round(q+23.49,2) for q in xa])
        XX,ZZ=np.meshgrid((np.arange(W)+.5-8)/S,ZT-(np.arange(378)+.5)/S); x=np.interp(XX,xs,xa); z=np.interp(ZZ,Z_,ZA)
        kf=np.interp(XX,KX,KF); ka=np.interp(np.where(XX<46.2,np.minimum(x,16.8),x),KA[0],KA[1])+.11; lo=ZZ<.62; q=((ZZ-kf)/np.maximum(.62-kf,.25)).clip(0,1); z=np.where(lo,ka+(3.557-ka)*q,z); z=np.where(kf>.37,np.maximum(z,ka+(ZZ-kf).clip(0)),z)  # the belly follows the keel line of each body
        crown=np.interp(x,[-23.5,-22,-20.5,-19,12.0,13.2,15.3,18,21,23.5],[4.2,4.9,5.6,5.93,5.93,5.75,5.5,5.2,4.85,4.5]); x=np.clip(x,-23.45,23.45) # stay below the fin's picture
        x=np.where(lo&(XX<46.2),np.minimum(x,16.8),x); paste(o,(0,HR if r else HL),sample(im,x,np.minimum(z,crown),r))
        XX,ZZ=np.meshgrid(FX0+(np.arange(1040)+.5)/S,FZ1-(np.arange(682)+.5)/S); z=np.minimum(5.98+(ZZ-3.12)*(13.02-5.98)/(9.97-3.12),12.93); t=(XX-LEf(ZZ))/(TEf(ZZ)-LEf(ZZ)); x=LEa(z)+(.012+t*.972).clip(0.012,.984)*(TEa(z)-LEa(z)); c=sample(im,x,z,r); c[t<-.03]=white; paste(o,FR if r else FL,c)
    cw=np.median(ra[740*FF:790*FF,480*FF:520*FF].reshape(-1,3),0); print('cowl',cw,'white',white)
    c=ual[CO[1]:CO[1]+165,CO[0]:CO[0]+505]; base=np.median(c[40:120,150:250].reshape(-1,3),0); print('cowl picture',base); q=(c/base).clip(0,1.1); d=np.abs(q-q.mean(2,keepdims=True)).max(2)>.05; bg=(np.abs(c-85).max(2)<30)|d; bg=np.asarray(Image.fromarray(bg.astype('u1')*255).filter(ImageFilter.MaxFilter(5)))>0; bg[:, [i for i in range(c.shape[1]) if (np.abs(c[:,i]-85).max(1)<30).mean()<.02 and 0]]=0; q[bg]=1; q=np.asarray(Image.fromarray((q*200).astype('u1')).resize((int(505*CS),int(165*CS)),Image.BICUBIC)).astype('f4')/200; paste(o,COWL,(q*cw).clip(0,255))
    paste(o,FLAT,np.zeros((200,200,3),'f4')+cw)
    tip,line=tuple(white),None; w_=np.zeros((250,280,3),'f4')+np.array(tip); zz=4.35-(np.arange(250)+.5)/S
    if line: w_[zz<1.78]=cw; w_[(zz<1.86)&(zz>=1.78)]=line
    paste(o,WL,w_)
    for p,(a,b) in ((NDR,(643,555)),(NDL,(682,770))): # nose gear doors: the strip with the fleet number, front edge first
        s=np.asarray(raw.crop((min(a,b)*FF,541*FF,max(a,b)*FF,572*FF)).resize((280,100),Image.LANCZOS)).astype('f4'); s=s[:,::-1] if a>b else s; paste(o,p,s if air!='Default' else np.zeros((100,280,3),'f4')+cw)
    Image.fromarray(o.round().clip(0,255).astype('u1')).save(OUT+air+'.png')
w=crisp(Image.open(B+'Liveries/UAL.png').convert('RGB')); q=np.asarray(w).astype('f4').copy(); r=q[1000:2020,755:1590]; r[:]=np.where(r<150,150-(150-r)*.25,r); Image.fromarray(q.round().astype('u1')).save(OUT+'wing.png') # the tailplane's black shadows get lighter

g=np.zeros((256,512,3),'f4')+22 # wheel discs: the source's two hubs on black rubber
for i,(x_,y_,r_) in enumerate(((88,41,24.5),(438,103,27))):
    s=np.asarray(w.resize((4096,4096)).crop([int(4*(v)) for v in (x_-r_,y_-r_,x_+r_,y_+r_)]).resize((192,192),Image.LANCZOS)).astype('f4'); a,b=np.meshgrid(np.arange(192)-95.5,np.arange(192)-95.5); R_=np.hypot(a,b); m=((95-R_)/2).clip(0,1)[...,None]; s=np.where(R_[...,None]<26,np.maximum(s,95),s)*1.25
    q_=g[32:224,256*i+32:256*i+224]; q_[:]=q_*(1-m)+s.clip(0,235)*m
Image.fromarray(g.round().astype('u1')).save(OUT+'tyre.png')
