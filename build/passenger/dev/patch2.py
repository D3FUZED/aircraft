s=open('full.py').read()
def R(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:80]); s=s.replace(a,b)
# 1. smooth normals survive the cutting
R("def lerp(a,b,t): return (a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t)","def lerp(a,b,t): return tuple(x+(y-x)*t for x,y in zip(a,b))\nNOR={} # face -> normals of its corners, for skin that was cut")
R("    pc=re.compile(C.get('cutfrom','.'))\n","""    pc=re.compile(C.get('cutfrom','.')); NK={}; nk=lambda p:tuple(np.round(p,3))
    for f in faces:
        if f[4]=='body' and f[2] in C['main'] and pc.search(f[7]):
            p=V[list(f[0])]; n=np.cross(p[1]-p[0],p[2]-p[0]); l=np.linalg.norm(n)
            if l<1e-9: continue
            for a in range(3):
                e,g_=p[(a+1)%3]-p[a],p[(a+2)%3]-p[a]; w=math.acos(max(-1,min(1,float(np.dot(e,g_)/max(1e-12,np.linalg.norm(e)*np.linalg.norm(g_)))))); k=nk(p[a]); NK[k]=NK.get(k,0)+n/l*w
    def nof(i,n):
        q=NK.get(nk(V[i])); 
        if q is None: return n
        q=q/max(1e-9,np.linalg.norm(q)); return q if np.dot(q,n)>.75 else n
""")
R("        polys=[[(V[i],np.array(u,float)) for i,u in zip(f[0],f[1])]]; done=False; hit=False","        p_=V[list(f[0])]; n_=np.cross(p_[1]-p_[0],p_[2]-p_[0]); n_=n_/max(1e-12,np.linalg.norm(n_)); polys=[[(V[i],np.array(u,float),nof(i,n_)) for i,u in zip(f[0],f[1])]]; hit=False")
R("f[2],f[3],'door:'+d,f[5],f[6],f[7])); cutinfo[d].append(len(new)-1)","f[2],f[3],'door:'+d,f[5],f[6],f[7])); cutinfo[d].append(len(new)-1); NOR[len(new)-1]=(I[0][2],I[k_][2],I[k_+1][2])")
R("tuple(poly[k_+1][1])],f[2],f[3],'body',f[5],f[6],f[7]))","tuple(poly[k_+1][1])],f[2],f[3],'body',f[5],f[6],f[7])); NOR[len(new)-1]=(poly[0][2],poly[k_][2],poly[k_+1][2])")
# 2. those normals reach the output; corners of the cut are locked against simplification
R("    for i,f in enumerate(sel): at.data[i].value=f[11]\n","    a2=me.attributes.new('src','INT','FACE')\n    for i,f in enumerate(sel): at.data[i].value=f[11]; a2.data[i].value=i\n")
R("P=[];N=[];U=[];T=[]; ul=me.uv_layers['u'].data; pa=me.attributes['part'].data;","P=[];N=[];U=[];T=[]; ul=me.uv_layers['u'].data; pa=me.attributes['part'].data; sr=me.attributes['src'].data;")
R("        for l,v in zip(t.loops,t.vertices): P.append(co[v].co[:]); N.append(cn[l].vector[:]);","""        f=sel[sr[t.polygon_index].value]; ov=NOR.get(f[7]) if f[7]>=0 else None
        if ov: q_=[V[i] for i in faces[f[7]][0]]
        for l,v in zip(t.loops,t.vertices): P.append(co[v].co[:]); nn_=cn[l].vector[:]; nn_=nn_ if not ov else tuple(ov[int(np.argmin([((q-np.array(co[v].co))**2).sum() for q in q_]))]*(-1 if f[8] else 1)); N.append(nn_);""")
