#!/bin/bash
# dev/big/out.sh <type>: the finished aircraft from the page to /work/out/<type>/ : model.json, pictures, its entries for meta.json and lights.json, and under source/ everything it was made from.
# Only when it is finished: the network folder is slow and each file is written once. OUT=/some/folder writes elsewhere.
cd "$(dirname "$0")/../.."; T=$1; [ -n "$T" ] && [ -f "cfg/$T.json" ] || { echo "which type? no cfg/$T.json"; exit 1; }; P=${PAGE:-../p4}; O=${OUT:-/work/out}; D=/work/out/$T; rm -rf "$D"; mkdir -p $D/source/cfg $D/source/dev $D/source/xml $O/$T || exit 1
cp $P/$T/model.json $P/$T/*.webp $D/; node - $T $P $D <<'J' || exit 1
const fs=require('fs'),[,,t,p,d]=process.argv,rd=f=>JSON.parse(fs.readFileSync(f)),m=rd(p+'/meta.json')[t],x=rd(p+'/extra.json')[t],l=rd(p+'/lights.json').types[t],n=rd(`${p}/${t}/model.json`).notice; if(!n) { console.log('STOP: model.json has no licence text. Put "credits" into dev/'+t+'/type.json and build again'); process.exit(1); }
fs.writeFileSync(d+'/meta.json',JSON.stringify({[t]:{name:x.name,liveries:x.liveries,...m}})); fs.writeFileSync(d+'/lights.json',JSON.stringify({[t]:l})); fs.writeFileSync(d+'/credits.json',JSON.stringify({[t]:rd('credits.json').sources[t]},null,1));
console.log(t,x.name,x.liveries.join(' '),'len',m.len,'span',m.span,'height',m.height,'tri',m.tri.join('/'),'kb',m.kb,fs.existsSync(`dev/${t}/lamps.json`)?'':'| lamps are BORROWED, not placed'); for(const q of m.doors) console.log(' ',q.name,q.kind,q.side<0?'left':'right',(q.lo[2]-m.nose).toFixed(2),'to',(q.hi[2]-m.nose).toFixed(2),'behind the nose, sill',q.lo[1].toFixed(2),'top',q.hi[1].toFixed(2));
J
cp cfg/$T.json $D/source/cfg/; cp xml/$T* $D/source/xml/ 2>/dev/null; cp -r dev/$T $D/source/dev/; cp -r dev/big $D/source/dev/; rm -rf $D/source/dev/$T/{__pycache__,look,*.pkl}; cp -r $D/. $O/$T/ && echo "written to $O/$T: $(cd $D; find . -type f | wc -l) files, $(du -sh $D | cut -f1)"
