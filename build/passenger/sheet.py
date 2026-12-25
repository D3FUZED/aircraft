import sys; from PIL import Image,ImageDraw
out=sys.argv[1]; cols=int(sys.argv[2]); fs=sys.argv[3:]; ims=[Image.open(f).convert('RGB') for f in fs]; w,h=ims[0].size
S=Image.new('RGB',(cols*w,((len(ims)+cols-1)//cols)*h)); d=ImageDraw.Draw(S)
for i,im in enumerate(ims): S.paste(im,((i%cols)*w,(i//cols)*h)); d.text(((i%cols)*w+8,(i//cols)*h+8),fs[i].split('/')[-1],fill=(255,0,0))
S.save(out)
