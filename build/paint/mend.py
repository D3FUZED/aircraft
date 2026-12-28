# mend.py: repairs that every picture of some types needs when it was made from somebody else's sheet. A picture from kit.py has them, because the white picture has them.
#   $PY mend.py <type> [Name ...]   repairs pictures of the game, without a name all of this type
# The fan of the 737 and the 777 came from photographs without a known source: its place is plain dark, and the game draws a fan with real blades in front of it. The cockpit windows of the A350 were white inside their black rims.
import os,sys,functools,numpy as np, geom
from comp import comps
from PIL import Image,ImageDraw,ImageFilter
SPOT={'b738':(473,769,612,892),'b739':(605,638,745,780),'b737':(1884,531,2026,662),'b772':(1690,757,1790,900),'b77w':(455,803,563,922)}
DARK=(38,40,43)
# Marks of real companies in the sheets that the white pictures were made from, and what is beside them takes their place: the ball of an alliance beside a door of the 767, and the badge of the engine maker on the A350. (x0,y0,x1,y1, 1: from above and below, 0: from the sides)
MARK={'b763':[(239,306,252,319,1)],'a359':[(180,83,192,118,0),(380,83,392,117,0)]}
RING={'b737':(2016,705,2026,714)} # the front ring of the engine takes its colour from here, and it was the black of the tyre beside it. It is bare metal
def cover(im,x0,y0,x1,y1,up):
    a=np.asarray(im).astype('f4').copy(); n=y1-y0 if up else x1-x0; w=((np.arange(n)+1)/(n+1))[:,None]
    if up: a[y0:y1,x0:x1]=a[y0-1,x0:x1][None]*(1-w[:,None])+a[y1,x0:x1][None]*w[:,None]
    else: a[y0:y1,x0:x1]=a[y0:y1,x0-1][:,None]*(1-w[None])+a[y0:y1,x1][:,None]*w[None]
    return Image.fromarray(a.round().astype('u1'))
@functools.cache
def spot(t):
    a,part,c=comps(t); U=a[...,3:]*[2048,1024]; x0,y0,x1,y1=SPOT[t]; ins=(U[...,0].min(1)>=x0)&(U[...,0].max(1)<=x1)&(U[...,1].min(1)>=y0)&(U[...,1].max(1)<=y1)
    q=U[ins].reshape(-1,2); m=np.median(q,0); q=q[np.hypot(*(q-m).T)<75]; lo,hi=np.percentile(q,.5,0),np.percentile(q,99.5,0); m=(lo+hi)/2; r=float((hi-lo).max()/2)
    far=np.hypot(U[...,0]-m[0],U[...,1]-m[1]).max(1)>r*1.1; O=Image.new('L',(2048,1024)); d=ImageDraw.Draw(O)
    for u in U[far]: d.polygon([tuple(map(float,p)) for p in u],fill=255,outline=255)
    M=Image.new('L',(2048,1024)); ImageDraw.Draw(M).ellipse([m[0]-r*1.22,m[1]-r*1.22,m[0]+r*1.22,m[1]+r*1.22],fill=255)
    M=np.asarray(M)&~np.asarray(O.filter(ImageFilter.MaxFilter(5))); return Image.fromarray(M)
def mend(im,t):
    for m in MARK.get(t,()): im=cover(im,*m)
    if t in SPOT: im=im.copy(); im.paste(DARK,mask=spot(t))
    if t in RING: im=im.copy(); im.paste((200,203,208),RING[t])
    if t=='a359': im=im.copy(); im.paste((30,33,38),(971,910,980,918)) # all panes take their colour from this one spot
    return im
if __name__=='__main__':
    t,names=sys.argv[1],sys.argv[2:] or [f[:-5] for f in sorted(os.listdir(f'{geom.A}/{sys.argv[1]}')) if f.endswith('.webp')]
    for n in names: f=f'{geom.A}/{t}/{n}.webp'; mend(Image.open(f).convert('RGB'),t).save(f,quality=90,method=5); print(t,n)
