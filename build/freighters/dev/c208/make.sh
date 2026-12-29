#!/bin/bash
# make.sh [livery ...]: Cessna 208B freighter. prep.py -> xml/c208.ac, paint.py -> pictures, mkcfg.py -> cfg/c208.json, then like dev/frt.sh with its own frt.py and build.mjs
cd "$(dirname "$0")/../.."; T=c208; P=${PAGE:-../p4}; mkdir -p full/$T liv/$T $P/$T
../venv/bin/python -I dev/c208/frt.py $T full/$T > full/$T.log 2>&1 || { tail -12 full/$T.log; exit 1; }
grep -E "without|settled|islands|cut doors|no hole|corners|tris|windows|smooth" full/$T.log
../venv/bin/python -I bake.py $T full/$T liv/$T "$@" 2>&1 | tail -20; node dev/c208/build.mjs full n $T | tail -4; ./install.sh $P $T; cp liv/$T/*.webp $P/$T/
