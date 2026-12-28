# gen.py: the Boeing 747-400F (b74f) and 747-8F (b48f) from FlightGear's background 747 (74Y.ac, 74N.ac, GPL) and FGAddon's landing gear (747-400_gear.ac, GPL).
# The sources are simple shapes. Their sections, plan and profile lines are read here and drawn again with smooth curves: a rounder hull, clean wings, new engines.
# Places of wings, engines, wheels and doors: the maker's measures (our notes). Axes in here: s metres behind the nose, y right, h above the ground.
# Written by prep.py: xml/<id>.ac, xml/<id>.xml, xml/<id>_normals.npz, and dev/<id>/shape.json for the paint.
import sys,os,math,json; W4='/work'; sys.path.insert(0,W4)
import numpy as np, bpy
from mathutils.bvhtree import BVHTree
from acn import parse
A=np.array; SRC='/work/src/'
def build(T):
    F=T=='b48f'; D=f'{W4}/dev/{T}/'; S=lambda t:t*t*(3-2*t)
    # ================================================= measures
    FLOOR=5.12 if F else 5.14
    NW=7.74 if F else 7.75; MW=37.40 if F else 33.35; WG,BG=MW-1.535,MW+1.535            # nose wheel, wing gear, body gear
    ENG=[(11.93,.86,27.25),(21.18,2.0,35.86)] if F else [(11.68,.82,23.01),(20.83,1.60,32.16)] # from the middle, clearance, front
    PLUG=[(26.,4.06),(41.6,1.52)] if F else []                                             # straight pieces put into the body
    def later(s): # from a place on the short body to the same place on this one
        s=np.asarray(s,float); return s+sum(np.where(s>a,d,0) for a,d in PLUG)
    # ================================================= reading the sources
    def comps(path):
        O,_=parse(SRC+path); out=[]
        for o in O:
            V=A([(v[0],-v[2],v[1]) for v in o['V']]); par=list(range(len(V))); at={}
            def f(i):
                while par[i]!=i: par[i]=par[par[i]]; i=par[i]
                return i
            for i,v in enumerate(V): par[f(i)]=f(at.setdefault(tuple(np.round(v,3)),i))
            for _,_,q in o['S']:
                for r in q[1:]: par[f(r[0])]=f(q[0][0])
            G={}
            for _,_,q in o['S']: G.setdefault(f(q[0][0]),[]).append(V[[r[0] for r in q]])
            for g in G.values(): P=np.concatenate(g); out.append((o['name'],o['tex'],P.min(0),P.max(0),g))
        return out
    C74=comps('flightgear/fgdata/AI/Aircraft/747/Models/74Y.ac'); X0=-33.32377; GR=.05
    sy=[c for c in C74 if abs(c[2][1]+c[3][1])<.2]; FUS=max(sy,key=lambda c:c[3][2]-c[2][2]); FAIR=[c for c in sy if c[3][0]-c[2][0]>20 and c is not FUS][0]
    def cloud(c): P=np.unique(np.round(np.concatenate(c[4]),3),axis=0); return P-[X0,0,-GR]
    def cubic(x,y,q,flat=False): # smooth curve through points; flat: level at both ends, otherwise natural ends. y may have several columns
        x=np.asarray(x,float); y=np.asarray(y,float); n=len(x); h=np.diff(x); M=np.zeros((n,n)); R=np.zeros((n,)+y.shape[1:]); d=(np.diff(y,axis=0).T/h).T
        for i in range(1,n-1): M[i,i-1],M[i,i],M[i,i+1]=h[i-1],2*(h[i-1]+h[i]),h[i]; R[i]=6*(d[i]-d[i-1])
        if flat: M[0,0],M[0,1]=2*h[0],h[0]; R[0]=6*d[0]; M[-1,-1],M[-1,-2]=2*h[-1],h[-1]; R[-1]=-6*d[-1]
        else: M[0,0]=M[-1,-1]=1
        m=np.linalg.solve(M,R); q=np.asarray(q,float); k=np.clip(np.searchsorted(x,q,'right')-1,0,n-2); a=(x[k+1]-q)/h[k]; b=1-a; sh=lambda v:v.reshape(v.shape+(1,)*(y.ndim-1)); hh=sh(h[k]); a_,b_=sh(a),sh(b)
        return a_*y[k]+b_*y[k+1]+((a_**3-a_)*m[k]+(b_**3-b_)*m[k+1])*hh**2/6
    def mono(x,y,q): # without overshoot
        x=np.asarray(x,float); y=np.asarray(y,float); h=np.diff(x); d=(np.diff(y,axis=0).T/h).T; m=np.zeros_like(y)
        for i in range(1,len(x)-1):
            w1,w2=2*h[i]+h[i-1],h[i]+2*h[i-1]; ok=d[i-1]*d[i]>0; m[i]=np.where(ok,(w1+w2)/(w1/np.where(ok,d[i-1],1)+w2/np.where(ok,d[i],1)),0)
        m[0],m[-1]=d[0],d[-1]; q=np.asarray(q,float); k=np.clip(np.searchsorted(x,q,'right')-1,0,len(x)-2); sh=lambda v:v.reshape(v.shape+(1,)*(y.ndim-1)); t=sh((q-x[k])/h[k]); H=sh(h[k])
        return (2*t**3-3*t**2+1)*y[k]+(t**3-2*t**2+t)*H*m[k]+(-2*t**3+3*t**2)*y[k+1]+(t**3-t**2)*H*m[k+1]
    # ================================================= the hull: rings of the source, in polar measures round the widest place
    P=cloud(FUS); P=P[P[:,1]>-.002]; TH=np.linspace(0,math.pi,65) # 0 is straight up
    st=[.01,.09,.2,.58,1.2,2.48,3.87,5.05,6.01,6.74,8.35,9.64,11.,12.41,13.84,22.52,35.36,39.2,44.33,46.3,47.21,49.09,51.69,53.93,56.28,61.8,64.33,67.46,67.73,68.01,68.22,68.37]; HC=[];RR=[]
    def ring(s,tol=.012):
        q=P[np.abs(P[:,0]-s)<tol]; return q[np.argsort(-q[:,2])]
    def polar(q,hc): # angle and radius, in order and without doubles
        t,r=np.arctan2(np.maximum(0,q[:,1]),q[:,2]-hc),np.hypot(q[:,1],q[:,2]-hc); o=np.argsort(t); t,r=t[o],r[o]; k=np.r_[True,np.diff(t)>.02]; return t[k],r[k]
    for s in st:
        q=ring(s); q=q[q[:,2]<11]; hc=float(q[q[:,1].argmax(),2]); t,r=polar(q,hc); t[0]=0; t[-1]=math.pi; HC.append(hc); RR.append(cubic(t,r,TH,True))
    HC=A(HC); RR=A(RR); st=A(st); n0=15
    u=np.sqrt(st[:n0]); uu=lambda s:np.sqrt(np.maximum(s,1e-9))
    for s in (4.32,5.46): # the source has more points round the cockpit: taken over
        q=ring(s); q=q[q[:,2]<11]; hc=float(cubic(u,HC[:n0],[uu(s)])[0]); base=cubic(u,RR[:n0],[uu(s)])[0]; t,r=polar(q,hc); t[0]=0; te=t[-1]; d=cubic(np.r_[t,te+.5,te+.9],np.r_[r-np.interp(t,TH,base),0,0],np.minimum(TH,te+.9),True); i=int(np.searchsorted(st[:n0],s)); st=np.insert(st,i,s); HC=np.insert(HC,i,hc); RR=np.insert(RR,i,base+d,0); n0+=1; u=np.sqrt(st[:n0])
    HUMP=[(13.84,1.),(14.8,.985),(16.62,.915),(19.21,.64),(21.44,.215),(22.12,.05),(22.52,0.)]
    def hull(s): # -> height of the middle, radii at TH, for places on the short body
        s=np.atleast_1d(np.asarray(s,float)); hc=np.zeros(len(s)); r=np.zeros((len(s),len(TH))); a=s<=st[n0-1]; c=s>=st[n0]; b=~a&~c
        if a.any(): sa=np.maximum(s[a],.01); hc[a]=cubic(u,HC[:n0],uu(sa)); r[a]=cubic(u,RR[:n0],uu(sa))*np.sqrt(np.minimum(1,s[a]/.01))[:,None] # the tip itself is round
        if b.any(): # the hump comes down to the round body
            w=mono(*zip(*HUMP),s[b]); hc[b]=HC[n0]+(HC[n0-1]-HC[n0])*w; r[b]=RR[n0]+(RR[n0-1]-RR[n0])*w[:,None]
        if c.any(): hc[c]=mono(st[n0:],HC[n0:],s[c]); r[c]=mono(st[n0:],RR[n0:],s[c])
        return hc,r
    TAIL=.17 # the source's tail cone is this much too short
    def long(s): return later(s)+TAIL*np.clip((np.asarray(s,float)-60)/8.4,0,1)
    # dense table of the whole hull in real places, for asking and for directions
    g0=np.concatenate([np.linspace(0,1,40)**2*2.4+1e-6,np.arange(2.45,14,.05),np.arange(14,68.37,.1),[68.37]]); hcT,rT=hull(g0); gs=long(g0)
    if PLUG: # corners of the added pieces
        extra=[]; off=0
        for a,d in PLUG: extra+=[a+off,a+off+d-1e-4]; off+=d
    def at(s): # hull at real places: hc, r(TH)
        s=np.atleast_1d(np.asarray(s,float)); hcq=np.interp(s,gs,hcT); k=np.clip(np.searchsorted(gs,s)-1,0,len(gs)-2); t=((s-gs[k])/(gs[k+1]-gs[k]))[:,None]; return hcq,rT[k]*(1-t)+rT[k+1]*t
    def point(s,th): hcq,rq=at(s); rr=A([np.interp(t,TH,q) for t,q in zip(np.atleast_1d(th),rq)]); return np.stack([np.atleast_1d(s),rr*np.sin(th),hcq+rr*np.cos(th)],-1)
    NS=48 # points on half a ring, more of them where the hull bends most
    sta=np.concatenate([[1e-6,.02,.1,.22,.4,.65,1.,1.4,1.85,2.35,2.9,3.45,3.95,4.35,4.75,5.15,5.6,6.05,6.6,7.2,8.,9.,10.2,11.6,13.,14.4,15.8,17.2,18.6,19.9,21.,21.9,22.6],[26,30.5,35.4,37.3,39.2,42,44.3,45.4,46.5,47.6,49.1,50.6,52.2,53.9,55.6,57.4,59.2,61.,62.6,64.2,65.6,66.7,67.5,67.95,68.25,68.37]])
    sta=long(sta); 
    if PLUG: sta=np.sort(np.concatenate([sta,[PLUG[0][0]+PLUG[0][1]]]))
    HALF=25; hs,rs=at(sta); arc=[];
    def halfring(i): # points and share of the way round from the crown to the keel, evenly along the skin but closer where it is round
        y=rs[i]*np.sin(TH); z=hs[i]+rs[i]*np.cos(TH); l=np.r_[0,np.cumsum(np.hypot(np.diff(y),np.diff(z)))]; l/=max(l[-1],1e-9); q=np.linspace(0,1,HALF); return np.interp(q,l,TH),q
    ths=A([halfring(i)[0] for i in range(len(sta))]); L=float(gs[-1])
    LEN=(70.67+5.58) if F else 70.67
    WARP=lambda s:np.interp(s,[0,11,LEN],[0,11*1.22,11*1.22+(LEN-11)])/(11*1.22+(LEN-11)) # the picture gives the nose a little more room
    OBJ={}
    def put(name,p,u=None,mat=0): OBJ.setdefault(name,[]).append((A(p,float),u,mat))
    nrm=lambda p:(lambda n:n/max(1e-12,np.linalg.norm(n)))(np.cross(p[1]-p[0],p[2]-p[0]))
    def hullnormal(p): # by small steps along and round
        s=min(max(p[0],.004),L-.03); hq,rq=at(s); t=math.atan2(abs(p[1]),p[2]-hq[0]); e=.02 if s>.3 else .003; a=point(s+e,t)[0]-point(max(1e-6,s-e),t)[0]; b=point(s,min(math.pi,t+.03))[0]-point(s,max(0,t-.03))[0]; 
        n=np.cross(a,b); n/=max(1e-12,np.linalg.norm(n)); c=A([0,math.sin(t),math.cos(t)]); n=n if n@c>0 or s<.5 and n[0]<0 else -n
        if t<.004 or t>math.pi-.004: n[1]=0
        n[1]*=1 if p[1]>=0 else -1; return n/np.linalg.norm(n)
    # ---- polygons with place, picture place and direction, and the knife
    def cut(poly,hf): # part where hf(p,u)>=0, and the rest
        p,u=poly; h=[hf(p[i],u[i]) for i in range(len(p))]; I=[];Z=[]
        for i in range(len(p)):
            j=(i+1)%len(p); (I if h[i]>=0 else Z).append((p[i],u[i]))
            if (h[i]>=0)!=(h[j]>=0):
                if tuple(p[i])<tuple(p[j]): t=h[i]/(h[i]-h[j]); q=(p[i]+(p[j]-p[i])*t,u[i]+(u[j]-u[i])*t)
                else: t=h[j]/(h[j]-h[i]); q=(p[j]+(p[i]-p[j])*t,u[j]+(u[i]-u[j])*t)
                I.append(q); Z.append(q)
        f=lambda L_:(A([q[0] for q in L_]),A([q[1] for q in L_])) if len(L_)>2 else None
        return f(I),f(Z)
    def carve(poly,fs):
        out=[]
        for f in fs:
            if poly is None: break
            poly,x=cut(poly,f)
            if x is not None: out.append(x)
        return poly,out
    def carveall(polys,fs,into): # everything inside all planes goes to `into`, the rest comes back
        rest=[]
        for q in polys:
            I,X=carve(q,fs)
            if I is None: rest.append(q)
            else: rest+=X; into.append(I)
        return rest
    plane=lambda n,o:(lambda p,u:p@A(n,float)+o)
    # ---- the skin, right and left half
    skin=[]
    for sd in (1,-1):
        V=np.zeros((len(sta),HALF,3)); U=np.zeros((len(sta),HALF,5))
        for i,s in enumerate(sta):
            q=point(np.full(HALF,s),ths[i]); q[:,1]*=sd; q[0,1]=q[-1,1]=0; V[i]=q
            for j in range(HALF): U[i,j]=[WARP(s),(.015 if sd>0 else .515)+.47*j/(HALF-1),*hullnormal(q[j]+[0,1e-6*sd,0])]
        for i in range(len(sta)-1):
            for j in range(HALF-1):
                a,b,c,d=(i,j),(i+1,j),(i+1,j+1),(i,j+1); tr=[(a,b,c),(a,c,d)] if np.linalg.norm(V[a]-V[c])<np.linalg.norm(V[b]-V[d]) else [(a,b,d),(b,c,d)]
                for t in tr:
                    t=t if sd>0 else t[::-1]; p=A([V[k] for k in t]); m=A([U[k] for k in t]); n=nrm(p)
                    if n@m[:,2:].sum(0)<0: p,m=p[::-1],m[::-1]
                    if np.linalg.norm(np.cross(p[1]-p[0],p[2]-p[0]))>1e-7: skin.append((p,m))
    # end of the tail: the opening of the small engine
    e=V[-1]; cx=A([L+.02,0,(e[0,2]+e[-1,2])/2])
    for sd in(1,-1):
        for j in range(HALF-1):
            a_,b_=e[j]*[1,sd,1],e[j+1]*[1,sd,1]; f_=lambda v:A([L+.05,*(cx[1:]+(v[1:]-cx[1:])*min(1,.27/max(.01,np.linalg.norm(v[1:]-cx[1:]))))]) # the end is closed round a round exhaust
            for q,m in((A([a_,b_,f_(b_),f_(a_)]),7),(A([cx-[.10,0,0],f_(a_),f_(b_)]),5)): put('TailEnd',q if nrm(q)[0]>0 else q[::-1],None,m)
    def tree(polys): Q=[(p[0],p[k],p[k+1]) for p in polys for k in range(1,len(p)-1)]; return BVHTree.FromPolygons([tuple(v) for t in Q for v in t],[(3*i,3*i+1,3*i+2) for i in range(len(Q))])
    T_hull=tree([p for p,_ in skin])
    def below(t,x,y,d=2.5): h=t.ray_cast((x,y,-3),(0,0,1),20); return h[0][2] if h[0] else d
    def above(t,x,y,d=4.): h=t.ray_cast((x,y,20),(0,0,-1),30); return h[0][2] if h[0] else d
    def side(x,h,sd=1): q=T_hull.ray_cast((x,0,h),(0,sd,0),9); return abs(q[0][1]) if q[0] else 0.
    # ================================================= cockpit windows and the three windows of the upper deck
    HD=-.91+.0 # the source of the windows (FGAddon 747-8F) sits this much higher
    PANES=[[(4.40,.045,8.19),(4.43,.50,8.13),(4.93,.83,8.25),(5.24,.985,8.28),(5.69,.80,8.76),(5.14,.045,8.76)],[(5.37,1.05,8.28),(6.03,1.36,8.20),(6.05,.955,8.76),(5.85,.87,8.76)],[(6.17,1.41,8.19),(6.66,1.59,8.14),(6.67,1.14,8.76),(6.17,1.,8.76)]]
    def par(p): hq,_=at(p[0]); return A([p[0],math.atan2(abs(p[1]),p[2]-hq[0])]) # place and angle
    glass=[]
    PN=[]
    def pane(pts):
        c=pts.mean(0); fs=[]
        for i in range(len(pts)):
            a,b=pts[i],pts[(i+1)%len(pts)]; n=A([b[1]-a[1],a[0]-b[0]]); n=n if n@(c-a)>0 else -n; fs.append((n,-n@a))
        return fs
    for q in PANES: PN.append([par(p) for p in q])
    W3=[(11.62,8.45),(12.12,8.45),(12.62,8.45)]
    for x,h in W3: # rounded windows .25 x .36
        y=side(x,h); o=[]
        for k in range(8): a=math.radians(22.5+45*k); p=(x+.135*math.copysign(min(1,abs(math.cos(a))*1.08),math.cos(a)),h+.19*math.sin(a)); o.append(par((p[0],side(*p),p[1])))
        PN.append(o)
    PN=[A(p) for p in PN]
    for sd in(1,-1):
        for q in PN:
            fs=pane(q); lo,hi=q.min(0),q.max(0); f3=[]
            for n,o in fs:
                f3.append(lambda p,u,n=n,o=o:(p[0]*n[0]+math.atan2(max(0,p[1]*sd),p[2]-float(np.interp(p[0],gs,hcT)))*n[1]+o))
            near=[];rest=[]
            for k in skin: (near if k[0][:,1].mean()*sd>0 and k[0][:,0].min()<hi[0] and k[0][:,0].max()>lo[0] and k[0][:,2].max()>7.6 else rest).append(k)
            I=[]; skin=rest+carveall(near,f3,I); glass+=I
    for p,u in glass: put('Glass',p,None,6)
    # ================================================= wing-body fairing: the source's outline of a section, made round
    Q=cloud(FAIR); Q=Q[Q[:,1]>-.002]; FM=(lambda s:np.interp(s,[16.77,21.07,23.07,37.01,38.25,40.13,40.80],[23.11,26.2,27.4,41.1,42.6,44.2,44.98])) if F else (lambda s:np.interp(s,[16.77,18.,40.8],[16.95,18.05,40.85]))
    if os.environ.get('LOOK'): print(sorted({(float(round(a,2)),float(round(b,2)),float(round(c_,2))) for a,b,c_ in Q}))
    fst=[17.17,17.71,18.42,19.34,20.65,21.07,22.52,23.07,37.01,38.25,39.32,40.13,40.65]; prof=[]
    for s in fst:
        q=Q[np.abs(Q[:,0]-s)<.02]; q=q[np.lexsort((q[:,1],q[:,2]))]; w=q[:,1].max(); b=q[:,2].min(); prof.append((w,b-.04)) # half width, underside
    prof=A(prof); fst=A(fst); 
    def fairsec(s,n=17): # half section from the keel up to inside the hull
        w,b=mono(fst,prof,[s])[0]; e=min(1,max(.02,(s-16.82)/2.2)) if s<19.02 else min(1,max(.02,(40.78-s)/2.3)); t=np.linspace(0,1,n)
        # superellipse for the lower corner, then up along the side and in
        top=3.07+GR; k=3.2; a=np.linspace(0,math.pi/2,n-5); y=w*np.sin(a)**(2/k); h=top-(top-b)*np.cos(a)**(2/k); up=min(1.65,2.0*e+.15); hh=top+np.linspace(0,1,6)[1:]*up; yy=np.full(5,w)-A([0,.0,.01,.05,.22])*1.0
        return np.stack([np.r_[y,yy],np.r_[h,hh]],1)
    fs_=np.concatenate([[16.85,16.98,17.17,17.44,17.75,18.15,18.6,19.1,19.7,20.4,21.2,22.4,24.5,27.5,31,34,36.8,37.8,38.6,39.3,39.9,40.35,40.62,40.76]]); 
    def ends(s): # rounded front and back
        if s<18.6: t=(18.6-s)/1.78; return math.sqrt(max(0,1-t**2.4))
        if s>38.6: t=(s-38.6)/2.19; return math.sqrt(max(0,1-t**2.4))
        return 1.
    fair=[]; FV=[]
    for s in fs_:
        c=fairsec(min(max(s,18.42),39.32)); e_=ends(s); w,b=mono(fst,prof,[min(max(s,17.17),40.65)])[0]; w0,b0=c[:,0].max(),c[:,1].min(); mid=3.12; kk=.45+.55*e_
        y=c[:,0]*(w0*(.62+.38*e_)/w0); h=mid+(c[:,1]-mid)*np.where(c[:,1]<mid,max(.05,e_),max(.05,e_)); FV.append(np.stack([np.full(len(y),float(FM(s))),y,h],1))
    FV=A(FV); nf=FV.shape[1]
    # directions of a grid of points
    def gridn(V,flip=1):
        a=np.gradient(V,axis=0); b=np.gradient(V,axis=1); n=np.cross(a,b)*flip; l=np.linalg.norm(n,axis=2,keepdims=True); return n/np.maximum(l,1e-9)
    def grid(V,Uv,tex_u,flip=1,mirror=False,N=None): # faces of a grid with picture places; flip so that it looks outwards
        N=gridn(V,flip) if N is None else N; out=[]
        for i in range(V.shape[0]-1):
            for j in range(V.shape[1]-1):
                q=[(i,j),(i+1,j),(i+1,j+1),(i,j+1)]; 
                tr=[(q[0],q[1],q[2]),(q[0],q[2],q[3])] if np.linalg.norm(V[q[0]]-V[q[2]])<=np.linalg.norm(V[q[1]]-V[q[3]]) else [(q[0],q[1],q[3]),(q[1],q[2],q[3])]
                for t in tr:
                    p=A([V[k] for k in t]); m=A([[*Uv[k],*N[k]] for k in t]); 
                    if np.linalg.norm(np.cross(p[1]-p[0],p[2]-p[0]))<1e-7: continue
                    if nrm(p)@m[:,2:].sum(0)<0: p,m=p[::-1],m[::-1]
                    if mirror: p,m=(p*[1,-1,1])[::-1],(m*[1,1,1,-1,1])[::-1]
                    out.append((p,m))
        return out
    lo_,hi_=FV[:,:,0].min(),FV[:,:,0].max(); UF=np.stack(np.meshgrid((FV[:,0,0]-lo_)/(hi_-lo_),np.linspace(0,1,nf),indexing='ij'),2); UF[...,1]=.03+.94*UF[...,1]
    fl=1 if (gridn(FV)[12,2]@A([0,0,-1]))>0 else -1
    for sd in(1,-1): fair+=[(p,u,sd) for p,u in grid(FV,UF,0,fl,sd<0)]
    # ================================================= wings
    dz=lambda y:GR+(.01 if F else 0)-.70*np.clip((np.asarray(y,float)-4)/28,0,1.05) # the source's wing tips stand too high
    if F:
        WY=[2.2,4,6,8.5,11,12.0,13.0,15,17.5,20,22.5,25,27.5,30,31.4,32.3,33.0,33.5,33.9,34.2]; LE=([4,14,18,23,28,31,31.4,32.3,33,33.5,34,34.2],[25.29,34.55,38.26,42.73,46.94,49.47,49.85,51.05,52.31,53.25,54.18,54.62]); TE=([4,10,11.6,13.5,18,23,28,31,32.3,33,33.5,34,34.2],[39.95,41.78,42.28,43.12,45.58,48.42,51.43,53.24,54.11,54.63,55.02,55.41,55.56])
        ZL=([4,10,14,18,23,28,31,33,34.2],[3.89,4.66,5.15,5.62,6.14,6.58,6.80,7.02,7.26]); TC=([2,4,10,14,20,31,34.2],[.128,.115,.105,.10,.095,.095,.09]); SLO=1
    else:
        WY=[2.2,4,6,8.5,11,12.2,13.4,15,17.5,20,22.5,25,27.5,29.6,31.0]; LE=([4,14,18,23,28,31.4],[21.74,30.86,34.47,38.87,43.05,45.90]); TE=([4,10,12.0,13.5,18,23,28,31.4],[36.12,38.04,38.7,39.31,41.91,44.80,47.69,49.65])
        ZL=([4,10,14,18,23,28,31.4],[3.74,4.34,4.72,5.10,5.53,5.88,6.08]); TC=([2,4,10,14,20,31.4],[.130,.125,.105,.095,.093,.093])
    def ext(T_,y): # table with straight ends
        X,Y=map(lambda q:A(q,float),T_); y=np.asarray(y,float); v=np.interp(y,X,Y); return np.where(y<X[0],Y[0]+(y-X[0])*(Y[1]-Y[0])/(X[1]-X[0]),np.where(y>X[-1],Y[-1]+(y-X[-1])*(Y[-1]-Y[-2])/(X[-1]-X[-2]),v))
    FR=A([0,.004,.016,.04,.08,.14,.22,.34,.48,.62,.74,.86,1.0]); th_=lambda x,t:5*t*(.2969*np.sqrt(x)-.1260*x-.3516*x**2+.2843*x**3-.1036*x**4)
    def foil(le,te,z,t,camber=.012): x=FR; c=te-le; cam=4*camber*x*(1-x)*c; y=th_(x*.93+.07*x**2,t)*c*1.02; return le+x*c,z+cam+y,z+cam-y
    wing=[]
    WV={k:[] for k in 'ul'}; wy=A(WY)
    for y in WY:
        le,te,z=float(ext(LE,y)),float(ext(TE,y)),float(ext(ZL,y)+dz(y)); x,a,b=foil(le,te,z,float(np.interp(y,*TC))); WV['u'].append(np.stack([x,np.full(len(x),y),a],1)); WV['l'].append(np.stack([x,np.full(len(x),y),b],1))
    tipv=None
    if not F: # winglet: the tip bends up. y, height over the tip, front, back, thickness
        zt=float(ext(ZL,31.4)+dz(31.4)); WL=[(31.30,-.004,45.83,49.60,.093),(31.5,.05,46.12,49.72,.09),(31.66,.20,46.50,49.84,.085),(31.80,.48,46.98,49.97,.08),(31.93,.80,47.50,50.13,.078),(32.07,1.18,48.12,50.35,.075),(32.19,1.50,48.70,50.58,.072),(32.22,1.60,49.05,50.70,.06)]; WLV={'u':[],'l':[]}
        for i,(y,dh,le,te,t) in enumerate(WL):
            a,b=WL[max(0,i-1)],WL[min(len(WL)-1,i+1)]; d=A([b[0]-a[0],b[1]-a[1]]); d/=np.linalg.norm(d); n=A([-d[1],d[0]]); x,up,lw=foil(le,te,0,t,0.); z=zt+dh
            WLV['u'].append(np.stack([x,y+n[0]*up,z+n[1]*up],1)); WLV['l'].append(np.stack([x,y+n[0]*lw,z+n[1]*lw],1))
        WV['u'][-1]=np.stack([WV['u'][-1][:,0],WV['u'][-1][:,1],WV['u'][-1][:,2]],1)
    span=lambda V:np.r_[0,np.cumsum(np.linalg.norm(np.diff(V[:,4],axis=0),axis=1))]
    flat=[] # everything of the wing group: polygon, uv+normal, side, piece
    def panel(V,v0,v1,name,up,u0=0.,u1=1.,rev=False): # a skin from front to back edge; picture: along the span, and across from the front to the back edge
        V=A(V); l=span(V); l=l/l[-1]; w=FR*1.0; Uv=np.zeros(V.shape[:2]+(2,)); Uv[...,0]=(u0+(u1-u0)*l)[:,None]; Uv[...,1]=v0+(v1-v0)*w[None]; N=gridn(V); f=1 if (N[len(V)//2,7]@A(up,float))>0 else -1; N=N*f
        N[:,0]=N[:,0]*.35+A([-.94,0,0]); N[:,0]/=np.linalg.norm(N[:,0],axis=1)[:,None]
        for sd in(1,-1): flat.extend((p,u,sd,name) for p,u in grid(V,Uv,0,f,sd<0,N))
    def cap(a,b,name): # closes a tip between the upper and the lower edge
        for i in range(len(a)-1):
            for t in ((a[i],a[i+1],b[i+1]),(a[i],b[i+1],b[i])):
                if np.linalg.norm(np.cross(t[1]-t[0],t[2]-t[0]))<1e-7: continue
                t=A(t); c=(A(a).mean(0)+A(b).mean(0))/2; o=nrm(t); o=o if o@(A([0,1,0]) if name!='FinTip' else A([0,0,1]))>0 else -o
                for sd in(1,-1) if name!='FinTip' else (1,): q=t*[1,sd,1]; o_=o*[1,sd,1]; put(name,q if nrm(q)@o_>0 else q[::-1],None,7)
    if F: panel(WV['u'],.02,.48,'wing.png',(0,0,1)); panel(WV['l'],.52,.98,'wing.png',(0,0,-1)); cap(WV['u'][-1],WV['l'][-1],'WingTip')
    else:
        WV['u'].append(WLV['u'][0]); WV['l'].append(WLV['l'][0]); panel(WV['u'],.02,.48,'wing.png',(0,0,1)); panel(WV['l'],.52,.98,'wing.png',(0,0,-1))
        panel(WLV['u'],.02,.48,'tip.png',(0,-1,.3)); panel(WLV['l'],.52,.98,'tip.png',(0,1,-.3)); cap(WLV['u'][-1],WLV['l'][-1],'WingTip')
    T_wl=tree([p for p,u,sd,n in flat if n=='wing.png' and sd>0])
    # ================================================= tailplane and fin
    if F: SL=([2,10.8],[64.50,72.70]); ST=([2,10.8],[72.94,75.31]); SZ=([2,10.8],[7.47,8.65]); SY=[.25,1.2,2.4,4,6,8,9.6,10.6,10.90,10.995]
    else: SL=([2,10.8],[58.82,67.01]); ST=([2,10.8],[67.34,69.61]); SZ=([2,10.8],[7.29,8.39]); SY=[.25,1.2,2.4,4,6,8,9.6,10.7,11.0,11.085]
    HV={'u':[],'l':[]}
    for i,y in enumerate(SY):
        k=[0,0,0,0,0,0,0,.02,.12,.30][i]; le,te=float(ext(SL,y)),float(ext(ST,y)); le+=k*(te-le)*1.2; x,a,b=foil(le,te,float(ext(SZ,y))+GR,.092 if y<9 else .085,0.); HV['u'].append(np.stack([x,np.full(len(x),y),a],1)); HV['l'].append(np.stack([x,np.full(len(x),y),b],1))
    panel(HV['u'],.02,.48,'stab.png',(0,0,1)); panel(HV['l'],.52,.98,'stab.png',(0,0,-1)); cap(HV['u'][-1],HV['l'][-1],'StabTip')
    dx=0. if not F else 5.58; TOP=19.17 if not F else 19.27; K_=(TOP-9.1)/(18.84-9.1); zz=lambda h:9.1+(h-9.1)*K_
    FH=[8.55,9.0,9.25,9.55,9.95,10.45,11.2,12.5,14,15.6,17.2,18.3,18.72,18.84]
    def finle(h): e=66.34+(h-.05-18.6)*1.2256; return e-max(0,(10.75-h))**2*.92
    crown=lambda q:above(T_hull,min(float(q)+dx,L-.1),0,9.1); zz_inv=lambda z:9.1+(z-9.1)/K_
    def finte(h): return 70.51+(h-.05-18.6)*.4262+.07
    FNV={1:[],-1:[]}; FH=[0,1,2]+FH[3:] # the first three rows follow the top of the body: a little inside it, just above it, and half way to the first straight row
    for i,h in enumerate(FH):
        t=np.interp(max(h,8.9),[8.5,10,14,18.8],[.10,.105,.095,.085]); x=FR; low=i<3; hq=FH[3] if low else h
        if low: # where the front edge meets this row
            lift=[-.10,.05,None][i]; lo,hi=52.,58.
            f=lambda q:zz_inv(crown(q)+lift)
            if lift is not None:
                for _ in range(40): m=(lo+hi)/2; lo,hi=(m,hi) if finle(f(m))>m else (lo,m)
                le=lo; te=finte(8.95+lift)
            else: a_,b_=FNV0[-1],(finle(hq),finte(hq)); le,te=(a_[0]+b_[0])/2,(a_[1]+b_[1])/2
        else: le,te=finle(h),finte(h)
        if i==0: FNV0=[]
        FNV0.append((le,te))
        if h>18.6: le+=(te-le)*{18.72:.03,18.84:.16}[h]
        c=te-le; X_=le+x*c; yy=th_(x,t)*c
        if h<10.75: yy=np.minimum(yy,.13+x*c*.13) # the long fillet in front is thin
        if low: zr=A([crown(q) for q in X_]); z_=zr+lift if lift is not None else (zr+zz(FH[3]))/2; z_=np.minimum(z_,zz(FH[3])-.02) if i==2 else z_
        else: z_=np.full(len(x),zz(h))
        for sd in(1,-1): FNV[sd].append(np.stack([X_+dx,sd*yy,z_],1))
    for sd in(1,-1):
        V=A(FNV[sd]); l=span(V); l/=l[-1]; Uv=np.zeros(V.shape[:2]+(2,)); lo,hi=V[...,0].min(),V[...,0].max(); 
        Uv[...,0]=(V[...,0]-lo)/(hi-lo); hf,hg=V[...,2].min(),V[...,2].max(); Uv[...,1]=(.02 if sd>0 else .52)+.46*(V[...,2]-hf)/(hg-hf); N=gridn(V); f=1 if N[6,7,1]*sd>0 else -1; N=N*f; N[:,0]=N[:,0]*A([.3,0,.3])+A([-.8,0,.5]); N[:,0]/=np.linalg.norm(N[:,0],axis=1)[:,None]
        flat+=[(p,u,1,'fin.png') for p,u in grid(V,Uv,0,f,False,N)]
    cap(FNV[1][-1],FNV[-1][-1],'FinTip')
    # ================================================= engines
    SEG=28
    if F: # GEnx-2B67: cowl with a toothed edge
        cowl=[(0,1.255),(.035,1.34),(.14,1.42),(.34,1.497),(.75,1.565),(1.3,1.598),(2.6,1.598),(3.6,1.555),(4.4,1.46),(5.12,1.315)]; teeth=.34; tr=.055
        inn=[(0,1.255),(.05,1.20),(.20,1.165),(.38,1.175),(.74,1.27),(1.05,1.335),(1.45,1.345)]; fanx,hub,FRd,tipx=1.12,.36,1.335,.45
        core=[(4.0,1.02),(4.8,.98),(5.6,.87),(6.35,.735)]; cteeth=.20; plug=[(5.9,.55),(6.4,.49),(7.2,.22),(7.68,0)]; eback=[(5.12,1.285),(4.6,1.30),(4.0,1.28)]
    else: # CF6-80C2
        cowl=[(0,1.045),(.035,1.13),(.12,1.20),(.30,1.27),(.70,1.35),(1.2,1.40),(1.8,1.42),(2.6,1.395),(3.4,1.31),(4.0,1.20),(4.43,1.105)]; teeth=0; tr=0
        inn=[(0,1.045),(.05,.995),(.18,.965),(.36,.975),(.66,1.10),(.95,1.185),(1.30,1.195)]; fanx,hub,FRd,tipx=1.02,.33,1.18,.52
        core=[(3.6,1.0),(4.3,.945),(5.0,.82),(5.95,.62)]; cteeth=0; plug=[(5.6,.42),(6.1,.33),(6.6,.15),(6.88,0)]; eback=[(4.43,1.08),(4.0,1.105),(3.6,1.10)]
    def lathe(name,prof,c,out=1,mat=None,tex=None,uvb=None,wave=0.,wr=0.,last=True): # a turned surface. out: 1 looks outwards, -1 inwards
        PR=A(prof,float); n=len(PR); d=np.gradient(PR,axis=0); nn=np.stack([-d[:,1],d[:,0]],1)*out; nn/=np.maximum(1e-9,np.linalg.norm(nn,axis=1))[:,None]
        V=np.zeros((n,SEG+1,3)); N=np.zeros((n,SEG+1,3)); Uv=np.zeros((n,SEG+1,2)); l=np.r_[0,np.cumsum(np.hypot(*np.diff(PR,axis=0).T))]; l/=l[-1]
        for j in range(SEG+1):
            a=2*math.pi*j/SEG; ca,sa=math.cos(a),math.sin(a) # 0 is up
            for i,(x,rr) in enumerate(PR):
                if wave and i==(n-1 if last else 0) and j%2: x+=wave; rr-=wr
                V[i,j]=[c[0]+x,c[1]+rr*sa,c[2]+rr*ca]; N[i,j]=[nn[i,0],nn[i,1]*sa,nn[i,1]*ca]; Uv[i,j]=[.02+.96*l[i],(j/SEG)] 
        fc=[]
        for i in range(n-1):
            for j in range(SEG):
                q=[(i,j),(i+1,j),(i+1,j+1),(i,j+1)]
                for t in ((q[0],q[1],q[2]),(q[0],q[2],q[3])):
                    p=A([V[k] for k in t]); m=A([[*Uv[k],*N[k]] for k in t]); 
                    if np.linalg.norm(np.cross(p[1]-p[0],p[2]-p[0]))<1e-8: continue
                    if nrm(p)@m[:,2:].sum(0)<0: p,m=p[::-1],m[::-1]
                    fc.append((p,m))
        for p,m in fc:
            if tex: put(name,p,m,tex)
            else: put(name,p,None,mat)
        return V
    ECs=[]
    for k,(ey,cl,ef) in enumerate(ENG):
        R=max(q[1] for q in cowl); 
        for sd in(1,-1):
            c=(ef,ey*sd,cl+R); ECs.append(c); nm='Eng%d%s'%(k+1,'R' if sd>0 else 'L')
            lathe(nm+'Lip',cowl[:4],c,1,8); lathe(nm+'LipIn',inn[:4],c,-1,8); lathe(nm+'Duct',inn[3:],c,-1,9)
            lathe(nm+'Cowl',cowl[3:],c,1,None,'cowl.png',wave=teeth,wr=tr); lathe(nm+'Back',eback,c,-1,10,wave=teeth,wr=tr,last=False)
            lathe(nm+'Core',core,c,1,11,wave=cteeth,wr=.02); lathe(nm+'CoreIn',[(core[-1][0],core[-1][1]-.02),(core[-1][0]-.5,core[-1][1]-.03)],c,-1,10,wave=cteeth,wr=.02,last=False); lathe(nm+'Plug',plug,c,1,12)
            # the wall across the duct behind the fan, the fan, its middle
            def disc(name,x,r0,r1,face,mat=None,tex=None,x2=None):
                for j in range(SEG):
                    a,b=2*math.pi*j/SEG,2*math.pi*(j+1)/SEG; q=lambda rr,t,xx:[c[0]+xx,c[1]+rr*math.sin(t),c[2]+rr*math.cos(t)]; uvq=lambda rr,t:[.5+.48*rr/FRd*math.sin(t),.5+.48*rr/FRd*math.cos(t),face,0,0]; x_=x if x2 is None else x2
                    pts=[(q(r0,a,x_),uvq(r0,a)),(q(r1,a,x),uvq(r1,a)),(q(r1,b,x),uvq(r1,b)),(q(r0,b,x_),uvq(r0,b))]
                    for t in ((0,1,2),(0,2,3)):
                        p=A([pts[k_][0] for k_ in t]); m=A([pts[k_][1] for k_ in t]); 
                        if np.linalg.norm(np.cross(p[1]-p[0],p[2]-p[0]))<1e-8: continue
                        if nrm(p)[0]*face<0: p,m=p[::-1],m[::-1]
                        put(name,p,m if tex else None,tex or mat)
            disc(nm+'Fan',fanx+.10,hub,FRd-.01,-1,tex='fan.png',x2=fanx); lathe(nm+'Spin',[(tipx,0),(tipx+.08,.11),(tipx+.30,.24),(fanx+.02,hub)],c,1,13)
            disc(nm+'Wall',core[0][0]+.15,core[0][1]-.05,eback[-1][1]+.02,1,mat=10); disc(nm+'CoreWall',core[-1][0]-.45,plug[0][1]-.12,core[-1][1]-.02,1,mat=10)
    # ---- pylons: a thin body from the cowl up to the wing and back under it
    zw=lambda x,y:below(T_wl,x,y,None)
    for k,(ey,cl,ef) in enumerate(ENG):
        R=max(q[1] for q in cowl); ch=cl+R; le=float(ext(LE,ey)); ct=float(ext(TE,ey))-le; zl=float(ext(ZL,ey)+dz(ey)); cr=lambda x:float(np.interp(x,[q[0] for q in cowl],[q[1] for q in cowl]))
        xs=[ef+.95,ef+1.35,ef+2.0,ef+2.8,ef+3.6,le-.25,le+.05,le+.5,le+1.3,le+ct*.26,le+ct*.36,le+ct*.46,le+ct*.55]; xs=[xs[0]]+[x for i,x in enumerate(xs[1:],1) if x>xs[i-1]+.05]
        topz=[];botz=[];wid=[]; xe=xs[-1]
        for x in xs:
            q=x-ef; tz=ch+cr(min(q,cowl[-1][0]))-.05; w0=zw(x,ey)
            hi=zl+.04 if x<le+.02 else None
            top=np.interp(x,[ef+.95,ef+1.35,ef+2.4,le-.6,le+.05],[ch+cr(.95)-.06,ch+cr(1.35)+.10,ch+R+.34 if not F else ch+R+.22,zl-.10,zl+.06]) if x<=le+.05 else (w0+.22 if w0 else zl)
            bot=ch+cr(q)-.35 if q<cowl[-1][0]-.6 else None
            if bot is None: bx=ef+cowl[-1][0]-.6; b0=ch+core[0][1]*.75; bot=np.interp(x,[bx,ef+core[-1][0],xe],[b0,ch+core[-1][1]+.10,(zw(xe,ey) or zl)+.05])
            topz.append(top); botz.append(min(bot,top-.02)); wid.append(np.interp(x,[ef+.95,ef+1.7,ef+3.2,le,le+ct*.3,xe],[.02,.15,.23,.25,.22,.03]))
        PV=[]
        for x,t_,b_,w in zip(xs,topz,botz,wid): PV.append([[x,ey-w*q,h] for q,h in ((1,b_),(1,b_+(t_-b_)*.5),(1,t_-min(.16,(t_-b_)*.4)),(.72,t_-.04),(0,t_),(-.72,t_-.04),(-1,t_-min(.16,(t_-b_)*.4)),(-1,b_+(t_-b_)*.5),(-1,b_))])
        PV=A(PV); un=np.linspace(0,1,9); Uv=np.zeros(PV.shape[:2]+(2,)); Uv[...,0]=.02+.96*((PV[...,0]-xs[0])/(xs[-1]-xs[0])); Uv[...,1]=(.02 if k==0 else .52)+.46*un[None]; N=gridn(PV); f=1 if N[5,4,2]>0 else -1
        for sd in(1,-1):
            for p,m in grid(PV,Uv,0,f,sd<0): put('Pylon%d%s'%(k+1,'R' if sd>0 else 'L'),p,m,'pylon.png')
            q=PV[:,[0,8]]*[1,sd,1] # its underside
            for i in range(len(q)-1):
                for t in((q[i,0],q[i+1,0],q[i+1,1]),(q[i,0],q[i+1,1],q[i,1])): t=A(t); put('PylonU%d%s'%(k+1,'R' if sd>0 else 'L'),t if nrm(t)[2]<0 else t[::-1],None,14)
    # ---- covers of the flap arms under the wing. In front of the line where the game cuts the lower skin of the flap (wings.json, `under`) they stay with the wing.
    # Behind it they belong to the flap: three slats side by side, each a piece of its own under .20 wide that begins behind that line, because this is what src/client/view/wings/cut.ts moves together with the flap.
    # One piece from front to back turns only half as far as the flap, and its tail came out through the top of the flap.
    FLAPS=[(3.6,9.3,.80,.50,.70),(12.5,21.,.755,.75,.55)] if not F else [(3.6,9.4,.84,.50,.70),(12.4,21.6,.745,.75,.55)] # from, to, where the upper skin is cut (share of the depth), how much farther forward the lower skin is cut at both ends
    chord=lambda y,c:float(ext(LE,y))+(float(ext(TE,y))-float(ext(LE,y)))*c
    can=[(6.0,1.35),(9.0,1.35),(14.9,1.2),(18.45,1.1)] if not F else [(6.0,1.3),(8.8,1.3),(14.95,1.12),(18.36,1.05)]
    ARC=[(-1,None),(-1,.40),(-.93,.62),(-.75,.80),(-.333,.966),(0,1.),(.333,.966),(.75,.80),(.93,.62),(1,.40),(1,None)] # a section: share of the half width, share of the depth; None is up at the skin
    for k,(y,z_) in enumerate(can):
        a_,b_,r_,d0,d1=next(f for f in FLAPS if f[0]<y<f[1]); ua,ub=chord(a_,r_)-d0,chord(b_,r_)-d1; UL=lambda q:ua+(ub-ua)*(q-a_)/(b_-a_)
        te=float(ext(TE,y)); x0=te-3.6*z_; x1=te+(.45 if not F else 1.0)*z_
        def prof(x): q=min(1,max(0,(x-x0)/(x1-x0))); return min(.265,.235*z_*max(0,math.sin(math.pi*q**.8))**.6),.62*z_*max(0,math.sin(math.pi*q**.9))**.7 # half width, depth
        skin_=lambda x,yy:(zw(min(x,float(ext(TE,yy))-.35),yy) or 3.)-max(0,x-te+.35)*.12
        def faces(name,A_,B_,mid,closed=False,mat=14): # between two sections
            n=len(A_)
            for i in range(n if closed else n-1):
                j=(i+1)%n
                for t in((A_[i],B_[i],B_[j]),(A_[i],B_[j],A_[j])):
                    t=A(t)
                    if np.linalg.norm(np.cross(t[1]-t[0],t[2]-t[0]))<1e-7: continue
                    t=t if nrm(t)@(t.mean(0)-mid)>0 else t[::-1]
                    for sd in(1,-1): q=t*[1,sd,1]; put('%s%s'%(name,'R' if sd>0 else 'L'),q if sd>0 else q[::-1],None,mat)
        def lid(name,R_,way): # closes an end
            p=A(R_); p=p if nrm(p)[0]*way>0 else p[::-1]
            for sd in(1,-1): q=p*[1,sd,1]; put('%s%sWall'%(name,'R' if sd>0 else 'L'),q if sd>0 else q[::-1],None,10 if way<0 or name.endswith('F') else 14)
        S_=[]
        for t in(0,.12,.3,.55,.8,1.):
            w,d=prof(x0+(UL(y)+.052-x0)*t) if t else (.01,0.); R_=[]
            for u,h in ARC: yy=y+w*u; x=x0+(UL(yy)+.052-x0)*t; R_.append([x,yy,skin_(x,yy)+.05-(0 if h is None else h*(d+.05))])
            S_.append(R_)
        for p,q in zip(S_[:-1],S_[1:]): c=A(p+q).mean(0); faces('Track%dF'%(k+1),p,q,c)
        lid('Track%dF'%(k+1),S_[-1],1)
        e_=.088; depth=lambda u:.40+.60*math.sqrt(max(0,1-u*u)) # the joints between the three slats run straight back, so that none gets wider than .19; where the tail is narrower than the middle one the outer ones end
        wid=lambda t:max(.045,prof(UL(y)+.05+(x1-UL(y)-.05)*t)[0]-.012); te_=1.
        if wid(1.)<e_+.012:
            lo,hi=.3,1.
            for _ in range(30): m=(lo+hi)/2; lo,hi=(m,hi) if wid(m)>e_+.012 else (lo,m)
            te_=lo
        for j in range(3): # outer, middle, outer; the middle one lies .016 deeper in, so that no corner of one is where another has one
            S_=[]; m_=.016 if j==1 else 0.
            for t in([0,.3,.58,.82,1.] if j!=1 else [0,.3,.58,.82,1.] if te_>.99 else [0,te_*.3,te_*.58,te_*.82,te_,(1+te_)/2,1.]):
                t=t*te_ if j!=1 else t; w=wid(t); d=max(.09,prof(UL(y)+.05+(x1-UL(y)-.05)*t)[1]-.012); R_=[]
                if j==1: q=min(w,e_+.006); V_=[(-q,None),(-q,1),(0,1),(q,1),(q,None)]
                else: V_=[(-w+(w-e_+.006)*f_,h) for f_,h in((0,None),(0,1),(.10,1),(.38,1),(1,1),(1,None))]; V_=V_ if j==0 else [(-a,b) for a,b in V_[::-1]]
                mid=y+(V_[0][0]+V_[-1][0])/2; st=lambda q:max(UL(q)+.05,UL(mid)+.03) # the game asks if all of it lies behind the cut at the middle of the slat
                for l_,h in V_: yy=y+l_; x=st(yy)+(x1-st(yy))*t; hi_=skin_(x,yy)+.03*(1-t)-.01*t; R_.append([x,yy,hi_-m_ if h is None else hi_-depth(l_/w)*d+m_])
                S_.append(R_)
            for p,q in zip(S_[:-1],S_[1:]): c=A(p+q).mean(0); faces('Track%dT%d'%(k+1,j+1),p,q,c,True)
            lid('Track%dT%d'%(k+1,j+1),S_[0],-1); lid('Track%dT%d'%(k+1,j+1),S_[-1],1)
    # ---- landing lights in the front edge of the wing root, aerials, red beacons
    for sd in(1,-1):
        for y in(3.62,4.02):
            le=float(ext(LE,y)); z=float(ext(ZL,y)+dz(y)); 
            on=lambda q,w,d:(lambda h:h[0][0]-d if h[0] else le+.05)(T_wl.ray_cast((le-3,q,w),(1,0,0),9)) # glass that follows the round front edge
            for r0,r1,d,m in((.112,.158,.012,10),(.06,.116,.016,21),(0,.06,.016,21)): # dark rim and glass
                P_=lambda r,k:(lambda q,w:A([on(q,w,d),q,w]))(y+r*math.cos(2*math.pi*k/12),z+r*math.sin(2*math.pi*k/12))
                for k in range(12):
                    q=[P_(r0,k),P_(r1,k),P_(r1,k+1),P_(r0,k+1)]; q=A(q if r0>0 else q[:3])*[1,sd,1]; put('RootLamp',q if nrm(q)[0]<0 else q[::-1],None,m)
    def blade(x,y,up,h,c,name='Aerial'): # a thin swept plate on the top or under the belly
        z=(above(T_hull,x,y)-.02) if up else (below(T_keel,x,y)+.02); g_=1 if up else -1; b=A([[x-c/2,0,0],[x+.02,.022,0],[x+c/2,0,0],[x+.02,-.022,0]]); t=A([[x+c*.05,0,h],[x+c*.28,.012,h],[x+c*.5,0,h],[x+c*.28,-.012,h]])
        for i in range(4): q=A([b[i],b[(i+1)%4],t[(i+1)%4],t[i]]); q=q*[1,1,g_]+[0,y,z]; m=q.mean(0)-A([x,y,q[:,2].mean()]); put(name,q if nrm(q)@m>0 else q[::-1],None,26)
        q=t*[1,1,g_]+[0,y,z]; put(name,q if nrm(q)[2]*g_>0 else q[::-1],None,26)
    T_keel=tree([p for p,_ in skin]+[q[0] for q in fair]); BE=(15.2,20.0) if not F else (15.2,24.1)
    for x,up,h,c in((9.9,1,.30,.34),(13.2,1,.34,.40),(21.9 if not F else 24.6,1,.30,.34),(float(later(38.5)),1,.30,.34),(10.4,0,.28,.32),(13.8,0,.30,.34),(float(later(43.2)),0,.28,.32)): blade(x,0,up,h,c)
    for x,up in((BE[0],1),(BE[1],0)): # beacons
        z=above(T_hull,x,0)-.01 if up else below(T_keel,x,0)+.01; g_=1 if up else -1; R=[[(x+r*math.cos(math.pi*k/4),r*math.sin(math.pi*k/4),z+g_*h) for k in range(8)] for r,h in((.10,0),(.085,.09),(.04,.13))]
        for a_,b_ in zip(R[:-1],R[1:]):
            for k in range(8): q=A([a_[k],a_[(k+1)%8],b_[(k+1)%8],b_[k]]); m=q.mean(0)-A([x,0,z]); m[2]*=.3; put('Beacon',q if nrm(q)@m>0 else q[::-1],None,27)
        q=A(R[-1]); put('Beacon',q if nrm(q)[2]*g_>0 else q[::-1],None,27)
    env=dict(locals()); return env
