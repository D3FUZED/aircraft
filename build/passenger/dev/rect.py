import sys,json,numpy as np; H=sys.path[0].rsplit('/',1)[0]
sys.path.insert(0,'/work/w4/dev'); sys.path.insert(0,'/work/w4'); import wheels,moves
for t in sys.argv[1:]:
    for n in ('body','move'):
        L,I,T,P,N,U=wheels.load(t,n); Q=P.copy()
        if n=='move':
            for m,mv in enumerate(L['moves']):
                if mv['ch']=='G': M=moves.mat(mv['steps'],0); q=T==m; Q[q]=P[q]@M[:3,:3].T+M[:3,3]
        c=Q[I]; nn=np.cross(c[:,1]-c[:,0],c[:,2]-c[:,0]); A=np.linalg.norm(nn,axis=1)/2; nx=np.abs(nn[:,0])/(2*A+1e-9); top=c[:,:,1].max(1); bot=c[:,:,1].min(1); ctr=c.mean(1)
        s=(nx>.9)&(A>.08)&(np.abs(ctr[:,0])>1.4)&(np.abs(ctr[:,0])<3.2)&(top>1.9)&(top<4)&(ctr[:,2]>-2)&(ctr[:,2]<5)
        for f in np.nonzero(s)[0]: print(t,n,L['moves'][T[I[f,0]]]['name'] if n=='move' else T[I[f,0]],'A%.2f'%A[f],ctr[f].round(2).tolist(),'y',bot[f].round(2),top[f].round(2),'uv',U[I[f]].mean(0).round(3).tolist())
