#!/bin/bash
# dev/big/look.sh <type> <livery> <name> [columns] < list: pictures from any place -> shots/<type>_<name>.png. One line per picture:
#   label ; doors ; camera ; looks at ; gear        e.g.   main door ; M1:1 ; -14 6.5 41.3 ; -1 6 41.3 ; 0
# a point is: metres right of the middle (left is negative), metres above the ground, metres behind the nose. doors: M1:1,C1:.5 or - (all closed) or * (all open). gear: 0 down, 1 up, may be left out
cd "$(dirname "$0")/../.."; export PAGE=${PAGE:-../p4}; mkdir -p shots; cat > shots/$1_$3.lst; node - "$1" "$2" "$3" <<'J' || exit 1
const fs=require('fs'),[,,t,l,nm]=process.argv,m=JSON.parse(fs.readFileSync(process.env.PAGE+'/meta.json'))[t],fz=-34; if(!m){ console.log('not on the page yet:',t); process.exit(1); } const v=s=>s.trim().split(/\s+/).map(Number);
const S=fs.readFileSync(`shots/${t}_${nm}.lst`,'utf8').split('\n').filter(s=>s.trim()&&s.trim()[0]!=='#').map((s,i)=>{ const [k,d,p,g,ge]=s.split(';').map(x=>x.trim()), a=v(p), b=v(g), G=+(ge||0), up=G>0?5:0, o=d==='*'?1:d==='-'?{}:Object.fromEntries(d.split(',').map(x=>x.trim().split(':')).map(([n,x])=>[n,x===undefined?1:+x])), n=a.length===3&&b.length===3?0:console.log('bad line',s); return {view:'stand',set:i?[]:[['#type',t],['#paint',l],['#phase','parked']],open:o,gear:G?.18+.82*G:0,pos:[a[0],a[1]+up,a[2]+fz],tgt:[b[0],b[1]+up,b[2]+fz],out:`shots/${t}_${nm}_${String(i).padStart(2,'0')}_${k.replace(/[^\w.-]+/g,'_')}.png`}; });
fs.writeFileSync(`shots/${t}_${nm}.json`,JSON.stringify({w:+process.env.W||760,h:+process.env.H||470,bare:1,shots:S}));
J
rm -f shots/$1_$3_[0-9][0-9]_*.png; node shot.js shots/$1_$3.json | grep -v "GL Driver" | grep -iE "error|PE |warn"; ../venv/bin/python -I sheet.py shots/$1_$3.png ${4:-2} $(node -e "console.log(JSON.parse(require('fs').readFileSync('shots/$1_$3.json')).shots.map(s=>s.out).join(' '))"); echo shots/$1_$3.png
