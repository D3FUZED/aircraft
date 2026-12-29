#!/bin/bash
# all.sh: everything from the source to the workshop's page, about a minute. dev/make2.sh, finish.py and dev/fin.sh in one, with this type's own build6.mjs and fardoors.mjs
set -e; cd "$(dirname "$0")/../.."; PY="../venv/bin/python -I"; PG=${PAGE:-../p4}; T=dh8a; mkdir -p full/$T liv/$T $PG/$T
$PY dev/$T/cfg.py; $PY dev/$T/small.py; $PY dev/$T/prep.py; $PY dev/$T/paint.py
$PY dev/full2.py $T full/$T > full/$T.log 2>&1 || { tail -12 full/$T.log; exit 1; }
grep -E "without|settled|islands|cut doors|no hole|corners|tris|windows" full/$T.log; bash paint.sh $T; $PY dev/$T/farglass.py; cp liv/$T/*.webp $PG/$T/
$PY finish.py $T; node dev/$T/build6.mjs full n $T | cut -c1-260; ./install.sh $PG $T; node dev/$T/fardoors.mjs $PG $T
$PY dev/$T/lamps.py
