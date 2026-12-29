#!/bin/bash
# views.sh <type> <livery> [set]  -> shots/<type>_<set>.png. sets: doors, gear, sides, all (default)
cd "$(dirname "$0")"; T=$1; L=$2; K=${3:-all}; PAGE=${PAGE:-../p4}; export PAGE
node - "$T" "$L" "$K" <<'J'
const fs=require('fs'),[,,t,l,k]=process.argv,m=JSON.parse(fs.readFileSync(process.env.PAGE+'/meta.json'))[t],fz=-34+m.len/2,L=m.len,H=m.crown,n=-L/2;
const mg=(m.moves||[]).filter(p=>p.ch==='G'&&p.steps.length).flatMap(p=>p.steps.map(s=>s.c)).filter(c=>Math.abs(c[0])>1&&c[2]>-L*.2); const mz=mg.length?mg.reduce((a,c)=>a+c[2],0)/mg.length:0;
const V={
 doors:[['open1 left front',1,0,[-13,H*.8,n+1],[-1.5,H*.55,n+L*.13]],['open1 right front',1,0,[15,H*.75,n+1],[1.5,H*.45,n+L*.2]],['open1 left rear',1,0,[-15,H*.8,-n*.95],[-1,H*.55,-n*.55]],['open1 right rear',1,0,[16,H*.75,-n*.95],[1,H*.45,-n*.5]],['half open right',.5,0,[17,H*.8,n+L*.1],[1,H*.45,n+L*.25]],['closed right',0,0,[17,H*.8,n+L*.1],[1,H*.45,n+L*.25]]],
 gear:[...[0,.12,.3,.5,.75,1].map(g=>['main '+g,0,g,[-H*1.35,.7,mz+H*1.5],[-1,H*.3,mz-1]]),...[0,.12,.3,.5,.75,1].map(g=>['nose '+g,0,g,[-H*1.05,.5,n+L*.02],[0,H*.24,n+L*.14]])],
 below:[...[0,.4,1].map(g=>['below '+g,0,g,[-9,-3.5,n+L*.2],[0,H*.3,n+L*.42]])],
 sides:[['left side',0,0,[-L*1.45,H*.6,0],[0,H*.6,0]],['right side',0,0,[L*1.45,H*.6,0],[0,H*.6,0]],['three quarter',1,0,[L*.55,H*1.3,n-L*.25],[0,H*.45,0]],['three quarter up',0,1,[-L*.5,1,n-L*.25],[0,H*.45,0]]]};
const pick=k==='all'?['sides','doors','gear']:[k]; const shots=[]; let i=0; for(const q of pick) for(const [name,o,g,p,tg] of V[q]){ const lift=g>0?5:0, a=v=>[v[0],v[1]+(q==='below'?6:lift),v[2]+fz]; shots.push({view:'stand',set:i?[]:[['#type',t],['#paint',l],['#phase','parked']],open:o,gear:g?.18+.82*g:0,pos:a(p),tgt:a(tg),out:`shots/${t}_${name.replace(/ /g,'_')}.png`}); i++; }
fs.writeFileSync(`shots/${t}.json`,JSON.stringify({w:640,h:430,bare:1,shots}));
J
node shot.js shots/$T.json | grep -v "GL Driver" | grep -iE "error|PE |warn" ; F=$(node -e "console.log(JSON.parse(require('fs').readFileSync('shots/$T.json')).shots.map(s=>s.out).join(' '))"); ../venv/bin/python -I sheet.py shots/${T}_$K.png 3 $F; echo shots/${T}_$K.png
echo "note: p4/kit.js was fixed at 11:31; between 11:26 and 11:31 types with 3 or more doors looked closed at open=1. Look again at pictures from that time."
