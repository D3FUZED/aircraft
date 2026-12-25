import sys,os; W='/work/w4/'; sys.path.insert(0,W)
import numpy as np
from acn import parse
from PIL import Image
def comps(m):
    S=set(zip(*[x.tolist() for x in np.nonzero(m)])); R=[]
    while S:
        q=[S.pop()]; y0=y1=q[0][0]; x0=x1=q[0][1]; n=0
        while q:
            y,x=q.pop(); n+=1; y0=min(y0,y);y1=max(y1,y);x0=min(x0,x);x1=max(x1,x)
            for d in((0,1),(1,0),(0,-1),(-1,0),(1,1),(1,-1),(-1,1),(-1,-1)):
                k=(y+d[0],x+d[1])
                if k in S: S.remove(k); q.append(k)
        R.append((slice(y0,y1+1),slice(x0,x1+1)))
    return R
Image.MAX_IMAGE_PIXELS=None
R='/work/originals/iskenderwang/787-family/Models/'
for n in ('9','8','10'):
    a=np.asarray(Image.open(R+f'787-{n}.png').convert('RGB')).astype(int)[:2000]
    print(n,'ring colour',a[1400:1420,1010:1030].reshape(-1,3).min(0) if n=='9' else '')
    m=(np.abs(a-np.array([160,160,160])).max(2)<12); O=[]
    for i,s in enumerate(comps(m)):
        h,w=s[0].stop-s[0].start,s[1].stop-s[1].start
        if h>120 and w>100: O.append((s[1].start,s[0].start,s[1].stop,s[0].stop))
    objs,_=parse(R+f'787-{n}.ac'); T=[]
    for o in objs:
        if o['name'] in('fuselage','fwdcargodoor','aftcargodoor','bulkcargodoor'):
            for fl,mt,s in o['S']:
                for j in range(1,len(s)-1):
                    t=(s[0],s[j],s[j+1]); T.append(([o['V'][q[0]] for q in t],[(q[1],q[2]) for q in t]))
    P=np.array([t[0] for t in T]); U=np.array([t[1] for t in T]); nose=P[:,:,0].min(); print('nose',nose)
    def at(px,py):
        u,v=px/8192,1-py/8192; r=[]
        A,B,C=U[:,0],U[:,1],U[:,2]; d=(B[:,1]-C[:,1])*(A[:,0]-C[:,0])+(C[:,0]-B[:,0])*(A[:,1]-C[:,1]); d[np.abs(d)<1e-14]=1e-14
        x=((B[:,1]-C[:,1])*(u-C[:,0])+(C[:,0]-B[:,0])*(v-C[:,1]))/d; y=((C[:,1]-A[:,1])*(u-C[:,0])+(A[:,0]-C[:,0])*(v-C[:,1]))/d; z=1-x-y; k=np.nonzero((x>=-1e-4)&(y>=-1e-4)&(z>=-1e-4))[0]
        return [(P[i,0]*x[i]+P[i,1]*y[i]+P[i,2]*z[i]) for i in k]
    for b in O:
        c=[at(b[0],(b[1]+b[3])/2),at(b[2],(b[1]+b[3])/2),at((b[0]+b[2])/2,b[1]),at((b[0]+b[2])/2,b[3])]
        if not all(c): print(b,'none'); continue
        q=[x[0] for x in c]; print(b,'side',round(q[0][2],2),'z %.3f %.3f'%(q[0][0]-nose,q[1][0]-nose),'y %.3f %.3f'%(q[3][1],q[2][1]),'x top %.2f bottom %.2f'%(q[2][2],q[3][2]),len(c[0]))
