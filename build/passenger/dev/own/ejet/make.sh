#!/bin/bash
# everything for the E-jets again: own wing.png and sheets, cfg entries, baked pictures (copied to PAGE if set); needs full/<type>, no shape is touched
cd "$(dirname "$0")/../../.."; P="../venv/bin/python -I"; D=dev/own/ejet
$P $D/wing.py && $P $D/paint.py && $P $D/keep.py && $P $D/fgclean.py && $P $D/cfg.py || exit 1
for t in e175 e190 e295; do $P bake.py $t full/$t liv/$t || exit 1; [ -n "$PAGE" ] && cp liv/$t/*.webp $PAGE/$t/; done
