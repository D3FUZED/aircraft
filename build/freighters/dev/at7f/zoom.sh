#!/bin/bash
# close-ups like dev/at76_zoom.sh, but the list of cameras and the pictures keep the name of this type: zoom.sh <type to look at> <livery> <sheet>
cd "$(dirname "$0")/../.."; export PAGE=../p4; T=$1; cat > dev/at7f/cams.lst
node - $T $2 <<'J'
const fs=require('fs'),[,,t,l]=process.argv,m=JSON.parse(fs.readFileSync(process.env.PAGE+'/meta.json'))[t],fz=-34+m.len/2;
const shots=fs.readFileSync('dev/at7f/cams.lst','utf8').trim().split('\n').map((q,i)=>{const p=q.trim().split(/\s+/),n=p.map(Number),L=n[1]>0?5:0;return {view:'stand',set:i?[]:[['#type',t],['#paint',l],['#phase','parked']],open:n[0],gear:n[1]?.18+.82*n[1]:0,pos:[n[2],n[3]+L,n[4]+fz],tgt:[n[5],n[6]+L,n[7]+fz],out:`shots/at7f_z_${p[8]}.png`}});
fs.writeFileSync('shots/at7f_zoom.json',JSON.stringify({w:900,h:600,bare:1,shots}));
J
node shot.js shots/at7f_zoom.json | grep -v "GL Driver" | grep -iE "error|warn"; F=$(node -e "console.log(JSON.parse(require('fs').readFileSync('shots/at7f_zoom.json')).shots.map(s=>s.out).join(' '))"); ../venv/bin/python -I sheet.py shots/at7f_zoom_$3.png ${COL:-3} $F
