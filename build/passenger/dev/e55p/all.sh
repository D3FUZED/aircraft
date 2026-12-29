#!/bin/bash
# all.sh: everything from the numbers in shape.py to the finished shape in ../p4: shape, picture, three levels of detail, lamps. own-jets/HOW.txt says what has to be in place before. The options of build6.mjs are explained at its top. SMALLWHEEL: the nose wheel is smaller than what the step takes for a wheel
set -e; H=$(cd "$(dirname "$0")"; pwd); T=$(basename "$H"); cd "$H/../.."; export ROUND=${ROUND:-whole} FINERIM=1 RIM=1 FARGEAR=1 SMALLWHEEL=.17 MID=${MID:-3000,1200}; export BUDGET=${BUDGET:-'{"body":[12300,3100,960],"move":[6500,1500,110]}'}; PY="../venv/bin/python -I"
chmod +x install.sh dev/make2.sh dev/fin.sh; mkdir -p ../p4; [ -f ../p4/meta.json ] || echo '{}' > ../p4/meta.json; [ -f ../p4/lights.json ] || echo '{"types":{}}' > ../p4/lights.json
$PY dev/$T/shape.py; $PY dev/$T/paint.py; dev/make2.sh $T; dev/fin.sh $T; $PY dev/$T/lamps.py
