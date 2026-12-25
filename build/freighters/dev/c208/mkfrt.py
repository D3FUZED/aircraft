# dev/frt.py -> dev/c208/frt.py with what a small aircraft needs (every change must match exactly once)
W4='/work/w4/'
s=open(W4+'dev/frt.py').read()
def r(a,b,n=1):
    global s; assert s.count(a)==n,(s.count(a),a); s=s.replace(a,b)
r("# freighters: copy","# c208: made from dev/frt.py by dev/c208/mkfrt.py. New: doors with any convex outline (poly), hinge = front | bottom | top, thick, shared rooms with a section that follows the skin, seats\n# freighters: copy")
r("HERE=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))","HERE=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))")
# outlines
r("if r else []; planes[d]=(P_,c)","if r else []\n        if 'poly' in c: # corners [metres from the nose, metres above the ground], convex\n            q_=[(a_+nose,b_) for a_,b_ in c['poly']]; m_=np.mean(q_,0); P_=[]\n            for (a_,b_),(a2,b2) in zip(q_,q_[1:]+q_[:1]):\n                n_=np.array([a2-a_,-(b2-b_)]); n_=n_/np.linalg.norm(n_); o_=-(b_*n_[0]+a_*n_[1])\n                if m_[1]*n_[0]+m_[0]*n_[1]+o_<0: n_,o_=-n_,-o_\n                P_.append(((float(n_[0]),float(n_[1])),float(o_)))\n        planes[d]=(P_,c)")
r("c['thick']" if "c['thick']" in s else "th=c.get('thick',.15 if c['kind']=='main' else .1)","th=c.get('thick',.045)")
r("if c['kind']!='main': return p","if c['kind']!='main' or 'axisy' not in c: return p")
r("DOORS[d]=dict(parts='$^',kind=c['kind'],move=c.get('move'),side=c.get('side',0))","DOORS[d]=dict(parts='$^',kind=c['kind'],move=c.get('move'),side=c.get('side',0),ch=c.get('ch'))")
r("        for a,b,c_,sw in w: j=len(VL)","        P_=[np.array([a_,b_,z_+nose]) for a_,b_,z_ in c.get('pane',[])]\n        for k_ in range(1,len(P_)-1): w.append((P_[0],P_[k_+1],P_[k_],swatch([28,32,38])) if c['side']>0 else (P_[0],P_[k_],P_[k_+1],swatch([28,32,38])))\n        for a,b,c_,sw in w: j=len(VL)")
r("front=f[4].startswith('door') or","front=bool(C.get('keepAll')) or f[4].startswith('door') or")
# hinges
r("    m=v['move']; out=side*max(abs(lo[0]),abs(hi_[0])); a_=m.get('angle',0)\n","""    m=v['move']; out=side*max(abs(lo[0]),abs(hi_[0])); a_=m.get('angle',0); h_=m.get('hinge'); g_=m.get('gap',.006); q_=np.array(v['_pts'])
    if h_=='front': return [dict(k='r',c=[round(out+side*g_,3),0,round(lo[2],3)],a=[0,1,0],v=[[0,0],[1,a_*side]])]
    if h_=='bottom': b_=q_[q_[:,1]<lo[1]+.012]; return [dict(k='r',c=[round(side*(float(np.abs(b_[:,0]).max())+g_),3),round(lo[1],3),0],a=[0,0,1],v=[[0,0],[1,-a_*side]])]
    if h_=='top': # the top edge of the door is not parallel to the aircraft: the hinge line follows it
        t_=q_[q_[:,1]>hi_[1]-.004]; e_=[]
        for z_ in (t_[:,2].min(),t_[:,2].max()): w_=t_[np.abs(t_[:,2]-z_)<.03]; e_.append(w_[np.abs(w_[:,0]).argmax()])
        d_=e_[1]-e_[0]; c_=(e_[0]+e_[1])/2+np.array([side*g_,g_*.5,0]); return [dict(k='r',c=[round(float(x),4) for x in c_],a=[round(float(x),5) for x in d_/np.linalg.norm(d_)],v=[[0,0],[1,a_*side]])]
""")
r("kind='cargo' if v['kind']=='main' else v['kind'])","kind='cargo' if v['kind'] in('main','pod') else v['kind'])")
r("ch='C' if v['kind'] in('cargo','main') and","ch='C' if v['kind'] in('cargo','main','pod') and")
r("depth=1.35 if v['kind']!='cargo' else 1.5;","depth=CUT.get(d,{}).get('depth',1.35);")
r("'cargo' if v['kind']=='cargo' else 'cabin'","'cargo' if v['kind'] in('cargo','pod') else 'cabin'"); r("[92,92,94] if v['kind']=='cargo'","[92,92,94] if v['kind'] in('cargo','pod')")
r("            for poly in polys:\n                pp=","            if 'only' in c and not re.search(c['only'],f[7]): continue\n            for poly in polys:\n                pp=")
# shared rooms
r("def deckroom(","""def room(R,HO): # R['st']: [{z: metres from the nose, p: [[half width, height] x5: floor edge .. shoulder, ceiling edge]}], HO: door -> (edges of its hole, lo, hi, side)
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
def deckroom(""")
r("for d,v in DOORS.items():\n    df=","""ROOMS=C.get('rooms',[]); HOLES={}; VB={}; DONE=set()
for d in CUT: q=V[np.unique([f[0] for f in fa if f[4]=='door:'+d])]; VB[d]=(q.min(0),q.max(0))
for d,v in DOORS.items():
    df=""")
