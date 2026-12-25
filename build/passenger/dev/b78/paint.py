# Airline paint for the detailed 787 bodies. usage: paint.py <type b789|b788|b78x> [livery ...]
# Two sources: FlightGear's small background aircraft (16 px per metre: colours and lettering only; windows, doors and lines come from the detailed body) and the 8k United picture of the 787-10, shifted plug by plug.
import sys,os; W='/work/w4/'; D=W+'dev/b78/'; sys.path.insert(0,D); sys.path.insert(0,W)
import numpy as np
from PIL import Image, ImageFilter
from aifit import tris,A
from fins import edges
Image.MAX_IMAGE_PIXELS=None
R='/work/originals/iskenderwang/787-family/Models/'; S=4096; RW=2240
OWN={'b789':'9','b788':'8','b78x':'10'}; NOSE={'9':-28.98182,'8':-25.73576,'10':-32.00201}
DO={'9':[6.254,18.506,35.72,49.808],'8':[6.262,15.261,32.475,44.031],'10':[6.26,21.526,38.74,55.358]} # painted doors of the detailed bodies, metres from the nose
def own(n,p=None):
    f=D+f'own{n}.npy' if p is None else None
    if f and os.path.exists(f): return np.load(f)
    a=np.asarray(Image.open(p or R+f'787-{n}.png').convert('RGB').reduce(2))[:RW]
    if f: np.save(f,a)
    return a
def raster(n): # position on the body of every texel of the painted parts
    f=D+f'ras{n}.npz'
    if os.path.exists(f): z=np.load(f); return z['P'],z['K']
    P,U,N=tris(R+f'787-{n}.ac'); keep={'fuselage':1,'fwdcargodoor':1,'aftcargodoor':1,'bulkcargodoor':1,'bodyfairing':1,'lhgearibdoor':1,'rhgearibdoor':1,'lhfnosedoor':1,'rhfnosedoor':1,'lhnosedoor':1,'rhnosedoor':1,'fin':2,'rudder':2}
    O=np.zeros((RW,S,3),'f4'); K=np.zeros((RW,S),'u1'); order=sorted(range(len(P)),key=lambda i:keep.get(N[i],0))
    for i in order:
        k=keep.get(N[i],0)
        if not k: continue
        q=np.stack([U[i][:,0]*S-.5,(1-U[i][:,1])*S-.5],1)
        if q[:,1].min()>RW-2: continue
        lo=np.floor(q.min(0)-1).astype(int).clip(0); hi=np.minimum(np.ceil(q.max(0)+1).astype(int),[S-1,RW-1]); X,Y=np.meshgrid(np.arange(lo[0],hi[0]+1),np.arange(lo[1],hi[1]+1)); d=(q[1,1]-q[2,1])*(q[0,0]-q[2,0])+(q[2,0]-q[1,0])*(q[0,1]-q[2,1])
        if abs(d)<1e-9: continue
        a=((q[1,1]-q[2,1])*(X-q[2,0])+(q[2,0]-q[1,0])*(Y-q[2,1]))/d; b=((q[2,1]-q[0,1])*(X-q[2,0])+(q[0,0]-q[2,0])*(Y-q[2,1]))/d; c=1-a-b; e=1.2/max(1,abs(d)**.5); m=(a>=-e)&(b>=-e)&(c>=-e); y,x=Y[m],X[m]
        O[y,x]=a[m][:,None]*P[i][0]+b[m][:,None]*P[i][1]+c[m][:,None]*P[i][2]; K[y,x]=k
    np.savez(f,P=O,K=K); return O,K
