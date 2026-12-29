# usage: extras.py   after finish.py: folding hand rails and gas struts (xml/pc24_extra.json, from parts.py) become moving parts of their own in full/pc24. They open together with their door, are drawn only close up, and use the plain colours
import os,sys,json,math,numpy as np
HERE=os.path.dirname(os.path.abspath(__file__)); W4=os.path.dirname(os.path.dirname(HERE)); sys.path[:0]=[W4]; import finish
D=W4+'/full/pc24'; L,G=finish.load(D); g=G['move']; to=lambda p,o=0:np.stack([-p[...,2],p[...,1]-o*L['ground'],p[...,0]-o*L['mid']],-1); W,H=L['W'],L['H']; L['moves']=[m for m in L['moves'] if not m.get('own')]; n0=len(L['moves']); k=g['T']<n0
assert k.all(),'run full.py and finish.py first'
sw=np.array(L['swatches'],float)
for q in json.load(open(W4+'/xml/pc24_extra.json')):
    P=to(np.array(q['P'],float),1); n=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]); A=np.linalg.norm(n,axis=1); n/=np.maximum(A,1e-12)[:,None]; F=len(P); key=np.unique(np.round(P.reshape(-1,3),4),axis=0,return_inverse=True)[1].ravel(); N=np.zeros((F*3,3)); tri=np.repeat(np.arange(F),3)
    for i in range(F*3): j=tri[key==key[i]]; j=j[(n[j]@n[tri[i]])>math.cos(math.radians(62))]; N[i]=(n[j]*A[j,None]).sum(0) # smooth round the rods
    N/=np.maximum(1e-12,np.linalg.norm(N,axis=1))[:,None]; c=[int(np.argmin(((sw-np.array(m)*255)**2).sum(1))) for m in q['m']]; U=np.array([((s*16+8)%W/W,8/H) for s in c]).repeat(3,0); b=len(g['P']); T=len(L['moves']); K=F*3
    st=[dict(k='r',c=[round(float(v),4) for v in to(np.array(s['c']),1)],a=[round(float(v),5) for v in to(np.array(s['a']))],v=[[round(u,4),round(v,3)] for u,v in s['v']]) for s in q['steps']]
    L['moves'].append(dict(name=q['name'],ch=q['ch'],door=q['door'],arm=1,own=1,steps=st)); R,first,back=np.unique(np.round(np.concatenate([P.reshape(-1,3),N,U],1),4),axis=0,return_index=True,return_inverse=True); V=len(R) # each corner once: they would take 12 kB otherwise
    for x,v in dict(P=P.reshape(-1,3)[first].astype('<f4'),N=N[first].astype('<f4'),U=U[first].astype('<f4'),T=np.full(V,T,'u1'),L=np.ones(V,'u1'),I=(b+back.ravel()).astype('<u4')).items(): g[x]=np.concatenate([g[x],v])
    print(q['name'],F)
L['tris']['move']=len(g['I'])//3
for x,t in finish.TY.items(): g[x].astype(t).tofile(f'{D}/move.{x}')
json.dump(L,open(D+'/layout.json','w')); print('move',L['tris'])
