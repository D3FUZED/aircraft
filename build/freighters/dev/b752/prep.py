# FlightGear's 757-200 (fgmembers/757-200, GPL) -> xml/b752.ac + xml/b752.xml: real length and span, one livery picture for hull, fin, engines and winglets, lighter wheels, clean gear movement
import sys,math; W4='/work/w4'; sys.path[:0]=[W4,W4+'/dev/b752']
import bpy,bmesh,re; import numpy as np
from acn import parse; from geo import *
B='/work/originals/fgmembers/757-200/Models/'; A=np.array
SRC=[(o,'body') for o in parse(B+'757-200.ac')[0]]+[(o,'eng') for o in parse(B+'757-200RB211engines.ac')[0]]+[(o,'tip') for o in parse(B+'winglets.ac')[0]]
DROP=re.compile(r'(?i)light|spot$|rwy|beacon|nav$|strobe|wiper|taxi|lamp|^Door\d|^Cube\.[02]\d\d\d?$|^Cube\.(1789|1792|2299|2300)$|^Cylinder$|^Cylinder\.(051|623|624|625|626)$|^Fuseage(?!\.010)')
MATS=[('paint',1,1,1),('metal',.74,.75,.77),('leg',.70,.72,.74),('dark',.10,.105,.115),('nozzle',.40,.41,.43),('underwing',.60,.61,.63),('lining',.58,.60,.57),('bay',.20,.21,.22),('fan',.30,.31,.33),('chrome',.80,.81,.83),('tyre',.085,.085,.09),('lens',.80,.86,.90)]; MI={m[0]:i for i,m in enumerate(MATS)}
DOOR,SIDE,WING,TYRE='752-door.png','752-side.png','752-wing.png','752-tyre.png'
NG,MG=5.28,23.03; dN,dM=float(X(NG)-NG),float(X(MG)-MG)
def warp(n,k,V):
    V=V.copy(); y=np.abs(V[:,1]); s=np.sign(V[:,1])
    if re.match(r'NoseGear\.(Strut|StrutLo|Tires|Scissor)|^Front_',n): 
        V[:,2]-=.20*np.clip((-1.45-V[:,2])/.5,0,1); V[:,0]+=dN; return V   # the leg comes out .2 m so that all wheels touch the ground
    if re.match(r'MainGr\.|MainGearTruck|MainGear\d\.|compression|(first|second|Third)\.arm|MainGearDr[14]',n): V[:,0]+=dM; return V
    V[:,0]=X(V[:,0]); k_=(19.02-18.43)/(18.43-7.8); y=np.where(y>18.42,19.02+(y-18.42)*2.0,np.where(y>7.8,y+(y-7.8)*k_,y))  # span 38.05 without and 41.1 with winglets
    if re.match('HorzStab|Elevator',n): y=np.where(y>1,1+(y-1)*1.04,y)
    V[:,1]=s*y; return V
OBJ={} # name -> [verts list, faces (idx, uv or None, mat, tex)]
def put(name,V,F): # F: list of (indices, uvs or None, material index, picture or None)
    o=OBJ.setdefault(name,[[],[]]); b=len(o[0]); o[0].extend(map(tuple,V)); o[1].extend([([i+b for i in ix],u,m,t) for ix,u,m,t in F])
hullV=[];hullF=[]
def nrm(p):
    n=np.zeros(3)
    for k in range(1,len(p)-1): n+=np.cross(p[k]-p[0],p[k+1]-p[0])
    l=np.linalg.norm(n); return n/l if l>1e-12 else n
