#!/bin/bash
# a333_doors.sh <type> <livery> <name> camx camy camz tx ty tz : closed, half, open side by side (z = metres from the nose)
cd "$(dirname "$0")/.."; T=$1; L=$2; N=$3; shift 3; O=$(python3 -I -c "import json;print(json.load(open('../p4/meta.json'))['$T']['nose'])")
A=$(python3 -I -c "
import sys;q=[float(x) for x in sys.argv[2:]];o=float(sys.argv[1]);q[2]+=o;q[5]+=o;print(*q)" $O "$@")
for o in 0 .5 1; do ./one.sh $T $L $o ${G:-0} $A ${N}_$o >/dev/null; done
../venv/bin/python -I -c "
from PIL import Image
L=[Image.open('shots/${T}_${N}_%s.png'%o).convert('RGB') for o in('0','.5','1')]; L=[i.resize((i.width*2//3,i.height*2//3),Image.LANCZOS) for i in L]; c=Image.new('RGB',(L[0].width*2,L[0].height*2))
for k,i in enumerate(L): c.paste(i,(k%2*i.width,k//2*i.height))
c.save('shots/${T}_z_$N.png')"; echo shots/${T}_z_$N.png
