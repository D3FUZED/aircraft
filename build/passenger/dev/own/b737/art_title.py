# The word "Alaska" as a clean outline: the four pictures of it in FlightGear's own background aircraft (AI/Aircraft/738 and 739, AlaskaAirlines, left and right side; GPL v2) laid over each other, so that what one window hides is seen in another. -> cache/alaska_title.npy (coverage, 8 x the size of the 738 picture)
import os,numpy as np
from PIL import Image
H=os.path.dirname(os.path.abspath(__file__)); F='/work/originals/flightgear/fgdata/AI/Aircraft/'; NV=np.array([0,65,106.]); WH=np.array([230.]*3); S=8
def cover(f,box,flip):
    a=np.asarray(Image.open(F+f).convert('RGB')).astype(float); x0,y0,x1,y1=box; a=a[y0:y1,x0:x1]; a=a[:,::-1] if flip else a; d=NV-WH; t=((a-WH)@d)/(d@d); r=np.abs(a-WH-t[...,None]*d).max(2); ok=r<7
    bad=~ok
    for dy,dx in((0,1),(0,-1),(1,0),(-1,0)): bad=bad|np.roll(~ok,(dy,dx),(0,1))
    return t.clip(0,1),~bad
B=[('738/Textures/AlaskaAirlines/738-tex.png',(154,198,376,278),0),('738/Textures/AlaskaAirlines/738-tex.png',(656,490,878,570),0),('739/Textures/AlaskaAirlines/73J-tex.png',(153,232,370,306),0),('739/Textures/AlaskaAirlines/73J-tex.png',(653,920,870,994),0)]
I=[cover(*b) for b in B]
def cubic(a,x,y): # Catmull-Rom sampling
    h,w=a.shape; i=np.floor(x).astype(int); j=np.floor(y).astype(int); f=x-i; g=y-j; W=lambda t:[-.5*t+t*t-.5*t**3,1-2.5*t*t+1.5*t**3,.5*t+2*t*t-1.5*t**3,-.5*t*t+.5*t**3]; A,C=W(f),W(g); o=0
    for n in range(4):
        for m in range(4): o=o+C[n]*A[m]*a[(j+n-1).clip(0,h-1),(i+m-1).clip(0,w-1)]
    return o
def smp(I,x,y): t,k=I; k=k.astype(float); w=cubic(k,x,y); return np.where(w>.05,cubic(t*k,x,y)/np.maximum(w,.05),0),np.where((x>=0)&(y>=0)&(x<=t.shape[1]-1)&(y<=t.shape[0]-1),w,0).clip(0,1)**2
h,w=I[0][0].shape; X,Y=np.meshgrid(np.arange(w)*1.,np.arange(h)*1.)
def bb(t): m=t>.5; xs=np.nonzero(m.sum(0)>1)[0]; ys=np.nonzero(m.sum(1)>1)[0]; return xs.min(),xs.max(),ys.min(),ys.max()
b0=bb(I[0][0]*I[0][1]); T=[(1.,0.,1.,0.)]
for q in I[1:]:
    b=bb(q[0]*q[1]); p=np.array([(b[1]-b[0])/(b0[1]-b0[0]),0,(b[3]-b[2])/(b0[3]-b0[2]),0]); p[1]=b[0]-p[0]*b0[0]; p[3]=b[2]-p[2]*b0[2]
    def err(p): v,k=smp(q,p[0]*X+p[1],p[2]*Y+p[3]); k=k*I[0][1]; return (((v-I[0][0])**2)*k).sum()/k.sum()
    st=np.array([.01,1.,.01,1.]); e=err(p)
    while st[1]>.01:
        go=False
        for c in range(4):
            for s in(1,-1):
                z=p.copy(); z[c]+=s*st[c]; 
                if c in(0,2): z[c+1]-=s*st[c]*(w/2 if c==0 else h/2)
                f=err(z)
                if f<e: e,p,go=f,z,True
        if not go: st/=2
    T.append(tuple(p)); print('fit',np.round(p,3),'rms',round(e**.5,4))
