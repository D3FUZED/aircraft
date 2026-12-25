# engine pictures with coloured covers: only the outside of the covers is tinted (not the pylons, the ducts and the fan). writes dev/b78/GEnx_<name>.png
import sys; W='/work/w4/'; D=W+'dev/b78/'; sys.path.insert(0,D); sys.path.insert(0,W)
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from aifit import tris
R='/work/originals/iskenderwang/787-family/Models/'; im=Image.open(R+'GEnx.png').convert('RGB').reduce(2); S=im.width; P,U,N=tris(R+'GEnx.ac'); N=np.array(N)
n=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]); c=P.mean(1); rad=np.stack([c[:,1]+1.127,c[:,2]-np.sign(c[:,2])*9.4133],1); out=(n[:,1:]*rad).sum(1)>0; m=np.isin(N,['no1enge','no2enge','lhreverser','rhreverser']); print('outside',(m&out).sum(),'inside',(m&~out).sum())
M=Image.new('L',(S,S)); d=ImageDraw.Draw(M)
for u in U[m&out]: d.polygon([(a*S,(1-b)*S) for a,b in u],fill=255)
k=np.asarray(M.filter(ImageFilter.MaxFilter(7)))>0; I=Image.new('L',(S,S)); d=ImageDraw.Draw(I)
for u in U[m&~out]: d.polygon([(a*S,(1-b)*S) for a,b in u],fill=255)
M.resize((800,800)).save(D+'ck1.png'); I.resize((800,800)).save(D+'ck2.png'); print('overlap',((np.asarray(M)>0)&(np.asarray(I)>0)).mean(),(np.asarray(M)>0).mean())
a=np.asarray(im).astype('f4'); mx,mn=a.max(2),a.min(2); w=((mx>215)&(mx-mn<18)&k)[...,None]
for nm,col in dict(United=(0,51,160),BA=(0,38,98),AC=(24,24,26),Uzbek=(0,150,215),American=(200,203,207)).items(): Image.fromarray(np.where(w,a/255*np.array(col,'f4'),a).astype('u1')).save(D+f'GEnx_{nm}.png'); print(nm)
