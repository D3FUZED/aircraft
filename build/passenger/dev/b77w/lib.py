import sys,collections; sys.path.insert(0,'/work/w4')
from acn import parse
import numpy as np
def groups(o,uv=False,sel=None): # connected faces; with uv: also cut at texture seams
    par={}
    def f(i):
        while par.setdefault(i,i)!=i: par[i]=par[par[i]]; i=par[i]
        return i
    key=lambda q:tuple(round(x,3) for x in o['V'][q[0]])+((round(q[1],4),round(q[2],4)) if uv else ())
    fs=[s for s in o['S'] if sel is None or sel(s)]
    for fl,mt,s in fs:
        k0=f(key(s[0]))
        for q in s[1:]: par[f(key(q))]=f(k0)
    g=collections.defaultdict(list)
    for s in fs: g[f(key(s[2][0]))].append(s)
    return sorted(g.values(),key=lambda c:-len(c))
def box(o,c):
    P=np.array([o['V'][q[0]] for s in c for q in s[2]]); U=np.array([q[1:] for s in c for q in s[2]])
    P=np.stack([P[:,0],-P[:,2],P[:,1]],1); return P.min(0),P.max(0),U.min(0),U.max(0)
