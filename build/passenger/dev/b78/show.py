import sys
from PIL import Image
t=sys.argv[1]; L=sys.argv[2:]; S=Image.new('RGB',(2048,450*len(L)))
for i,a in enumerate(L): S.paste(Image.open('dev/b78/%s_%s.png'%(t,a)).crop((0,0,4096,880)).resize((2048,440),Image.LANCZOS),(0,450*i))
S.save('dev/b78/t4.png')
