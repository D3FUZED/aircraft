#!/bin/bash
# build_all.sh <types...>: three detail levels again and onto the page (no finish step). REF=1 PAGE=<folder>: the version in which nothing is reduced
cd "$(dirname "$0")/.."; O=n; [ -n "$REF" ] && O=tmp/nref; for T in "$@"; do B=build6.mjs; [[ $T == b78[89x] ]] && B=dev/b78_build6.mjs; node $B full $O $T | grep -E "thin door|two sheets|wheels|\"len\"|rror" | cut -c1-230; if [ -n "$REF" ]; then mkdir -p $PAGE/$T; cp $O/$T/model.json $PAGE/$T/; else ./install.sh ${PAGE:-../p4} $T; node fardoors.mjs ${PAGE:-../p4} $T; fi; done
