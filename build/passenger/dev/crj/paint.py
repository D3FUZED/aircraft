# usage: paint.py crj9|crjx   -> dev/crj/<type>_Default.png: the source's own white picture (CC BY 4.0), moved to the places of sheet.py
import sys,numpy as np
from PIL import Image,ImageFilter
H='/work/w4/'; sys.path.insert(0,H+'dev/crj')
from sheet import Sheet,roll,W
T=sys.argv[1]; S=Sheet(T); src=Image.open('/work/originals/flightgear/fgaddon/Aircraft/CRJ700-family/Models/%s-Blank.png'%('CRJ1000' if T=='crjx' else 'CRJ900')).convert('RGB'); a=np.asarray(src).astype('f4'); N=a.shape[0]
def at(u,v): # bilinear, v up
    x=np.clip(u*N-.5,0,N-1.001); y=np.clip((1-v)*N-.5,0,N-1.001); i,j=x.astype(int),y.astype(int); fx,fy=(x-i)[...,None],(y-j)[...,None]; return (a[j,i]*(1-fx)+a[j,i+1]*fx)*(1-fy)+(a[j+1,i]*(1-fx)+a[j+1,i+1]*fx)*fy
out=np.full((S.H,W,3),243,'f4'); u=(np.arange(W)+.5)/W
def rows(base,n,vof): # vof: row above the base -> v of the source
    for q in range(n): out[S.H-1-base-q]=at(u,np.full(W,vof(q+.5)))
rows(0,S.low,lambda q:q/W)
for d in 'LR':
    c,e=S.f[d][1]; rows(S.base[d],S.h,lambda q:c*roll(q/S.k+S.S0)+e)
L=slice(W//2,W); 
for d,sl in(('L',L),('R',slice(0,W//2))):
    c,e=S.f[d][1]
    for q in range(S.hf): out[S.H-1-S.base['F']-q,sl]=at(u[sl],np.full(W//2,c*((q+.5)/S.k+S.F0)+e))
Image.fromarray(out.round().clip(0,255).astype('u1')).save(H+'dev/crj/%s_Default.png'%T); print(T,'picture',W,S.H)
