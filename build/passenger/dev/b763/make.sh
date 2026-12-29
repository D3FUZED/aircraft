#!/bin/bash
# make.sh <type> [livery ...]: model, paint, three detail levels, onto the page
cd "$(dirname "$0")/../.."; T=b763; ../venv/bin/python -I dev/b763/prep.py > dev/b763/prep.log || exit 1; mkdir -p full/$T liv/$T ${PAGE:-../p4}/$T
../venv/bin/python -I dev/b763_full.py $T full/$T > full/$T.log 2>&1 || { tail -12 full/$T.log; exit 1; }
grep -E "without|settled|islands|moving parts|cut doors|no hole|tris|windows" full/$T.log
../venv/bin/python -I bake.py $T full/$T liv/$T "$@" 2>&1 | tail -20; node build4.mjs full n $T | tail -2; ./install.sh ${PAGE:-../p4} $T; cp liv/$T/*.webp ${PAGE:-../p4}/$T/