x,y=np.meshgrid((np.arange(w*S)+.5)/S-.5,(np.arange(h*S)+.5)/S-.5); num=den=0
for q,p in zip(I,T): v,k=smp(q,p[0]*x+p[1],p[2]*y+p[3]); num=num+v*k; den=den+k
print('least cover',den.min()); c=num/np.maximum(den,1e-3); m=(den<.05); print('hidden everywhere',m.sum()); 
def G(a,r):
    for ax in(0,1): a=sum(np.roll(a,d,ax) for d in range(-r,r+1))/(2*r+1)
    return a
gx=(x>4)&(x<w-5)&(y>4)&(y<h-5); m&=gx; c[~gx]=0; m=G(m.astype(float),2)>0; c=np.where(m,G(c,20),c) # narrow slits that no picture shows: smooth continuation
s1=np.array([[-.6,1],[-1.45,1]]) # directions of the upright strokes and of the long stroke of the A
for _ in range(400):
    n=c.copy(); 
    for (dx,dy),reg in zip(s1,(x>47,x<=47)):
        k=6; sh=lambda q:np.roll(c,(q*k,int(round(q*k*dx))),(0,1)); v=(sh(1)+sh(-1))/2*.8+(np.roll(c,1,1)+np.roll(c,-1,1)+np.roll(c,1,0)+np.roll(c,-1,0))/4*.2; n=np.where(m&reg,v,n)
    c=n
for r in(2,2): c=G(c,r)
# the outline as closed lines, calmed along their length (the steps of the small pictures go, real corners stay)
def lines(c): # marching squares at .5
    seg={}; h,w=c.shape; b=c>.5; k=b[:-1,:-1]*1+b[:-1,1:]*2+b[1:,1:]*4+b[1:,:-1]*8; I=lambda a,b_:(.5-a)/(b_-a)
    for y,x in zip(*np.nonzero((k>0)&(k<15))):
        v=k[y,x]; T=('t',y,x); B=('t',y+1,x); L=('l',y,x); R=('l',y,x+1)
        for a,q in {1:[(L,T)],2:[(T,R)],3:[(L,R)],4:[(R,B)],5:[(L,T),(R,B)],6:[(T,B)],7:[(L,B)],8:[(B,L)],9:[(B,T)],10:[(T,R),(B,L)],11:[(B,R)],12:[(R,L)],13:[(R,T)],14:[(T,L)]}[int(v)]: seg[a]=q
    pt=lambda e:(e[2]+I(c[e[1],e[2]],c[e[1],e[2]+1]),e[1]) if e[0]=='t' else (e[2],e[1]+I(c[e[1],e[2]],c[e[1]+1,e[2]])); out=[]
    while seg:
        a=next(iter(seg)); p=[]
        while a in seg: p.append(pt(a)); a=seg.pop(a)
        if len(p)>60: out.append(np.array(p))
    return out
def calm(p,s=26,tol=3.4): # p: closed line
    q=np.r_[p,p[:1]]; d=np.r_[0,np.cumsum(np.hypot(*np.diff(q,axis=0).T))]; n=int(d[-1]); t=np.arange(n)*d[-1]/n; p=np.stack([np.interp(t,d,q[:,i]) for i in(0,1)],1); f=np.fft.fftfreq(n)*n/d[-1]; gs=lambda a,s:np.real(np.fft.ifft(np.fft.fft(a,axis=0)*np.exp(-2*(np.pi*s*f)**2)[:,None],axis=0)); a=gs(p,6); b=gs(p,s); r=np.hypot(*(b-a).T); m=r
    for k in range(-18,19): m=np.maximum(m,np.roll(r,k))
    w=((m-tol)/3).clip(0,1); w=gs(w[:,None],10); return b*(1-w)+a*w
from PIL import ImageDraw
Z=4; im=Image.new('L',(c.shape[1]*Z,c.shape[0]*Z),0)
for p in lines(c):
    e=calm(p); o=Image.new('L',im.size,0); ImageDraw.Draw(o).polygon([((x+.5)*Z,(y+.5)*Z) for x,y in e],fill=255); im=Image.fromarray(np.asarray(im)^np.asarray(o)) # holes inside letters
c=np.asarray(im.reduce(Z)).astype('f4')/255
np.save(H+'/cache/alaska_title.npy',c); Image.fromarray((c*255).astype('u1')).save(H+'/cache/alaska_title.png')
