# picture of where every object lies in wing.png (outlines and names), per type -> tmp/ejet/uv_<type>.png
import sys,colorsys,numpy as np
sys.path.insert(0,'/work/w4/dev/own/ejet')
from geo import full,W
from PIL import Image,ImageDraw
N=1600
for t in ('e175','e190','e295'):
    D,L=full(t); m=D['tex']=='wing.png'; O=D['O'][m]; S=D['S'][m]; P=D['P'][m]; im=Image.new('RGB',(N,N),(20,20,20)); d=ImageDraw.Draw(im); names=np.unique(O); lab=[]
    for i,o in enumerate(names):
        c=tuple(int(v*255) for v in colorsys.hsv_to_rgb((i*.381)%1,.7,1)); q=S[O==o]; p=P[O==o].reshape(-1,3); A=q*[N,-N]+[0,N]
        for a in A: d.line([tuple(a[0]),tuple(a[1]),tuple(a[2]),tuple(a[0])],fill=c)
        lo,hi=q.reshape(-1,2).min(0),q.reshape(-1,2).max(0); print(t,o,len(q),'uv',lo.round(3),hi.round(3),'P',p.min(0).round(2),p.max(0).round(2)); lab.append((A.reshape(-1,2).mean(0),o,c))
    for a,o,c in lab: d.text(tuple(a),o,fill=c)
    im.save(W+f'tmp/ejet/uv_{t}.png')
