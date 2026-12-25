import sys; sys.path.insert(0,'/work/w4/dev/b752')
import bpy,bmesh; import numpy as np
from uvfit import load
O={o['name']:o for o in load('/work/originals/fgmembers/757-200/Models/757-200.ac')}; o=O['Fuselage']
bm=bmesh.new(); bv=[bm.verts.new((v[0],-v[2],v[1])) for v in o['V']]
for _,_,s in o['S']:
    ix=[q[0] for q in s]
    if len(set(ix))==len(ix)>2:
        try: bm.faces.new([bv[i] for i in ix])
        except ValueError: pass
bmesh.ops.remove_doubles(bm,verts=bm.verts[:],dist=.003)
E=[e for e in bm.edges if e.is_boundary]; print(len(E)); left=set(E); R=[]
while left:
    st=[left.pop()]; L=[st[0]]
    while st:
        e=st.pop()
        for v in e.verts:
            for f in v.link_edges:
                if f in left: left.remove(f); st.append(f); L.append(f)
    P=np.array([v.co[:] for e in L for v in e.verts]); R.append((len(L),*P.min(0).round(2),*P.max(0).round(2)))
import collections
print(collections.Counter((r[0],round(r[4]-r[1],1),round(r[6]-r[3],1)) for r in R))
for r in R:
    if r[4]-r[1]>.45 or r[6]-r[3]>.6 or r[0] not in (8,16,12): print(r)
