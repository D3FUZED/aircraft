#!/bin/bash
# shots.sh <livery> <out name>: close looks at the freighter's doors, holds and wing root -> shots/b76f_<name>.png
cd "$(dirname "$0")/../.."; export PAGE=${PAGE:-../p4}; node - "$1" "$2" <<'J'
const fs=require('fs'),[,,l,nm]=process.argv,m=JSON.parse(fs.readFileSync(process.env.PAGE+'/meta.json')).b76f,fz=-34+m.len/2,n=-m.len/2;
const V=[['C1 in',{C1:1},[6.5,3.2,n+11.5],[0,3.3,n+11.4]],['C2',{C2:1},[8,3.4,n+34.5],[1,3.4,n+37.4]],['C3',{C3:1},[-8,2.6,n+43],[-1,3,n+40.6]],['L1',{L1:1},[-7,5.6,n+3.2],[-1.5,5.2,n+5.8]],
['M1 rear',{M1:1},[-4.6,5.7,n+9.8],[-.2,5.2,n+20]],['M1 front',{M1:1},[-4.4,5.7,n+14.2],[-.4,5.1,n+7]],['root L',{},[-10,8,n+34],[-2.3,4.6,n+29]],['root R',{},[10,9,n+16],[2.3,4.4,n+22]],
['fin',{},[14,10,n+38],[0,11.5,n+50]],['M1 inside',{M1:1},[1.6,5.8,n+18],[-1.4,5.2,n+10]],['C1 inside',{C1:1},[-.9,3.6,n+17.5],[.8,3.3,n+11]],['under',{},[-13,1.2,n+3],[0,3.4,n+16]]];
fs.writeFileSync('shots/b76f_x.json',JSON.stringify({w:640,h:430,bare:1,shots:V.map(([k,o,p,g],i)=>({view:'stand',set:i?[]:[['#type','b76f'],['#paint',l],['#phase','parked']],open:o,gear:0,pos:[p[0],p[1],p[2]+fz],tgt:[g[0],g[1],g[2]+fz],out:`shots/b76f_x${i}_${k.replace(/ /g,'_')}.png`}))}));
J
node shot.js shots/b76f_x.json | grep -v "GL Driver" | grep -iE "error|PE |warn"; ../venv/bin/python -I sheet.py shots/b76f_$2.png 3 $(node -e "console.log(JSON.parse(require('fs').readFileSync('shots/b76f_x.json')).shots.map(s=>s.out).join(' '))")
