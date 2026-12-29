# Which parts of the skin wear the paint of an aircraft with a nickname. The game paints it while it runs (assets/aircraft/own.js). `kit.py Own [type ...]` makes them.
# Own.webp of a type has no colours: red is how much of a dot belongs to the body and the fin, green to the engines, blue to the tips of the wings. The rest stays as in Default.webp: metal, windows, wings.
import os,numpy as np
from PIL import Image
import geom,kit,sister
from geom import W,HT,SS,BODY,FIN,ENG,TIP,GDOOR
def parts(t):
    a=kit.Aircraft(t); w,h=W*SS,HT*SS; K=np.zeros((h,w,3),'f4'); c=a.cls
    for i,m in enumerate(((c==BODY)|(c==FIN)|(c==GDOOR),c==ENG,c==TIP)): K[a.ys[m],a.xs[m],i]=1
    k=K.reshape(HT,SS,W,SS,3).mean((1,3)); base=np.asarray(Image.open(f'{geom.A}/{geom.sheet(t)}/Default.webp').convert('RGB')).astype('f4'); lum=base.min(2)
    e=c==ENG; ring=np.zeros((HT,W),bool); fr=np.zeros(len(a.xs),bool) # as in kit.py: the bare metal of the engines
    for n in a.F['eng']: fr|=e&(np.abs(a.P[:,0]-n['x'])<n['r']*1.6)&(a.P[:,2]<n['z0']+.2*(n['z1']-n['z0']))
    ring[a.ys[fr]//SS,a.xs[fr]//SS]=True; metal=np.where(ring,((228-lum)/22).clip(0,1),((150-lum)/30).clip(0,1))*(k[...,1]>.5); k*=1-metal[...,None]
    return a,Image.fromarray((k*255).round().astype('u1'))
def make(types):
    for t in types:
        a,im=parts(t); d=f'{kit.B}/out/{t}'; os.makedirs(d,exist_ok=True)
        for s in sister.of(t): im=sister.join(im,parts(s)[1],s) # who shares these pictures
        im.save(f'{d}/Own.webp',lossless=True,quality=100,method=6); print(t,'Own',os.path.getsize(f'{d}/Own.webp')//1024,'KB',flush=True)
