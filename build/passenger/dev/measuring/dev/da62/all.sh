#!/bin/bash
# all.sh: everything from the numbers in shape.py to the workshop's page: shape, picture, three levels of detail, lamps. The options of build6.mjs are explained at its top. CREDIT: who drew the outlines, written into the file
set -e; H=$(cd "$(dirname "$0")"; pwd); T=$(basename "$H"); cd "$H/../.."; export CREDIT="Outlines from the DA62 by Bea Wolf (D-ECHO), FlightGear (GPL 2 or later)." ROUND=${ROUND:-whole} FINERIM=1 RIM=1 FARGEAR=1 MID=${MID:-2700,1200}; PY="../venv/bin/python -I"
$PY dev/$T/shape.py; $PY dev/$T/paint.py; dev/make2.sh $T; dev/fin.sh $T; $PY topage.py $T "${NAME:-Diamond DA62}"; $PY dev/$T/lamps.py
