# Where every point of the 737-800 / 737-900 paint sheet lies on the aircraft. Source: the finished shapes full/b738 and full/b739 (tri.npz, layout.json, body.*); no picture is read.
import os,sys,json,math,numpy as np
H=os.path.dirname(os.path.abspath(__file__)); W=os.path.dirname(os.path.dirname(os.path.dirname(H))); N=4096
NOSE={'b737':16.79598,'b738':19.71035,'b739':20.9925}
def tris(t):
    D=dict(np.load(f'{W}/full/{t}/tri.npz')); L=json.load(open(f'{W}/full/{t}/layout.json')); tex=np.array([str(s['tex']) for s in L['isl']])[D['I']]; m=np.char.startswith(tex,'737-')
    P=D['P'][m].astype('f8').copy(); P[...,2]+=NOSE[t]; return D['O'][m].astype(str),P,taken(D['S'][m].astype('f8'),D['I'][m],L),D['K'][m],tex[m],L
def taken(S,I,L,g=3): # bake.py takes 3 points more round every piece; where that would reach past the edge of the sheet it takes less and stretches the piece a little (up to 3 points, 5 cm, at the nose and tail of the 737-900). This gives the place in the sheet that really ends up at each corner, so lines and letters fall exactly on the shape.
    S=S.copy()
    for i in np.unique(I):
        s=L['isl'][i]; b=s['box']; m=I==i
        for ax,(lo,hi,n) in enumerate(((b[0],b[2],s['pos'][2]),(b[1],b[3],s['pos'][3]))):
            if hi-lo<1e-9: continue
            f=(hi-lo)/n; x0,x1=max(0,lo-g*f),min(1,hi+g*f); S[m,:,ax]=x0+(g+(S[m,:,ax]-lo)/f)/(n+2*g)*(x1-x0)
    return S
def build(t,grow=14):
    f=f'{H}/cache/geo_{t}.npz'; src=f'{W}/full/{t}/tri.npz'
    if os.path.exists(f) and os.path.getmtime(f)>max(os.path.getmtime(src),os.path.getmtime(os.path.abspath(__file__))): return dict(np.load(f))
    O,P,S,K,tex,L=tris(t); q=np.stack([S[...,0]*N-.5,(1-S[...,1])*N-.5],2); idx=np.full((N,N),-1,'i4'); clash={}
    last={'fuselage':2,'handle':3}
    small=np.array([(o.startswith('door') and s[:,1].max()<.42 and s[:,0].min()>.11) for o,s in zip(O,S)]); order=np.argsort([last.get('handle') if h else last.get(o,1) for o,h in zip(O,small)],kind='stable')
    A=np.full((len(O),3,3),np.nan) # position = A . (x,y,1)
    for k in order:
        if O[k]=='lreverserib_0': continue # inner wall of the engine, never seen; it lies across two doors and an exit in the sheet, which need the room round them for their own colour
        a=q[k]; d=(a[1,1]-a[2,1])*(a[0,0]-a[2,0])+(a[2,0]-a[1,0])*(a[0,1]-a[2,1])
        if abs(d)<1e-6: continue
        A[k]=np.linalg.solve(np.c_[a,np.ones(3)],P[k]).T
        lo=np.floor(a.min(0)).astype(int).clip(0); hi=np.minimum(np.ceil(a.max(0)).astype(int),N-1); X,Y=np.meshgrid(np.arange(lo[0],hi[0]+1),np.arange(lo[1],hi[1]+1))
        if not X.size: continue
        u=((a[1,1]-a[2,1])*(X-a[2,0])+(a[2,0]-a[1,0])*(Y-a[2,1]))/d; v=((a[2,1]-a[0,1])*(X-a[2,0])+(a[0,0]-a[2,0])*(Y-a[2,1]))/d; w=1-u-v; m=(u>=-1e-6)&(v>=-1e-6)&(w>=-1e-6); ys,xs=Y[m],X[m]
        old=idx[ys,xs]; o=old[old>=0]
        for j in np.unique(O[o]) if len(o) else ():
            if j!=O[k]: clash[(j,O[k])]=clash.get((j,O[k]),0)+int((O[o]==j).sum())
        idx[ys,xs]=k
    print(t,'overlaps',{str(k):v for k,v in clash.items() if v>50}); inside=idx>=0
    for i in range(grow): # the paint runs on a little past the edge of every piece
        for dy,dx in ((0,1),(0,-1),(1,0),(-1,0)):
            r=np.roll(idx,(dy,dx),(0,1)); m=(idx<0)&(r>=0); idx[m]=r[m]
    ys,xs=np.nonzero(idx>=0); k=idx[ys,xs]; B=np.stack([xs,ys,np.ones(len(xs))],1); pos=np.einsum('nij,nj->ni',A[k],B).astype('f4')
    n=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]); n/=np.maximum(1e-12,np.linalg.norm(n,axis=1,keepdims=True)); names=sorted(set(O)); oid=np.array([names.index(o) for o in O]); oid=np.where(small,len(names),oid); names=names+['handle']
    r=dict(ys=ys.astype('i2'),xs=xs.astype('i2'),P=pos,N=n[k].astype('f4'),o=oid[k].astype('i1'),inside=inside[ys,xs],names=np.array(names),tri=k.astype('i4')); np.savez_compressed(f,**r); return r
