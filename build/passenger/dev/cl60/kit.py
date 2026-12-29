# kit.py: small tools to build a model from numbers: objects with exact directions, lofts, round parts, tubes, a triangulation with given edges. Nothing to run; prep.py uses it.
# Axes of the .ac file: x back, y up, z left; metres.
import math,bpy,numpy as np
from mathutils import Vector
from mathutils.geometry import delaunay_2d_cdt
OUT={}; NP=[]; NN=[]
class Ob: # one object: points, faces (material, two-sided, corners with their place in the picture)
    def __init__(o,n,tex='',crease=30): o.n=n; o.tex=tex; o.cr=crease; o.V=[]; o.F=[]; o.at={}
    def v(o,p):
        k=tuple(round(float(x),5) for x in p)
        if k not in o.at: o.at[k]=len(o.V); o.V.append(k)
        return o.at[k]
    def tri(o,P,U=None,m='white',N=None,two=0):
        U=[(0,0)]*3 if U is None else U; i=[o.v(p) for p in P]
        if len(set(i))<3: return
        a=np.array([o.V[k] for k in i])
        if np.linalg.norm(np.cross(a[1]-a[0],a[2]-a[0]))<1e-8: return
        o.F.append((m,two,[(k,float(u[0]),float(u[1])) for k,u in zip(i,U)]))
        if N is not None: NP.extend(P); NN.extend(N)
    def quad(o,P,m='white',ref=None,U=None,two=0):
        P=[np.asarray(p,float) for p in P]; n=np.cross(P[1]-P[0],P[2]-P[0])+np.cross(P[2]-P[0],P[3]-P[0])
        if ref is not None and n@np.asarray(ref,float)<0: P=P[::-1]; U=U[::-1] if U else None
        o.tri([P[0],P[1],P[2]],U and [U[0],U[1],U[2]],m,None,two); o.tri([P[0],P[2],P[3]],U and [U[0],U[2],U[3]],m,None,two)
def ob(n,tex='',crease=30):
    if n not in OUT: OUT[n]=Ob(n,tex,crease)
    return OUT[n]
unit=lambda a:np.asarray(a,float)/np.maximum(1e-12,np.linalg.norm(a,axis=-1,keepdims=True))
def grid(o,G,uv,mat='white',inside=None,skip=None,close=False,breaks=(),mats=None,normals=True,flip=False):
    """a sheet through the rows of points G[i][j]. uv(p,n)-> place in the picture; mats(i,j)-> material of a cell; inside: a point, or one for each row, that lies inside; flip: the wall of a hollow, seen from inside; breaks: rows i with a crease"""
    G=np.asarray(G,float); ni,nj=G.shape[:2]
    def dif(A,ax):
        n=A.shape[ax]; r=np.zeros_like(A); T=np.moveaxis(A,ax,0); Q=np.moveaxis(r,ax,0); 
        if ax==1 and close: Q[1:-1]=T[2:]-T[:-2]; Q[0]=Q[-1]=T[1]-T[-2]
        elif n>2: # a parabola through three neighbours, also at the ends, by the length along the sheet
            s=np.maximum(np.linalg.norm(np.diff(T,axis=0),axis=-1).mean(-1),1e-6); h=np.r_[s]
            for k in range(1,n-1): a,b=h[k-1],h[k]; Q[k]=(T[k+1]-T[k])/b*a/(a+b)+(T[k]-T[k-1])/a*b/(a+b)
            a,b=h[0],h[1]; Q[0]=2*(T[1]-T[0])/a-Q[1]; a,b=h[-1],h[-2]; Q[-1]=2*(T[-1]-T[-2])/a-Q[-2]
        else: Q[0]=Q[1]=T[1]-T[0]
        return r
    parts=[0,*breaks,ni-1]
    for a,b in zip(parts[:-1],parts[1:]):
        g=G[a:b+1]; n=np.cross(dif(g,1),dif(g,0)); l=np.linalg.norm(n,axis=-1)
        for i,j in np.argwhere(l<1e-9): # a point where the sheet comes together: the direction of the neighbours
            for q in range(1,g.shape[0]):
                w=[k for k in(i-q,i+q) if 0<=k<g.shape[0] and l[k,j]>1e-9]
                if w: n[i,j]=n[w[0],j]; break
        n=unit(n); turn=False
        if inside is not None:
            c=np.asarray(inside,float); c=c[a:b+1,None] if c.ndim==2 else c[a:b+1] if c.ndim==3 else c; turn=((n*(g-c)).sum(-1)*np.linalg.norm(g-c,axis=-1)).sum()<0
        if turn!=flip: n=-n
        for i in range(b-a):
            for j in range(nj-1):
                if skip and skip(a+i,j): continue
                P=[g[i,j],g[i,j+1],g[i+1,j+1],g[i+1,j]]; Q=[n[i,j],n[i,j+1],n[i+1,j+1],n[i+1,j]]; m=mats(a+i,j) if mats else mat; t=o
                if isinstance(m,tuple): t,m=m
                U=[uv(p,q) for p,q in zip(P,Q)] if (t.tex and uv) else [(0,0)]*4
                if m in UVM and t.tex: U=[UVM[m](p,q) for p,q in zip(P,Q)]
                d=np.linalg.norm(P[0]-P[2])<=np.linalg.norm(P[1]-P[3])
                for k in((0,1,2),(0,2,3)) if d else ((0,1,3),(1,2,3)): 
                    T=[P[c] for c in k]; nf=np.cross(T[1]-T[0],T[2]-T[0])
                    if nf@sum(Q[c] for c in k)<0: k=k[::-1]; T=T[::-1]
                    t.tri(T,[U[c] for c in k],m,[Q[c] for c in k] if (normals and t.tex) else None)
