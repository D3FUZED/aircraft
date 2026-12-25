# AC3D (.ac) -> GLB. usage: ac2glb.py in.ac texture.png out.glb [crease] [name=regex_keep ...]
import bpy, sys, math, shlex, os, re, bmesh, json
from mathutils import Vector
src,tex,out=sys.argv[1:4]; crease=float(sys.argv[4]) if len(sys.argv)>4 else 40
drop=[a[5:] for a in sys.argv[5:] if a.startswith('drop=')]
bpy.ops.wm.read_factory_settings(use_empty=True)
L=open(src,errors='ignore').read().split('\n'); i=0
mats=[]; objs=[]
for l in L:
    if l.startswith('MATERIAL'):
        t=shlex.split(l); mats.append((t[1],[float(x) for x in t[3:6]],float(t[t.index('trans')+1])))
def rec(xf,parent):
    global i
    while not L[i].startswith('OBJECT'): i+=1
    i+=1; name=parent; rot=[1,0,0,0,1,0,0,0,1]; loc=[0,0,0]; nv=[]; srf=[]; hastex=False; cr=None; kids=0
    while i<len(L):
        t=L[i].split(); i+=1
        if not t: continue
        k=t[0]
        if k=='name': name=L[i-1].split(None,1)[1].strip().strip('"')
        elif k=='rot': rot=list(map(float,t[1:10]))
        elif k=='loc': loc=list(map(float,t[1:4]))
        elif k=='texture': hastex=True
        elif k=='crease': cr=float(t[1])
        elif k=='data': i+=1
        elif k=='numvert':
            for _ in range(int(t[1])): nv.append(tuple(map(float,L[i].split()[:3]))); i+=1
        elif k=='numsurf':
            for _ in range(int(t[1])):
                while not L[i].startswith('SURF'): i+=1
                fl=int(L[i].split()[1],16); i+=1; m=0
                if L[i].startswith('mat'): m=int(L[i].split()[1]); i+=1
                n=int(L[i].split()[1]); i+=1; r=[]
                for _ in range(n): a=L[i].split(); i+=1; r.append((int(a[0]),float(a[1]),float(a[2])))
                srf.append((fl,m,r))
        elif k=='kids': kids=int(t[1]); break
    def f(v): return xf((v[0]*rot[0]+v[1]*rot[3]+v[2]*rot[6]+loc[0],v[0]*rot[1]+v[1]*rot[4]+v[2]*rot[7]+loc[1],v[0]*rot[2]+v[1]*rot[5]+v[2]*rot[8]+loc[2]))
    if srf: objs.append((name,[f(v) for v in nv],srf,hastex,cr))
    for _ in range(kids): rec(f,name)
i=0; rec(lambda v:v,'root')
allv=[v for n,vs,s,h,c in objs for v in vs if not any(re.search(d,n,re.I) for d in drop)]
# orientation in AC space: y up. fuselage axis = longer spread weighted by height of fin
xs=[v[0] for v in allv]; zs=[v[2] for v in allv]; top=max(allv,key=lambda v:v[1])
symx=abs(sum((max(xs),min(xs)))); symz=abs(sum((max(zs),min(zs))))
axis='x' if symz<symx else 'z'
c=top[0] if axis=='x' else top[2]; mid=(max(xs)+min(xs))/2 if axis=='x' else (max(zs)+min(zs))/2
tailpos=c>mid
ymin=min(v[1] for v in allv)
def norm(v): # to blender: nose +Y (-> glTF -Z), z up
    a,b=(v[0]-(max(xs)+min(xs))/2,v[2]) if axis=='x' else (v[2]-(max(zs)+min(zs))/2,v[0])
    fwd=-a if tailpos else a
    if axis=='x': right=(-b if not tailpos else b)*-1  # keep handedness: x_back,y_up,z -> right
    else: right=b if tailpos else -b
    return (right,fwd,v[1]-ymin)
def det():
    e=[norm((1,ymin,0)),norm((0,ymin+1,0)),norm((0,ymin,1))]; o=norm((0,ymin,0)); m=[[e[j][k]-o[k] for k in range(3)] for j in range(3)]
    return m[0][0]*(m[1][1]*m[2][2]-m[1][2]*m[2][1])-m[0][1]*(m[1][0]*m[2][2]-m[1][2]*m[2][0])+m[0][2]*(m[1][0]*m[2][1]-m[1][1]*m[2][0])
flip=det()<0
img=bpy.data.images.load(tex)
bm_=[]
for n,col,tr in mats:
    m=bpy.data.materials.new(n); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(*col,1); b.inputs['Roughness'].default_value=.45; b.inputs['Metallic'].default_value=0
    bm_.append(m)
tm=bpy.data.materials.new('paint'); tm.use_nodes=True; b=tm.node_tree.nodes['Principled BSDF']; t=tm.node_tree.nodes.new('ShaderNodeTexImage'); t.image=img; tm.node_tree.links.new(t.outputs[0],b.inputs['Base Color']); b.inputs['Roughness'].default_value=.45; b.inputs['Metallic'].default_value=0
groups={}
for n,vs,s,h,cr in objs:
    if any(re.search(d,n,re.I) for d in drop): continue
    key='closed' if re.search('closed',n,re.I) else 'blur' if re.search('blur',n,re.I) else 'gear' if re.search('gear|wheel',n,re.I) else ('prop' if re.search('prop',n,re.I) else ('glow' if re.search('light|glow|flare',n,re.I) else 'body'))
    groups.setdefault(key,[]).append((n,vs,s,h,cr))
info={}
for key,parts in groups.items():
    V=[];F=[];U=[];M=[];S=[]
    for n,vs,s,h,cr in parts:
        b0=len(V); 
        for v in vs:
            r=norm(v); V.append((-r[0],r[1],r[2]) if flip else r)
        for fl,m,r in s:
            if fl&15: continue
            ids=[x[0] for x in r]
            if len(set(ids))<3 or len(set(ids))!=len(ids): continue
            F.append([b0+x for x in ids]); U+= [(x[1],x[2]) for x in r]; M.append(len(mats) if h else m); S.append(bool(fl&0x10))
    me=bpy.data.meshes.new(key); me.from_pydata(V,[],F); ul=me.uv_layers.new(name='UVMap')
    for k,u in enumerate(U): ul.data[k].uv=u
    for m in bm_+[tm]: me.materials.append(m)
    for k,p in enumerate(me.polygons): p.material_index=M[k]; p.use_smooth=True
    bm=bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=.001); bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
    for e in bm.edges:
        if len(e.link_faces)==2: e.smooth = e.calc_face_angle(0)<math.radians(crease)
        else: e.smooth=False
    bm.to_mesh(me); bm.free(); me.calc_loop_triangles(); info[key]=len(me.loop_triangles)
    o=bpy.data.objects.new(key,me); bpy.context.collection.objects.link(o)
bpy.ops.export_scene.gltf(filepath=out,export_format='GLB',export_yup=True,export_materials='EXPORT',export_apply=True)
print('OK',os.path.basename(out),json.dumps(info),'axis',axis,'tail+',tailpos,'flip',flip,'names',sorted(set(p[0] for g in groups.values() for p in g))[:12])
