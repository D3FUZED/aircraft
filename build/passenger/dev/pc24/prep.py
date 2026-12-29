# usage: prep.py   -> xml/pc24.ac, xml/pc24.xml, xml/pc24_normals.npz
# Pilatus PC-24, measured on the free model of FlightGear's collection (GPL 2) and built again from smooth forms: shape.py says how each form runs, lines.py where the doors, wells and lamps are, places.py where everything is in the picture.
# Brought to the maker's measures: span 17.00 m, height 5.30 m on legs that carry the aircraft, wheels 7.04 m apart. Own landing gear, doors, engine covers and small parts, after photos.
# Axes here: x back, y up, z left. Of the movements (FlightGear): x back, y right, z up.
import sys,os,math,numpy as np,bpy
HERE=os.path.dirname(os.path.abspath(__file__)); W4=os.path.dirname(os.path.dirname(HERE)); sys.path[:0]=[W4,HERE]
import shape as S, places as T, lines as L, root as Q_
from solid import *
R_=np.radians; A_=np.array
# ---- how it stands: the line under the tyres becomes level
NOSE_W,MAIN_W=A_(L.NOSE_W),A_(L.MAIN_W); NR,NHW,MR,MHW,PAIR=L.NR,L.NHW,L.MR,L.MHW,L.PAIR
c_,s_=math.cos(-L.DOWN),math.sin(-L.DOWN); print('stands %.2f degrees nose down'%math.degrees(-L.DOWN))
def turn(P,direction=False): P=np.asarray(P,float); return np.stack([P[...,0]*c_-P[...,1]*s_,P[...,0]*s_+P[...,1]*c_,P[...,2]],-1)
# ---- the body, one half at a time, with its doors and wells cut out, and with panes, windows and panels as pieces of their own, so that their edges are sharp
ROWS=A_([0,12,24,36,48,60,72,84,95,105,114,122,130,138,146,155,167,180.])
XST=np.r_[S.X0+A_([.018,.05,.10,.17,.26,.37,.50,.65,.82]),np.arange(-7.36,-4.6,.29),np.arange(-4.55,2.2,.47),np.arange(2.33,6.9,.42)]
END=lambda y:6.852-.613*(.0868-y) # the tail cone is cut off slanted
def xend(t): # where it ends, for a direction
    x=np.full(np.shape(t),6.75)
    for _ in range(40): x=.5*x+.5*np.minimum(6.90,END(S.skin(x,t)[0][...,1]))
    return x
FAR=[] # places of the cut out pieces, for the two coarser levels: there they get back their place in the body's own picture
def soft(x,s,N,sd): # round the wing fairing the skin bends within a hand's breadth, while the triangles are bigger: there the light gets the mean direction of some 10 cm, otherwise pale and dark patches show
    x,s=np.broadcast_arrays(np.asarray(x,float),np.asarray(s,float)); f=lambda v,a,b:(lambda k:k*k*(3-2*k))(np.clip((v-a)/(b-a),0,1)); w=f(x,-4.6,-3.9)*(1-f(x,3.2,3.9))*f(-s,.15,.45) # s counts upwards from the row of windows
    if not (w>0).any(): return N
    M=0
    for dx,a in((-.20,.14),(-.10,.61),(0,1.),(.10,.61),(.20,.14)):
        for ds,b in((-.16,.14),(-.08,.61),(0,1.),(.08,.61),(.16,.14)):
            q=s+ds; e=T.s_of(x+dx,np.full(x.shape,math.pi)); m=np.where(q<e,2*e-q,q); n=S.skin(x+dx,T.t_of(x+dx,m)*sd)[1]; M=M+a*b*np.where((q<e)[...,None],n*[1,1,-1],n)
    M/=np.linalg.norm(M,axis=-1,keepdims=True); N=N*(1-w[...,None])+M*w[...,None]; return N/np.linalg.norm(N,axis=-1,keepdims=True)
def skinl(x,s,sd,lift=True): # the skin at a length along it, with the fairing's edge
    t=T.t_of(x,s); P,N=S.skin(x,t*sd); N=soft(x,s,N,sd)
    if lift is False: return P,N
    return P+N*L.lift(x,s)[...,None],N # lit like the skin itself: the slope is less than three degrees
