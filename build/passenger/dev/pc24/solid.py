# solid.py: small builders of shapes for prep.py (skins from outlines, turned parts, tubes, boxes) and the writer of the .ac file. Not run by itself.
import math,numpy as np
from mathutils import Vector
from mathutils.geometry import delaunay_2d_cdt,tessellate_polygon
MATS=[('white',(.93,.94,.95)),('chrome',(.76,.77,.79)),('bay',(.20,.21,.22)),('glass',(.10,.12,.15)),('lens',(.84,.87,.90)),('tyre',(.115,.115,.12)),('steel',(.60,.62,.64)),('dark',(.150,.147,.142)),('leg',(.86,.87,.88)),('lining',(.80,.78,.74)),('step',(.20,.21,.23)),('hot',(.40,.39,.38)),('rim',(.70,.72,.74)),('red',(.72,.10,.10)),('seal',(.30,.31,.33)),('green',(.10,.55,.30)),('tread',(.55,.56,.57)),('galley',(.17,.14,.12)),('probe',(.175,.172,.167)),('well',(.56,.56,.55)),('pale',(.66,.66,.64))]; MI={n:i for i,(n,_) in enumerate(MATS)}
OUT={}
class Part:
    def __init__(s,n,cr): s.n,s.cr=n,cr; s.T=[] # triangles: three places, three directions or None, three places in the picture or None, colour
def part(n,cr=38): return OUT.setdefault(n,Part(n,cr))
def tri(g,P,N=None,U=None,m='white'):
    P=np.asarray(P,float); n=np.cross(P[1]-P[0],P[2]-P[0]); l=np.linalg.norm(n)
    if l<1e-9: return
    if N is not None:
        N=np.asarray(N,float)
        if n@N.sum(0)<0: P,N=P[::-1],N[::-1]; U=None if U is None else np.asarray(U)[::-1]
    g.T.append((P,N,None if U is None else np.asarray(U,float),m))
def flat(g,q,m,ref): # a flat piece with any number of corners, seen from the side of `ref`
    q=[np.array(x,float) for x in q]; ref=np.array(ref,float)
    for t in tessellate_polygon([[Vector(p) for p in q]]):
        a=[q[i] for i in t]; n=np.cross(a[1]-a[0],a[2]-a[0]); tri(g,a if n@ref>=0 else a[::-1],None,None,m)
def grid(g,P,N=None,U=None,m='white',ref=None,ring=False): # rows of places
    P=np.asarray(P,float); a,b=P.shape[:2]; N=None if N is None else np.asarray(N,float); U=None if U is None else np.asarray(U,float)
    for i in range(a-1):
        for j in range(b if ring else b-1):
            k=(j+1)%b; q=[(i,j),(i+1,j),(i+1,k),(i,k)]; d0=np.linalg.norm(P[q[0]]-P[q[2]]); d1=np.linalg.norm(P[q[1]]-P[q[3]])
            for t in ((0,1,2),(0,2,3)) if d0<=d1 else ((0,1,3),(1,2,3)):
                w=[q[x] for x in t]; p=np.array([P[x] for x in w])
                if ref is not None and N is None:
                    r=ref(p.mean(0)); n=np.cross(p[1]-p[0],p[2]-p[0]); 
                    if n@np.asarray(r,float)<0: w=w[::-1]
                tri(g,[P[x] for x in w],None if N is None else [N[x] for x in w],None if U is None else [U[x] for x in w],m)
def frame(d): d=np.asarray(d,float)/np.linalg.norm(d); e=np.cross(d,[0,0,1.] if abs(d[2])<.9 else [1.,0,0]); e/=np.linalg.norm(e); return d,e,np.cross(d,e)
def tube(g,a,b,r,m,n=10,r2=None,ends=(1,1),turn=0.): # round bar
    a,b=np.asarray(a,float),np.asarray(b,float); d,e,f=frame(b-a); w=[turn+2*math.pi*k/n for k in range(n)]; R=[[p+q*(e*math.cos(t)+f*math.sin(t)) for t in w] for p,q in((a,r),(b,r if r2 is None else r2))]; mid=(a+b)/2
    grid(g,R,m=m,ref=lambda c:(c-mid)-d*((c-mid)@d),ring=True)
    if ends[0]: flat(g,R[0],m,-d)
    if ends[1]: flat(g,R[1],m,d)
def bar(g,a,b,w,h,m,up=(0,1,0),w2=None,h2=None): # square bar: w across, h along `up`
    a,b=np.asarray(a,float),np.asarray(b,float); d=(b-a)/np.linalg.norm(b-a); e=np.cross(d,np.asarray(up,float)); e/=np.linalg.norm(e); f=np.cross(e,d); w2=w if w2 is None else w2; h2=h if h2 is None else h2; c=[(-1,-1),(1,-1),(1,1),(-1,1)]; R=[[p+e*x*i/2+f*y*j/2 for i,j in c] for p,x,y in((a,w,h),(b,w2,h2))]
    for k in range(4): flat(g,[R[0][k],R[0][(k+1)%4],R[1][(k+1)%4],R[1][k]],m,e*(c[k][0]+c[(k+1)%4][0])+f*(c[k][1]+c[(k+1)%4][1]))
    flat(g,R[0],m,-d); flat(g,R[1],m,d)
