#!/bin/bash
# all.sh [c56x|c56p]: everything from the numbers in form.py and shape.py to the finished shape in ../p4: shape, picture, three levels of detail, lamps. own-jets/HOW.txt says what has to be in place before. c56x is the XLS (when nothing is given), c56p the XLS+. One to two minutes each. The options of build6.mjs are explained at its top
set -e; H=$(cd "$(dirname "$0")"; pwd); export TYPE=${1:-c56x}; T=$TYPE; cd "$H/../.."; mkdir -p dev/$T; export ROUND=${ROUND:-whole} FINERIM=1 RIM=1 FARGEAR=1 FARWHEEL=8 SMALLWHEEL=.17 MID=${MID:-3000,1200} LEAN=${LEAN-.0082,.0094} LEANLIGHT=${LEANLIGHT-.27,.08} NORMALBITS=${NORMALBITS-8} NOTWIN='geardoor[LR]2'; PY="../venv/bin/python -I"
chmod +x install.sh dev/make2.sh dev/fin.sh; mkdir -p ../p4; [ -f ../p4/meta.json ] || echo '{}' > ../p4/meta.json; [ -f ../p4/lights.json ] || echo '{"types":{}}' > ../p4/lights.json
$PY dev/c56x/shape.py; $PY dev/c56x/paint.py; dev/make2.sh $T; dev/fin.sh $T; $PY dev/c56x/lamps.py