WELL=L.WHEEL[2]+.008
def half(sd): # sd 1 left, -1 right
    P=[];E=[]
    def line(q,close=False): n=len(P); P.extend(map(tuple,q)); E.extend((n+i,n+i+1) for i in range(len(q)-1)); E.extend([(n+len(q)-1,n)] if close else [])
    nose=L.belly_s(L.NOSE); w_=A_(L.round_well(22,WELL)); hol=dict(nose=nose,well=L.belly_s(w_))
    if sd>0: hol.update(doorL1=dict((n,A_(h)) for n,h in L.regions(sd))['rubber'],doorC1=L.side_s(L.cargo(),.16)); leaf=L.side_s(L.DOOR,.14) # the door carries its rubber on its rim
    reg=[(n,A_(h)) for n,h in L.regions(sd)]; fair=L.fair_s(); FREG=np.concatenate([fair,[(3.33,-4.),(-3.72,-4.)]]); fr=dict(reg)['black']; mids=[p for p in fr if abs(p[1]-float(T.s_of(p[0],0.)))<1e-4]
    te=R_([0,16,32,48,64,80,98,116,132,148,164,180.]); xe=xend(te); rim=np.stack([xe,T.s_of(xe,te)],1); xs=XST[XST<6.35]; top=sorted([(x,float(T.s_of(x,0.))) for x in xs if min(abs(x-q[0]) for q in mids)>.05]+[tuple(q) for q in mids])+[tuple(rim[0])]; low=[(x,float(T.s_of(x,math.pi))) for x in XST if x<xe[-1]-.15]; a,b=nose[0,0],nose[-1,0]
    xm=L.MIDDOOR; mid=(xm,float(T.s_of(xm,math.pi))); fe=tuple(fair[-1]); low=sorted([p for p in low if min(abs(p[0]-q) for q in(a,b,xm,fe[0]))>.05]+[tuple(nose[0]),mid,tuple(nose[-1]),fe])+[tuple(rim[-1])]
    outer=[(S.X0,0.)]+top+[tuple(p) for p in rim[1:-1]]+low[::-1]; line(outer,True); line(nose); line(fair)
    for k,h in hol.items():
        if k!='nose': line(h,True)
    for k,h in reg:
        if k=='rubber': line(leaf,True)
        elif k=='black': i=[j for j,p in enumerate(h) if any(abs(p-q).max()<1e-9 for q in mids)]; line(h if i[0]==0 else h) # it is open at the middle line, where the other half goes on
        else: line(h,True)
    line([mid,(xm,float(L.belly_s([(xm,L.NOSEW(xm))])[0,1]))])
    O=A_(outer); C=[]
    for x in XST:
        t=te[1:-1] if x>4.6 else R_(ROWS)[1:-1] if x>-7.95 else R_(ROWS)[1:-1:2] if x>-8.2 else R_(ROWS)[4:-2:4]; C+=[(x,s) for s in T.s_of(np.full(len(t),x),t)]
    xr=np.array([np.interp(float(T.t_of(p[0],p[1])),te,xe) if p[0]>5.6 else 9. for p in C]); C=[p for p,q in zip(C,xr) if p[0]<q-.30]; C+=[(x-d,float(T.s_of(x-d,t))) for d in(.10,) for x,t in zip(xe[1:-1],te[1:-1])] # near the slanted end the rows run along with it, or the light on the cone gets ragged
    C+=[(x,float(T.s_of(x,R_(d)))) for x in np.r_[np.arange(-3.45,-1.7,.21),np.arange(1.55,3.2,.21)] for d in(101,109.5,118,126,134)] # closer where the fairing bulges out of the body
    C=A_(C); C=C[[i for i in range(len(C)) if i==0 or np.hypot(*(C[:i]-C[i]).T).min()>.06*min(1,max(.4,(C[i,0]-S.X0)/.3))]]; near=lambda C:S.inside(C,O)&(S.edge(C,O)>.055*np.clip((C[:,0]-S.X0)/.8,.12,1)); ok=near(C)
    ok&=S.edge(C,fair,False)>.05
    for k,h in list(hol.items())+reg: ok&=S.edge(C,h)>(.075 if k.startswith('win') or k in('rubber','grille','grille2') else .05); ok&=~S.inside(C,h) if k in('nose','well') or k.startswith('win') or k in('grille','grille2','toilet','rubber') else True
    n=len(P); P+=[tuple(p) for p in C[ok]]; V,F=cdt(P,E); m=V[F].mean(1); F=F[S.inside(m,O)]; m=V[F].mean(1); x,s=V[:,0],V[:,1]; X0,N0=skinl(x,s,sd,False); X,N=skinl(x,s,sd); tip=x<S.X0+1e-6
    for a_,b_ in((X0,N0),(X,N)): a_[tip]=[S.X0,float(S.yc(S.X0)),0]; b_[tip]=[-1,0,0]
    onl=S.edge(V,fair,False)<2e-5; inn=S.inside(m,FREG); where=np.full(len(F),'fuselageskin',object); kind=np.full(len(F),'',object); own=np.zeros(len(F),int); UB=T.uv(T.body(x,s,sd))
    for k,h in hol.items(): where[S.inside(m,h)]=k
    for n_,(k,h) in enumerate(reg): q=S.inside(m,L.past(h) if k=='black' else h); kind[q]=k; own[q]=n_
    if sd>0: kind[S.inside(m,hol['doorL1'])]='rubber'; kind[S.inside(m,leaf)]=''
    for f,w,k,i,n_ in zip(F,where,kind,inn,own):
        if w=='well': continue
        if w=='nose': w='geardoorFC' if V[f,0].mean()>L.MIDDOOR else 'geardoorF'+'RL'[sd>0]
        q=(onl[f]&(not i))[:,None]; Q=np.where(q,X0[f],X[f]); M=np.where(q,N0[f],N[f]); u=UB[f]
        if k:
            h=reg[n_][1]; a,b=L.inbox(V[f],h); u=T.uv(T.bit(k,a,b) if k in T.BIT else T.cell(k,.1+.8*a,.1+.8*b))
            for j in range(3): FAR.append((*Q[j],*u[j],*UB[f[j]]))
        tri(part(w),Q,M,u)
    # the small step at the fairing's edge
    i=np.nonzero(onl)[0]; i=i[np.argsort([np.argmin([np.hypot(*(V[j]-p)) for p in S.walk([tuple(q) for q in fair],.01)]) for j in i])]; a,b=X0[i],X[i]; k=np.gradient(a,axis=0); k/=np.linalg.norm(k,axis=1)[:,None]; mv=S.inside((V[i][1:]+V[i][:-1])/2,hol['doorC1']) if sd>0 else np.zeros(len(i)-1,bool); o=np.cross(k,N0[i]); o*=np.where((o@A_([.25,1.,0]))[:,None]<0,-1,1); n_=o*.8+N0[i]*.6; du=A_([0,.006]); ua,ub=T.uv(T.body(V[i,0],V[i,1]+.008,sd)),T.uv(T.body(V[i,0],V[i,1]-.008,sd))
    for q in range(len(i)-1): z=slice(q,q+2); grid(part('doorC1' if mv[q] else 'fuselageskin'),np.stack([a[z],b[z]]),np.stack([n_[z],n_[z]]),np.stack([ua[z],ub[z]]))
    # the end of the tail cone: a black ring, and set into it a dark plate with slits
    r=S.skin(xe,te*sd)[0]; c=A_([END(-.086),-.086,0]); n_=A_([1,-.613,0]); n_/=np.linalg.norm(n_); g=part('fuselageskin'); d=r-c; l=np.linalg.norm(d,axis=1)[:,None]; r1=r-d/l*.012+n_*.006; r2=c+d*(l-.040)/l+n_*.004; r3=r2-n_*.020; K=len(r); a=np.linspace(0,1,K)
    for p,q,nn,v in((r,r1,None,0),(r1,r2,n_,.5)): grid(g,np.stack([p,q]),np.stack([[n_*.8+(d/l)[i]*.6 if nn is None else nn for i in range(K)]]*2),np.stack([T.uv(T.cell('black',a,np.full(K,.2+v))),T.uv(T.cell('black',a,np.full(K,.5+v)))]))
    grid(g,np.stack([r2,r3]),-np.stack([d/l]*2),np.stack([T.uv(T.cell('dark',a,np.zeros(K))),T.uv(T.cell('dark',a,np.ones(K)))]))
    e1=A_([.613,1.,0]); e1/=np.linalg.norm(e1); q=r3-c; hh=max(abs(q@e1)); ww=max(abs(q[:,2])); u=T.uv(T.bit('rear',.5+.5*q[:,2]/ww/1.02,.5-.5*(q@e1)/hh/1.02)); uc=T.uv(T.bit('rear',.5,.5)); cc=c-n_*.016
    for i in range(K-1): tri(g,[r3[i],r3[i+1],cc],[n_]*3,[u[i],u[i+1],uc])
for sd in(1,-1): half(sd)
def surf(f,u,v,e=1e-3): # directions of a skin given as a function of two numbers
    a=(f(u+e,v)-f(u-e,v)); b=(f(u,v+e)-f(u,v-e)); n=np.cross(a,b); return n/np.maximum(1e-12,np.linalg.norm(n,axis=-1,keepdims=True))
# ---- fin, ridge and bullet in one piece, left and right. The rudder lies a little deeper than the fin at its front edge and comes up to it further back
SLIT=[(7.6964,2.104),(7.13,2.058),(7.128,2.034),(7.684,2.078)] # above the rudder one looks right through
HINGE=[SLIT[2],(6.870,2.019),(6.151,.925),(6.247,.862),(6.137,.695),(6.041,.758),(5.777,.356),(5.985,.228)]; FLUSH=[SLIT[2],(6.203+.045,.656-.02),(5.985,.228)]; GROOVE=.013
def deeper(x,y): # how much deeper the rudder's side lies there
    P=np.stack([np.asarray(x,float),np.asarray(y,float)],-1); a=S.edge(P,A_(HINGE),False); b=S.edge(P,A_(FLUSH),False); return GROOVE*b/np.maximum(a+b,1e-6)
