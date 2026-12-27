# mkac.py <out>: tidy copy of a380.ac + trent900.ac -> xml/a388.ac. Same shapes and names; objects that are there twice go once, wheels and legs lose triangles
# (the shared budget must leave enough for the doors), faces whose picture coordinates are one point get that point's colour.
import sys,re; sys.path.insert(0,'/work/w4')
import numpy as np, bpy, bmesh; from PIL import Image; from acn import parse
R='/work/originals/lincolnworks-flightgear/a380-omega/Models/'; T={}; pic=lambda t:T.setdefault(t,np.asarray(Image.open(R+t).convert('RGB')))
objs=[]; mats=[]
for f in('a380.ac','trent900.ac'):
    o,m=parse(R+f); n=len(mats); mats+=[tuple(q[0]) for q in m]
    for q in o:
        q=dict(q,S=[(fl,mt+n,s) for fl,mt,s in q['S']]); objs.append(q)
SKIP=re.compile(r'^(static_disc|shadow|poly$|Box01|CompH|TurbineH|Stage\dH|Cylinder01|slat0\db|slot0|FanBack|cascade)')
seen=set(); keep=[]
for o in objs:
    if SKIP.search(o['name']) or not o['S']: continue
    V=np.array(o['V']); k=(o['name'],len(o['S']),tuple(V.mean(0).round(3)))
    if k in seen: print('twice',o['name']); continue
    seen.add(k); keep.append(o)
objs=keep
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
HEAVY=[(r'^[RL]Gear$',.17),(r'^[RL]2Gear$',.13),(r'^Left(Gear)BaseRod|^RightGearBaseRod',.075),(r'2GearBaseRod',.07),(r'GearCompressor$',.22),(r'Compressor1$',.12),(r'Compressor2$',.13),(r'^NGear$',.26),(r'^NGearStrut',.3)]
objs=[next((thin(o,r) for x,r in HEAVY if re.search(x,o['name'])),o) for o in objs]
# wheels: drawn anew with 14 corners from the source's size, place and picture (decimating the 1140-face pairs made them lumpy)
def wheels(o,n=14):
    V=np.array(o['V']); c=(V.min(0)+V.max(0))/2; R=np.ptp(V[:,0])/2; nose=o['name']=='NoseWheel'; yo=np.ptp(V[:,2])/2; rad=np.hypot(V[:,0]-c[0],V[:,1]-c[1]); yi=abs(V[:,2]-c[2])[rad>.9*R].min()-.02; w=yo-yi
    ku,kv,u0,v0=(.1356,.2721,.1148,.2434) if nose else (.1499,.2991,.1162,.7629); P=[]; S=[]; ru=mk_((30,30,32)); W2=[]; k=1/np.cos(np.pi/n); an=[2*np.pi*(i+.5)/n-np.pi/2 for i in range(n)]
    for s in(-1,1):
        def ring(y,r): b=len(P); P.extend((c[0]+r*np.cos(a),c[1]+r*np.sin(a),c[2]+s*y) for a in an); return b
        def tex(i): p=P[i]; return (i,u0+ku*(p[0]-c[0]),v0-kv*(p[1]-c[1])*-1 if 0 else v0-kv*(-(p[1]-c[1])))
        a=ring(yi+.18*w,R*k); b=ring(yo-.2*w,R*k); d=ring(yo,.78*R*k); e=ring(yo-.05*w,.5*R); 
        m=len(P); P.append((c[0],c[1],c[2]+s*(yo-.24*w))); q=len(P); P.append((c[0],c[1],c[2]+s*yi))
        def band(x,y,t):
            for i in range(n):
                j=(i+1)%n; f=(x+i,x+j,y+j,y+i); f=f if s<0 else f[::-1]; (S if t else W2).append((0,0 if t else ru,[tex(z) if t else (z,0,0) for z in f]))
        band(b,a,0) if 0 else band(a,b,0); band(b,d,1); band(d,e,1)
        for i in range(n):
            j=(i+1)%n; f=(e+i,e+j,m); f=f if s<0 else f[::-1]; S.append((0,0,[tex(z) for z in f])); f=(a+j,a+i,q); f=f if s<0 else f[::-1]; W2.append((0,ru,[(z,0,0) for z in f]))
    return [dict(o,V=P,S=S),dict(o,V=P,S=W2,tex='')]
