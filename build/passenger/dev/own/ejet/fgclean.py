# the background aircraft's sheets of Alaska and American (E175) without the doors and small door marks that aircraft carries across the lettering; bake.py carries the rest over by place ('traffic')
# sources: fgdata AI/Aircraft/E70/Textures/{AlaskaAirlines,American}/ERJ175-tex.png (Ian (Yves) Tolosa, GPL v2)
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image,ImageDraw
from geo import *
from mark import both
def read(n): return np.asarray(Image.open(f'{FG}E70/Textures/{n}/ERJ175-tex.png').convert('RGB')).astype('f4').copy()
def rows(a,x0,y0,x1,y1,x): a[y0:y1,x0:x1]=a[y0:y1,x:x+1] # each row takes the colour it has beside the box
def save(a,n): p=OUT+f'fg_{n}.png'; Image.fromarray(a.round().clip(0,255).astype('u1')).save(p); print(p)
a=read('AlaskaAirlines'); L,R=(132,905),(690,181); w,h=188,80 # the same word on both sides, crossed by a door in another place each time
W_=both(a[L[1]:L[1]+h,L[0]:L[0]+w],a[R[1]:R[1]+h,R[0]:R[0]+w],(230,230,230),(0,66,107))
m=Image.new('L',(w*8,h*8)); ImageDraw.Draw(m).polygon([(x*8,y*8) for x,y in((68,24.2),(76.2,23.5),(65.3,41.7),(62,40))],fill=255); m=np.asarray(m.resize((w,h),Image.BOX)).astype('f4')[...,None]/255; W_=W_*(1-m)+np.array((0,66,107),'f4')*m # the top of the A, where window and door meet: straight edge drawn
for x,y in(L,R): a[y:y+h,x:x+w]=W_
rows(a,717,R[1]+h,762,296,712); save(a,'AlaskaAirlines')
a=read('American'); rows(a,166,900,217,982,164); rows(a,829,186,872,262,827); rows(a,717,247,762,296,712); rows(a,807,204,821,219,824); save(a,'American') # the last: a window that lies on our front door
