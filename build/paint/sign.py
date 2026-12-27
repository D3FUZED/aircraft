# sign.py <out.png> <drawing> ...: drawings side by side, on grey, with their names
import sys; from PIL import Image,ImageDraw; from kit import drawing
o=[]; 
for r in sys.argv[2:]:
    try: d=drawing({'logo':r}).copy()
    except SystemExit as e: print(e); continue
    d.thumbnail((440,260)); c=Image.new('RGB',(460,300),(170,180,190)); c.paste(d,(10,30),d); ImageDraw.Draw(c).text((6,6),r,(0,0,0)); o.append(c)
n=4; im=Image.new('RGB',(460*min(n,max(1,len(o))),300*max(1,-(-len(o)//n)))); [im.paste(c,(i%n*460,i//n*300)) for i,c in enumerate(o)]; im.save(sys.argv[1])