def mk_(c): mats.append(tuple(v/255 for v in c)); return len(mats)-1
def cutlong(o,planes): # long skin panels in pieces: (axis, value, x range). So only the hidden part under the wing-body fairing is thrown away, and door openings find clean edges
    V=list(o['V']); at={}; S=[(fl,mt,list(s)) for fl,mt,s in o['S']]; n0=len(S)
    for ax,val,x0,x1 in planes:
        def pt(a,b):
            p,q=(a,b) if a[0]<b[0] else (b,a); k=(p[0],q[0],ax,val); t=(val-V[p[0]][ax])/(V[q[0]][ax]-V[p[0]][ax])
            if k not in at: at[k]=len(V); V.append(tuple(V[p[0]][i]+(V[q[0]][i]-V[p[0]][i])*t for i in range(3)))
            return (at[k],p[1]+(q[1]-p[1])*t,p[2]+(q[2]-p[2])*t)
        nx=[]
        for fl,mt,poly in S:
            xs=[V[p[0]][0] for p in poly]; h=[V[p[0]][ax]-val for p in poly]
            if min(h)>-1e-3 or max(h)<1e-3 or max(xs)<x0 or min(xs)>x1: nx.append((fl,mt,poly)); continue
            A=[];B=[]
            for i in range(len(poly)):
                p_,q_=poly[i],poly[(i+1)%len(poly)]; ha,hb=h[i],h[(i+1)%len(poly)]
                if ha>=-1e-3: A.append(p_)
                if ha<=1e-3: B.append(p_)
                if (ha>1e-3 and hb<-1e-3) or (ha<-1e-3 and hb>1e-3): m=pt(p_,q_); A.append(m); B.append(m)
            nx+=[(fl,mt,q) for q in(A,B) if len(q)>2]
        S=nx
    print('panels',o['name'],n0,'->',len(S)); return dict(o,V=V,S=S)
import json; CUTS=json.load(open('/work/w4/cfg/a388.json'))['cuts']
planes=[(0,x,0,99) for x in np.arange(21.5,57,.5) if not any(c['z'][0]+7.2<x<c['z'][1]+7.4 for c in CUTS.values())]
for c in CUTS.values():
    for y in(c['y'][0]-.05,c['y'][1]+.05): planes.append((1,y-.09,c['z'][0]+7.3-.2,c['z'][1]+7.3+.2))
planes+=[(1,y,22,55) for y in (4.4,4.6,4.75,5.05,5.2,5.4)]
from mathutils.bvhtree import BVHTree; from mathutils import Vector
def tuck(o,f): # the skin goes a little deeper where the fairing lies on it, so that it does not poke through
    F=[[q[0] for q in s] for _,_,s in f['S']]; bv=BVHTree.FromPolygons([tuple(v) for v in f['V']],F); V=list(o['V']); n=0
    cnt={}; k=lambda i:tuple(np.round(f['V'][i],3))
    for q in F:
        for i in range(len(q)): e=frozenset((k(q[i]),k(q[(i+1)%len(q)]))); cnt[e]=cnt.get(e,0)+1
    rim=[tuple(e) for e in cnt if cnt[e]==1 and len(e)==2]
    A=np.array([e[0] for e in rim]); B=np.array([e[1] for e in rim])-A; L2=(B*B).sum(1).clip(1e-9)
    for i,v in enumerate(V):
        if not 22<v[0]<56 or v[1]>5.6: continue
        p,nn,_,d=bv.find_nearest(Vector(v))
        if d is None or d>.12: continue
        q=np.array(v); t=(((q-A)*B).sum(1)/L2).clip(0,1); r=np.linalg.norm(A+B*t[:,None]-q,axis=1).min()
        if r<.12: continue
        out=Vector((0,(v[1]-4.8)*.0,v[2])); out=nn if nn.dot(Vector((0,v[1]-6.,v[2])))>0 else -nn
        w=min(1,(r-.12)/.4); g=(Vector(v)-p).dot(out); V[i]=tuple(p+out*(g*(1-w)-.07*w) if g>-.07 else Vector(v)); n+=1
    print('tucked',n); return dict(o,V=V)
