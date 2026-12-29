#!/bin/bash
# one.sh <type> <livery> <open 0..1> <gear 0..1> x y z  tx ty tz [name]: one big picture (metres; z counted from the middle of the aircraft, nose negative)
cd "$(dirname "$0")/.."; export PAGE=${PAGE:-../p4}; node - "$@" <<'J'
const fs=require('fs'),[,,t,l,o,g,...q]=process.argv,n=q.map(Number),m=JSON.parse(fs.readFileSync(process.env.PAGE+'/meta.json'))[t],fz=-34+m.len/2,L=+g>0?5:0;
fs.writeFileSync(`shots/${t}_one.json`,JSON.stringify({w:1500,h:900,bare:1,shots:[{view:'stand',set:[['#type',t],['#paint',l],['#phase','parked']],open:+o,gear:+g?.18+.82*g:0,pos:[n[0],n[1]+L,n[2]+fz],tgt:[n[3],n[4]+L,n[5]+fz],out:`shots/${t}_${q[6]||'one'}.png`}]}));
J
node dev/b78_shot.js shots/$1_one.json | grep -v "GL Driver"
echo "note: p4/kit.js was fixed at 11:31; between 11:26 and 11:31 types with 3 or more doors looked closed at open=1. Look again at pictures from that time."
