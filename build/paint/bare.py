# bare.py <boxes.json> [--try out.jpg] : takes the registration off pictures that came with a model and carry one, because the game writes the real one itself, and notes in marks.own.json where the airline writes it.
# boxes.json: {"a320/Delta":{"was":"N347NW","l":[[z0,z1,v0,v1],...],"r":[...]}}. `was` is what stands there now, l and r are the left and the right side of the aircraft. A box holds the old letters and nothing else, with a little free paint around them: metres along the aircraft, and metres along the skin above the middle of the windows. The first box of a side is the registration, others (a number of the airline below it) only go. side.py shows a grid to read them from.
# `at`, {"l":{"z":..,"v":..,"m":0,"h":..,"was":..,"color":..}}: where the letters stand, for those that are too broken or too pale to be measured.
# `plain`, "#e7e7e7": the colour of the paint, where the old letters have a patch of another one around them.
# `curve`, {"l":[[z,v],...],"r":...}: the line that the paint below the letters follows, where it isn't straight; v0 and v1 are then counted from it.
# `px`, [[x0,y0,x1,y1],...]: small numbers elsewhere (doors of the nose wheel, top of the fin), in points of a picture 2048 wide. They only go.
# Run it once for each picture. --try only shows what it would do. Shapes that share the pictures of another one are done with it.
import sys,json,os,numpy as np
import geom,kit,sister
from PIL import Image
from scipy import ndimage as N
Q=64 # points a metre
OWN=geom.H+'/marks.own.json'
def rise(c,z): return np.interp(z,*np.array(c).T) if c else 0*z
def skin(a): return np.isin(a.cls,(geom.BODY,geom.GDOOR))
def flat(a,im,side,b,c): # the skin inside a box, unrolled: rows from top to bottom, columns from the nose to the tail
    f=im.shape[1]/(geom.W*geom.SS); z0,z1,v0,v1=b; z=a.P[:,2]; v=a.arc-rise(c,z); m=skin(a)&(a.side==side)&(z>z0)&(z<z1)&(v>v0)&(v<v1); w,h=int(np.ceil((z1-z0)*Q)),int(np.ceil((v1-v0)*Q))
    i=((z[m]-z0)*Q).astype(int).clip(0,w-1); j=((v1-v[m])*Q).astype(int).clip(0,h-1); col=np.stack([N.map_coordinates(im[...,k],[a.ys[m]*f,a.xs[m]*f],order=1) for k in range(3)],1)
    S=np.zeros((h,w,3)); C=np.zeros((h,w)); np.add.at(S,(j,i),col); np.add.at(C,(j,i),1); ok=C>0
    if not ok.any(): return None
    n=N.distance_transform_edt(~ok,return_distances=False,return_indices=True); return (S/np.maximum(C,1)[...,None])[n[0],n[1]]
def below(R,plain=None): # what the paint is without the letters
    h,w=R.shape[:2]; X,Y=np.meshgrid(np.linspace(-1,1,w),np.linspace(-1,1,h)); rim=np.r_[R[:3].reshape(-1,3),R[-3:].reshape(-1,3)]; mid=np.array([int(plain[i:i+2],16) for i in (1,3,5)],float) if plain else np.median(rim,0)
    if plain: return np.broadcast_to(mid,R.shape).copy()
    if np.median(np.abs(rim-mid).max(1))<12: # one colour all over, or nearly: a plane through all that is no letter
        A=np.stack([np.ones_like(X),X,Y],2)
        for thr in (30,20,12): ok=~N.binary_dilation(np.abs(R-mid).max(2)>thr,iterations=3); mid=A@np.linalg.lstsq(A[ok],R[ok],rcond=None)[0] if ok.mean()>.08 else mid
        return np.broadcast_to(mid,R.shape).copy()
    l,r=np.median(R[:,1:5],1),np.median(R[:,-5:-1],1); k=(X[...,None]+1)/2; return l[:,None]*(1-k)+r[:,None]*k # several colours one below the other: row by row from one end to the other