def recap(f,fus): # front and rear end of the wing-body fairing: the source's long triangles fold in and out of the skin like a fan; drawn anew as a smooth run-out on the skin, inside the same outline
    V=np.array(f['V']); FV=[tuple(v) for v in fus['V']]; bv=BVHTree.FromPolygons(FV,[[q[0] for q in s] for _,_,s in fus['S']]); YC=4.7; keepS=list(f['S']); newV=list(f['V']); add=[]
    uvm={}
    for sd in(1,-1):
        P=[];U=[]
        for _,_,S in f['S']:
            p=V[[q[0] for q in S]]
            if p[:,2].mean()*sd>1.5: P+=[[a[0],a[1],1] for a in p]; U+=[q[1:] for q in S]
        P,U=np.array(P),np.array(U); m=np.ones(len(P),bool)
        for _ in range(8): K=np.linalg.lstsq(P[m],U[m],rcond=None)[0]; e=np.abs(P@K-U).max(1); m=e<max(.002,np.median(e)*3)
        uvm[sd]=K; print('fairing picture',sd,K.T.round(5).tolist(),m.mean().round(2))
    def rf(x,th,sd):
        h=bv.ray_cast(Vector((x,YC,0)),Vector((0,np.sin(th),np.cos(th)*sd)),9)[0]; return None if h is None else float(np.hypot(h[1]-YC,h[2]))
    for xr,di in((51.13,1),(25.16,-1)):
        old=[S for S in keepS if (V[[q[0] for q in S[2]],0]*di).min()>xr*di-.06]; ids=sorted({q[0] for S in old for q in S[2]}); keepS=[S for S in keepS if not any(S is o_ for o_ in old)]
        for sd in(1,-1):
            pt=[i for i in ids if V[i,2]*sd>-.01]; th=lambda i:np.arctan2(V[i,1]-YC,V[i,2]*sd); A={round(th(i),3):i for i in pt if abs(V[i,0]-xr)<.06}; B=sorted((th(i),V[i,0]) for i in pt if abs(V[i,0]-xr)>=.06)
            At=sorted(A); mx=max(At); bt=[b[0] for b in B]+[mx]; bx=[b[1] for b in B]+[xr]; T_=[0,.15,.32,.5,.68,.85,1]; rows=[]
            for a in At:
                i=A[a]; t0=th(i); rA=np.hypot(V[i,1]-YC,V[i,2]); h0=rA-(rf(V[i,0],t0,sd) or rA); xe=float(np.interp(t0,bt,bx)); r_=[]
                for t in T_:
                    if t==0: x,r=V[i,0],rA
                    else: x=V[i,0]+(xe-V[i,0])*t; q=rf(x,t0,sd); r=(q if q else rA)+(max(h0,0)*(1-t)**1.4+(.014 if t<1 else -.012))
                    newV.append((x,YC+r*np.sin(t0),sd*r*np.cos(t0))); K=uvm[sd]; r_.append((len(newV)-1,*(np.array([x,YC+r*np.sin(t0),1])@K)))
                rows.append(r_)
            for a,b in zip(rows,rows[1:]):
                for k in range(len(T_)-1):
                    q=[a[k],b[k],b[k+1],a[k+1]]; p=np.array([newV[z[0]] for z in q]); n=np.cross(p[2]-p[0],p[3]-p[1])
                    if np.linalg.norm(n)<1e-6: continue
                    if np.dot(n,p.mean(0)-np.array([p[:,0].mean(),YC,0]))<0: q=q[::-1]
                    for t in((q[0],q[1],q[2]),(q[0],q[2],q[3])):
                        if len({z[0] for z in t})==3: add.append((old[0][0],old[0][1],list(t)))
        print('fairing end',xr,len(old),'->',len(add))
    return dict(f,V=newV,S=keepS+add)
FAIR=recap(next(o for o in objs if o['name']=='bodyfairing'),next(o for o in objs if o['name']=='fuselage_')); objs=[FAIR if o['name']=='bodyfairing' else o for o in objs]
objs=[q for o in objs for q in (wheels(o) if 'Wheel' in o['name'] else [tuck(cutlong(o,planes),FAIR)] if o['name']=='fuselage_' else [o])]
mk={}
def mat(c):
    c=tuple(int(round(v/4)*4) for v in c)
    if c not in mk: mk[c]=len(mats); mats.append(tuple(v/255 for v in c))
    return mk[c]
