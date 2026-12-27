# art.py: carries flat artwork (names, fin paint, stripes) from FlightGear's background A380 (fgdata AI/Aircraft/A380/Textures, GPL v2, by Ian (Yves) Tolosa) to any scale with sharp edges.
# Every sheet pixel is read as a mix of the few inks of that artwork; the shares are enlarged eight times and the strongest ink wins, so edges come out as clean curves.
# The drawn windows, doors and small marks are one layer that is the same in every sheet: thin grey lines are divided out, and under the dark ones each edge is run on from both sides.
import numpy as np
from PIL import Image,ImageFilter,ImageDraw
F='/work/originals/flightgear/fgdata/AI/Aircraft/A380/Textures/'; PXM=13.7138; UP=8; N0=30
sheet=lambda l:np.pad(np.asarray(Image.open(F+l+'/388-tex.png').convert('RGB')).astype('f4'),((N0,N0),(N0,N0),(0,0)),'edge')
# place on the aircraft (z from the nose, y above the ground, metres) -> sheet pixel; the background model shows both sides as plain side views
def px(z,y,sd): return (1010.03-PXM*z,341.255-PXM*y) if sd>0 else (13.72+PXM*z,1034.505-PXM*y)
def filt(m,k,f): return np.asarray(Image.fromarray((m*255).astype('u1')).filter(f(k)))>0
LAYER=sheet('Default')
def grow(a,m,n): # fill unknown places from their neighbours
    a=np.where(m[...,None],a,0).astype('f4'); m=m.copy()
    for _ in range(n):
        if m.all(): break
        s=np.zeros_like(a); c=np.zeros(m.shape,'f4')
        for dy,dx in ((0,1),(0,-1),(1,0),(-1,0)): r=np.roll(m,(dy,dx),(0,1)); s+=np.roll(a,(dy,dx),(0,1))*r[...,None]; c+=r
        f=(~m)&(c>0); a[f]=s[f]/c[f][:,None]; m|=f
    return a,m
def edges(w,k): # points where a share passes one half, between two known pixels
    P=[]
    for ax in(0,1):
        a=w if ax else w.T; q=k if ax else k.T; d0,d1=a[:,:-1]-.5,a[:,1:]-.5; m=(d0*d1<0)&q[:,:-1]&q[:,1:]; j,i=np.nonzero(m); t=d0[m]/(d0[m]-d1[m]); P.append(np.stack([i+t,j] if ax else [j,i+t],1))
    return np.concatenate(P).astype('f4')
def slope(E): # direction square to the edge at each edge point, from the edge points round about
    N=np.zeros_like(E)
    for c in range(0,len(E),1500):
        d=E[None,:,:]-E[c:c+1500,None,:]; w=np.exp(-(d**2).sum(2)/(2*2.2**2)); w[w<.02]=0; m=(w[...,None]*d).sum(1)/w.sum(1)[:,None]; q=d-m[:,None]; M=np.einsum('ab,abi,abj->aij',w,q,q); N[c:c+1500]=np.linalg.eigh(M)[1][:,:,0]
    return N
