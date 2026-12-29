#!/bin/bash
# dev/big/make.sh <type> [livery ...]: one big freighter from cfg/<type>.json and dev/<type>/type.json to model.json, webp and meta entry on the page. Without a livery name it paints all of them.
# Uses dev/<type>/frt.py, bake.py, finish.py and build6.mjs when the type has its own, otherwise the shared ones. PREP=1 runs dev/<type>/prep.py first. PAGE=../other puts it on another page.
cd "$(dirname "$0")/../.."; T=$1; [ -n "$T" ] && [ -f "cfg/$T.json" ] || { echo "which type? no cfg/$T.json"; exit 1; }; shift; P=${PAGE:-../p4}; PY="../venv/bin/python -I"; own(){ [ -f dev/$T/$1 ] && echo dev/$T/$1 || echo $2; }
exec 8>/work/build.lock; flock 8 # one build at a time on this machine; the next one waits here
mkdir -p full/$T liv/$T n/$T shots $P/$T; node dev/big/reg.mjs $T $P || exit 1
if [ -n "$PREP" ]; then $PY dev/$T/prep.py > full/$T.prep.log 2>&1 || { tail -12 full/$T.prep.log; exit 1; }; fi
$PY $(own frt.py dev/big/frt.py) $T full/$T > full/$T.log 2>&1 || { tail -12 full/$T.log; exit 1; }
grep -E "without|settled|islands|cut doors|no hole|corners|tris|windows" full/$T.log
$PY $(own bake.py bake.py) $T full/$T liv/$T "$@" 2>&1 | tail -20
$PY $(own finish.py finish.py) $T || exit 1
node $(own build6.mjs build6.mjs) full n $T | tail -3; ./install.sh $P $T; cp liv/$T/*.webp $P/$T/; node dev/big/reg.mjs $T $P