def finmesh():
    f=lambda q:[tuple(p) for p in q]
    O=f(S.FIN_TOP)+f(S.FIN_END)+f(S.FIN_LOW)+f(S.FIN_REAR[:1])+f(S.walk(SLIT,.30))+f(S.walk(S.FIN_REAR[2:],.36))+f(S.walk(S.FIN_BASE,.45))+f(S.FIN_RAMP)+f(S.FIN_MOUTH[:-1]); O=A_([p for i,p in enumerate(O) if i==0 or math.dist(p,O[i-1])>.007]); n=len(O); P=f(O); E=[(i,(i+1)%n) for i in range(n)]
    BAND=A_(HINGE+FLUSH[1:-1][::-1]); bx=np.r_[2.52,np.arange(2.8,6.4,.40),6.60]; by=S.roof(bx); X_=[S.walk(HINGE,.30),S.walk(FLUSH,.40),S.walk(S.CAP,.035)]+[np.stack([bx,by+k],1) for k in(-.02,.025,.065,.135)] # the last ones: its foot spreads over the body in a round
    for q in X_: k=len(P); P+=f(q); E+=[(k+i,k+i+1) for i in range(len(q)-1)]
    front=A_(S.FIN_TOP+S.FIN_END+S.FIN_LOW); FR=A_(S.FIN_RAMP+S.FIN_MOUTH); m=S.walk(front,.17); d=np.gradient(m,axis=0); d/=np.linalg.norm(d,axis=1)[:,None]; C=[]
    for a in(.012,.045,.11,.22): C+=[(lambda c:c[(c[:,0]<7.2)|(a<.04)|(c[:,1]<2.)])(m+np.stack([d[:,1],-d[:,0]],1)*a)]
    r=S.walk(S.FIN_REAR,.36)[1:-1]; C+=[r-[.10,0]]; d2=A_([.836,-.549]); r2=S.walk(FR,.05); C+=[r2+d2*.03,r2+d2*.08,r2+d2*.15]; C+=[A_([(x,(t_+l_)/2+v*(t_-l_)/2) for x in(7.30,7.52,7.73,7.92,8.07,8.17,8.24,8.30,8.35) for t_,l_ in[(float(np.interp(x,*zip(*S.FIN_TOP))),float(S._BL(x)))] for v in(-.80,-.45,-.05,.40,.78)])] # the end of the bullet in even rows
    X,Y=np.meshgrid(np.arange(2.3,8.4,.50),np.arange(.3,2.6,.40),indexing='ij'); X=X+.12*(Y-.3)%.3; C+=[np.stack([X.ravel(),Y.ravel()],1)]
    q=[]
    for i,c in enumerate(C):
        end=i==8; e=S.edge(c,O); fr=S.edge(c,front,False); c=c[S.inside(c,O)&(e>(.008 if i==0 else .03 if i==1 else .022 if c[0,0]<2.3 and i<8 else .02 if end else .08))&((fr>.145) if i>3 and not end else True)&(np.min([S.edge(c,A_(l),False) for l in X_],0)>(.018 if end else .05))]
        for p in c:
            if all((p[0]-w[0])**2+(p[1]-w[1])**2>(.011 if i==0 else .03 if i==1 else .07 if i<4 else (.035 if p[0]>8.15 else .06) if end else .12)**2 for w in q): q.append(p)
    P+=[tuple(p) for p in q]; V,F=cdt(P,E); mc=V[F].mean(1); F=F[S.inside(mc,O)]; mc=V[F].mean(1); h,N=S.fin(V[:,0],V[:,1]); 
    b=S.edge(V,front,False)<1e-4; h=np.where(b,0,h); rear=(S.edge(V,A_(S.FIN_LOW[-1:]+S.FIN_REAR[:1]+SLIT[:1]),False)<1e-4)|(S.edge(V,A_(SLIT[-1:]+S.FIN_REAR[2:]+S.FIN_BASE[:1]),False)<1e-4); h=np.where(rear&~b,.007,h); Q=V.copy(); Q[rear&~b]-=[.06,0]; N2=S.fin(Q[:,0],Q[:,1])[1]; N[rear&~b]=N2[rear&~b]; mouth=S.edge(V,A_(S.FIN_RAMP[-1:]+S.FIN_MOUTH),False)<1e-4
    dp=deeper(V[:,0],V[:,1]); e=.004; gx=(deeper(V[:,0]+e,V[:,1])-deeper(V[:,0]-e,V[:,1]))/(2*e); gy=(deeper(V[:,0],V[:,1]+e)-deeper(V[:,0],V[:,1]-e))/(2*e); hin=S.edge(V,A_(HINGE),False)<1e-4; lin=hin|(S.edge(V,A_(FLUSH),False)<1e-4); gx,gy=np.where(lin,0,gx),np.where(lin,0,gy); w_=np.sqrt(np.maximum(0,1-N[:,2]**2)); ND=N/np.maximum(N[:,2:],.2)+np.stack([np.where(hin,-.09,gx),np.where(hin,.04,gy),0*gx],1); ND/=np.linalg.norm(ND,axis=1)[:,None]
    band=S.inside(mc,BAND); CAPP=A_(S.CAP+[(8.6,2.2),(8.6,2.8)]); cap=S.inside(mc,CAPP)
    for sd in(1,-1):
        X=np.stack([V[:,0],V[:,1],sd*h],1); Xd=np.stack([V[:,0],V[:,1],sd*np.maximum(0,h-dp)],1); M=N*[1,1,sd]; Md=ND*[1,1,sd]; U=T.uv(T.fin(V[:,0],V[:,1],sd)); Uc=T.uv(T.bit('cap',(V[:,0]-8.19)/.21,(2.715-V[:,1])/.355))
        for t,k_,c_ in zip(F,band,cap):
            Y,M_,U_=(Xd,Md,U) if k_ else (X,M,Uc) if c_ else (X,M,U); k=np.cross(Y[t[1]]-Y[t[0]],Y[t[2]]-Y[t[0]])
            if np.linalg.norm(k)>1e-9: t=t if k[2]*sd>0 else t[::-1]; part('fin').T.append((Y[t],M_[t],U_[t],'white')) # always seen from its own side
        # the dark step in front of the rudder
        i=np.nonzero(hin)[0]; w=S.walk(HINGE,.01); i=i[np.argsort([np.argmin(np.hypot(*(w-V[j]).T)) for j in i])]; a=np.linspace(0,1,len(i)); g_=np.stack([X[i],Xd[i]]); d=np.gradient(V[i],axis=0); d/=np.linalg.norm(d,axis=1)[:,None]; n_=np.stack([-d[:,1],d[:,0],0*a+.3*sd],1); n_*=np.where((n_[:,0]>0)|(np.abs(n_[:,0])<.2),1,-1)[:,None]*A_([1,1,1]); n_[:,2]=.3*sd; grid(part('fin'),g_,np.stack([n_,n_]),np.stack([T.uv(T.cell('groove',a,0*a)),T.uv(T.cell('groove',a,0*a+1))]))
    q=V[rear]; q=q[np.argsort(-q[:,1])]; k=[(0. if S.edge(p[None],front,False)[0]<1e-4 else .007) for p in q] # its rear edge
    for i in range(len(q)-1):
        a,b_=q[i],q[i+1]
        if a[1]>2.09>b_[1]: continue # the slit
        grid(part('fin'),[[(a[0],a[1],k[i]),(a[0],a[1],-k[i])],[(b_[0],b_[1],k[i+1]),(b_[0],b_[1],-k[i+1])]],A_([[(1.,-.4,0)]*2]*2),A_([T.uv(T.fin(A_([a[0],a[0]])-.02,A_([a[1],a[1]]),1)),T.uv(T.fin(A_([b_[0],b_[0]])-.02,A_([b_[1],b_[1]]),1))]))
    q=np.nonzero(mouth)[0]; q=q[np.argsort(V[q,1])]; c=[(V[i,0],V[i,1],h[i]) for i in q]; c=A_(c+[(x,y,-z) for x,y,z in c[::-1] if z>1e-6]+[(c[0][0]-.002,c[0][1]-.010,z) for z in(-.034,.034)]); m=c.mean(0); i1=m+(c-m)*[.90,.90,.84]+[.004,-.003,0]; i2=m+(c-m)*[.5,.5,.55]+[.16,-.06,0]; g_=part('intake'); grid(g_,[c,i1],m='white',ref=lambda p:(-1,.4,0),ring=True); grid(g_,[i1,i2],m='dark',ref=lambda p:-(p-m-[p[0]-m[0],0,0]),ring=True); flat(g_,list(i2),'dark',(-1,0,0))
    for a,b_,up in((SLIT[0],SLIT[1],-1),(SLIT[1],SLIT[2],0),(SLIT[2],SLIT[3],1)): # the dark walls of the slit
        i=np.nonzero(S.edge(V,A_([a,b_]),False)<1e-4)[0]; i=i[np.argsort(V[i,0])] if up else i[np.argsort(V[i,1])]; grid(part('fin'),[[(V[j,0],V[j,1],s*h[j]) for j in i] for s in(1,-1)],m='dark',ref=lambda c,up=up:(0 if up else 1,up,0))