r("""    key=lambda i: tuple(np.round(V[i],3)); cnt={}
""","""    key=lambda i: tuple(np.round(V[i],3)); cnt={}; lo0,hi0=lo,hi_
    for R in ROOMS: # two doors in one opening: the edge of the hole is looked up once, for both together
        if d in R['doors']: q=[VB[k] for k in R['doors'] if CUT[k]['side']==CUT[d]['side']]; lo,hi_=np.min([k[0] for k in q],0),np.max([k[1] for k in q],0)
""")
r("    if not E: print('no hole found for',d); ","    if not E: print('no hole found for',d)\n    ek=(tuple(lo),tuple(hi_)); E_=E; E=[] if ek in DONE else E; DONE.add(ek)")
r("    if CUT.get(d,{}).get('deck'):","    if any(d in R['doors'] for R in ROOMS): HOLES[d]=(E,lo,hi_,side); continue\n    if CUT.get(d,{}).get('deck'):")
r("Vl=[tuple(v) for v in V]\nfor t,s,c in extra:","for R in ROOMS: room(R,{d:HOLES[d] for d in R['doors']})\nVl=[tuple(v) for v in V]\nfor t,s,c in extra:")
r("(s['box'][2]-s['box'][0])*s['mu']>15","(s['box'][2]-s['box'][0])*s['mu']>10")
r("    w=max(w,1e-6); s.update(mu=gu/w,mv=gv/w,","    if s['tex'] in C.get('metres',{}): gu,gv=[max(w,1e-6)*q for q in C['metres'][s['tex']]] # how many metres the whole picture shows\n    w=max(w,1e-6); s.update(mu=gu/w,mv=gv/w,")
r("    if f[4]=='body' and re.search(C.get('keep','$^'),f[6]): p=2\n","    if f[4]=='body' and re.search(C.get('keep','$^'),f[6]): p=2\n    elif f[4]=='body' and f[6].startswith('Wheels'): p=3\n    elif f[4]=='body' and re.search('^(Gaps|Antennas|Lens|Intake)',f[6]): p=4\n    elif f[4]=='body' and f[6].split('.')[0] in FARSET: p=5+FARSET.index(f[6].split('.')[0])\n")
r("PARTS.append(dict(name='fixed gear'","PARTS.append(dict(name='fixed gear'")
s='FARSET=["Fin","Wing","Tailplane","Pod","Strut","MainLegs","NoseLeg","Exhaust","Spinner","Radar","Chin"] # labels 5.. for the far mesh in build.mjs\n'+s
open(W4+'dev/c208/frt.py','w').write(s)
b=open(W4+'dev/build5.mjs').read(); a="body:[11500,3100,520],move:[6500,1500,110]"; assert a in b; b=b.replace(a,"body:[8250,1760,480],move:[1500,480,60]"); a="Math.max(l===2?4:12,"; assert a in b
a="P[i+2]<z0+(z1-z0)*.55)"; assert a in b; b=b.replace(a,"P[i+2]>z0+(z1-z0)*.2&&P[i+2]<z0+(z1-z0)*.55)") # roof height without the propeller blade
FAR=r'''  // c208, mesh for far away: small parts left out, wheels as eight-sided drums, propeller blades as flat plates, the rest simplified
  const far=(m,n)=>{ const P=m.P, key=i=>[0,1,2].map(k=>Math.round(P[i*3+k]*1000)).join(), V={P:[],N:[],U:[],T:[],L:[]}, X=[], o=P.length/3, comps=T=>{ const q=only(m,t=>t===T), par=new Map(), f=k=>{let r=k; while(par.get(r)!==r) r=par.get(r); par.set(k,r); return r}; if(!q) return []; for(let i=0;i<q.I.length;i+=3){ const k=[0,1,2].map(j=>key(q.I[i+j])); for(const x of k) if(!par.has(x)) par.set(x,x); par.set(f(k[1]),f(k[0])); par.set(f(k[2]),f(k[0])); } const g=new Map(); for(const i of new Set(q.I)){ const r=f(key(i)); if(!g.has(r)) g.set(r,[]); g.get(r).push(i); } return [...g.values()]; };
    const put=(p,nn,src)=>{ V.P.push(...p); V.N.push(...nn); V.U.push(m.U[src*2],m.U[src*2+1]); V.T.push(0); V.L.push(0); return o+V.T.length-1; };
    // wheels: parts of one wheel lie around one axle
    const W=[]; for(const c of comps(3)){ const lo=[9,9,9],hi=[-9,-9,-9]; for(const i of c) for(let k=0;k<3;k++){ lo[k]=Math.min(lo[k],P[i*3+k]); hi[k]=Math.max(hi[k],P[i*3+k]); } const cz=(lo[2]+hi[2])/2, cx=(lo[0]+hi[0])/2, w=W.find(w=>Math.hypot(w.cx-cx,w.cz-cz)<.4); if(w){ w.v.push(...c); for(let k=0;k<3;k++){ w.lo[k]=Math.min(w.lo[k],lo[k]); w.hi[k]=Math.max(w.hi[k],hi[k]); } } else W.push({cx,cz,lo,hi,v:[...c]}); }
    for(const w of W){ const r=(w.hi[1]-w.lo[1])/2, cy=(w.hi[1]+w.lo[1])/2, cz=(w.hi[2]+w.lo[2])/2, near=(p,t)=>{ let b=w.v[0],bd=1e9; for(const i of w.v){ if(!t(m.N[i*3])) continue; const d=Math.hypot(P[i*3]-p[0],P[i*3+1]-p[1],P[i*3+2]-p[2]); if(d<bd){bd=d;b=i} } return b; }, ring=[]; let tread=w.v[0]; for(const i of w.v) if(Math.hypot(P[i*3+1]-cy,P[i*3+2]-cz)>r*.985&&Math.abs(m.N[i*3])<.6) tread=i;
      for(let k=0;k<8;k++){ const a=(k+.5)*Math.PI/4, ny=Math.sin(a), nz=Math.cos(a), p=x=>[x,cy+r/Math.cos(Math.PI/8)*.97*ny,cz+r*1.04*nz]; ring.push([put(p(w.lo[0]),[0,ny,nz],tread),put(p(w.hi[0]),[0,ny,nz],tread),put(p(w.lo[0]),[-1,0,0],near(p(w.lo[0]),x=>x<-.5)),put(p(w.hi[0]),[1,0,0],near(p(w.hi[0]),x=>x>.5))]); }
      for(let k=0;k<8;k++){ const a=ring[k],b=ring[(k+1)%8]; X.push(a[0],b[1],b[0],a[0],a[1],b[1]); if(k>0&&k<7){ X.push(ring[0][3],b[3],a[3]); X.push(ring[0][2],a[2],b[2]); } } }
    // blades
    for(const c of comps(2)){ const y=c.map(i=>[P[i*3],P[i*3+1],P[i*3+2]]), e=[0,1,2].map(k=>y.reduce((a,p)=>a+p[k],0)/y.length), far1=y.reduce((a,p)=>Math.hypot(p[0]-e[0],p[1]-e[1],p[2]-e[2])>Math.hypot(a[0]-e[0],a[1]-e[1],a[2]-e[2])?p:a), d=far1.map((v,k)=>v-e[k]), dl=Math.hypot(...d); if(dl<.3) continue; const u=d.map(v=>v/dl), s=y.map(p=>p.reduce((a,v,k)=>a+(v-e[k])*u[k],0)), a0=Math.min(...s), a1=Math.max(...s); let wv=[0,0,0],wl=0; y.forEach((p,j)=>{ const r=p.map((v,k)=>v-e[k]-s[j]*u[k]), l=Math.hypot(...r); if(l>wl){wl=l;wv=r} }); const nn=[u[1]*wv[2]-u[2]*wv[1],u[2]*wv[0]-u[0]*wv[2],u[0]*wv[1]-u[1]*wv[0]], nl=Math.hypot(...nn)||1;
      for(const g of [1,-1]){ const q=[[a0,-.7],[a1,-.7],[a1,.7],[a0,.7]].map(([t,w])=>put(e.map((v,k)=>v+u[k]*t+wv[k]*w),nn.map(v=>g*v/nl),c[0])); X.push(...(g>0?[q[0],q[1],q[2],q[0],q[2],q[3]]:[q[0],q[2],q[1],q[0],q[3],q[2]])); } }
    const A=[], cc=(T,a,b)=>{const q=new T(a.length+b.length); q.set(a); q.set(b,a.length); return q}, R=[]; [26,76,40,46,12,12,8,10,12,14,10].forEach((k,j)=>{ const q=only(m,t=>t===5+j); if(!q) return; const I=simp(q,k,.3,UVW,0); R.push(I.length/3); for(const i of I) A.push(i); });
    const h=simp(only(m,t=>t<2),n-X.length/3-A.length/3,.12,UVW,0); for(const i of h) A.push(i); console.log('far: wheels',W.length,'extra',X.length/3,'parts',R.join(),'hull',h.length/3);
    return [{P:cc(Float32Array,P,V.P),N:cc(Float32Array,m.N,V.N),U:cc(Float32Array,m.U,V.U),T:cc(Uint8Array,m.T,V.T),L:cc(Uint8Array,m.L,V.L)},new Uint32Array([...A,...X])]; };
'''
a="if(d) m=cat(g.body,d);"; assert a in b; b=b.replace(a,"if(d) m=cat(g.body,{...d,T:new Uint8Array(d.T.length)});") # door numbers must not be read as body labels
a="  const isG=t=>"; assert a in b; b=b.replace(a,FAR+a,1)
a="} else I=simp(m,LV[n][l],[.012,.04,.12][l],UVW,l<2); }"; assert a in b; b=b.replace(a,"} else if(l===2&&n==='body') { const [q,I2]=far(m,LV[n][l]); m=q; I=I2; } else I=simp(m,LV[n][l],[.012,.04,.12][l],UVW,l<2); }")
a="const kp=n==='body'&&only(m,t=>t===2); if(kp&&l<2){ const r=only(m,t=>t!==2), A=simp(r,LV[n][l]-kp.I.length/3*(l?.5:0),[.012,.04][l],UVW,1); I=new Uint32Array([...A,...kp.I]); }"; assert a in b; b=b.replace(a,"const kp=n==='body'&&only(m,t=>t===2); if(kp&&l<2){ const wh=only(m,t=>t===3), WI=l?simp(wh,470,.02,6,0):wh.I, r=only(m,t=>t!==2&&t!==3), A=simp(r,LV[n][l]-(kp.I.length+WI.length)/3,[.012,.04][l],UVW,1); I=new Uint32Array([...A,...kp.I,...WI]); }") # wheels stay whole close up, so that no slit opens between tyre and hub
b=b.replace("// copy of build4.mjs","// c208: copy of dev/build5.mjs for a small aircraft (about 10,000 / 3,000 / 500 triangles)\n// copy of build4.mjs"); open(W4+'dev/c208/build.mjs','w').write(b)
open(W4+'dev/c208/make.sh','w').write('''#!/bin/bash
# make.sh [livery ...]: Cessna 208B freighter. prep.py -> xml/c208.ac, paint.py -> pictures, mkcfg.py -> cfg/c208.json, then like dev/frt.sh with its own frt.py and build.mjs
cd "$(dirname "$0")/../.."; T=c208; P=${PAGE:-../p4}; mkdir -p full/$T liv/$T $P/$T
../venv/bin/python -I dev/c208/frt.py $T full/$T > full/$T.log 2>&1 || { tail -12 full/$T.log; exit 1; }
grep -E "without|settled|islands|cut doors|no hole|corners|tris|windows|smooth" full/$T.log
../venv/bin/python -I bake.py $T full/$T liv/$T "$@" 2>&1 | tail -20; node dev/c208/build.mjs full n $T | tail -4; ./install.sh $P $T; cp liv/$T/*.webp $P/$T/
''')
