import sys
from PIL import Image,ImageDraw
Image.MAX_IMAGE_PIXELS=None
out,cols,sz=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); F=sys.argv[4:]; R=[]
for f in F:
    im=Image.open(f).convert('RGBA'); b=Image.new('RGBA',im.size,(255,0,255,255)); b.paste(im,(0,0),im); im=b.convert('RGB'); im.thumbnail((sz,sz)); ImageDraw.Draw(im).text((4,4),'/'.join(f.split('/')[-2:]),fill=(255,0,0)); R.append(im)
h=max(i.height for i in R); S=Image.new('RGB',(cols*sz,h*((len(R)+cols-1)//cols)))
for i,im in enumerate(R): S.paste(im,((i%cols)*sz,(i//cols)*h))
S.save(out)
