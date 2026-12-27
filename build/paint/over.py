# over.py <out.jpg> <paint> <type> ...: left side and tail of many types at once
import sys,geom; from PIL import Image,ImageDraw; from side import view
n=sys.argv[2]; o=[]
for t in sys.argv[3:]:
    M=geom.META[t]; im=Image.open(f'{geom.B}/out/{t}/{n}.webp').convert('RGB'); L=M['len']; a=view(t,im,'left',900,M['nose']-.5,M['tail']+.5,-.2,M['height']+.4); b=view(t,im,'right',900,M['nose']-.5,M['tail']+.5,-.2,M['height']+.4); r=Image.new('RGB',(1810,a.height+6),(255,255,255)); r.paste(a,(0,0)); r.paste(b,(910,0)); ImageDraw.Draw(r).text((5,5),t,(0,0,0)); o.append(r)
r=Image.new('RGB',(1810,sum(i.height for i in o))); y=0
for i in o: r.paste(i,(0,y)); y+=i.height
r.save(sys.argv[1],quality=88)