def measure(R,base,b,was): # where the letters stand: ends, middle, height, how they climb and their colour, in the measures of the boxes
    d=np.abs(R-base).max(2); top=np.percentile(d,99); ink=d>top*.4; lab,n=N.label(ink,np.ones((3,3))); size=N.sum(ink,lab,range(1,n+1)); ink=np.isin(lab,[i+1 for i in range(n) if size[i]>.004*Q*Q])
    ys,xs=np.nonzero(ink); K=[]
    if len(xs)<30: return None
    x0,x1=np.percentile(xs,[.3,99.7])
    for l in np.array_split(np.arange(int(x0),int(x1)+1),len(was)): # the tops and the feet of the letters one by one
        g=ys[np.isin(xs,l)]
        if len(g) and np.ptp(g)>.1*Q: K.append((l.mean(),*np.percentile(g,[2,98])))
    K=np.array(K); tall=K[K[:,2]-K[:,1]>.8*np.median(K[:,2]-K[:,1])]; m=np.polyfit(tall[:,0],tall[:,1:].mean(1),1); h=float(np.median(tall[:,2]-tall[:,1])+1)/Q; c=(x0+x1)/2
    col=np.median(R[ink&(d>np.percentile(d[ink],60))],0); return {'z':[b[0]+x0/Q,b[0]+(x1+1)/Q],'v':b[3]-(np.polyval(m,c)+.5)/Q,'m':-float(m[0]) if abs(m[0])>.025 else 0.,'h':h,'was':was,'color':'#%02x%02x%02x'%tuple(int(round(u)) for u in col.clip(0,255))}
def wipe(im,a,side,b,c,R,base): # the same in the picture itself, and a little over its edges
    H,W=im.shape[:2]; f=W/(geom.W*geom.SS); z=a.P[:,2]; v=a.arc-rise(c,z); g=.03; s=skin(a)&(a.side==side); m=s&(z>b[0]-g)&(z<b[1]+g)&(v>b[2]-g)&(v<b[3]+g); X,Y=(a.xs[m]*f).astype(int),(a.ys[m]*f).astype(int); S=np.zeros((H,W)); Z=S.copy(); V=S.copy(); np.add.at(S,(Y,X),1); np.add.at(Z,(Y,X),z[m]); np.add.at(V,(Y,X),v[m]); ok=S>0; z,v=Z[ok]/S[ok],V[ok]/S[ok]
    inside=(z>b[0])&(z<b[1])&(v>b[2])&(v<b[3]); ink=N.binary_dilation(np.abs(R-base).max(2)>12,iterations=3); i=((z-b[0])*Q).astype(int).clip(0,R.shape[1]-1); j=((b[3]-v)*Q).astype(int).clip(0,R.shape[0]-1); hit=inside&ink[j,i]; yy,xx=np.nonzero(ok); im[yy[hit],xx[hit]]=base[j[hit],i[hit]]
    any_=np.zeros((H,W),bool); any_[(a.ys*f).astype(int).clip(0,H-1),(a.xs*f).astype(int).clip(0,W-1)]=True; done=np.zeros((H,W),bool); done[yy[hit],xx[hit]]=True; rim=N.binary_dilation(done,iterations=5)&~any_ # between the pieces of the picture, or the old letters shine in from there when it is drawn small
    if rim.any(): n=N.distance_transform_edt(~any_,return_distances=False,return_indices=True); im[rim]=im[n[0][rim],n[1][rim]]
def plate(im,b): # a small number in the picture itself
    f=im.shape[1]/2048; x0,y0,x1,y1=[int(round(k*f)) for k in b]; R=im[y0:y1,x0:x1]; base=below(R); d=np.abs(R-base).max(2); ink=N.binary_dilation(d>max(12,.12*np.percentile(d,99)),np.ones((3,3)),iterations=2); R[ink]=base[ink]
def shapes(t,p): return [t]+[k for k,m in sorted(geom.META.items()) if m.get('sheet')==t and p in m['paint']]
def same(a,o,side,b): # how far back the same letters stand on a shape that wears the same part of the picture there, or nothing
    z=a.P[:,2]; m=skin(a)&(a.side==side)&(z>b[0])&(z<b[1])&(a.arc>b[2])&(a.arc<b[3]); key=lambda q,m:(q.ys[m].astype(np.int64)*2).astype(np.int64)*100000+(q.xs[m]*2).astype(np.int64); k0,k1=key(a,m),key(o,skin(o)&(o.side==side)); z1=o.P[:,2][skin(o)&(o.side==side)]; i=np.argsort(k1); p=np.searchsorted(k1[i],k0).clip(0,len(i)-1); hit=k1[i][p]==k0
    return float(np.median(z1[i][p][hit]-z[m][hit])) if hit.mean()>.5 else None
