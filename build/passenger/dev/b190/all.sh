#!/bin/bash
# all.sh [quick]: everything from the source to the test page, in this order; quick leaves out the white picture. About a minute and a half
export ROUND=whole # the wheels of the nearest shape as prep.py makes them, with 20 corners (build6.mjs)
export FARGEAR=1 # and those of the last level simple blocks with a bar for each leg (build6.mjs)
export FAR=${FAR:-1000} FARWARP=${FARWARP:-4,2.6,3.6,1.6} FARFINS=2.2,2.75,3.0,4.42,7.4,8.8 FARLOCK=0,.95,2.05,2.95,-6.7,-5.4,.16 # the body of the last level: its nose stays round, the small fins at the tail keep their corners and the cockpit its windows (fardoors.mjs)
export NORMALS=8 # directions of the skin in one byte each: model.json stays below 400 kB (build6.mjs)
export QUALITY=95 # of the picture: thin lines and window edges stay clean (bake.py)
export FARFLAT=Plate # there the plate of the nose wheel comes without its lamp (build6.mjs)
set -e; cd "$(dirname "$0")/../.."; PY="../venv/bin/python -I"; $PY dev/b190/prep.py; [[ $1 == quick ]] || $PY dev/b190/paint.py; $PY dev/b190/cfg.py; dev/make2.sh b190 Default; $PY dev/b190/parts.py; dev/fin.sh b190
