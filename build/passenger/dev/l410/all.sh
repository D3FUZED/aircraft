#!/bin/bash
# all.sh: everything from the source to the workshop's page, in this order. About a minute
set -e; cd "$(dirname "$0")/../.."; PY="../venv/bin/python -I"; [[ $1 == quick ]] || $PY dev/l410/paint.py; $PY dev/l410/prep.py; dev/make2.sh l410; $PY dev/l410/parts.py; dev/fin.sh l410
