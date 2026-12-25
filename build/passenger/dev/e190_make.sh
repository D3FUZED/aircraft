#!/bin/bash
# source model -> xml/e190.ac (run before make.sh e190)
cd "$(dirname "$0")/.."; P=../venv/bin/python
$P -I dev/ejet_fill.py /work/originals/yv3399/e-jet-family-yv/Models/erj190.ac dev/e190_filled.ac | grep -v "^(" && $P -I dev/ejet_gear.py dev/e190_filled.ac dev/e190_gear.ac .1484 .7734 .12 && $P -I dev/ejet_lite.py dev/e190_gear.ac xml/e190.ac
# the paint sheets come from dev/own/ejet/make.sh