area2=lambda u:abs(sum(u[i][0]*u[(i+1)%len(u)][1]-u[(i+1)%len(u)][0]*u[i][1] for i in range(len(u))))/2*1048576 # picture area in 1024 px
for o,k in SRC:
    n=o['name']
    if k=='body' and DROP.search(n): continue
    if k=='eng' and re.match(r'Cube\.017$',n): continue
    V=warp(n,k,A([(v[0],-v[2],v[1]) for v in o['V']],float)); F=[]; name=n
    for fl,mt,s in o['S']:
        ix=[q[0] for q in s]
        if len(set(ix))<3: continue
        p=V[ix]; N=nrm(p); c=p.mean(0); u=A([q[1:] for q in s]); m,t,U=0,None,None
        side=lambda f:A([f(q[0],q[2],c[1]>0) for q in p])
        if n in('Fuselage','Windows'): continue
        if n.startswith('Wingroot'):
            if N[1]*c[1]<-.02 and abs(N[1])>.5 and abs(c[1])<1.5: continue
            t=SIDE; U=side(hull); name='Fairing'
        elif n in('VStab','Rudder'): t=SIDE; U=side(fin); name='Fin'
        elif n.startswith('NoseGear') and 'Dr1' in n or n in('MainGearDr2','MainGearDr3'):
            r=np.hypot(c[1],c[2]-1.0); out=N@A([0,c[1],c[2]-1.0])
            if out>.25*r and (n.startswith('Nose') or r>1.75): t=SIDE; U=side(hull)
            else: m=MI['lining']
        elif 'Dr2' in n:
            if N[1]*c[1]>0 and abs(N[1])>.6: t=DOOR; a,b=X(4.54),X(5.56); U=A([ndoor((q[0]-a)/(b-a),(q[2]+1.22)/.36,c[1]>0) for q in p])
            else: m=MI['lining']
        elif n.startswith('Slat'): m=MI['metal']
        elif n.startswith('pala') or n in('MainGearDr1','MainGearDr4'): m=MI['underwing']
        elif n.startswith('FlapTk'): m=MI['underwing']
        elif n in('Wing1.002','Wing1.004'): m=MI['bay']
        elif re.match(r'NoseGear\.(Strut|Scissor)|MainGear|compression|first|second|Third|Front_',n): m=MI['leg']
        elif n=='Fuseage.010': t=SIDE; U=side(hull); name='Hull2' # the frames between the panes
        elif n.startswith('window_black'): name='Glass'; m=MI['dark']
        elif n.startswith('Windshield') or n.startswith('windshield'): name='Glass'; m=MI['dark']
        elif n.startswith('VHF'): t=SIDE; U=side(hull); name='Hull2'
        elif k=='eng':
            name='Engine'; cx=6.4877*np.sign(c[1]); rad=A([0,c[1]-cx,c[2]+1.0457]); out=N@rad>0
            if n.startswith('engine.') and 'fan2' not in n:
                if out: t=SIDE; U=A([cowl(*q) for q in u]); bad=(u[:,0]*1024<124).any() or (u[:,0]*1024>618).any() or area2(u)<6; U=A([uv(FLAT[0]+10+(q[0]-X(16.4))*20,FLAT[1]+60+q[2]*20) for q in p]) if bad else U
                else: m=MI['dark']
            elif 'reverser' in n:
                if out: t=SIDE; U=A([uv(FLAT[0]+10+(q[0]-X(16.4))*20,FLAT[1]+60+q[2]*20) for q in p])
                else: m=MI['dark']
            elif n.startswith('Intake'): m=MI['chrome']
            elif 'Pylon' in n or re.match(r'Cube\.0(06|22)$',n): t=SIDE; U=A([uv(FLAT[0]+10+(q[0]-X(16.4))*20,FLAT[1]+60+q[2]*20) for q in p])
            elif re.match('Cylinder.0(06|12)$',n) and out and np.hypot(rad[1],rad[2])>.7 and c[0]>X(20.2): m=MI['metal']
            elif re.match('Cylinder.01[46]$',n): m=MI['metal']
            elif re.match('Cylinder.01[37]$',n): m=MI['nozzle']
            elif n.startswith('turbofan'): m=MI['fan']
            elif n.startswith('center'): m=MI['nozzle']
            elif re.match('Cylinder.0(03|04)$|engine.*fan2',n): m=MI['nozzle']
            else: m=MI['dark']
        elif k=='tip': t=SIDE; U=A([winglet(q[0],q[2]) for q in p]); name='Winglets'
        elif re.match('HorzStab|Elevator',n) and N[2]<.05: m=MI['underwing']
        elif n in('Wing1','Wing2') and 2.08<abs(c[1])<3.4 and c[0]<np.interp(abs(c[1]),[2.03,2.17,2.77,3.37],[17.55,18.03,18.68,19.08])+.3: m=MI['lens'] if (((np.abs(p[:,1])-2.40)/.17)**2+((p[:,2]-.09)/.105)**2<1).all() else MI['metal'] # fixed leading edge at the root with the landing light
        elif o['tex']: t=WING; U=u
        F.append((ix,None if U is None else U,m,t))
    if n in('Fuselage','Windows'):
        continue
    if 'Tires' in n: # thousands of faces a wheel pair: turned again as simple bodies with the source's hub picture
        V0=V.copy(); y=np.abs(V0[:,1]); main='Main' in n; c0=(V0[:,0].min()+V0[:,0].max())/2; cz=(V0[:,2].min()+V0[:,2].max())/2; R0=(V0[:,2].max()-V0[:,2].min())/2; o_=A([[q[1],q[2]] for _,_,s in o['S'] for q in s])
        far=np.hypot(V0[:,0]-c0,V0[:,2]-cz)>R0*.9; gr=sorted(set(np.round(V0[far][:,1],2))); g=[[gr[0]]]
        for v in gr[1:]:
            if v-g[-1][-1]>.25: g.append([])
            g[-1].append(v)
        W_=V0[:,1]; allg=[]
        for q in g: # full width of each tyre: everything around the tread within 14 cm
            m=(W_>min(q)-.14)&(W_<max(q)+.14)&(np.hypot(V0[:,0]-c0,V0[:,2]-cz)>R0*.6); allg.append((W_[m].min(),W_[m].max()))
        print(n,'wheel centre',round(c0,2),round(cz,2),'radius',round(R0,3),'tyres',[(round(float(p),2),round(float(q),2)) for p,q in allg]); V=[];F=[]; NS=26
        hub=(.25,.5,.23,.46) if main else (.75,.5,.23,.46)
        for p,q in allg:
            w=q-p; pr=[(.58,.10),(.80,.0),(.93,.05),(1.,.24),(1.,.76),(.93,.95),(.80,1.),(.58,.90)]; b0=len(V)
            for r_,k_ in pr: V+=[(c0+R0*r_*math.cos(2*math.pi*j/NS),p+w*k_,cz+R0*r_*math.sin(2*math.pi*j/NS)) for j in range(NS)]
            for i in range(len(pr)-1):
                for j in range(NS): k2=(j+1)%NS; F.append(([b0+i*NS+j,b0+i*NS+k2,b0+(i+1)*NS+k2,b0+(i+1)*NS+j],None,MI['tyre'],None))
            for i,sg in ((0,1),(len(pr)-1,-1)): # hub discs, set in by a tenth of the width
                ix=[b0+i*NS+j for j in range(NS)]; U=A([(hub[0]+hub[2]*math.cos(2*math.pi*j/NS),hub[1]+hub[3]*math.sin(2*math.pi*j/NS)) for j in range(NS)]); 
                F.append((ix if sg>0 else ix[::-1],U if sg>0 else U[::-1],0,TYRE))
        V=A(V); P0=A([V[f_[0]].mean(0) for f_ in F]); 
        for i,(ix,U,m,tx) in enumerate(F): # outward
            nn=nrm(V[ix]); mid=min(allg,key=lambda q:abs((q[0]+q[1])/2-P0[i][1])); cc=A([c0,(mid[0]+mid[1])/2,cz]); d_=P0[i]-cc
            if tx: d_=A([0,d_[1],0])
            if nn@d_<0: F[i]=(ix[::-1],None if U is None else U[::-1],m,tx)
    elif re.match(r'NoseGear\.(Strut|Scissor)|MainGearTruck|MainGear\d',n):
        me=bpy.data.meshes.new('t'); me.from_pydata([tuple(v) for v in V],[],[f_[0] for f_ in F]); ob=bpy.data.objects.new('t',me); bpy.context.collection.objects.link(ob); w=ob.modifiers.new('w','WELD'); w.merge_threshold=.0004; d=ob.modifiers.new('d','DECIMATE'); d.ratio=.22 if n.startswith('NoseGear.Strut') else .4; d.use_collapse_triangulate=True
        e=ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); V=A([v.co[:] for v in e.vertices]); F=[(list(q.vertices),None,MI['leg'],None) for q in e.polygons]; print(n,'->',len(F))
    put(name,V,F)
