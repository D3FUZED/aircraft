# usage: prep.py   -> xml/e35l.ac, xml/e35l.xml, xml/e35l_n.npz
# Embraer Legacy 600/650. The two free models of it (AI/Aircraft/Embraer-Legacy of FlightGear's data, and the airliner sister Embraer-ERJ-145 of fgaddon, both GPL 2) are the starting point: how the parts are divided, how the
# wheels, doors and reversers move. Their skin was too coarse to be seen from near by, so every surface is made anew here from the curves of shape.py, which follow the maker's drawing.
# Building: x back from the nose, y up from the middle of the body, z left. File: the same, turned so that it stands level. Movements (FlightGear): x back, y right, z up.
import sys,math,os,numpy as np,bpy
from mathutils.geometry import delaunay_2d_cdt
from mathutils import Vector
D_=os.path.dirname(os.path.abspath(__file__)); H=D_+'/../../'; sys.path.insert(0,D_)
import shape as G, sheet as SH
T='e35l'; TA,TB,TM='e35l.png','e35lw.png','e35lm.png'; rad=math.radians; TF,TWO,TWI,TWN,TL,TD=['e35l%s.png'%k for k in('f','wo','wi','wn','l','d')] # small pictures: frame of the windscreen, main wheel from outside and from inside, nose wheel, lamp, bright disc of a vane
MATS=[('white',(.95,.95,.95)),('chrome',(.74,.75,.77)),('bay',(.20,.21,.22)),('frame',(.42,.43,.44)),('glass',(.12,.15,.18)),('lens',(.80,.83,.86)),('tyre',(.12,.12,.13)),('steel',(.60,.62,.64)),('dark',(.10,.10,.11)),('leg',(.83,.84,.84)),('lining',(.80,.78,.74)),('step',(.36,.37,.39)),('hot',(.30,.26,.225)),('wing',(.80,.81,.82)),('hub',(.78,.78,.77)),('red',(.56,.11,.10)),('strut',(.56,.57,.58)),('blue',(.45,.495,.55)),('duct',(.25,.255,.265)),('slot',(.10,.10,.11)),('lampglass',(.20,.20,.20)),('reflector',(.40,.42,.45)),('tiplens',(.60,.64,.68)),('navleft',(.72,.13,.11)),('navright',(.10,.55,.30)),('rib',(.66,.67,.67)),('handle',(.44,.20,.16)),('pit',(.018,.018,.02)),('rubber',(.045,.047,.05)),('pale',(.70,.71,.71)),('ring',(.075,.075,.08))]; MI={n:i for i,(n,_) in enumerate(MATS)}
OUT={}; PN=[]; NN=[]
class Obj:
    def __init__(s,n,cr,tex): s.n,s.cr,s.tex=n,cr,tex; s.V=[]; s.F=[]; s.at={}
    def v(s,p):
        k=tuple(np.round(p,5))
        if k not in s.at: s.at[k]=len(s.V); s.V.append(tuple(map(float,p)))
        return s.at[k]
def ob(n,tex='',cr=35): return OUT.setdefault(n,Obj(n,cr,tex))
lev=lambda p:(lambda q:np.array([q[0],q[1],p[2]]))(G.turn(p[0],p[1]))
def tri(n,P,N=None,U=None,mat='white',tex='',cr=35,ref=None): # one triangle. N: its smooth directions at the corners; ref: only which way it looks; neither: the front is where the order says
    P=np.asarray(P,float); k=np.cross(P[1]-P[0],P[2]-P[0])
    if np.linalg.norm(k)<2e-8: return
    if N is not None: N=np.asarray(N,float); ref=N.sum(0)
    if ref is not None and k@np.asarray(ref,float)<0: P=P[::-1]; N=N[::-1] if N is not None else None; U=U[::-1] if U is not None else None
    o=ob(n,tex if U is not None else '',cr); Q=[lev(p) for p in P]; ids=[o.v(q) for q in Q]
    if len(set(ids))<3: return
    o.F.append((MI[mat],[(i,float(u[0]),float(u[1])) for i,u in zip(ids,U if U is not None else [(0,0)]*3)]))
    if U is not None and N is not None:
        for q,m in zip(Q,N): m=lev(m); PN.append((q[0],-q[2],q[1])); NN.append((m[0],-m[2],m[1]))
MIR=np.array([1,1,-1.])
def both(f): f(1,'L'); f(-1,'R') # f(side, letter); side 1 left. Shapes are described on the left and mirrored by `S`
def S(P,s): return np.asarray(P,float)*(MIR if s<0 else 1)
def quadmesh(n,P,mat='white',N=None,U=None,tex='',ref=None,cr=35,closed=False): # grid of points [i][j]
    P=np.asarray(P,float); a,b=P.shape[:2]; U=np.asarray(U,float) if U is not None else None
    for i in range(a-1):
        for j in range(b if closed else b-1):
            k=(j+1)%b; c=[(i,j),(i+1,j),(i+1,k),(i,k)]
            u,v_=(np.linalg.norm(P[c[p]]-P[c[q]]) for p,q in((0,2),(1,3))) # a slanted net is cut along the shorter diagonal, or its light looks like feathers
            for t in((0,1,2),(0,2,3)) if (u<v_ if max(u,v_)>1.25*min(u,v_) else (i+j)%2) else ((0,1,3),(1,2,3)):
                q=[c[v] for v in t]; p=[P[v] for v in q]
                if N is not None: nn=[N[v] for v in q]
                else: nn=None
                tri(n,p,nn,[U[v] for v in q] if U is not None else None,mat,tex,cr,ref(sum(p)/3) if ref is not None and N is None else None)
def mu(N,t,soft=False): # place in the little picture of polished metal: how high the surface looks decides what it mirrors; t runs along the strip. The first quarter of it goes over from white, only `soft` uses that
    N=np.asarray(N,float); e=np.degrees(np.arcsin(np.clip(N[...,1]/np.maximum(np.linalg.norm(N,axis=-1),1e-9),-1,1))); return np.stack([.04+.92*(lambda q:q if soft else .3+.7*q)(np.broadcast_to(np.asarray(t,float),e.shape)),.02+.96*(e+90)/180],-1)
def stitch(n,A,B,NA,NB,mat='white',UA=None,UB=None,tex='',ref=None): # a ring of 2k points to a ring of k points
    k=len(B)
    for i in range(k):
        a,b,c,d,e=2*i,2*i+1,(2*i+2)%(2*k),i,(i+1)%k
        for t in((('A',a),('A',b),('B',d)),(('A',b),('B',e),('B',d)),(('A',b),('A',c),('B',e))):
            P=[(A if q=='A' else B)[j] for q,j in t]; N=None if NA is None else [(NA if q=='A' else NB)[j] for q,j in t]; U=None if UA is None else [(UA if q=='A' else UB)[j] for q,j in t]; tri(n,P,N,U,mat,tex,ref=None if ref is None else ref(sum(P)/3))
def patch(n,P,mat,ref,lift=.0035): # a flat dark or light piece that lies just above a skin, for edges sharper than the picture has
    P=np.array(P,float); r=np.asarray(ref,float); r=r/np.linalg.norm(r)*lift
    if P.ndim==2 and len(P)==4: tri(n,(P+r)[:3],mat=mat,ref=ref); tri(n,(P+r)[[0,2,3]],mat=mat,ref=ref)
    elif P.ndim==2: fan(n,list(P+r),P.mean(0)+r,mat,ref)
    else: quadmesh(n,P+r,mat,ref=lambda p:np.asarray(ref,float))
def fan(n,ring,mid,mat,ref,cr=35):
    for i in range(len(ring)): tri(n,[ring[i],ring[(i+1)%len(ring)],mid],mat=mat,cr=cr,ref=ref)
def frame(a,b): d=(b-a)/np.linalg.norm(b-a); e=np.cross(d,[0,0,1.] if abs(d[2])<.9 else [0,1.,0]); e/=np.linalg.norm(e); return d,e,np.cross(d,e)
def rod(n,a,b,r,mat='leg',k=0,r2=None,caps=True):
    k=k or (6 if r<.05 else 8)
    a,b=np.array(a,float),np.array(b,float); r2=r if r2 is None else r2; d,e,g=frame(a,b); w=[math.cos(t)*e+math.sin(t)*g for t in np.linspace(0,2*math.pi,k,endpoint=False)]; A=np.array([[a+q*r for q in w],[b+q*r2 for q in w]]); m=(a+b)/2
    quadmesh(n,A,mat,ref=lambda p:p-a-d*((p-a)@d),closed=True)
    if caps is True: fan(n,A[0],a,mat,-d)
    if caps: fan(n,A[1],b,mat,d)
def box(n,c,x,y,z,mat='leg'): # middle and three half edges
    c,x,y,z=(np.array(v,float) for v in(c,x,y,z))
    for a,b,w in((x,y,z),(y,z,x),(z,x,y)):
        for s in(1,-1): m=c+s*w; q=[m-a-b,m+a-b,m+a+b,m-a+b]; tri(n,q[:3],mat=mat,ref=s*w); tri(n,[q[0],q[2],q[3]],mat=mat,ref=s*w)
def lathe(n,c,ax,prof,mat,k=24): # prof: (along the axis, radius)
    c,ax=np.array(c,float),np.array(ax,float); d,e,g=frame(c,c+ax); w=[math.cos(t)*e+math.sin(t)*g for t in np.linspace(0,2*math.pi,k,endpoint=False)]; P=np.array([[c+d*h+q*r for q in w] for h,r in prof])
    for i in range(len(prof)-1): # each ring faces to the left of the way along the profile
        dh,dr=prof[i+1][0]-prof[i][0],prof[i+1][1]-prof[i][1]
        quadmesh(n,P[i:i+2],mat,ref=lambda p,dh=dh,dr=dr:(lambda o:o/max(1e-9,np.linalg.norm(o))*dh-d*dr)(p-c-d*((p-c)@d)),closed=True)
def wick(a,b): rod('wicks',a,b,.003,'step',3,.002,None) # thin rod that leads static electricity away
def loose(n,poly,thick,mat,k): # flat plate: outline and how thick (a vector)
    P=np.array(poly,float); t=np.array(thick,float); m=P.mean(0)
    for s in(1,-1): fan(n,list(P+s*t/2),m+s*t/2,mat,s*t)
    for i in range(len(P)): a,b=P[i],P[(i+1)%len(P)]; e=np.cross(b-a,t); e=e if e@((a+b)/2-m)>0 else -e; tri(n,[a+t/2,b+t/2,b-t/2],mat=mat,ref=e); tri(n,[a+t/2,b-t/2,a-t/2],mat=mat,ref=e)
# ---- triangles between given points and outlines in the plane of a surface
def inside(p,poly):
    x,y=p; r=False; n=len(poly)
    for i in range(n):
        (a,b),(c,d)=poly[i],poly[(i+1)%n]
        if (b>y)!=(d>y) and x<(c-a)*(y-b)/(d-b)+a: r=not r
    return r
def segd(p,a,b): d=b-a; t=np.clip(((p-a)*d).sum(-1)/max(1e-12,d@d),0,1); return np.linalg.norm(p-a-t[...,None]*d,axis=-1)
def cut(pts,polys,gap=.05,lines=(),warp=lambda x:x): # pts: loose points; polys: closed outlines. Returns points and triangles with the number of the innermost outline (or -1). warp: x as it counts for the shape of the triangles
    pts=np.array(pts,float); keep=np.ones(len(pts),bool)
    for L,cl in [(q,1) for q in polys]+[(q,0) for q in lines]:
        for i in range(len(L) if cl else len(L)-1): keep&=segd(pts,np.array(L[i]),np.array(L[(i+1)%len(L)]))>(.005 if max(L[i][0],L[(i+1)%len(L)][0])<1e-6 else gap)
    V=[tuple(p) for p in pts[keep]]; E=[]; at={}
    def add(p):
        k=tuple(np.round(p,6))
        if k not in at: at[k]=len(V); V.append((float(p[0]),float(p[1])))
        return at[k]
    for L,cl in [(q,1) for q in polys]+[(q,0) for q in lines]:
        ids=[add(p) for p in L]; E+=[(ids[i],ids[(i+1)%len(ids)]) for i in range(len(ids) if cl else len(ids)-1)]
    r=delaunay_2d_cdt([Vector((warp(v[0]),v[1])) for v in V],[e for e in E if e[0]!=e[1]],[],0,1e-6); P=np.array([tuple(V[o[0]]) for o in r[3]]); assert all(r[3]),'outlines cross'; F=[f for f in r[2] if len(f)==3]; C=[P[list(f)].mean(0) for f in F]
    return P,F,[next((k for k,q in enumerate(polys) if inside(c,q)),-1) for c in C]
def dense(poly,step,cl=True): # more points on an outline
    o=[]; n=len(poly)
    for i in range(n if cl else n-1):
        a,b=np.array(poly[i],float),np.array(poly[(i+1)%n],float); k=max(1,int(math.ceil((abs(b-a)/np.array(step)).max()-1e-6))); o+=[tuple(a+(b-a)*j/k) for j in range(k)]
    return o if cl else o+[tuple(poly[-1])]