def bridge(W,known,R=7): # unknown places: distance to the edge of each ink, carried on as a plane from the known pixels round about, ring by ring; straight and gently bent edges run on unbroken
    H,Wd,n=W.shape; Q,_=grow(W,known,40)
    if known.all(): return Q
    reach=filt(known,23,ImageFilter.MaxFilter); near=filt(~known,2*R+1,ImageFilter.MaxFilter)&known; D=np.zeros((H,Wd,n),'f4'); ny,nx=np.nonzero(near)
    for k in range(n):
        E=edges(W[...,k],known); D[...,k]=np.where(W[...,k]>.5,12,-12)
        if not len(E): continue
        nrm=slope(E)
        for c in range(0,len(ny),1500):
            j,i=ny[c:c+1500],nx[c:c+1500]; q=(i[:,None]-E[None,:,0])**2+(j[:,None]-E[None,:,1])**2; m=q.argmin(1); d=np.sqrt(q[np.arange(len(m)),m]); t=np.abs((i-E[m,0])*nrm[m,0]+(j-E[m,1])*nrm[m,1]); w=W[j,i,k]; D[j,i,k]=np.where((w>.02)&(w<.98),w-.5,np.sign(w-.5)*np.maximum(t,.35*d).clip(0,12)) # measured square to the edge, also past its end
    g=np.arange(-R,R+1); GX,GY=np.meshgrid(g,g); known=known.copy()
    while True:
        ys,xs=np.nonzero(filt(known,3,ImageFilter.MaxFilter)&~known&reach); done=[]
        if not len(ys): return Q
        for y,x in zip(ys,xs):
            j=(GY+y).ravel(); i=(GX+x).ravel(); ok=(j>=0)&(i>=0)&(j<H)&(i<Wd); j,i,gx,gy=j[ok],i[ok],GX.ravel()[ok],GY.ravel()[ok]; ok=known[j,i]; j,i,gx,gy=j[ok],i[ok],gx[ok],gy[ok]; D0=D[j,i]
            if len(j)<8 or (np.abs(D0-D0[0]).max()<.01): done.append(D0.mean(0) if len(j) else D[y,x]); continue
            A=np.stack([np.ones(len(j)),gx,gy],1); w=np.exp(-(gx**2+gy**2)/(2*2.6**2)); M=(A*w[:,None]).T@A+np.diag([1e-6,1e-3,1e-3]); done.append(np.linalg.solve(M,(A*w[:,None]).T@D0)[0])
        for y,x,v in zip(ys,xs,done):
            o=(v+.5).clip(0,1); D[y,x]=v
            if o.max()<.5: o[v.argmax()]=.5
            Q[y,x]=o/max(o.sum(),1e-6); known[y,x]=True
def moved(a,dx,dy): # picture shifted by parts of a pixel
    im=[Image.fromarray(a[...,k]) for k in range(a.shape[2])]; return np.stack([np.asarray(i.transform(i.size,Image.AFFINE,(1,0,-dx,0,1,-dy),Image.BICUBIC)) for i in im],2)
def join(T,mk,B,liv,box,pad,flip,g,void): # the hidden places of one side from the other side
    h,w=mk.shape; best=(1e9,)
    def cut(ox,oy):
        c=(slice(box[1]-pad+oy+N0,box[1]-pad+oy+N0+h),slice(box[0]-pad+ox+N0,box[0]-pad+ox+N0+w)); t=sheet(liv)[c]; m=np.abs(LAYER[c]-230).max(2)>4; return (t[:,::-1],m[:,::-1]) if flip else (t,m)
    for oy in range(-4,5):
        for ox in range(-6,7):
            t,m=cut(ox,oy); q=~mk&~m; e=np.abs(t-T)[q].mean()
            if e<best[0]: best=(e,ox,oy)
    t0,m0=cut(*best[1:]); t0=t0.copy(); q=(0,)
    best=(best[0],0,0)
    for dy in np.arange(-.75,.76,.125):
        for dx in np.arange(-.75,.76,.125): t=moved(t0,dx,dy); m=filt(m0,3,ImageFilter.MaxFilter); k=~mk&~m; k[:2]=k[-2:]=False; k[:,:2]=k[:,-2:]=False; e=np.abs(t-T)[k].mean(); best=min(best,(e,float(dx),float(dy)))
    t=moved(t0,*best[1:]).clip(0,255); m=filt(m0,3,ImageFilter.MaxFilter); T=T.copy(); q=mk&~m; T[q]=t[q]; print('   twin',liv,box,'fits within',round(best[0],2)); return T,mk&~q
