#!/bin/bash
# low.sh <type> <livery> <gear 0..1> <open> x y z tx ty tz name : a look from below the ground: the ground is hidden
cd "$(dirname "$0")/../.."; export PAGE=${PAGE:-../p4}; node - "$@" <<'J'
const fs=require('fs'),[,,t,l,g,o,...q]=process.argv,n=q.map(Number),m=JSON.parse(fs.readFileSync(process.env.PAGE+'/meta.json'))[t],fz=-34+m.len/2,L=+g>0?5:0;
fs.writeFileSync(`shots/${t}_one.json`,JSON.stringify({w:1500,h:900,bare:1,shots:[{view:'stand',set:[['#type',t],['#paint',l],['#phase','parked']],open:+o,gear:+g?.18+.82*g:0,low:1,pos:[n[0],n[1]+L,n[2]+fz],tgt:[n[3],n[4]+L,n[5]+fz],out:`shots/${t}_${q[6]||'low'}.png`}]}));
J
sed "s#if(s.pos){#if(s.pos){if(s.low){T.ctl.maxPolarAngle=Math.PI;T.ctl.enabled=false}#" shot.js > shot_low.js; node shot_low.js shots/$1_one.json | grep -v "GL Driver"
