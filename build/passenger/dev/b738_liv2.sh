#!/bin/bash
# closed doors of all liveries: b738_liv2.sh type   (right front, right rear, left front, left rear)
cd "$(dirname "$0")/.."; T=$1; export PAGE=${PAGE:-../p4}
node - $T <<'J'
const fs=require('fs'),t=process.argv[2],m=JSON.parse(fs.readFileSync(process.env.PAGE+'/meta.json'))[t],L=m.len,fz=-34+L/2,n=-L/2,b=L/2;
const ls=fs.readdirSync(process.env.PAGE+'/'+t).filter(f=>f.endsWith('.webp')).map(f=>f.slice(0,-5)),shots=[];
const V=[[12,2.6,n+7.5,1,2.6,n+7.5],[12,2.6,b-10,1,2.6,b-10],[-12,2.6,n+7.5,-1,2.6,n+7.5],[-12,2.6,b-10,-1,2.6,b-10]];
for(const l of ls) V.forEach((v,i)=>shots.push({view:'stand',set:[['#type',t],['#paint',l],['#phase','parked']],open:0,gear:0,pos:[v[0],v[1],v[2]+fz],tgt:[v[3],v[4],v[5]+fz],out:`shots/${t}_d_${l}_${i}.png`}));
fs.writeFileSync(`shots/${t}_liv2.json`,JSON.stringify({w:800,h:330,bare:1,shots}));
J
node dev/b738_shot.js shots/${T}_liv2.json | grep -iE "error|PE " | grep -v "GL Driver"; ../venv/bin/python -I sheet.py shots/${T}_liv2.png 4 shots/${T}_d_*.png; echo shots/${T}_liv2.png
