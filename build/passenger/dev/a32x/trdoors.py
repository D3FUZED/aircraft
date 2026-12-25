# where the background A321/A320 pictures have windows and doors, in metres from the nose
import sys,re,os; W='/work/w4'; sys.path.insert(0,W)
import numpy as np
from PIL import Image
src=open(W+'/bake.py').read(); ns={'json':__import__('json'),'np':np}; exec(re.search(r'def glbtri.*?(?=\ndef crown)',src,re.S)[0],ns)
t=sys.argv[1]; P,U=ns['glbtri'](W+f'/glb/fgai/{t}.glb'); a=np.asarray(Image.open(f'/work/originals/flightgear/fgdata/AI/Aircraft/{t.upper()}/Textures/{sys.argv[2]}/{t.upper()}-tex.png').convert('RGB')).astype(float)
z0=P[:,:,2].min(); print('length',np.ptp(P[:,:,2]))
n=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]); n/=np.linalg.norm(n,axis=1)[:,None]
for sd in (-1,1):
    q=(np.abs(P[:,:,0]).max(1)<2.6)&(n[:,0]*sd>.6)&(np.ptp(P[:,:,2],axis=1)>3); d=P[q]; u=U[q]
    k=[]; 
    A=np.stack([d[...,2].ravel()-z0,np.ones(d[...,2].size)],1); s,r=np.linalg.lstsq(A,u[...,0].ravel(),rcond=None)[:2]; print('side',sd,'u = %.6f z + %.5f'%tuple(s),'v range',u[...,1].min(),u[...,1].max(),'y',d[...,1].min(),d[...,1].max(),'res',r)
    print('   px per m',s[0]*1024); hv=np.array(sorted({(round(float(y),2),round(float(v),4)) for y,v in zip(d[...,1].ravel(),u[...,1].ravel())})); print(hv[:30].tolist())
