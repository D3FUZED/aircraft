# look.py <type> <out.png> [side]: the right wing tip from the front, from above and from behind, as lines
import sys,os,numpy as np; from PIL import Image,ImageDraw
H=os.path.dirname(os.path.abspath(__file__))+'/../../full/'; t,out=sys.argv[1:3]; sub='orig/' if os.path.isdir(H+t+'/orig') else ''
P=np.fromfile(H+t+'/'+sub+'body.P','f4').reshape(-1,3); N=np.fromfile(H+t+'/'+sub+'body.N','f4').reshape(-1,3); I=np.fromfile(H+t+'/'+sub+'body.I','u4').reshape(-1,3); q=P[I]; f=I[(q[...,0]>9.5).all(1)]
S=230; W=[(0,1,(9.5,14.6),(2.4,4.9),0),(0,2,(9.5,14.6),(-1.2,4.0),0),(2,1,(-1.2,4.0),(2.4,4.9),0)]; im=Image.new('RGB',(1200,2400),'white'); d=ImageDraw.Draw(im); y0=0
for a,b,(a0,a1),(b0,b1),_ in W:
    c={1:2,2:1,0:0}[({0,1,2}-{a,b}).pop()] ; dep=({0,1,2}-{a,b}).pop(); sgn={2:-1,1:1,0:1}[dep]; h=(b1-b0)*S; order=np.argsort((P[f][:,:,dep]*sgn).mean(1))
    for t_ in f[order]:
        X=[((P[i][a]-a0)*S,y0+((b1-P[i][b])*S if b==1 else (P[i][b]-b0)*S)) for i in t_]; n=N[t_].mean(0); g=int(120+110*max(-1,min(1,n[dep]*sgn))); d.polygon(X,fill=(g,g,min(255,g+12)),outline=(60,60,60))
    y0+=h+20
im.crop((0,0,1200,int(y0))).save(out)
