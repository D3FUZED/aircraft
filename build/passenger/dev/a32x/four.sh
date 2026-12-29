#!/bin/bash
# four.sh <type> <out> then up to n lines on stdin: "<livery> open gear cx cy cz tx ty tz" -> one sheet, 2 across
cd "$(dirname "$0")/../.."; T=$1; O=$2; C=${3:-2}; i=0; F=""
while read -r a; do rm -f shots/${T}_z$i.png; for k in 1 2 3; do [ -f shots/${T}_z$i.png ] || ./one.sh $T $a z$i > /dev/null 2>&1; done; F="$F shots/${T}_z$i.png"; i=$((i+1)); done
../venv/bin/python -I - $O $C $F <<'P'
import sys; from PIL import Image
o,c,*f=sys.argv[1:]; c=int(c); w=1900//c; h=int(w*.6); S=Image.new('RGB',(w*c,h*((len(f)+c-1)//c)))
for i,p in enumerate(f): S.paste(Image.open(p).convert('RGB').resize((w,h),Image.LANCZOS),(i%c*w,i//c*h))
S.save(o)
P
