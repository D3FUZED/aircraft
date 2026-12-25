# do the holds stay inside the skin, and do the containers fit?  reads full/b76f (metres on the ground, nose at z=-27.44)
import sys,json,numpy as np; W4='/work/w4'; sys.path.insert(0,W4)
import bpy; from mathutils.bvhtree import BVHTree
C=json.load(open(W4+'/cfg/b76f.json'))['cuts']; src=open(W4+'/dev/b763/prep.py').read(); exec(src[:src.index('# ---- outlines')]); T=tree({FUS})
def skin(z,y): return min(abs((T.ray_cast((z-26.91,s*6,y-.05),(0,-s,0),9)[0] or (0,0))[1]) for s in (1,-1))
for d in('M1','C1','C2'):
    D=C[d]['deck']; W=D['w']; N=D.get('narrow',[[0,0],[1,0]]); ins=lambda z:float(np.interp(z,[q[0] for q in N],[q[1] for q in N])); worst=(9,)
    for z in np.arange(D['z'][0],D['z'][1]+.01,.25):
        for y in np.linspace(W[0][1],W[-1][1],40):
            m=skin(z,y)-(np.interp(y,[q[1] for q in W],[q[0] for q in W])-ins(z)); worst=min(worst,(round(m,3),round(z,2),round(y,2)))
    half=lambda y,z:np.interp(y,[q[1] for q in W],[q[0] for q in W])-ins(z)
    print(d,'smallest distance room to skin %.3f m at z %.2f y %.2f'%worst,'| length %.1f m'%(D['z'][1]-D['z'][0]),'floor half width %.2f'%half(W[0][1],15 if d!='C2' else 32),'height %.2f'%(W[-1][1]-W[0][1]))
    if d=='M1':
        zz=[z for z in np.arange(7,45,.05) if half(4.23,z)>=2.27]; print('  floor wide enough for two rows of 2.24 m (3 cm play) from %.2f to %.2f: %.1f pairs of 3.18 m'%(zz[0],zz[-1],(zz[-1]-zz[0])/3.18))
        print('  half width at container height',[(h,round(float(half(4.22+h,15)),2)) for h in (0,.5,1,1.5,2,2.2,2.44,2.6)])
    else: print('  half width above the floor',[(h,round(float(half(W[0][1]+h,15 if d=='C1' else 32)),2)) for h in (0,.3,.6,.9,1.1,1.3,1.5,1.63)])
