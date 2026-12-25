FARSET=["Fin","Wing","Tailplane","Pod","Strut","MainLegs","NoseLeg","Exhaust","Spinner","Radar","Chin"] # labels 5.. for the far mesh in build.mjs
# Full FlightGear models (several .ac files, several textures) -> one light mesh with one image per livery.
# c208: made from dev/frt.py by dev/c208/mkfrt.py. New: doors with any convex outline (poly), hinge = front | bottom | top, thick, shared rooms with a section that follows the skin, seats
# freighters: copy of dev/full2.py. A cut may have kind 'main' (main cargo door, hinged at its top edge) and a 'deck' (a whole hold behind the door that containers roll into), see deckroom().
# usage: frt.py <type> <outdir>      reads types.json beside this file
import sys,os,re,json,math,random
HERE=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0,HERE) # copy of ../full.py for b763 with two additions, both marked NEW
import numpy as np, bpy, bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from PIL import Image, ImageDraw, ImageFilter
from acn import parse
import cfgs, moves
Image.MAX_IMAGE_PIXELS=None
CFG=cfgs.load(); tid,out=sys.argv[1:3]; C=CFG['types'][tid]; ROOT=CFG['root']
os.makedirs(out,exist_ok=True); W,H=2048,1024
rx=lambda k,d='$^': re.compile(C.get(k) or CFG['default'].get(k,d))
DROP,GEAR,GLASS,METAL,DARK=rx('drop'),rx('gear'),rx('glass'),rx('metal'),rx('dark'); DOORS=C.get('doors',{})
swatches={}
def swatch(c):
    return swatches.setdefault(tuple(int(round(v)) for v in c),len(swatches))
# ---- read
def cutx(x,z): # shorter or longer body made from the same model: the wing moves as one piece
    if 'cut' not in C: return x
    a,b=C['cut']; return x+float(np.interp(0,a,b)) if abs(z)>2.6 and x<12 else float(np.interp(x,a,b))
# channels: G gear (0 down, 1 up), L and R passenger doors, C cargo doors (0 closed, 1 open)
rp=lambda p: p if p.startswith('/') else HERE+'/'+p if p.startswith('xml/') else ROOT+p # own animation files live in xml/
BIND=[[a,b,c] for a,b,c in C.get('bind',[])]+[[v['xml'][0],'door:'+d,[[0,0],[1,v['xml'][1]]]] for d,v in DOORS.items() if 'xml' in v]+[
 [r'gear/gear(\[\d+\])?/position-norm','G',[[0,1],[1,0]]],[r'(?i)gear.*door|door.*gear','G',[[0,0],[.14,1],[.86,1],[1,0]]]]
MV=[] # moving objects: channel, steps (centres still in source metres), vertex range, name
unbound={}
faces=[]; verts=[]; alltex=set()
for b in C['bodies']:
    objs,mats=parse(rp(b['file'])); off=b.get('offset',[0,0,0]); anims=[a for x in b.get('xml',[]) for a in moves.read(rp(x))]; sx=C.get('scaleLength',1); keep=re.compile(b.get('only','.'))
    for rx_,L_ in C.get('split',{}).items(): # one object -> several, by connected pieces: {"^Gear$":[{"as":"LegL","box":[x0,x1,y0,y1,z0,z1]}]}, box in FlightGear metres
        for o in [o for o in objs if re.search(rx_,o['name']) and o['V']]:
            par=list(range(len(o['V']))); at={}
            def fnd_(i):
                while par[i]!=i: par[i]=par[par[i]]; i=par[i]
                return i
            for i,v in enumerate(o['V']): par[fnd_(i)]=fnd_(at.setdefault(tuple(round(q,3) for q in v),i))
            for fl,mt,s_ in o['S']:
                for q in s_[1:]: par[fnd_(q[0])]=fnd_(s_[0][0])
            cen={}
            for i,v in enumerate(o['V']): cen.setdefault(fnd_(i),[]).append((v[0],-v[2],v[1]))
            cen={k:(np.array(v).min(0)+np.array(v).max(0))/2 for k,v in cen.items()}; rest=[]; new_=[dict(o,name=l['as'],path=[l['as']]+list(o['path']),S=[]) for l in L_]
            for sf in o['S']:
                face=lambda l: np.mean([(o['V'][q[0]][0],-o['V'][q[0]][2],o['V'][q[0]][1]) for q in sf[2]],0) if l.get('by')=='face' else cen[fnd_(sf[2][0][0])]
                k_=next((j for j,l in enumerate(L_) if all(l['box'][2*a]<=face(l)[a]<=l['box'][2*a+1] for a in range(3))),None); (rest if k_ is None else new_[k_]['S']).append(sf)
            o['S']=rest
            for n_ in new_: # keep only the points in use
                ids=sorted({q[0] for sf in n_['S'] for q in sf[2]}); mp={i:j for j,i in enumerate(ids)}; n_['V']=[o['V'][i] for i in ids]; n_['S']=[(a_,b_2,[(mp[q[0]],q[1],q[2]) for q in c_]) for a_,b_2,c_ in n_['S']]
            ids=sorted({q[0] for sf in rest for q in sf[2]}); mp={i:j for j,i in enumerate(ids)}; o['V']=[o['V'][i] for i in ids]; o['S']=[(a_,b_2,[(mp[q[0]],q[1],q[2]) for q in c_]) for a_,b_2,c_ in rest]
            print('split',o['name'],{n_['name']:len(n_['S']) for n_ in new_},'rest',len(rest)); objs+=[n_ for n_ in new_ if n_['S']]
    bskip=re.compile(b.get('skip','$^')); lp=b.get('leap')
    for o in objs:
        n=o['name']
        if bskip.search(n): continue
        if lp and o['V']: # an engine from another aircraft: made smaller and put in this one's place
            sg=1 if sum(v[2] for v in o['V'])>0 else -1; py=n.startswith('Pylon')
            o['V']=[(v[0]*lp['s']+lp['ax'], (lp['cy']+(v[1]-lp['y'])*(lp['pk'] if py else lp['s'])), v[2]*lp['s']+sg*lp['dz']) for v in o['V']]
        if DROP.search(n) or not keep.search(n) or re.search(C.get('skip','$^'),n): continue
        tx=o['tex'].split('/')[-1]; grp='gear' if GEAR.search(n) else 'body'
        for d,v in DOORS.items():
            if re.search(v['parts'],n): grp='door:'+d
        sw=None
        for x_,y_ in C.get('alias',{}).items():
            if re.search(x_,n): o['path']=[y_]+o['path']
        st,un=moves.bound(anims,o,BIND,objs,lambda p:(cutx(p[0]+off[0],-p[1]+off[2])*sx,p[2]+off[1],-p[1]+off[2])) if anims else ([],[])
        if re.search(C.get('asglass','$^'),n): tx=''; sw=[30,35,42]
        if tx in CFG['texColours']: sw=CFG['texColours'][tx]; tx=''
        elif tx and tx not in C['textures']: continue
        base=len(verts); chs=sorted({c for c,_ in st if not c.startswith('door:')})
        if grp.startswith('door:'): MV.append((grp,[x for c,x in st if c==grp],base,base+len(o['V']),n))
        elif chs:
            grp='move:%d'%len(MV); MV.append(('G',[x for c,x in st if c=='G'],base,base+len(o['V']),n))
        elif grp=='gear': unbound.setdefault('; '.join(sorted(set(un))) or 'no animation',[]).append(n); grp='fixed' if not re.search(C.get('stay','(?i)bay|ww$|well|ring'),n) else 'body'
        verts+= [(cutx(v[0]+off[0],v[2]+off[2])*sx,v[1]+off[1],v[2]+off[2]) for v in o['V']]
        for fl,mt,s in o['S']:
            if fl&15 or len(s)<3: continue
            col=None
            if not tx:
                rgb=mats[mt][0]; col=sw or ([34,42,50] if GLASS.search(n) else [196,199,203] if METAL.search(n) else [44,44,46] if DARK.search(n) else [min(232,max(28,c*255)) for c in rgb])
            for k in range(1,len(s)-1):
                t=(s[0],s[k],s[k+1]); ids=[base+x[0] for x in t]
                if len(set(ids))<3: continue
                faces.append((ids,[(x[1],x[2]) for x in t],tx or None,None if col is None else swatch(col),grp,bool(fl&0x20),o['crease'],n))
