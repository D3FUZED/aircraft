import sys
import numpy as np
from PIL import Image,ImageDraw
R=[]
for ap,l in [x.split('/') for x in sys.argv[2:]]:
    a=Image.open(f'/work/originals/flightgear/fgdata/AI/Aircraft/{ap}/Textures/{l}/{ap}-tex.png').convert('RGB'); H=a.height
    # right side: z = (0.98892 - u)/0.022141 for the A321
    v0,v1=.445,.56; L=44.52 if ap=='A321' else 37.6; k=.022141 if ap=='A321' else None
    b=a.crop((0,int((1-v1)*H),1024,int((1-v0)*H))).transpose(Image.FLIP_LEFT_RIGHT); s=4; b=b.resize((1024*s,b.height*s),Image.LANCZOS); d=ImageDraw.Draw(b)
    for z in range(0,45): x=(1024-(.98892-k*z)*1024)*s; d.line([(x,0),(x,20 if z%5 else 60)],fill=(255,0,0)); d.text((x+2,2),str(z),fill=(255,0,0))
    d.text((2,40),l,fill=(0,0,255)); R.append(b.crop((0,0,2048,b.height))); R.append(b.crop((2048,0,4096,b.height)))
S=Image.new('RGB',(2048,sum(r.height for r in R))); y=0
for r in R: S.paste(r,(0,y)); y+=r.height
S.save(sys.argv[1]); print(S.size)
