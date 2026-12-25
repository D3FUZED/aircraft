#!/bin/bash
# all.sh: everything for the Cessna 208B from the FlightGear source to the page
cd "$(dirname "$0")/../.."; set -e; Y="../venv/bin/python -I"; $Y dev/c208/prep.py | tail -3; $Y dev/c208/mkfrt.py; $Y dev/c208/mkcfg.py > /dev/null; $Y dev/c208/paint.py; ./dev/c208/make.sh "$@"
