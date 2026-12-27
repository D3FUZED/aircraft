# side.py <out.png> <type/paint> ...: quick look at a finished picture on the aircraft: left side, right side, and both close up at nose and tail. No lights, no shadows.
import sys,os,numpy as np; from PIL import Image,ImageDraw
import geom; from geom import B,W,HT
from comp import comps
def view(t,img,side,w,z0,z1,y0,y1):
    a,part,c=comps(t); P=a[...,:3]; U=a[...,3:]; k=w/(z1-z0); h=int((y1-y0)*k); sg=-1 if side=='left' else 1
    q=np.stack([(P[...,2]-z0)*k if side=='left' else (z1-P[...,2])*k,(y1-P[...,1])*k],2); d=P[...,0]*sg; D=np.full((h,w),-99.,'f4'); X=np.zeros((h,w,3),'f4'); X[:]=(150,172,190); T=np.asarray(img).astype('f4')
    n=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]); n/=np.maximum(1e-9,np.linalg.norm(n,axis=1,keepdims=True)); vis=(n[:,0]*sg>.02); lit=.72+.28*np.clip(n[:,1]*.55+n[:,0]*sg*.75,0,1)
    for i in np.nonzero(vis)[0]:
        p=q[i]; lo=np.floor(p.min(0)).astype(int); hi=np.ceil(p.max(0)).astype(int)
        if hi[0]<0 or hi[1]<0 or lo[0]>=w or lo[1]>=h: continue
        lo=lo.clip(0); hi=np.minimum(hi,[w-1,h-1]); de=(p[1,1]-p[2,1])*(p[0,0]-p[2,0])+(p[2,0]-p[1,0])*(p[0,1]-p[2,1])
        if abs(de)<1e-9: continue
        xx,yy=np.meshgrid(np.arange(lo[0],hi[0]+1),np.arange(lo[1],hi[1]+1)); u=((p[1,1]-p[2,1])*(xx-p[2,0])+(p[2,0]-p[1,0])*(yy-p[2,1]))/de; v=((p[2,1]-p[0,1])*(xx-p[2,0])+(p[0,0]-p[2,0])*(yy-p[2,1]))/de; s=1-u-v; m=(u>=-.001)&(v>=-.001)&(s>=-.001); dd=u*d[i,0]+v*d[i,1]+s*d[i,2]; Y,XX=yy[m],xx[m]; ok=dd[m]>D[Y,XX]; Y,XX=Y[ok],XX[ok]
        D[Y,XX]=dd[m][ok]; tx=(u[m][ok]*U[i,0,0]+v[m][ok]*U[i,1,0]+s[m][ok]*U[i,2,0])*T.shape[1]-.5; ty=(u[m][ok]*U[i,0,1]+v[m][ok]*U[i,1,1]+s[m][ok]*U[i,2,1])*T.shape[0]-.5
        x0=tx.clip(0,T.shape[1]-2).astype(int); y_=ty.clip(0,T.shape[0]-2).astype(int); fx=(tx-x0).clip(0,1)[:,None]; fy=(ty-y_).clip(0,1)[:,None]
        X[Y,XX]=((T[y_,x0]*(1-fx)+T[y_,x0+1]*fx)*(1-fy)+(T[y_+1,x0]*(1-fx)+T[y_+1,x0+1]*fx)*fy)*lit[i]
    return Image.fromarray(X.clip(0,255).astype('u1'))
def sheet(t,img,full=1800):
    M=geom.META[t]; L=M['len']; y0,y1=-.2,M['height']+.4; a=[view(t,img,s,full,M['nose']-.5,M['tail']+.5,y0,y1) for s in ('left','right')]; n=.24*L; w=full//2; cr=M['crown']
    b=[view(t,img,s,w,M['nose']-.3,M['nose']+n+4,0,cr+1.2) for s in ('left','right')]+[view(t,img,s,w,M['tail']-n*1.25,M['tail']+.4,cr*.35,y1) for s in ('left','right')]
    h=sum(i.height for i in a)+b[0].height+b[2].height+30; o=Image.new('RGB',(full,h),(255,255,255)); y=0
    for i in a: o.paste(i,(0,y)); y+=i.height+10
    for i,j in ((0,1),(2,3)): o.paste(b[i],(0,y)); o.paste(b[j],(w,y)); y+=b[i].height+5
    return o
if __name__=='__main__':
    o=[]
    for a in sys.argv[2:]: t,n=a.split('/'); f=f'{B}/out/{t}/{n}.webp'; f=f if os.path.exists(f) else f'{geom.A}/{t}/{n}.webp'; o.append(sheet(t,Image.open(f).convert('RGB')))
    w=max(i.width for i in o); r=Image.new('RGB',(w,sum(i.height+20 for i in o)),(255,255,255)); y=0
    for i in o: r.paste(i,(0,y)); y+=i.height+20
    r.save(sys.argv[1])
