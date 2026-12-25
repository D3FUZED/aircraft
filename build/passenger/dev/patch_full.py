s=open('full.py').read()
def rep(a,b,n=1):
    global s
    assert s.count(a)>=1,a[:80]; s=s.replace(a,b) if n==0 else s.replace(a,b,n)
rep("from acn import parse\n","from acn import parse\nimport cfgs, moves\n")
rep("CFG=json.load(open(HERE+'/types.json'))","CFG=cfgs.load()")
rep("P=[];F=[] # F: (ids(3), uv(3), tex or None, swatch, group, twosided, crease, name)\n","""# channels: G gear (0 down, 1 up), L and R passenger doors, C cargo doors (0 closed, 1 open)
BIND=[[a,b,c] for a,b,c in C.get('bind',[])]+[[v['xml'][0],'door:'+d,[[0,0],[1,v['xml'][1]]]] for d,v in DOORS.items() if 'xml' in v]+[
 [r'gear/gear(\\[\\d+\\])?/position-norm','G',[[0,1],[1,0]]],[r'(?i)gear.*door|door.*gear','G',[[0,0],[.14,1],[.86,1],[1,0]]]]
MV=[] # moving objects: channel, steps (centres still in source metres), vertex range, name
unbound={}
""")
rep("    objs,mats=parse(ROOT+b['file']); off=b.get('offset',[0,0,0])","    objs,mats=parse(ROOT+b['file']); off=b.get('offset',[0,0,0]); anims=[a for x in b.get('xml',[]) for a in moves.read(ROOT+x)]")
rep("sw=None\n        if re.search(C.get('asglass'","sw=None\n        st,un=moves.bound(anims,o,BIND,objs,lambda p:(p[0]+off[0],p[2]+off[1],-p[1]+off[2])) if anims else ([],[])\n        if re.search(C.get('asglass'")
rep("        base=len(verts); verts+=","""        base=len(verts); chs=sorted({c for c,_ in st if not c.startswith('door:')})
        if grp.startswith('door:'): MV.append((grp,[x for c,x in st if c==grp],base,base+len(o['V']),n))
        elif chs:
            grp='move:%d'%len(MV); MV.append(('G',[x for c,x in st if c=='G'],base,base+len(o['V']),n))
        elif grp=='gear': unbound.setdefault('; '.join(sorted(set(un))) or 'no animation',[]).append(n); grp='fixed' if not re.search(C.get('stay','(?i)bay|ww$|well|ring'),n) else 'body'
        verts+=""")
