# FlightGear's background Cessna 208 (fgdata AI/Aircraft/Cessna208Caravan, Emmanuel Baranger, GPL) -> xml/c208.ac: long body at the real length, no cabin windows, no loose doors,
# clean picture coordinates, new wheels, propeller at 2.69 m, pod and nose fairing kept
import sys,math; W4='/work/w4'; sys.path[:0]=[W4,W4+'/dev/c208']
import bpy,bmesh; import numpy as np; from mathutils import Vector
from weld import polys,comps,O; from geo import *
A=np.array
MATS=[('paint',1,1,1),('white',.91,.91,.91),('metal',.72,.73,.75),('leg',.80,.81,.82),('dark',.10,.105,.115),('tyre',.085,.085,.09),('glass',.10,.125,.15),('lens',.80,.86,.90),('blade',.17,.175,.185),('bay',.22,.22,.24),('rubber',.12,.122,.13),('red',.75,.06,.05),('green',.05,.60,.22),('exhaust',.45,.44,.43)]; MI={m[0]:i for i,m in enumerate(MATS)}
SIDE,WING,TYRE='c208-side.png','c208-wing.png','c208-tyre.png'
OBJ={}
def put(name,V,F):
    o=OBJ.setdefault(name,[[],[]]); b=len(o[0]); o[0].extend(tuple(map(float,v)) for v in V); o[1].extend([([i+b for i in ix],u,m,t) for ix,u,m,t in F])
def get(n,sel=None): # polygons of a source object as (V,F) welded, at the real length
    L=[p for _,p in polys([n])]
    if sel: L=[p for c in comps(L) if sel(A([q for p in c for q in p])) for p in c]
    at={};V=[];F=[]
    for p in L:
        ix=[]
        for q in p:
            k=tuple(np.round(q,3)); 
            if k not in at: at[k]=len(V); V.append((q[0]*SX,q[1],q[2]))
            if at[k] not in ix: ix.append(at[k])
        if len(ix)>2: F.append(ix)
    return A(V,float),F
def dec(V,F,ratio): # fewer triangles
    me=bpy.data.meshes.new('t'); me.from_pydata([tuple(v) for v in V],[],F); ob=bpy.data.objects.new('t',me); bpy.context.collection.objects.link(ob); w=ob.modifiers.new('w','WELD'); w.merge_threshold=.0008; d=ob.modifiers.new('d','DECIMATE'); d.ratio=ratio; d.use_collapse_triangulate=True
    e=ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); return A([v.co[:] for v in e.vertices]),[list(q.vertices) for q in e.polygons]
def nrm(p):
    n=np.zeros(3)
    for k in range(1,len(p)-1): n+=np.cross(p[k]-p[0],p[k+1]-p[0])
    l=np.linalg.norm(n); return n/l if l>1e-12 else n
flat=lambda V,F,m:(V,[(f,None,MI[m],None) for f in F])
tex=lambda V,F,fn,t:(V,[(f,A([fn(*q,V[f].mean(0),nrm(V[f])) for q in V[f]]),0,t) for f in F])
# ---- hull: skin, cabin windows, crew doors and cargo doors of the source become one closed skin
P=[p for n in('fuselage','porteAG','porteAD','porteH','porteB','vitresporte','vitresAG','vitresAD') for _,p in polys([n])]
for c in comps([p for _,p in polys(['vitres'])]):
    a=A([q for p in c for q in p]); lo,hi=a.min(0),a.max(0)
    if np.abs(a[:,1]).min()>4: put('Lens',*flat(*get('vitres',lambda b,lo=lo:np.allclose(b.min(0),lo)),'lens'))
    elif hi[0]<-2.9: put('Glass',*flat(*get('vitres',lambda b,lo=lo:np.allclose(b.min(0),lo)),'glass'))
    else: P+=c
bm=bmesh.new()
for p in P:
    vs=[bm.verts.new((q[0]*SX,q[1],q[2])) for q in p]
    bm.faces.new(vs)
