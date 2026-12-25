import numpy as np,sys
from collections import Counter, defaultdict
def loops(T,dec=3):
    ed=Counter()
    for t in np.round(T,dec):
        v=[tuple(x) for x in t]
        for a,b in((0,1),(1,2),(2,0)): ed[tuple(sorted((v[a],v[b])))]+=1
    op=[e for e,n in ed.items() if n==1 and e[0]!=e[1]]; adj=defaultdict(list)
    for a,b in op: adj[a].append(b); adj[b].append(a)
    seen=set(); out=[]
    for s in adj:
        if s in seen: continue
        st=[s]; comp=[]
        while st:
            x=st.pop()
            if x in seen: continue
            seen.add(x); comp.append(x); st+=adj[x]
        out.append(np.array(comp))
    return out
if __name__=='__main__':
    D=dict(np.load(f'full/{sys.argv[1]}/tri.npz')); 
    for c in loops(D['P'][np.isin(D['O'],sys.argv[2:])]):
        if len(c)>2: print(len(c),c.min(0),c.max(0))
