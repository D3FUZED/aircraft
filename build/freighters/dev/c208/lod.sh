#!/bin/bash
# lighter meshes 1 and 2 forced at close range (temporary page copies pg1, pg2)
cd "$(dirname "$0")/../.."
for l in 1 2; do node -e '
const l=+process.argv[1],V=[[{},[-14,4,-6],[0,1.8,.5]],[{M1:1,C1:1,C2:1},[-9,2.6,7],[0,1.6,1]],[{},[-20,3,-24],[0,1.8,0]]];
require("fs").writeFileSync("shots/c208_lod"+l+".json",JSON.stringify({w:760,h:470,bare:1,shots:V.map(([o,p,g],i)=>({view:"stand",set:i?[]:[["#type","c208"],["#paint","FedEx"],["#phase","parked"]],open:o,gear:0,pos:[p[0],p[1],p[2]-27.66],tgt:[g[0],g[1],g[2]-27.66],out:`shots/c208_lod${l}${i}.png`}))}))' $l
PAGE=dev/c208/pg$l node shot.js shots/c208_lod$l.json | grep -v "GL Driver" | cut -c1-200; done
../venv/bin/python -I sheet.py shots/c208_lod.png 2 shots/c208_lod{10,20,11,21,12,22}.png
