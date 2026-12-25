#!/bin/bash
# zoom.sh <out> <livery> then groups of: open gear cx cy cz tx ty tz   -> 3 columns
cd /work/w4; export PAGE=${PAGE:-dev/b763/page}; T=${T:-b763}
node - "$T" "$@" <<'J'
const fs=require('fs'),[,,t,o,l,...q]=process.argv,n=q.map(Number),m=JSON.parse(fs.readFileSync(process.env.PAGE+'/meta.json'))[t],fz=-34+m.len/2,S=[];
for(let i=0;i<n.length;i+=8){const [a,g,...p]=n.slice(i,i+8),L=g>0?5:0; S.push({view:'stand',set:i?[]:[['#type',t],['#paint',l],['#phase','parked']],open:a,gear:g?.18+.82*g:0,pos:[p[0],p[1]+L,p[2]+fz],tgt:[p[3],p[4]+L,p[5]+fz],out:`shots/${t}_z${i/8}.png`});}
fs.writeFileSync(`shots/${t}_zoom.json`,JSON.stringify({w:660,h:560,bare:1,shots:S}));
J
node shot.js shots/${T}_zoom.json | grep -iE "PE|error"; F=$(node -e "console.log(JSON.parse(require('fs').readFileSync('shots/${T}_zoom.json')).shots.map(s=>s.out).join(' '))"); ../venv/bin/python -I sheet.py dev/b763/$1.png 3 $F
