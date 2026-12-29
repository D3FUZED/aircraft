#!/bin/bash
# liv_sheet.sh <type> <livery ...>: left and right side of every livery -> shots/<type>_liv.png
cd "$(dirname "$0")/.."; export PAGE=${PAGE:-dev/page}; T=$1; shift
node - $T "$@" <<'J'
const fs=require('fs'),[,,t,...L]=process.argv,m=JSON.parse(fs.readFileSync(process.env.PAGE+'/meta.json'))[t],fz=-34+m.len/2,l=m.len,H=m.crown,S=[];
for(const v of L) for(const s of [-1,1]) S.push({view:'stand',set:[['#type',t],['#paint',v],['#phase','parked']],open:0,gear:0,pos:[s*l*.8,H*.95,-l*.1+fz],tgt:[0,H*.8,fz],out:`shots/${t}_liv_${v}_${s<0?'L':'R'}.png`});
fs.writeFileSync(`shots/${t}_liv.json`,JSON.stringify({w:950,h:330,bare:1,shots:S}));
J
node dev/ejet_shot.js shots/${T}_liv.json | grep -v "GL Driver" | grep -iE "missing"; F=$(node -e "console.log(JSON.parse(require('fs').readFileSync('shots/${T}_liv.json')).shots.map(s=>s.out).join(' '))"); ../venv/bin/python -I sheet.py shots/${T}_liv.png 2 $F; echo shots/${T}_liv.png