finmesh()
def scoop(): # the body rises in a soft slope to the lower lip of the scoop, and runs out beside it
    kx=S.PchipInterpolator([1.80,1.95,2.10,2.187,2.32,2.52,2.80],[0,.16,.72,1,.86,.36,0]); kz=S.PchipInterpolator([0,.05,.085,.15,.24,.34],[.96,.985,1,.55,.14,0]); H=.4995-float(S.roof(2.187))-float(0)
    def f(x,z): r=S.skin(x,0*x)[0][...,1]-S.yc(x); t=z/r; P,N=S.skin(x,t); h=H*kx(np.clip(x,1.8,2.8))*kz(np.clip(abs(z),0,.34)); return P+N*(h-.006*(h<2e-3))[...,None]
    def go(xs,zs): X,Z=np.meshgrid(xs,zs,indexing='ij'); P=f(X,Z); N=surf(f,X,Z,4e-3); N*=np.where(N[...,1:2]<0,-1,1); r=S.skin(X,0*X)[0][...,1]-S.yc(X); q=T.s_of(X,np.abs(Z/r)); return X,Z,P,N,q
    for sd in(1,-1):
        for xs,zs in(([1.80,1.95,2.06,2.135,2.187],[0,.05,.085,.15,.24,.34]),([2.187,2.32,2.52,2.80],[.075,.15,.24,.34])):
            X,Z,P,N,q=go(A_(xs),sd*A_(zs)); grid(part('fin'),P,N,T.uv(T.body(X,q,sd)))
scoop()
# the fin under the tail: it is joined to the body along its whole top
_yb=lambda x:float(S.skin(x,math.pi)[0][1]); STR=[(3.94,_yb(3.94)+.01),(4.25,-.940),(4.57,-.916),(5.4,-.858),(6.20,-.803),(6.242,-.780),(6.36,-.55),(6.465,-.34),(6.455,_yb(6.455)+.03)]+[(x,_yb(x)+.03) for x in(6.0,5.5,4.99,4.5,4.2)]; SB=8
def strake(): # a blade 32 mm thick with a narrower rim
    O=A_(STR); rim=S.walk(STR[:SB],.45); P=[tuple(p) for p in O]; E=[(i,(i+1)%len(O)) for i in range(len(O))]; P+=[tuple(p) for p in rim]; ce=A_([5.6,-.62]); P+=[tuple(p+(ce-p)/np.linalg.norm(ce-p)*.05) for p in rim[2:]]+[(5.2,-.76),(5.9,-.62)]; V,F=cdt(P,E); F=F[S.inside(V[F].mean(1),O)]; e=S.edge(V,O[:SB],False)<1e-4; h=np.where(e,.007,.016)
    for sd in(1,-1):
        N=np.zeros((len(V),3)); N[:,2]=sd; X=np.stack([V[:,0],V[:,1],sd*h],1); U=T.uv(T.strake(V[:,0],V[:,1],sd))
        for t in F: tri(part('strake'),X[t],N[t],U[t])
    for p,q in zip(rim,rim[1:]): d=q-p; n_=(d[1],-d[0],0); grid(part('strake'),[[(*p,.007),(*p,-.007)],[(*q,.007),(*q,-.007)]],A_([[n_]*2]*2),A_([[T.uv(T.strake(v[0]*.98+.11,v[1]*.98-.012,1))]*2 for v in(p,q)]))
strake()
# ---- wings and tailplane
CW=A_([0,.007,.028,.07,.14,.25,.36,.48,.62,.76,.90,1.]); CL_=A_([0,.007,.028,.08,.18,.33,.50,.76,1.]); ZW=A_([.80,1.2,1.7,2.75,3.05,3.35,3.70,5.7,8.10,8.18,8.26,8.32,8.38,8.44,8.485,8.50]); TIP=8
def lift(f,Cs,Zs,low,sd,uvf,nm,zmax=None): # one side of a wing as rows of places
    C,Z=np.meshgrid(Cs,Zs,indexing='ij'); P=f(C,Z,low); e=2e-3; C1=np.clip(C,e,1-e); Z1=np.clip(Z,Zs[0]+e,Zs[-1]-e-(.004)); N=surf(lambda c,z:f(c,z,low),C1,Z1); N*=np.where((N[...,1:2]<0)==bool(low),1,-1)
    fr=C==0; N0=N.copy(); N0[fr]=surf(lambda c,z:f(np.abs(c),z,low),np.full(C.shape,.0015),Z1)[fr]; N0[fr]*=np.where((N0[fr][:,1:2]<0)==bool(low),1,-1); n=N0; n[fr]=n[fr]*[1,.25,1]; n/=np.linalg.norm(n,axis=-1,keepdims=True); P=P*[1,1,sd]; n=n*[1,1,sd]; return P,n,T.uv(uvf(P[...,0],P[...,2],sd,low))
