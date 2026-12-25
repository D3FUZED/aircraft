#!/bin/bash
# frv.sh <type> <livery>: six pictures of a freighter -> shots/<type>_fr.png
cd "$(dirname "$0")/.."; T=$1; L=$2; export PAGE=${PAGE:-../p4}
node - "$T" "$L" <<'J'
const fs=require('fs'),[,,t,l]=process.argv,m=JSON.parse(fs.readFileSync(process.env.PAGE+'/meta.json'))[t],fz=-34+m.len/2,L=m.len,H=m.crown,n=-L/2,d=m.doors.find(q=>q.name==='M1')||m.doors[0],dz=(d.lo[2]+d.hi[2])/2;
const V=[['threeq',{M1:1,C1:1,C2:1},[-L*.42,H*1.5,n-L*.12],[0,H*.5,n+L*.3]],['door',{M1:1},[-11,H*.95,dz-3.5],[-.5,H*.68,dz+.4]],['half',{M1:.6},[-13,H*.7,dz-7],[-1,H*.72,dz]],['closed',{},[-13,H*.75,dz-5],[-1,H*.6,dz+2]],['left',{},[-L*1.35,H*.6,0],[0,H*.6,0]],['right',{C1:1,C2:1,R1:1},[L*.5,H*1.1,n-L*.05],[0,H*.45,n+L*.33]]];
fs.writeFileSync(`shots/${t}_fr.json`,JSON.stringify({w:760,h:470,bare:1,shots:V.map(([k,o,p,g],i)=>({view:'stand',set:i?[]:[['#type',t],['#paint',l],['#phase','parked']],open:o,gear:0,pos:[p[0],p[1],p[2]+fz],tgt:[g[0],g[1],g[2]+fz],out:`shots/${t}_fr${i}.png`}))}));
J
node shot.js shots/${T}_fr.json | grep -v "GL Driver" | grep -iE "error|PE |warn"; ../venv/bin/python -I sheet.py shots/${T}_fr.png 2 shots/${T}_fr{0,1,2,3,4,5}.png
