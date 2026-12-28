// reg.mjs <type> [page folder]: tells the workshop about a new type, from dev/<type>/type.json. Safe when several people do it at once, and as often as you like.
//   {"name": "Boeing 777F", "wide": 1, "doors": {"like": "b77w", "doors": {"M1": {"way": "keep", "secs": 60, "has_pack": 1}}}, "lampsLike": "b772"}
//   "credits": {"label": "777 freighter", "date": "27 December 2026", "from": ["github.com/franck-vmd/Boeing-777-Flightgear `cfa61378...`"], "authors": "..."}   ("copyright" too, when the source has such a line)
// credits -> credits.json (notice.py writes it into model.json; without it model.json has NO licence text, and nothing warns)
// doors -> types[<type>] in doorspec.json (for finish.py); name and every .webp in <page>/<type>/ -> <page>/extra.json; lamps from dev/<type>/lamps.json, or those of lampsLike until you have placed your own -> <page>/lights.json
import fs from 'fs'; import path from 'path'; import {execFileSync} from 'child_process'; import {fileURLToPath} from 'url';
const W=path.resolve(path.dirname(fileURLToPath(import.meta.url)),'../..'), [,me,t,pg='../p4']=process.argv, P=path.resolve(W,pg);
if(!process.env.LOCKED){ execFileSync('flock',[W+'/.lock','node',me,t,P],{stdio:'inherit',env:{...process.env,LOCKED:'1'}}); process.exit(); }
const rd=f=>JSON.parse(fs.readFileSync(f)), wr=(f,d,i)=>{ fs.writeFileSync(f+'.tmp',JSON.stringify(d,null,i)); fs.renameSync(f+'.tmp',f); };
const D=`${W}/dev/${t}/`, T=rd(D+'type.json');
if(T.doors){ const f=W+'/doorspec.json', s=rd(f); if(JSON.stringify(s.types[t])!==JSON.stringify(T.doors)){ s.types[t]=T.doors; wr(f,s,1); console.log('doorspec.json:',t); } }
if(T.credits){ const f=W+'/credits.json', c=rd(f), n={...T.credits,types:[t]}; if(JSON.stringify(c.sources[t])!==JSON.stringify(n)||c.names[t]!==T.name){ c.sources[t]=n; c.names[t]=T.name; wr(f,c,1); console.log('credits.json:',t); } } else if(!rd(W+'/credits.json').sources[t]) console.log('WARNING: no credits in dev/'+t+'/type.json: model.json will have no licence text');
const X=fs.existsSync(P+'/extra.json')?rd(P+'/extra.json'):{}, L=fs.existsSync(`${P}/${t}`)?fs.readdirSync(`${P}/${t}`).filter(f=>f.endsWith('.webp')).map(f=>f.slice(0,-5)).sort((a,b)=>(b==='Default')-(a==='Default')||a.localeCompare(b)):[];
if(L.length){ X[t]={name:T.name,liveries:L,wide:T.wide?1:0}; wr(P+'/extra.json',X,1); }
const G=rd(P+'/lights.json'), own=D+'lamps.json'; if(fs.existsSync(own)) G.types[t]=rd(own); else if(!G.types[t]) G.types[t]=G.types[T.lampsLike||'b772']; wr(P+'/lights.json',G);
console.log(t,T.name,'| paints on the page:',L.join(' ')||'none yet','| lamps:',fs.existsSync(own)?'own':'borrowed or from before');
