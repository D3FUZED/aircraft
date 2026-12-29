#!/bin/bash
# all.sh [type]: from the numbers to the finished shape in ../p4, one to two minutes. own-jets/HOW.txt says what has to be in place before. f900 has winglets, f90p plain wing tips; TOP=plain gives the plain top of the fin instead of the thick cap. Then into.py <page> <game> puts both into the game
export COPYRIGHT='Drawn for the game Mind the Wings by its makers. See the notice beside it.'; set -e; cd "$(dirname "$0")/../.."; T=${1:-f900}; export TYPE=$T ROUND=${ROUND:-whole} FINERIM=1 RIM=1 FARGEAR=1 FARHUB=8 FARPAINT=1 FAR=960 SMALLWHEEL=.17 MID=${MID:-2570,1200} LEAN=${LEAN:-.0025,.0082,.0045}; PY="../venv/bin/python -I"
chmod +x install.sh dev/make2.sh dev/fin.sh; mkdir -p ../p4; [ -f ../p4/meta.json ] || echo '{}' > ../p4/meta.json; [ -f ../p4/lights.json ] || echo '{"types":{}}' > ../p4/lights.json
$PY dev/f900/shape.py; $PY dev/f900/paint.py; dev/make2.sh $T; dev/fin.sh $T; $PY dev/f900/lamps.py
