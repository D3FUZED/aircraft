# crisp(img, k): enlarge flat artwork k times with sharp edges. Mixed edge pixels are taken apart into the two plain colours beside them, the shares are enlarged smoothly, the winner is drawn.
import numpy as np
from PIL import Image
def crisp(a,k,pal,tol=16,res=26):
    a=a.astype('f4'); h,w=a.shape[:2]; P=np.array(pal,'f4'); n=len(P); D=np.sqrt(((a[:,:,None]-P[None,None])**2).sum(-1)); lab=np.where(D.min(-1)<tol,D.argmin(-1),-1)
    cov=np.zeros((h,w,n+1),'f4'); ys,xs=np.nonzero(lab>=0); cov[ys,xs,lab[ys,xs]]=1; pad=np.pad(lab,2,constant_values=-1)
    for y,x in zip(*np.nonzero(lab<0)):
        c=[q for q in np.unique(pad[y:y+5,x:x+5]) if q>=0]; best=None
        for i in range(len(c)):
            for j in range(i+1,len(c)):
                d=P[c[j]]-P[c[i]]; t=float(np.clip(np.dot(a[y,x]-P[c[i]],d)/np.dot(d,d),0,1)); e=np.linalg.norm(P[c[i]]+d*t-a[y,x]); 
                if best is None or e<best[0]: best=(e,c[i],c[j],t)
        if best and best[0]<res: cov[y,x,best[1]]=1-best[3]; cov[y,x,best[2]]=best[3]
        else: cov[y,x,n]=1
    up=lambda c:np.asarray(Image.fromarray(c).resize((w*k,h*k),Image.BICUBIC)); C=np.stack([up(cov[...,i]) for i in range(n+1)],-1).clip(0,1); raw=np.stack([up(a[...,i]) for i in range(3)],-1)
    W=C**6; W/=W.sum(-1,keepdims=True)+1e-9; return ((W[...,:n,None]*P[None,None]).sum(2)+W[...,n:]*raw).clip(0,255)
