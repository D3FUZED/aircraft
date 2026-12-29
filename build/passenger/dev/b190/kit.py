# kit.py: tools for prep.py. Axes everywhere: those of the .ac file (x back, y up, z left), metres.
import sys,os,math,json,re,numpy as np
from collections import defaultdict
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.geometry import delaunay_2d_cdt
H=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))+'/'; sys.path.insert(0,H)
from acn import parse
A=lambda *v:np.array(v,float)
unit=lambda v:np.asarray(v,float)/max(1e-12,float(np.linalg.norm(v)))
MATS=[('white',(.93,.94,.95)),('chrome',(.74,.75,.77)),('bay',(.16,.17,.18)),('frame',(.17,.18,.19)),('glass',(.12,.15,.18)),('lens',(.82,.85,.88)),('tyre',(.12,.12,.13)),('steel',(.60,.62,.64)),('dark',(.10,.10,.11)),('leg',(.84,.85,.86)),('wall',(.80,.78,.74)),('floor',(.27,.28,.31)),('seat',(.20,.24,.33)),('end',(.62,.60,.56)),('day',(.74,.84,.93)),('hot',(.46,.39,.315)),('hotin',(.13,.11,.10)),('tread',(.24,.25,.27)),('red',(.62,.12,.10)),('green',(.10,.45,.28)),('rubber',(.115,.12,.13)),('grey',(.55,.57,.59)),('net',(.40,.41,.40)),('hold',(.70,.71,.70)),('grip',(.085,.09,.095)),('stain',(.42,.30,.19)),('bronze',(.50,.41,.30)),('black',(.035,.035,.04)),('gloom',(.125,.125,.13)),('rose',(.83,.66,.62))]
MI={n:i for i,(n,_) in enumerate(MATS)}
class Obj:
    def __init__(s,n,cr=38,tex=''): s.n,s.cr,s.tex=n,cr,tex; s.V=[]; s.F=[]; s.at={}
OUT={}; NP=[]; NN=[]; TURN=[1.,0.,0.] # cosine, sine and lift of the parked attitude, set by prep.py
def turn(p): c,s,h=TURN; return A(p[0]*c-p[1]*s,p[0]*s+p[1]*c+h,p[2])
def spin(v): c,s,_=TURN; return A(v[0]*c-v[1]*s,v[0]*s+v[1]*c,v[2])
def ob(n,cr=38,tex=''): return OUT.setdefault(n,Obj(n,cr,tex))
def vid(o,p):
    q=turn(p); k=tuple(np.round(q,5))
    if k not in o.at: o.at[k]=len(o.V); o.V.append(tuple(float(x) for x in q))
    return o.at[k]
def face(o,P,U=None,m='white',N=None,two=0): # any flat polygon, corners counterclockwise from outside
    if U is None and o.tex: o=ob(o.n+'plain',o.cr) # a piece without a place in the picture gets its plain colour, in an object of its own that moves along
    U=[(0,0)]*len(P) if U is None else U
    for i in range(1,len(P)-1):
        t=(0,i,i+1); a=np.cross(np.subtract(P[t[1]],P[t[0]]),np.subtract(P[t[2]],P[t[0]]))
        if a@a<1e-13: continue
        o.F.append((0x20 if two else 0,MI[m],[(vid(o,P[j]),float(U[j][0]),float(U[j][1])) for j in t]))
        if N is not None:
            for j in t: NP.append(turn(P[j])); NN.append(spin(N[j]))
def quad(o,q,m,ref): # plain four corners, seen from the side of `ref`
    q=[A(*x) for x in q]; n=np.cross(q[1]-q[0],q[2]-q[0]); n=n if n@n>1e-12 else np.cross(q[2]-q[0],q[3]-q[0]); face(o,q if n@A(*ref)>=0 else q[::-1],None,m)
def box(o,a,b,m,skip=''): # box from corner a to corner b
    a,b=np.minimum(a,b),np.maximum(a,b)
    for ax in range(3):
        for s in(0,1):
            if 'xyz'[ax]+'-+'[s] in skip: continue
            u,v=[i for i in range(3) if i!=ax]; q=[]
            for p,r in((0,0),(1,0),(1,1),(0,1)): c=np.zeros(3); c[ax]=(a,b)[s][ax]; c[u]=(a,b)[p][u]; c[v]=(a,b)[r][v]; q.append(c)
            n=np.zeros(3); n[ax]=1 if s else -1; quad(o,q,m,n)
