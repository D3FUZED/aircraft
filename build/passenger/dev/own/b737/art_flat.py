# Flat airline artwork from the background aircraft's sheets (fgdata AI/Aircraft/738 and 739, GPL v2) made large and sharp: every pixel is taken apart into the plain colours of the paint, drawn windows, doors and lines are left out and closed from beside, then all is enlarged and cut again at the edges.
import os,sys,numpy as np
from PIL import Image
H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H); F='/work/originals/flightgear/fgdata/AI/Aircraft/'; S=6
img=lambda f:np.asarray(Image.open(F+f).convert('RGB')).astype('f4')
R4=((0,1),(0,-1),(1,0),(-1,0))
def dil(m,n=1):
    for _ in range(n): m=m|np.roll(m,1,0)|np.roll(m,-1,0)|np.roll(m,1,1)|np.roll(m,-1,1)
    return m
def members(a,pal,tol=9): # share of every plain colour in every pixel; pixels that are no mix of two of them are unknown
    pal=np.array(pal,'f4'); K=len(pal); h,w=a.shape[:2]; d=np.abs(a[:,:,None]-pal).max(3); near=d.argmin(2); pure=d.min(2)<4; M=np.zeros((h,w,K),'f4'); ok=pure.copy(); M[pure]=np.eye(K,dtype='f4')[near[pure]]
    here=np.stack([dil(pure&(near==k),2) for k in range(K)],2); best=np.full((h,w),1e9,'f4')
    for i in range(K):
        for j in range(i+1,K):
            v=pal[j]-pal[i]; t=(((a-pal[i])@v)/(v@v)).clip(0,1); r=np.abs(a-pal[i]-t[...,None]*v).max(2); m=~pure&here[...,i]&here[...,j]&(r<best)&(r<tol); best[m]=r[m]; M[m]=0; M[m,i]=1-t[m]; M[m,j]=t[m]; ok|=m
    return M,ok
def close(M,ok,n=60,smooth=40): # unknown places: first the nearest known colour, then evened out
    M=np.where(ok[...,None],M,0); k=ok.copy()
    for _ in range(n):
        if k.all(): break
        s=np.zeros_like(M); c=np.zeros(k.shape,'f4')
        for dy,dx in R4: r=np.roll(k,(dy,dx),(0,1)); s+=np.roll(M,(dy,dx),(0,1))*r[...,None]; c+=r
        f=~k&(c>0); M[f]=s[f]/c[f][:,None]; k|=f
    u=~ok&k
    for _ in range(smooth): q=sum(np.roll(M,p,(0,1)) for p in R4)/4; M[u]=q[u]
    return M
def big(a): # enlarged S times, pixel centres kept
    h,w=a.shape; return np.asarray(Image.fromarray(a.astype('f4'),'F').resize((w*S,h*S),Image.BICUBIC))
def cut(M,pal,soft=1): # one plain colour per place, then half size so that edges get soft steps
    L=np.stack([big(M[...,k]) for k in range(M.shape[2])],2).argmax(2); c=np.array(pal,'f4')[L]; h,w=c.shape[:2]; return c.reshape(h//2,2,w//2,2,3).mean((1,3))
def noline(a,d): # the rudder line is grey (130) laid over the paint, half see-through; the Default sheet shows how much of it lies where
    al=((230-d.min(2,keepdims=True))*2.294/230).clip(0,.6); m=(np.ptp(d,axis=2)<2)&(d[...,0]>178)&(d[...,0]<229); return np.where(m[...,None],((a-al*130)/(1-al)).clip(0,255),a)
def used(t,side): # sheet pixels that the background aircraft's body and fin really use
    from fgshape import glb; from PIL import ImageDraw
    P,U,N=glb(t); m=(N=='body')&(np.abs(P[...,0]).max(1)<2)&(np.ptp(P[...,1],1)>=0)&((P[...,0].mean(1)<0)==(side<0)); im=Image.new('L',(4096,4096)); d=ImageDraw.Draw(im)
    for u in U[m]:
        d.polygon([(float(a*4096),float(b*4096)) for a,b in u],fill=255)
    return np.asarray(im.reduce(4))>250
