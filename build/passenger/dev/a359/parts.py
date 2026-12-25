import json,sys,numpy as np
t=sys.argv[1]; d=f'/work/w4/full/{t}/'; L=json.load(open(d+'layout.json')); T=np.fromfile(d+'move.T','u1'); I=np.fromfile(d+'move.I','<u4').reshape(-1,3)
c=np.bincount(T[I[:,0]],minlength=len(L['moves'])); print(sum(c),{p['name']:int(c[i]) for i,p in enumerate(L['moves'])})
D=np.load(d+'tri.npz'); k=D['K']; O=D['O'][k==0]; n,c=np.unique(O,return_counts=True); print(sorted([(int(b),str(a)) for a,b in zip(n,c)],reverse=True)[:40])
