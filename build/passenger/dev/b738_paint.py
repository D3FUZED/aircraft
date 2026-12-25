# corrected copies of three 737-800 pictures for the MAX 8: no "BOEING 737-800" text. White, Alaska, United and KLM are drawn by dev/own/b737
import numpy as np,os
from PIL import Image
Q='/work/originals/yv3399/737-800yv/Models/Liveries-800/'; H=os.path.dirname(os.path.abspath(__file__)); N=2048
get=lambda f:np.asarray(Image.open(Q+f).convert('RGB')).astype('f4').copy()
save=lambda a,n:Image.fromarray(a.round().clip(0,255).astype('u1')).save(H+'/'+n+'.png')
def fill(a,x0,x1,y0,y1): t=np.linspace(0,1,y1-y0)[:,None,None]; a[y0:y1,x0:x1]=a[y0-1,x0:x1][None]*(1-t)+a[y1,x0:x1][None]*t
for f,n,B in (('TUI-blue.png','b38m_tui',((1514,1649,173,186),(414,550,391,406))),('THY.png','b38m_thy',((508,630,138,152),(1428,1552,358,374))),('WJA2.png','b38m_wja',((523,688,115,132),(1373,1538,338,355)))):
    a=get(f); [fill(a,*b) for b in B]; save(a,n)
