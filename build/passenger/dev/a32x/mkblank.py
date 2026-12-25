# a plain white A320 in the model's own picture layout: the 80th percentile of many airlines' pictures, so that every title disappears and windows, doors and panel lines stay
import numpy as np, os
from PIL import Image
Image.MAX_IMAGE_PIXELS=None
B='/work/originals/legoboyvdlp/a320-family-liveries/Liveries/'; D=os.path.dirname(os.path.abspath(__file__))
F=['CFM/4k/'+n for n in 'AFR CFG CSA ENT FIN GAP IRA MMA PGT TAP LAO JON'.split()]+['IAE/4k/'+n for n in 'ART SAA THY VIV VTI'.split()]+['PW-NEO/4k/'+n for n in 'KZR SWR'.split()]+['CFM-NEO/4k/'+n for n in 'IBE SAS'.split()]
A=[]
for f in F:
    im=Image.open(B+f+'-fuselage.png').convert('RGB'); im=im.resize((4096,4096),Image.LANCZOS) if im.width!=4096 else im
    a=np.asarray(im); w=np.array([np.bincount(a[300:1700,800:3400,c].ravel(),minlength=256)[200:].argmax()+200 for c in range(3)]); print(f,im.size,'body white',w); A.append((np.minimum(1,a/w)*255).astype('u1'))
A=np.stack(A); out=np.zeros((4096,4096,3),'u1')
for y in range(0,4096,128): out[y:y+128]=np.percentile(A[:,y:y+128],80,axis=0).round().astype('u1')
# the fin: too many logos for a percentile, so white, only the dark gap in front of the rudder stays
def fin(o):
    y,x=slice(1762,2613),slice(3140,4060); f=o[y,x].astype(int); Y,X=np.mgrid[y,x]; k=(f.max(2)<150)&(np.ptp(f,axis=2)<60); out_=(Y>2270)&(X>3948-(Y-2275)*90/335); f=np.where((k|out_)[...,None],f,255); g=~out_&k; f[g]=f[g].mean(1)[:,None]; o[y,x]=f; return o
out=fin(out); Image.fromarray(out).save(D+'/blank320.png'); Image.fromarray(out).crop((0,240,4096,1780)).resize((2048,770),Image.LANCZOS).save(D+'/blank_view.png')