def fill(a,m): # holes (m true) from their surroundings: pyramid
    a=a.astype('f4'); w=(~m).astype('f4'); L=[(a*w[...,None],w)]
    while min(L[-1][1].shape)>2:
        q,v=L[-1]; h,k=q.shape[0]//2*2,q.shape[1]//2*2; q,v=q[:h,:k],v[:h,:k]; L.append((q[0::2,0::2]+q[1::2,0::2]+q[0::2,1::2]+q[1::2,1::2],v[0::2,0::2]+v[1::2,0::2]+v[0::2,1::2]+v[1::2,1::2]))
    r=L[-1][0]/np.maximum(L[-1][1],1e-6)[...,None]
    for q,v in L[-2::-1]:
        u=np.asarray(r).repeat(2,0).repeat(2,1); u=np.pad(u,((0,q.shape[0]-u.shape[0]),(0,q.shape[1]-u.shape[1]),(0,0)),'edge'); u=(u+np.roll(u,1,0)+np.roll(u,1,1)+np.roll(u,(1,1),(0,1)))/4; r=np.where((v>0)[...,None],q/np.maximum(v,1e-6)[...,None],u)
    a[m]=r[m]; return a
def across(a,m,side,n=9): # small holes: straight from one side to the other, along the shorter way
    A_=[];R_=[]
    for t in(0,1):
        q=a.transpose(1,0,2) if t else a; k=m.T if t else m; h,w=k.shape; x=np.tile(np.arange(w),(h,1)); l=np.maximum.accumulate(np.where(k,-1,x),1); r=np.minimum.accumulate(np.where(k,w,x)[:,::-1],1)[:,::-1]; run=np.where((l<0)|(r>=w),999,r-l-1); l_,r_=l.clip(0,w-1),r.clip(0,w-1); y=np.arange(h)[:,None]; f=((x-l)/np.maximum(r-l,1))[...,None]; v=q[y,l_]*(1-f)+q[y,r_]*f; A_.append(v.transpose(1,0,2) if t else v); R_.append(run.T if t else run)
    c=np.where(((R_[0]<=R_[1])|(side&(R_[0]<=12)))[...,None],A_[0],A_[1]); ok=m&((np.minimum(*R_)<=n)|(side&(R_[0]<=12))); a=a.copy(); a[ok]=c[ok]; return a.astype('f4'),m&~ok
def grow(m,n): 
    for _ in range(n): m=m|np.roll(m,1,0)|np.roll(m,-1,0)|np.roll(m,1,1)|np.roll(m,-1,1)
    return m
def crisp(a,k=4): # bigger, with clean edges: every pixel moves towards the lighter or the darker side of its surroundings
    h,w=a.shape[:2]; big=np.stack([np.asarray(Image.fromarray(a[...,c].astype('f4'),'F').resize((w*k,h*k),Image.BICUBIC)) for c in range(3)],-1); lum=big@np.array([.35,.45,.2],'f4'); L=Image.fromarray(lum.clip(0,255).round().astype('u1')); s=2*k-1
    hi=np.asarray(L.filter(ImageFilter.MaxFilter(s))).astype('f4'); lo=np.asarray(L.filter(ImageFilter.MinFilter(s))).astype('f4'); rg=hi-lo; t=((lum-lo)/np.maximum(rg,1)).clip(0,1); u=((t-.5)*2.6+.5).clip(0,1); u=u*u*(3-2*u)
    # colour of the light and of the dark side: weighted means
    out=big.copy(); 
    def side(wt):
        W_=np.asarray(Image.fromarray(wt.astype('f4'),'F').filter(ImageFilter.BoxBlur(k*1.4)) if False else blur(wt,k)); return np.stack([blur(big[...,c]*wt,k) for c in range(3)],-1)/np.maximum(W_,1e-4)[...,None]
    hiC=side((t.clip(0,1)**4)+1e-4); loC=side(((1-t).clip(0,1)**4)+1e-4); mix=loC*(1-u[...,None])+hiC*u[...,None]; g=((rg-18)/30).clip(0,1)[...,None]; return (big*(1-g)+mix*g).clip(0,255)
def blur(a,k):
    r=int(k*1.4)
    for ax in(0,1):
        c=np.cumsum(np.pad(a.astype('f8'),[(r+1,r) if i==ax else (0,0) for i in(0,1)],'edge'),ax); n=2*r+1; a=(np.take(c,range(n,c.shape[ax]),ax)-np.take(c,range(0,c.shape[ax]-n),ax))/n
    return a.astype('f4')