KINK=2 # of ZW: up to there the lower side is cut for the way of the leg
for sd in(1,-1):
    for low,cs in((False,CW),(True,CL_)):
        P,N,U=lift(S.wing,cs,ZW,low,sd,T.wing,'wings'); g_=part('wings'); a=KINK if low else 0; grid(g_,P[:,a:TIP+1],N[:,a:TIP+1],U[:,a:TIP+1]); grid(g_,P[:,TIP:],N[:,TIP:],T.uv(T.tip(P[:,TIP:,0],P[:,TIP:,2],sd,low)))
        if not low: # one more place in the middle of the outer spoiler: the game cuts it out of the wing, and its test wants more corners than two large triangles give
            x,z=.66,5.47; q=[i for i,t in enumerate(g_.T) if S.inside(A_([[x,z*sd]]),t[0][:,[0,2]])[0]]; assert len(q)==1; p,n,u,m=g_.T.pop(q[0]); c=(x-S.xle(z))/(S.xte(z)-S.xle(z)); X=S.wing(A_([c]),A_([z]),False)[0]*[1,1,sd]; w=n.sum(0); w/=np.linalg.norm(w); v=T.uv(T.wing(A_([X[0]]),A_([X[2]]),sd,False))[0]
            for i in range(3): j=(i+1)%3; tri(g_,[p[i],p[j],X],[n[i],n[j],w],[u[i],u[j],v],m)
    C0=6; grid(part('wings'),P[:C0+1,:KINK+1],N[:C0+1,:KINK+1],U[:C0+1,:KINK+1])
    # inner part of the lower side with the hole
    q0,q1=P[C0:,0],P[C0:,KINK]; qm=P[C0,1:KINK]; O=[(a[0],a[2]*sd) for a in q1]+[(a[0],a[2]*sd) for a in q0[::-1]]+[(a[0],a[2]*sd) for a in qm]; a,b,zt=L.SLOT; r=lambda z:float(L.rear(z)); sl=[(a-.03,.80),(b+.13,.80),(b+.13,1.075),(r(1.09)+.005,1.09),(r(1.10),1.10),(r(1.15),1.15),(b,1.18),(b,1.40),(b,zt),((a+b)/2,zt),(a,zt),(a,1.40),(a,1.09),(a-.03,1.075)]; n=len(O); PT=list(O)+sl; E=[(i,(i+1)%n) for i in range(n)]+[(n+i,n+(i+1)%len(sl)) for i in range(len(sl))]
    PT+=[(x,z) for z in(1.2,) for x in S.xle(z)+(S.xte(z)-S.xle(z))*CL_[C0+1:-1] if not(a-.05<x<b+.09)]; V,F=cdt(PT,E); m=V[F].mean(1); F=F[S.inside(m,O)&~S.inside(m,sl)]
    cc=np.clip((V[:,0]-S.xle(V[:,1]))/(S.xte(V[:,1])-S.xle(V[:,1])),0,1); X=S.wing(cc,V[:,1],True); C1=np.clip(cc,.002,.998); M=surf(lambda c,z:S.wing(c,z,True),C1,np.clip(V[:,1],.81,1.69)); M*=np.where(M[:,1:2]<0,1,-1); M[cc<1e-6]*=[1,.25,1]; M/=np.linalg.norm(M,axis=1)[:,None]; U=T.uv(T.wing(V[:,0],V[:,1],sd,True))
    for t in F: tri(part('wings'),X[t]*[1,1,sd],M[t]*[1,1,sd],U[t])
# ---- the fairing round the wing's foot, with the round well and the way of the leg cut through its lower side
FP,FN,KC=Q_.ring(); w_=A_(L.round_well(22,WELL))
def black(Q,M,u): # one corner by corner of the seal: black close by, the body's picture from afar
    v=T.uv(T.cell('black',A_([0,1,.5]),A_([.2,.2,.8]))); [FAR.append((*Q[j],*v[j],*u[j])) for j in range(3)]; tri(part('rootfairing'),Q,M,v)
def seal(Q,M,u):
    for w in(((0,0),(1,0),(1,1)),((0,0),(1,1),(0,1))): black(A_([Q[i] for i in w]),A_([M[i] for i in w]),A_([u[i] for i in w]))
def fairing():
    K=len(FP); M=FP.shape[1]
    for sd in(1,-1):
        m=A_([1,1,sd]); U=T.uv(Q_.ring_uv(FP,sd))
        for i in range(K):
            if i==KC: continue
            j=(i+1)%K; Q=A_([FP[i],FP[j]])*m; M=A_([FN[i],FN[j]])*m; u=A_([U[i],U[j]]); grid(part('rootfairing'),Q[:,1:],M[:,1:],u[:,1:]); seal(Q[:,:2],M[:,:2],u[:,:2])
        # the piece with the holes: seen from below, between two of the curves
        a,b=FP[KC],FP[KC+1]; xs=np.linspace(a[0,0],b[0,0],12)[1:-1]; e=[(x,Q_.ZLOW(x)) for x in xs]; g_=[(x,float(S.skin(x,L.belly_t(x,.50))[0][2])) for x in xs]; O=[tuple(p) for p in a[:,[0,2]][::-1]]+e+[tuple(p) for p in b[:,[0,2]]]+g_[::-1]; n=len(O); e2=[(x,z-Q_.SEALW) for x,z in e]; line2=[tuple(a[1,[0,2]])]+e2+[tuple(b[1,[0,2]])]; IN=A_([tuple(p) for p in a[1:,[0,2]][::-1]]+e2+[tuple(p) for p in b[1:,[0,2]]]+g_[::-1])
        h=[tuple(p) for p in w_]; sl=[tuple(p) for p in L.leg_well(1.16)[:-1]]; P=O+h+sl+line2; nh=len(h); E=[(n+nh+len(sl)+i,n+nh+len(sl)+i+1) for i in range(len(line2)-1)]+[(i,(i+1)%n) for i in range(n)]+[(n+i,n+(i+1)%nh) for i in range(nh)]+[(n+nh+i,n+nh+(i+1)%len(sl)) for i in range(len(sl))]
        X,Z=np.meshgrid(np.arange(-.48,.60,.17),[.58,.68,.78,.90,1.02],indexing='ij'); C=np.stack([X.ravel(),Z.ravel()],1); H=A_(h); Hs=A_(sl); P+=[tuple(p) for p in C if S.inside(p[None],A_(O))[0] and S.edge(p[None],A_(O))[0]>.055 and S.edge(p[None],H)[0]>.05 and S.edge(p[None],Hs)[0]>.05 and not S.inside(p[None],H)[0] and not S.inside(p[None],Hs)[0]]
        V,F=cdt(P,E); q=V[F].mean(1); F=F[S.inside(q,A_(O))&~S.inside(q,H)&~S.inside(q,Hs)]; y=lowy(V[:,0],V[:,1])
        for c in(a,b): 
            for p in c: k=np.hypot(V[:,0]-p[0],V[:,1]-p[2])<1e-4; y[k]=p[1]
        d=.004; f=lambda x,z:lowy(x,z); N=np.stack([(f(V[:,0]+d,V[:,1])-f(V[:,0]-d,V[:,1]))/(2*d),-np.ones(len(V)),(f(V[:,0],V[:,1]+d)-f(V[:,0],V[:,1]-d))/(2*d)],1); N/=np.linalg.norm(N,axis=1)[:,None]; u=T.uv(Q_.low_uv(V[:,0],V[:,1],sd)); X=np.stack([V[:,0],y,V[:,1]],1)
        qi=S.inside(V[F].mean(1),IN)
        for t,k in zip(F,qi):
            if k: tri(part('rootfairing'),X[t]*m,N[t]*m,u[t])
            else: black(X[t]*m,N[t]*m,u[t])
