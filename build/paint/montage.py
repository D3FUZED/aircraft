# montage.py <out.jpg> <picture...>: photos side by side, numbered
import sys; from PIL import Image,ImageDraw
F=sys.argv[2:]; c=3 if len(F)>4 else 2; r=-(-len(F)//c); w=1800//c; o=Image.new('RGB',(1800,r*int(w*.68)))
for i,f in enumerate(F): a=Image.open(f).convert('RGB'); a.thumbnail((w-6,int(w*.68)-4)); o.paste(a,(i%c*w,i//c*int(w*.68))); ImageDraw.Draw(o).text((i%c*w+6,i//c*int(w*.68)+4),f.split('/')[-1],(255,255,0),stroke_width=2,stroke_fill=(0,0,0))
o.save(sys.argv[1],quality=85)
