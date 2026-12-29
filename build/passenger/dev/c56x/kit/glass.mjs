// glass.mjs: which corners of a model are the glass of the cockpit. The panes have no paint of their own, so a simplifier lets the skin grow over them.
// cfg/<type>.json: "farglass": {"within":6}  the panes in the dark colour of `asglass`, at most so many metres behind the nose
//                  "farglass": {"within":6,"pic":"_small\\.png$","box":[0,.75,.6,1]}  panes that have a place in a picture: its name and, in that picture, the part (u0,v0,u1,v1; v from below) where they are
import fs from 'fs';
const HERE=new URL('.',import.meta.url).pathname;
export const cfgOf=id=>{ try{ return JSON.parse(fs.readFileSync(`${HERE}cfg/${id}.json`,'utf8')); }catch{ return {}; } };
//                  "holdglass": 1 (the same panes) or one of its own, {"within":99,"pic":...} for every window: build6.mjs keeps their corners in the first two shapes. A list of several is fine too: {"within":99,"colour":[173,176,178]} keeps the corners of every seal in that plain colour, "from":12.5 begins so many metres behind the nose
//                  "exact":1 beside a pic and its box: only the corners that lie in the box themselves, not all of the pieces of the picture that begin in it
/** A test for corner v. U: places in the picture as the model has them, v from above; z(v): metres of the page */
export function panes(id,U,z,nose,key='farglass',one){ const c=cfgOf(id), g=one||(c[key]===1?c.farglass:c[key]); if(!g) return null; if(Array.isArray(g)){ const F=g.map(q=>panes(id,U,z,nose,key,q)).filter(Boolean); return v=>F.some(f=>f(v)); } const L=JSON.parse(fs.readFileSync(`${HERE}full/${id}/layout.json`,'utf8')), W=L.W,H=L.H, far=nose+(g.within||6), near=nose+(g.from??-9);
  if(g.pic&&g.exact){ const re=new RegExp(g.pic), b=g.box, R=L.isl.filter(q=>re.test(q.tex)&&q.box[0]<b[2]&&q.box[2]>b[0]&&q.box[1]<b[3]&&q.box[3]>b[1]); return v=>z(v)<far&&z(v)>near&&R.some(({pos:[x,y,w,h],box:q})=>{ const f=(U[v*2]*W-x)/w, k=(U[v*2+1]*H-y)/h; if(f<-.01||f>1.01||k<-.01||k>1.01) return false; const u=q[0]+f*(q[2]-q[0]), t=q[3]-k*(q[3]-q[1]); return u>b[0]&&u<b[2]&&t>b[1]&&t<b[3]; }); }
  if(g.pic){ const re=new RegExp(g.pic), b=g.box||[0,0,1,1], R=L.isl.filter(q=>re.test(q.tex)&&q.box[0]<b[2]&&q.box[2]>b[0]&&q.box[1]>=b[1]&&q.box[1]<b[3]).map(q=>q.pos); return v=>z(v)<far&&z(v)>near&&R.some(([x,y,w,h])=>U[v*2]*W>x-1&&U[v*2]*W<x+w+1&&U[v*2+1]*H>y-1&&U[v*2+1]*H<y+h+1); }
  const ks=L.swatches.map((c,k)=>[c,k]).filter(([c])=>Math.max(...c.map((x,j)=>Math.abs(x-(g.colour||[30,35,42])[j])))<3).map(q=>q[1]); return v=>z(v)<far&&z(v)>near&&U[v*2+1]*H>H-16&&ks.includes(Math.floor(U[v*2]*W/16)); }