p1=OBJ['pala1']; OBJ['pala2']=[[(a,-b,c) for a,b,c in p1[0]],[(ix[::-1],None if U is None else U[::-1],m,tx) for ix,U,m,tx in p1[1]]] # the source has the right one 10 cm further in
# ---- hull: the source's own nose with its gear bay; behind x = 5.95 a clean tube through the same skin without the 100 window holes
from mathutils.bvhtree import BVHTree
from mathutils import Vector
fo=[o for o,k in SRC if o['name']=='Fuselage'][0]; FV=[(v[0],-v[2],v[1]) for v in fo['V']]; bvh=BVHTree.FromPolygons(FV,[[q[0] for q in s] for _,_,s in fo['S']])
bm=bmesh.new(); bv=[bm.verts.new(v) for v in FV]
for _,_,s in fo['S']:
    ix=[q[0] for q in s]
    if len(set(ix))==len(ix)>2:
        try: bm.faces.new([bv[i] for i in ix])
        except ValueError: pass
bmesh.ops.remove_doubles(bm,verts=bm.verts[:],dist=.003); XC=5.95
bmesh.ops.bisect_plane(bm,geom=bm.verts[:]+bm.edges[:]+bm.faces[:],plane_co=(XC,0,0),plane_no=(1,0,0),clear_outer=True,dist=1e-4)
def loops():
    left={e for e in bm.edges if e.is_boundary}; R=[]
    while left:
        st=[left.pop()]; L=[st[0]]
        while st:
            e=st.pop()
            for v in e.verts:
                for g in v.link_edges:
                    if g in left: left.remove(g); st.append(g); L.append(g)
        P=A([v.co[:] for e in L for v in e.verts]); R.append((L,P.min(0),P.max(0)))
    return R
