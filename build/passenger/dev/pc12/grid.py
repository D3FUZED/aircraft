# grid.py <out> <columns> <picture> ...: pictures side by side
import sys; from PIL import Image
o,c,*L=sys.argv[1:]; c=int(c); I=[Image.open(p).convert('RGB') for p in L]; w,h=max(i.width for i in I),max(i.height for i in I); S=Image.new('RGB',(w*c,h*((len(I)+c-1)//c)))
for k,i in enumerate(I): S.paste(i,(k%c*w,k//c*h))
S.save(o)
