# plain white A350 paint: the house livery (GPL-2.0, a350-family) with fin, tail cone, winglets, titles and registration painted white
import numpy as np; from PIL import Image; W0='/work/w4/'
a=np.array(Image.open('/work/originals/imfrustrated45/a350-family/Models/a350xwb.png').convert('RGB')); k=2.048; s=lambda *r:[int(round(v*k)) for v in r]
def w(x0,y0,x1,y1): x0,y0,x1,y1=s(x0,y0,x1,y1); a[y0:y1,x0:x1]=255
door=lambda x,y:(lambda q:a[q[1]:q[3],q[0]:q[2]].copy())(s(x,y,x+31,y+50))
keep=[(846.5,189)]; d_r=door(846.5,189); d_l=door(390.5,511.5)
w(609.5,70,820,140); w(588,92,700,140); w(610,60,822,106)          # titles, one side
w(380,165,541,285); w(541,165,700,285)                             # tail cone and registration
w(445,370,656,402); w(575,392,690,434)                             # titles, other side
w(640,490,900,610)
w(30,292,212,600); w(236,455,272,548)                              # winglets, numbers on the nose gear doors
w(540,660,915,730); w(0,750,580,990); w(210,800,365,860)           # belly title, fin, wing registration
def put(p,x,y): q=s(x,y); a[q[1]:q[1]+p.shape[0],q[0]:q[0]+p.shape[1]]=p
put(d_r,540.7,189); put(d_l,696.4,512)                           # outline of the last door, again, from the next one
Image.fromarray(a).save(W0+'xml/a359_white.png'); b=Image.fromarray(a); b.crop((700,0,2048,1240)).save(W0+'shots/a359_white.png')
# house livery without the brown sketch of a small cargo hatch that does not fit the real door
o=np.array(Image.open('/work/originals/imfrustrated45/a350-family/Models/a350xwb.png').convert('RGB')); x0,y0,x1,y1=s(722,103,756,133); r=o[y0:y1,x0:x1]; m=(r[...,0].astype(int)-r[...,2]>12); print('brown',m.sum()); from PIL import ImageFilter
m=np.array(Image.fromarray((m*255).astype('u1')).filter(ImageFilter.MaxFilter(3)))>0; r[m]=255; Image.fromarray(o).save(W0+'xml/a359_airbus.png'); Image.fromarray(o[s(60)[0]:s(145)[0],s(570)[0]:s(870)[0]]).save(W0+'shots/a359_ab.png')
