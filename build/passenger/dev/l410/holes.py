# holes.py <file.ac> <object>: closed loops of open edges
import sys,numpy as np; sys.path.insert(0,'/work/w4')
from acn import parse
from collections import defaultdict
O,_=parse(sys.argv[1])
for o in O:
    if o['name']!=sys.argv[2]: continue
    V=np.array(o['V'],float); key=lambda i:tuple(np.round(V[i],3)); E=defaultdict(int)
    print(o['tex'],o['crease'],len(o['S']),'flags',sorted({s[0] for s in o['S']}),'corners',sorted({len(s[2]) for s in o['S']}))
    for a,m,r in o['S']:
        q=[key(x[0]) for x in r]
        for i in range(len(q)):
            if q[i]!=q[(i+1)%len(q)]: E[(q[i],q[(i+1)%len(q)])]+=1
    B=[e for e in E if (e[1],e[0]) not in E]; nx=defaultdict(list)
    for a,b in B: nx[a].append(b)
    seen=set(); L=[]
    for a,b in B:
        if (a,b) in seen: continue
        l=[a]; c=b; seen.add((a,b))
        while c!=a:
            l.append(c); n=[x for x in nx[c] if (c,x) not in seen]
            if not n: break
            seen.add((c,n[0])); c=n[0]
        L.append((l,c==a))
    for l,cl in sorted(L,key=lambda q:-len(q[0])): P=np.array(l); print(len(l),'closed' if cl else 'OPEN',P.min(0).round(2),P.max(0).round(2))