if 'panes' in C: # windows that are separate pieces join the painted skin; bake.py paints them instead
    pr=re.compile(C['panes']); at={}; panes_=[]
    for f in faces:
        if f[2] in C['main'] and not pr.search(f[7]) and f[4]=='body':
            for i,u in zip(f[0],f[1]): at.setdefault(tuple(np.round(verts[i],3)),u)
    keys=np.array(list(at)); vals=list(at.values()); par={}
    def fnd(i):
        while par.setdefault(i,i)!=i: i=par[i]
        return i
    W_=[k for k,f in enumerate(faces) if pr.search(f[7])]
    for k in W_:
        f=faces[k]; uv=[]
        for i in f[0]:
            d=((keys-np.array(verts[i]))**2).sum(1); j=int(d.argmin()); uv.append(vals[j]); assert d[j]<4e-4,(f[7],d[j])
        faces[k]=(f[0],uv,C['main'][0],None,'body',False,f[6],'fuselage'); 
        for i in f[0][1:]: par[fnd(i)]=fnd(f[0][0])
    gr={}
    for i in list(par): gr.setdefault(fnd(i),[]).append(verts[i])
    panes_=[(np.mean(g,0),np.ptp(np.array(g),0)) for g in gr.values()]; print('windows',len(panes_))
if 'panesFrom' in C: # loose window pieces (or tubes through the body) become painted windows
    pr=re.compile(C['panesFrom']); par={}; vk={}
    def fnd(i):
        while par.setdefault(i,i)!=i: i=par[i]
        return i
    kof=lambda i:vk.setdefault(tuple(np.round(verts[i],3)),len(vk))
    for f in faces:
        if pr.search(f[7]):
            q=[kof(i) for i in f[0]]
            for i in q[1:]: par[fnd(i)]=fnd(q[0])
    inv_={v:k for k,v in vk.items()}; gr={}
    for i in list(par): gr.setdefault(fnd(i),[]).append(inv_[i])
    panes_=[]
    for g in gr.values():
        g=np.array(g); lo,hi=g.min(0),g.max(0); ce,sz=(lo+hi)/2,hi-lo # source axes: x along, y up, z side
        for sd in ((1,-1) if lo[2]<-.5 and hi[2]>.5 else (1 if ce[2]>0 else -1,)): panes_.append((np.array([ce[0],ce[1],sd*1.0]),sz))
    faces=[f for f in faces if not pr.search(f[7])]
    print('windows',len(panes_),'typical size',np.median([s for _,s in panes_],0).round(3))
