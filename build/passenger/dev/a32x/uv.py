import sys; sys.path.insert(0,'/work/w4')
from acn import parse
import numpy as np
O,_=parse('/work/originals/legoboyvdlp/a320-family/Models/Fuselage/res/A320-216.ac')
R=[]
for o in O:
    if o['tex'].split('/')[-1]!='Fuse-Main.png': continue
    for fl,mt,s in o['S']:
        for i in range(len(s)):
            a,b=s[i],s[(i+1)%len(s)]; pa,pb=o['V'][a[0]],o['V'][b[0]]; dx=pb[0]-pa[0]
            if abs(dx)>.3 and o['name']=='Fuselage': R.append((pa[0],pb[0],a[1],b[1],a[2],b[2],pa[2],pa[1]))
R=np.array(R); x=(R[:,0]+R[:,1])/2; du=(R[:,3]-R[:,2])/(R[:,1]-R[:,0]); m=(np.abs(R[:,0])<9)&(np.abs(R[:,1])<11)
v=(R[:,4]+R[:,5])/2
for v0 in np.arange(0,1,.04):
    q=m&(v>=v0)&(v<v0+.04)
    if q.sum()>5:
        k=np.median(du[q]); u0=R[q,2]-k*R[q,0]; print('v %.2f n %d du/dx %.5f (spread %.5f) u at x=0 median %.4f p5 %.4f p95 %.4f z %.2f..%.2f'%(v0,q.sum(),k,np.percentile(np.abs(du[q]-k),90),np.median(u0),*np.percentile(u0,[5,95]),R[q,6].min(),R[q,6].max()))
