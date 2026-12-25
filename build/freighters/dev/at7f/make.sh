#!/bin/bash
# frt.sh <type> [livery ...]: freighters. Like make2.sh with dev/at7f/frt.py (main cargo door, whole hold behind it)
cd "$(dirname "$0")/../.."; T=at7f; mkdir -p full/$T liv/$T ${PAGE:-../p4}/$T
../venv/bin/python -I dev/at7f/frt.py $T full/$T > full/$T.log 2>&1 || { tail -12 full/$T.log; exit 1; }
grep -E "without|settled|islands|cut doors|no hole|corners|tris|windows" full/$T.log
../venv/bin/python -I bake.py $T full/$T liv/$T "$@" 2>&1 | tail -20; node dev/build5.mjs full n $T | tail -2; ./install.sh ${PAGE:-../p4} $T; cp liv/$T/*.webp ${PAGE:-../p4}/$T/