def rounded(x0,x1,y0,y1,r,k=3): # a door with round corners
    o=[]
    for x,y,t0 in((x1-r,y1-r,0),(x0+r,y1-r,90),(x0+r,y0+r,180),(x1-r,y0+r,270)): o+=[(x+r*math.cos(rad(t0+90*i/k)),y+r*math.sin(rad(t0+90*i/k))) for i in range(k+1)]
    return o
# ================================================= the body
RR=G.R; ang=lambda x,y:G.angle(x,y=y)*RR # (x, height) -> the plane of the skin
def onskin(poly): p=np.array(poly); return list(zip(p[:,0],ang(p[:,0],p[:,1])))
L1=(4.54,5.28,-.73,1.02); C1=(18.585,19.585,-.92,.10)
door1=onskin(dense(rounded(*L1,.12),(.3,.14))); door2=onskin(dense(rounded(*C1,.09),(.33,.14)))
# cockpit windows: corners from the drawing's views from above (z) and from the side (y)
zs=lambda L:[(x,float(G.angle(x,z=z)[0]*RR)) for x,z in L]
def soften(poly,rr,k=3): # round corners where the outline turns by more than 35 degrees
    P=np.array(poly,float); o=[]; n=len(P)
    for i in range(n):
        a,b,c=P[i-1],P[i],P[(i+1)%n]; u,v=(a-b)/np.linalg.norm(a-b),(c-b)/np.linalg.norm(c-b); w=math.acos(np.clip(u@v,-1,1))
        if math.degrees(w)>145: o.append(tuple(b)); continue
        d=min(rr/math.tan(w/2),.45*np.linalg.norm(a-b),.45*np.linalg.norm(c-b)); p,q=b+u*d,b+v*d; o+=[tuple(p*(1-t)**2+b*2*t*(1-t)+q*t*t) for t in np.linspace(0,1,k+1)]
    return o
pane1=dense(soften(zs([(2.497,.085),(2.49,.2),(2.545,.38),(2.64,.57),(2.73,.69),(2.83,.785),(2.93,.852)])+zs([(3.362,.682),(3.27,.5),(3.19,.36),(3.145,.2),(3.12,.085)]),.05),(.2,.2))
pane2=dense(soften(onskin([(3.105,.272),(3.35,.243),(3.60,.215),(3.862,.183),(3.862,.45),(3.862,.708),(3.66,.722),(3.448,.726),(3.27,.49)]),.055),(.2,.16))
def margin(poly,d): # the outline moved d metres outward, measured on the skin itself and not in its unrolled plane
    p=np.array(poly,float); m=len(p); t=p[:,1]/RR; h=1e-3; ex=(G.body(p[:,0]+h,t)-G.body(p[:,0]-h,t))/(2*h); es=(G.body(p[:,0],t+h)-G.body(p[:,0],t-h))/(2*h*RR); o=[]; q=p-p.mean(0); sg=np.sign(np.sum(q[:,0]*np.roll(q[:,1],-1)-np.roll(q[:,0],-1)*q[:,1]))
    for i in range(m):
        a=ex[i]/np.linalg.norm(ex[i]); c=np.cross(ex[i],es[i]); c/=np.linalg.norm(c); b=np.cross(c,a); J=np.array([[ex[i]@a,es[i]@a],[ex[i]@b,es[i]@b]]); u,v=J@(p[i]-p[i-1]),J@(p[(i+1)%m]-p[i]); u/=np.linalg.norm(u); v/=np.linalg.norm(v)
        nu,nv=[np.array([w[1],-w[0]])*sg for w in(u,v)]; k=nu+nv; k/=np.linalg.norm(k); k*=d/max(.62,k@nu); o.append(p[i]+np.linalg.solve(J,k))
    o=np.array(o); o[:,1]=np.minimum(o[:,1],math.pi/2*RR-.007); return [tuple(v) for v in o]
frame1,frame2=margin(pane1,.030),margin(pane2,.024) # black rubber round the panes
away=lambda q:min(float(segd(np.array([q]),np.array(a),np.array(b))[0]) for a,b in zip(frame2,frame2[1:]+frame2[:1]))*(-1 if inside(q,frame2) else 1); wide=[margin(pane1,d) for d in(.098,.088,.078,.068,.058,.048,.040)]; metal=[next((w[i] for w in wide if away(w[i])>.014),wide[-1][i]) for i in range(len(pane1))]; screws=[margin(pane1,.047),margin(pane1,.082)] # one bare metal frame with two rows of screws round each half of the windscreen; the two meet in the middle post
FR=(2.33,3.52,.64,1.80); fuv=lambda P:np.stack([(P[:,0]-FR[0])/(FR[1]-FR[0]),(P[:,1]-FR[2])/(FR[3]-FR[2])],-1) # its place in a picture of its own
WELL=(.58,2.26,2.47,.30,.13) # nose wheel: front, rear end of the long doors, end of the narrow slot that a plate on the leg closes; half width of both
zl=lambda x,z:float(G.angle(x,z=z,low=True)[0]*RR); SB=-math.pi/2*RR
wx=[.58,.76,.95,1.15,1.35,1.55,1.75,1.95,2.1,2.26]; wx2=[2.26,2.47]
def bay(xs,w=WELL[3]): m=[q for q in(.13,.22) if q<w-.01]; return [(x,SB) for x in xs]+[(xs[-1],zl(xs[-1],q)) for q in m]+[(x,zl(x,w)) for x in xs[::-1]]+[(xs[0],zl(xs[0],q)) for q in m[::-1]]
MWX,MWZ,MWR,MWC=14.31,.66,.43,.975; _w=math.asin((MWC-MWZ)/MWR); mw=[(x,zl(x,z)) for x,z in [(MWX+MWR*math.cos(t),MWZ+MWR*math.sin(t)) for t in np.linspace(math.pi-_w,2*math.pi+_w,20)]+[(MWX+q,MWC) for q in(.10,-.10)]] # the round hole that the outer wheel fills with its white disc when the gear is up, .05 wider than the tyre; the panel over the leg cuts its outer side off straight
TR=onskin(dense([(13.86,-1.195),(13.86,-1.49),(13.89,-1.535),(14.45,-1.535),(14.49,-1.49),(14.49,-1.145)],(.24,.12))) # the trough for the leg goes on through the side of the fairing, up to the ceiling of the opening under the wing and down to the hole for the wheel
XS=[0,.012,.04,.09,.16,.26,.38,.58,.76,.95,1.15,1.35,1.55,1.75,1.95,2.26,2.47,2.62,2.8,3.0,3.2,3.42,3.65,3.86,4.15,4.51,5.29,5.6,5.95,6.35,6.8,7.3,8.5,10,11.6,13.2,14.3,14.8,15.3,15.8,16.3,16.8,17.3,17.8,18.35,19.0,19.52,20,20.6,21.2,21.8,22.4,22.95,23.45,23.98,24.2,24.39]
FEW={5.29,7.3,10,13.2,16.3,18.35} # stations of the round tube above the fairing: it is straight, so few will do
CORNER={-57,-51} # two more rows where the fairing has its lower corner
TS=[-90,-82,-74,-67,-60,-57,-54,-51,-48,-42,-34,-25,-16,-8,0,10,20,30,40,50,60,70,80,90]
__import__('json').dump(dict(pane1=pane1,pane2=pane2,frame1=frame1,frame2=frame2,metal=metal,screws=screws,rim2=margin(pane2,.052),FR=FR,trough=TR,L1=door1,C1=door2,bay=bay(wx),bay2=bay(wx2,WELL[4]),mw=mw),open(H+'xml/e35l_lines.json','w'),default=float)
def skin(s,l):
    sg='L' if s>0 else 'R'; polys=[pane1,pane2,frame1,frame2,metal]+([door1,door2] if s>0 else [])+[bay(wx),bay(wx2,WELL[4]),mw,TR]; what=['screen','screen','frame','frame','metal']+(['L1','C1'] if s>0 else [])+['F1','F2','M','T']
    pts=[]
    for x in XS:
        for t in TS:
            if 5.29<x<18.35 and x not in FEW and t>math.degrees(float(G.edge(x)))+12: continue
            if (x<4.5 or x>19.6) and t in(-82,-67,-54,-42): continue
            if t in CORNER and not 5.9<x<17.5: continue
            if x>=.1: pts.append((x,rad(t)*RR))
        if x<.1: pts+=[(x,rad(t)*RR) for t in range(-90,91,15)]
    # rows of points along the edge of the fairing
    ex=[5.105,5.13,5.17,5.23,5.31,5.42,5.56,5.72,5.9,6.12,6.35,6.6,6.9,7.3]+[x for x in XS if 7.3<x<16.4]+[16.6,16.85,17.1,17.35,17.6,17.85,18.1]; rows=[]
    for q in(0,.36,1): r=[(x,float(G.edge(x)-G.SOFT(x)*q)*RR) for x in ex]; rows.append([p for p in r if p[1]>SB+.02])
    P0=np.array(pts); k=np.ones(len(P0),bool)
    for r in rows:
        for i in range(len(r)-1): k&=(segd(P0,np.array(r[i]),np.array(r[i+1]))>.055)|(np.abs(np.abs(P0[:,1])+SB)<1e-9)
    pts=[tuple(p) for p in P0[k]]+[p for r in rows for p in r]; pts+=[(x,SB) for x in wx+wx2]
    pts=[p for p in pts if not(any(inside(p,q) for q,w in zip(polys,what) if w in('screen','frame','metal','T')))]
    border=[(x,e) for x in sorted({p[0] for p in pts if abs(abs(p[1])+SB)<1e-9 and p[1]<0}) for e in(SB,)]
    DN={}; P,F,W=cut([p for p in pts if abs(abs(p[1])+SB)>1e-9],polys,.055,lines=[border,[(x,-SB) for x in sorted({p[0] for p in pts if abs(p[1]+SB)<1e-9})],[(0,rad(t)*RR) for t in range(-90,91,15)],[(24.39,rad(t)*RR) for t in TS],[(23.98,rad(t)*RR) for t in TS]]+[r for r in rows],warp=lambda x:float(np.interp(x,[0,.012,.04,.09,.16,.26,.38,.54,.76,5.8,7.4,17.8,30],[-1.9,-1.6,-1.3,-1,-.7,-.4,-.1,.25,.76,5.8,6.6,8.4,20.6])))
    X=G.body(P[:,0],P[:,1]/RR); N=G.bodyn(P[:,0],P[:,1]/RR); X=S(X,s); N=S(N,s); U=SH.uv('body'+sg,P[:,0],P[:,1]); pair={}
    for f,w in zip(F,W):
        w=what[w] if w>=0 else None; f=list(f); p,n,u=X[f],N[f],U[f]; cx=P[f][:,0].mean()
        if w is None: (tri('fuselageskin',p,n,u,tex=TA) if cx<23.98 else tri('tailcone',p,n,None,'pale'))
        elif w=='screen': tri('screen',p,n,None,'glass')
        elif w=='frame': tri('screenrubber',p,n,None,'rubber')
        elif w=='metal': tri('screenframe',p,n,fuv(P[f]),tex=TF)
        elif w in('L1','C1'): tri('door'+w,p,n,u,tex=TA); pair.setdefault(w,[]).append(f)
        elif w in('F1','F2'): DN.setdefault(w,[]).append(f); tri('geardoor%s%s'%(w,sg),p,n,SH.uv('nd'+sg,P[f][:,0],P[f][:,1]-SB),tex=TA); q=p-n*.018; tri('geardoor%s%sin'%(w,sg),q,-n,None,'strut')
    if s>0: global SKIN; SKIN=np.array([X[list(f)] for f,w in zip(F,W) if w<0])
    def edge(fs): # the outline of a set of triangles
        c={}
        for f in fs:
            for a in range(3):
                e=(f[a],f[(a+1)%3])
                if e[::-1] in c: c.pop(e[::-1])
                else: c[e]=1
        return list(c)
    for w,deep,nm,m1,m2 in(('L1',.075,'doorL1in','lining','frame'),('C1',.05,'doorC1in','leg','frame')):
        if w not in pair: continue
        for f in pair[w]: tri(nm,X[f]-N[f]*deep,-N[f],None,m1)
        m=np.mean([X[f].mean(0) for f in pair[w]],0)
        for a,b in edge(pair[w]): q=[X[a],X[b],X[b]-N[b]*deep,X[a]-N[a]*deep]; e=np.cross(q[1]-q[0],N[a]); e=e if e@(q[0]-m)>0 else -e; tri(nm,q[:3],mat=m2,ref=e); tri(nm,[q[0],q[2],q[3]],mat=m2,ref=e)
    for w,fs in DN.items():
        m=np.mean([X[f].mean(0) for f in fs],0)
        for a,b in edge(fs): q=[X[a],X[b],X[b]-N[b]*.018,X[a]-N[a]*.018]; e=np.cross(q[1]-q[0],N[a]); e=e if e@(q[0]-m)>0 else -e; nm='geardoor%s%sin'%(w,sg); tri(nm,q[:3],mat='strut',ref=e); tri(nm,[q[0],q[2],q[3]],mat='strut',ref=e)
    r=[S(G.body(WELL[0]+.004,zl(WELL[0]+.004,z)/RR),s) for z in(.03,.13,.22,.295)]; quadmesh('geardoorF1%sin'%sg,[r,[p+np.array([0,.085,0]) for p in r]],'leg',ref=lambda p:np.array([-1,0,0])); quadmesh('geardoorF1%sin'%sg,[[p+np.array([.012,0,0]) for p in r],[p+np.array([.012,.085,0]) for p in r]],'leg',ref=lambda p:np.array([1,0,0])) # the closed front end of the long door
    for x in(.95,1.40,1.85): # ribs on its inside
        r=[]
        for z,h in((.05,.012),(.05,.05),(.26,.05),(.26,.012)): p,n=[G_(x,zl(x,z)/RR) for G_ in(G.body,G.bodyn)]; r.append([S(p-n*h+[d,0,0],s) for d in(-.018,.018)])
        quadmesh('geardoorF1%sin'%sg,r,'rib',ref=lambda p,c=np.mean(r,(0,1))-[0,.0,0]:p-c+np.array([0,.02,0])); r=np.array(r); [tri('geardoorF1%sin'%sg,[r[i][k] for i in q],mat='rib',ref=[d,0,0]) for k,d in((0,-1),(1,1)) for q in((0,1,2),(0,2,3))]
    # walls and ceiling of the wells. Nose: a box; main wheel: a round one
    low=lambda x:G.body(x,zl(x,WELL[3])/RR)[1]; up=lambda x:float(max(-.62,low(x)+.36)); at_=lambda x,z:float(G.body(x,zl(x,z)/RR)[1] if z else G.BOT(x))
    for xs,z in((wx,WELL[3]),(wx2,WELL[4])):
        quadmesh('nosebay',[[np.array([x,at_(x,z),z*s]),np.array([x,up(x),z*s])] for x in xs],'bay',ref=lambda p:np.array([0,0,-s])); quadmesh('nosebay',[[np.array([x,up(x),z*s]),np.array([x,up(x),0])] for x in(xs[0],1.0,1.4,xs[-1]) if xs[0]<=x<=xs[-1]] if len(xs)>2 else [[np.array([x,up(x),z*s]),np.array([x,up(x),0])] for x in xs],'bay',ref=lambda p:np.array([0,-1,0]))
    for x,d,zz in((WELL[0],1,(.30,.22,.13,0)),(WELL[1],-1,(.30,.22,.13)),(WELL[2],-1,(.13,0))): quadmesh('nosebay',[[np.array([x,at_(x,q),q*s]),np.array([x,up(x),q*s])] for q in zz],'bay',ref=lambda p:np.array([d,0,0]))
    r0=[S(G.body(a,b/RR),s) for a,b in mw]; r1=[np.array([p[0],-1.12,p[2]]) for p in r0]; c=np.array([MWX,0,MWZ*s]); quadmesh('mainbay',np.array([r0,r1]),'pit',ref=lambda p:(c-p)*[1,0,1],closed=True); fan('mainbay',r1,np.array([MWX,-1.12,MWZ*s]),'pit',np.array([0,-1,0]))
    r0=np.array([S(G.body(a,b/RR),s) for a,b in TR]); r1=r0.copy(); r1[:,2]=1.012*s; r1[:,1]=np.maximum(r1[:,1],-1.52); c=r0.mean(0); quadmesh('legbay',np.array([r0,r1]),'pit',ref=lambda p:(c-p)*[1,1,0],closed=True); fan('legbay',list(r1),r1.mean(0),'pit',np.array([0,0,s]))
