# lock.py <type>: after full.py, before build4.mjs: points where a door touches the skin stay where they are when the model is made lighter (full.py does this only for doors made with "cuts"), so that closed doors have no slits
import sys,json,os; import numpy as np
d=f'{os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))}/full/{sys.argv[1]}'; L=json.load(open(d+'/layout.json')); nd=len(L['doors'])
B=np.fromfile(d+'/body.P','<f4').reshape(-1,3); BL=np.fromfile(d+'/body.L','u1'); M=np.fromfile(d+'/move.P','<f4').reshape(-1,3); ML=np.fromfile(d+'/move.L','u1'); T=np.fromfile(d+'/move.T','u1')
for i in range(nd):
    m=np.nonzero(T==i)[0]; q=M[m]; near=np.nonzero(((B>q.min(0)-.05)&(B<q.max(0)+.05)).all(1))[0]; D=np.linalg.norm(q[:,None]-B[near][None],axis=2); a=D.min(1)<.006; b=D.min(0)<.006
    ML[m if len(m)<60 else m[a]]=1; BL[near[b]]=1; print(L['doors'][i]['name'],'door points',len(m),'locked',int(a.sum()),'skin points locked',int(b.sum()))
BL.tofile(d+'/body.L'); ML.tofile(d+'/move.L')
