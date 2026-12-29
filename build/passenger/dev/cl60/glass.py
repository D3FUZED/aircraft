# glass.py: the skin has holes where the cockpit windows are. The picture gets dark glass there too, because the lightest shape closes the holes with skin. Run between make2.sh and fin.sh, from w4: ../venv/bin/python -I dev/cl60/glass.py
import os,shutil,numpy as np
from PIL import Image,ImageDraw
P=np.fromfile('full/cl60/body.P','f4').reshape(-1,3); I=np.fromfile('full/cl60/body.I','u4').reshape(-1,3); U=np.fromfile('full/cl60/body.U','f4').reshape(-1,2)
im=Image.open('liv/cl60/Default.png').convert('RGB'); W,H=im.size; big=im.resize((W*4,H*4),0); d=ImageDraw.Draw(big); n=0
z0=P[:,2].min(); near=lambda k:1.1<P[k,2]-z0<4.2 and 2.1<P[k,1]<3.8
E={}
for t in I:
    if not all(near(k) for k in t) or max(np.ptp(U[t],axis=0))<1e-4: continue # not the glass: that has one colour
    for a,b in((t[0],t[1]),(t[1],t[2]),(t[2],t[0])): E.setdefault(frozenset((tuple(np.round(U[a],4)),tuple(np.round(U[b],4)))),[]).append(1)
at={}
for e,v in E.items():
    if len(v)==1 and len(e)==2: a,b=e; at.setdefault(a,[]).append(b); at.setdefault(b,[]).append(a)
seen=set()
for s in at:
    if s in seen: continue
    loop=[s]; seen.add(s)
    while True:
        k=[q for q in at[loop[-1]] if q not in seen]
        if not k: break
        loop.append(k[0]); seen.add(k[0])
    closed=loop[0] in at[loop[-1]] and len(loop)>5; L=np.array([(u,1-v) for u,v in loop])*[W,H]; w,h=np.ptp(L,axis=0); print('loop',len(loop),'closed' if closed else 'open',L.min(0).round(),L.max(0).round())
    if closed and 8<w<90 and 8<h<90: d.polygon([tuple(q*4) for q in L],fill=(24,28,36)); n+=1
print('panes',n)
if n==4: big.resize((W,H),4).save('liv/cl60/Default.png'); im=Image.open('liv/cl60/Default.png'); im.save('liv/cl60/Default.webp',quality=86,method=5); shutil.copy('liv/cl60/Default.webp',os.environ.get('PAGE','../p4')+'/cl60/Default.webp')
