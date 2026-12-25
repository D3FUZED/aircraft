#!/bin/bash
# several close pictures in one sheet, also from below: b738_strip.sh type livery out cols  "open gear cx cy cz tx ty tz" ...
cd "$(dirname "$0")/.."; T=$1; L=$2; O=$3; C=$4; shift 4; export PAGE=${PAGE:-../p4}
node - $T $L "$@" <<'J'
const fs=require('fs'),[,,t,l,...a]=process.argv,m=JSON.parse(fs.readFileSync(process.env.PAGE+'/meta.json'))[t],fz=-34+m.len/2;
const shots=a.map((s,i)=>{const [o,g,...n]=s.trim().split(/\s+/).map(Number),L=g>0?5:0; return {view:'stand',set:i?[]:[['#type',t],['#paint',l],['#phase','parked']],open:o>=1?.99:o,gear:g?.18+.82*g:0,pos:[n[0],n[1]+L,n[2]+fz],tgt:[n[3],n[4]+L,n[5]+fz],out:`shots/${t}_z${i+1}.png`}});
fs.writeFileSync(`shots/${t}_strip.json`,JSON.stringify({w:1000,h:640,bare:1,shots}));
J
node dev/b738_shot.js shots/${T}_strip.json | grep -iE "error|PE " | grep -v "GL Driver"; F=(); for i in $(seq 1 $#); do F+=(shots/${T}_z$i.png); done
../venv/bin/python -I sheet.py shots/$O.png $C "${F[@]}"; echo shots/$O.png
