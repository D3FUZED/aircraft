#!/bin/bash
# all.sh: everything from the source to the workshop's page, in this order. About two minutes
set -e; cd "$(dirname "$0")/../.."; PY="../venv/bin/python -I"; $PY dev/il76/cfg.py; $PY dev/il76/prep.py | cut -c1-300; $PY dev/il76/paint.py; dev/make2.sh il76; dev/fin.sh il76
node boxin.mjs ${PAGE:-../p4} il76
[ -f dev/il76/lamps.py ] && $PY dev/il76/lamps.py || true
# In the game's folder, after into.py: node tools/paint/intake.mjs il76 builds the front of its engines (vanes and cone that stand still)
