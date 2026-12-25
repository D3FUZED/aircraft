import sys; sys.path[:0]=['.','dev/b752']
import numpy as np
from acn import parse
from PIL import Image,ImageDraw
im=Image.new('RGB',(1500,1500),'white'); d=ImageDraw.Draw(im)
for o in parse('xml/b752.ac')[0]:
    if o['name'] not in('Wing2','Slat3','Fairing'): continue
    V=np.array([(v[0],-v[2],v[1]) for v in o['V']],float); col={'Wing2':'black','Slat3':'red','Fairing':'blue'}[o['name']]
    for fl,mt,s in o['S']:
        p=V[[q[0] for q in s]]; c=p.mean(0)
        if not(c[1]>1.6 and c[1]<3.6 and 15<c[0]<20 and -1.3<c[2]<.6): continue
        n=np.cross(p[1]-p[0],p[2]-p[0]); 
        def pl(a,b,ox,oy,S,sel):
            if sel: d.polygon([(ox+q[a]*S,oy-q[b]*S) for q in p],outline=col)
        pl(0,1,-15*300,600+1.6*300-0,300,n[2]>0)     # top view: x right, y up
        pl(1,2,-1.6*600+20,1100,600,n[0]<0)  # front view
im.save('dev/b752/t1.png')
