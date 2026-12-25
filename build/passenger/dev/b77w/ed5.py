B='/work/w4/dev/b77w/'
p=B+'prep.py'; s=open(p).read()
def R(a,b):
    global s
    assert s.count(a)==1,(s.count(a),a[:70]); s=s.replace(a,b)
R("names={o['name'] for o in out}; kids=",'''DEC=[(r'^exhaust\\d',.22),(r'^engin\\d',.4),(r'^englip',.5),(r'H?wheel\\.\\d|FrtWheel',.17),(r'axle$',.24),(r'axle\\.001',.4),(r'^FrtGear$',.34),(r'^FrtGear\\.001|^[LR]gear$',.5),(r'door\\.in$',.15),(r'^well_',.5),(r'^antenna[01]$',.4)] # small parts with thousands of faces: fewer faces, so that the doors keep theirs
def deci(o,ratio):
    me=bpy.data.meshes.new('d'); ix={}; V=[]; Fc=[]; UV=[]
    for fl,m,P in o['F']:
        q=[]
        for x,y,z,u,w_ in P:
            k=(round(x,4),round(y,4),round(z,4))
            if k not in ix: ix[k]=len(V); V.append(k)
            q.append(ix[k])
        if len(set(q))==len(q): Fc.append(q); UV+=[(u or 0,w_ or 0) for _,_,_,u,w_ in P]
    me.from_pydata(V,[],Fc); ul=me.uv_layers.new(name='u')
    if len(ul.data)!=len(UV): print('  not simplified',o['name']); return
    for i,t in enumerate(UV): ul.data[i].uv=t
    ob=bpy.data.objects.new('d',me); bpy.context.scene.collection.objects.link(ob); md=ob.modifiers.new('d','DECIMATE'); md.ratio=ratio; md.use_collapse_triangulate=True; dg=bpy.context.evaluated_depsgraph_get(); e=ob.evaluated_get(dg).to_mesh(); ul=e.uv_layers[0].data; fl,m,_=o['F'][0]; n0=sum(len(P)-2 for _,_,P in o['F'])
    o['F']=[(0x30 if any(f[0]&0x20 for f in o['F']) else 0x10,m,[tuple(e.vertices[e.loops[i].vertex_index].co)+tuple(ul[i].uv) for i in p.loop_indices]) for p in e.polygons]; print('  simplified',o['name'],n0,'->',len(o['F'])); bpy.data.objects.remove(ob)
for o in out:
    r=next((r for q,r in DEC if re.search(q,o['name'])),None)
    if r: deci(o,r)
names={o['name'] for o in out}; kids=''')
open(p,'w').write(s)
p=B+'sheet.py'; s=open(p).read()
R("lo,hi=im.min(2),im.max(2); grey=","lo,hi=im.min(2),im.max(2); navy=(im[...,2]>im[...,0]+15)&(lo<70); grey=")
R("ok&=~(dil(ring&grey,2)&ring|near)","ok&=~(dil(ring&grey,2)&ring&~navy|near|ring&dark&(Z<z0-.05))")
open(p,'w').write(s)
