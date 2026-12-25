# is every point of the hold inside the painted skin (doors closed)? smallest distance per station
import sys; W4='/work/w4/'; import numpy as np,bpy,json; from mathutils.bvhtree import BVHTree
D=np.load(W4+'full/at7f/tri.npz'); P,K=D['P'].astype(float),D['K']; print('kinds',{int(k):int((K==k).sum()) for k in np.unique(K)})
n0=P[:,:,2].min(); S=P[K<2]; B=BVHTree.FromPolygons([tuple(v) for v in S.reshape(-1,3)],[(i*3,i*3+1,i*3+2) for i in range(len(S))]); c=json.load(open(W4+'cfg/at7f.json'))['hold']; Y=c['y']
bad=0
for z in np.arange(3.0,21.01,.25):
    w=[np.interp(z,[s[0] for s in c['sec']],[s[1][i] for s in c['sec']]) for i in range(len(Y))]; g=[]
    for y,x in zip(Y,w):
        for s in(1,-1):
            h=B.find_nearest((s*x,y,z+n0)); r=B.ray_cast((s*x,y,z+n0),(s,0,0),3)[0]; g.append((h[3] if r else -9,y,s))
    m=min(g); bad+=m[0]<.03
    if z%1<.01 or m[0]<.03: print('z %.2f smallest gap to the skin %.3f m at height %.2f side %d'%(z,*m))
print('stations with less than 3 cm:',bad)
# free width for a pallet at floor height
for z in(4,8,12,16,19,20,21): print('z',z,'floor width in the hold %.2f m'%(2*np.interp(z,[s[0] for s in c['sec']],[s[1][0] for s in c['sec']])))
