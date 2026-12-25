#!/bin/bash
# b78_many.sh <type> <out name> <columns> then one line per picture on stdin: livery open gear cx cy cz tx ty tz  -> shots/<type>_<out>.png (contact sheet)
cd "$(dirname "$0")/.."; export PAGE=${PAGE:-../p4}; node -e '
const fs=require("fs"),[,t,out]=process.argv,m=JSON.parse(fs.readFileSync(process.env.PAGE+"/meta.json"))[t],fz=-34+m.len/2;
const L=fs.readFileSync(0,"utf8").trim().split("\n").map(s=>s.trim().split(/\s+/));
fs.writeFileSync(`shots/${t}_${out}.json`,JSON.stringify({w:1200,h:720,bare:1,shots:L.map(([l,o,g,...q],i)=>{const n=q.map(Number),U=+g>0?5:0;return{view:"stand",set:[["#type",t],["#paint",l],["#phase","parked"]],open:+o,gear:+g?.18+.82*g:0,pos:[n[0],n[1]+U,n[2]+fz],tgt:[n[3],n[4]+U,n[5]+fz],out:`shots/${t}_${out}_${i}.png`}})}))' $1 $2
node dev/b78_shot.js shots/$1_$2.json | grep -v "GL Driver"
../venv/bin/python -I - $1 $2 $3 <<'P'
import sys,json
from PIL import Image
t,o,c=sys.argv[1:4]; c=int(c); S=json.load(open(f'shots/{t}_{o}.json'))['shots']; I=[Image.open(s['out']).convert('RGB') for s in S]; w,h=I[0].size; k=min(1,2000/(w*c)); w,h=int(w*k),int(h*k); r=-(-len(I)//c); Z=Image.new('RGB',(w*c,h*r))
for i,im in enumerate(I): Z.paste(im.resize((w,h),Image.LANCZOS),(i%c*w,i//c*h))
Z.save(f'shots/{t}_{o}.png'); print(Z.size)
P