both(skin)
# exhaust of the small engine in the tail: the bare cone runs on into it without a step
yc=float(G.MID(24.39)); aa=np.linspace(0,2*math.pi,16,endpoint=False); ring_=lambda x,r,dy=0:np.array([[x,yc+(x-24.39)*.05+r*math.sin(w),r*math.cos(w)] for w in aa]); away=lambda p:np.array([0,p[1]-yc,p[2]])
quadmesh('tailpipe',np.array([ring_(24.325,.100),ring_(24.70,.100),ring_(24.722,.097)]),'hot',ref=away,closed=True) # a straight pipe, burnt and dull, that comes out of the bare cone
quadmesh('tailpipe',np.array([ring_(24.722,.097),ring_(24.722,.088)]),'hot',ref=lambda p:np.array([1,0,0]),closed=True); quadmesh('tailpipe',np.array([ring_(24.722,.088),ring_(24.52,.084)]),'pit',ref=lambda p:-away(p),closed=True); fan('tailpipein',list(ring_(24.52,.0845)),np.array([24.52,yc+.006,0]),'pit',np.array([1,0,0]))
# the pod under the belly between the main wheels
px=[13.13,13.17,13.25,13.38,13.58,13.90,14.40,14.90,15.06,15.23]; pb=[-1.63,-1.70,-1.775,-1.84,-1.89,-1.92,-1.92,-1.885,-1.80,-1.60]; pw=[.06,.095,.13,.158,.173,.175,.175,.172,.166,.155]
def pod(x,j): # j -1 left edge .. 1 right edge: upright flat sides, a flat bottom, narrow round corners; blunt and round in front
    b,w=np.interp(x,px,pb),np.interp(x,px,pw); y=-float(G.DEEP(x))+.03; a=j*math.pi/2; n=6.; c,s=abs(math.cos(a)),math.sin(a); k=(c**n+abs(s)**n)**(-1/n); return np.array([x,y-(y-b)*k*c,w*k*s])
belly=lambda p,s:SH.uv('bodyL' if s>0 else 'bodyR',p[0],max(-math.pi/2+.003,math.atan2(p[1],abs(p[2])))*RR) # paint of the skin that is there
for J,s in(([-1,-.62,-.5,-.38,0],1),([0,.38,.5,.62,1],-1)):
    P=np.array([[pod(x,j)*np.array([1,1,-1]) for j in J] for x in px]); quadmesh('pod',P,U=[[belly(p,s) for p in r] for r in P],tex=TA,ref=lambda p:p-np.array([p[0],-1.62,0]),cr=40)
    quadmesh('podgap',[[pod(x,j)*np.array([1,1,-1])+np.array([0,-.002,-.003*np.sign(j)]) for j in J] for x in(14.885,14.905)],'slot',ref=lambda p:p-np.array([p[0],-1.62,0]),cr=40) # a gap near its rear end
# ================================================= wings, winglets, tailplane
KS=2.2 # points on a wing are laid out by the root of their share of the depth: close together round the front edge. KS: how that counts against metres when triangles are made
SS=[0,.063,.123,.2,.274,.35,.45,.55,.66,.78,.89,1.]; SW=[0,.09,.18,.3,.5,.75,1.]; UW=[v*v for v in SW] # rows of points; the last row of the wing has those of the winglet
ZE,ZT=9.5,9.8; ZR=[1.10,1.13,1.165,1.21,1.27,1.33]; ZW=[1.02,G.ROOT,3.81,6.5,ZE,ZT] # the polished edge ends at ZE; from there the front is the glass with the lamps, to a little into the winglet (ZG)
ZG=10.12; tipx,tipy=[lambda z,k=k:float(np.interp(z,[t[0] for t in G.TIP],[t[k] for t in G.TIP])) for k in(2,1)]
LEG=[(13.86,1.02),(14.49,1.02),(14.49,1.46),(14.50,2.24),(13.80,2.24),(13.83,1.46)] # opening under the wing for the leg: x, z. It goes on through the side of the fairing (TR)
legx=lambda z,k:float(np.interp(z,[1.07,1.46,2.24],[14.49,14.49,14.50] if k else [13.86,13.83,13.80]))
LZ,LS=1.40,.195; LAMP=[(LS+w,z) for w,z in((.030,G.ROOT),(.033,1.42),(.027,1.465),(.012,1.495),(-.012,1.495),(-.027,1.465),(-.033,1.42),(-.030,G.ROOT),(-.024,1.31),(-.013,1.245),(-.002,1.19),(.013,1.245),(.024,1.31))] # landing light under the front edge at the root: a drop with its point towards the body; the start of the metal runs into it
ZS=1.44 # by here the metal edge is all metal
def wall(x,y): # how far out the skin of the fairing is there: on the triangles themselves, or on the curve where a hole is
    a,b,c=SKIN[:,0],SKIN[:,1],SKIN[:,2]; d=(b[:,0]-a[:,0])*(c[:,1]-a[:,1])-(b[:,1]-a[:,1])*(c[:,0]-a[:,0]); ok=abs(d)>1e-9; e=np.where(ok,d,1); u=((x-a[:,0])*(c[:,1]-a[:,1])-(y-a[:,1])*(c[:,0]-a[:,0]))/e; v=((b[:,0]-a[:,0])*(y-a[:,1])-(b[:,1]-a[:,1])*(x-a[:,0]))/e; h=ok&(u>=-1e-6)&(v>=-1e-6)&(u+v<=1+1e-6)
    return float((a[h,2]+u[h]*(b[h,2]-a[h,2])+v[h]*(c[h,2]-a[h,2])).max()) if h.any() else float(G.body(x,float(G.angle(x,y=y)[0]))[2])
def moor(X,z): # the innermost row of the wing lies on the skin of the fairing, what is further in goes under it: no slivers where two nearly equal walls cut each other
    X=np.array(X,float); z=np.broadcast_to(z,X.shape[:-1])
    for i in np.ndindex(z.shape):
        if z[i]<1.1001: X[i][2]=wall(X[i][0],X[i][1])+z[i]-1.10
    return X