def box(g,lo,hi,m,skip=()):
    lo,hi=np.array(lo,float),np.array(hi,float)
    for a in range(3):
        b,c=(a+1)%3,(a+2)%3
        for s in(0,1):
            if (a,s) in skip: continue
            q=[]
            for u,v in((0,0),(1,0),(1,1),(0,1)): p=np.zeros(3); p[a]=(lo,hi)[s][a]; p[b]=(lo,hi)[u][b]; p[c]=(lo,hi)[v][c]; q.append(p)
            r=np.zeros(3); r[a]=2*s-1; flat(g,q,m,r)
def lathe(g,c,ax,prof,n,mats): # turned about a line through c: prof is [(along, how far out)], mats one colour for every step
    c=np.asarray(c,float); d,e,f=frame(ax); w=[2*math.pi*k/n for k in range(n)]; R=[[c+d*a+r*(e*math.cos(t)+f*math.sin(t)) for t in w] for a,r in prof]
    for i in range(len(prof)-1):
        (a0,r0),(a1,r1)=prof[i],prof[i+1]; o=np.array([r1-r0,-(a1-a0)]) # which way is out, for a profile that runs from left to right over the outside: (along, out)
        for k in range(n):
            j=(k+1)%n; t=(w[k]+w[k]+2*math.pi/n)/2; ref=-d*o[0]+(e*math.cos(t)+f*math.sin(t))*(-o[1]); q=[R[i][k],R[i][j],R[i+1][j],R[i+1][k]]
            for v in ((0,1,2),(0,2,3)):
                p=[q[x] for x in v]
                if min(np.linalg.norm(p[0]-p[1]),np.linalg.norm(p[1]-p[2]),np.linalg.norm(p[0]-p[2]))<1e-7: continue
                m=np.cross(p[1]-p[0],p[2]-p[0]); tri(g,p if m@ref>=0 else p[::-1],None,None,mats[i])
def cdt(P,E): # triangles between places in a plane that keep the given edges
    v,e,f,ov,oe,of=delaunay_2d_cdt([Vector((float(a),float(b))) for a,b in P],[(int(a),int(b)) for a,b in E],[],0,1e-6,True); return np.array([[q.x,q.y] for q in v]),np.array([list(t) for t in f])
def cylinder_wall(g,L,top,m): # walls that go up from an outline, seen from inside; `top` is the height of the ceiling
    L=[np.array(p,float) for p in L]; c=np.mean(L,0)
    for a,b in zip(L,L[1:]+L[:1]):
        r=c-(a+b)/2; r[1]=0; u,v=a.copy(),b.copy(); u[1]=v[1]=top; flat(g,[a,b,v,u],m,r)
    flat(g,[np.array([p[0],top,p[2]]) for p in L],m,(0,-1,0))
def dump(ac,npz,turn,name,tex='pc24.png'):
    f=open(ac,'w'); f.write('AC3Db\n'); PP=[];NN=[]
    for n,c in MATS: f.write('MATERIAL "%s" rgb %.3f %.3f %.3f  amb 1 1 1  emis 0 0 0  spec 0.2 0.2 0.2  shi 10  trans 0\n'%(n,*c))
    L=[]
    for o in OUT.values():
        for t in(1,0):
            T=[q for q in o.T if (q[2] is not None)==bool(t)]
            if T: L.append((o,t,T))
    f.write('OBJECT world\nkids %d\n'%len(L)); tot=0; lo=np.full(3,9e9); hi=-lo
    for o,t,T in L:
        at={}; V=[]; F=[]
        for P,N,U,m in T:
            Q=turn(P); w=[]
            if t: PP.append(Q); NN.append(turn(N,True))
            for k in range(3):
                q=tuple(np.round(Q[k],5)); i=at.setdefault(q,len(V)); 
                if i==len(V): V.append(q)
                w.append((i,*(U[k] if t else (0,0))))
            F.append((MI[m],w))
        tot+=len(F); a=np.array(V); lo=np.minimum(lo,a.min(0)); hi=np.maximum(hi,a.max(0)); two={'':0}
        f.write('OBJECT poly\nname "%s"\n'%o.n+('texture "%s"\n'%tex if t else '')+'crease %.1f\nnumvert %d\n'%(o.cr,len(V))); f.writelines('%.5f %.5f %.5f\n'%v for v in V); f.write('numsurf %d\n'%len(F))
        for m,w in F: f.write('SURF 0x10\nmat %d\nrefs 3\n'%m); f.writelines('%d %.6f %.6f\n'%q for q in w)
        f.write('kids 0\n')
    f.close(); PP=np.concatenate(PP); NN=np.concatenate(NN); fg=lambda a:np.stack([a[:,0],-a[:,2],a[:,1]],1); np.savez(npz,p=fg(PP),n=fg(NN)) # FlightGear's axes: x back, y right, z up
    print(name,'objects',len(L),'triangles',tot,'length width height',(hi-lo)[[0,2,1]].round(3)); return lo,hi
