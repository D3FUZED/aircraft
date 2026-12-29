# sharp.py: after make2.sh. The white picture once more with less loss than bake.py takes, for the thin lines of a small aircraft
import os,json,sys,numpy as np; from PIL import Image,ImageFilter; H=(__import__('os').path.abspath(__file__).rsplit('/',4)[0]+'/'); sys.path.insert(0,H+'w4/dev/pc12'); import sheet as SH
f=H+'p4/pc12/Default.webp'; im=np.asarray(Image.open(H+'w4/liv/pc12/Default.png').convert('RGB')).copy()
Image.fromarray(im).save(H+'w4/liv/pc12/Default.png'); Image.fromarray(im).save(f,quality=95,method=6); print('Default.webp',os.path.getsize(f)//1024,'kB')
