#!/bin/bash
# one4.sh <type> <out>: six bigger pictures from the workshop's page, as the game shows them
cd "$(dirname "$0")/.."; export PAGE=${PAGE:-../p4}; T=$1; O=$2; P=${3:-Default}; node - "$T" "$P" "$4" <<'J'
const fs=require('fs'),[,,t,l,sp]=process.argv,m=JSON.parse(fs.readFileSync(process.env.PAGE+'/meta.json'))[t],fz=-34+m.len/2,L=m.len,n=-L/2;
const V=sp?JSON.parse(sp):[['a',0,0,[-L*.55,3.2,n-L*.35],[0,1.4,n+L*.42]],['b',1,0,[-L*.62,2.6,L*.55],[0,1.5,L*.02]],['c',0,0,[-4.6,2.2,n-3.4],[-.6,1.4,n+2.2]],['d',0,1,[L*.5,-1.2,n-L*.3],[0,1.4,n+L*.42]],['e',0,0,[-3.2,1.5,n-1.2],[-2.2,1.3,n+3]],['f',1,0,[-L*.40,1.8,L*.22],[-.6,1.4,L*.02]]];
fs.writeFileSync(`shots/${t}_4.json`,JSON.stringify({w:1000,h:640,bare:1,shots:V.map(([k,o,g,p,q],i)=>{const u=g?5:0;return {view:'stand',set:i?[]:[['#type',t],['#paint',l],['#phase','parked']],open:o,gear:g?.18+.82*g:0,pos:[p[0],p[1]+u,p[2]+fz],tgt:[q[0],q[1]+u,q[2]+fz],out:`shots/${t}_4${k}.png`}})}));
J
node shot.js shots/${T}_4.json | grep -iE "error|PE |warn" | grep -v "GL Driver"; F=$(node -e "console.log(JSON.parse(require('fs').readFileSync('shots/${T}_4.json')).shots.map(s=>s.out).join(' '))"); ../venv/bin/python -I - $O $F <<'P'
import sys; from PIL import Image
f=[Image.open(p) for p in sys.argv[2:]]; w,h=f[0].size; o=Image.new('RGB',(w*2,h*((len(f)+1)//2)))
for i,p in enumerate(f): o.paste(p,(w*(i%2),h*(i//2)))
o.save(sys.argv[1])
P
