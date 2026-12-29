#!/bin/bash
# own copy of the test page (links to ../p4) whose airline lists come from the installed pictures, so new airlines can be looked at. Use with PAGE=dev/a359_pg
cd "$(dirname "$0")/.."; mkdir -p dev/a359_pg; for f in ../p4/*; do b=$(basename $f); [ $b = app.js ] || ln -sfn $(realpath $f) dev/a359_pg/$b; done
node - <<'J'
const fs=require('fs'); let s=fs.readFileSync('../p4/app.js','utf8'); const l={};
for(const t of fs.readdirSync('../p4')){ if(!fs.existsSync(`../p4/${t}/model.json`)&&!fs.existsSync(`../p4/${t}/model.glb`)) continue; const n=fs.readdirSync('../p4/'+t).filter(f=>f.endsWith('.webp')).map(f=>f.slice(0,-5)); if(n.length) l[t]=n; }
const i=s.indexOf('const LIV = {'), j=s.indexOf('\n',i); s=s.slice(0,j)+`\nObject.assign(LIV, ${JSON.stringify({a359:l.a359||[],a388:l.a388||[]})});`+s.slice(j); s=s.replace(/maxPolarAngle *= *[^;,]+/g,'maxPolarAngle = 3.1'); fs.writeFileSync('dev/a359_pg/app.js',s);
J
