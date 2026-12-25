# FlightGear's background 757-200 paint (fgdata/AI/Aircraft/757, 1024 px, GPL) -> one 4096x2048 picture per airline in the layout of geo.py, placed by real door positions
import sys,os; W4='/work/w4'; sys.path[:0]=[W4,W4+'/dev/b752']
import numpy as np; from PIL import Image,ImageFilter; from geo import *
A_='/work/originals/flightgear/fgdata/AI/Aircraft/757/Textures/%s/757-200-tex.png'; B='/work/originals/fgmembers/757-200/Models/'; OUT=W4+'/dev/b752/paint/'; os.makedirs(OUT,exist_ok=True)
src=open(W4+'/dev/b763/paint.py').read(); exec(src[src.index('def crisp'):src.index('def clean')]) # the sharpener of the 767
u2x=lambda u,r:(.504002-u)/.020614 if r else (u-.501200)/.020614
PX={'L':[124.2,318.2,834.4],'R':[905.1,710.7,194.8]} # door middles in the picture (1024 px): doors 1, 2, 4
REAL={'L':[5.05,13.99,38.23],'R':[4.78,13.99,38.23]}
v2z=lambda v,r:(v-(.4691 if r else .7172))/.020614
def sample(im,x,z,r): # colour at (metres aft of FlightGear's middle, height), hull and fin share one side view
    h,w=im.shape[:2]; u=(.504002-.020614*x) if r else (.5012+.020614*x); v=.020614*z+(.4691 if r else .7172)
    px=(u*w-.5).clip(0,w-1.01); py=((1-v)*h-.5).clip(0,h-1.01); a=px.astype(int); b=py.astype(int); f=(px-a)[...,None]; g=(py-b)[...,None]
    return (im[b,a]*(1-f)+im[b,a+1]*f)*(1-g)+(im[b+1,a]*(1-f)+im[b+1,a+1]*f)*g
Z_,ZA=[-1.6,-1.01,.62,2.45,3.12,3.3],[1.6,2.08,3.557,5.366,5.98,6.1]
LEf=lambda z:X(37.94+(z-4.4)*(42.99-37.94)/5.2); TEf=lambda z:X(43.61+(z-4.4)*(45.62-43.61)/5.2)
LEa=lambda z:15.16+(z-6.8)*(21.26-15.16)/6.; TEa=lambda z:21.61+(z-6.8)*(23.68-21.61)/6.
def clean(im): # the windscreen, the cargo doors and small marks around them go: the model has its own
    a=np.asarray(im).astype('f4').copy()
    for x0,x1,y0,y1 in ((33,83,187,209),(939,998,444,465)): a[y0:y1,x0:x1]=a[y0-1,x0-1]
    for x0,x1,y0,y1 in ((758,808,464,498),(303,349,464,498)):
        t=np.linspace(0,1,x1-x0)[None,:,None]; a[y0:y1,x0:x1]=a[y0:y1,x0-1][:,None]*(1-t)+a[y0:y1,x1][:,None]*t
    return Image.fromarray(a.round().astype('u1'))
