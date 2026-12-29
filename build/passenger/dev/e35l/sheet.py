# sheet.py: the places in the two pictures that paint.py draws and prep.py uses. Every side of every part has a place of its own, drawn as one sees it: letters are never mirrored.
# e35l.png: body unrolled (left above right), fin, engine covers, winglets, strakes, doors of the nose wheel. e35lw.png: wings, tailplane and what holds the engines, which need fewer pixels.
import numpy as np
R=1.14
A=(4096,2300); B=(1800,960) # sizes
# name: picture, left, middle or upper row, pixels a metre, first and last x; across: how far up in the picture
P={}
P['bodyL']=('A',60,300,160,0,1); P['bodyR']=('A',60,900,160,24.8,-1)
P['finL']=('A',60,1660,110,17.4,1); P['finR']=('A',1100,1660,110,26.5,-1) # row of y=0
for i,n in enumerate(('nacLo','nacLi','nacRo','nacRi')): P[n]=('A',2150+(i%2)*560,1370+(i//2)*290,110,16.9 if n in('nacLo','nacRi') else 21.4,1 if n in('nacLo','nacRi') else -1)
P['nacLo']=('A',60,2080,160,16.9,1); P['nacRo']=('A',800,2080,160,21.4,-1) # what one sees from outside has fine lines, so more pixels
for i,n in enumerate(('wlLo','wlLi','wlRo','wlRi')): P[n]=('A',3290+i*200,1380,110,15.5 if n in('wlLo','wlRi') else 17.3,1 if n in('wlLo','wlRi') else -1)
for i,n in enumerate(('stLo','stLi','stRo','stRi')): P[n]=('A',3290,1470+i*80,110,20.6 if n in('stLo','stRi') else 24.3,1 if n in('stLo','stRi') else -1)
for i,n in enumerate(('ndL','ndR')): P[n]=('A',3760,1470+i*80,110,.6 if n=='ndL' else 2.6,1 if n=='ndL' else -1)
for i,n in enumerate(('wLt','wRt','wLb','wRb')): P[n]=('B',30+i*440,30,58,10.3,1)
for i,n in enumerate(('hLt','hRt','hLb','hRb')): P[n]=('B',30+i*200,660,58,23.5,1)
for i,n in enumerate(('pLt','pRt','pLb','pRb')): P[n]=('B',850+(i%2)*300,660+(i//2)*110,58,17.2,1)
def px(n,x,s): # picture, column, row (from above)
    b,l,m,k,x0,d=P[n]; return b,l+(np.asarray(x,float)-x0)*d*k,m-np.asarray(s,float)*k
def uv(n,x,s): b,c,r=px(n,x,s); W,H=A if b=='A' else B; return np.stack([c/W,1-r/H],-1)
# s, upwards in the picture: body: angle x R; fin: height; engine covers: angle x .72 above the middle; winglets: length along them; wings, tailplane, pylons: minus the distance to the side
