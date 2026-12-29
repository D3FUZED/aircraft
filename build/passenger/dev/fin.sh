#!/bin/bash
# fin.sh <types...>: the last step after a model is made (full.py) and painted (bake.py): real stance and doors (finish.py), three detail levels, onto the page, and the doors of the two lighter levels once more (fardoors.mjs)
cd "$(dirname "$0")/.."; for T in "$@"; do ../venv/bin/python -I finish.py $T || exit 1; B=build6.mjs; [[ $T == b78[89x] ]] && B=dev/b78_build6.mjs; node $B full n $T | grep -E "\"len\"" | cut -c1-260; ./install.sh ${PAGE:-../p4} $T; node fardoors.mjs ${PAGE:-../p4} $T; done
