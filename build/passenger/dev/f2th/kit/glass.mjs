// glass.mjs: which corners of a model are the glass of the cockpit. The panes have no paint of their own, so a simplifier lets the skin grow over them.
// cfg/<type>.json: "farglass": {"within":6}  the panes in the dark colour of `asglass`, at most so many metres behind the nose
//                  "farglass": {"within":6,"pic":"_small\\.png$","box":[0,.75,.6,1]}  panes that have a place in a picture: its name and, in that picture, the part (u0,v0,u1,v1; v from below) where they are
import fs from 'fs';
const HERE=new URL('.',import.meta.url).pathname;
export const cfgOf=id=>{ try{ return JSON.parse(fs.readFileSync(`${HERE}cfg/${id}.json`,'utf8')); }catch{ return {}; } };
//                  "holdglass": 1 (the same panes) or one of its own, {"within":99,"pic":...} for every window: build6.mjs keeps their corners in the first two shapes
/** A test for corner v. U: places in the picture as the model has them, v from above; z(v): metres of the page */
export function panes(id,U,z,nose,key='farglass'){ const c=cfgOf(id), g=c[key]===1?c.farglass:c[key]; if(!g) return null; const L=JSON.parse(fs.readFileSync(`${HERE}full/${id}/layout.json`,'utf8')), W=L.W,H=L.H, far=nose+(g.within||6);
  if(g.pic){ const re=new RegExp(g.pic), b=g.box||[0,0,1,1], R=L.isl.filter(q=>re.test(q.tex)&&q.box[0]<b[2]&&q.box[2]>b[0]&&q.box[1]>=b[1]&&q.box[1]<b[3]).map(q=>q.pos); return v=>z(v)<far&&R.some(([x,y,w,h])=>U[v*2]*W>x-1&&U[v*2]*W<x+w+1&&U[v*2+1]*H>y-1&&U[v*2+1]*H<y+h+1); }
  const ks=L.swatches.map((c,k)=>[c,k]).filter(([c])=>Math.max(...c.map((x,j)=>Math.abs(x-(g.colour||[30,35,42])[j])))<3).map(q=>q[1]); return v=>z(v)<far&&U[v*2+1]*H>H-16&&ks.includes(Math.floor(U[v*2]*W/16)); }
/** A round pane with only n of its corners, evenly around it. A simplifier leaves a pane alone or takes it away. I: the triangles of one pane, P: places */
export function fewer(P,I,n){ const at=v=>[0,1,2].map(j=>P[v*3+j]), seen=new Map(); for(const v of I){ const k=at(v).map(x=>Math.round(x*2000)).join(); if(!seen.has(k)) seen.set(k,v); } const V=[...seen.values()]; if(V.length<=n) return [...I];
  const sub=(a,b)=>a.map((x,j)=>x-b[j]), cross=(a,b)=>[a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]], dot=(a,b)=>a[0]*b[0]+a[1]*b[1]+a[2]*b[2], N=[0,0,0]; for(let i=0;i<I.length;i+=3){ const c=cross(sub(at(I[i+1]),at(I[i])),sub(at(I[i+2]),at(I[i]))); for(let j=0;j<3;j++) N[j]+=c[j]; }
  const c=[0,1,2].map(j=>V.reduce((t,v)=>t+P[v*3+j],0)/V.length), up=Math.abs(N[1])>Math.abs(N[0])&&Math.abs(N[1])>Math.abs(N[2])?[0,0,1]:[0,1,0], l=Math.hypot(...N), z=N.map(x=>x/l), x=cross(up,z), y=cross(z,x), turn=v=>{ const d=sub(at(v),c); return Math.atan2(dot(d,y),dot(d,x)); }; V.sort((a,b)=>turn(a)-turn(b));
  const E=Array.from({length:n},(_,k)=>V[Math.round((k+.5)*V.length/n)%V.length]), R=[]; for(let k=1;k<n-1;k++) R.push(E[0],E[k],E[k+1]); return R; }