def lowy(x,z): # height of the fairing's underside; a little beyond its edges it goes on level
    x,z=np.broadcast_arrays(np.asarray(x,float),np.asarray(z,float)); a=np.array([Q_.ZLOW(v) for v in x.ravel()]).reshape(x.shape); return np.nan_to_num(Q_.low(np.clip(x,-.61,.71),np.clip(z,.503,a-.001)),nan=-1.70)
fairing()
def lowest(x,z): # the visible underside anywhere round the wells
    x,z=float(x),abs(float(z))
    return float(S.skin(x,L.belly_t(x,z))[0][1]) if z<.505 else float(lowy(x,z)) if z<Q_.ZLOW(x) else float(S.wing((x-S.xle(z))/(S.xte(z)-S.xle(z)),z,True)[1])
CT=A_([0,.008,.03,.08,.17,.32,.50,.72,1.]); CTL=A_([0,.008,.03,.09,.22,.50,1.]); ZT=A_([.02,1.6,3.08]); HORN=[(3.115,7.565),(3.315,7.512),(3.385,7.525)],[(3.385,7.575),(3.315,7.557),(3.14,7.605)] # the slot between the fixed part and the elevator's horn, (z, x): its front side outwards, its rear side inwards
tq=lambda x,z:(np.asarray(x)-S.tx(z)[0])/(S.tx(z)[1]-S.tx(z)[0])
def horn(sd): # the outer end of the tailplane, cut along that slot
    zs=A_([3.20,3.28,3.32,3.345,3.358,3.365,3.372,3.38,3.387,3.393,3.40]); fr=lambda z:float(S.tx(z)[0]+(S.tx(z)[1]-S.tx(z)[0])*S._ttip(max(z,3.10)))
    def meet(a,b): # where a side of the slot comes to the front edge
        lo,hi=0.,1.
        for _ in range(40): m=(lo+hi)/2; p=A_(a)+(A_(b)-a)*m; lo,hi=(m,hi) if p[1]>fr(p[0]) else (lo,m)
        return tuple(A_(a)+(A_(b)-a)*lo)
    A,B=HORN; p,q=meet(A[1],A[2]),meet(B[1],B[0]); side=[(z,fr(z)) for z in zs if z<p[0]-.004]+[p,A[1],A[0],B[2],B[1],q]+[(z,fr(z)) for z in zs if z>q[0]+.004]; back=[(z,float(S.tx(z)[1])) for z in(3.39,3.33,3.22)]
    for low in(False,True):
        cs=CTL if low else CT; x0,x1=[float(v) for v in S.tx(3.08)]; O=side+back+[(3.08,x0+(x1-x0)*c) for c in cs[::-1]]; P=list(O); n=len(O); OA=A_(O)
        P+=[t for t in[(z,float(S.tx(z)[0]+(S.tx(z)[1]-S.tx(z)[0])*c)) for z,l in((3.20,(.012,.05,.14,.27)),(3.29,(.05,.13,.24)),(3.335,(.12,.2)),(3.22,(.55,.75)),(3.33,(.42,.6,.8)),(3.375,(.55,.75))) for c in l] if S.inside(A_([t]),OA)[0] and S.edge(A_([t]),OA)[0]>.006]
        V,F=cdt(P,[(i,(i+1)%n) for i in range(n)]); F=F[S.inside(V[F].mean(1),OA)]; z,x=V[:,0],V[:,1]; t=np.where(z>3.10,S._ttip(np.clip(z,3.10,3.40)),0.); c=np.clip((tq(x,z)-t)/np.maximum(1e-6,1-t),0,1); X=S.tail(c,z,low); e=2e-3; C1,Z1=np.clip(c,e,1-e),np.clip(z,3.0,3.392); N=surf(lambda c,z:S.tail(c,z,low),C1,Z1); N*=np.where((N[:,1:2]<0)==bool(low),1,-1); k=(c<1e-4)|((t>.3)&(c<.02)); N[k]*=[1,.25,1]; N/=np.linalg.norm(N,axis=1)[:,None]; U=T.uv(T.tail(x,z,sd,low))
        for f in F: tri(part('hstab'),X[f]*[1,1,sd],N[f]*[1,1,sd],U[f])
    W=[p,A[1],A[0],B[2],B[1],q]
    for a,b in zip(W,W[1:]): # its white walls
        g_=[[S.tail(np.clip((tq(v[1],v[0])-float(S._ttip(max(3.10,v[0]))))/(1-float(S._ttip(max(3.10,v[0])))),0,1),v[0],l)*[1,1,sd] for v in(a,b)] for l in(False,True)]; d=A_(b)-a; r=(-d[0],0,d[1]*sd); grid(part('hstab'),g_,m='leg',ref=lambda c,r=r:r)
for sd in(1,-1):
    for low in(False,True): grid(part('hstab'),*lift(S.tail,CTL if low else CT,ZT,low,sd,T.tail,'hstab'))
    horn(sd)
# ---- engines: cover with a round bright lip, the way in with a dark disc where the fan is, a slanted pipe
EC=A_([0,S.EY,S.EZ]); FAN=2.918; NA=36; AN=np.linspace(-math.pi,math.pi,NA+1); LIP0,LIP1=2.357,2.465
def ring(x,r,sd,a): return np.stack([np.broadcast_to(x,a.shape),S.EY+r*np.sin(a),sd*(S.EZ+r*np.cos(a))],-1)
def outer(x,a): # the cover, with its front end rounded towards the lip
    r=S.nacelle(np.maximum(x,LIP1),a); k=np.clip((LIP1-x)/(LIP1-LIP0),0,1); return .313+(r-.313)*np.sqrt(np.clip(1-k**2.4,0,1))
