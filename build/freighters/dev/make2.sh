#!/bin/bash
# make2.sh <type> [livery ...]: like make.sh, with dev/full2.py (corners added to neighbouring skin faces, deeper cargo rooms, half width setting) and dev/build5.mjs (doors not simplified close up)
cd "$(dirname "$0")/.."; T=$1; shift; mkdir -p full/$T liv/$T ${PAGE:-../p4}/$T
../venv/bin/python -I dev/full2.py $T full/$T > full/$T.log 2>&1 || { tail -12 full/$T.log; exit 1; }
grep -E "without|settled|islands|cut doors|no hole|corners|tris|windows" full/$T.log
../venv/bin/python -I bake.py $T full/$T liv/$T "$@" 2>&1 | tail -20; node dev/build5.mjs full n $T | tail -2; ./install.sh ${PAGE:-../p4} $T; cp liv/$T/*.webp ${PAGE:-../p4}/$T/
