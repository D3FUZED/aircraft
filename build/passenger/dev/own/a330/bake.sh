#!/bin/bash
# bake.sh <type> [paint ...]: one picture per paint with bake330.py, then onto our own page copy
cd "$(dirname "$0")/../../.."; t=$1; shift; ../venv/bin/python -I dev/own/a330/bake330.py $t full/$t liv/$t "$@" && for l in ${@:-$(ls liv/$t/*.webp | xargs -n1 basename | sed 's/.webp//')}; do cp liv/$t/$l.webp ../p4_a330/$t/; done
