#!/bin/bash
# all.sh [types]: everything from the source to the game, in this order. About two minutes for each type
set -e; cd "$(dirname "$0")/../.."; PY="../venv/bin/python -I"
$PY dev/a220/cfg.py; for t in ${@:-bcs1 bcs3}; do dev/a220/lite.sh $t; $PY dev/a220/paint.py $t; dev/make2.sh $t; dev/fin.sh $t; done
(cd dev/a220/lamps; for t in bcs1 bcs3; do ln -sfn $PWD/../../../../p4/$t page/$t; done; $OLDPWD/../venv/bin/python -I -c "import json; m=json.load(open('../../../../p4/meta.json')); json.dump({k:m[k] for k in('bcs1','bcs3')},open('page/meta.json','w'))"; node dump.mjs page; ../../../../venv/bin/python -I place.py ../../../../p4/lights.json)
$PY dev/a220/into.py $PWD/../p4 /work/game
