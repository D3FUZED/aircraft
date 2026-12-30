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
