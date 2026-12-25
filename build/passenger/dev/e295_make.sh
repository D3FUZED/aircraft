#!/bin/bash
# source models -> xml/e295.ac, xml/e295.xml (run dev/e190_make.sh first, then this, then make.sh e295)
cd "$(dirname "$0")/.."; W=$PWD; P=../venv/bin/python; R=/work/originals/yv3399/e-jet-family-yv/Models
$P -I dev/e295_build.py dev/e295_full.ac && $P -I dev/ejet_lite.py $W/dev/e295_full.ac xml/e295.ac | grep -c error
# the paint sheets come from dev/own/ejet/make.sh