R("    for k_,ty in (('P','<f4'),('N','<f4'),('U','<f4'),('T','u1'),('I','<u4')):","    r['L']=np.array([tuple(p) in LOCK for p in np.round(r['P'],2)],'u1')\n    for k_,ty in (('P','<f4'),('N','<f4'),('U','<f4'),('T','u1'),('L','u1'),('I','<u4')):")
R("info={}; PARTS=[]\n","info={}; PARTS=[]; LOCK=set()\n")
R("    if not E: print('no hole found for',d); \n","    if not E: print('no hole found for',d); \n    if d in CUT:\n        for e in E: LOCK|={tuple(np.round(p,2)) for p in e}\n")
# 3. dark panes a little behind the skin, where the skin has holes at the windows
a=s.index("    if C.get('paneHoles'):"); b=s.index("    print('windows'",a)
s=s[:a]+"    faces=[f for f in faces if not pr.search(f[7])]\n"+s[b:]
R("print('gear parts without movement:'","""if C.get('paneHoles') and panes_:
    bf=[f[0] for f in faces if f[4]=='body' and f[2] in C['main']]; bv_=BVHTree.FromPolygons([tuple(v) for v in verts],bf); sw=swatch([30,35,42]); n0_=len(faces)
    for c,z in panes_:
        sd=1 if c[2]>0 else -1; q=[]
        for ax,ay in ((-1,-1),(1,-1),(1,1),(-1,1)):
            x,y=c[0]+ax*z[0]*.5,c[1]+ay*z[1]*.5; hs=[bv_.ray_cast((x+dx,y+dy,sd*9),(0,0,-sd),9)[0] for dx in(-.03,0,.03) for dy in(-.03,0,.03)]; hs=[abs(h[2]) for h in hs if h]; q.append((x,y,sd*(max(hs)-.045) if hs else None))
        if any(p[2] is None for p in q): continue
        b_=len(verts); verts+=q; o=(0,1,2,3) if sd>0 else (0,3,2,1)
        for t in ((o[0],o[1],o[2]),(o[0],o[2],o[3])): faces.append(([b_+i for i in t],[(0,0)]*3,None,sw,'body',True,30,'windowback'))
    print('panes behind the skin',(len(faces)-n0_)//2)
print('gear parts without movement:'""")
R("json.dump(dict(panes=PN,","json.dump(dict(cuts={d:dict(z=[c['z'][0]+float(nose),c['z'][1]+float(nose)],y=c['y'],r=c.get('r',.12),side=c.get('side',0),face=c.get('face','side')) for d,c in CUT.items()},panes=PN,")
open('full.py','w').write(s)
s=open('build4.mjs').read()
R("T:j(Uint8Array,a.T,b.T),I:","T:j(Uint8Array,a.T,b.T),L:j(Uint8Array,a.L,b.L),I:")
R("T:rd(`${d}/${n}.T`,Uint8Array),I:","T:rd(`${d}/${n}.T`,Uint8Array),L:rd(`${d}/${n}.L`,Uint8Array),I:")
R("const simp=(m,n,err,uw=UVW)=>{","const simp=(m,n,err,uw=UVW,lock=0)=>{")
R("[.25,.25,.25,uw,uw],null,","[.25,.25,.25,uw,uw],lock?m.L:null,")
R("[.02,.06,.25][l],isG(p)?6:UVW)) R.push(x);","[.02,.06,.25][l],isG(p)?6:UVW,l<2)) R.push(x);")
R("[.012,.04][l],UVW); I=new","[.012,.04][l],UVW,1); I=new"); R("else I=simp(m,LV[n][l],[.012,.04,.12][l],UVW); }","else I=simp(m,LV[n][l],[.012,.04,.12][l],UVW,l<2); }")
open('build4.mjs','w').write(s)
s=open('bake.py').read()
R("only=sys.argv[4:]\nPL=None\n","""def outline(a): # thin joint lines around doors that were cut out of the skin
    cu={d:c for d,c in L.get('cuts',{}).items() if C['cuts'][d].get('line',1)}
    if not cu: return a
    if 'q' not in OCK:
        D=dict(np.load(ld+'/tri.npz')); m_=np.array([s['tex'] in C['main'] for s in L['isl']])[D['I']]&(D['K']<2); c3=D['P'].mean(1); sel=np.zeros(len(c3),bool)
        for c in cu.values(): sel|=m_&(D['P'][:,:,2].max(1)>c['z'][0]-.1)&(D['P'][:,:,2].min(1)<c['z'][1]+.1)
        OCK['q']=lay(D,sel)
    P,N,ok=OCK['q']; a=np.asarray(a).astype('f4'); w=C.get('lineWidth',.018)
    for c in cu.values():
        b=c['face']=='belly'; u=P[...,0] if b else P[...,1]; m=ok&((N[...,1]<-.3) if b else ((P[...,0]*c['side']>.4)&(np.abs(N[...,0])>.2))); (z0,z1),(y0,y1),r=c['z'],c['y'],c['r']
        d=np.hypot(np.maximum(np.abs(P[...,2]-(z0+z1)/2)-(z1-z0)/2+r,0),np.maximum(np.abs(u-(y0+y1)/2)-(y1-y0)/2+r,0))-r; d=np.where((np.abs(P[...,2]-(z0+z1)/2)<(z1-z0)/2-r)&(np.abs(u-(y0+y1)/2)<(y1-y0)/2-r),np.maximum(np.abs(P[...,2]-(z0+z1)/2)-(z1-z0)/2,np.abs(u-(y0+y1)/2)-(y1-y0)/2),d)
        t=np.where(m,(1.4-np.abs(d)/w).clip(0,1)*.5,0)[...,None]; lum=a.mean(-1,keepdims=True); a=a*(1-t)+np.where(lum>70,a*.35+20,a*.6+70)*t
    return a.round().clip(0,255).astype('u1')
OCK={}
only=sys.argv[4:]
PL=None
""")
R("    finish(a,liv,n)","    finish(outline(a),liv,n)")
open('bake.py','w').write(s)
