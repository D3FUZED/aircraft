#!/bin/bash
# all.sh [types]: everything from the source to the workshop's page. About a minute for each type
set -e; cd "$(dirname "$0")/../.."; PY="../venv/bin/python -I"; $PY dev/crj/cfg.py
for t in ${@:-crj9 crjx}; do $PY dev/crj/prep.py $t; $PY dev/crj/paint.py $t; dev/make2.sh $t; dev/fin.sh $t; done
