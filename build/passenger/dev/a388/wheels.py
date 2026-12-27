import sys; sys.path.insert(0,'/work/w4')
from acn import parse; import numpy as np
o=parse('/work/originals/lincolnworks-flightgear/a380-omega/Models/a380.ac')[0]
for q in o:
    if 'Wheel' not in q['name']: continue
    V=np.array(q['V'])[:,[0,2,1]]; V[:,1]*=-1; c=(V.min(0)+V.max(0))/2; R=np.ptp(V[:,0])/2; ys=V[:,1]
    # gap between the two wheels
    h=np.sort(np.unique(ys.round(3))); inner=min(abs(ys-c[1])[np.hypot(V[:,0]-c[0],V[:,2]-c[2])>.9*R]); 
    print(q['name'],'centre',c.round(3),'R %.3f'%R,'half track out %.3f in %.3f'%(np.ptp(ys)/2,inner))
    for s in(-1,1):
        for side in('out','in'):
            P=[];U=[];Y=[]
            for _,_,S in q['S']:
                p=V[[x[0] for x in S]]
                if (p[:,1].mean()-c[1])*s<0 or len(S)<3: continue
                n=np.cross(p[1]-p[0],p[2]-p[0]); l=np.linalg.norm(n)
                if l<1e-9: continue
                n/=l; ny=n[1]*s*(1 if side=='out' else -1)
                if ny>.8: P+=[[*(x[[0,2]]-c[[0,2]]),1] for x in p]; U+=[x[1:] for x in S]; Y+=list(abs(p[:,1]-c[1]))
            if len(P)<6: print('  ',s,side,'none'); continue
            P=np.array(P);U=np.array(U); K,_,_,_=np.linalg.lstsq(P,U,rcond=None); e=np.abs(P@K-U); print('  ',s,side,len(P),K.T.round(4).tolist(),'err mean %.4f max %.3f'%(e.mean(),e.max()),'y %.3f..%.3f'%(min(Y),max(Y)),'r max %.2f'%np.hypot(P[:,0],P[:,1]).max())