for L,lo,hi in loops():
    if hi[0]>XC-.01 or (lo[0]<2.6 and hi[2]>1): continue
    if (hi-lo).max()<.7: bmesh.ops.holes_fill(bm,edges=L,sides=0)
Lr=[(L,lo,hi) for L,lo,hi in loops()]; print('nose loops',[(len(L),lo.round(2).tolist(),hi.round(2).tolist()) for L,lo,hi in Lr]); ring0=[e for L,lo,hi in Lr if hi[0]>XC-.01 and lo[0]>XC-.05 for e in L]; print('ring',len(ring0))
ST=[6.3,7.0,7.8,8.6,10,12,14.5,17,20,21.08,24.97,27,30,32,33,33.8,34.6,35.4,36.2,37,37.8,38.6,39.4,40.2,41,41.8,42.6,43.4,44.2,44.8,45.2,45.36]; NA=64; RR=np.full((len(ST),NA),np.nan); CZ=[]
for i,x_ in enumerate(ST):
    tp=bvh.ray_cast((x_,.04,9),(0,0,-1),20)[0]; bt=bvh.ray_cast((x_,.04,-9),(0,0,1),20)[0]; tp=tp[2]; bt=bt[2] if bt and bt[2]<tp-.1 else -1.0; CZ.append((tp+bt)/2)
    for j in range(NA):
        an=2*math.pi*j/NA; d=Vector((0,math.sin(an),math.cos(an))); h=bvh.ray_cast(Vector((x_,1e-4,CZ[i]))+d*6,-d,5.9)
        if h[0] is not None: RR[i,j]=6-h[3]
