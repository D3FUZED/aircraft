# mkac.py: tidy copy of A350-900.ac -> xml/a359.ac. Same shapes and names; (1) faces whose picture coordinates are a single point get that point's colour instead of a picture,
# (2) the holes of the cabin windows in the skin are closed (the windows are painted), so that the skin stays smooth when it is simplified.
import sys; sys.path.insert(0,'/work/w4')
import numpy as np; from PIL import Image; from acn import parse
R='/work/originals/imfrustrated45/a350-family/Models/'; objs,mats=parse(R+'A350-900.ac'); T={}
pic=lambda t:T.setdefault(t,np.asarray(Image.open(R+t).convert('RGB')))
mats=[m[0] for m in mats]; mk={}
# heavy wheels and legs lose triangles here, so that the shared budget leaves enough for the doors
import bpy,bmesh,re
def thin(o,ratio):
    me=bpy.data.meshes.new('t'); fs=[]; uv=[]; mt_=[]
    for fl,mt,s in o['S']:
        for k in range(1,len(s)-1):
            t=(s[0],s[k],s[k+1])
            if len({q[0] for q in t})==3: fs.append([q[0] for q in t]); uv+=[(q[1],q[2]) for q in t]; mt_.append(mt)
    me.from_pydata(o['V'],[],fs); me.update(); assert len(me.polygons)==len(fs); l=me.uv_layers.new(name='u')
    for i,u in enumerate(uv): l.data[i].uv=u
    bm=bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=.0005); bm.to_mesh(me); bm.free()
    ob=bpy.data.objects.new('t',me); bpy.context.scene.collection.objects.link(ob); m=ob.modifiers.new('d','DECIMATE'); m.ratio=ratio; m.use_collapse_triangulate=True
    e=ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); u=e.uv_layers['u'].data
    r=dict(o,V=[tuple(v.co) for v in e.vertices],S=[(0,mt_[0],[(e.loops[j].vertex_index,*u[j].uv) for j in p.loop_indices]) for p in e.polygons]); print(o['name'],len(fs),'->',len(r['S'])); return r
HEAVY=[(r'^tyres\.(left|right)',.15),(r'^tyres\.001',.17),(r'(left|right)\.strut\.low\.001$',.17),(r'^front\.strut\.high\.001',.26),(r'^front\.strut',.3),(r'\.arm',.55),(r'strut\.up',.6),(r'^fan_eng',.4),(r'^Nacelle|^eng\.reverser',.6)]
objs=[next((thin(o,r) for x,r in HEAVY if re.search(x,o['name'])),o) for o in objs]
def mat(c):
    c=tuple(int(round(v/4)*4) for v in c)
    if c not in mk: mk[c]=len(mats); mats.append(tuple(v/255 for v in c))
    return mk[c]
out=[]; nflat=0; from_={}
for o in objs:
    t=o['tex'].split('/')[-1]
    if t not in('a350xwb.png','wings.png','landinggear.png'): out.append(o); continue
    img=pic(t); h,w=img.shape[:2]; A=[];B=[]
    for fl,mt,s in o['S']:
        u=np.array([(q[1],q[2]) for q in s])%1.0000001; ex=np.ptp(u,0)
        ar=0
        for k in range(1,len(s)-1): a,b=u[k]-u[0],u[k+1]-u[0]; ar+=abs(a[0]*b[1]-a[1]*b[0])/2
        P=np.array([o['V'][q[0]] for q in s]); pa=sum(np.linalg.norm(np.cross(P[k]-P[0],P[k+1]-P[0]))/2 for k in range(1,len(s)-1))
        sw=t!='a350xwb.png' or (u[:,0].min()>.7 and u[:,1].max()<.1) # the livery picture has its plain colours in the lower right corner
        if len(s)>2 and sw and (ar<1e-10 or (pa>0 and (pa/ar)**.5>150)): # flat colour
            uv=u.mean(0); y,x=int((1-uv[1])*h),int(uv[0]*w); c=img[max(0,y-1):y+2,max(0,x-1):x+2].reshape(-1,3).mean(0); B.append((fl,mat(c),s)); nflat+=1; from_[o['name']]=from_.get(o['name'],0)+1
        else: A.append((fl,mt,s))
    out.append(dict(o,S=A)); 
    if B: out.append(dict(o,S=B,tex=''))
print('flat faces',nflat,'colours',len(mk),from_)
f=next(o for o in out if o['name']=='Fuselage.001' and o['tex']); al=[s for o in objs if o['name']=='Fuselage.001' for s in o['S']]
key=lambda i:tuple(np.round(f['V'][i],3)); cnt={}; uvat={}
for fl,mt,s in al:
    k=[key(q[0]) for q in s]
    for a in range(len(s)):
        e=(k[a],k[(a+1)%len(s)])
        if e[0]==e[1]: continue
        if e[::-1] in cnt: cnt.pop(e[::-1])
        else: cnt[e]=1
        uvat[(e,0)]=(s[a][1],s[a][2]); uvat[(e,1)]=(s[(a+1)%len(s)][1],s[(a+1)%len(s)][2])
nx={}
for e in cnt: nx.setdefault(e[0],[]).append(e)
used=set(); loops=[]
for e in list(cnt):
    if e in used: continue
    L=[e]; used.add(e)
    while L[-1][1]!=L[0][0]:
        c=[q for q in nx.get(L[-1][1],[]) if q not in used]
        if not c: break
        L.append(c[0]); used.add(c[0])
    loops.append(L)
