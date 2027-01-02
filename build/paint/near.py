# near.py <type> <paint> <places> <heights>: the colour of a picture of the game there, as a description would write it. To paint over something in one that came with a model: near.py b739 AlaskaAirlines 'L1,1;L1,13' '-0.7;0.9'
import sys, numpy as np; import geom,kit; from PIL import Image
t,n=sys.argv[1:3]; a=kit.Aircraft(t); g=np.asarray(Image.open(f'{geom.A}/{geom.sheet(t)}/{n}.webp').convert('RGB')).astype('f4'); b=np.asarray(Image.open(f'{geom.A}/{geom.WHITE.get(t,geom.sheet(t))}/Default.webp').convert('RGB')).astype('f4')
ys,xs=a.ys//geom.SS,a.xs//geom.SS; z=a.P[:,2]; body=a.cls==geom.BODY; lum=b.min(2); wh=np.percentile(lum[lum>200],70)
for x in sys.argv[3].split(';'):
  for v in sys.argv[4].split(';'):
    p=x.split(',') ; zz=a.x([p[0],float(p[1])]) if len(p)>1 else a.x(float(x)); m=body&(abs(z-zz)<.25)&(abs(a.v-float(v))<.05); c=g[ys[m],xs[m]]/(b[ys[m],xs[m]]/wh).clip(.3,1.02); c=np.median(c,0).clip(0,255).round().astype(int); print(x,v,'#%02x%02x%02x'%tuple(c))