def samp(a,x,y):
    h,w=a.shape[:2]; x=x.clip(0,w-1.01); y=y.clip(0,h-1.01); i,j=x.astype(int),y.astype(int); fx,fy=(x-i)[:,None],(y-j)[:,None]; return (a[j,i]*(1-fx)+a[j,i+1]*fx)*(1-fy)+(a[j+1,i]*(1-fx)+a[j+1,i+1]*fx)*fy
AI={'9':dict(t='789',nose=-31.26805,L=(.015675,.50568,.015675,-.013526),R=(-.015675,.494075,.015675,.730374)),'8':dict(t='788',nose=-28.13968,L=(.01732,.504701,.01732,-.01588),R=(-.01732,.495058,.01732,.701168))}
def aidoors(n): # painted doors of the small aircraft: the dark sill under each
    q=AI[n]; a=np.asarray(Image.open(A+f"Textures/Default/{q['t']}-tex.png").convert('L')).astype(int); r=[]
    for y in range(1023,900,-1):
        d=a[y]<100; e=np.flatnonzero(np.diff(np.r_[0,d.astype(int),0])); r=[(s,t) for s,t in zip(e[::2],e[1::2]) if 17<=t-s<=26]
        if len(r)==4: break
    return [(((s+t)/2/1024)-q['L'][1])/q['L'][0]-q['nose'] for s,t in r],y
def twin_ai(a,m): # the word American stands on both sides over different windows: each side fills the other's window holes
    y0,y1,x0,x1=922,962,172,372; best=None
    for oy in range(-770,-758):
        for ox in range(464,474):
            k=~m[y0:y1,x0:x1]&~m[y0+oy:y1+oy,x0+ox:x1+ox]; e=np.abs(a[y0:y1,x0:x1]-a[y0+oy:y1+oy,x0+ox:x1+ox]).sum(2)[k].mean(); best=min(best or (1e9,),(e,oy,ox))
    e,oy,ox=best; print('word offset',best); A_=a.copy(); M=m.copy(); p=(slice(y0,y1),slice(x0,x1)); q=(slice(y0+oy,y1+oy),slice(x0+ox,x1+ox))
    for u,v in((p,q),(q,p)):
        k=m[u]&~m[v]; t=A_[u]; t[k]=a[v][k]; w=M[u]; w[k]=False
    return A_,M
