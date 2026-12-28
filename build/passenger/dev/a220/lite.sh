#!/bin/bash
# lite.sh <type>: prep.py, and the far too heavy small parts (wheels, legs, fans, engine cores, flap covers) with fewer triangles, so that the body can keep its own
cd "$(dirname "$0")/../.."; ../venv/bin/python -I dev/a220/prep.py $1 && cp xml/$1.ac dev/a220/$1_full.ac && ../venv/bin/python -I dev/a220/lite.py $PWD/dev/a220/$1_full.ac xml/$1.ac
