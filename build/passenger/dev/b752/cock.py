import sys; sys.path[:0]=['.','dev/b752']
import numpy as np
from acn import parse
from PIL import Image,ImageDraw
im=Image.new('RGB',(1500,1300),'white'); d=ImageDraw.Draw(im)
O={o['name']:o for o in parse('/work/originals/fgmembers/757-200/Models/757-200.ac')[0]}
for n,col,oy in (('Fuselage','gray',650),('Windshield1','blue',650),('windshield_moving','cyan',650),('Fuseage.010','red',650),('Fuseage.010','red',1250),('window_black','green',1250)):
    o=O[n]; V=np.array([(v[0],-v[2],v[1]) for v in o['V']],float)
    for fl,mt,s in o['S']:
        p=V[[q[0] for q in s]]; c=p.mean(0)
        if not(c[1]<0 and .3<c[0]<2.9 and 1<c[2]<2.1): continue
        k=np.zeros(3)
        for i in range(1,len(p)-1): k+=np.cross(p[i]-p[0],p[i+1]-p[0])
        out=k[1]<0
        d.polygon([(30+(q[0]-.4)*600,oy-(q[2]-1)*600) for q in p],outline=col if out else 'orange')
im.save('dev/b752/t1.png')
