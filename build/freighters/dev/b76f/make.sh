#!/bin/bash
# make.sh [livery ...]: 767-300 freighter: body and gear (prep.py), model (frt.py), paint, three detail levels, onto the page
cd "$(dirname "$0")/../.."; T=b76f; ../venv/bin/python -I dev/b76f/prep.py > dev/b76f/prep.log || exit 1; mkdir -p full/$T liv/$T ${PAGE:-../p4}/$T
../venv/bin/python -I dev/b76f/frt.py $T full/$T > full/$T.log 2>&1 || { tail -12 full/$T.log; exit 1; }
grep -E "without|settled|islands|cut doors|no hole|corners|tris|windows" full/$T.log
../venv/bin/python -I bake.py $T full/$T liv/$T "$@" 2>&1 | tail -20; ../venv/bin/python -I finish.py $T || exit 1; node dev/b76f/build6.mjs full n $T | tail -2; ./install.sh ${PAGE:-../p4} $T; cp liv/$T/*.webp ${PAGE:-../p4}/$T/
