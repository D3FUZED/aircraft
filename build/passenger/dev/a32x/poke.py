# poke.py <type>: does a tyre come through the top of the wing root or the belly fairing while the gear folds?  (e = leg longer by e metres)
import sys,json,numpy as np; sys.path[:0]=['.']; import moves; import bpy; from mathutils.bvhtree import BVHTree; from mathutils import Vector
d=f'full/{sys.argv[1]}/'; r=lambda n,t:np.fromfile(d+n,t); L=json.load(open(d+'layout.json'))
B=r('body.P','<f4').reshape(-1,3); I=r('body.I','<u4').reshape(-1,3); k=(np.abs(B[I][:,:,0]).max(1)<6)&(np.abs(B[I][:,:,2]).max(1)<8); bv=BVHTree.FromPolygons([tuple(map(float,v)) for v in B],[tuple(map(int,t)) for t in I[k]])
P=r('move.P','<f4').reshape(-1,3); T=r('move.T','u1'); print([ (i,m['name']) for i,m in enumerate(L['moves']) if m['ch']=='G'])
for nm in ('MLGSlidingTubeAxleL','MLGSlidingTubeAxleR','NLGSlidingTubeAxle'):
    i=next(i for i,m in enumerate(L['moves']) if m['name']==nm); q=P[T==i]; w=q[q[:,1]<1.15]; st=L['moves'][i]['steps']; print(nm,len(w),st)
    for e in (0,.1,.2):
        o=[]
        for u in np.linspace(.3,1,29):
            M=moves.mat(st,u); p=np.unique((np.c_[w-[0,e,0],np.ones(len(w))]@M.T)[:,:3].round(2),axis=0); n=0; h=0
            for v in p:
                if nm[0]=='M' and v[1]<2.2: continue
                H=[]; a=Vector(v.tolist())
                while len(H)<8:
                    c=bv.ray_cast(a,Vector((0,1,0)),6)
                    if c[0] is None: break
                    H.append(c[1].y); a=c[0]+Vector((0,.002,0))
                if not H:
                    c=bv.ray_cast(Vector(v.tolist()),Vector((0,-1,0)),3); 
                    if c[0] is not None: n+=1; h=max(h,c[3])
            if n: o.append((round(float(u),3),n,round(h,2)))
        print(' longer by',e,'outside above:',o)
