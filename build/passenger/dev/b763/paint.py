# FlightGear's 1024 px pictures -> 4096 px with crisp edges (flat colours: every edge between the two colours beside it is made steep again)
import sys,os; import numpy as np
from PIL import Image, ImageFilter
A='/work/originals/flightgear/fgdata/AI/Aircraft/'; OUT='/work/w4/dev/b763/paint/'; os.makedirs(OUT,exist_ok=True)
def crisp(im,k=4,gain=2.6):
    w,h=im.size; a=np.asarray(im).astype('f4'); up=lambda x,f:np.stack([np.asarray(Image.fromarray(x[...,c]).resize((w*k,h*k),f)) for c in range(3)],2)
    b=np.pad(a,((1,1),(1,1),(0,0)),'edge'); W=[b[1+y:1+y+h,1+x:1+x+w] for y in(-1,0,1) for x in(-1,0,1)]; best=np.zeros((h,w),'f4')-1; P=a.copy();Q=a.copy()
    for i in range(9): # the two colours in each 3x3 window that differ most
        for j in range(i+1,9):
            d=((W[i]-W[j])**2).sum(2); m=d>best; best[m]=d[m]; f=(W[i].sum(2)<=W[j].sum(2))[...,None]; lo=np.where(f,W[i],W[j]); hi=np.where(f,W[j],W[i]); P[m]=lo[m]; Q[m]=hi[m]
    I=up(a,Image.BICUBIC); lo,hi=up(P,Image.BILINEAR),up(Q,Image.BILINEAR); D=hi-lo; n=(D**2).sum(2,keepdims=True); t=(((I-lo)*D).sum(2,keepdims=True)/np.maximum(n,1)).clip(0,1); t2=((t-.5)*gain+.5).clip(0,1)
    # smooth shading (metal, tyres) stays as it is: only strong steps are sharpened
    w_=((np.sqrt(n)-36)/50).clip(0,1); return Image.fromarray((I+(t2-t)*D*w_).round().clip(0,255).astype('u1'))
def clean(im,air):
    a=np.asarray(im).astype(int).copy()
    if air=='Default': # red dots left over on the rudder lines
        for y0,y1,x0,x1 in ((0,190,0,215),(740,930,780,1024)):
            b=a[y0:y1,x0:x1]; m=(b[...,0]-b[...,1]>14); b[m]=[214,214,214]
    return Image.fromarray(a.astype('u1'))
for air in sys.argv[1:] or ['Default','UnitedAirlines','Delta','UzbekistanAirways']:
    im=Image.open(A+f'767/Textures/{air}/763-tex.png').convert('RGB'); crisp(clean(im,air)).save(OUT+air+'.png'); print(air)