def frame(d,up=(0,1,0)):
    d=unit(d); e=np.cross(d,up); e=e if e@e>1e-4 else np.cross(d,(1,0,0)); e=unit(e); return e,np.cross(e,d)
def tube(o,path,r,m,n=10,ends=(1,1),up=(0,1,0),flat=1.): # round bar along a path; r one number or one for each point
    P=[A(*p) for p in path]; r=[r]*len(P) if np.isscalar(r) else r; R=[]
    for i,p in enumerate(P):
        d=unit(P[min(i+1,len(P)-1)]-P[max(i-1,0)]); e,f=frame(d,up); R.append([p+(e*math.cos(a)+f*math.sin(a)*flat)*r[i] for a in np.linspace(0,2*math.pi,n,endpoint=False)])
    for i in range(len(P)-1):
        for j in range(n): k=(j+1)%n; c=(R[i][j]+R[i+1][k])/2-(P[i]+P[i+1])/2; quad(o,[R[i][j],R[i][k],R[i+1][k],R[i+1][j]],m,c)
    for e,i,k in((ends[0],0,1),(ends[1],-1,-2)):
        if e: q=R[i]; face(o,q if np.cross(q[1]-q[0],q[2]-q[0])@(P[i]-P[k])>0 else q[::-1],None,m)
def bar(o,a,b,w,h,m,up=(0,1,0)): # square bar from a to b
    a,b=A(*a),A(*b); d=unit(b-a); e,f=frame(d,up); c=[(-1,-1),(1,-1),(1,1),(-1,1)]; R=[[p+e*w/2*i+f*h/2*j for i,j in c] for p in(a,b)]
    for k in range(4): quad(o,[R[0][k],R[0][(k+1)%4],R[1][(k+1)%4],R[1][k]],m,e*(c[k][0]+c[(k+1)%4][0])+f*(c[k][1]+c[(k+1)%4][1]))
    quad(o,R[0],m,-d); quad(o,R[1],m,d)
def spun(o,prof,c,ax,m,n=20,up=(0,1,0)): # surface of revolution: prof [(along, radius)...] with the outside on the left of the way; m one material or a list for each strip
    ax=unit(ax); e,f=frame(ax,up); c=A(*c); R=[[c+ax*t+(e*math.cos(a)+f*math.sin(a))*r for a in np.linspace(0,2*math.pi,n,endpoint=False)] for t,r in prof]
    for i in range(len(prof)-1):
        (t0,r0),(t1,r1)=prof[i],prof[i+1]; mm=m if isinstance(m,str) else m[i]
        for j in range(n):
            k=(j+1)%n; a=(j+.5)*2*math.pi/n; rad=e*math.cos(a)+f*math.sin(a); ref=rad*(t1-t0)-ax*(r1-r0); q=[R[i][j],R[i][k],R[i+1][k],R[i+1][j]]
            if r0<1e-6: q=[R[i][j],R[i+1][k],R[i+1][j]]
            elif r1<1e-6: q=[R[i][j],R[i][k],R[i+1][j]]
            nn=np.cross(q[1]-q[0],q[2]-q[0]); face(o,q if nn@ref>=0 else q[::-1],None,mm)
def wheel(o,c,r,w,rim,n=20,out=(1,-1)): # tyre and hub, the axle along z; out: the sides that are seen, the other side is a plain dish. Nothing of it is reduced for the nearest shape (all.sh, ROUND)
    h=w/2; t=[(-h*.64,rim),(-h,rim+(r-rim)*.46),(-h*.64,r),(h*.64,r),(h,rim+(r-rim)*.46),(h*.64,rim)]; spun(o,t,c,(0,0,1),'tyre',n)
    for s in(1,-1):
        p,m=([(s*h*.64,rim),(s*h*.40,rim*.84),(s*h*.40,rim*.42),(s*h*.74,rim*.32),(s*h*.74,0)],['chrome','steel','leg','leg']) if s in out else ([(s*h*.64,rim),(s*h*.30,rim*.8),(s*h*.30,0)],['steel','steel'])
        spun(o,p if s>0 else p[::-1],c,(0,0,1),m if s>0 else m[::-1],12)
# ---- a skin laid over a sheet of points, with outlines cut into it
def inside(p,L):
    x,y=p; c=False; n=len(L)
    for i in range(n):
        (x0,y0),(x1,y1)=L[i],L[(i+1)%n]
        if (y0>y)!=(y1>y) and x<(x1-x0)*(y-y0)/(y1-y0)+x0: c=not c
    return c