KX=X(np.array([-.44,-.2,.5,1.1,2,4,5.6,7.1,21,25,33,34.1,35.6,37.1,38.6,40.1,41.6,43.1,44.6,45.38])); KF=np.array([.3,.0,-.4,-.65,-.75,-.85,-.90,-.92,-.92,-1.,-1.,-.89,-.71,-.49,-.21,.07,.36,.67,1.12,1.39])
from uvfit import load,comps
_a=[o for o in load('/work/originals/flightgear/fgdata/AI/Aircraft/757/Models/757-200.ac') if o['name']=='airframe'][0]; _V,_G=comps(_a); _L=[l for l in _G.values() if len(l)==218][0]; _P=np.array([_V[q[0]] for s in _L for q in s]); _x=np.unique(_P[:,0].round(2)); KA=(_x,np.array([_P[np.abs(_P[:,0]-x)<.02][:,2].min() for x in _x])); print('keel of the paint source',[(float(a),round(float(b),2)) for a,b in zip(*KA)])
def paste(o,p,im): o[p[1]:p[1]+im.shape[0],p[0]:p[0]+im.shape[1]]=im
TIP={'UnitedAirlines':((23,56,120),(190,112,50)),'Delta':((26,58,108),None),'Default':((229,229,229),None)}
ual=np.asarray(Image.open(B+'Liveries/UAL.png').convert('RGB')).astype('f4')
for air in sys.argv[1:] or ['Default','UnitedAirlines','Delta']:
    raw=Image.open(A_%air).convert('RGB'); ra=np.asarray(raw).astype('f4'); im=np.asarray(crisp(clean(raw))).astype('f4'); white=ra[2,2].copy(); o=np.zeros((H,W,3),'f4')+white
    for r in (1,0):
        k='R' if r else 'L'; xs=[0.]+REAL[k]+[46.85]; xa=[-23.49]+[u2x(p/1024,r) for p in PX[k]]+[23.51]; print(air,k,[round(q+23.49,2) for q in xa])
        XX,ZZ=np.meshgrid((np.arange(W)+.5-8)/S,ZT-(np.arange(378)+.5)/S); x=np.interp(XX,xs,xa); z=np.interp(ZZ,Z_,ZA)
        kf=np.interp(XX,KX,KF); ka=np.interp(np.where(XX<46.2,np.minimum(x,16.8),x),KA[0],KA[1])+.11; lo=ZZ<.62; q=((ZZ-kf)/np.maximum(.62-kf,.25)).clip(0,1); z=np.where(lo,ka+(3.557-ka)*q,z); z=np.where(kf>.37,np.maximum(z,ka+(ZZ-kf).clip(0)),z)  # the belly follows the keel line of each body
        crown=np.interp(x,[-23.5,-22,-20.5,-19,12.0,13.2,15.3,18,21,23.5],[4.2,4.9,5.6,5.93,5.93,5.75,5.5,5.2,4.85,4.5]); x=np.clip(x,-23.45,23.45) # stay below the fin's picture
        x=np.where(lo&(XX<46.2),np.minimum(x,16.8),x); paste(o,(0,HR if r else HL),sample(im,x,np.minimum(z,crown),r))
        XX,ZZ=np.meshgrid(FX0+(np.arange(1040)+.5)/S,FZ1-(np.arange(682)+.5)/S); z=np.minimum(5.98+(ZZ-3.12)*(13.02-5.98)/(9.97-3.12),12.93); t=(XX-LEf(ZZ))/(TEf(ZZ)-LEf(ZZ)); x=LEa(z)+(.012+t*.972).clip(0.012,.984)*(TEa(z)-LEa(z)); c=sample(im,x,z,r); c[t<-.03]=white; paste(o,FR if r else FL,c)
    cw=np.median(ra[740:790,480:520].reshape(-1,3),0); print('cowl',cw,'white',white)
    c=ual[CO[1]:CO[1]+165,CO[0]:CO[0]+505]; base=np.median(c[40:120,150:250].reshape(-1,3),0); print('cowl picture',base); q=(c/base).clip(0,1.1); d=np.abs(q-q.mean(2,keepdims=True)).max(2)>.05; bg=(np.abs(c-85).max(2)<30)|d; bg=np.asarray(Image.fromarray(bg.astype('u1')*255).filter(ImageFilter.MaxFilter(5)))>0; bg[:, [i for i in range(c.shape[1]) if (np.abs(c[:,i]-85).max(1)<30).mean()<.02 and 0]]=0; q[bg]=1; q=np.asarray(Image.fromarray((q*200).astype('u1')).resize((int(505*CS),int(165*CS)),Image.BICUBIC)).astype('f4')/200; paste(o,COWL,(q*cw).clip(0,255))
    paste(o,FLAT,np.zeros((200,200,3),'f4')+cw)
    tip,line=TIP[air]; w_=np.zeros((250,280,3),'f4')+np.array(tip); zz=4.35-(np.arange(250)+.5)/S
    if line: w_[zz<1.78]=cw; w_[(zz<1.86)&(zz>=1.78)]=line
    paste(o,WL,w_)
    for p,(a,b) in ((NDR,(643,555)),(NDL,(682,770))): # nose gear doors: the strip with the fleet number, front edge first
        s=np.asarray(raw.crop((min(a,b),541,max(a,b),572)).resize((280,100),Image.LANCZOS)).astype('f4'); s=s[:,::-1] if a>b else s; paste(o,p,s if air!='Default' else np.zeros((100,280,3),'f4')+cw)
    Image.fromarray(o.round().clip(0,255).astype('u1')).save(OUT+air+'.png')
w=crisp(Image.open(B+'Liveries/UAL.png').convert('RGB')); q=np.asarray(w).astype('f4').copy(); r=q[1000:2020,755:1590]; r[:]=np.where(r<150,150-(150-r)*.25,r); Image.fromarray(q.round().astype('u1')).save(OUT+'wing.png') # the tailplane's black shadows get lighter

g=np.zeros((256,512,3),'f4')+22 # wheel discs: the source's two hubs on black rubber
for i,(x_,y_,r_) in enumerate(((88,41,24.5),(438,103,27))):
    s=np.asarray(w.resize((4096,4096)).crop([int(4*(v)) for v in (x_-r_,y_-r_,x_+r_,y_+r_)]).resize((192,192),Image.LANCZOS)).astype('f4'); a,b=np.meshgrid(np.arange(192)-95.5,np.arange(192)-95.5); R_=np.hypot(a,b); m=((95-R_)/2).clip(0,1)[...,None]; s=np.where(R_[...,None]<26,np.maximum(s,95),s)*1.25
    q_=g[32:224,256*i+32:256*i+224]; q_[:]=q_*(1-m)+s.clip(0,235)*m
Image.fromarray(g.round().astype('u1')).save(OUT+'tyre.png')
