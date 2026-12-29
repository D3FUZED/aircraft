#!/bin/bash
# farlook.sh <level 1|2> : both lighter detail levels seen from near, on the private test page
cd "$(dirname "$0")/../.."; L=$1; rm -f dev/b78/page/kit.js; sed "s/const l = detail === 'full' ? 0/const l = 1 ? $L/" ../p4/kit.js > dev/b78/page/kit.js
for t in b789 b788 b78x; do (echo "UnitedAirlines 0 0 -46 9 -38 0 5.5 -2"; echo "UnitedAirlines 0 0 50 12 40 0 5.5 0") | PAGE=dev/b78/page ./dev/b78_many.sh $t lod$L 2 | grep -o "triangles.:[0-9]*"; done
../venv/bin/python -I -c "
from PIL import Image
S=Image.new('RGB',(2000,1800))
for i,f in enumerate(('b789','b788','b78x')): S.paste(Image.open('shots/%s_lod$L.png'%f),(0,600*i))
S.save('shots/b789_lods.png')"; rm dev/b78/page/kit.js; ln -s $(cd ../p4; pwd)/kit.js dev/b78/page/kit.js