def wings(s,l):
    for side in(1,-1):
        g=lambda a,z:G.wing(np.asarray(a,float)**2,z,side); sband=lambda z:math.sqrt(float(G.W_('band',z)/(G.W_('tx',z)-G.W_('lx',z)))); pic='w%s%s'%(l,'t' if side>0 else 'b')
        def nrm(a,z): n=G.normal(g,a,z,h=1e-3,la=(0,1)); return np.where(np.where(np.asarray(a)<.05,-n[...,0]+.8*n[...,2]<0,n[...,1]*side+.8*n[...,2]<0)[...,None],-n,n) # close to the body the skin stands steep and looks outward
        def soft(X,z,n): # the short piece at the root goes over into the skin of the body without a line in the light
            x=X[:,0]; w=np.clip((1.335-z)/.17,0,1)*np.clip(1.3-(x-G.W_('lx',z)+G.FORE*G.glove(z))/1.6,0,1); w=np.maximum(w*w*(3-2*w),np.clip((1.165-z)/.035,0,1)); xx=np.clip(x,10.6,15.4); b=G.bodyn(xx,G.angle(xx,y=np.minimum(X[:,1],-.62))); q=n*(1-w)[:,None]+b*w[:,None]; return q/np.linalg.norm(q,axis=1,keepdims=True)
        roof=lambda a,z:min(.14,.72*float(G.wing(a*a,z,1)[1]-G.wing(a*a,z,-1)[1])) # the ceiling over the leg stays inside the wing
        NARROW=1.95 if side>0 else 0 # above, the metal is less deep next to the root
        def sof(x,z): a,b=float(g(0,z)[0]),float(g(1,z)[0]); return math.sqrt(max(0,(x-a)/(b-a)))
        lp=[(a*KS,z) for a,z in LAMP]; polys=[]; what=[]; sb=lambda z:sband(z)*(.77 if z<NARROW else 1); bandl=[(sb(z)*KS,z) for z in(G.ROOT,ZS)+((NARROW-1e-4,NARROW) if NARROW else ())+(3.81,6.5,ZE)]
        start=[(a*KS,G.ROOT) for a in SS if a<sb(G.ROOT)-.02]+[bandl[0]]
        lines=[bandl,[(a*KS,ZE) for a in sorted(SS+[.3]) if a<sband(ZE)-.02]+[bandl[-1]],[(.3*KS,ZE),(.3*KS,ZT)]]
        if side<0: # the lens is cut out of the front edge; the line where the metal starts stops at it
            r=max(p[0] for p in lp if p[1]==G.ROOT); q=min(p[0] for p in lp if p[1]==G.ROOT); lines+=[[p for p in start if p[0]<q-.02]+[(q,G.ROOT)],[(r,G.ROOT)]+[p for p in start if p[0]>r+.02]]; polys.append([(sof(x,z)*KS,z) for x,z in dense(LEG,(.33,.31))]); what.append('leg'); polys.append(lp); what.append('lamp')
        else: lines.append(start)
        pts=[(a*KS,z) for z in ZW for a in(SW if z==ZT else SS)]+[(a*KS,z) for z in ZR for a in SS[:7]]+([(a*KS,1.95) for a in SS[1:5]]+[(a*KS,2.55) for a in SS[1:]] if side<0 else [(a*KS,NARROW) for a in SS if a<sb(1.9)-.02])+[(a*KS,ZS) for a in SS if a<sb(ZS)-.02]
        P,F,W=cut(pts,polys,.02,lines=lines+[[(a*KS,ZW[0]) for a in SS],[(a*KS,ZT) for a in SW]]+[[(e*KS,z) for z in(sorted(ZW+ZR+[ZS,1.95,2.55]) if e==0 else ZW)] for e in(0,1)]+[[(a*KS,z) for a in SS[:7]] for z in ZR if side>0 or z<1.18]); a,z=P[:,0]/KS,P[:,1]; X=moor(g(a,z),z); N=S(soft(X,z,nrm(a,z)),s); X=S(X,s); U=SH.uv(pic,X[:,0],-np.abs(X[:,2]))
        for f,w in zip(F,W):
            f=list(f); w=what[w] if w>=0 else None; c=P[f].mean(0); a0=c[0]/KS
            if w=='leg': tri('legbay',X[f]+np.array([[0,roof(a[i],z[i]),0] for i in f]),mat='pit',ref=[0,-1,0]); continue
            if w=='lamp': tri('lamplens',X[f],N[f],None,'lampglass'); continue
            if c[1]>ZE and a0<.3: tri('tiplens',X[f],N[f],None,'slot'); continue
            if G.ROOT<c[1]<ZE and a0<sb(c[1]): tri('wingedge',X[f],N[f],mu(N[f],np.interp(P[f][:,1],[G.ROOT,ZS,ZE],[0,.3,1]),True),tex=TM); continue
            tri('wings',X[f],N[f],U[f],tex=TB)
        if side<0:
            r=S([moor(g(a_/KS,b),b) for a_,b in polys[0]],s); up=r+np.array([[0,roof(a_/KS,b),0] for a_,b in polys[0]]); m=r.mean(0); quadmesh('legbay',np.array([r,up]),'pit',ref=lambda p:(m-p)*[1,0,1],closed=True)
            c=S(g(LS,LZ),s); n=S(nrm(LS,LZ),s); d,e,f_=frame(c,c+n); [fan('lamplens',[c+n*h+q*(math.cos(t)*e+math.sin(t)*f_) for t in np.linspace(0,2*math.pi,8,endpoint=False)],c+n*(h+.001),mt,n) for q,h,mt in((.047,.004,'strut'),(.040,.006,'frame'))]
    # ---- winglet: rings round the section, from the end of the wing upwards
    uw=UW; uu=uw[::-1][:-1]+uw; n=len(uw)-1; R_=[]
    for z,y,lx,tx,h,a in G.TIP:
        a=rad(a); up=np.array([0,math.cos(a),-math.sin(a)]); q=[]
        for i,u in enumerate(uu): sd=1 if i<n else -1; hh=(h if sd>0 else h*(.05/.061)); q.append(np.array([lx+(tx-lx)*u,y,z])+up*(sd*hh*float(G.foil(u))+sd*.0006*u))
        R_.append(q)
    R_[0]=[G.wing(u,ZT,1) for u in uu[:n]]+[G.wing(u,ZT,-1) for u in uu[n:]]; P=S(np.array(R_),s); mid=P.mean(1); dist=[0]
    for a,b in zip(G.TIP[:-1],G.TIP[1:]): dist.append(dist[-1]+math.hypot(b[0]-a[0],b[1]-a[1]))
    # behind the glass before the winglet it is dark; in it sit two white housings that follow the front edge: a white lamp in the inner one, another and the red or green one side by side in the outer one (read off two photos)
    Z_=[t[0] for t in G.TIP]
    def nose(z,r): # the front edge at z: r rows of points above or below its foremost line
        up_=[1 if q>=0 else -1 for q in(-2,-1,0,1,2)]
        if z<=ZT: e=np.array([G.wing(uw[abs(q)],z,k) for q,k in zip((-2,-1,0,1,2),up_)])
        else: i=min(np.searchsorted(Z_,z)-1,len(R_)-2); f=(z-Z_[i])/(Z_[i+1]-Z_[i]); e=(np.array(R_[i])*(1-f)+np.array(R_[i+1])*f)[n-2:n+3][::-1]
        q=e-(e[2]+[.045,0,-.012]); q/=np.linalg.norm(q,axis=1)[:,None]; at_=lambda A:np.array([np.interp(r,(-2,-1,0,1,2),A[:,j]) for j in range(3)]); return at_(e),at_(q)
    for z0,z1,ls in((9.55,9.65,((9.60,'lens'),)),(9.84,10.0,((9.878,'lens'),(9.953,'navleft' if s>0 else 'navright')))):
        quadmesh('tiplamps',[[S(np.add(*[v*k for v,k in zip(nose(z,r),(1,.005))]),s) for z in(z0,z1)] for r in(-2,-1,0,1,2)],'white',ref=lambda p,c=S(nose((z0+z1)/2,0)[0]+[.06,0,0],s):p-c)
        for z,mt in ls: e,q=nose(z,0); fan('tiplamps',[S(np.add(*[v*k for v,k in zip(nose(z+.026*math.cos(t),1.25*math.sin(t)),(1,.008))]),s) for t in np.linspace(0,2*math.pi,8,endpoint=False)],S(e+q*.020,s),mt,S(q,s))
    from numpy.linalg import norm
    G_up=lambda i:S(np.array([0,math.cos(rad(G.TIP[i][5])),-math.sin(rad(G.TIP[i][5]))]),s)
    def rn(i,j): # direction from the neighbours
        i0,i1=max(i-1,0),min(i+1,len(P)-1); j0,j1=max(j-1,0),min(j+1,P.shape[1]-1); a=P[i1,j]-P[i0,j]; b=P[i,j1]-P[i,j0]
        if j==n: b=P[i,j+1]-P[i,j-1]
        k=np.cross(a,b); o=P[i,j]-mid[i]; k=k if k@(G_up(i)*(1 if j<n else -1) if 0<j<2*n and j!=n else o)>0 else -k; return k/max(1e-12,norm(k))
    NN_=np.array([[rn(i,j) for j in range(P.shape[1])] for i in range(len(P))])
    for i in range(len(P)-1):
        for j in range(P.shape[1]-1):
            top=j<n; pic='wl%s%s'%(l,'i' if top else 'o'); c=[(i,j),(i+1,j),(i+1,j+1),(i,j+1)]
            for t in((0,1,2),(0,2,3)): q=[c[v] for v in t]; tri(*(('tiplens',[P[v] for v in q],[NN_[v] for v in q],None,'slot') if n-3<=j<n+3 and G.TIP[i+1][0]<ZG else ('winglet',[P[v] for v in q],[NN_[v] for v in q],[SH.uv(pic,P[v][0],dist[v[0]]) for v in q],'white',TA)))
    fan('winglettip',list(P[-1]),P[-1].mean(0),'white',P[-1].mean(0)-P[-2].mean(0))
    # ---- arms of the flaps: they lie in the wing, only a narrow ridge shows below its skin, and end in an upright pointed plate behind the rear edge. Each at its own distance from the middle; B: how far it reaches behind that edge
    for z,B in((1.375,.17),(3.62,.17),(3.96,.17),(5.60,.14),(7.30,.05)):
        xt=float(G.W_('tx',z)); x0=float(np.interp(z,[1.17,3.79,7.42],[14.70,14.69,15.45]))-.10; low=lambda x:float(G.wing(min(1,(x-float(G.wing(0,z,-1)[0]))/float(G.wing(1,z,-1)[0]-G.wing(0,z,-1)[0])),z,-1)[1])
        r=[]
        for x,w,d in((x0,.006,-.006),(x0+.16,.034,.034),(xt-.22,.030,.045),(xt-.05,.012,.050)): y=low(x); r.append([np.array([x,y+.012,z-w]),np.array([x,y-d,z-w*.55]),np.array([x,y-d,z+w*.55]),np.array([x,y+.012,z+w])])
        r=S(np.array(r),s); quadmesh('flaparm',r,'strut',ref=lambda p:np.array([0,-.35,0])+(p-np.array([p[0],0,z*s]))*[0,0,9]); yt=low(xt)
        e=[(xt-.24,low(xt-.24)-.038),(xt-.03,yt-.056),(xt+B*.75,yt-.040),(xt+B,yt+.004),(xt+B*.55,yt+.046),(xt+.004,yt+.034)]
        for sd in(1,-1): q=S([[x,y,z+sd*.010] for x,y in e],s); c=q.mean(0); [tri('flaparm',[q[i],q[i+1],q[0]],mat='wing',ref=[0,0,sd*s]) for i in range(1,5)]
        q=S([[[x,y,z+sd*.010] for x,y in e[2:]] for sd in(1,-1)],s); quadmesh('flaparm',q,'wing',ref=lambda p,c=np.array([xt,yt,z*s]):(p-c)*[1,1,0])
    # ---- four thin wedges under the front edge of the outer wing, their points in front
    for z in(6.8,7.3,7.8,8.2):
        lx=float(G.W_('lx',z)); b=lambda x:float(G.wing(max(0,(x-lx)/float(G.W_('tx',z)-lx)),z,-1)[1]); q=[(lx-.075,b(lx)-.052),(lx+.03,b(lx+.03)+.006),(lx+.14,b(lx+.14)+.006),(lx+.055,b(lx+.055)-.058)]
        for sd in(1,-1): h=[S([x,y,z+sd*.007*(i>0)],s) for i,(x,y) in enumerate(q)]; tri('underfins',[h[0],h[1],h[2]],mat='white',ref=[0,0,sd*s]); tri('underfins',[h[0],h[2],h[3]],mat='white',ref=[0,0,sd*s])
        tri('underfins',S([[q[0][0],q[0][1],z],[q[3][0],q[3][1],z+.007],[q[3][0],q[3][1],z-.007]],s),mat='white',ref=[0,-1,0])
    for z in(8.35,8.80,9.25,9.62): x=float(G.W_('tx',z)); y=float(G.W_('ty',z)); wick(S([x-.02,y,z],s),S([x+.27,y-.012,z+.05],s))
    for i in range(10): # small upright vanes on top in front of the aileron
        z=8.28+.125*i; lx,tx=float(G.W_('lx',z)),float(G.W_('tx',z)); x=lx+(tx-lx)*.52; y0,y1=[float(G.wing((q-lx)/(tx-lx),z,1)[1]) for q in(x,x+.055)]; q=S([[x,y0-.004,z-.008],[x+.055,y1-.004,z+.008],[x+.05,y1+.036,z+.007]],s); tri('vanes',q,mat='white',ref=[0,0,1]); tri('vanes',q,mat='white',ref=[0,0,-1])
