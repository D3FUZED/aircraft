#!/bin/bash
# a388_make.sh [-t type] [livery ...]: like make.sh, but with my patched copy of full.py (see dev/a388/patch.py for the three changes)
cd "$(dirname "$0")/.."; T=a388; [ "$1" = -t ] && { T=$2; shift 2; }; mkdir -p full/$T liv/$T ${PAGE:-../p4}/$T
../venv/bin/python -I dev/a388/patch.py full.py dev/a388_full.py || exit 1
../venv/bin/python -I dev/a388_full.py $T full/$T > full/$T.log 2>&1 || { tail -12 full/$T.log; exit 1; }
grep -E "without|settled|islands|cut doors|no hole|ring|tris|windows" full/$T.log
[ -n "$ONLYFULL" ] && exit 0
bash paint.sh $T "$@"; node build4.mjs full n $T | tail -2; ./install.sh ${PAGE:-../p4} $T; cp liv/$T/*.webp ${PAGE:-../p4}/$T/
