# own.py: makes this type's own dev/cl60_full.py and cl60_build.mjs out of the shared dev/full2.py and build6.mjs. all.sh runs it. The changes:
# full: the smooth directions that prep.py gives (xml/cl60_n.npz) are used, before only types with cut-out doors got them. Objects called "near..." get the mark 3. build: those are only in the shape for close by; the body keeps more triangles there and its nose is not simplified at all.
import os; H=os.path.abspath(os.path.dirname(os.path.abspath(__file__))+'/../..')+'/'
def make(a,b,L):
    s=open(H+a).read()
    for x,y in L: assert s.count(x)==1,(a,s.count(x),x[:60]); s=s.replace(x,y)
    open(H+b,'w').write(s)
make('dev/full2.py','dev/cl60_full.py',[("re.search(C.get('keep','$^'),f[6]): p=2","re.search(C.get('keep','$^'),f[6]): p=3 if f[6].startswith('near') else 2"),
 ("NOR={} # face","NOR=dict(FN) if not CUT else {} # face")]) # without doors that are cut out of the skin the given directions were read and never used
make('build6.mjs','cl60_build.mjs',[("LV={body:[11500,3100,520],move:[6500,1500,110],","LV={body:[+(process.env.NEAR||12050),+(process.env.MID||2930),520],move:[6500,1500,110],"),
 ("let m=g[n]; if(l===2&&g.move)","let m=g[n]; if(n==='body'&&l) m=only(m,t=>t!==3); if(l===2&&g.move)"),("if(d) m=cat(g.body,d);","if(d) m=cat(m,d);"),
 ("const kp=n==='body'&&only(m,t=>t===2);","const kp=n==='body'&&only(m,t=>t>=2);"),("const r=only(m,t=>t!==2)","const r=only(hold(m,kp),t=>t<2)"),("[.012,.04][l],UVW,1); I=new Uint32Array([...A","[+(process.env.ERR||.004),.04][l],UVW,1); I=new Uint32Array([...A"),
 ("kp.I.length/3*(l?.5:0)","kp.I.length/3*(l?.5:1)"),("Math.min(S[0].length/3,850)","Math.min(S[0].length/3,950)"),("LV.body[1]-250","LV.body[1]-350"),
 ("quantizeNormal:10","quantizeNormal:8"), # directions in 8 bits: within half a degree, and a fifth off the file. The polished metal takes its shine from the picture, not from them
 ("const y=round(MeshoptSimplifier,m,x,[.968,.92][l]);","const y=l?round(MeshoptSimplifier,m,x,.92):{I:x.I,q:1};"), # close up the wheels stay as they are drawn
 ("const simp=(m,n,err,uw=UVW,lock=0)=>{","const simp=(m,n,err,uw,lock)=>{ if(m.I.length/3<=n) return m.I; const use=[...new Set(m.I)], id=new Map(use.map((v,k)=>[v,k])), pick=(a,k)=>{ const r=new a.constructor(use.length*k); use.forEach((v,i)=>{ for(let j=0;j<k;j++) r[i*k+j]=a[v*k+j]; }); return r; }; // only the points of this piece: a point of another piece at the same place lent its direction across a sharp edge\n    return simp0({P:pick(m.P,3),N:pick(m.N,3),U:pick(m.U,2),L:pick(m.L,1),I:Uint32Array.from(m.I,v=>id.get(v))},n,err,uw,lock).map(k=>use[k]); },\n  simp0=(m,n,err,uw=UVW,lock=0)=>{"),
 ("const only=(m,test)","const hold=(m,kp)=>{ const w=(P,v)=>[0,1,2].map(j=>Math.round(P[v*3+j]*1e4)).join(), S=new Set(); for(const v of new Set(kp.I)) S.add(w(kp.P,v)); const L=m.L.slice(); for(let v=0;v<L.length;v++){ const [x,y,z]=[Math.abs(m.P[v*3]),m.P[v*3+1],m.P[v*3+2]]; if(S.has(w(m.P,v))||(x>2.2&&x<3&&y>1.15&&y<1.4&&z>-.4&&z<.2)) L[v]=1; } return {...m,L}; }; // the points inside the inner spoiler stay, or it comes down to six triangles; and where the simplified skin touches a kept piece its points stay, or there would be a crack\nconst only=(m,test)")])