def from_ai(n,air,shift=None):
    q=AI[n]; d=np.asarray(Image.open(A+f"Textures/Default/{q['t']}-tex.png").convert('RGB')).astype(int); a=np.asarray(Image.open(A+f"Textures/{air}/{q['t']}-tex.png").convert('RGB')).astype('f4')
    bg=np.median(d[300:330,20:60].reshape(-1,3),0) if False else np.array([230,230,230]); la,ld=a@np.array([.35,.45,.2]),d@np.array([.35,.45,.2]); wr=np.zeros((1024,1),bool)
    for c in(q['L'],q['R']): r_=int((1-(5.72*c[2]+c[3]))*1024); wr[r_-7:r_+8]=True # rows of the windows
    txt=(la<ld-40)&(ld>120)&((la<110)|(np.ptp(a,2)>60))&~wr; m=grow(np.abs(d-bg).max(2)>9,1)
    m|=wr&grow(m&wr,1); m&=~txt # lettering painted over a door line stays
    if n=='8': # some airlines have the door windows at the other edge of the door
        for c in(q['L'],q['R']):
            r_=int((1-(5.72*c[2]+c[3]))*1024)
            for z in aidoors(n)[0]: u=int(round(((z+q['nose'])*c[0]+c[1])*1024-.5)); t=m[r_-8:r_+9,u-13:u+14].copy(); t[:,:3]=t[:,-3:]=False; v=t[:,::-1]; v=v|np.roll(v,1,1)|np.roll(v,-1,1)|np.roll(v,2,1)|np.roll(v,-2,1)|np.roll(v,3,1)|np.roll(v,-3,1); m[r_-8:r_+9,u-13:u+14]|=v
    if n=='8': # and the sill of the third right door a little further back
        c=q['R']; y_=((1-(aidoors(n)[1]+.5)/1024)-q['L'][3])/q['L'][2]; r_=int((1-(y_*c[2]+c[3]))*1024); u=int(round(((aidoors(n)[0][2]+q['nose'])*c[0]+c[1])*1024-.5)); m[r_-4:r_+5,u-15:u+16]=True
    if air=='BritishAirways': # red marks under the doors belong to the small model
        for c in(q['L'],q['R']):
            r_=int((1-(4.62*c[2]+c[3]))*1024); k_=np.zeros_like(m); k_[r_-1:r_+16]=(a[r_-1:r_+16,:,0]>a[r_-1:r_+16,:,2]+40); k_[r_-1:r_+16]&=(np.abs(((np.arange(1024)+.5)/1024-c[1])/c[0]-q['nose']-np.array(aidoors(n)[0])[:,None])<1.0).any(0); m|=grow(k_,1)
    m|=grow(wr&(a[...,2]>a[...,1]+28)&(np.abs(a[...,0]-a[...,1])<8)&(a[...,1]>70),2) # a purple dot beside some doors of the small model
    if air=='American': a,m=twin_ai(a,m)
    w=((a.min(2,keepdims=True)-120)/100).clip(0,1); a=a*(1+w*(255/230-1)); bg=np.array([255.,255,255]); a,m=across(a,m,grow(wr,4)); a=fill(a,m); big=crisp(a)/bg.astype('f4').mean()
    P,K=raster(n); ys,xs=np.nonzero(K); p=P[ys,xs]; k=K[ys,xs]; x=p[:,0]-NOSE[n]; y=p[:,1]; ad,_=aidoors(n); dy=3.51 if n=='9' else 3.55
    xa=np.interp(x,[0]+DO[n]+[61],[0]+ad+[61+ad[3]-DO[n][3]])+q['nose']; ya=(y+dy).clip(2.15,7.9)
    f=k==2; hs=np.arange(4.4,13.3,.1); T,_,N=tris(R+f'787-{n}.ac'); e=edges(T[np.isin(N,['fin','rudder','chrome'])&(T[:,:,0].min(1)>10)],hs); Q,_,_=tris(A+f"Models/{q['t']}.ac",[q['t']]); top=Q[:,:,1].max(); hq=np.interp(hs,[4.4,13.26],[4.4+dy,top-.02]); g=edges(Q[Q[:,:,0].min(1)>10],hq); ok=~np.isnan(g[:,0])&~np.isnan(e[:,0]); hf=y[f]
    ea,eb,ga,gb=[np.interp(hf,hs[ok],c[ok]) for c in(e[:,0],e[:,1],g[:,0],g[:,1])]; s=((p[f,0]-ea)/(eb-ea)).clip(-.02,1.02); w=((hf-4.4)/1.2).clip(0,1); xf=ga+s*(gb-ga); xa[f]=xf*w+xa[f]*(1-w); ya[f]=np.interp(hf,hs,hq)
    out=np.ones((RW,S,3),'f4'); left=p[:,2]>0
    for sd,c in((left,q['L']),(~left,q['R'])): out[ys[sd],xs[sd]]=samp(big,((xa[sd]*c[0]+c[1])*1024)*4-.5,((1-(ya[sd]*c[2]+c[3]))*1024)*4-.5)
    return out
