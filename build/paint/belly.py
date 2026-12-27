# belly.py <type>: after belly.mjs, copies what every picture of the type shows on the underside to its new place, so that no airline looks different. Then bash setup.sh, and paint the airline that has its name there.
import glob,json,os,sys,numpy as np
from PIL import Image
H=os.path.dirname(os.path.abspath(__file__)); t=sys.argv[1]; T=np.array(json.load(open(f'{H}/work/geo/{t}.belly.json')),'f8')
for f in sorted(glob.glob(f'{H}/../../assets/aircraft/{t}/*.webp')):
    im=np.asarray(Image.open(f).convert('RGB')).astype('f4'); out=im.copy(); h,w=im.shape[:2]; best=np.full((h,w),-9.)
    for old,new in T*[w,h]-.5:
        lo=np.floor(new.min(0)).astype(int)-5; hi=np.ceil(new.max(0)).astype(int)+5; X,Y=np.meshgrid(np.arange(max(lo[0],0),min(hi[0],w-1)+1),np.arange(max(lo[1],0),min(hi[1],h-1)+1)); a,b,c=new
        d=(b[1]-c[1])*(a[0]-c[0])+(c[0]-b[0])*(a[1]-c[1])
        if abs(d)<1e-6: continue
        u=((b[1]-c[1])*(X-c[0])+(c[0]-b[0])*(Y-c[1]))/d; v=((c[1]-a[1])*(X-c[0])+(a[0]-c[0])*(Y-c[1]))/d; e=np.minimum(np.minimum(u,v),1-u-v)
        x,y=X.clip(new[:,0].min(),new[:,0].max()),Y.clip(new[:,1].min(),new[:,1].max()); near=np.maximum(abs(X-x),abs(Y-y))<=5; m=near&(e>best[Y,X]) # inside a triangle, or up to five points beside the last one, so that nothing else shines in at the edge
        k=np.stack([u,v,1-u-v],-1)[m].clip(0,1); k/=k.sum(1,keepdims=True); q=(k@old).clip(0,[w-1.001,h-1.001]); i,j=q[:,0].astype(int),q[:,1].astype(int); fx,fy=(q[:,0]-i)[:,None],(q[:,1]-j)[:,None]
        out[Y[m],X[m]]=(im[j,i]*(1-fx)+im[j,i+1]*fx)*(1-fy)+(im[j+1,i]*(1-fx)+im[j+1,i+1]*fx)*fy; best[Y[m],X[m]]=e[m]
    Image.fromarray(out.round().clip(0,255).astype('u1')).save(f,quality=92,method=5); print(os.path.basename(f),os.path.getsize(f)//1024,'KB')
