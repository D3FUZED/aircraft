# open edges (used by one face only) of the fuselage between two stations: b739_open.py file x0 x1
import sys,os; sys.path.insert(0,os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from acn import parse
import collections
O,_=parse(sys.argv[1] if sys.argv[1][0]=='/' else '/work/originals/'+sys.argv[1]); o=[o for o in O if o['name']=='fuselage'][0]; a,b=map(float,sys.argv[2:4]); C=collections.Counter(); K=lambda p:tuple(round(c,3) for c in p)
for fl,mt,s in o['S']:
    q=[K(o['V'][k[0]]) for k in s]
    for i in range(len(q)):
        e=tuple(sorted((q[i],q[(i+1)%len(q)])))
        if e[0]!=e[1]: C[e]+=1
E=[e for e,n in C.items() if n==1 and all(p[1]<.75 or p[1]>1.4 for p in e) and all(a<=p[0]<=b for p in e)]; print(len(E),'open edges'); [print(e) for e in sorted(E)[:40]]