for j in range(NA):
    r=RR[:,j]; ok=~np.isnan(r)&(r>.3*np.nanmedian(r)*0+.02); RR[:,j]=np.interp(ST,A(ST)[ok],r[ok])
bad=[]
for i in range(1,len(ST)-1): # a ray that slipped through a hole hits something further in
    for j in range(NA):
        w=np.interp(ST[i],[ST[i-1],ST[i+1]],[RR[i-1,j],RR[i+1,j]])
        if RR[i,j]<w-.12: bad.append((ST[i],j,round(RR[i,j],2),round(w,2))); RR[i,j]=w
print('repaired',bad[:12],len(bad))
rings=[]
for i,x_ in enumerate(ST): rings.append([bm.verts.new((x_,RR[i,j]*math.sin(2*math.pi*j/NA),CZ[i]+RR[i,j]*math.cos(2*math.pi*j/NA))) for j in range(NA)])
for i in range(len(ST)-1):
    for j in range(NA):
        k=(j+1)%NA; q=[rings[i][j],rings[i][k],rings[i+1][k],rings[i+1][j]]; c=sum((v.co for v in q),Vector())/4
        if ST[i]>=21.08 and ST[i+1]<=24.97 and c[2]<.33: continue # the main gear bay
        bm.faces.new(q[::-1] if True else q)
cap=bm.faces.new(rings[-1]); bm.edges.ensure_lookup_table()
r1=[bm.edges.get((rings[0][j],rings[0][(j+1)%NA])) for j in range(NA)]; res=bmesh.ops.bridge_loops(bm,edges=ring0+r1); print('bridge',len(res['faces']))
for v in bm.verts: v.co=Vector((float(X(v.co[0])),v.co[1],v.co[2]))
bmesh.ops.delete(bm,geom=[v for v in bm.verts if not v.link_faces],context='VERTS')
bmesh.ops.dissolve_limit(bm,angle_limit=math.radians(.4),verts=[v for v in bm.verts if v.co[0]<X(XC)-.05],edges=[e for e in bm.edges if max(v.co[0] for v in e.verts)<X(XC)-.05],use_dissolve_boundaries=False); bmesh.ops.triangulate(bm,faces=bm.faces[:])
bm.normal_update()
# outward: the tube and the bridge must point away from the middle line
fl=[f for f in bm.faces if f.calc_center_median()[0]>X(XC)-.01 and f.calc_center_median()[0]<X(45.3) and f.normal.dot(f.calc_center_median()-Vector((f.calc_center_median()[0],0,1.05)))<0]; print('flipped',len(fl)); bmesh.ops.reverse_faces(bm,faces=fl); 
for f in bm.faces:
    if f.calc_center_median()[0]>X(45.355) and f.normal[0]<0: f.normal_flip()
bm.normal_update(); print('hull faces',len(bm.faces))
bm.verts.ensure_lookup_table(); bm.verts.index_update(); V=A([v.co[:] for v in bm.verts]); F=[]; NP_=[];NN=[]
for f in bm.faces:
    ix=[v.index for v in f.verts]; p=V[ix]; c=p.mean(0); F.append((ix,A([hull(q[0],q[2],c[1]>0) for q in p]),0,SIDE) if f.normal[0]<.9 or c[0]<X(45) else (ix,None,MI['nozzle'],None))
    fn=A(f.normal[:])
    for v in f.verts:
        n=A([0.,0,0])
        for g in v.link_faces:
            gn=A(g.normal[:])
            if gn@fn>.766: n+=gn*g.calc_area()**.5
        l=np.linalg.norm(n); NP_.append(v.co[:]); NN.append(n/l if l>1e-9 else fn)