def hull(p): # outline of a door in (z,y)
    p=np.unique(np.round(p,4),axis=0); p=p[np.lexsort((p[:,1],p[:,0]))]; out=[]
    for q in (p,p[::-1]):
        h=[]
        for a in q:
            while len(h)>1 and (h[-1][0]-h[-2][0])*(a[1]-h[-2][1])-(h[-1][1]-h[-2][1])*(a[0]-h[-2][0])<=1e-9: h.pop()
            h.append(a)
        out+=h[:-1]
    return np.array(out)
def outlines(t): # the cut doors: outline polygons in (z from the nose, y), and side
    O,P,S,K,tex,L=tris(t); R={}
    for o in ('doorLF','doorLR','doorRF','doorRR','cargodoorF','cargodoorR','EexitLF','EexitLR','EexitRF','EexitRR','EexitLH','EexitRH'):
        if not (O==o).any(): continue
        m=(O==o)&~((S[...,1].max(1)<.42)&(S[...,0].min(1)>.11)); p=P[m].reshape(-1,3); R[o]=(hull(p[:,[2,1]]),1 if p[:,0].mean()>0 else -1)
    return R
def rimlines(t): # the outline of the cockpit glass: straight pieces in space (n,2,3)
    p=max(dark(t),key=lambda q:np.ptp(q[:,0])); T=p.reshape(-1,3,3); k=np.round(T*500).astype(int); E={}
    for a,b in zip(k,T):
        for i in range(3):
            j=(i+1)%3; e=tuple(sorted((tuple(a[i]),tuple(a[j]))))
            if e[0]!=e[1]: E.setdefault(e,[]).append((b[i],b[j]))
    return np.array([v[0] for v in E.values() if len(v)==1])
def far(p,L): # distance of points to straight pieces
    d=np.full(len(p),9.,'f4')
    for a,b in L: e=b-a; t=(((p-a)@e)/(e@e)).clip(0,1); d=np.minimum(d,np.linalg.norm(p-a-t[:,None]*e,axis=1))
    return d
def dark(t): # window glass that is part of the shape: list of (side, z0,z1,y0,y1, points)
    L=json.load(open(f'{W}/full/{t}/layout.json')); c=[i for i,s in enumerate(L['swatches']) if s==[34,42,50]][0]; r=lambda k,d:np.fromfile(f'{W}/full/{t}/body.{k}',d); P=r('P','<f4').reshape(-1,3).astype('f8'); U=r('U','<f4').reshape(-1,2); I=r('I','<u4').reshape(-1,3); q=((1-U[:,1])*L['H']>L['H']-16)&((U[:,0]*L['W']//16).astype(int)==c); T=P[I[q[I].all(1)]]; T[...,2]+=NOSE[t]
    k=np.round(T.reshape(-1,3)*500).astype(int); _,ix=np.unique(k,axis=0,return_inverse=True); ix=ix.reshape(-1,3); par=list(range(ix.max()+1))
    def f(a):
        while par[a]!=a: par[a]=par[par[a]]; a=par[a]
        return a
    for a,b,d in ix: par[f(a)]=f(b); par[f(b)]=f(d)
    g=np.array([f(a) for a in ix[:,0]]); out=[]
    for j in np.unique(g): p=T[g==j].reshape(-1,3); out.append(p)
    return out
def unlit(t): # cabin windows that bake.py paints on, but not on parts it packs together with the engines (there the sheet has to show them): part name -> (x, y, z from the nose, height, length)
    L=json.load(open(f'{W}/full/{t}/layout.json')); D=np.load(f'{W}/full/{t}/tri.npz'); O=D['O'].astype(str); R={}
    for o in ('EexitLF','EexitLR','EexitRF','EexitRR','EexitLH','EexitRH'):
        if not (O==o).any(): continue
        m=O==o; c=D['P'][m].reshape(-1,3); i=np.bincount(D['I'][m]).argmax()
        if L['isl'][i]['cen']<=.8 and L.get('panes'): R[o]=[(x,y,z+NOSE[t],h,l) for x,y,z,h,l in L['panes'] if x*c[:,0].mean()>0 and c[:,2].min()<z<c[:,2].max()]
    return R
if __name__=='__main__':
    for t in sys.argv[1:] or ('b737','b738','b739'):
        g=build(t); print(t,len(g['ys']),{str(n):int((g['o']==i).sum()) for i,n in enumerate(g['names'])})
        for k,(h,s) in outlines(t).items(): print('  ',k,s,'z %.3f..%.3f y %.3f..%.3f'%(h[:,0].min(),h[:,0].max(),h[:,1].min(),h[:,1].max()),len(h))
        for p in dark(t): print('   glass x %.2f..%.2f z %.3f..%.3f y %.3f..%.3f'%(p[:,0].min(),p[:,0].max(),p[:,2].min(),p[:,2].max(),p[:,1].min(),p[:,1].max()),len(p)//3)
