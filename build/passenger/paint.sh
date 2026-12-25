#!/bin/bash
# paint.sh <type> [livery ...]: lays the paint sheets of cfg/<type>.json on the model, into liv/<type>. The A330 and the A380 have a step of their own.
cd "$(dirname "$0")"; T=$1; shift; mkdir -p liv/$T
case $T in a332|a333) B="dev/own/a330/bake330.py $T full/$T liv/$T";; a388) B=dev/own/a380/bake_own.py;; *) B="bake.py $T full/$T liv/$T";; esac
../venv/bin/python -I $B "$@" 2>&1 | tail -20