both(wings)
def tailplane(s,l): # the fixed part runs to the tip in front; the elevator behind it hangs down a little on a parked aircraft, so that its horn, the part outside that reaches forward, stands up in front
    ta=math.tan(rad(G.HAXIS[1])); xh=lambda z:np.minimum(24.727+.2516*np.asarray(z,float),G.HAXIS[0]); ux=lambda x,z:(x-G.H_('lx',z))/(G.H_('tx',z)-G.H_('lx',z)); Zi=[0,.12,1.7,G.HORN]; Zt=[G.HORN,3.52,3.66]; Zo=[G.HORN,3.45,3.60,3.70,3.755]
    front=lambda f,z,side:G.tail(np.asarray(f,float)**2*ux(xh(z),z),z,side); ftip=lambda f,z,side:G.tail(np.asarray(f,float)**2*np.maximum(0,ux(G.HLINE(z)-.014,z)),z,side)
    def back(f,z,side): f=np.asarray(f,float); u=ux(xh(z),z); p=np.array(G.tail(u+(1-u)*f,z,side)); p[...,1]-=(p[...,0]-xh(z))*ta; return p
    def horn(f,z,side): f=np.asarray(f,float); u=np.maximum(0,ux(G.HLINE(z),z)); p=np.array(G.tail(u+(1-u)*f,z,side)); p[...,1]-=(p[...,0]-G.HAXIS[0])*ta; return p
    E={}
    for side in(1,-1):
        pic='h%s%s'%(l,'t' if side>0 else 'b')
        for nm,f,Z,K in(('front',front,Zi,[0,.10,.21,.33,.45,.72,1]),('back',back,Zi,[0,.4,1]),('tip',ftip,Zt,[0,.14,.32,.6,1]),('horn',horn,Zo,[0,.08,.3,.62,1])):
            P=np.array([[f(k,z,side) for k in K] for z in Z]); N=np.array([[(lambda n:n if n[1]*side>0 or(k==0 and nm in('front','tip')) and n[0]<0 else -n)(G.normal(lambda a,b:f(a,b,side),k,z,h=2e-3,la=(0,1),lb=(0,3.77))) for k in K] for z in Z])
            if nm in('front','tip'): N[:,0]=np.array([-.94,0,.34])
            E[nm,side]=P.copy(); P,N=S(P,s),S(N,s); U=np.array([[SH.uv(pic,p[0],-abs(p[2])) for p in r] for r in P])
            if nm=='front': e=4; quadmesh('hstab',P[:,e:],N=N[:,e:],U=U[:,e:],tex=TB); quadmesh('hstab',P[:2,:e+1],N=N[:2,:e+1],U=U[:2,:e+1],tex=TB); quadmesh('hstabedge',P[1:,:e+1],N=N[1:,:e+1],U=np.array([[mu(n_,(abs(p[2])-.12)/3.2) for p,n_ in zip(a,b)] for a,b in zip(P[1:,:e+1],N[1:,:e+1])]),tex=TM)
            else: quadmesh('hstab',P,N=N,U=U,tex=TB)
    W=lambda n,pick,ref,mt='white':quadmesh('hstabend',S([pick(E[n,1]),pick(E[n,-1])],s),mt,ref=lambda p:np.array(ref)*[1,1,s])
    W('horn',lambda p:p[-1],[0,0,1.]); W('horn',lambda p:p[:,0],[-1.,0,.4]); W('horn',lambda p:p[0],[0,0,-1.]); W('tip',lambda p:p[:,-1],[1.,0,0],'step'); W('tip',lambda p:p[-1],[0,0,1.]); W('front',lambda p:p[-1],[0,0,1.],'step')
    for z,k in((1.27,1),(2.85,.7),(3.20,.7)): # covers of the hinges
        x=float(xh(z)); y=lambda q:float(np.interp(q,[x-.2,x,x+.2],[G.tail(ux(v,z),z,1)[1] for v in(x-.2,x,x+.2)]))-max(0,q-x)*ta; q=S([[x-.03,y(x-.03)-.004,z-.026*k],[x-.03,y(x-.03)-.004,z+.026*k],[x+.15*k,y(x+.15*k)-.004,z],[x+.05*k,y(x+.05*k)+.060*k,z]],s); c=q.mean(0); [tri('tabs',q[[a,b,3]],mat='white',ref=(q[a]+q[b])/2-c) for a,b in((0,1),(1,2),(2,0))]
    for z in(2.05,2.62,3.1,3.55): p=np.array((back if z<G.HORN else horn)(1.,z,1)); wick(S(p+[-.02,-.002,0],s),S(p+[.24,-.03,.03],s))
both(tailplane)
# ================================================= fin, rudder, the body on top of the fin
YF=[.54,1.02,1.16,1.32,1.48,1.60,1.70,1.785,1.86,1.905,1.95,2.01,2.10,2.4,3.3,3.42,3.47,3.72,3.80,3.84,G.CAPY]
def fin(s,l):
    W1=[0,.012,.05,.15,.42,.72]; W2=[0,.11,.23,.36,.53,.75,1] # along the long low front part, then from the front of the fin itself to the rear edge: the lines of the net follow the edge of the light
    rear=lambda y:float(G.FTE(y)) if y<3.45 else G.CAPX
    def at(j,w,y): # place on the left side; j 0 the low front part, 1 the fin
        y=np.asarray(y,float); le=G.FLE(y); sl=np.maximum(G.FLINE(y),le); te=np.array([rear(v) for v in np.atleast_1d(y)]).reshape(y.shape) if y.ndim else rear(float(y)); w=np.asarray(w,float); x=le+(sl-le)*w if j==0 else sl+(te-sl)*w*w; return np.stack([x+0*y,y+0*x,G.finhalf(x+1e-7,y)],-1)
    def nor(j,w,y): h=.02; f=lambda a,b:at(j,a,b); lo,hi=(None,None); n=G.normal(f,max(w,.004) if j==0 else w,y,h=1e-3,la=(0,1)); n=n if n[2]>0 or(j==1 and w<.02) else -n; n=n if n[0]<0 or w>.02 or j==0 else -n; return n
    A=[]; NA=[]; brk=[]
    for y in YF:
        le=float(G.FLE(y)); sl=max(float(G.FLINE(y)),le); r=[]; m=[]
        for j,w in [(0,w) for w in W1]+[(1,w) for w in W2]:
            low=sl-le>=.005; p=at(j,w,y); n=nor(j if low else 1,w if low or j else 0,y)
            if j==0 and w==0: p[2]=0
            if low and(j==0 or w<.6): # where the low front part goes over into the fin the light changes slowly: the slope over a hand's breadth, not of the one point; the sharp front edge itself is a small round one
                H_=G.finhalf; x=float(at(j,max(w,.15) if j==0 else w,y)[0]); x0,x1=max(x-.2,le+.03),max(x+.2,le+.1); hx=float(H_(x1,y)-H_(x0,y))/(x1-x0); hy=float(H_(x,y)-H_(x,y-.06))/.06; q=np.array([-hx,-hy,1]); q/=np.linalg.norm(q); e=math.exp(-(p[0]-le)/.03); q=q*(1-e)+np.array([-.8,.6,.02])*e; q/=np.linalg.norm(q); f=1 if j==0 else min(1,(.6-w)/.25); n=n*(1-f)+q*f; n/=np.linalg.norm(n)
            r.append(p); m.append(n)
        A.append(r); NA.append(m)
    A=np.array(A); NA=np.array(NA); A[A[:,:,0]>=np.array([rear(y) for y in YF])[:,None]-1e-6,2]=np.maximum(A[A[:,:,0]>=np.array([rear(y) for y in YF])[:,None]-1e-6,2],.008)
    P,N=S(A,s),S(NA,s); U=[[SH.uv('fin'+l,p[0],p[1]) for p in r] for r in P]; quadmesh('fin',P,N=N,U=U,tex=TA)
    if s>0: # rear edge, flat top, and the cap's own rear end above the tailplane
        i=YF.index(3.47); r=A[[0,YF.index(3.3),i-1],-1]; quadmesh('finend',np.array([r,r*MIR]),'white',ref=lambda p:np.array([1,0,0])); r=A[-1]; quadmesh('finend',np.array([r,r*MIR]),'white',ref=lambda p:np.array([0,1,0])); r=A[i:,-1]; quadmesh('finend',np.array([r,r*MIR]),'white',ref=lambda p:np.array([1,0,0]))
    B=G.BUL; YM=B['mid']
    def hump(x,t): t=np.radians(t); c,q=np.cos(t),np.sin(t); n=2.6; k=(np.abs(c)**n+np.abs(q)**n)**(-1/n); return np.stack([x+0*t,YM(x)+(B['top'](x)-YM(x))*q*k,B['half'](x)*c*k],-1)
    def under(x,t): t=np.radians(t); c,q=np.cos(t),np.sin(t); n=7.; k=(np.abs(c)**n+np.abs(q)**n)**(-1/n); return np.stack([x+0*t,YM(x)-(YM(x)-B['bot'](x))*q*k,B['low'](x)*c*k],-1)
    for f,X,J,sg in((hump,[23.93,23.97,24.2,24.8,25.6,26.24,26.36,26.43,26.46],[0,28,45,62,90],1),(under,[23.55,23.85,23.92,23.98,24.08,24.5,25.44,25.48,25.51,25.58,25.7,25.85,26.2,26.43,26.46],[0,36,45,54,90],-1)):
        P=np.array([[f(x,t) for t in J] for x in X]); N=np.array([[(lambda v,o:v if v@o>0 else -v)(G.normal(f,min(max(x,X[0]+.004),26.455),t,h=2e-3,lb=(0,90)),np.array([0,(p[1]-float(YM(x)))+sg*1e-6,p[2]+1e-6])) for t,p in zip(J,r)] for x,r in zip(X,P)]); P,N=S(P,s),S(N,s); quadmesh('bullet',P,N=N,U=[[SH.uv('fin'+l,p[0],p[1]) for p in r] for r in P],tex=TA)
    r=[] # the dark gap between what stands still and what moves with the tailplane
    for x,y in((24.02,3.335),(24.15,3.355),(24.35,3.385),(24.6,3.41),(24.85,3.42),(25.1,3.41),(25.3,3.375),(25.44,3.32)): v=np.linspace(0,89,90); q=under(np.full(90,x),v)[:,1]; r.append([S(under(x,np.array(float(np.interp(-(y+d),-q,v))))+np.array([0,0,.004]),s) for d in(.011,-.011)])
    quadmesh('slots',r,'dark',ref=lambda p:np.array([0,0,s*1.]))
    for y in(3.845,3.77,3.665,3.59): patch('slots',S([[x_,y_,float(G.finhalf(x_,y_))] for x_,y_ in((23.615,y-.010),(23.665,y-.010),(23.665,y+.010),(23.615,y+.010))],s),'dark',[0,0,s]) # four dark gaps above each other in front of the tailplane
    if s>0: # its flat end with the white light
        e=[hump(26.46,np.array(float(t))) for t in(90,62,45,28,0)]+[under(26.46,np.array(float(t))) for t in(36,45,54,90)]; e=np.array(e+[p*MIR for p in e[-2:0:-1]]); c=np.array([26.46,3.935,0]); b=c+(e-c)*[1,.72,.72]
        quadmesh('finend',np.array([e,b]),'steel',ref=lambda p:np.array([1,0,0]),closed=True); fan('finend',list(b+[.004,0,0]),c+[.008,0,0],'lens',np.array([1,0,0]))
    # aerial: a thin white blade that sticks out on each side
    x0,y0=23.25,2.77; z0=float(G.finhalf(23.43,y0))-.01; f=[(x0,z0),(x0+.09,z0+.16),(x0+.13,z0+.21),(x0+.32,z0+.21),(x0+.36,z0+.17),(x0+.36,z0)]
    for sd in(1,-1): q=S([[x,y0+sd*.006,z] for x,z in f],s); [tri('aerials',[q[0],q[i],q[i+1]],mat='white',ref=[0,sd,0]) for i in range(1,5)]
    quadmesh('aerials',S([[[x,y0+sd*.006,z] for x,z in f] for sd in(1,-1)],s),'white',ref=lambda p,c=S(np.array([x0+.2,y0,z0+.08]),s):(p-c)*[1,0,1])
