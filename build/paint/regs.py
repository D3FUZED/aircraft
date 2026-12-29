# regs.py: gives a picture of the game another registration, for when the aircraft with the old one has left its airline.
#   $PY regs.py <type>/<Name> ...   rewrites the pictures named, as regs.json says
# regs.json: `was` is what the picture says, `reg` what it shall say, `font` a file of work/fonts, `wide` below 1 for narrower letters than before, and `places` where. A place is a `box` [x0,y0,x1,y1] around the old letters and nothing else, and a `side`, l or r: where nothing stands beside them. The new letters begin or end there, and what is beside the old ones on that side covers them, so no flag may be there.
# Run it once for each change: it measures the old letters to write the new ones just as high.
import sys,json,numpy as np, geom
from PIL import Image,ImageColor,ImageDraw,ImageFont
F=8 # drawn this much larger, then made small, so that the edges are smooth
def ink(t,font): # the letters alone, and where their capitals begin and end
    f=ImageFont.truetype(f'work/fonts/{font}.ttf',400); b=f.getbbox(t); h=f.getbbox('H'); a=Image.new('L',(b[2]-b[0]+8,900),0); ImageDraw.Draw(a).text((4-b[0],100),t,255,font=f); return a,100+h[1],100+h[3]
def write(im,j):
    x0,y0,x1,y1=j['box']; left=j['side']=='l'; a=np.asarray(im).astype('f4').copy(); bg=a[y0:y1,(slice(x0-4,x0-1) if left else slice(x1+1,x1+4))].mean(1)[:,None] # row by row: a line between two panels goes on
    d=np.abs(a[y0:y1,x0:x1]-bg).max(2); ys,xs=np.where(d>d.max()*.45); l,r,t,b=xs.min(),xs.max()+1,ys.min(),ys.max()+1
    o,o0,o1=ink(j['was'],j['font']); n,_,_=ink(j['reg'],j['font']); sx=(r-l)/(o.width-8)*j.get('wide',1); sy=(b-t)/(o1-o0); W=(n.width-8)*sx; at=l if left else r-W
    big=Image.new('L',((x1-x0)*F,(y1-y0)*F),0); big.paste(n.resize((round(n.width*sx*F),round(n.height*sy*F)),Image.LANCZOS),(round((at-4*sx)*F),round((t-o0*sy)*F)))
    m=np.asarray(big.resize((x1-x0,y1-y0),Image.BOX)).astype('f4')[...,None]/255; a[y0:y1,x0:x1]=bg*(1-m)+np.array(ImageColor.getrgb(j['color']))*m
    print(f"  {j['was']} -> {j['reg']}: {b-t} high, {r-l} wide, now {W:.0f}, free beside them {at:.0f} and {x1-x0-at-W:.0f}"); return Image.fromarray(a.clip(0,255).round().astype('u1'))
R=json.load(open('regs.json'))
for n in sys.argv[1:]:
    f=f'{geom.A}/{n}.webp'; im=Image.open(f).convert('RGB'); print(n)
    for p in R[n]['places']: im=write(im,{**R[n],**p})
    im.save(f,quality=90,method=5)