def moved(p,s,A,side,b,at): # where they begin and end on the shape s, and whether that is a place of its own in the picture
    for q,(z0,z1) in at.items(): # those that are done
        e=same(A[q],A[s],side,[z0,z1,b[2],b[3]])
        if e is not None: return [z0+e,z1+e],False
    if s not in sister.ALL: return None,False
    S=sister.ALL[s]; a,e,r,u=S['nose at'],S['tail at'],S['rear'],S['letters'].get(p,-40); return list(np.interp(b[:2],[-40,u,r,40],[-40+a,u+a,r+e,40+e])),True # as sister.letters draws them together
def one(n,e,show=None):
    t,p=n.split('/'); f=f'{geom.A}/{t}/{p}.webp'; was=Image.open(f).convert('RGB'); im=np.asarray(was).astype('f4').copy(); a=kit.Aircraft(t); A={s:a if s==t else kit.Aircraft(s) for s in shapes(t,p)}; places={}; at={}
    for s in A:
        for side,l in ((-1,'l'),(1,'r')):
            for k,b in enumerate(e.get(l,[])):
                ends,own=(b[:2],True) if s==t else moved(p,s,A,side,b,at[side,k])
                if ends is None: print(f'{n}: nothing found for {s}'); continue
                at.setdefault((side,k),{})[s]=ends; d=ends[0]-b[0]; c=[[z+d,v] for z,v in e['curve'][l]] if 'curve' in e else None; q=[*ends,b[2],b[3]]
                if own:
                    R=flat(A[s],im,side,q,c)
                    if R is None: print(f'{n}: no skin there on {s}'); continue
                    base=below(R,e.get('plain'))
                    M=measure(R,base,q,e['was']) if k==0 else 0
                    if k==0 and l in e.get('at',{}): M={**(M or {}),**e['at'][l]}; M['z']=list(np.interp(M['z'],b[:2],ends))
                    if M is None: print(f'{n}: no letters there on {s}')
                    elif k==0: M['v']+=float(rise(c,np.array([np.mean(M['z'])]))[0]) if c else 0; M['m']+=float(np.ptp(np.array(c)[:,1])/np.ptp(np.array(c)[:,0])) if c else 0
                    if M: places.setdefault(s,{})[l]=M
                    wipe(im,A[s],side,q,c,R,base)
                elif k==0 and places[t].get(l): M=dict(places[t][l]); M['z']=[z+d for z in M['z']]; places.setdefault(s,{})[l]=M
    for b in e.get('px',[]): plate(im,b)
    for m in places.values(): # written on one side only: the other side gets it at the same place
        for x,y in ('lr','rl'): m.setdefault(x,m.get(y))
    return n,im,places
if __name__=='__main__':
    from multiprocessing import Pool
    J=json.load(open(sys.argv[1])); tryit='--try' in sys.argv; own=json.load(open(OWN))
    with Pool(4) as P: R=P.starmap(one,J.items(),chunksize=1)
    for n,im,places in R:
        t,p=n.split('/')
        if not tryit: Image.fromarray(im.round().clip(0,255).astype('u1')).save(f'{geom.A}/{t}/{p}.webp',quality=92,method=6)
        for s,m in places.items():
            print(n,s,*[f"{l} {v['z'][0]:.2f}..{v['z'][1]:.2f} v{v['v']:.2f} h{v['h']:.2f} m{v['m']:.3f} {v['color']}" for l,v in m.items()]); own.setdefault(p,{}).setdefault('types',{})[s]={l:{k:round(x,3) if isinstance(x,float) else [round(u,3) for u in x] if k=='z' else x for k,x in v.items()} for l,v in m.items()}
    if tryit: np.save(sys.argv[sys.argv.index('--try')+1],{n:im for n,im,_ in R},allow_pickle=True)
    else: open(OWN,'w').write('{\n'+',\n'.join(f'{json.dumps(k)}:{json.dumps(v,separators=(",",":"))}' for k,v in sorted(own.items()))+'\n}\n')
    if tryit: json.dump(own,open(sys.argv[sys.argv.index('--try')+1]+'.json','w'))