def segdist(P,L):
    a=np.array(L); b=np.roll(a,-1,0); d=b-a; w=P[:,None]-a[None]; t=np.clip((w*d).sum(2)/np.maximum(1e-12,(d*d).sum(1)),0,1); return np.linalg.norm(w-t[...,None]*d,axis=2).min(1)
def sheet(grid,loops,border,near=.05): # grid: loose points; border: closed outline of the sheet; loops {name: outline}. -> points, [(triangle, name or '')]
    G=np.array(grid,float); keep=np.ones(len(G),bool)
    for L in loops.values(): keep&=segdist(G,L)>near
    keep&=segdist(G,border)>1e-6; V=[tuple(p) for p in G[keep]]; E=[]
    for L in [border]+list(loops.values()): b=len(V); V+=[tuple(p) for p in L]; E+=[(b+i,b+(i+1)%len(L)) for i in range(len(L))]
    v,_,f,*_=delaunay_2d_cdt([Vector(p) for p in V],E,[],0,1e-6); v=[(p.x,p.y) for p in v]; R=[]
    for t in f:
        c=tuple(np.mean([v[i] for i in t],0))
        if not inside(c,border): continue
        a=(v[t[1]][0]-v[t[0]][0])*(v[t[2]][1]-v[t[0]][1])-(v[t[1]][1]-v[t[0]][1])*(v[t[2]][0]-v[t[0]][0])
        if abs(a)<1e-9: continue
        R.append((t if a>0 else t[::-1],next((n for n,L in loops.items() if inside(c,L)),'')))
    return v,R
def rounded(x0,x1,y0,y1,r,n=4): # rectangle with round corners; r: one number or (x0y0, x1y0, x1y1, x0y1)
    r=[r]*4 if np.isscalar(r) else r; L=[]
    for (cx,cy,a0),q in zip(((x0,y0,180),(x1,y0,270),(x1,y1,0),(x0,y1,90)),r):
        sx=1 if cx==x0 else -1; sy=1 if cy==y0 else -1
        if q<1e-6: L.append((cx,cy)); continue
        for a in np.radians(np.linspace(a0,a0+90,n+1)): L.append((cx+sx*q+q*math.cos(a),cy+sy*q+q*math.sin(a)))
    return L
def dense(L,step): # more corners on long sides
    R=[]
    for a,b in zip(L,L[1:]+L[:1]): n=max(1,int(math.ceil(math.dist(a,b)/step))); R+=[tuple(A(*a)+(A(*b)-A(*a))*i/n) for i in range(n)]
    return R
# ---- wings and tails: ribs one after the other
def foil(t,n=10,camber=0.,back=0.,boot=None,nose=None): # nose: one more place on both sides, so close behind the front edge, so that it is round
    # boot: how far the rubber on the front edge reaches above and below, as parts of the length; it ends on the third place from the nose. Wing section: (along, up, is upper side) from the trailing edge over the top to the nose and back below; length 1
    c=[(1-math.cos(math.pi*i/n))/2 for i in range(n+1)]; T=lambda x:5*t*(.2969*math.sqrt(x)-.126*x-.3516*x*x+.2843*x**3-.1036*x**4)+back*x
    m_,k1=.2025,15.957; C=lambda x:(k1/6*(x**3-3*m_*x*x+m_*m_*(3-m_)*x) if x<m_ else k1*m_**3/6*(1-x))*camber
    d=list(c)
    if boot: c[2],d[2]=[min(max(b,c[1]*1.4),c[3]*.9) for b in boot]
    if nose: c.insert(1,nose); d.insert(1,nose)
    return [(x,C(x)+T(x),1) for x in c[::-1]]+[(x,C(x)-T(x),0) for x in d[1:]]