UVM={} # materials whose place in the picture follows from the direction of the skin (polished metal)
def lathe(o,prof,at,n=32,uv=None,mat='white',mats=None,axis=(1,0,0),up=(0,1,0),sweep=(0,360),flip=False,normals=True,breaks=()):
    """a round part: prof = [(along, radius[, up shift])], round the axis through `at`"""
    ax=unit(axis); u=unit(np.asarray(up,float)-ax*(np.asarray(up,float)@ax)); w=np.cross(ax,u); A=np.radians(np.linspace(*sweep,n+1)); at=np.asarray(at,float)
    G=[[at+ax*p[0]+u*((p[2] if len(p)>2 else 0)+p[1]*math.cos(a))+w*p[1]*math.sin(a) for a in A] for p in prof]; grid(o,G,uv,mat,mats=mats,inside=[at+ax*p[0]+u*(p[2] if len(p)>2 else 0) for p in prof],close=sweep[1]-sweep[0]==360,flip=flip,normals=normals,breaks=breaks); return np.array(G)
def disc(o,at,r,axis,mat,n=16,uv=None,r0=0):
    ax=unit(axis); u=unit(np.cross(ax,[0,0,1.] if abs(ax[2])<.9 else [0,1.,0])); w=np.cross(ax,u); at=np.asarray(at,float); R=[at+r*(u*math.cos(a)+w*math.sin(a)) for a in np.linspace(0,2*math.pi,n+1)]
    for i in range(n):
        T=[at,R[i],R[i+1]]; T=T if np.cross(T[1]-T[0],T[2]-T[0])@ax>0 else [T[0],T[2],T[1]]; o.tri(T,[uv(p) for p in T] if uv else None,mat)
def tube(o,a,b,r,mat,n=8,r2=None,caps=True):
    a,b=np.asarray(a,float),np.asarray(b,float); d=unit(b-a); u=unit(np.cross(d,[0,0,1.] if abs(d[2])<.8 else [0,1.,0])); w=np.cross(d,u); r2=r if r2 is None else r2
    C=[(math.cos(t),math.sin(t)) for t in np.linspace(0,2*math.pi,n+1)]; A=[a+r*(u*c+w*s) for c,s in C]; B=[b+r2*(u*c+w*s) for c,s in C]
    for i in range(n): o.quad([A[i],A[i+1],B[i+1],B[i]],mat,(A[i]+A[i+1])/2-a)
    if caps:
        for i in range(1,n-1): o.tri([A[0],A[i+1],A[i]],None,mat); o.tri([B[0],B[i],B[i+1]],None,mat)
def box(o,c,sx,sy,sz,mat,R=None): # middle, half sizes
    R=np.eye(3) if R is None else np.asarray(R,float); c=np.asarray(c,float); X,Y,Z=R[0]*sx,R[1]*sy,R[2]*sz
    for a,b,d in((X,Y,Z),(Y,Z,X),(Z,X,Y)):
        for s in(1,-1): q=c+d*s; o.quad([q-a-b,q+a-b,q+a+b,q-a+b],mat,d*s)
def cdt(pts,loops,uvw): # pts: free points; loops: lists of points (closed when the first comes back). All in the flat picture `uvw`. Returns points and triangles
    V=[];at={}
    def vid(p):
        k=(round(float(p[0]),6),round(float(p[1]),6))
        if k not in at: at[k]=len(V); V.append(k)
        return at[k]
    E=[]
    for L in loops:
        i=[vid(p) for p in L]; E+=[(a,b) for a,b in zip(i,i[1:]) if a!=b]
    for p in pts: vid(p)
    W=[Vector(uvw(*p)) for p in V]; r=delaunay_2d_cdt(W,E,[],0,1e-7,True); vo,tri,src=r[0],r[2],r[3]
    back=[V[s[0]] if s else None for s in src]; assert all(b is not None for b in back),'edges cross: %s'%[tuple(vo[i]) for i,b in enumerate(back) if b is None][:5]
    return back,[tuple(t) for t in tri]
def inpoly(x,y,L):
    c=False; n=len(L)
    for i in range(n):
        (x0,y0),(x1,y1)=L[i],L[(i+1)%n]
        if (y0>y)!=(y1>y) and x<(x1-x0)*(y-y0)/(y1-y0)+x0: c=not c
    return c
