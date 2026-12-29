# usage: build6.py   -> build6_pc24.mjs: the common last build with five changes for this aircraft; fardoors_pc24.mjs: the common step for the doors of the lighter shapes with one
import os
W4=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); s=open(W4+'/build6.mjs').read()
def put(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a); s=s.replace(a,b)
put('const y=round(MeshoptSimplifier,m,x,[.968,.92][l]);','const y=l?round(MeshoptSimplifier,m,x,.93):{I:x.I,q:1};') # wheels keep every corner close up: seen from two metres a tyre with twelve sides is not round
put('let tw={sheets:[]};','let tw={sheets:[]}; const near=g.move;'); put('for(const h of tw.sheets)','for(const h of l?tw.sheets:[])') # and so do the doors of the gear, with their edges: the common way makes them thin sheets without
put('body:[11500,3100,520]','body:[12800,3080,505]') # the shape is drawn within the limit and is not simplified at all close up
put("const out=new Document()","""const far=(()=>{ const m=g.body, V=rd(d+'/body.V',Float32Array); for(let i=1;i<V.length;i+=2) V[i]=1-V[i]; const at=new Map(), to=[]; for(let i=0;i<m.P.length/3;i++){ const k=[...m.P.subarray(i*3,i*3+3)].map(x=>x.toFixed(3)).join()+[...m.N.subarray(i*3,i*3+3)].map(x=>x.toFixed(1)).join()+V[i*2].toFixed(4)+V[i*2+1].toFixed(4)+m.T[i]; if(!at.has(k)) at.set(k,i); to.push(at.get(k)); } return {...m,U:V,I:m.I.map(i=>to[i])}; })(); // see far.py
  const out=new Document()""")
put('let m=g[n]; if(l===2&&g.move)',"let m=l&&n==='body'?far:!l&&n==='move'?near:g[n]; if(l===2&&g.move)"); put('m=cat(g.body,d)','m=cat(far,d)')
put('quantizeNormal:10','quantizeNormal:9') # saves 5 kB; a tenth of a degree at most
open(W4+'/build6_pc24.mjs','w').write(s)
s=open(W4+'/fardoors.mjs').read() # the rubber of the front door is even grey close by. In the lighter shapes its few points would paint most of the door grey, so there they take their place in the body's picture (far.py)
put("  const doors=M.doors.map(","  { const rd=f=>{ const b=fs.readFileSync(`full/${id}/move.${f}`); return new Float32Array(b.buffer.slice(b.byteOffset,b.byteOffset+b.length)); }, P=rd('P'), U=rd('U'), V=rd('V'), W=[]; for(let i=0;i<P.length/3;i++) if(Math.abs(U[i*2]-V[i*2])+Math.abs(U[i*2+1]-V[i*2+1])>1e-4) W.push(i); let n=0; for(let i=0;i<full.P.length/3;i++){ let best=1e9, w=-1; for(const k of W){ const e=Math.hypot(P[k*3]-full.P[i*3],P[k*3+1]-full.P[i*3+1],P[k*3+2]-full.P[i*3+2])+Math.hypot(U[k*2]-full.U[i*2],1-U[k*2+1]-full.U[i*2+1]); if(e<best){ best=e; w=k; } } if(best<.004){ full.U[i*2]=V[w*2]; full.U[i*2+1]=1-V[w*2+1]; n++; } } console.log(id,'points of the rubber on the door:',n,'of',W.length); }\n  const doors=M.doors.map(")
put("else { src.getElement(v,e); set(k,e); } }","else { src.getElement(v,e); if(name==='TEXCOORD_0'){ e[0]=full.U[v*2]; e[1]=full.U[v*2+1]; } set(k,e); } }")
open(W4+'/fardoors_pc24.mjs','w').write(s)