def loft(o,ribs,uv,m='white',caps=(1,1),flip=False,boot=lambda i:False,skip=lambda i,q:False,hide=lambda i,j:False,strips=2): # strips: how many on each side of the front edge are rubber where boot says so; ribs: lists of equally many points; uv(point, index of the point in the rib, rib) -> place in the picture
    n=len(ribs[0])
    for i in range(len(ribs)-1):
        for j in range(n-1):
            q=[ribs[i][j],ribs[i][j+1],ribs[i+1][j+1],ribs[i+1][j]]
            if skip(i,q) or hide(i,j): continue
            q=q[::-1] if flip else q; r_=boot(i) and abs(j+.5-(n-1)/2)<strips; U=None if uv is None or r_ else uv(q,j,i); face(ob(o.n+'boot',62) if r_ else o,q,U,'rubber' if r_ else m)
    for c,k,f in((caps[0],0,not flip),(caps[1],-1,flip)): # flat ends
        if not c: continue
        r=ribs[k]; h=(n-1)//2
        for a in range(h):
            q=[r[a],r[a+1],r[n-2-a],r[n-1-a]]; q=q[::-1] if f else q
            face(o,q,None if uv is None else uv(q,a,k),m)
def ringloft(o,R,uv,m='white',caps=(1,1)): # closed rings; the outside away from the middle of each ring
    n=len(R[0])
    for i in range(len(R)-1):
        c=(np.mean(R[i],0)+np.mean(R[i+1],0))/2
        for j in range(n):
            k=(j+1)%n; q=[R[i][j],R[i][k],R[i+1][k],R[i+1][j]]; g=np.cross(q[2]-q[0],q[3]-q[1]); q=q if g@(sum(q)/4-c)>=0 else q[::-1]; face(o,q,None if uv is None else uv(q),m)
    for e,i,k in((caps[0],0,1),(caps[1],-1,-2)):
        if e: q=list(R[i]); g=np.cross(np.subtract(q[len(q)//3],q[0]),np.subtract(q[2*len(q)//3],q[0])); q=q if g@(np.mean(R[i],0)-np.mean(R[k],0))>0 else q[::-1]; face(o,q,None if uv is None else uv(q),m)
# ---- writing
AN=[]
def fg(p): q=turn(p); return (q[0],-q[2],q[1])
def fgv(v): q=spin(v); return (q[0],-q[2],q[1])
def move(kind,names,prop,ent,cen=(0,0,0),ax=(1,0,0)):
    c,a=fg(cen),fgv(ax); AN.append('<animation><type>%s</type>'%kind+''.join('<object-name>%s</object-name>'%n for n in names)+'<property>%s</property><interpolation>'%prop+''.join('<entry><ind>%g</ind><dep>%g</dep></entry>'%e for e in ent)+'</interpolation><center><x-m>%.5f</x-m><y-m>%.5f</y-m><z-m>%.5f</z-m></center><axis><x>%.5f</x><y>%.5f</y><z>%.5f</z></axis></animation>'%(*c,*a))
def dump(t):
    AN[:]=[re.sub('<object-name>([^<]*)</object-name>',lambda m:m[0]+('<object-name>%splain</object-name>'%m[1] if m[1]+'plain' in OUT else ''),a) for a in AN]
    f=open(H+'xml/%s.ac'%t,'w'); f.write('AC3Db\n')
    for n,c in MATS: f.write('MATERIAL "%s" rgb %.3f %.3f %.3f  amb 1 1 1  emis 0 0 0  spec 0.2 0.2 0.2  shi 10  trans 0\n'%(n,*c))
    L=[o for o in OUT.values() if o.F]; f.write('OBJECT world\nkids %d\n'%len(L))
    for o in L:
        f.write('OBJECT poly\nname "%s"\n'%o.n+('texture "%s"\n'%o.tex if o.tex else '')+'crease %.1f\nnumvert %d\n'%(o.cr,len(o.V))); f.writelines('%.5f %.5f %.5f\n'%v for v in o.V); f.write('numsurf %d\n'%len(o.F))
        for a,m,r in o.F: f.write('SURF 0x%x\nmat %d\nrefs %d\n'%(0x10|a,m,len(r))); f.writelines('%d %.6f %.6f\n'%q for q in r)
        f.write('kids 0\n')
    f.close(); P,N=np.array(NP),np.array(NN); np.savez_compressed(H+'xml/%s_normals.npz'%t,p=np.stack([P[:,0],-P[:,2],P[:,1]],1),n=np.stack([N[:,0],-N[:,2],N[:,1]],1))
    open(H+'xml/%s.xml'%t,'w').write('<?xml version="1.0"?>\n<PropertyList>\n'+'\n'.join(AN)+'\n</PropertyList>\n')
    k=sorted(((len(o.F),o.n) for o in L),reverse=True); print('objects',len(L),'triangles',sum(a for a,_ in k),k[:40])
