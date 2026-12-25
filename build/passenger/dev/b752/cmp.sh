#!/bin/bash
# cmp.sh: same six views of the two trial models
cd /work/w4; export PAGE=dev/b763/page; for t in b752a b752; do T=$t dev/b763/zoom.sh ../b752/t_$t UnitedAirlines 0 0 -14 4 -28 0 4 -17  0 0 -30 9 -35 0 4 0  0 0 26 9 34 0 4 2  0 0 -14 2 6 -2 1.5 0   0 0 -46 6 0 0 4 0  0 0 -13 5 15 0 4 13 2>&1 | grep -v "^PE\|visible\|GPU"; done; ../venv/bin/python -I - <<'E'
from PIL import Image
ims=[Image.open(f'dev/b752/t_{t}.png') for t in ('b752a','b752')]
w,h=ims[0].size; o=Image.new('RGB',(w,2*h)); [o.paste(m,(0,h*i)) for i,m in enumerate(ims)]; o.save('dev/b752/cmp.png'); print(o.size)
E
