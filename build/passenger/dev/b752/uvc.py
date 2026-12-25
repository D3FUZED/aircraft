import sys; sys.path.insert(0,'/work/w4/dev/b752')
import numpy as np
from PIL import Image
from uvfit import load
B='/work/originals/fgmembers/757-200/Models/'
im=np.asarray(Image.open(B+'Liveries/UAL.png').convert('RGBA')).astype(int); rb=np.asarray(Image.open(B+'RB211.png').convert('RGBA')).astype(int)
for f in ('757-200.ac','757-200RB211engines.ac','winglets.ac'):
    for o in load(B+f):
        if o['tex'] not in ('FIN.png','RB211.png') or o['name'].startswith('Cube') : continue
        A=im if o['tex']=='FIN.png' else rb
        U=np.array([np.mean([q[1:] for q in s[2]],0) for s in o['S']]); X=((U[:,0]%1)*1023).astype(int); Y=((1-U[:,1]%1)*1023).astype(int); c=A[Y,X]
        print(o['name'][:22],len(o['S']),'px %d-%d %d-%d'%(X.min(),X.max(),Y.min(),Y.max()),'median',np.median(c,0).astype(int),'rep',o['rep'],o['toff'],end=' ; ')
