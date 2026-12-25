#!/bin/bash
# shots.sh <livery> then lines "open gear camxyz tgtxyz" on stdin -> one picture dev/b77w/z.png
cd "$(dirname "$0")/../.."; T=${T:-b77w}; i=0; L=$1
while read -r a; do [ -z "$a" ] && continue; i=$((i+1)); ./one.sh $T $L $a q$i >/dev/null; done
../venv/bin/python -I - $T $i ${2:-2} <<'P'
import sys; from PIL import Image
t,n,c=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); r=-(-n//c); w=2000//c; h=int(w*.6); W=Image.new('RGB',(w*c,h*r))
for i in range(n): W.paste(Image.open('shots/%s_q%d.png'%(t,i+1)).convert('RGB').resize((w,h)),((i%c)*w,(i//c)*h))
W.save('dev/b77w/z.png')
P