put('Hull',V,F); np.savez_compressed(W4+'/xml/b752_normals.npz',p=A(NP_,'f4'),n=A(NN,'f4'))
# ---- movement: the source's own, moved with the parts; bogies stand level on the ground
x=open(B+'757-200.xml',encoding='latin-1').read(); x=re.sub(r'<!--.*?-->','',x,flags=re.S); AN=[a for a in re.findall(r'<animation>.*?</animation>',x,re.S) if re.search(r'gear/gear\[\d\]/position-norm',a) and re.search(r'<type>(rotate|translate)',a)]; R=[]
for a in AN:
    names=re.findall(r'<object-name>(.*?)<',a); f=(lambda v:float(X(v))) if re.search(r'Dr[1-3]$|pala',names[0]) and names[0]!='MainGearDr1' else (lambda v:v+dN) if re.search('Nose|Front',names[0]) else (lambda v:v+dM)
    a=re.sub(r'<(x\d?-m)>\s*([-\d.]+)\s*<',lambda m:f'<{m[1]}>{f(float(m[2])):.4f}<',a).replace('gear/gear[3]','gear/gear[2]')
    a=re.sub(r'\s*<object-name>(taxi.*?|nosegear_lamp|NoseGear.lamp.glass|NoseGear.Brace)</object-name>','',a)
    if 'MainGearTruck' in names[0]: a=re.sub(r'<interpolation>.*?</interpolation>','<interpolation><entry><ind>0</ind><dep>0</dep></entry><entry><ind>.35</ind><dep>18</dep></entry><entry><ind>.9</ind><dep>18</dep></entry><entry><ind>1</ind><dep>0</dep></entry></interpolation>',a,flags=re.S)
    R.append(a)
open(W4+'/xml/b752.xml','w').write('<?xml version="1.0"?>\n<!-- made by dev/b752/prep.py from fgmembers/757-200/Models/757-200.xml -->\n<PropertyList>\n'+'\n'.join(R)+'\n</PropertyList>\n')
# ---- write
out=['AC3Db']+[f'MATERIAL "{n}" rgb {r} {g} {b}  amb 1 1 1  emis 0 0 0  spec 0 0 0  shi 0  trans 0' for n,r,g,b in MATS]; body=[];n_=0
for name,(V,F) in OBJ.items():
    for tx in (SIDE,DOOR,WING,TYRE,None):
        L=[f for f in F if f[3]==tx]
        if not L: continue
        use=sorted({i for f in L for i in f[0]}); re_={i:j for j,i in enumerate(use)}; n_+=1
        body+=['OBJECT poly',f'name "{name}"']+([f'texture "{tx}"'] if tx else [])+['crease 40',f'numvert {len(use)}']+['%.5f %.5f %.5f'%(V[i][0],V[i][2],-V[i][1]) for i in use]+[f'numsurf {len(L)}']
        for ix,U,m,_ in L: body+=['SURF 0x10',f'mat {m if tx is None else 0}',f'refs {len(ix)}']+['%d %.6f %.6f'%(re_[i],*(U[k] if U is not None else (0,0))) for k,i in enumerate(ix)]
        body+=['kids 0']
open(W4+'/xml/b752.ac','w').write('\n'.join(out+['OBJECT world',f'kids {n_}']+body)+'\n')
print({k:len(v[1]) for k,v in OBJ.items()})
for n in ('Hull','Winglets','MainGr.Tires1','NoseGear.Tires','Fin','Engine'): v=A(OBJ[n][0]); print(n,v.min(0).round(2),v.max(0).round(2))