bmesh.ops.remove_doubles(bm,verts=bm.verts[:],dist=.004)
def openedges(): return [e for e in bm.edges if len(e.link_faces)==1]
for rnd in range(6): # a corner in the middle of a neighbour's edge: split that edge there
    n=0; B=openedges(); vs={v for e in B for v in e.verts}
    for e in B:
        if not e.is_valid: continue
        a,b=e.verts[0].co,e.verts[1].co; d=b-a; l=d.length
        if l<.012: continue
        d=d/l; best=None
        for v in vs:
            if v in e.verts: continue
            w=v.co-a; t=w.dot(d)
            if .004<t<l-.004 and (w-d*t).length<.012 and (best is None or t<best[0]): best=(t,v)
        if best: ne,nv=bmesh.utils.edge_split(e,e.verts[0],best[0]/l); nv.co=best[1].co; n+=1
    bmesh.ops.remove_doubles(bm,verts=bm.verts[:],dist=.004); print('split',n,'open edges now',len(openedges()))
    if not n: break
def loops():
    left=set(openedges()); R=[]
    while left:
        st=[left.pop()]; L=[st[0]]
        while st:
            e=st.pop()
            for v in e.verts:
                for g in v.link_edges:
                    if g in left: left.remove(g); st.append(g); L.append(g)
        p=A([v.co[:] for e in L for v in e.verts]); R.append((L,p.min(0),p.max(0)))
    return R
for L,lo,hi in loops():
    c=(lo+hi)/2; print('hole',len(L),lo.round(2).tolist(),hi.round(2).tolist(),end=' '); door=abs(c[1])>.6 and -3.4<c[0]<1.3 and (hi-lo)[0]<1.4 and not(lo[2]>.9 and (hi-lo)[0]>.5)
    if door: bmesh.ops.holes_fill(bm,edges=L,sides=0); print('filled')
    else: print()
# windows and doors vanish: flat neighbours join, side by side
reg=lambda v:abs(v.co[1])>.55 and -3.30<v.co[0]<2.6 and -.24<v.co[2]<1.12
bmesh.ops.dissolve_limit(bm,angle_limit=math.radians(2.2),verts=[v for v in bm.verts if reg(v)],edges=[e for e in bm.edges if reg(e.verts[0]) and reg(e.verts[1])],use_dissolve_boundaries=False)
bmesh.ops.triangulate(bm,faces=bm.faces[:],quad_method='BEAUTY',ngon_method='BEAUTY'); bm.normal_update(); print('hull faces',len(bm.faces))
bm.verts.ensure_lookup_table(); bm.verts.index_update(); V=A([v.co[:] for v in bm.verts]); F={'Hull':[],'Fin':[]}; NP_=[];NN=[]
rx,rz=[2.55,2.7,3.0,3.5,4.0,4.5,5.0,5.4,5.8,6.3],[1.09,1.075,1.045,.995,.95,.90,.855,.82,.78,.70] # roof line without the fin
for f in bm.faces:
    ix=[v.index for v in f.verts]; p=V[ix]; c=p.mean(0); fn=A(f.normal[:]); r=c[1]>0
    isfin=c[0]>2.6 and abs(c[1])<.13 and c[2]>np.interp(c[0],rx,rz)+.004 and p[:,2].max()>np.interp(c[0],rx,rz)+.02
    F['Fin' if isfin else 'Hull'].append((ix,A([(fin if isfin else hull)(*q,r) for q in p]),0,SIDE))
    for v in f.verts:
        n=np.zeros(3)
        for g in v.link_faces:
            gn=A(g.normal[:])
            if gn@fn>.80: n+=gn*g.calc_area()**.5*(1 if True else 0)
        l=np.linalg.norm(n); NP_.append(v.co[:]); NN.append(n/l if l>1e-9 else fn)
for k in F: put(k,V,F[k])
# ---- pod
V,Fp=get('tank'); cnt={}
for f in Fp:
    for i,j in zip(f,f[1:]+f[:1]): cnt[(i,j)]=1
V=[tuple(v) for v in V]; up={} # the open rim goes on upward into the hull, so that no slit is left
for i,j in [e for e in cnt if e[::-1] not in cnt]:
    for k in(i,j):
        if k not in up: up[k]=len(V); x,y,z=V[k]; V.append((x+(.03 if x<-3.9 else -.10 if x>2.4 else 0),y*.985,z+.09))
    Fp.append([j,i,up[i],up[j]])
