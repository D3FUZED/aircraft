import sys,json,numpy as np
sys.path.insert(0,'.')
J=json.load(open(sys.argv[1])); 
for t in sys.argv[2:]:
    D=np.load(f'full/{t}/tri.npz'); P=D['P'].astype(float); m=D['K']<2; Q=P[m]
    # sample points on all triangles
    r=np.random.default_rng(0); a=r.random((len(Q),40,2)); s=a.sum(2)>1; a[s]=1-a[s]; S=(Q[:,None,0]+a[...,:1]*(Q[:,None,1]-Q[:,None,0])+a[...,1:]*(Q[:,None,2]-Q[:,None,0])).reshape(-1,3); S=np.concatenate([S,Q.reshape(-1,3)])
    e=J['types'][t]; print(t,e['flash'],'fin',e.get('fin'),'z range',S[:,2].min().round(2),S[:,2].max().round(2))
    for l in e['lamps']:
        d=np.linalg.norm(S-np.array(l['p']),axis=1); i=d.argmin(); print('  ',l['k'],l['p'],'dist %.2f'%d[i],'nearest',S[i].round(2).tolist(),l.get('src'),{k:v for k,v in l.items() if k not in('k','p','d','a','c','src')})
