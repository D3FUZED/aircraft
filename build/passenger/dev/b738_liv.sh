#!/bin/bash
# all liveries of a type, left and right side, in one sheet: b738_liv.sh type
cd "$(dirname "$0")/.."; T=$1; export PAGE=${PAGE:-../p4}
node - $T <<'J'
const fs=require('fs'),t=process.argv[2],m=JSON.parse(fs.readFileSync(process.env.PAGE+'/meta.json'))[t],L=m.len,fz=-34+L/2;
const ls=fs.readdirSync(process.env.PAGE+'/'+t).filter(f=>f.endsWith('.webp')).map(f=>f.slice(0,-5)),shots=[];
for(const l of ls) for(const s of [-1,1]) shots.push({view:'stand',set:[['#type',t],['#paint',l],['#phase','parked']],open:0,gear:0,pos:[s*L*.98,5,fz-6],tgt:[0,4.2,fz],out:`shots/${t}_l_${l}_${s<0?'L':'R'}.png`});
fs.writeFileSync(`shots/${t}_liv.json`,JSON.stringify({w:1000,h:330,bare:1,shots}));
J
node dev/b738_shot.js shots/${T}_liv.json | grep -iE "error|PE " | grep -v "GL Driver"; ../venv/bin/python -I sheet.py shots/${T}_liv.png ${2:-4} shots/${T}_l_*.png; echo shots/${T}_liv.png
