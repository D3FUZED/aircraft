#!/bin/bash
# all.sh: everything from the source to the workshop's page, in this order. About a minute
set -e; cd "$(dirname "$0")/../.."; PY="../venv/bin/python -I"; $PY dev/rj85/cfg.py; $PY dev/rj85/prep.py; $PY dev/rj85/paint.py; dev/make2.sh rj85; dev/fin.sh rj85
../venv/bin/python -I dev/rj85/lamps.py