out=[]; from_={}
for o in objs:
    t=o['tex'].split('/')[-1]
    if t not in('F-WWDD.png','wing.png','tail.png','landing-gears.png','extra.png','rr_fan.png'): out.append(o); continue
    img=pic({'F-WWDD.png':'Liveries/F-WWDD.png'}.get(t,t)); h,w=img.shape[:2]; A=[];B=[]
    for fl,mt,s in o['S']:
        u=np.array([(q[1],q[2]) for q in s])%1.0000001; ar=0
        for k in range(1,len(s)-1): a,b=u[k]-u[0],u[k+1]-u[0]; ar+=abs(a[0]*b[1]-a[1]*b[0])/2
        P=np.array([o['V'][q[0]] for q in s]); pa=sum(np.linalg.norm(np.cross(P[k]-P[0],P[k+1]-P[0]))/2 for k in range(1,len(s)-1))
        if len(s)>2 and t!='F-WWDD.png' and (ar<1e-10 or (pa>0 and (pa/ar)**.5>150)):
            uv=u.mean(0); y,x=int((1-uv[1])*h),int(uv[0]*w); c=img[max(0,y-1):y+2,max(0,x-1):x+2].reshape(-1,3).mean(0); B.append((fl,mat(c),s)); from_[o['name']]=from_.get(o['name'],0)+1
        else: A.append((fl,mt,s))
        if t=='F-WWDD.png' and pa>.001 and ar<1e-9: from_['!livery '+o['name']]=from_.get('!livery '+o['name'],0)+1
    out.append(dict(o,S=A))
    if B: out.append(dict(o,S=B,tex=''))
for o in out: # the fin gets its own name for the same picture, so that it can be packed apart from the fuselage
    if o['tex'].endswith('F-WWDD.png') and o['name'] in('vstab','lowerrudder','upperrudder'): o['tex']='livery_fin.png'
def seg(o): # the long swept wing becomes four pieces for packing (its picture has a lot of empty space round it)
    n=o['name']; y=[abs(v[2]) for v in o['V']]; c=(min(y)+max(y))/2
    return 'wing_e.png' if n in('bathtub',) else 'wing_f.png' if n.startswith('FTF') else 'wing_g.png' if re.match('gearbay|door\\dB',n) else 'wing_a.png' if c<11 else 'wing_b.png' if c<21 else 'wing_c.png' if c<27.3 else 'wing_d.png'
for o in out:
    if o['tex'].endswith('wing.png'): o['tex']=seg(o)
print('flat colours',len(mk),from_)
with open(sys.argv[1],'w') as g:
    g.write('AC3Db\n')
    for i,c in enumerate(mats): g.write('MATERIAL "m%d" rgb %.4f %.4f %.4f  amb 0.2 0.2 0.2  emis 0 0 0  spec 0.5 0.5 0.5  shi 10  trans 0\n'%((i,)+tuple(c)))
    g.write(f'OBJECT world\nkids {sum(1 for o in out if o["S"])}\n')
    for o in out:
        if not o['S']: continue
        ids=sorted({q[0] for s in o['S'] for q in s[2]}); mp={i:j for j,i in enumerate(ids)}
        g.write('OBJECT poly\nname "%s"\n'%o['name'])
        if o['tex']: g.write('texture "%s"\n'%o['tex'].split('/')[-1])
        g.write('crease %g\nnumvert %d\n'%(o['crease'],len(ids))); g.writelines('%.5f %.5f %.5f\n'%tuple(o['V'][i]) for i in ids); g.write('numsurf %d\n'%len(o['S']))
        for fl,mt,s in o['S']: g.write('SURF 0x%X\nmat %d\nrefs %d\n'%(fl,mt,len(s))); g.writelines('%d %.6f %.6f\n'%(mp[a],b,c) for a,b,c in s)
        g.write('kids 0\n')
print('triangles',sum(len(s)-2 for o in out for _,_,s in o['S']))