V=A(V); put('Pod',V,[(f,A([pod(*q,V[f].mean(0)[1]>0) for q in V[f]]),0,SIDE) for f in Fp])
me=bmesh.new(); bv=[me.verts.new(v) for v in V]; [me.faces.new([bv[i] for i in f]) for f in Fp]; me.normal_update()
for f in me.faces:
    fn=A(f.normal[:])
    for v in f.verts:
        n=sum((A(g.normal[:])*g.calc_area()**.5 for g in v.link_faces if A(g.normal[:])@fn>.7),np.zeros(3)); NP_.append(v.co[:]); NN.append(n/np.linalg.norm(n))
np.savez_compressed(W4+'/xml/c208_normals.npz',p=A(NP_,'f4'),n=A(NN,'f4'))
# ---- rudder, wings, tailplane, struts
put('Fin',*tex(*get('direction'),lambda x,y,z,c,n:fin(x,y,z,c[1]>0),SIDE))
wf=lambda x,y,z,c,n:wing(x,y,z,n[2]>0)
for n in('ailes','voletD','voletG','aileronD2','aileronG2','aileronD','aileronG'): put('Wing',*tex(*get(n),wf,WING))
tf=lambda x,y,z,c,n:tail(x,y,z,n[2]>0)
put('Tailplane',*tex(*get('ailes2'),tf,WING)); put('Tailplane',*tex(*dec(*get('profondeur'),.5),tf,WING))
V,Fb=get('barres'); end=[f for f in Fb if not .99<np.abs(V[f][:,1]).mean()<3.225]; put('Strut',*flat(*dec(V,end,.35),'white')) # fairings from the source, the strut itself is one clean section with a rubber front edge
for sg in(-1,1):
    NS=14; V=[];F=[]
    for y,xc,z,ch,th in((.93,-1.7695,-.142,.243,.070),(3.27,-1.738,.998,.157,.060)):
        for j in range(NS): q=2*math.pi*j/NS+math.pi/NS; t=math.sin(q)*th/2*(1-.35*math.cos(q)); V.append(((xc+ch/2*math.cos(q))*SX,sg*(y-t*.46),z+t*.89))
    V=A(V); cc=(V[:NS].mean(0)+V[NS:].mean(0))/2
    for j in range(NS):
        k=(j+1)%NS; f=[j,k,NS+k,NS+j]; m=V[f].mean(0); mid=A([-1.754*SX,m[1],0]); mid[2]=np.interp(abs(m[1]),[.93,3.27],[-.142,.998]); f=f if nrm(V[f])@(m-mid)>0 else f[::-1]; F.append((f,None,MI['rubber' if math.cos(2*math.pi*(j+1)/NS)<-.60 else 'white'],None))
    put('Strut',V,F)
