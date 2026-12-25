import sys,numpy as np
from PIL import Image,ImageDraw
L=open(sys.argv[1],encoding='latin-1').read().split('\n'); x0,x1,y0,y1=map(float,sys.argv[2:6]); side=int(sys.argv[6]); S=float(sys.argv[7])
i=next(k for k,l in enumerate(L) if l.strip()=='name "fuselage.001"')
while not L[i].startswith('numvert'): i+=1
nv=int(L[i].split()[1]); V=np.array([[float(x) for x in l.split()[:3]] for l in L[i+1:i+1+nv]]); i+=1+nv
while not L[i].startswith('numsurf'): i+=1
ns=int(L[i].split()[1]); i+=1; F=[]
for _ in range(ns):
    i+=1
    if L[i].startswith('mat'): i+=1
    n=int(L[i].split()[1]); F.append([(int(a),float(b),float(c)) for a,b,c in (l.split() for l in L[i+1:i+1+n])]); i+=1+n
W,H=int((x1-x0)*S),int((y1-y0)*S); im=Image.new('RGB',(W,H),'white'); uv=Image.new('RGB',(W,H),'white'); d=ImageDraw.Draw(im); c=0
P=lambda v:((v[0]-x0)*S,(y1-v[1])*S)
for f in F:
    p=np.array([V[q[0]] for q in f])
    if p[:,2].mean()*side<.8 or p[:,0].max()<x0 or p[:,0].min()>x1 or p[:,1].max()<y0 or p[:,1].min()>y1: continue
    n=np.cross(p[1]-p[0],p[2]-p[0]) if len(p)>2 else np.zeros(3)
    d.polygon([P(v) for v in p],outline=(200,0,0) if len(f)==3 else (0,0,200)); c+=1
    for v in p: d.ellipse([P(v)[0]-1.5,P(v)[1]-1.5,P(v)[0]+1.5,P(v)[1]+1.5],fill='black')
im.save(sys.argv[8]); print(c,'faces')
