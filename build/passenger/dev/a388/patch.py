# patch.py <full.py> <out>: my copy of full.py with three small changes
import sys,os
s=open(sys.argv[1]).read(); W=os.path.abspath(os.path.dirname(sys.argv[1]) or '.')
def rep(a,b):
    global s
    assert s.count(a)==1,('patch does not fit',a[:60],s.count(a)); s=s.replace(a,b)
rep("HERE=os.path.dirname(os.path.abspath(__file__))","HERE=%r"%W)
# 1 the fuselage may be wider than 5.9 m
rep("(cx<2.95)","(cx<C.get('halfwidth',2.95))")
# 2 the back wall of a door room must lie further in than the innermost point of the opening (doors that reach round the belly)
rep("xb=side*(max(abs(lo[0]),abs(hi_[0]))-depth); ","xb=side*min(max(abs(lo[0]),abs(hi_[0]))-depth,max(.04,min(abs(lo[0]),abs(hi_[0]))-.55)); ")
# 3 close the ring of hole edges where one edge is missing (skin edge that runs on past the door)
rep("    if not E: print('no hole found for',d); ","""    dg={}
    for e in E:
        for p in e: dg[p]=dg.get(p,0)+1
    odd=[p for p in dg if dg[p]%2]; add=[]
    while len(odd)>1:
        i,j=min(((i,j) for i in range(len(odd)) for j in range(i)),key=lambda q:(lambda v:np.linalg.norm(v)+10*min(abs(v[1]),abs(v[2])))(np.subtract(odd[q[0]],odd[q[1]]))); add.append((odd[i],odd[j])); odd=[p for k,p in enumerate(odd) if k not in(i,j)]
    add=[e for e in add if np.linalg.norm(np.subtract(*e))>.002 and min(abs(e[0][1]-e[1][1]),abs(e[0][2]-e[1][2]))<.12]; E+=add
    if add: print('ring closed',d,[(np.round(a,2).tolist(),np.round(b,2).tolist()) for a,b in add])
    if not E: print('no hole found for',d); """)
open(sys.argv[2],'w').write(s)