if C.get('paneHoles') and panes_:
    bf=[f[0] for f in faces if f[4]=='body' and f[2] in C['main']]; bv_=BVHTree.FromPolygons([tuple(v) for v in verts],bf); sw=swatch([30,35,42]); n0_=len(faces)
    for c,z in panes_:
        sd=1 if c[2]>0 else -1; q=[]
        for ax,ay in ((-1,-1),(1,-1),(1,1),(-1,1)):
            x,y=c[0]+ax*z[0]*.5,c[1]+ay*z[1]*.5; hs=[bv_.ray_cast((x+dx,y+dy,sd*9),(0,0,-sd),9)[0] for dx in(-.03,0,.03) for dy in(-.03,0,.03)]; hs=[abs(h[2]) for h in hs if h]; q.append((x,y,sd*(max(hs)-.045) if hs else None))
        if any(p[2] is None for p in q): continue
        b_=len(verts); verts+=q; o=(0,1,2,3) if sd>0 else (0,3,2,1)
        for t in ((o[0],o[1],o[2]),(o[0],o[2],o[3])): faces.append(([b_+i for i in t],[(0,0)]*3,None,sw,'body',True,30,'windowback'))
    print('panes behind the skin',(len(faces)-n0_)//2)
print('gear parts without movement:',{k:v[:12] for k,v in unbound.items()})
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
# ---- NEW: smooth directions of the uncut skin, kept beside the .ac file ("normals": file with p and n in FlightGear metres)
FN={}
if 'normals' in C:
    Z_=np.load(rp(C['normals'])); at_={}
    key_=lambda v:tuple(int(round(float(x)*500)) for x in v)
    for p_,n_ in zip(Z_['p'],Z_['n']):
        k_=key_((p_[0],p_[2],-p_[1]))
        for d0 in(-1,0,1):
            for d1 in(-1,0,1):
                for d2 in(-1,0,1): at_.setdefault((k_[0]+d0,k_[1]+d1,k_[2]+d2),[]).append((n_[1],n_[2],n_[0]))
    miss=0
    for k,f in enumerate(faces):
        if not f[2]: continue
        p=V[list(f[0])]; n=np.cross(p[1]-p[0],p[2]-p[0]); n/=max(1e-12,np.linalg.norm(n)); q=[]
        for i in f[0]:
            L_=at_.get(key_(verts[i])); 
            if L_ is None: q.append(None); continue
            L_=np.array(L_); m_=L_[int((L_@n).argmax())]; q.append(m_ if m_@n>.5 else n)
        if any(x is None for x in q): miss+=1
        else: FN[k]=tuple(x/np.linalg.norm(x) for x in q)
    print('smooth directions for',len(FN),'faces, missing',miss)
# ---- doors cut out of the skin, for models without door parts
CUT=C.get('cuts',{}); nose=V[used,2].min(); cutinfo={}
def lerp(a,b,t): return tuple(x+(y-x)*t for x,y in zip(a,b))
NOR={} # face -> normals of its corners, for skin that was cut
if CUT:
    VL=[v for v in V]; new=[]
    planes={}
    for d,c in CUT.items():
        z0,z1=c['z'][0]+nose,c['z'][1]+nose; y0_,y1_=c['y']; r=c.get('r',.12); belly=c.get('face')=='belly'; q=.707106781; k=r*(2-1.414213562)
        P_=[((0,1),-z0),((0,-1),z1),((1,0),-y0_),((-1,0),y1_)]; m=lambda sy,sz,yy,zz:((sy*q,sz*q),-(sy*yy+sz*zz)*q-k/q*.5)
        P_+=[m(1,1,y0_,z0),m(1,-1,y0_,z1),m(-1,1,y1_,z0),m(-1,-1,y1_,z1)] if r else []
        if 'poly' in c: # corners [metres from the nose, metres above the ground], convex
            q_=[(a_+nose,b_) for a_,b_ in c['poly']]; m_=np.mean(q_,0); P_=[]
            for (a_,b_),(a2,b2) in zip(q_,q_[1:]+q_[:1]):
                n_=np.array([a2-a_,-(b2-b_)]); n_=n_/np.linalg.norm(n_); o_=-(b_*n_[0]+a_*n_[1])
                if m_[1]*n_[0]+m_[0]*n_[1]+o_<0: n_,o_=-n_,-o_
                P_.append(((float(n_[0]),float(n_[1])),float(o_)))
        planes[d]=(P_,c)
    pc=re.compile(C.get('cutfrom','.')); NK={}; nk=lambda p:tuple(np.round(p,3))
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
    for k0_,f in enumerate(faces):
        if not(f[4]=='body' and f[2] in C['main'] and pc.search(f[7])):
            new.append(f)
            if k0_ in FN: NOR[len(new)-1]=FN[k0_]
            continue
        p_=V[list(f[0])]; n_=np.cross(p_[1]-p_[0],p_[2]-p_[0]); n_=n_/max(1e-12,np.linalg.norm(n_)); polys=[[(V[i],np.array(u,float),FN[k0_][j_] if k0_ in FN else nof(i,n_)) for j_,(i,u) in enumerate(zip(f[0],f[1]))]]; hit=False
        for d,(P_,c) in planes.items():
            ax=0 if c.get('face')=='belly' else 1; nxt=[]
            if 'only' in c and not re.search(c['only'],f[7]): continue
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
                    for k_ in range(1,len(I)-1): new.append(([b_[0],b_[k_],b_[k_+1]],[tuple(I[0][1]),tuple(I[k_][1]),tuple(I[k_+1][1])],f[2],f[3],'door:'+d,f[5],f[6],f[7])); cutinfo[d].append(len(new)-1); NOR[len(new)-1]=(I[0][2],I[k_][2],I[k_+1][2])
            polys=nxt
        if not hit:
            new.append(f)
            if k0_ in FN: NOR[len(new)-1]=FN[k0_]
            continue
        for poly in polys:
            b_=[len(VL)+i for i in range(len(poly))]; VL+=[p[0] for p in poly]
            for k_ in range(1,len(poly)-1): new.append(([b_[0],b_[k_],b_[k_+1]],[tuple(poly[0][1]),tuple(poly[k_][1]),tuple(poly[k_+1][1])],f[2],f[3],'body',f[5],f[6],f[7])); NOR[len(new)-1]=(poly[0][2],poly[k_][2],poly[k_+1][2])
    # NEW: where a cut ends in the middle of a neighbour's edge, the neighbour gets that corner too. Without this there are hairline gaps, and holes in the walls behind the doors.
    PT=np.unique(np.round(np.array([VL[i] for f in new if f[4]=='body' and f[2] for i in f[0]]),5),axis=0); ins=0; todo=[k for k,f in enumerate(new) if f[4]=='body' and f[2]]
    rnd_=0
    while todo:
        rnd_+=1
        if rnd_>9: break # a few slivers would go on for ever
        nx=[]
        for s_ in range(0,len(todo),700):
            ks=todo[s_:s_+700]; A_=np.array([[VL[i] for i in new[k][0]] for k in ks]); hitp={}
            for e_ in range(3):
                a_,b_=A_[:,e_],A_[:,(e_+1)%3]; d_=b_-a_; l_=np.linalg.norm(d_,axis=1); d_=d_/np.maximum(l_,1e-9)[:,None]; w_=PT[None]-a_[:,None]; t_=(w_*d_[:,None]).sum(2); o_=((w_-t_[...,None]*d_[:,None])**2).sum(2); m_=(o_<4e-8)&(t_>.0016)&(t_<l_[:,None]-.0016)
                for i_ in np.nonzero(m_.any(1))[0]:
                    if i_ in hitp: continue
                    j_=np.nonzero(m_[i_])[0]; hitp[i_]=(e_,sorted((float(t_[i_,q]/l_[i_]),q) for q in j_))
            for i_,(e_,L_) in hitp.items():
                k=ks[i_]; f=new[k]; ids=[f[0][(e_+q)%3] for q in range(3)]; uv=[np.array(f[1][(e_+q)%3],float) for q in range(3)]; nn=NOR.get(k); nn=[np.array(nn[(e_+q)%3],float) for q in range(3)] if nn else None
                ring=[(ids[0],uv[0],nn[0] if nn else None)]
                for t1,q in L_: VL.append(PT[q]); m1=None; ring.append((len(VL)-1,uv[0]+(uv[1]-uv[0])*t1,nn[0]+(nn[1]-nn[0])*t1 if nn else None)); ins+=1
                ring.append((ids[1],uv[1],nn[1] if nn else None)); NOR.pop(k,None)
                for q in range(len(ring)-1):
                    g_=([ring[q][0],ring[q+1][0],ids[2]],[tuple(ring[q][1]),tuple(ring[q+1][1]),tuple(uv[2])],*f[2:]); j=k if q==0 else len(new)
                    if q==0: new[k]=g_
                    else: new.append(g_)
                    if nn: NOR[j]=(ring[q][2],ring[q+1][2],nn[2])
                    nx.append(j)
        todo=nx
    print('corners added to neighbours',ins)
    faces=new; lin=swatch([186,184,178]); edg=swatch([120,122,124])
    for d,L_ in cutinfo.items(): # the inside of the door and its edge
        c=CUT[d]; cnt={}; k3=lambda p:tuple(np.round(p,4)); th=c.get('thick',.045); yc=c.get('axisy',(sum(c['y'])/2 if c['kind']!='main' else c['y'][0]+.55)); w=[]
        def off(p): # inwards by the thickness of the door; a main cargo door goes round the body
            if c.get('face')=='belly': return p+np.array([0,.1,0])
            if c['kind']!='main' or 'axisy' not in c: return p+np.array([-th*c['side'],0,0])
            q=np.array([p[0],p[1]-yc,0.]); return p-q/max(.1,np.linalg.norm(q))*th
        for i in L_:
            p=[VL[j] for j in faces[i][0]]; w.append((off(p[0]),off(p[2]),off(p[1]),lin))
            for a in range(3):
                e=(k3(p[a]),k3(p[(a+1)%3]))
                if e[::-1] in cnt: cnt.pop(e[::-1])
                else: cnt[e]=(p[a],p[(a+1)%3])
        for a,b in cnt.values(): w+=[(a,off(a),off(b),edg),(a,off(b),b,edg)]
        P_=[np.array([a_,b_,z_+nose]) for a_,b_,z_ in c.get('pane',[])]
        for k_ in range(1,len(P_)-1): w.append((P_[0],P_[k_+1],P_[k_],swatch([28,32,38])) if c['side']>0 else (P_[0],P_[k_],P_[k_+1],swatch([28,32,38])))
        for a,b,c_,sw in w: j=len(VL); VL+=[a,b,c_]; faces.append(([j,j+1,j+2],[(0,0)]*3,None,sw,'door:'+d,False,30,'cutdoor'))
        DOORS[d]=dict(parts='$^',kind=c['kind'],move=c.get('move'),side=c.get('side',0),ch=c.get('ch'))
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
# ---- drop what can never be seen from outside
A,B,Cc=V[FI[:,0]],V[FI[:,1]],V[FI[:,2]]; N=np.cross(B-A,Cc-A); ar=np.linalg.norm(N,axis=1); ok=ar>1e-7; N[ok]/=ar[ok][:,None]; ar/=2
mover=lambda g:g.startswith('door') or isg(g)
bvh=BVHTree.FromPolygons([tuple(v) for v in V],[f[0] for f,k in zip(faces,ok) if k and not mover(f[4])]); OWN={}
for g_ in {f[4] for f in faces if isg(f[4])}: OWN[g_]=BVHTree.FromPolygons([tuple(v) for v in V],[f[0] for f,k in zip(faces,ok) if k and f[4]==g_])
rng=random.Random(1); dirs=[]
for i in range(56):
    z=1-2*(i+.5)/56; a=i*2.399963; r=math.sqrt(1-z*z); dirs.append((r*math.cos(a),z,r*math.sin(a)))
def seen(p,n,need,bvh=bvh):
    hit=0
    for d in dirs:
        if d[0]*n[0]+d[1]*n[1]+d[2]*n[2]<.12: continue
        if bvh.ray_cast(p,d,90)[0] is None:
            hit+=1
            if hit>=need: return True
    return False
keepf=[]; need=C.get('need',2)
for i,f in enumerate(faces):
    if not ok[i]: continue
    n=N[i]; pts=[(A[i]+B[i]+Cc[i])/3]
    if ar[i]>.02: pts+=[(A[i]*.8+B[i]*.1+Cc[i]*.1),(A[i]*.1+B[i]*.8+Cc[i]*.1),(A[i]*.1+B[i]*.1+Cc[i]*.8)]
    own=OWN.get(f[4],bvh); front=bool(C.get('keepAll')) or f[4].startswith('door') or f[4]=='well' or any(seen(tuple(p+n*.004),n,need,own) for p in pts)
    if front: keepf.append((i,0))
    if f[5] and not front and any(seen(tuple(p-n*.004),-n,need+2,own) for p in pts): keepf.append((i,1))
print('kept',len(keepf),'of',len(faces))
# ---- islands: which part of which picture is used
G=1024; isl=[]  # tex, box(px of G), lo/hi class, scale
fa=[]; 
for i,flip in keepf:
    f=faces[i]; uv=np.clip(np.array(f[1]),0,1); ids=list(f[0])
    if flip: uv=uv[::-1]; ids=ids[::-1]
    fa.append([ids,uv,f[2],f[3],f[4],f[6],f[7],i,flip,-1])
for t in sorted({f[2] for f in fa if f[2]}):
    im=Image.new('L',(G,G)); dr=ImageDraw.Draw(im); L=[f for f in fa if f[2]==t]
    for f in L: q=[(u*(G-1),(1-v)*(G-1)) for u,v in f[1]]; dr.polygon(q,fill=255,outline=255); dr.line(q+[q[0]],fill=255)
    m=np.array(im)>0; lab=np.zeros((G,G),int); cur=0; ys,xs=np.nonzero(m)
    for y,x in zip(ys,xs): # flood fill
        if lab[y,x]: continue
        cur+=1; st=[(y,x)]; lab[y,x]=cur
        while st:
            a,b=st.pop()
            for c,d in ((a+1,b),(a-1,b),(a,b+1),(a,b-1),(a+1,b+1),(a-1,b-1),(a+1,b-1),(a-1,b+1)):
                if 0<=c<G and 0<=d<G and m[c,d] and not lab[c,d]: lab[c,d]=cur; st.append((c,d))
    ref={}
    for f in L:
        u,v=f[1][0]; k=lab[int(round((1-v)*(G-1))),int(round(u*(G-1)))] or lab[int((1-v)*(G-1)),int(u*(G-1))]
        if k not in ref: ref[k]=len(isl); isl.append({'tex':t,'f':[]})
        f[9]=ref[k]; isl[ref[k]]['f'].append(f)
for s in isl:
    U=np.concatenate([f[1] for f in s['f']]); s['box']=[U[:,0].min(),U[:,1].min(),U[:,0].max(),U[:,1].max()]
    w=0;gu=0;gv=0;up=0;zz=[]; body=0;eng=0
    for f in s['f']:
        p=V[f[0]]; e1,e2=p[1]-p[0],p[2]-p[0]; q=f[1]; a,b=q[1]-q[0],q[2]-q[0]; det=a[0]*b[1]-a[1]*b[0]; k=np.cross(e1,e2); ark=np.linalg.norm(k)/2
        if abs(det)<1e-9: continue
        du=(e1*b[1]-e2*a[1])/det; dv=(e2*a[0]-e1*b[0])/det; gu+=ark*min(300,np.linalg.norm(du)); gv+=ark*min(300,np.linalg.norm(dv)); w+=ark; up+=abs(k[1])/2
        cx=abs(p[:,0].mean()); body+=ark*(cx<C.get('halfwidth',2.95)); 
    if s['tex'] in C.get('metres',{}): gu,gv=[max(w,1e-6)*q for q in C['metres'][s['tex']]] # how many metres the whole picture shows
    w=max(w,1e-6); s.update(mu=gu/w,mv=gv/w,up=up/w,area=w,cen=body/w,kind=max(set(x[4] for x in s['f']),key=[x[4] for x in s['f']].count))
hi=2036/np.ptp(V[used,2])
LOW=C.get('low',{}) # pictures that need fewer pixels: {name: pixels per metre}
def dens(s,k):
    if s['tex'] in LOW: return LOW[s['tex']]*k,LOW[s['tex']]*k
    if isg(s['kind']): return 22*k,22*k
    if s['kind'].startswith('door'): return hi*.9,hi*.7
    if s['kind']=='body' and s['cen']>.8 and s['up']<.75:                          # fuselage sides, fin
        return (hi,hi*C.get('rows',.74)) if (s['box'][2]-s['box'][0])*s['mu']>10 else (hi*.72,hi*.62)
    if s['cen']>.8: return hi*.6,hi*.34*max(.8,k)                 # crown, belly
    if s['up']>.8: return 15*k,15*k                    # wings
    return 34*k,34*k
def pack(k):
    R=[]
    for i,s in enumerate(isl):
        a,b=dens(s,k); bx=s['box']; R.append([max(4,min(W-8,int(math.ceil((bx[2]-bx[0])*s['mu']*a)))),max(4,min(H//2,int(math.ceil((bx[3]-bx[1])*s['mv']*b)))),i])
    R.sort(key=lambda r:-r[1]); sky=[0]*W; pos={}; g=6
    for w,h,i in R: # skyline packing
        ww=w+g; hh=h+g; best=None
        for x in range(0,W-ww+1,4):
            y=max(sky[x:x+ww]); 
            if best is None or y<best[0]: best=(y,x)
        if best is None: return None
        y,x=best
        if y+hh>H-20: return None
        for q in range(x,x+ww): sky[q]=y+hh
        pos[i]=(x+g//2,y+g//2,w,h)
    return pos
k=1.0; pos=pack(k)
while pos is None and hi>20:
    k*=.92
    if k<.6: hi*=.95; k=.9
    pos=pack(k)
if pos is None:
    for i in sorted(range(len(isl)),key=lambda i:-(isl[i]['box'][2]-isl[i]['box'][0])*(isl[i]['box'][3]-isl[i]['box'][1]))[:25]: s=isl[i]; print(s['tex'],[round(float(x),2) for x in s['box']],'m',round(float((s['box'][2]-s['box'][0])*s['mu']),1),round(float((s['box'][3]-s['box'][1])*s['mv']),1),'up %.2f cen %.2f'%(s['up'],s['cen']),s['kind'],s['f'][0][6])
print('islands',len(isl),'detail factor %.2f'%k,'px/m along fuselage %.0f'%hi)
SW=16
def newuv(f):
    if f[2] is None: x=(f[3]*SW+SW/2)%W; y=H-SW/2; return [(x/W,1-y/H)]*3
    s=isl[f[9]]; x,y,w,h=pos[f[9]]; bx=s['box']; r=[]
    for u,v in f[1]: r.append(((x+(u-bx[0])/max(1e-9,bx[2]-bx[0])*w)/W,1-(y+(bx[3]-v)/max(1e-9,bx[3]-bx[1])*h)/H))
    return r
for f in fa: f.append(newuv(f))
# ---- door openings: a plain lit box behind every opening door, made from the hole in the fuselage
info={}; PARTS=[]; LOCK=set()
def analytic(v,lo,hi_,side): # a door without its own animation: hinge from its box
    m=v['move']; out=side*max(abs(lo[0]),abs(hi_[0])); a_=m.get('angle',0); h_=m.get('hinge'); g_=m.get('gap',.006); q_=np.array(v['_pts'])
    if h_=='front': return [dict(k='r',c=[round(out+side*g_,3),0,round(lo[2],3)],a=[0,1,0],v=[[0,0],[1,a_*side]])]
    if h_=='bottom': b_=q_[q_[:,1]<lo[1]+.012]; return [dict(k='r',c=[round(side*(float(np.abs(b_[:,0]).max())+g_),3),round(lo[1],3),0],a=[0,0,1],v=[[0,0],[1,-a_*side]])]
    if h_=='top': # the top edge of the door is not parallel to the aircraft: the hinge line follows it
        t_=q_[q_[:,1]>hi_[1]-.004]; e_=[]
        for z_ in (t_[:,2].min(),t_[:,2].max()): w_=t_[np.abs(t_[:,2]-z_)<.03]; e_.append(w_[np.abs(w_[:,0]).argmax()])
        d_=e_[1]-e_[0]; c_=(e_[0]+e_[1])/2+np.array([side*g_,g_*.5,0]); return [dict(k='r',c=[round(float(x),4) for x in c_],a=[round(float(x),5) for x in d_/np.linalg.norm(d_)],v=[[0,0],[1,a_*side]])]
    if v['kind']=='main' or m.get('edge'): # hinge along the top edge of the door, where it meets the skin
        q_=np.array(v['_pts']); t_=q_[q_[:,1]>hi_[1]-.02]; hx=side*np.abs(t_[:,0]).max(); return [dict(k='r',c=[round(float(hx),3),round(float(hi_[1]),3),0],a=[0,0,1],v=[[0,0],[1,a_*side]])]
    if v['kind']=='slide': return [dict(k='t',c=[0,0,0],a=[side,0,0],v=[[0,0],[.45,m['out']],[1,m['out']]]),dict(k='t',c=[0,0,0],a=[0,0,-1],v=[[0,0],[.3,0],[1,m['fwd']]])]
    if v['kind']=='cargo': return [dict(k='r',c=[round(out,3),round(hi_[1],3),0],a=[0,0,1],v=[[0,0],[1,a_*side]])]
    if v['kind']=='stairs': return [dict(k='r',c=[round(side*min(abs(lo[0]),abs(hi_[0])),3),round(lo[1],3),0],a=[0,0,1],v=[[0,0],[1,-a_*side]])]
    return [dict(k='r',c=[round(out+side*.07,3),0,round(lo[2]-.03,3)],a=[0,1,0],v=[[0,0],[1,a_ if a_*side>0 else -a_]])]
extra=[]
def room(R,HO): # R['st']: [{z: metres from the nose, p: [[half width, height] x5: floor edge .. shoulder, ceiling edge]}], HO: door -> (edges of its hole, lo, hi, side)
    ST=[(q['z']+nose,np.array(q['p'],float)) for q in R['st']]; zz=[q[0] for q in ST]; A_=lambda x,y,z:np.array([x,y,z],float); cw,cf,ce,cs=[swatch(R.get(k,q)) for k,q in (('wall',[205,204,197]),('floor',[92,95,99]),('end',[190,190,184]),('sill',[165,168,172]))]
    def at(z): i=min(len(ST)-2,max(0,int(np.searchsorted(zz,z))-1)); t=min(1.,max(0.,(z-zz[i])/(zz[i+1]-zz[i]))); return ST[i][1]*(1-t)+ST[i+1][1]*t
    def quad(p,q,r,s_,col,cc): extra.append(((p,q,r),col,cc)); extra.append(((p,r,s_),col,cc))
    op={}
    for d,(E,lo,hi_,side) in HO.items(): a,b=op.get(side,(9e9,-9e9)); op[side]=(min(a,lo[2]),max(b,hi_[2]))
    cr=A_(0,(ST[0][1][0,1]+ST[0][1][-1,1])/2,(zz[0]+zz[-1])/2); cuts=sorted(set(zz)|{v for q in op.values() for v in q})
    for z0,z1 in zip(cuts,cuts[1:]):
        a,b=at(z0),at(z1); n=len(a)
        if z1-z0<.002: continue
        for sd in(1,-1):
            hole=sd in op and op[sd][0]-.001<(z0+z1)/2<op[sd][1]+.001
            for i in range(n-1):
                if hole and i<n-2: continue
                quad(A_(sd*a[i,0],a[i,1],z0),A_(sd*b[i,0],b[i,1],z1),A_(sd*b[i+1,0],b[i+1,1],z1),A_(sd*a[i+1,0],a[i+1,1],z0),cw,cr)
        for i,col in((0,cf),(n-1,cw)): quad(A_(-a[i,0],a[i,1],z0),A_(a[i,0],a[i,1],z0),A_(b[i,0],b[i,1],z1),A_(-b[i,0],b[i,1],z1),col,cr)
        for t in R.get('tracks',[]): quad(A_(t-.02,a[0,1]+.006,z0),A_(t+.02,a[0,1]+.006,z0),A_(t+.02,b[0,1]+.006,z1),A_(t-.02,b[0,1]+.006,z1),cs,cr)
    for z in(zz[0],zz[-1]):
        a=at(z)
        for i in range(len(a)-1): quad(A_(-a[i,0],a[i,1],z),A_(a[i,0],a[i,1],z),A_(a[i+1,0],a[i+1,1],z),A_(-a[i+1,0],a[i+1,1],z),ce,cr)
    for d,(E,lo,hi_,side) in HO.items(): # reveals: from the edge of the skin to the lining
        cd=(lo+hi_)/2; cd[0]=side*at(cd[2])[1,0]
        def Q(p): a=at(p[2]); y=min(max(p[1],a[0,1]),a[-2,1]); return A_(side*float(np.interp(y,a[:-1,1],a[:-1,0])),y,p[2])
        for a,b in E:
            a,b=np.array(a),np.array(b); P=[a]
            if abs(b[1]-a[1])>1e-4: P+=[a+(b-a)*t for t in sorted((y-a[1])/(b[1]-a[1]) for y in at((a[2]+b[2])/2)[1:-1,1]) if .02<t<.98]
            P.append(b); Z=[Q(p) for p in P]; fl_=max(a[1],b[1])<lo[1]+.03
            for i in range(len(P)-1): quad(P[i],P[i+1],Z[i+1],Z[i],cs if fl_ else cw,cd)
            if abs(b[1]-a[1])>.004 and abs(b[2]-a[2])>.004 and not(abs(b[2]-a[2])<.02 and abs(b[1]-a[1])>.2): # slanted edge or corner: the lining behind it
                m=(a+b)/2; K=Q(A_(0,lo[1] if m[1]<cd[1] else hi_[1],lo[2] if m[2]<cd[2] else hi_[2])); extra.append(((Z[0],Z[-1],K),cw,cr))
    for x0,x1,y0_,y1_,z0,z1,c_ in R.get('boxes',[]):
        z0+=nose; z1+=nose; m=A_((x0+x1)/2,(y0_+y1_)/2,(z0+z1)/2); v=lambda i,j,k:A_((x0,x1)[i],(y0_,y1_)[j],(z0,z1)[k]); sw=swatch(c_)
        for q in(((0,0,0),(0,1,0),(0,1,1),(0,0,1)),((1,0,0),(1,1,0),(1,1,1),(1,0,1)),((0,1,0),(1,1,0),(1,1,1),(0,1,1)),((0,0,0),(1,0,0),(1,1,0),(0,1,0)),((0,0,1),(1,0,1),(1,1,1),(0,1,1))):
            p=[v(*t) for t in q]; quad(*p,sw,2*(sum(p)/4)-m)
def deckroom(D,E,side,lo,hi_,cut): # hold with a contoured section: w = [[half width, height] from floor to ceiling], z = [front, rear] from the nose, tracks = middle of the roller tracks
    W=D['w']; wy=[q[1] for q in W]; wx=[q[0] for q in W]; y0_,y1_=wy[0],wy[-1]; z0,z1=D['z'][0]+nose,D['z'][1]+nose; d0,d1=cut['z'][0]+nose,cut['z'][1]+nose; px=lambda y:float(np.interp(y,wy,wx))
    cw,cf,ct,ce,cl=[swatch(D.get(k,q)) for k,q in (('wall',[208,207,200]),('floor',[92,95,99]),('track',[172,176,180]),('end',[196,196,190]),('lamp',[252,250,240]))]; cd=np.array([side*(wx[0]+.05),(y0_+y1_)/2,(d0+d1)/2]); cr=np.array([0,(y0_+y1_)/2,(z0+z1)/2])
    A_=lambda x,y,z:np.array([x,y,z],float)
    def quad(p,q,r,s_,col,cc): extra.append(((p,q,r),col,cc)); extra.append(((p,r,s_),col,cc))
    for a,b in E: # from the skin to the wall of the hold
        a,b=np.array(a),np.array(b); ts=[0.,1.]
        if abs(b[1]-a[1])>1e-4: ts+=[(y-a[1])/(b[1]-a[1]) for y in wy if 1e-3<(y-a[1])/(b[1]-a[1])<.999]
        ts=sorted(ts); P=[a+(b-a)*t for t in ts]; Q=[A_(side*px(p[1]),min(max(p[1],y0_),y1_),p[2]) for p in P]
        for i in range(len(P)-1): fl_=abs(P[i][1]-lo[1])<.03 and abs(P[i+1][1]-lo[1])<.03; quad(P[i],P[i+1],Q[i+1],Q[i],ct if fl_ else cw,cd)
        if abs(b[1]-a[1])>.02 and abs(b[2]-a[2])>.02: # slanted corner: close the wall behind it
            y_=min(a[1],b[1]) if a[1]+b[1]<lo[1]+hi_[1] else max(a[1],b[1]); y_=min(max(y_,y0_),y1_); z_=min(a[2],b[2]) if a[2]+b[2]<lo[2]+hi_[2] else max(a[2],b[2]); C_=A_(side*px(y_),y_,z_); extra.append(((Q[0],Q[-1],C_),cw,cr))
    for i in range(len(W)-1):
        for sd in(1,-1):
            for a,b in ([(z0,d0),(d1,z1)] if sd==side else [(z0,z1)]):
                if b-a>.01: quad(A_(sd*wx[i],wy[i],a),A_(sd*wx[i],wy[i],b),A_(sd*wx[i+1],wy[i+1],b),A_(sd*wx[i+1],wy[i+1],a),cw,cr)
        for z in(z0,z1): quad(A_(-wx[i],wy[i],z),A_(wx[i],wy[i],z),A_(wx[i+1],wy[i+1],z),A_(-wx[i+1],wy[i+1],z),ce,cr)
    quad(A_(-wx[0],y0_,z0),A_(wx[0],y0_,z0),A_(wx[0],y0_,z1),A_(-wx[0],y0_,z1),cf,cr); quad(A_(-wx[-1],y1_,z0),A_(wx[-1],y1_,z0),A_(wx[-1],y1_,z1),A_(-wx[-1],y1_,z1),cw,cr)
    for t in D.get('tracks',[]): quad(A_(t-.055,y0_+.008,z0),A_(t+.055,y0_+.008,z0),A_(t+.055,y0_+.008,z1),A_(t-.055,y0_+.008,z1),ct,cr)
    if D.get('tracks'): # cross tracks in the doorway, and lamps
        for z in np.arange(d0+.25,d1-.1,.42): quad(A_(-wx[0]+.05,y0_+.014,z-.04),A_(wx[0]-.05,y0_+.014,z-.04),A_(wx[0]-.05,y0_+.014,z+.04),A_(-wx[0]+.05,y0_+.014,z+.04),ct,cr)
        for sd in(1,-1): x=sd*wx[-1]*.55; quad(A_(x-.05,y1_-.01,z0+.3),A_(x+.05,y1_-.01,z0+.3),A_(x+.05,y1_-.01,z1-.3),A_(x-.05,y1_-.01,z1-.3),cl,cr)
ROOMS=C.get('rooms',[]); HOLES={}; VB={}; DONE=set()
for d in CUT: q=V[np.unique([f[0] for f in fa if f[4]=='door:'+d])]; VB[d]=(q.min(0),q.max(0))
for d,v in DOORS.items():
    df=[f for f in fa if f[4]=='door:'+d]; ids=np.unique([f[0] for f in df]); q=V[ids]; lo,hi_=q.min(0),q.max(0); side=1 if q[:,0].mean()>0 else -1
    v['_pts']=q.tolist(); info[d]=dict(lo=lo.round(3).tolist(),hi=hi_.round(3).tolist(),side=side,kind='cargo' if v['kind'] in('main','pod') else v['kind'])
    st=next((x[1] for x in MV if x[0]=='door:'+d and x[1]),None); PARTS.append(dict(name=d,ch='C' if v['kind'] in('cargo','main','pod') and not v.get('ch') else v.get('ch') or ('L' if side<0 else 'R'),steps=st or analytic(v,lo,hi_,side)))
    key=lambda i: tuple(np.round(V[i],3)); cnt={}; lo0,hi0=lo,hi_
    for R in ROOMS: # two doors in one opening: the edge of the hole is looked up once, for both together
        if d in R['doors']: q=[VB[k] for k in R['doors'] if CUT[k]['side']==CUT[d]['side']]; lo,hi_=np.min([k[0] for k in q],0),np.max([k[1] for k in q],0)
    for f in fa:
        if f[4] not in('body',): continue
        p=V[f[0]]
        if (p.min(0)>hi_+.5).any() or (p.max(0)<lo-.5).any(): continue
        ks=[key(i) for i in f[0]]
        for a in range(3):
            e=(ks[a],ks[(a+1)%3]); r=(e[1],e[0]); 
            if r in cnt: cnt[r]=None
            elif e not in cnt: cnt[e]=e
    E=[e for e in cnt.values() if e and all((np.array(p)>lo-.09).all() and (np.array(p)<hi_+.09).all() for p in e)]
    depth=CUT.get(d,{}).get('depth',1.35); xb=side*min(max(abs(lo[0]),abs(hi_[0]))-depth,max(.04,min(abs(lo[0]),abs(hi_[0]))-.55)); 
    cols=dict(cabin=[196,190,180],cargo=[112,116,112]); wall=swatch(cols['cargo' if v['kind'] in('cargo','pod') else 'cabin']); back=swatch([92,92,94] if v['kind'] in('cargo','pod') else [150,146,140]); floor=swatch([70,72,76])
    if not E: print('no hole found for',d)
    ek=(tuple(lo),tuple(hi_)); E_=E; E=[] if ek in DONE else E; DONE.add(ek)
    if d in CUT:
        for e in E: LOCK|={tuple(np.round(p,2)) for p in e}
    c=(lo+hi_)/2
    if any(d in R['doors'] for R in ROOMS): HOLES[d]=(E,lo,hi_,side); continue
    if CUT.get(d,{}).get('deck'): deckroom(CUT[d]['deck'],E,side,lo,hi_,CUT[d]); continue
    pts=[]
    for a,b in E:
        a,b=np.array(a),np.array(b); a2,b2=a.copy(),b.copy(); a2[0]=b2[0]=xb; pts+=[a2]
        n=np.cross(b-a,a2-a); nn=n/max(1e-9,np.linalg.norm(n)); fl=floor if abs(nn[1])>.8 and a[1]<c[1] else wall
        for t in ((a,b,b2),(a,b2,a2)): extra.append((t,fl,c))
    if pts: 
        y0b,y1b=min(p[1] for p in pts),max(p[1] for p in pts); z0,z1=min(p[2] for p in pts),max(p[2] for p in pts)
        r=[np.array([xb,y0b,z0]),np.array([xb,y1b,z0]),np.array([xb,y1b,z1]),np.array([xb,y0b,z1])]
        for t in ((r[0],r[1],r[2]),(r[0],r[2],r[3])): extra.append((t,back,np.array([xb+side,c[1],c[2]])))
for R in ROOMS: room(R,{d:HOLES[d] for d in R['doors']})
Vl=[tuple(v) for v in V]
for t,s,c in extra:
    n=np.cross(t[1]-t[0],t[2]-t[0]); m=sum(t)/3
    if np.dot(n,c-m)<0: t=(t[0],t[2],t[1])
    b=len(Vl); Vl+=[tuple(p) for p in t]; f=[[b,b+1,b+2],None,None,s,'box',30,'box',-1,0,-1]; f.append(newuv(f)); fa.append(f)
V=np.array(Vl)
# ---- smooth normals per group through Blender, then plain arrays
def emit(sel,name):
    if not sel: return None
    me=bpy.data.meshes.new(name); vid=np.unique([f[0] for f in sel]); mp={v:i for i,v in enumerate(vid)}
    me.from_pydata([Vl[v] for v in vid],[],[[mp[i] for i in f[0]] for f in sel]); ul=me.uv_layers.new(name='u'); 
    for i,f in enumerate(sel):
        for j in range(3): ul.data[i*3+j].uv=f[10][j]
    at=me.attributes.new('part','INT','FACE')
    a2=me.attributes.new('src','INT','FACE')
    for i,f in enumerate(sel): at.data[i].value=f[11]; a2.data[i].value=i
    bm=bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=.0015)
    cr=math.radians(C.get('crease',38))
    for e in bm.edges: e.smooth = len(e.link_faces)==2 and e.is_contiguous and e.calc_face_angle(4)<cr
    for f in bm.faces: f.smooth=True
    bm.to_mesh(me); bm.free(); me.calc_loop_triangles()
    P=[];N=[];U=[];T=[]; ul=me.uv_layers['u'].data; pa=me.attributes['part'].data; sr=me.attributes['src'].data; cn=me.corner_normals; co=me.vertices
    for t in me.loop_triangles:
        f=sel[sr[t.polygon_index].value]; ov=NOR.get(f[7]) if f[7]>=0 else None
        if ov: q_=[V[i] for i in faces[f[7]][0]]
        for l,v in zip(t.loops,t.vertices): P.append(co[v].co[:]); nn_=cn[l].vector[:]; nn_=nn_ if not ov else tuple(ov[int(np.argmin([((q-np.array(co[v].co))**2).sum() for q in q_]))]*(-1 if f[8] else 1)); N.append(nn_); U.append(ul[l].uv[:]); T.append(pa[t.polygon_index].value)
    Q=np.concatenate([np.round(P,4),np.round(N,2),np.round(U,5),np.array(T)[:,None]],1); _,ix,inv=np.unique(Q,axis=0,return_index=True,return_inverse=True)
    r=dict(P=np.array(P)[ix],N=np.array(N)[ix],U=np.array(U)[ix],T=np.array(T)[ix],I=inv.reshape(-1)); 
    r['L']=np.array([tuple(p) in LOCK for p in np.round(r['P'],2)],'u1')
    for k_,ty in (('P','<f4'),('N','<f4'),('U','<f4'),('T','u1'),('L','u1'),('I','<u4')): r[k_].astype(ty).tofile(f'{out}/{name}.{k_}')
    print(name,'tris',len(r['I'])//3,'verts',len(ix)); return len(r['I'])//3
dn=list(DOORS); names={}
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
for f in fa:
    p=0
    if f[2] and f[9]>=0 and f[4]=='body': p=1 if isl[f[9]]['cen']>.8 else 0
    if f[4]=='body' and re.search(C.get('keep','$^'),f[6]): p=2
    elif f[4]=='body' and f[6].startswith('Wheels'): p=3
    elif f[4]=='body' and re.search('^(Gaps|Antennas|Lens|Intake)',f[6]): p=4
    elif f[4]=='body' and f[6].split('.')[0] in FARSET: p=5+FARSET.index(f[6].split('.')[0])
    if f[4].startswith('door:'): p=dn.index(f[4][5:])
    if isg(f[4]): p=pof[f[4]]
    f.append(p)
for nme,test in (('body',lambda g:g in('body','well')),('move',mover),('box',lambda g:g=='box')): names[nme]=emit([f for f in fa if test(f[4])],nme)
PN=[[round(float(v),3) for v in (-c[2],c[1]-y0-SET,c[0]-mid,s[1],s[0])] for c,s in panes_] if ('panes' in C or 'panesFrom' in C) and not C.get('even') else []
json.dump(dict(cuts={d:dict(z=[c['z'][0]+float(nose),c['z'][1]+float(nose)],y=c['y'],r=c.get('r',.12),side=c.get('side',0),face=c.get('face','side')) for d,c in CUT.items()},panes=PN,ground=float(y0+SET),id=tid,W=W,H=H,mid=float(mid),doors=[dict(name=d,**info[d]) for d in dn],moves=PARTS,settled=SET,tris=names,isl=[dict(tex=s['tex'],box=[float(x) for x in s['box']],pos=pos[i],kind=s['kind'],cen=s['cen'],up=s['up']) for i,s in enumerate(isl)],swatches=[list(c) for c in swatches]),open(out+'/layout.json','w'))
# used pixels, for bleeding colour past the edges, and positions for moving paint between models
M=Image.new('L',(W,H)); dr=ImageDraw.Draw(M)
for f in fa:
    if f[2]: q=[(u*W-.5,(1-v)*H-.5) for u,v in f[10]]; dr.polygon(q,fill=255,outline=255)
M.save(out+'/mask.png')
np.savez_compressed(out+'/tri.npz',O=np.array([f[6] for f in fa if f[2]]),P=np.array([[Vl[i] for i in f[0]] for f in fa if f[2]],'f4'),U=np.array([f[10] for f in fa if f[2]],'f4'),S=np.array([f[1] for f in fa if f[2]],'f4'),I=np.array([f[9] for f in fa if f[2]]),K=np.array([0 if f[4]=='body' else 1 if f[4].startswith('door') else 2 for f in fa if f[2]]))