def from_ten(n,pic): # the 787-10 picture on a shorter body: the front moves back as one piece, the rear forward; only plain skin over the wing and before the rear titles is squeezed
    a=own('10',pic).astype('f4'); o=own('10').astype('f4'); m=(o.min(2)<235)|((np.ptp(a,2)<11)&(a.min(2)<200)&(np.arange(RW)[:,None]<900))
    for x0,y0,x1,y1 in ((6150,1470,6640,1590),(6290,1240,6640,1336),(6930,1240,7030,1300),(545,1330,640,1420),(1580,300,2030,410),(1580,80,1900,160),(1200,80,1280,130),(7560,165,7680,250)): m[y0//2:y1//2,x0//2:x1//2]=False # the airline's own lettering
    m=grow(m,2); m[1100:]=False; a=(a/np.maximum(o,1)*255).clip(0,255); a,m=twin(a,m); a=fill(a,m)/255; top=np.zeros((RW,1),bool); top[:230]=top[590:800]=True; bl=1-a[...,0]; q=((bl-.42)/.16).clip(0,1)[...,None]; k=(m&top&(a[...,2]>a[...,0]+.02))[...,None]; a=np.where(k,1-q+q*np.array([0,.2,.63],'f4'),a)
    f=NOSE[n]-NOSE['10']; r=DO['10'][3]+NOSE['10']-DO[n][3]-NOSE[n]; X=lambda px:px/123.2 # plug lengths
    K=raster(n)[1]; ys,xs=np.nonzero(K==1); P=raster(n)[0][ys,xs]; x=P[:,0]; t0,t1=2990/123.2-2602/123.2-11.856+.69,4680/123.2-2602/123.2-11.166; z0=NOSE['10']+DO['10'][0]+18.6; w0,w1=NOSE[n]+DO['10'][0]+18.6,DO[n][2]+NOSE[n]-1; v0,v1=DO[n][2]+NOSE[n]+.8,DO[n][3]+NOSE[n]-5.6
    x10=np.interp(x,[-60,w0,w1,v0,v1,60],[-60-f,w0-f,w1,v0,v1+r,60+r]); dpx=(x10-x)*61.6; u=(ys<310); xs2=xs+np.where(u,-dpx,dpx); out=np.ones((RW,S,3),'f4'); out[ys,xs]=samp(a,xs2,ys.astype('f4')); k=K==2; k[195:350,:292]=k[310:592,3885:]=True; k&=K>0; out[k]=a[k]; return out # fin and cockpit window frames are not shifted
def twin(a,m): # the word on the left side fills the holes of the same word on the right side, and the other way round
    bl=(a[...,2]>a[...,0]+100)&(a[...,0]<60)&~m; B=[]
    for y0,y1,x0,x1 in((590,750,400,1600),(0,170,2500,3600)):
        q=bl[y0:y1,x0:x1]; r=np.flatnonzero(q.sum(1)>40); c=np.flatnonzero(q.sum(0)>8); B.append((y0+r[0],y0+r[-1]+1,x0+c[0],x0+c[-1]+1))
    print('word boxes',B); L,R_=B; h=max(L[1]-L[0],R_[1]-R_[0]); w=max(L[3]-L[2],R_[3]-R_[2]); A_=a.copy(); M=m.copy()
    for (p,q) in((L,R_),(R_,L)):
        P_=(slice(p[0]-3,p[0]+h+3),slice(p[2]-3,p[2]+w+3)); Q=(slice(q[0]-3,q[0]+h+3),slice(q[2]-3,q[2]+w+3)); k=m[P_]&~m[Q]; t=A_[P_]; t[k]=a[Q][k]; u=M[P_]; u[k]=False
    return A_,M
def combine(n,lay): # colour layer under the windows, doors and lines of the detailed body
    o=own(n).astype('f4')/255; K=raster(n)[1]>0; l=lay.clip(0,1); lum=(l@np.array([.3,.55,.15],'f4'))[...,None]; line=(o.min(2,keepdims=True)>.35); r=np.where(line,l*o+(1-o)*.55*(1-lum)**2,o); r=np.where(K[...,None],r,o); return (r*255).round().clip(0,255).astype('u1')
def save(t,name,a):
    n=OWN[t]; full=np.asarray(Image.open(R+f'787-{n}.png').convert('RGB').reduce(2)).copy(); full[:RW]=a; f=D+f'{t}_{name}.png'; Image.fromarray(full).save(f,compress_level=3); print(f,flush=True)
UAL='/work/originals/naviat-dev/fg-liveries/787/Liveries-10/GEnx/UAL-2019.png'
if __name__=='__main__':
    t=sys.argv[1]; n=OWN[t]; print(t,'small aircraft doors',np.round(aidoors(n)[0],2) if n in AI else '')
    for air in sys.argv[2:]: save(t,air,combine(n,from_ten(n,UAL) if air=='UnitedAirlines' else from_ai(n,air)))