XN=A_([LIP1,2.62,2.90,3.30,3.75,4.25,4.65])
def nac(a): return a/2/math.pi # around it, for the picture
for sd,n in((1,'L'),(-1,'R')):
    m=A_([1,1,sd]); mid=A_([0,S.EY,sd*S.EZ])
    # painted cover
    aa=np.broadcast_to(AN,(len(XN)+1,NA+1)); xx=np.concatenate([np.broadcast_to(XN[:,None],(len(XN),NA+1)),S.NOZZLE(AN)[None]]); f=lambda x,a:ring(x,S.nacelle(x,a),1,a); P=f(xx,aa); N=surf(f,xx,aa); N*=np.sign((N*(P-A_([0,S.EY,S.EZ])*[0,1,1]-P*[1,0,0])).sum(-1,keepdims=True)); grid(part('nacelle'+n),P*m,N*m,T.uv(T.nacelle(xx,aa,sd)))
    # lip
    xl=[LIP1,LIP1-.055,LIP0+.018,LIP0]; Q=[ring(x,outer(np.full(NA,x),AN[:-1]),sd,AN[:-1]) for x in xl]+[ring(x,np.full(NA,r),sd,AN[:-1]) for x,r in((LIP0+.012,.292),(LIP0+.075,.276))]; up=abs((AN[:-1]-math.pi/2+math.pi)%(2*math.pi)-math.pi); rd=Q[0]-[LIP1,0,0]-mid; rd/=np.linalg.norm(rd,axis=1)[:,None]; grid(part('lip'+n,80),Q,A_([rd*math.cos(f)-A_([math.sin(f),0,0]) for f in np.radians([6,28,52,84,130,172])]),A_([T.uv(T.lip(up,np.full(NA,i))) for i in range(len(Q))]),ref=lambda c:A_([(-1 if c[0]<LIP0+.03 else 0),0,0])+(c-[c[0],S.EY,sd*S.EZ])*(1 if math.hypot(c[1]-S.EY,abs(c[2])-S.EZ)>.306 else -1),ring=True)
    # way in, disc: half as many sides, begins a little inside the lip
    b=AN[:-1:2]; Q=[ring(x,np.full(NA//2,r),sd,b) for x,r in((LIP0+.074,.279),(2.62,.284),(FAN,.290))]; grid(part('duct'+n,60),Q,m='bay',ref=lambda c:-(c-[c[0],S.EY,sd*S.EZ]),ring=True)
    c=A_([FAN,S.EY,sd*S.EZ])
    for i in range(NA//2): q=[Q[-1][i],Q[-1][(i+1)%(NA//2)],c]; k=np.cross(q[1]-q[0],q[2]-q[0])[0]; tri(part('disc'+n),q if k<0 else q[::-1],None,None,'dark')
    # pipe: a bright wall, dark further in
    a=AN; e=S.NOZZLE(a); r=S.nacelle(e,a); w=lambda x,r:ring(x,r,sd,a); g_=part('pipe'+n,30); u=np.linspace(0,1,NA+1); rad=(w(e,r)-w(e,r*0)); rad/=np.linalg.norm(rad,axis=1)[:,None]
    q=w(e-.003,r-.012); q[1::2]=(q[0:-1:2]+q[2::2])/2; grid(g_,[w(e,r),q],[A_([1.,0,0])+rad*.5,np.tile([1.,0,0],(NA+1,1))],A_([T.uv(T.cell('metal',u,u*0)),T.uv(T.cell('metal',u,u*0+1))]))
    j=slice(None,None,2); a=a[j]; u=u[j]; rad=rad[j]; e,r=e[j],r[j]; Q=[w(x,y) for x,y in((e-.003,r-.012),(e-.13,r-.018),(e-.34,np.minimum(r-.022,.300)))]; grid(g_,Q,[-rad]*3,A_([T.uv(T.bit('pipe',.02+.96*u,np.full(len(u),v))) for v in(.03,.42,.97)])); Q=[Q[-1],w(np.full(len(a),4.30),np.full(len(a),.265))]; grid(g_,Q,m='dark',ref=lambda c:-(c-[c[0],S.EY,sd*S.EZ])); flat(g_,list(Q[-1][:-1]),'dark',(1,0,0))
    lathe(g_,(4.30,S.EY,sd*S.EZ),(1,0,0),[(0,.17),(.18,.135),(.36,0)],10,['hot']*2)
# ---- what holds the engines: a flat slab with a straight blunt front, that goes over into the body's shoulder in a round and gets thin behind the pipe
_PX=[2.642,2.648,2.662,2.700,2.95,3.50,4.10,4.45,4.90]; _PT=S.PchipInterpolator(_PX,[-.022,.008,.034,.055,.060,.060,.058,.006,-.105]); _PU=S.PchipInterpolator(_PX,[-.022,-.052,-.078,-.100,-.104,-.114,-.126,-.134,-.142])
def arm(c,u,low): # c front to back, u from the body (0) out to the engine (1)
    c,u=np.broadcast_arrays(np.asarray(c,float),np.asarray(u,float)); X0=2.642+2.258*c; y=(_PU if low else _PT)(X0); wall=lambda x,y:S.skin(x,S.at(x,y))[0][...,2]; k=0*c if low else np.clip((X0-2.66)/.30,0,1); k=k*k*(3-2*k)*(1-.55*np.clip((X0-4.2)/.7,0,1)); hf=.105*k; za=wall(X0,y+hf)-.008; zb=wall(X0,y)+.012+.125*k; v=np.clip(u/.6,0,1)
    q=wall(X0,y+hf+.02)-wall(X0,y+hf-.02); l=np.hypot(q,.04); L_=np.hypot(zb-za,hf); z=(2*v**3-3*v*v+1)*za+(v**3-2*v*v+v)*L_*(-q/l)*1.1+(3*v*v-2*v**3)*zb+(v**3-v*v)*L_*1.1; Y=(2*v**3-3*v*v+1)*(y+hf)+(v**3-2*v*v+v)*L_*(-.04/l)*1.1+(3*v*v-2*v**3)*y
    r=S.nacelle(X0,math.pi+0*X0); ze=np.minimum(1.16,S.EZ-np.sqrt(np.maximum(.02,r*r-(y-S.EY)**2))+.02); w=np.clip((u-.6)/.4,0,1); z=z+(ze-zb)*w; Y=np.where(w>0,y,Y); return np.stack([X0-.135*np.clip((z-.42)/.63,0,1.2)*np.clip((X0-3.6)/1.3,0,1)**2,Y,z],-1)
for sd in(1,-1):
    cs=(A_(_PX)-2.642)/2.258; E=[]
    for low,us in((False,A_([0,.2,.4,.6,1.])),(True,A_([.3,1.]))):
        C,U_=np.meshgrid(cs,us,indexing='ij'); P=arm(C,U_,low); f=lambda c,u:arm(c,u,low); N=surf(f,np.clip(C,2e-3,.998),np.clip(U_,2e-3,.998)); N*=np.where((N[...,1:2]<0)==low,1,-1); N[0]=[-1,0,0]; N[1]=(N[1]+[-1.6,0,0]); N/=np.linalg.norm(N,axis=-1,keepdims=True); grid(part('pylon'),P*[1,1,sd],N*[1,1,sd],T.uv(T.pylon(P[...,0],np.maximum(.60,P[...,2]),sd,low))); E.append(P[-1])
    a=E[0][[0,3,4]]; b=E[1][[0,1,1]]; b=A_([E[1][0]+(E[1][1]-E[1][0])*np.clip((p[2]-E[1][0][2])/(E[1][1][2]-E[1][0][2]),0,1) for p in a]); grid(part('pylon'),[a*[1,1,sd],b*[1,1,sd]],A_([[(1.,0,0)]*3]*2),A_([T.uv(T.pylon(a[:,0]-.03,np.maximum(.60,a[:,2]),sd,False))]*2))
# ---- covers of the flap arms, three under each wing: like a torpedo, pointed in front, round below. Behind a slanted joint follows a tail piece that is fixed to the flap and moves with it
PSI=A_([-1.571,-.98,-.36,.36,.98,1.571]) # around its underside
def under(x,z): c=(x-S.xle(z))/(S.xte(z)-S.xle(z)); return float(S.wing(min(c,.985),z,True)[1]) if c<.985 else float(S.yte(z))
def bulge(z0,sd,xt,xb,wd,dp,ends,psi=PSI,up=.012): # rows of places: where each row is at the wing (xt) and at its lowest line (xb), how wide and how deep it is there
    Q=[]
    for a,b,w,d in zip(xt,xb,wd,dp): Q.append([(lambda x:(x,under(x,z0)+up-(d+up)*max(0,math.cos(p))**.8,z0+w*math.sin(p)))(a+(b-a)*max(0,math.cos(p))**.8) for p in psi])
    Q=A_(Q)*[1,1,sd]; k=np.gradient(Q,axis=0); l=np.gradient(Q,axis=1); N=np.cross(k,l); N/=np.maximum(1e-9,np.linalg.norm(N,axis=-1,keepdims=True)); c=Q.mean(1,keepdims=True)+[0,.05,0]; N*=np.sign((N*(Q-c)).sum(-1,keepdims=True)); g_=part('pods'); u=lambda q:T.uv(T.pod(np.clip(q[...,0]-xt[0]-.55,-.55,.80),np.clip(q[...,1]-under(xt[0],z0)-.0,-.17,0)))
    for i in(0,-1):
        if np.ptp(Q[i],axis=0).max()<.03: N[i]=N[i+1 if i==0 else -2]
    grid(g_,Q,N,u(Q))
    for i,e,s in((0,Q[0],-1),(-1,Q[-1],1)):
        if ends[i]: flat(g_,list(e),ends[i],(s,0,0))
    return Q
PODS=((1.98,-.02,.85,.170),(3.23,-.02,.92,.158),(4.87,-.018,1.02,.146)) # z, x of its point, x of its flat end behind, how deep it hangs there
for sd in(1,-1):
    for z0,x0,x1,dp in PODS: # the joint begins 40 cm before the end at the wing and runs slanting to the lower corner
        xj=x1-.41; r=A_([0,.05,.15,.33,.62,1.]); xb=x0+(x1-.045-x0)*r; q=(xb-x0)/(x1-x0); wd=.002+.092*np.sin(np.clip(q/.42,0,1)*math.pi/2)**.8*(1-.16*np.clip((q-.6)/.4,0,1)); d_=.002+(dp-.002)*np.sin(np.clip(q/.50,0,1)*math.pi/2)**.8
        bulge(z0,sd,x0+(xj-x0)*r,xb,wd,d_,(None,'dark')); bulge(z0,sd,A_([xj+.013,(xj+x1)/2,x1]),A_([x1-.030,x1-.014,x1]),A_([.076,.075,.072]),A_([dp-.004,dp-.003,dp-.003]),('dark','white'))
    for z0,x0,x1,w,d in((6.47,.66,.90,.030,.070),(6.59,.90,1.10,.026,.062)): r=A_([0,.12,.40,.75,1.]); xs=x0+(x1-x0)*r; bulge(z0,sd,xs,xs,w*A_([.05,.6,1,.85,.35]),d*A_([.03,.55,1,.72,.16]),(None,None),A_([-1.571,-.6,.6,1.571])) # the arms of the aileron: two small covers one behind the other
# ---- wells. The wheels' are round, with a white raised ring and a black rubber one inside it; the way of the leg is a dark slot of its own
b_=part('mainbay',50); CEIL=-1.26
def round_place(sd):
    n=22; m=A_([1,1,sd]); xz=lambda r:A_(L.round_well(n,r)); low=lambda W:A_([(x,lowest(x,z),z) for x,z in W]); R=[(xz(.392),0),(xz(.376),-.040),(xz(.347),-.046),(xz(.347),-.046),(xz(.311),-.030)]; P=[low(w)+[0,d,0] for w,d in R]; P[0][:,1]+=.006
    c=A_([L.WHEEL[0],0,L.WHEEL[1]]); o=P[0]-c; o[:,1]=0; o/=np.linalg.norm(o,axis=1)[:,None]; dn=A_([0,-1.,0]); s=[T.s_of(w[0][:,0],L.belly_t(w[0][:,0],np.minimum(w[0][:,1],.80))) for w in R[:3]]
    w1=np.linspace(0,1,n); U=[T.uv(T.cell('white',w1,0*w1+v)) for v in(0,.5,1)]; grid(b_,[p*m for p in P[:3]],[(o*.8+dn*.6)*m,(o*.3+dn*.95)*m,np.tile(dn,(n,1))],U,ring=True) # white, as on the real one, whatever the belly's paint
    a=np.linspace(0,1,n); k=T.uv(T.cell('black',a,0*a)),T.uv(T.cell('black',a,0*a+1)); grid(b_,[P[3]*m,P[4]*m],[np.tile(dn,(n,1))-o*[.3,0,.3*1]*m if 0 else np.tile(dn,(n,1))]*2,k,ring=True)
    w=low(xz(WELL))+[0,-.012,0]; t=w.copy(); t[:,1]=CEIL; t=c*[1,0,1]+(t-c*[1,0,1])*[.88,1,.88]; grid(b_,[P[4]*m,t*m],m='well',ref=lambda q:(c-q*m)*[1,0,1]*m,ring=True); flat(b_,[p*m for p in t],'well',(0,-1,0))
for sd in(1,-1):
    round_place(sd)
    a,b,zt=L.SLOT; lw=L.leg_well(1.19)[:-1]; w=A_(lw+[(b,1.40),(b,zt),((a+b)/2,zt),(a,zt),(a,1.40)]); n=len(w)
    top=lambda x,z:min(-1.36,float(S.wing((x-S.xle(z))/(S.xte(z)-S.xle(z)),max(z,.80),False)[1])-.07); P3=lambda p,y:A_((p[0],y,p[1]*sd)); o=np.sign(sum(w[i,0]*w[(i+1)%n,1]-w[(i+1)%n,0]*w[i,1] for i in range(n)))
    u=w.copy(); u[:,0]=(a+b)/2+(w[:,0]-(a+b)/2)*.60 # narrower at the top: a wall that stands exactly in the line of sight comes through the skin above it, and straight from above is a view the game has
    for i in range(n): j=(i+1)%n; e=w[j]-w[i]; flat(b_,[P3(w[i],lowest(*w[i])),P3(w[j],lowest(*w[j])),P3(u[j],top(*u[j])),P3(u[i],top(*u[i]))],'well',(-e[1]*o,0,e[0]*o*sd))
    V,F=cdt([tuple(p) for p in u],[(i,(i+1)%n) for i in range(n)]); F=F[S.inside(V[F].mean(1),u)]
    for t in F: q=A_([P3(V[i],top(*V[i])) for i in t]); k=np.cross(q[1]-q[0],q[2]-q[0]); tri(b_,q if k[1]<0 else q[::-1],None,None,'well')
w=L.NOSE[1:-1]; O=[(x,float(S.skin(x,L.belly_t(x,z))[0][1]),z) for x,z in w]; O=O+[(x,y,-z) for x,y,z in O[::-1]]
def nosebay():
    top=lambda x:float(np.interp(x,[-7.99,-7.6,-7.0,-6.5],[-.92,-.76,-.70,-.90])); c=np.mean(O,0)
    for a,b in zip(O,O[1:]+O[:1]):
        a,b=A_(a),A_(b); r=c-(a+b)/2; r[1]=0; u,v=a.copy(),b.copy(); u[1]=top(a[0]); v[1]=top(b[0]); flat(part('nosebay'),[a,b,v,u],'pale',r)
    n=len(O)//2
    for i in range(n-1): q=[O[i],O[i+1],O[-2-i],O[-1-i]]; flat(part('nosebay'),[(p[0],top(p[0]),p[2]) for p in q],'pale',(0,-1,0))
nosebay()
exec(open(HERE+'/parts.py').read()) # doors, landing gear, aerials and their movements
