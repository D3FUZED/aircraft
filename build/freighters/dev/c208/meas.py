import sys; W4='/work/w4'; sys.path[:0]=[W4,W4+'/dev/c208']
import bpy,numpy as np; from mathutils.bvhtree import BVHTree; from weld import *
L=[p for _,p in polys(['fuselage','vitres','porteAG','porteAD','porteH','porteB','vitresporte','vitresAG','vitresAD'])]
V=[q for p in L for q in p]; F=[];b=0
for p in L: F.append(list(range(b,b+len(p)))); b+=len(p)
bv=BVHTree.FromPolygons(V,F); T=BVHTree.FromPolygons([q for _,p in polys(['tank']) for q in p],[list(range(sum(len(x[1]) for x in list(polys(['tank']))[:i]),sum(len(x[1]) for x in list(polys(['tank']))[:i+1]))) for i in range(258)])
print('half width of the skin (left) at heights; roof at y=0,.3,.6; keel')
hs=[-.3,-.25,-.2,-.15,-.1,0,.2,.4,.6,.8,.9,1.0,1.05,1.1,1.15,1.2,1.25]; print('x     ',*['%5.2f'%h for h in hs])
f=lambda h:'  -- ' if h is None else '%5.2f'%h
for x in [-3.2,-2.8,-2.46,-2.2,-1.8,-1.2,-.6,-.07,.3,.6,.9,1.2,1.5,1.8,2.1,2.4,2.7,3,3.5,4,4.5,5]:
    r=[bv.ray_cast((x+.003,-3,h),(0,1,0),2.9)[0] for h in hs]; r=[-q[1] if q else None for q in r]; t=[bv.ray_cast((x+.003,y,4 if y>.12 else 1.45 if x<2.7 else 4),(0,0,-1),8)[0] for y in(.15,.3,.6)]; k=bv.ray_cast((x+.003,.02,-3),(0,0,1),8)[0]; print('%5.2f '%x,*map(f,r),'| roof',*[f(q[2] if q else None) for q in t],'keel',f(k[2] if k else None))
print('pod: half width'); hs=[-.85,-.8,-.75,-.7,-.65,-.6,-.5,-.4,-.35,-.3,-.25,-.2]; print('x     ',*['%5.2f'%h for h in hs]); A=[];xs=np.arange(-4.0,2.65,.05)
for x in xs:
    r=[T.ray_cast((x+.003,-3,h),(0,1,0),2.95)[0] for h in hs]; 
    if abs(x*2-round(x*2))<.03: print('%5.2f '%x,*map(f,[-q[1] if q else None for q in r]))
vol=0
for x in xs:
    for y in np.arange(-.7,.71,.05):
        a=T.ray_cast((x+.003,y,-3),(0,0,1),8)[0]; c=bv.ray_cast((x+.003,y,-3),(0,0,1),8)[0]
        if a and c and c[2]>a[2]: vol+=(c[2]-a[2])*.05*.05
print('pod volume outside of the hull %.2f m3 = %.0f cu ft'%(vol,vol*35.31))
for n in('porteAG','porteAD','porteH','porteB','vitresAG'): B,N=loops([p for _,p in polys([n])]); a=np.array(B).reshape(-1,3); c=a.mean(0); a=a[np.argsort(np.arctan2(a[:,2]-c[2],a[:,0]-c[0]))]; print(n,[tuple(q) for q in np.unique(a[:,[0,2]].round(2),axis=0).tolist()])