a=s.index("V=np.array(verts,float); FI="); b=s.index("# ---- drop what can never be seen")
s=s[:a]+'''print('gear parts without movement:',{k:v[:12] for k,v in unbound.items()})
V=np.array(verts,float); FI=np.array([f[0] for f in faces]); isg=lambda g:g=='fixed' or g.startswith('move:')
SX=C.get('scaleLength',1); used=np.unique(FI)
# the parked pose of the moving parts decides where the ground is
W0=V.copy()
def ac_steps(st): return [dict(s,a=[s['a'][2],s['a'][1],-s['a'][0]]) for s in st] # page axis -> source axis
for ch,st,i0,i1,n in MV:
    if st: M=moves.mat(ac_steps(st),0); W0[i0:i1]=V[i0:i1]@M[:3,:3].T+M[:3,3]
mid=(V[used,0].min()+V[used,0].max())/2; g=[i for f in faces if isg(f[4]) for i in f[0]]; y0=W0[g,1].min() if g else V[used,1].min()
top=V[used,1].max()-y0; SET=max(0,min(.6,top-C['realHeight'])) if C.get('realHeight') else 0 # the models hang on unloaded legs: the body comes down to its real parked height
ident=[]
def page(p): return np.stack([-p[...,2],p[...,1]-y0-SET,p[...,0]-mid],-1)
grd=np.zeros(len(V),bool); grd[np.array(g,int)]=True if g else False
low=W0[:,1]-y0; V=page(V); V[grd,1]+=(SET*(1-np.clip((low-1.25)/.8,0,1)))[grd]
for q in MV:
    for x in q[1]: c=x['c']; x['c']=[round(float(v),4) for v in page(np.array(c,float))]
print(tid,'faces',len(faces),'len %.2f span %.2f'%(np.ptp(V[used,2]),np.ptp(V[used,0])),'settled %.2f'%SET)
# ---- doors cut out of the skin, for models without door parts
CUT=C.get('cuts',{}); nose=V[used,2].min(); cutinfo={}
def lerp(a,b,t): return (a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t)
if CUT:
    VL=[v for v in V]; new=[]
    planes={}
    for d,c in CUT.items():
        z0,z1=c['z'][0]+nose,c['z'][1]+nose; y0_,y1_=c['y']; r=c.get('r',.12); belly=c.get('face')=='belly'; q=.707106781; k=r*(2-1.414213562)
        P_=[((0,1),-z0),((0,-1),z1),((1,0),-y0_),((-1,0),y1_)]; m=lambda sy,sz,yy,zz:((sy*q,sz*q),-(sy*yy+sz*zz)*q-k/q*.5)
        P_+=[m(1,1,y0_,z0),m(1,-1,y0_,z1),m(-1,1,y1_,z0),m(-1,-1,y1_,z1)] if r else []; planes[d]=(P_,c)
    pc=re.compile(C.get('cutfrom','.'))
    def split(poly,pl,ax): # poly: list of (xyz, uv). returns inside, outside
        (ny,nz),o=pl; h=[p[0][ax]*ny+p[0][2]*nz+o for p in poly]; I=[];O=[]
        for i in range(len(poly)):
            a,b=poly[i],poly[(i+1)%len(poly)]; ha,hb=h[i],h[(i+1)%len(poly)]
            (I if ha>=0 else O).append(a)
            if (ha>=0)!=(hb>=0):
                if tuple(a[0])<tuple(b[0]): x=lerp(a,b,ha/(ha-hb))
                else: x=lerp(b,a,hb/(hb-ha))
                I.append(x); O.append(x)
        return I,O
    for f in faces:
        if not(f[4]=='body' and f[2] in C['main'] and pc.search(f[7])): new.append(f); continue
        polys=[[(V[i],np.array(u,float)) for i,u in zip(f[0],f[1])]]; done=False; hit=False
        for d,(P_,c) in planes.items():
            ax=0 if c.get('face')=='belly' else 1; nxt=[]
            for poly in polys:
                pp=np.array([p[0] for p in poly]); 
                if ax==1 and (pp[:,0].mean()*c['side']<.4): nxt.append(poly); continue
                n=np.cross(pp[1]-pp[0],pp[2]-pp[0]); n/=max(1e-12,np.linalg.norm(n))
                if (abs(n[0])<.2 if ax==1 else n[1]>-.2): nxt.append(poly); continue
                if any(max(p[0][ax]*pl[0][0]+p[0][2]*pl[0][1]+pl[1] for p in poly)<=0 for pl in P_): nxt.append(poly); continue
                I=poly
                for pl in P_:
                    if len(I)<3: break
                    I,O=split(I,pl,ax)
                    if len(O)>=3: nxt.append(O)
                hit=True
                if len(I)>=3:
                    b_=[len(VL)+i for i in range(len(I))]; VL+=[p[0] for p in I]; cutinfo.setdefault(d,[])
                    for k_ in range(1,len(I)-1): new.append(([b_[0],b_[k_],b_[k_+1]],[tuple(I[0][1]),tuple(I[k_][1]),tuple(I[k_+1][1])],f[2],f[3],'door:'+d,f[5],f[6],f[7])); cutinfo[d].append(len(new)-1)
            polys=nxt
        if not hit: new.append(f); continue
        for poly in polys:
            b_=[len(VL)+i for i in range(len(poly))]; VL+=[p[0] for p in poly]
            for k_ in range(1,len(poly)-1): new.append(([b_[0],b_[k_],b_[k_+1]],[tuple(poly[0][1]),tuple(poly[k_][1]),tuple(poly[k_+1][1])],f[2],f[3],'body',f[5],f[6],f[7]))
    faces=new; lin=swatch([186,184,178]); edg=swatch([120,122,124])
    for d,L_ in cutinfo.items(): # the inside of the door and its edge
        c=CUT[d]; cnt={}; k3=lambda p:tuple(np.round(p,4)); off=np.array([0,.1,0]) if c.get('face')=='belly' else np.array([-.1*c['side'],0,0]); w=[]
        for i in L_:
            p=[VL[j] for j in faces[i][0]]; w.append((p[0]+off,p[2]+off,p[1]+off,lin))
            for a in range(3):
                e=(k3(p[a]),k3(p[(a+1)%3]))
                if e[::-1] in cnt: cnt.pop(e[::-1])
                else: cnt[e]=(p[a],p[(a+1)%3])
        for a,b in cnt.values(): w+=[(a,a+off,b+off,edg),(a,b+off,b,edg)]
        for a,b,c_,sw in w: j=len(VL); VL+=[a,b,c_]; faces.append(([j,j+1,j+2],[(0,0)]*3,None,sw,'door:'+d,False,30,'cutdoor'))
        DOORS[d]=dict(parts='$^',kind=c['kind'],move=c.get('move'),side=c.get('side',0))
    V=np.array(VL); print('cut doors',{d:len(l) for d,l in cutinfo.items()},'missing',[d for d in CUT if d not in cutinfo])
FI=np.array([f[0] for f in faces]); used=np.unique(FI)
# ---- dark space above gear doors where the model has none: boxes given as x, z (from the nose) and y ranges
for w in C.get('wells',[]):
    x0,x1=w['x']; z0,z1=w['z'][0]+nose,w['z'][1]+nose; ya,yb=w['y']; sw=swatch(w.get('c',[58,60,62])); b_=len(V); V=np.concatenate([V,[(x,y,z) for y in(ya,yb) for z in(z0,z1) for x in(x0,x1)]])
    for q in ((4,5,7,6),(0,1,5,4),(2,6,7,3),(0,4,6,2),(1,3,7,5)):
        for t in ((q[0],q[1],q[2]),(q[0],q[2],q[3])):
            p=[V[b_+i] for i in t]; n=np.cross(p[1]-p[0],p[2]-p[0]); cc=np.array([(x0+x1)/2,(ya+yb)/2,(z0+z1)/2])
            if np.dot(n,cc-sum(p)/3)<0: t=t[::-1]
            faces.append(([b_+i for i in t],[(0,0)]*3,None,sw,'well',False,30,'well'))
FI=np.array([f[0] for f in faces])
'''+s[b:]
rep("bvh=BVHTree.FromPolygons([tuple(v) for v in V],[f[0] for f,k in zip(faces,ok) if k])","mover=lambda g:g.startswith('door') or isg(g)\nbvh=BVHTree.FromPolygons([tuple(v) for v in V],[f[0] for f,k in zip(faces,ok) if k and not mover(f[4])]); OWN={}\nfor g_ in {f[4] for f in faces if isg(f[4])}: OWN[g_]=BVHTree.FromPolygons([tuple(v) for v in V],[f[0] for f,k in zip(faces,ok) if k and f[4]==g_])")
rep("def seen(p,n,need):\n    hit=0","def seen(p,n,need,bvh=bvh):\n    hit=0")
rep("    front=f[4].startswith('door') or any(seen(tuple(p+n*.004),n,need) for p in pts)","    own=OWN.get(f[4],bvh); front=f[4].startswith('door') or f[4]=='well' or any(seen(tuple(p+n*.004),n,need,own) for p in pts)")
rep("any(seen(tuple(p-n*.004),-n,need+2) for p in pts)","any(seen(tuple(p-n*.004),-n,need+2,own) for p in pts)")
rep("if s['kind']=='gear'","if isg(s['kind'])")
rep("    if s['cen']>.8 and s['up']<.75:","    if s['kind']=='body' and s['cen']>.8 and s['up']<.75:")
# doors: which side, how they move
a=s.index("\ninfo={}\n")+1; b=s.index("extra=[]\n"); 
s=s[:a]+'''info={}; PARTS=[]
def analytic(v,lo,hi_,side): # a door without its own animation: hinge from its box
    m=v['move']; out=side*max(abs(lo[0]),abs(hi_[0])); a_=m.get('angle',0)
    if v['kind']=='slide': return [dict(k='t',c=[0,0,0],a=[side,0,0],v=[[0,0],[.45,m['out']],[1,m['out']]]),dict(k='t',c=[0,0,0],a=[0,0,-1],v=[[0,0],[.3,0],[1,m['fwd']]])]
    if v['kind']=='cargo': return [dict(k='r',c=[round(out,3),round(hi_[1],3),0],a=[0,0,1],v=[[0,0],[1,a_*side]])]
    if v['kind']=='stairs': return [dict(k='r',c=[round(side*min(abs(lo[0]),abs(hi_[0])),3),round(lo[1],3),0],a=[0,0,1],v=[[0,0],[1,-a_*side]])]
    return [dict(k='r',c=[round(out+side*.07,3),0,round(lo[2]-.03,3)],a=[0,1,0],v=[[0,0],[1,a_ if a_*side>0 else -a_]])]
'''+s[b:]
rep("side=1 if q[:,0].mean()>0 else -1\n    info[d]=dict(lo=lo.round(3).tolist(),hi=hi_.round(3).tolist(),side=side,kind=v['kind'],move=v['move'])","side=1 if q[:,0].mean()>0 else -1\n    info[d]=dict(lo=lo.round(3).tolist(),hi=hi_.round(3).tolist(),side=side,kind=v['kind'])\n    st=next((x[1] for x in MV if x[0]=='door:'+d and x[1]),None); PARTS.append(dict(name=d,ch='C' if v['kind']=='cargo' and not v.get('ch') else v.get('ch') or ('L' if side<0 else 'R'),steps=st or analytic(v,lo,hi_,side)))")
rep("if f[4]!='body': continue\n        p=V[f[0]]","if f[4] not in('body',): continue\n        p=V[f[0]]")
rep("dn=list(DOORS); names={}\n",'''dn=list(DOORS); names={}
# ---- moving gear parts that move alike become one part
GP=[]; pof={}
for k_,(ch,st,i0,i1,n) in enumerate(MV):
    if ch!='G': continue
    q=V[i0:i1]; cr=np.array([[x,y,z,1] for x in(q[:,0].min(),q[:,0].max()) for y in(q[:,1].min(),q[:,1].max()) for z in(q[:,2].min(),q[:,2].max())]); Ms=[moves.mat(st,u) for u in np.linspace(0,1,17)]; door=bool(re.search(C.get('showUp','(?i)door'),n)); hit=None
    for j,g_ in enumerate(GP):
        if g_['door']==door and max(np.abs(cr@(a-b).T).max() for a,b in zip(Ms,g_['M']))<.006: hit=j; break
    if hit is None: hit=len(GP); GP.append(dict(M=Ms,door=door,steps=st,names=[]))
    GP[hit]['names'].append(n); pof['move:%d'%k_]=len(PARTS)+hit
for g_ in GP: PARTS.append(dict(name=g_['names'][0],ch='G',steps=g_['steps'],**({} if g_['door'] else dict(hide=1))))
if any(f[4]=='fixed' for f in fa): pof['fixed']=len(PARTS); PARTS.append(dict(name='fixed gear',ch='G',steps=[],hide=1))
print('moving parts',len(PARTS),[(p['name'],p['ch'],len(p['steps'])) for p in PARTS])
''')
rep("    if f[4].startswith('door:'): p=dn.index(f[4][5:])\n","    if f[4].startswith('door:'): p=dn.index(f[4][5:])\n    if isg(f[4]): p=pof[f[4]]\n")
rep("(('body',lambda g:g=='body'),('gear',lambda g:g=='gear'),('door',lambda g:g.startswith('door')),('box',lambda g:g=='box'))","(('body',lambda g:g in('body','well')),('move',mover),('box',lambda g:g=='box'))")
rep("doors=[dict(name=d,**info[d]) for d in dn]","doors=[dict(name=d,**info[d]) for d in dn],moves=PARTS,settled=SET")
rep("K=np.array([0 if f[4]=='body' else 1 if f[4].startswith('door') else 2 for f in fa if f[2]])","K=np.array([0 if f[4]=='body' else 1 if f[4].startswith('door') else 2 for f in fa if f[2]])")
rep("(-c[2],c[1]-y0,c[0]-mid,s[1],s[0])","(-c[2],c[1]-y0-SET,c[0]-mid,s[1],s[0])")
rep("ground=float(y0)","ground=float(y0+SET)")
open('full.py','w').write(s)