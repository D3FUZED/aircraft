import sys; from PIL import Image
v=sys.argv[1]; N=sys.argv[2:]; W=Image.new('RGB',(2048,492*len(N)))
for i,n in enumerate(N): W.paste(Image.open('/work/w4/dev/b77w/paint%s/%s.png'%(v,n)).crop((0,0,4096,980)).reduce(2),(0,i*492))
W.save('/work/w4/dev/b77w/z.png')