class Art:
    # box: sheet pixels; inks: list of colours, or of (colour, [more shades]) for shaded artwork; the ground stays clear
    # twin: box of the same piece on the other side of the aircraft (flip: mirrored); its windows and door lines cover other places, so it fills what is hidden here
    # thin: thin lines are divided out, else bridged like the dark ones; soft: rounds the pixel steps off (sheet pixels), for the big shapes
    # patch: strokes that windows and doors hide on both sides, drawn in by hand: corners in the sheet and number of the ink
    # marks: the sheet has the layer of windows and lines here; extra: other marks in the way; void: places that do not belong to this piece; out: True where the sheet is used by the model (elsewhere the paint is run on)
    def __init__(s,liv,box,inks,shaded=False,marks=True,extra=(),void=(),out=None,cut=.5,ground=(230,230,230),pad=6,snap=True,twin=None,flip=False,thin=True,soft=0,patch=()):
        x0,y0,x1,y1=box; s.x0,s.y0=x0-pad,y0-pad; w,h=x1-x0+2*pad,y1-y0+2*pad; c_=(slice(s.y0+N0,s.y0+N0+h),slice(s.x0+N0,s.x0+N0+w)); T=sheet(liv)[c_].copy(); B=LAYER[c_]; K=np.zeros((h,w),bool)
        G=[(ground,0)]+[(c,i+1) for i,q in enumerate(inks) for c in ([q[0]]+list(q[1]) if isinstance(q[0],(tuple,list)) else [q])]; C=np.array([g[0] for g in G],'f4'); gi=np.array([g[1] for g in G]); n=gi.max()+1
        for a,b,c,d in void: T[max(0,b-s.y0):max(0,d-s.y0),max(0,a-s.x0):max(0,c-s.x0)]=C[0]
        mk=(np.abs(B-230).max(2)>4) if marks else K.copy()
        for a,b,c,d in extra: K[max(0,b-s.y0):max(0,d-s.y0),max(0,a-s.x0):max(0,c-s.x0)]=True
        if out is not None: K|=~np.pad(out,N0)[c_]
        if snap: # the exact ink: the usual colour of the pixels near the one that was named
            for i in range(len(C)):
                q=(np.abs(T-C[i]).max(2)<9)&~K&~mk
                if q.sum()>12: C[i]=np.median(T[q],0)
        pure=[filt((np.abs(T-c).max(2)<14)&~K,5,ImageFilter.MaxFilter) for c in C]
        def share(T):
            best=np.full((h,w),1e9,'f4'); W=np.zeros((h,w,n),'f4')
            for i in range(len(C)):
                for j in range(i,len(C)):
                    if i==j: f=np.ones((h,w),'f4'); e=((T-C[i])**2).sum(2)
                    else: d=C[i]-C[j]; f=(((T-C[j])*d).sum(2)/(d*d).sum()).clip(0,1); e=((T-C[j]-f[...,None]*d)**2).sum(2)+4
                    if len(C)>2: e=e+900*(~pure[i])+900*(~pure[j])
                    q=e<best; best[q]=e[q]; v=np.zeros((int(q.sum()),n),'f4'); v[:,gi[i]]+=f[q]; v[:,gi[j]]+=1-f[q]; W[q]=v
            return W,best
        if twin is not None: T,mk=join(T,mk,B,liv,twin,pad,flip,C[0],[(a-x0,b-y0,c-x0,d-y0) for a,b,c,d in void]); B=np.where(mk[...,None],B,230)
        W,e=share(T)
        if mk.any():
            W2,e2=share((T*230/np.maximum(B,1)).clip(0,255)); light=mk&(B.min(2)>130)&(e2<500) if thin else mk&False; W[light]=W2[light]; T=np.where(light[...,None],(T*230/np.maximum(B,1)).clip(0,255),T); dark=mk&~light; K|=dark|(filt(mk&(B.min(2)<=130),3,ImageFilter.MaxFilter)&~light&mk)|(filt(filt(mk&(B.max(2)<120),5,ImageFilter.MaxFilter),3,ImageFilter.MinFilter))
        s.pad=pad; s.K=K; W=bridge(W,~K); big=np.stack([np.asarray(Image.fromarray(W[...,k]).resize((w*UP,h*UP),Image.BICUBIC)) for k in range(n)],2)
        if soft: big=np.stack([np.asarray(Image.fromarray(((big[...,k]+.5)/2*255).clip(0,255).astype('u1')).filter(ImageFilter.GaussianBlur(soft*UP)))/127.5-.5 for k in range(n)],2)
        big[...,0]-=(.5-cut)*2; s.lab=big.argmax(2).astype('u1')
        for P,k in patch: m=Image.new('L',(w*UP,h*UP)); ImageDraw.Draw(m).polygon([((a-s.x0)*UP,(b-s.y0)*UP) for a,b in P],fill=1); s.lab[np.asarray(m)>0]=k
        s.col=np.array([C[gi==k][0] for k in range(n)]); s.field=None; s.box=(s.x0,s.y0,s.x0+w,s.y0+h)
        if shaded: # inside each ink the shading of the sheet, taken well away from its edge
            lb=s.lab[::2,::2]; s.field=s.col[lb].astype('f4')
            for k in range(1,n):
                m=filt((W[...,k]>.93)&~K,3,ImageFilter.MinFilter); q,g=grow(T,m,14); q[~g]=s.col[k]; up=np.stack([np.asarray(Image.fromarray(q[...,i]).resize((w*UP//2,h*UP//2),Image.BICUBIC)) for i in range(3)],2); t=lb==k; s.field[t]=up[t]
            s.field,_=grow(s.field,lb>0,6)
    def at(s,x,y,step): # colour and cover at sheet positions x,y; step: size of one drawing point in sheet pixels (four samples each)
        A=np.zeros(x.shape,'f4'); R=np.zeros(x.shape+(3,),'f4'); H,W=s.lab.shape; pad=s.pad
        for dx,dy in((-.25,-.25),(.25,-.25),(-.25,.25),(.25,.25)):
            i=np.floor((x+dx*step-s.x0)*UP).astype(int); j=np.floor((y+dy*step-s.y0)*UP).astype(int); ok=(i>=pad*UP)&(j>=pad*UP)&(i<W-pad*UP)&(j<H-pad*UP); l=np.zeros(x.shape,'u1'); l[ok]=s.lab[j[ok],i[ok]]; on=l>0; A+=on*.25
            c=s.col[l] if s.field is None else np.zeros(x.shape+(3,),'f4')
            if s.field is not None: c[on]=s.field[(j[on]//2).clip(0,s.field.shape[0]-1),(i[on]//2).clip(0,s.field.shape[1]-1)]
            R+=c*on[...,None]*.25
        return R/np.maximum(A,1e-6)[...,None],A
class Pic: # a small picture as it is (flags, crests), only enlarged smoothly; clear: this colour lets the paint below through
    def __init__(s,liv,box,clear=None):
        T=sheet(liv); x0,y0,x1,y1=box; T=T[y0+N0:y1+N0,x0+N0:x1+N0]; s.x0,s.y0=x0,y0; s.w,s.h=x1-x0,y1-y0; s.box=box; s.t=np.stack([np.asarray(Image.fromarray(T[...,i]).resize((s.w*UP,s.h*UP),Image.BICUBIC)) for i in range(3)],2).clip(0,255); s.clear=clear
    def at(s,x,y,step):
        i=np.floor((x-s.x0)*UP).astype(int); j=np.floor((y-s.y0)*UP).astype(int); ok=(i>=0)&(j>=0)&(i<s.w*UP)&(j<s.h*UP); R=np.zeros(x.shape+(3,),'f4'); R[ok]=s.t[j[ok],i[ok]]; A=ok.astype('f4')
        if s.clear is not None: c=np.array(s.clear,'f4'); A[ok]=(np.abs(R[ok]-c).max(1)/60).clip(0,1); R[ok]=np.where(A[ok][:,None]>.02,(R[ok]-c*(1-A[ok][:,None]))/np.maximum(A[ok][:,None],.02),R[ok]).clip(0,255)
        return R,A
