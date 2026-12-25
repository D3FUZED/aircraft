import sys,json,numpy as np
t=sys.argv[1]; D=np.load(f'full/{t}/tri.npz'); P,S,K,O,I=D['P'],D['S'],D['K'],D['O'],D['I']; L=json.load(open(f'full/{t}/layout.json')); main=[s['tex'] for s in L['isl']]
nose=P[:,:,2].min(); sel=np.array([str(o).startswith('fuselage') for o in O])&(K==0)
for s in (1,-1):
    n=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]); ar=np.linalg.norm(n,axis=1); n/=np.maximum(ar,1e-9)[:,None]
    m=sel&(n[:,0]*s>.5)&(ar>.002); p=P[m].reshape(-1,3); u=S[m].reshape(-1,2); q=u
    for it in range(8):
        A=np.stack([p[:,2]-nose,np.ones(len(p))],1); a=np.linalg.lstsq(A,u[:,0],rcond=None)[0]; ra=np.abs(A@a-u[:,0]); B=np.stack([p[:,1],np.ones(len(p))],1); b=np.linalg.lstsq(B,1-u[:,1],rcond=None)[0]; rb=np.abs(B@b-1+u[:,1]); k=(ra<max(.001,np.percentile(ra,85)))&(rb<max(.001,np.percentile(rb,85))); p,u=p[k],u[k]
    print(s,'u=%.6f z + %.6f'%tuple(a),'v(down)=%.6f y + %.6f'%tuple(b),ra.max(),rb.max(),len(p),'z',(p[:,2]-nose).min(),(p[:,2]-nose).max(),'y',p[:,1].min(),p[:,1].max())
    if s==1:
        for n,x0,x1,y0,y1 in (('R1',.7426,.7686,.38,.50),('C1',.6786,.7074,.4939,.5409),('C2',.2596,.2884,.4939,.5409)): print(n,'z',sorted(((x0-a[1])/a[0],(x1-a[1])/a[0])),'y',(y1-b[1])/b[0],(y0-b[1])/b[0])