W=np.array(next(o for o in objs if o['name']=='cabin.windows')['V']); n=0; S2=list(f['S']); V=list(f['V'])
for L in loops:
    p=np.array([e[0] for e in L]); sz=np.ptp(p,0)
    if L[-1][1]!=L[0][0] or sz[0]>.6 or sz[1]>.7 or sz[0]<.1 or ((W-p.mean(0))**2).sum(1).min()>.2: continue
    b=len(V); V+=[tuple(q) for q in p]+[tuple(p.mean(0))]; uv=[uvat[(e,0)] for e in L]; c=tuple(np.mean(uv,0)); m=len(L)
    for i in range(m): j=(i+1)%m; S2.append((0,0,[(b+j,*uv[j]),(b+i,*uv[i]),(b+m,*c)]))
    n+=1
f['S']=S2; f['V']=V; print('loops',len(loops),'window holes closed',n)
# doors: the little window becomes a dark pane; a plate behind the door closes the joint and is the inside of the open door
dark=mat((30,38,46)); lin=mat((186,184,178))
for o in [o for o in out if o['name'].startswith('Door_') and o['tex']]:
    al=[s for q in objs if q['name']==o['name'] for s in q['S']]; key=lambda i:tuple(np.round(o['V'][i],3)); cnt={}
    for fl,mt,s in al:
        k=[key(q[0]) for q in s]
        for a in range(len(s)):
            e=(k[a],k[(a+1)%len(s)])
            if e[0]==e[1]: continue
            if e[::-1] in cnt: cnt.pop(e[::-1])
            else: cnt[e]=1
    nx={}; [nx.setdefault(e[0],[]).append(e) for e in cnt]; used=set(); info=[]
    F=[]; V=[]
    for e in cnt:
        if e in used: continue
        L=[e]; used.add(e)
        while L[-1][1]!=L[0][0]:
            c=[q for q in nx.get(L[-1][1],[]) if q not in used]
            if not c: break
            L.append(c[0]); used.add(c[0])
        p=np.array([q[0] for q in L]); sz=np.ptp(p,0); info.append((len(L),sz.round(2).tolist()))
        if sz[1]<.4 and sz[0]<.4 and len(L)>3:
            b=len(V); V+=[tuple(q) for q in p]+[tuple(p.mean(0))]; F+=[(0,dark,[(b+(i+1)%len(L),0,0),(b+i,0,0),(b+len(L),0,0)]) for i in range(len(L))]
    P=np.array([o['V'][q[0]] for s in al for q in s[2]]); c=(P.min(0)+P.max(0))/2; sd=1 if c[2]>0 else -1; k=1+.05/np.ptp(P,0)
    b=len(V); V+=[(c[0]+(v[0]-c[0])*k[0],c[1]+(v[1]-c[1])*k[1],v[2]-sd*.05) for v in o['V']]; F+=[(0,lin,[(b+q[0],0,0) for q in s]) for fl,mt,s in al]+[(0,lin,[(b+q[0],0,0) for q in s[::-1]]) for fl,mt,s in al]
    out.append(dict(o,V=V,S=F,tex='')); print(o['name'],info)
# nose gear doors: a white rim behind the edges closes the joint
wh=mat((228,228,228))
for n_ in ('lgdoor.left.front.001','lgdoor.right.front.001'):
    al=[s for q in objs if q['name']==n_ for s in q['S']]; o=next(q for q in objs if q['name']==n_); P=np.array([o['V'][q[0]] for s in al for q in s[2]]); lo,hi=P.min(0),P.max(0); c=(lo+hi)/2; k=1+np.array([.02,.0,.0])/np.ptp(P,0); sd=1 if c[2]>0 else -1
    V=[(c[0]+(v[0]-c[0])*k[0],v[1]+.03+.07*(abs(v[2])/hi.__getitem__(2) if sd>0 else abs(v[2]/lo[2])),v[2]+sd*.03*(abs(v[2])>.2)) for v in o['V']]; out.append(dict(o,V=V,S=[(0x20,wh,s) for fl,mt,s in al],tex=''))
with open(sys.argv[1],'w') as g:
    g.write('AC3Db\n')
    for i,c in enumerate(mats): g.write('MATERIAL "m%d" rgb %.4f %.4f %.4f  amb 0.2 0.2 0.2  emis 0 0 0  spec 0.5 0.5 0.5  shi 10  trans 0\n'%((i,)+tuple(c)))
    g.write(f'OBJECT world\nkids {sum(1 for o in out if o["S"])}\n')
    for o in out:
        if not o['S']: continue
        ids=sorted({q[0] for s in o['S'] for q in s[2]}); mp={i:j for j,i in enumerate(ids)}
        g.write('OBJECT poly\nname "%s"\n'%o['name']); 
        if o['tex']: g.write('texture "%s"\n'%o['tex'])
        g.write('crease %g\nnumvert %d\n'%(o['crease'],len(ids))); g.writelines('%.5f %.5f %.5f\n'%tuple(o['V'][i]) for i in ids); g.write('numsurf %d\n'%len(o['S']))
        for fl,mt,s in o['S']: g.write('SURF 0x%X\nmat %d\nrefs %d\n'%(fl,mt,len(s))); g.writelines('%d %.6f %.6f\n'%(mp[a],b,c) for a,b,c in s)
        g.write('kids 0\n')