both(fin)
# ================================================= engines, what holds them
NA=40 # corners round the engine cover and its polished mouth
def engine(s,l):
    x,t,b,i,o=[np.array(v) for v in zip(*G.NAC)]; from scipy.interpolate import PchipInterpolator as PC
    f=[PC(x,v) for v in(t,b,i,o)]; X=[17.045,17.17,17.29,17.55,18.22,18.85,20.02,20.71,21.23]
    def nac(q,a): T_,B_,I_,O_=(g(np.clip(q,17,21.23)) for g in f); c,d=np.cos(a),np.sin(a); n=2.12; k=(np.abs(c)**n+np.abs(d)**n)**(-1/n); return np.stack([q+0*a,(T_+B_)/2+(T_-B_)/2*d*k,(I_+O_)/2+(O_-I_)/2*c*k],-1)
    cy,cz=G.NC; aa=np.linspace(-math.pi/2,1.5*math.pi,NA,endpoint=False); ring=lambda q,r,w:np.stack([q+.022*np.sin(w),cy+r*np.sin(w),cz+r*np.cos(w)],-1) # the mouth leans a little
    # the mouth: one smooth curve from the throat round the front to the cover, for every direction w
    def lips(w): return np.stack([ring(17.22,.463,w),ring(17.10,.462,w),ring(17.0,.474,w),ring(16.955,.492,w),ring(16.94,.511,w),ring(16.95,.531,w),.5*ring(16.985,.553,w)+.5*(nac(17.0,w)*[0,1,1]+[16.985,0,0]),nac(17.1,w),nac(17.27,w),nac(17.4,w)])
    kn=np.r_[0,np.cumsum(np.linalg.norm(np.diff(lips(aa),axis=0),axis=2).mean(1))]
    def lip(q,w): q,w=np.broadcast_arrays(np.asarray(q,float),np.asarray(w,float)); F=PC(kn,lips(w.ravel())); o=np.empty((w.size,3)); [o.__setitem__(slice(j,j+1),F(v)[j]) for j,v in enumerate(q.ravel())]; return o.reshape(q.shape+(3,))
    Q=[kn[0],kn[1]*.4+kn[2]*.6,kn[3],kn[4],kn[5],kn[6],kn[6]+(kn[7]-kn[6])*.5]; P=np.array([lip(np.full(len(aa),q),aa) for q in Q]); N=np.array([G.normal(lip,np.full(len(aa),q),aa,h=2e-3,la=(0,kn[-1])) for q in Q])
    if N[2,:,0].mean()>0: N=-N
    rim=(P[-1],N[-1]) # the seam: the cover starts from the same corners
    P,N=S(P,s),S(N,s); quadmesh('intake'+l,P,N=N,U=mu(N,np.abs((aa+math.pi/2)/math.pi-1)[None].repeat(len(Q),0)),tex=TM,closed=True)
    duct=np.array([ring(17.22,.463,aa),ring(17.36,.4945,aa),ring(18.26,.4975,aa)]); inward=lambda p,c=S(np.array([17.1,cy,cz]),s):(c-p)*[0,1,1] # deep enough for the fan, whose hub stands .84 behind the front edge
    quadmesh('duct'+l,S(duct,s),'ring',ref=inward,closed=True); fan('disc'+l,list(S(ring(18.25,.499,aa)[::2],s)),S(np.array([18.25,cy,cz]),s),'pit',np.array([-1,0,0]))
    # the cover, in an outer and an inner half with their own places in the picture
    for out in(1,-1):
        a=aa[np.arange(NA//2+1)] if out>0 else math.pi-aa[np.arange(NA//2+1)]
        def nn(q,a):
            n=G.normal(nac,np.full(len(a),min(max(q,17.02),21.2)),a,h=1e-3); p=nac(q,a); c=np.array([q,(p[:,1].max()+p[:,1].min())/2,2.105]); sg=np.sign(((p-c)*n).sum(1)); return n*np.where(sg==0,1,sg)[:,None]
        U=lambda q,m:np.array([SH.uv('nac%s%s'%(l,'o' if out>0 else 'i'),q,w*.72) for w in np.linspace(-math.pi/2,math.pi/2,m)])
        j_=np.arange(NA//2+1) if out>0 else (NA-np.arange(NA//2+1))%NA; P_=np.array([S(rim[0][j_],s)]+[S(nac(q,a),s) for q in X[1:]]); N_=np.array([S(rim[1][j_],s)]+[S(nn(q,a),s) for q in X[1:]]); U_=np.array([U(q,NA//2+1) for q in X]); quadmesh('nacelle'+l,P_,N=N_,U=U_,tex=TA)
    # the rear: a thin edge, the dark pipe, and the cone inside
    ae=np.linspace(0,2*math.pi,NA,endpoint=False); e=nac(21.23,ae); m=e.mean(0); inn=lambda q,k,dy=0:np.array([np.array([q,0,0])+(m+(p-m)*k)*[0,1,1] for p in e]); inw=lambda p,c=S(m,s):(c-p)*[0,1,1]
    quadmesh('nozzle'+l,S(np.array([e,inn(21.235,.965)]),s),'steel',ref=lambda p:np.array([1,0,0]),closed=True); quadmesh('nozzle'+l,S(np.array([inn(21.235,.965),inn(20.78,.943)]),s),'dark',ref=inw,closed=True); fan('nozzle'+l,list(S(inn(20.78,.95),s)),S(np.array([20.78,m[1],m[2]]),s),'pit',np.array([1,0,0])) # not deeper: ahead of it is the hole of the reverser, and there one looks through
    c=np.array([20.5,m[1],m[2]]); lathe('nozzle'+l,S(c,s),[1,0,0],[(.26,.122),(.3,.11),(.42,.035),(.45,.003)],'hot',10)
    st=[(20.90,(.375 if i%4<2 else .235),2*math.pi*(i//4+(.12,.42,.60,.94)[i%4])/10) for i in range(40)]; q=np.array([[[x,m[1]+r_*.86*math.sin(w),m[2]+r_*.86*math.cos(w)] for x,r_,w in st],[[20.80,m[1]+.15*math.sin(w),m[2]+.15*math.cos(w)] for x,r_,w in st]]); quadmesh('nozzle'+l,S(q,s),'frame',ref=lambda p:np.array([1,0,0]),closed=True) # the star that mixes hot and cold air
    # pylon: a slim flat arm with a polished front edge, sharp at the rear
    ym=.555 # sharp in front, thickest a third back, and there much deeper at the engine than at the body: its underside slants and runs out where it meets the body
    def pyl(u,z,side):
        z=np.asarray(z,float); x1=np.interp(z,[.8,1.0,1.5,1.75],[21.14,21.09,20.9,20.75]); x0=np.interp(z,[.8,1.75],[17.40,17.5]); xx=x0+(x1-x0)*u; e=np.clip((x1-xx)/1.6,0,1)**.8; f=.045*np.sqrt(np.clip(1-(1-np.clip((xx-x0)/.07,0,1))**2,0,1)); g=np.clip((xx-x0)/1.1,0,1); g=g*g*(3-2*g); w=np.clip((1.16-z)/.16,0,1)**2*.05*g # w: a small hollow at the body
        h=(f+g*(.012 if side>0 else np.interp(z,[.95,1.15,1.4,1.6],[.02,.055,.16,.225]))+w)*e; return np.stack([xx,ym+side*(h+.0006),z],-1)
    uu=[0,.0028,.018,.10,.21,.32,.52,.74,.90,1]; Z=[.82,1.04,1.13,1.4,1.75]; e=1 # only a narrow strip in front is polished
    for side in(1,-1):
        P=np.array([[pyl(u,z,side) for u in uu] for z in Z]); P[-1,:,2]=np.interp(P[-1,:,0],[17,19.3,20.4,21.2],[1.52,1.53,1.6,1.72]); N=np.array([[(lambda v:v if v[1]*side>0 else -v)(G.normal(lambda a,b:pyl(a,b,side),min(max(u,.0006),.9995),z,h=4e-4,la=(1e-5,1))) for u in uu] for z in Z]); N[:,0]=np.array([-1.,0,0]); P,N=S(P,s),S(N,s); J=[0,1,2,3,4] if side<0 else [0,1,3,4]; P,N,Zm=P[J],N[J],np.linspace(.1,.9,len(J)); quadmesh('pylon',P[:,e:],N=N[:,e:],U=[[SH.uv('p%s%s'%(l,'t' if side>0 else 'b'),p[0],-abs(p[2])) for p in r] for r in P[:,e:]],tex=TB)
        quadmesh('pylonedge',P[[0,-1]][:,:e+1],N=N[[0,-1]][:,:e+1],U=mu(N[[0,-1]][:,:e+1],np.array([.1,.9])[:,None]),tex=TM)
    patch('slots',S([pyl((x-17.45)/3.6,z,-1)*[0,1,1]+[x,0,0] for x,z in((18.83,1.24),(18.97,1.24),(18.97,1.40),(18.83,1.40))],s),'slot',[0,-1,0],.012) # an opening on its underside
    # openings under the cover, with sharp edges
    def flat(x0,x1,w0,w1): q=[nac(np.array([x_]),np.array([rad(w)]))[0] for x_,w in((x0,w0),(x1,w0),(x1,w1),(x0,w1))]; n=np.cross(q[1]-q[0],q[3]-q[0]); n=n if n[1]<0 else -n; patch('slots',S(q,s),'slot',S(n,s))
    for a in((17.45,17.51,-87.3,-81.8),(17.45,17.51,-98.2,-92.7),(18.22,18.25,-82,-73),(18.22,18.25,-107,-98),(18.57,18.66,-94,-86)): flat(*a)
    y=float(nac(np.array([18.4]),np.array([-math.pi/2]))[0,1]); [tri('slots',S([[18.34,y+.01,2.105+sd*.016],[18.46,y+.01,2.105+sd*.010],[18.435,y-.10,2.105+sd*.004]],s),mat='dark',ref=[0,0,sd*s]) for sd in(1,-1)]; tri('slots',S([[18.34,y+.01,2.121],[18.34,y+.01,2.089],[18.435,y-.10,2.105]],s),mat='dark',ref=[-1,0,0]) # a dark wedge that lets drops fall off
    # strakes under the tail: a plate on each side, its upper edge along the body, canted outward
    r=[]
    for f_ in(0,.1,.35,.7,1.):
        xt=21.17+(24.26-21.17)*f_; xl=21.42+(24.11-21.42)*f_; yl=-.79+.63*f_; p=G.body(min(xt,24.38),rad(-52)); q_=G.body(min(xl,24.38),rad(-52)); a=np.array([xt,p[1]+(.03 if f_ else 0),p[2]-(.03 if f_ else 0)]); r.append((a,np.array([xl,yl,q_[2]+.13*min(1,abs(yl-q_[1])/.35)])))
    r=np.array(r); w=np.array([0,.4,.9])/np.linalg.norm([.4,.9])*.011
    for sd,nm in((1,'o'),(-1,'i')): q=S(r+w*sd,s); quadmesh('strake',q,U=[[SH.uv('st%s%s'%(l,nm),p[0],(0 if j else .45)) for j,p in enumerate(v)] for v in q],tex=TA,ref=lambda p:S(np.array([0,.3,1.])*sd,s))
    a,b=S(r+w,s),S(r-w,s); quadmesh('strakeedge',np.array([a[:,1],b[:,1]]),'white',ref=lambda p:np.array([0,-1,0])); quadmesh('strakeedge',np.array([a[-1],b[-1]]),'white',ref=lambda p:np.array([1,0,0])); quadmesh('strakeedge',np.array([a[0],b[0]]),'white',ref=lambda p:np.array([-1,-.6,0]))
both(engine)
# ================================================= the door with its stairs: drawn as it stands open, put back into the closed place
HG=(-.745,.868); OPEN=145 # hinge: height, distance from the middle; degrees
def shut(x,o,u): a=rad(OPEN); c,s=math.cos(a),math.sin(a); return np.array([x,HG[0]+u*c+o*s,HG[1]+o*c-u*s]) # o outward, u upward of the hinge, door open
def obox(n,x0,x1,o0,o1,u0,u1,mat): # a block given with the door open
    c=[[shut(x,o,u) for x in(x0,x1)] for o,u in((o0,u0),(o1,u0),(o1,u1),(o0,u1))]; m=sum(sum(q) for q in c)/8
    quadmesh(n,np.array(c+[c[0]]),mat,ref=lambda p:p-m-np.array([(p-m)[0],0,0])); 
    for k,d in((0,-1),(1,1)): q=[r[k] for r in c]; tri(n,q[:3],mat=mat,ref=[d,0,0]); tri(n,[q[0],q[2],q[3]],mat=mat,ref=[d,0,0])
def bar(n,x,a,b,w,t,mat): # a slanting flat bar between two places (o,u), w wide in x, t thick
    a,b=np.array(a),np.array(b); d=(b-a)/np.linalg.norm(b-a); e=np.array([-d[1],d[0]])*t/2; c=[[shut(q,*p) for q in(x-w/2,x+w/2)] for p in(a-e,b-e,b+e,a+e)]; m=sum(sum(q) for q in c)/8
    quadmesh(n,np.array(c+[c[0]]),mat,ref=lambda p:p-m-np.array([(p-m)[0],0,0]))
    for k,s in((0,-1),(1,1)): q=[r[k] for r in c]; tri(n,q[:3],mat=mat,ref=[s,0,0]); tri(n,[q[0],q[2],q[3]],mat=mat,ref=[s,0,0])
for i in range(5): o,u=.13+.235*i,-.20-.222*i; obox('doorL1steps',4.62,5.18,o,o+.25,u-.028,u,'step'); quadmesh('doorL1steps',[[shut(x,o+.254,u-.030),shut(x,o+.254,u+.003)] for x in(4.62,5.18)],'steel',ref=lambda p,o=o,u=u:shut(4.9,o+1,u)-shut(4.9,o,u)); quadmesh('doorL1steps',[[shut(x,o+.254,u+.003),shut(x,o+.225,u+.003)] for x in(4.62,5.18)],'steel',ref=lambda p,o=o,u=u:shut(4.9,o,u+1)-shut(4.9,o,u))
for x in(4.605,5.195): bar('doorL1steps',x,(.08,-.12),(1.22,-1.18),.022,.085,'leg'); bar('doorL1steps',x,(.42,-.46),(.42,-.80),.02,.05,'leg'); bar('doorL1steps',x,(.86,-.86),(.93,-1.12),.02,.05,'leg')
for x in(4.575,5.225): # handrails
    f=lambda o,u,x=x:shut(x,o,u); rod('doorL1rail',f(.27,.58),f(1.02,-.24),.016,'steel',6); rod('doorL1rail',f(.27,.58),f(.27,-.28),.014,'steel',5); rod('doorL1rail',f(1.02,-.24),f(1.02,-.98),.014,'steel',5)
# baggage door: a handle inside. The hold: an edge along the floor, frames and a net across it
box('doorC1in',G.body(19.085,rad(-35))-np.array([0,.03,.09]),[.12,0,0],[0,.03,0],[0,0,.02],'frame')
z0=min(float(G.body(q,ang(q,-.917)[0]/RR)[2]) for q in(18.6,19.57)); box('hold',(19.085,-.905,z0-.055),[.49,0,0],[0,.012,0],[0,0,.035],'steel')
for x in(18.71,19.04,19.37): patch('hold',[[x,-.88,.30],[x+.022,-.88,.30],[x+.022,.05,.30],[x,.05,.30]],'leg',[0,0,1])
for y in(-.72,-.48,-.24,-.02): patch('hold',[[18.60,y,.302],[19.57,y,.302],[19.57,y+.018,.302],[18.60,y+.018,.302]],'leg',[0,0,1])
# ================================================= wheels and legs
def wheel(n,c,r,rim,w,out,k,face,back=None): # out: 1 when its outer side looks to the left. face, back: pictures of its two sides; without one it is a plain dark round, seen only through the gap between two wheels
    c=np.array(c,float); ax=np.array([0,0,1.]); q=[(-w*.43,rim),(-w*.5,rim+(r-rim)*.52),(-w*.35,r),(w*.35,r),(w*.5,rim+(r-rim)*.52),(w*.43,rim)]; q=q if back else q[1:] if out>0 else q[:-1]; lathe(n,c,ax,q,'tyre',k)
    d,e,g=frame(c,c+ax); a=[math.cos(v)*e+math.sin(v)*g for v in np.linspace(0,2*math.pi,k,endpoint=False)]
    for sd,pic in((out,face),(-out,back)):
        if pic is None: fan(n,[c+ax*sd*w*.495+v*(rim+(r-rim)*.52) for v in a],c+ax*sd*w*.38,'dark',ax*sd); continue
        q=[(w*.43,1),(w*.35 if pic==TWO else w*.22,.93)]; m=w*(.40 if pic==TWO else .30); uv=lambda p:[.5+.48*(p-c)[0]/rim,.5+.48*(p-c)[1]/rim] # one sees it as in the picture: x runs back
        R=[[c+ax*h*sd+v*rim*f for v in a] for h,f in q]
        for i in range(k): j=(i+1)%k; [tri('%s_%s'%(n,pic[4:-4]),t,U=[uv(p) for p in t],tex=pic,ref=ax*sd) for t in([R[0][i],R[0][j],R[1][j]],[R[0][i],R[1][j],R[1][i]],[R[1][i],R[1][j],c+ax*sd*m])]
def maingear(s,l):
    x,y,r,tz=G.MAING; m=lambda p:S(np.array(p,float),s); leg='gear'+l
    for z,o in((tz+.219,1),(tz-.219,-1)): wheel('wheel'+l,m((x,y,z)),r,.222,.226,o*s,24,TWO if o>0 else TWI)
    rod(leg,m((14.31,-1.02,tz)),m((14.31,-1.80,tz)),.118,'pale',12)
    for q in(-1.32,-1.50,-1.68): lathe(leg,m((14.31,q,tz)),[0,1,0],[(-.014,.112),(0,.129),(.014,.112)],'frame',10) # bands that hold the hoses
    rod(leg,m((14.31,-1.80,tz)),m((14.31,-1.90,tz)),.118,'pale',12,.085); rod(leg,m((14.20,-1.22,tz-.09)),m((14.19,-1.86,tz-.07)),.013,'dark',5); rod(leg,m((14.23,-1.22,tz+.12)),m((14.21,-1.86,tz+.10)),.013,'dark',5)
    a=np.array([.35,-.24,0]); a/=np.linalg.norm(a); u=np.array([-a[1],a[0],0]); box(leg,m((14.45,-2.03,tz)),a*.25,u*.062,[0,0,.055]) # the arm to the axle
    rod(leg,m((x,y,tz-.13)),m((x,y,tz+.13)),.048,'steel',6,None,False); rod(leg,m((x,y,tz-.085)),m((x,y,tz+.085)),.105,'strut',10,None,False) # axle and its block
    for z in(tz-.092,tz+.092): rod(leg,m((x,y,z-.012)),m((x,y,z+.012)),.165,'frame',10) # brakes
    box(leg,m((14.47,-1.97,tz+.055)),[.055,0,0],[0,.05,0],[0,0,.035],'strut'); rod(leg,m((14.55,-2.06,tz)),m((14.46,-1.64,tz)),.036,'steel',8); rod(leg,m((14.46,-1.64,tz)),m((14.38,-1.22,tz)),.060,'strut',10)
    # the shield: one folded plate in front of the outer wheel only, turned outward; above it a grey plate that leans back to the leg
    a,b,c,d,e,f,g_=[np.array(p) for p in((14.24,-1.95,2.42),(14.06,-1.955,2.15),(13.93,-2.235,2.17),(14.03,-2.300,2.35),(14.18,-2.20,2.43),(13.71,-2.08,2.19),(13.92,-1.90,2.16))]
    for q,mt in(((a,b,c,d,e),'white'),((b,c,f,g_),'white'),((a,b,np.array([14.17,-1.75,2.15]),np.array([14.20,-1.75,2.34])),'pale')): v=np.cross(q[1]-q[0],q[2]-q[0]); v*=.013/np.linalg.norm(v); loose(leg,[m(p) for p in q],m(v),mt,4)
    rod(leg,m((14.24,-1.86,tz+.06)),m((14.12,-2.05,2.21)),.02,'strut',5)
    # brace to the middle: two beams side by side, a dark joint half way, a bright pivot low on the leg; a thin rod from there to the door
    A,M,B=np.array([14.17,-1.95,1.98]),np.array([14.17,-1.528,1.54]),np.array([14.17,-1.12,1.275]); dx=np.array([.055,0,0]); br=leg+'brace'
    for o in(1,-1): # upright flanges with a groove between them
        for a_,b_,h_ in((A,M,.040),(M,B,.050)): v=(b_-a_)/2; w=np.array([0,-v[2],v[1]]); box(br,m((a_+b_)/2+dx*o*.8),S(v,s),S(w/np.linalg.norm(w)*h_,s),[.013,0,0],'leg')
    rod(br,m(M-dx*1.2),m(M+dx*1.2),.066,'leg',8); [fan(br,[m(M+dx*o*1.22+[0,.036*math.cos(t),.036*math.sin(t)]) for t in np.linspace(0,2*math.pi,8,endpoint=False)],m(M+dx*o*1.23),'dark',[o,0,0]) for o in(1,-1)]; rod(br,m(A-dx*1.7),m(A+dx*1.7),.052,'steel',8); rod(leg,m(A),m((14.13,-1.56,2.31)),.011,'steel',5)
    # door under the wing: the skin of the wing itself, hinged at its outer edge
    zz=lambda i,k:2.24-(2.24-(1.50*(1-k)+1.385*k))*(1-i/4); uof=lambda q,z:(q-float(G.wing(0,z,-1)[0]))/float(G.wing(1,z,-1)[0]-G.wing(0,z,-1)[0]); K=(0,1/3,2/3,1); P=np.array([[(lambda z:G.wing(uof(legx(z,0)*(1-k)+legx(z,1)*k,z),z,-1))(zz(i,k)) for k in K] for i in range(5)]) # its inner end is cut off at a slant: hanging down, the front corner is the higher one
    o=np.array([0,-.004,0]); i=np.array([0,.034,0]); nm='geardoor%s1'%l; quadmesh(nm,S(P+o,s),U=np.array([[SH.uv('w%sb'%l,p[0],-p[2]) for p in r] for r in P]),tex=TB,ref=lambda p:np.array([0,-1,0]))
    ed=[(0,j) for j in range(4)]+[(k,3) for k in range(1,5)]+[(4,j) for j in(2,1,0)]+[(k,0) for k in(3,2,1)]; c=P.mean((0,1)); quadmesh(nm+'in',S(P+i,s),'strut',ref=lambda p:np.array([0,1,0]))
    for (a,b),(d,e) in zip(ed,ed[1:]+ed[:1]): A_,B_=P[a,b],P[d,e]; v=np.cross(B_-A_,[0,1,0]); v=v if v@((A_+B_)/2-c)>0 else -v; tri(nm+'in',S([A_+o,B_+o,B_+i],s),mat='strut',ref=S(v,s)); tri(nm+'in',S([A_+o,B_+i,A_+i],s),mat='strut',ref=S(v,s))
    q=[]
    for f in(0,.35,.7,1): # from the inner end of the door over the hollow to the lower edge of the trough
        r_=[]
        for k in K: A_=P[0,int(round(k*3))]; x_=legx(1.07,0)*(1-k)+legx(1.07,1)*k; t=float(ang(x_,-1.538)[0])/RR; B_=G.body(x_,t)+G.bodyn(x_,t)*.003; M_=np.array([(A_[0]+B_[0])/2,A_[1]*.80+B_[1]*.20,A_[2]*.20+B_[2]*.80]); r_.append(A_*(1-f)**2+M_*2*f*(1-f)+B_*f*f)
        q.append(r_)
    q=np.array(q); quadmesh('geardoor%s2'%l,S(q+o,s),U=np.array([[SH.uv('w%sb'%l,p[0],-p[2]) for p in r] for r in q]),tex=TB,ref=lambda p:np.array([0,-1,.4*s]))
    return [tuple(P[4,0]),tuple(P[4,3])]
HINGE={}
def mg(s,l): HINGE[l]=maingear(s,l)
both(mg)
x,y,r=G.NOSEG
for z,o in((.137,1),(-.137,-1)): wheel('wheelF',(x,y,z),r,.146,.17,o,20,TWN)
rod('gearF',(2.33,-.82,0),(2.272,-1.40,0),.056,'leg',10); rod('gearF',(2.272,-1.40,0),(2.255,-1.50,0),.082,'leg',12); rod('gearF',(2.255,-1.50,0),(2.215,-1.79,0),.074,'leg',12,.058); rod('gearF',(2.215,-1.79,0),(2.205,-1.90,0),.036,'steel',8); box('gearF',(2.205,-1.925,0),[.05,0,0],[0,.062,0],[0,0,.052],'strut'); rod('gearF',(x,y,-.09),(x,y,.09),.035,'steel',6,None,False)
# the cylinder that steers lies across the leg, .68 above the ground
for q,mt in((1,'leg'),(-1,'strut')): rod('gearF',(2.225,-1.545,0),(2.225,-1.545,q*.36),.037,mt,8,caps=False)
for q in(1,-1): lathe('gearF',(2.225,-1.545,q*.36),[0,0,q],[(-.01,.036),(-.008,.046),(.018,.046),(.026,.004)],'leg',8)
for z in(-.045,.045): loose('gearF',[(2.285,-1.60,z),(2.40,-1.76,z),(2.43,-1.75,z),(2.31,-1.56,z)],(0,0,.02),'leg',4); loose('gearF',[(2.40,-1.76,z),(2.25,-1.92,z),(2.25,-1.87,z),(2.41,-1.71,z)],(0,0,.02),'leg',4)
for z in(.075,-.075): rod('gearF',(2.29,-1.36,z),(2.44,-1.02,z),.024,'strut',6)
for y_,z,r_ in((-1.40,-.20,.097),(-1.415,.20,.072),(-1.245,.175,.070)): # a large lamp on the right, two smaller ones above each other on the left
    lathe('gearF',(2.17,y_,z),[1,0,0],[(-.008,r_),(.035,r_),(.09,.004)],'steel',12); w=[(math.cos(t),math.sin(t)) for t in np.linspace(0,2*math.pi,12,endpoint=False)]; [tri('gearlamp',[[2.161,y_+r_*a,z+r_*b],[2.161,y_+r_*c,z+r_*d],[2.155,y_,z]],U=[[.5+.48*b,.5+.48*a],[.5+.48*d,.5+.48*c],[.5,.5]],tex=TL,ref=[-1,0,0]) for (a,b),(c,d) in zip(w,w[1:]+w[:1])]; rod('gearF',(2.21,y_,z),(2.27,y_,z*.3),.017,'strut',4,None,False)
# ================================================= aerials, probes, drains
def blade(n,x0,x1,y0,x2,x3,y1,w,mat='white',z=0): # upright thin plate with a slant: foot from x0 to x1, top from x2 to x3
    r=[]
    for (a,b,y,k) in((x0,x1,y0,1),(x2,x3,y1,.55)): c=b-a; r.append([(a,y,z),(a+c*.3,y,z+w*k),(b,y,z),(a+c*.3,y,z-w*k)])
    r=np.array(r); m=r.mean((0,1)); quadmesh(n,r,mat,ref=lambda p:np.array([(p-m)[0]*.05,0,p[2]-z if abs(p[2]-z)>1e-4 else 0])+np.array([.001*(p-m)[0],0,0]),closed=True); tri(n,[r[1][0],r[1][1],r[1][2]],mat=mat,ref=np.array([0,y1-y0,0])); tri(n,[r[1][0],r[1][2],r[1][3]],mat=mat,ref=np.array([0,y1-y0,0]))
top=lambda x:float(G.TOP(x)); bot=lambda x:float(G.body(x,-math.pi/2)[1])
for x in(9.22,14.93): blade('aerials',x,x+.18,top(x)-.01,x+.13,x+.21,1.385,.016); box('aerials',(x+.245,1.392,0),[.125,0,0],[0,.009,0],[0,0,.011],'white')
def dome(x0,x1,y,w,h,mat='white',n='aerials',sg=1,F=(0,.14,.5,.86,1),k_=5):
    r=[]
    for f in F: k=math.sqrt(max(0,1-(2*f-1)**2))**.8; r.append([(x0+(x1-x0)*f,y+sg*(h*k*math.sin(a)-.012),w*k*math.cos(a)) for a in np.linspace(0,math.pi,k_)])
    r=np.array(r); c=np.array([(x0+x1)/2,y-sg*.05,0]); quadmesh(n,r,mat,ref=lambda p:p-c)
dome(12.24,12.60,1.14,.10,.045); dome(13.26,13.62,1.14,.10,.045); dome(4.62,4.82,1.14,.07,.03)
for x in(10.44,11.12): dome(x-.055,x+.055,1.14,.05,.05)
dome(10.72,10.86,1.14,.068,.054,'red','beacontop',1,(0,.08,.28,.72,.92,1),6); dome(8.72,8.90,bot(8.8),.055,.085,'red','beaconlow',-1,(0,.08,.28,.72,.92,1),6)
blade('aerials',16.47,16.68,1.13,16.63,16.78,1.40,.018); blade('aerials',16.0,16.10,1.13,16.06,16.12,1.235,.01); blade('aerials',5.91,5.97,1.13,5.94,5.97,1.20,.008)
dome(17.0,17.6,1.14,.27,.045,F=(0,.05,.2,.5,.8,.95,1),k_=6) # flat round dish in front of the fin
blade('aerials',4.88,4.98,-1.10,4.975,5.05,-1.375,.014,'white',-.19); box('aerials',(5.09,-1.380,-.19),[.12,0,0],[0,.009,0],[0,0,.012],'white')
[blade('aerials',2.53,2.60,-1.04,2.56,2.60,-1.165,.01,'white',z) for z in(.43,-.43)]; blade('aerials',5.08,5.15,-1.13,5.12,5.16,-1.215,.01); blade('aerials',14.76,14.86,-1.89,14.81,14.87,-1.975,.012); blade('aerials',20.84,20.95,float(G.BOT(20.9))+.03,20.88,20.95,-1.03,.012)
for s in(1,-1): # air data tubes on the nose and the vanes, on bright round plates
    for x,h,k in((1.74,-.06,1),(2.86,.0,2),(2.86,-.24,2),(3.13,-.592,2))+(((1.86,.10,1),) if s<0 else ()):
        t=float(ang(x,h)[0])/RR; p=S(G.body(x,t),s); n=S(G.bodyn(x,t),s); d,e,g=frame(p,p+n); ux_=np.array([1.,0,0])-n*n[0]; ux_/=np.linalg.norm(ux_); uy_=np.cross(ux_,n); uy_*=np.sign(uy_[1]); w=[(math.cos(a),math.sin(a)) for a in np.linspace(0,2*math.pi,14 if k==2 else 8,endpoint=False)]; [tri('probediscs' if k==2 else 'probes',[p+n*.004+q_*(a*ux_+b*uy_),p+n*.004+q_*(c*ux_+d_*uy_),p+n*.006],U=[[.5+.48*a,.5+.48*b],[.5+.48*c,.5+.48*d_],[.5,.5]] if k==2 else None,tex=TD,mat='steel',ref=n) for q_ in(.088 if k==2 and x<3 else .062 if k==2 else .036,) for (a,b),(c,d_) in zip(w,w[1:]+w[:1])]
        if k==1: q=p+n*.075; rod('probes',p,q,.013,'dark' if x<2 else 'steel',3,.01,False); rod('probes',q+np.array([.05,0,0]),q-np.array([.12,.012,0]),.011,'steel',4,None,2)
        elif x<3: rod('probes',p+n*.004,p+n*.022,.028,'dark',6,.024); [tri('probes',[p+n*.020-ux_*.01,p+n*.018+ux_*.085,p+n*.060+ux_*.095],mat='dark',ref=uy_*q_) for q_ in(1,-1)] # a black boss with a small vane
        else: rod('probes',p+n*.004,p+n*.018,.026,'dark',6,.022)
    for x,a in((.66,48),(.92,-26)): t=rad(a); p=S(G.body(x,t),s); n=S(G.bodyn(x,t),s); q=S(G.body(x+.075,t),s); rod('probes',p+n*.012,q+n*.022,.012,'dark',4,.009,2) # two pairs of short dark ones close behind the cap
# rain strip over the entrance; the slot that gives the small engine its air, right side, with an edge sharper than the picture has
r=[]
for x in(4.53,4.91,5.29):
    c=[]
    for a in(0,.010): t=float(ang(x,1.050+a)[0])/RR; c+=[(G.body(x,t),G.bodyn(x,t))]
    (p,n),(q,m)=c; r.append([p-n*.004,p+n*.012,q+m*.012,q-m*.004])
r=np.array(r); c=r.mean((0,1)); quadmesh('rainstrip',r,'white',ref=lambda p:np.array([0,.5,1.]) if p[1]>c[1] else np.array([0,-.8,1.]),cr=20)
for i,d in((0,-1),(2,1)): tri('rainstrip',r[i][[0,1,2]],mat='white',ref=[d,0,0]); tri('rainstrip',r[i][[0,2,3]],mat='white',ref=[d,0,0])
r=[]
for f in(0,.34,.67,1):
    c=[]
    for a,b in(((23.41,.717),(23.48,.394)),((23.49,.704),(23.55,.406))): x,h=a[0]+(b[0]-a[0])*f,a[1]+(b[1]-a[1])*f; t=float(ang(x,h)[0])/RR; c.append(S(G.body(x,t)+G.bodyn(x,t)*.0035,-1))
    r.append(c)
quadmesh('slots',r,'slot',ref=lambda p:np.array([0,.2,-1.]))
for s in(1,-1): # a flush opening low in the front of the fairing, and the dark gap in front of the leg
    quadmesh('slots',[[S(G.body(x,t)+G.bodyn(x,t)*.0045,s) for x in(11.30,11.54)] for t in[float(ang(11.42,-1.395)[0])/RR]+[rad(v) for v in(-54,-57,-60,-63.5,-66.5)]],'strut',ref=lambda p,s=s:np.array([0,-1.,.5*s])) # grille that lets out the air of the packs: from the wall round the corner far under the belly
    quadmesh('slots',[[S(G.body(x,rad(a))+G.bodyn(x,rad(a))*.0035,s) for a in(-61.5-w,-61.5+w)] for x,w in((5.985,2.1),(6.08,2.7))],'slot',ref=lambda p,s=s:np.array([0,-1.,.5*s]))
for s in(1,-1): # wipers, at rest beside the middle post: an arm from below the pane, and the blade
    f=lambda x,z,h:S((lambda t:G.body(x,t)+G.bodyn(x,t)*h)(float(G.angle(x,z=z)[0])),s); A_,B_,C_=(2.475,.13),(2.625,.245),(3.02,.125); g=lambda a,b,k,h:f(a[0]+(b[0]-a[0])*k,a[1]+(b[1]-a[1])*k,h)
    for a,b,w,ks in((A_,B_,.010,(0,1)),((2.585,.257),C_,.011,(0,.5,1))): d=np.array([-(b[1]-a[1]),b[0]-a[0]]); d*=w/np.linalg.norm(d); quadmesh('wipers',[[g((a[0]+q*d[0],a[1]+q*d[1]),(b[0]+q*d[0],b[1]+q*d[1]),k,h) for q,h in((-1,.012),(0,.034),(1,.012))] for k in ks],'reflector',ref=lambda p:np.array([-.6,.8,0]))
# ================================================= write
def dump():
    f=open(H+'xml/%s.ac'%T,'w'); f.write('AC3Db\n')
    for n,c in MATS: f.write('MATERIAL "%s" rgb %.3f %.3f %.3f  amb 1 1 1  emis 0 0 0  spec 0.2 0.2 0.2  shi 10  trans 0\n'%(n,*c))
    L=[o for o in OUT.values() if o.F]; f.write('OBJECT world\nkids %d\n'%len(L))
    for o in L:
        f.write('OBJECT poly\nname "%s"\n'%o.n+('texture "%s"\n'%o.tex if o.tex else '')+'crease %.1f\nnumvert %d\n'%(o.cr,len(o.V))); f.writelines('%.5f %.5f %.5f\n'%v for v in o.V); f.write('numsurf %d\n'%len(o.F))
        for m,r in o.F: f.write('SURF 0x10\nmat %d\nrefs 3\n'%m); f.writelines('%d %.6f %.6f\n'%q for q in r)
        f.write('kids 0\n')
    f.close(); V=np.concatenate([o.V for o in L]); print('objects',len(L),'triangles',sum(len(o.F) for o in L),'size',np.ptp(V,0).round(3)); np.savez_compressed(H+'xml/%s_n.npz'%T,p=np.array(PN),n=np.array(NN))
    for o in sorted(L,key=lambda o:-len(o.F))[:60]: print('  ',o.n,len(o.F),end='')
    print()
dump()
# ================================================= movements
an=[]
def pt(p): x,z=G.turn(p[0],p[2]); return x,p[1],z
def one(kind,names,prop,ent,cen,ax):
    c=pt(cen); a=pt(ax); an.append('<animation><type>%s</type>'%kind+''.join('<object-name>%s</object-name>'%n for n in names)+'<property>%s</property><interpolation>'%prop+''.join('<entry><ind>%g</ind><dep>%g</dep></entry>'%e for e in ent)+'</interpolation><center><x-m>%.4f</x-m><y-m>%.4f</y-m><z-m>%.4f</z-m></center><axis><x>%.5f</x><y>%.5f</y><z>%.5f</z></axis></animation>'%(*c,*a))
rot=lambda *a:one('rotate',*a); mov=lambda *a:one('translate',*a); P_=lambda i:'gear/gear[%d]/position-norm'%i; names=lambda q:[n for n in OUT if OUT[n].F and any(n.startswith(k) for k in(q if isinstance(q,tuple) else (q,)))]
rot(names('doorL1'),'door/L1',[(0,0),(1,OPEN)],(4.9,-HG[1],HG[0]),(1,0,0)) # folds down; the stairs are its inside
mov(names('doorC1'),'door/C1',[(0,0),(.12,.05),(1,.05)],(19.085,-1.1,-.4),(0,1,0)); mov(names('doorC1'),'door/C1',[(0,0),(.3,0),(1,.13)],(0,0,0),(0,0,1)); zc=float(G.body(19.085,ang(19.085,.10)[0]/RR)[2]); rot(names('doorC1'),'door/C1',[(0,0),(.12,0),(1,88)],(19.085,-zc+.05,.08),(1,0,0)) # a plug: a little in, then up round its upper edge, under the ceiling of the hold (outward it would hit the engine)
for s,l,i in((-1,'L',1),(1,'R',2)): # FlightGear's y is to the right
    X,Y,r,tz=G.MAING; leg=names(('gear'+l,'wheel'+l)); d=np.array([MWX-X,s*(MWZ-.04-(tz-(-.97-Y))),-1.25+.97]); k=float(np.linalg.norm(d)) # up: a quarter turn, and so far forward, inward and down that the outer wheel fills the round hole. Its disc stands 4 cm inside the belly, or the tyre would come through the skin beside the hole, which already curves upward
    mov(leg,P_(i),[(0,k),(.1,k),(.55,0),(1,0)],(0,0,0),tuple(d/k)); rot(leg,P_(i),[(0,-90*s),(.1,-90*s),(.9,0),(1,0)],(X,tz*s,-.97),(1,0,0))
    rot(names('gear%sbrace'%l),P_(i),[(0,128*s),(.1,128*s),(.9,0),(1,0)],(14.17,1.98*s,-1.95),(1,0,0))
    a,b=[np.array([p[0],s*p[2],p[1]]) for p in HINGE[l]]; ax=(b-a)/np.linalg.norm(b-a); mov(names('geardoor%s2'%l),P_(i),[(0,0),(.12,0),(.4,.71),(1,.71)],(0,0,0),(0,-s*.55/.711,.45/.711)); rot(names('geardoor%s1'%l),P_(i),[(0,0),(.12,0),(.5,103*s),(1,103*s)],tuple((a+b)/2),tuple(ax))
rot(names(('gearF','wheelF','gearlamp')),P_(0),[(0,85),(.15,85),(.9,0),(1,0)],(2.33,0,-.80),(0,1,0))
for s,l in((-1,'L'),(1,'R')):
    a,b=[np.array([x,WELL[3]*s,float(G.body(x,zl(x,WELL[3])/RR)[1])]) for x in WELL[:2]]; ax=(b-a)/np.linalg.norm(b-a); rot(['geardoorF1%s'%l,'geardoorF1%sin'%l],P_(0),[(0,0),(.2,83*s),(1,83*s)],tuple((a+b)/2),tuple(ax))
rot(['geardoorF2%s%s'%(l,k) for l in 'LR' for k in('','in')],P_(0),[(0,0),(.15,0),(.9,-85),(1,-85)],(2.33,0,-.80),(0,1,0)) # the plate that closes the slot behind them rides on the leg
open(H+'xml/%s.xml'%T,'w').write('<?xml version="1.0"?>\n<PropertyList>\n'+'\n'.join(an)+'\n</PropertyList>\n')
