# colour of Alaska's body at places in the 737-900 background sheet (pixels, as on its left side), from the curves of art_alaska.py
import os,numpy as np
H=os.path.dirname(os.path.abspath(__file__)); N=np.polynomial.chebyshev
def load(): return dict(np.load(H+'/cache/alaska_waves.npz'))
def waves(R,x,y,pal,order,px): # px: width of the soft edge in sheet pixels
    x=np.asarray(x,'f8'); y=np.asarray(y,'f8')-40; t=x-y; n=x+y; col=np.zeros(x.shape+(3,))+np.array(pal[order[0]],float)
    for k in range(len(order)-1):
        lo,hi=R[f'r{k}']; C=R[f'c{k}']; w=lambda t:(t-lo)/(hi-lo)*2-1; D=N.chebder(C)*2/(hi-lo); q=t.clip(lo,hi); e=N.chebval(w(q),C); d=N.chebval(w(q),D).clip(-1,1); d=np.where((t<lo)&(k==0),1.,np.where((t>hi)&(k<4),-1.,d)); e=e+(t-q)*d; s=(n-e)/np.sqrt(1+d*d)/np.sqrt(2)
        if k<3: # above its end the edge bends smoothly into the upright, as in the sheet (all three together)
            h2=R['r2'][1]; e2=N.chebval(1.,R['c2']); x0,y0=(h2+e2)/2,(e2-h2)/2; up=y<y0; s=np.where(up,x-x0-4.4*(1-np.exp(-np.maximum(y0-y,0)/8))-(.4 if k<2 else 0),s)
        g=(s/px+.5).clip(0,1)[...,None]; col=col*(1-g)+np.array(pal[order[k+1]],float)*g
    return col
if __name__=='__main__':
    from PIL import Image; from art_alaska import PAL,ORDER
    x,y=np.meshgrid(np.arange(560,880,.25),np.arange(150,316,.25)); Image.fromarray(waves(load(),x,y,PAL,ORDER,.25).round().astype('u1')).save(H+'/cache/waves.png')