put('Gaps',*flat(*get('trous',lambda a:a[:,0].min()>4 or a[:,0].min()>-1.2),'bay')); put('Intake',*flat(*get('trous',lambda a:a[:,0].max()<-5),'dark'))
# ---- small parts
put('Radar',*flat(*dec(*get('bulbe'),.4),'white')); put('Chin',*flat(*get('sousnez'),'white'))
put('Antennas',*flat(*dec(*get('antennes',lambda a:a[:,0].min()>0),.09),'leg')); put('Antennas',*flat(*dec(*get('antennes',lambda a:a[:,0].max()<0),.12),'leg')); put('Antennas',*flat(*dec(*get('ailettes'),.14),'leg')); put('Antennas',*flat(*dec(*get('pito'),.2),'leg'))
put('Spinner',*flat(*dec(*get('bol'),.6),'metal')); put('Exhaust',*flat(*dec(*get('echappe'),.45),'exhaust'))
V,Fh=get('helice'); hub=A([0,0.,.433]); R0=np.hypot(V[:,1],V[:,2]-.433).max(); k=1.346/R0; V[:,1]*=k; V[:,2]=.433+(V[:,2]-.433)*k; print('propeller radius',round(R0,3),'->',1.346,'faces',len(Fh)); put('Propeller',*flat(V,Fh,'blade'))
for x,y,z,m in ((-1.34,7.905,1.505,'green'),(-1.34,-7.905,1.505,'red'),(5.596,0,3.175,'red')): r=.028; V=A([(x*SX+r*2*(m!='red' or z<2),y,z),(x*SX-r*1.5,y,z),(x*SX,y+r,z),(x*SX,y-r,z),(x*SX,y,z+r),(x*SX,y,z-r)]); put('Lamps',*flat(V,[[0,2,4],[2,1,4],[1,3,4],[3,0,4],[2,0,5],[1,2,5],[3,1,5],[0,3,5]],m))
# ---- gear: legs from the source, wheels turned again
put('MainLegs',*flat(*dec(*get('axes.001'),.4),'leg'))
for n in('articuleAB','articuleAH','axeAB','axeAH','Cylinder.007'): V,Fg=dec(*get(n),.4); put('NoseLeg',*flat(V,Fg,'leg'))
def wheel(name,cx,cz,y0,y1,R,hub,sides=(-1,1)):
    NS=24; w=y1-y0; pr=[(.60,.07),(.82,.0),(.95,.08),(1.,.3),(1.,.7),(.95,.92),(.82,1.),(.60,.93)]; V=[];F=[]
    for r_,k_ in pr: V+=[(cx+R*r_*math.cos(2*math.pi*j/NS),y0+w*k_,cz+R*r_*math.sin(2*math.pi*j/NS)) for j in range(NS)]
    for i in range(len(pr)-1):
        for j in range(NS): k2=(j+1)%NS; F.append(([i*NS+j,i*NS+k2,(i+1)*NS+k2,(i+1)*NS+j][::-1],None,MI['tyre'],None))
    for i,sg in ((0,-1),(len(pr)-1,1)):
        ix=[i*NS+j for j in range(NS)]; U=A([(hub[0]+hub[2]*math.cos(2*math.pi*j/NS),.5+.46*math.sin(2*math.pi*j/NS)) for j in range(NS)]); F.append((ix,U,0,TYRE))
    V=A(V); c0=A([cx,(y0+y1)/2,cz])
    for i,(ix,U,m,t) in enumerate(F):
        nn=nrm(V[ix]); d=V[ix].mean(0)-c0; d=A([0,d[1],0]) if t else d
        if nn@d<0: F[i]=(ix[::-1],None if U is None else U[::-1],m,t)
    put(name,V,F)
GR=-1.38
for n,hub in(('roueD',(.25,0,.23)),('roueG',(.25,0,.23)),('roueA',(.75,0,.23))):
    V,_=get(n); lo,hi=V.min(0),V.max(0); R=(hi[2]-lo[2])/2; cz=GR+R; print(n,'centre x %.2f'%((lo[0]+hi[0])/2),'radius %.3f'%R,'bottom was %.3f'%lo[2],'y %.2f..%.2f'%(lo[1],hi[1])); wheel('Wheels',(lo[0]+hi[0])/2,cz,lo[1],hi[1],R,hub)
# ---- write
out=['AC3Db']+[f'MATERIAL "{n}" rgb {r} {g} {b}  amb 1 1 1  emis 0 0 0  spec 0 0 0  shi 0  trans 0' for n,r,g,b in MATS]; body=[];n_=0
for name,(V,F) in OBJ.items():
    for tx in (SIDE,WING,TYRE,None):
        L=[f for f in F if f[3]==tx]
        if not L: continue
        use=sorted({i for f in L for i in f[0]}); re_={i:j for j,i in enumerate(use)}; n_+=1
        body+=['OBJECT poly',f'name "{name}"']+([f'texture "{tx}"'] if tx else [])+['crease 40',f'numvert {len(use)}']+['%.5f %.5f %.5f'%(V[i][0],V[i][2],-V[i][1]) for i in use]+[f'numsurf {len(L)}']
        for ix,U,m,_ in L: body+=['SURF 0x10',f'mat {m if tx is None else 0}',f'refs {len(ix)}']+['%d %.6f %.6f'%(re_[i],*(U[k] if U is not None else (0,0))) for k,i in enumerate(ix)]
        body+=['kids 0']
open(W4+'/xml/c208.ac','w').write('\n'.join(out+['OBJECT world',f'kids {n_}']+body)+'\n')
print({k:sum(len(f[0])-2 for f in v[1]) for k,v in OBJ.items()}, 'triangles in all',sum(len(f[0])-2 for v in OBJ.values() for f in v[1]))
al=A([q for v in OBJ.values() for q in v[0]]); print('box',al.min(0).round(3),al.max(0).round(3))
for n,(V,F) in OBJ.items():
    for t in(SIDE,WING):
        U=[f[1] for f in F if f[3]==t]
        if U: U=np.concatenate(U); assert U.min()>=0 and U.max()<=1,(n,t,U.min(0),U.max(0))
