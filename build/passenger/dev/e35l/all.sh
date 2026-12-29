#!/bin/bash
# all.sh: everything from the curves in shape.py to the workshop's page. About a minute
set -e; export ROUND=.988 MID=2700,1200; cd "$(dirname "$0")/../.."; PY="../venv/bin/python -I"; for s in cfg prep paint; do $PY dev/e35l/$s.py; done; dev/make2.sh e35l; dev/fin.sh e35l; node dev/e35l/far.mjs ../p4
