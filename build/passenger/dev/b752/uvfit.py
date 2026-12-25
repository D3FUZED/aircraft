import sys; sys.path.insert(0,'/work/w4')
import numpy as np
from acn import parse
def load(f):
    t=open(f,encoding='latin-1').read().replace('\nkids 6\n','\nkids 5\n',1) if 'fgdata' in f else None
    if t: open('/work/w4/dev/b752/ai.ac','w',encoding='latin-1').write(t); f='/work/w4/dev/b752/ai.ac'
    return parse(f)[0]
def comps(o):
    V=np.array([(v[0],-v[2],v[1]) for v in o['V']]); par=list(range(len(V))); at={}
    def fnd(i):
        while par[i]!=i: par[i]=par[par[i]]; i=par[i]
        return i
    for i,v in enumerate(V): par[fnd(i)]=fnd(at.setdefault(tuple(np.round(v,3)),i))
    for _,_,s in o['S']:
        for q in s[1:]: par[fnd(q[0])]=fnd(s[0][0])
    G={}
    for s in o['S']: G.setdefault(fnd(s[2][0][0]),[]).append(s[2])
    return V,G
if __name__=='__main__':
    for f,names in (('/work/originals/flightgear/fgdata/AI/Aircraft/757/Models/757-200.ac',None),('/work/originals/fgmembers/757-200/Models/757-200.ac',('Fuselage','VStab','Rudder','Wingroot1','Wing1','HorzStab1','WingletL'))):
        for o in load(f):
            if names and o['name'] not in names: continue
            V,G=comps(o); print('##',o['name'],len(o['S']))
            for k,L in sorted(G.items(),key=lambda t:-len(t[1]))[:25]:
                P=np.array([V[q[0]] for s in L for q in s]); U=np.array([q[1:] for s in L for q in s]); r=[]
                for sd,m in (('R',P[:,1]>.02),('L',P[:,1]<-.02)):
                    if m.sum()<6: continue
                    A=np.c_[P[m][:,[0,2]],np.ones(m.sum())]
                    for j in (0,1): c,res,_,_=np.linalg.lstsq(A,U[m][:,j],rcond=None); r.append((sd,'uv'[j],*c.round(4),'err %.4f'%np.abs(A@c-U[m][:,j]).max()))
                print(len(L),P.min(0).round(2),P.max(0).round(2),'uv',U.min(0).round(3),U.max(0).round(3),*r)
