import sys; W4='/work/w4'; sys.path.insert(0,W4)
import numpy as np; from acn import parse
M='/work/originals/flightgear/fgdata/AI/Aircraft/Cessna208Caravan/Models/'
O={o['name']:o for o in parse(M+'caravan.ac')[0]+parse(M+'wheels.ac')[0]+parse(M+'tank.ac')[0]}
def polys(names):
    for n in names:
        o=O[n]
        for fl,mt,s in o['S']:
            if fl&15: continue
            yield n,[(o['V'][q[0]][0],-o['V'][q[0]][2],o['V'][q[0]][1]) for q in s]
def comps(L):
    par={}
    def f(i):
        while par.setdefault(i,i)!=i: i=par[i]
        return i
    for p in L:
        k=[tuple(np.round(q,3)) for q in p]
        for i in k[1:]: par[f(i)]=f(k[0])
    g={}
    for p in L: g.setdefault(f(tuple(np.round(p[0],3))),[]).append(p)
    return list(g.values())
def loops(L,tol=.002):
    key=lambda p:tuple(int(round(v/tol)) for v in p); E={}
    for p in L:
        k=[key(q) for q in p]
        for a,b,pa,pb in zip(k,k[1:]+k[:1],p,p[1:]+p[:1]):
            if a==b: continue
            e=(min(a,b),max(a,b)); E.setdefault(e,[]).append((pa,pb))
    B=[v[0] for v in E.values() if len(v)==1]; N=[v for v in E.values() if len(v)>2]; return B,N
if __name__=='__main__':
    for n in ('fuselage','vitres','porteAG','porteH','porteB','vitresporte','vitresAG','tank','trous','sousnez','ailes','antennes'):
        L=[p for _,p in polys([n])]; C=comps(L); print('##',n,len(L),'faces',len(C),'pieces')
        for c in sorted(C,key=len,reverse=True)[:14]: a=np.array([q for p in c for q in p]); B,N=loops(c); print('  ',len(c),'open edges',len(B),'x %.2f..%.2f y %.2f..%.2f z %.2f..%.2f'%tuple(np.stack([a.min(0),a.max(0)],1).ravel()))
    A=['fuselage']; B,N=loops([p for _,p in polys(A)]); print(len(B),len(N))
    A=['fuselage','vitres','porteAG','porteAD','porteH','porteB','vitresporte','vitresAG','vitresAD']; B,N=loops([p for _,p in polys(A)]); print(len(B),len(N))
    a=np.array(B).reshape(-1,3); m=(a[:,0]<3); print(a[::2].round(3)[:80].tolist())
