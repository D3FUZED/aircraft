#!/bin/bash
# all.sh: everything from the source to the workshop's page. About a minute
set -e; cd "$(dirname "$0")/../.."; PY="../venv/bin/python -I"; P=${PAGE:-../p4}; T=pc24; mkdir -p full/$T liv/$T $P/$T
$PY dev/pc24/cfg.py; $PY dev/pc24/prep.py; [[ $1 == nopaint ]] || $PY dev/pc24/paint.py
$PY dev/pc24/full.py > full/$T.log 2>&1 || { tail -12 full/$T.log; exit 1; }
grep -E "without|settled|islands|cut doors|no hole|corners|tris|windows|moving" full/$T.log
$PY dev/pc24/far.py mask; bash paint.sh $T; node dev/build5.mjs full n $T | tail -2; ./install.sh $P $T; cp liv/$T/*.webp $P/$T/
# as dev/fin.sh, with the changes of build6.py
$PY dev/pc24/build6.py; $PY finish.py $T; $PY dev/pc24/extras.py; $PY dev/pc24/far.py uv; node build6_$T.mjs full n $T | grep -E '"len"|wheels' | cut -c1-260; ./install.sh $P $T; node fardoors_$T.mjs $P $T
