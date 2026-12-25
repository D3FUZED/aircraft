# side.py <type> <livery> <R|L|B> [from to] [px per metre]  -> shots/<type>_side_<R|L|B>.png
# flat picture of the right side, left side or belly with a grid in metres: across = metres from the nose tip, up = metres above the ground (belly: metres right of the middle)
import sys,json,numpy as np
from PIL import Image,ImageDraw
t,l,sd=sys.argv[1:4]; a=[float(x) for x in sys.argv[4:]]; D=np.load(f'full/{t}/tri.npz'); T=np.asarray(Image.open(f'liv/{t}/{l}.png').convert('RGB')); H,W=T.shape[:2]
P,U=D['P'].astype(float),D['U']; k=D['K']; P,U=P[k<2],U[k<2]; n0=P[:,:,2].min(); L=np.ptp(P[:,:,2]); z0,z1=(a+[0,L])[:2] if len(a)>1 else (0,L); s=a[2] if len(a)>2 else min(60,1900/(z1-z0))
if sd=='B': X,Y,Q=P[:,:,2]-n0,P[:,:,0],-P[:,:,1]; y0,y1=-4,4
else: g=1 if sd=='R' else -1; X,Y,Q=P[:,:,2]-n0,P[:,:,1],P[:,:,0]*g; y0,y1=0,float(P[np.abs(P[:,:,0]).max(1)<1][:,:,1].max()); y1=min(y1,(y1 if len(a)<2 else 9.5))
if sd!='B':
    m=np.abs(P[:,:,0]).max(1)<4.2; X,Y,Q,U=X[m],Y[m],Q[m],U[m]
w,h=int((z1-z0)*s),int((y1-y0)*s); Z=np.full((h,w),-1e9); I=np.full((h,w,3),(150,170,190),'u1')
for x,y,q,u in zip(X,Y,Q,U):
    px,py=(x-z0)*s,(y1-y)*s
    if px.max()<0 or px.min()>w or py.max()<0 or py.min()>h: continue
    i0,i1=max(0,int(px.min())),min(w-1,int(px.max())+1); j0,j1=max(0,int(py.min())),min(h-1,int(py.max())+1)
    if i1<i0 or j1<j0: continue
    A,B=np.meshgrid(np.arange(i0,i1+1),np.arange(j0,j1+1)); d=(py[1]-py[2])*(px[0]-px[2])+(px[2]-px[1])*(py[0]-py[2])
    if abs(d)<1e-6: continue
    a_=((py[1]-py[2])*(A-px[2])+(px[2]-px[1])*(B-py[2]))/d; b_=((py[2]-py[0])*(A-px[2])+(px[0]-px[2])*(B-py[2]))/d; c_=1-a_-b_; m=(a_>=-.01)&(b_>=-.01)&(c_>=-.01); zz=a_*q[0]+b_*q[1]+c_*q[2]; m&=zz>Z[j0:j1+1,i0:i1+1]
    uu=a_*u[0,0]+b_*u[1,0]+c_*u[2,0]; vv=a_*u[0,1]+b_*u[1,1]+c_*u[2,1]; col=T[((1-vv)*H-.5).round().clip(0,H-1).astype(int),(uu*W-.5).round().clip(0,W-1).astype(int)]
    Z[j0:j1+1,i0:i1+1][m]=zz[m]; I[j0:j1+1,i0:i1+1][m]=col[m]
im=Image.fromarray(I); 
if sd=='L': pass
d=ImageDraw.Draw(im); st=1 if s<90 else .5
for v in np.arange(np.ceil(z0/st)*st,z1,st): x=(v-z0)*s; d.line([(x,0),(x,h)],fill=(255,0,160) if v%5==0 else (255,150,210)); d.text((x+2,2),f'{v:g}',fill=(200,0,120))
for v in np.arange(np.ceil(y0/st)*st,y1,st): y=(y1-v)*s; d.line([(0,y),(w,y)],fill=(120,190,255)); d.text((2,y+1),f'{v:g}',fill=(0,60,200))
im.save(f'shots/{t}_side_{sd}.png'); print(f'shots/{t}_side_{sd}.png',im.size)
