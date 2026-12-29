#!/bin/bash
# all.sh : everything from the numbers to the workshop's page: shape, paint, the picture for the game, three detail levels, lamps. About two minutes; put slot.sh in front
set -e; cd "$(dirname "$0")/../.."; PY="../venv/bin/python -I"; T=cl60; P=${PAGE:-../p4}; $PY dev/cl60/cfg.py; $PY dev/cl60/own.py; $PY dev/cl60/prep.py; $PY dev/cl60/paint.py
# the same steps as dev/make2.sh and dev/fin.sh, with this type's own two (see own.py)
mkdir -p full/$T liv/$T $P/$T; $PY dev/cl60_full.py $T full/$T > full/$T.log 2>&1 || { tail -12 full/$T.log; exit 1; }
grep -E "without|settled|islands|cut doors|no hole|corners|tris|windows|kept" full/$T.log; bash paint.sh $T; $PY dev/cl60/glass.py; mkdir -p n/$T; $PY finish.py $T
node cl60_build.mjs full n $T | grep -vE "^$" | cut -c1-300; ./install.sh $P $T; cp liv/$T/*.webp $P/$T/; node fardoors.mjs $P $T
$PY dev/cl60/lamps.py
