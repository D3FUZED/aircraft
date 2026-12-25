# usage: ejet_fill.py <source.ac> <out.ac>: closes the cabin window holes in the skin of the E-jet models (object fuselage.001), so that the windows can be painted on it
import sys,re,numpy as np
src,out=sys.argv[1:3]; L=open(src,encoding='latin-1').read().split('\n')
i=next(k for k,l in enumerate(L) if l.strip()=='name "fuselage.001"')
loc=np.zeros(3)
while not L[i].startswith('numvert'):
    if L[i].startswith('loc'): loc=np.array([float(x) for x in L[i].split()[1:4]])
    i+=1
nv=int(L[i].split()[1]); V=np.array([[float(x) for x in l.split()[:3]] for l in L[i+1:i+1+nv]]); i+=1+nv
while not L[i].startswith('numsurf'): i+=1
ns_line=i; ns=int(L[i].split()[1]); i+=1; F=[]
for _ in range(ns):
    fl=L[i]; i+=1; mat=None
    if L[i].startswith('mat'): mat=L[i]; i+=1
    n=int(L[i].split()[1]); F.append((fl,mat,[(int(a),float(b),float(c)) for a,b,c in (l.split() for l in L[i+1:i+1+n])])); i+=1+n
end=i; key=lambda v:tuple(np.round(V[v],3)); from collections import Counter; E={}
for fl,mat,s in F:
    for a in range(len(s)):
        p,q=s[a],s[(a+1)%len(s)]; E.setdefault((key(p[0]),key(q[0])),[]).append((p,q,fl,mat))
B={e:v[0] for e,v in E.items() if (e[1],e[0]) not in E and e[0]!=e[1]}
nx={}
for (a,b),v in B.items(): nx.setdefault(b,[]).append((a,v)) # walk against the edge direction, that is the direction of the filling face
used=set(); new=[]; odd=0; stat=[]
for (a,b) in list(B):
    if (a,b) in used: continue
    loop=[]; cur=b; path=[]; e=(a,b)
    while e and e not in used:
        used.add(e); path.append(e); p,q,fl,mat=B[e]; loop.append((q,fl,mat)); c=[x for x,_ in nx.get(e[0],[]) if (x,e[0]) not in used]; e=(c[0],e[0]) if c else None
    P=np.array([V[q[0]] for q,_,_ in loop]); lo,hi=P.min(0),P.max(0); sz=hi-lo; closed=path[-1][0]==b
    if closed and .2<sz[0]<.5 and .25<sz[1]<.6 and abs(P[:,2]).min()>1 and len(loop)>3:
        # order so that the longest diagonal fan starts at a corner; the loops are convex
        new.append((loop[0][1],loop[0][2],[q for q,_,_ in loop])); stat.append((round(float((lo[0]+hi[0])/2),2),round(float(lo[1]),2),round(float(hi[1]),2),len(loop),1 if P[0,2]>0 else -1))
    else: odd+=1
print('holes closed',len(new),'other open edges',odd); 
for s in sorted(stat): print(s,end=' ')
def strips(s): # triangles between the front and the rear edge, from top to bottom, so that they follow the bend of the skin
    Y=[V[q[0]][1] for q in s]; n=len(s); t=int(np.argmax(Y)); b=int(np.argmin(Y)); A=[s[(t+k)%n] for k in range((b-t)%n+1)]; B=[s[(t-k)%n] for k in range((t-b)%n+1)]; i=j=0; R=[]
    h=lambda q:V[q[0]][1]
    while i<len(A)-1 or j<len(B)-1:
        if j==len(B)-1 or (i<len(A)-1 and h(A[i+1])>=h(B[j+1])): R.append([A[i],A[i+1],B[j]]); i+=1
        else: R.append([A[i],B[j+1],B[j]]); j+=1
    return [r for r in R if len({key(q[0]) for q in r})==3]
# the skin faces that touch a window are taken out as a whole and laid again as plain strips between the frames (thousands of slivers less, clean normals)
wk={key(q[0]) for _,_,l in new for q in l}; S=[k for k,(fl,mat,s) in enumerate(F) if any(key(q[0]) in wk for q in s)]; print('faces laid again',len(S))
T=[]; cnt=0; VN=[]
def addv(p): VN.append(p); return nv+len(VN)-1
for sd in (1,-1):
    fs=[F[k] for k in S if V[F[k][2][0][0]][2]*sd>0]; e={}; at={}
    for fl,mat,s in fs:
        for a in range(len(s)):
            p,q=s[a],s[(a+1)%len(s)]; e[(key(p[0]),key(q[0]))]=(p,q); at[key(p[0])]=p
    rim={k for (a,b) in e if (b,a) not in e and not (a in wk and b in wk) for k in (a,b) if k not in wk}
    mid=sorted({k for (a,b) in e if (b,a) in e and abs(a[1]-b[1])<.08 and abs(a[0]-b[0])>.02 for k in (a,b)}) # the line through the windows
    xs=[]
    for k in sorted(rim):
        if not xs or k[0]-xs[-1][-1][0]>.06: xs.append([k])
        else: xs[-1].append(k)
    ch=[]
    for c in xs:
        c=sorted(c,key=lambda k:-k[1]); lst=[at[k] for k in c]; x=float(np.mean([k[0] for k in c]))
        near=min(mid,key=lambda k:abs(k[0]-x)); print('side',sd,'x %.2f'%x,'heights',[k[1] for k in c],end=' ')
        if not any(k in mid for k in c):
            l=max((k for k in mid if k[0]<=x),key=lambda k:k[0]); r=min((k for k in mid if k[0]>x),key=lambda k:k[0]); t=(x-l[0])/(r[0]-l[0]); m=V[at[l][0]]*(1-t)+V[at[r][0]]*t; u=[at[l][j]*(1-t)+at[r][j]*t for j in (1,2)]
            q=(addv(m),*u); lst.append(q); print('new middle point %.2f'%m[1],end='')
        print(); PV=lambda q:V[q[0]] if q[0]<nv else VN[q[0]-nv]; lst.sort(key=lambda q:-PV(q)[1]); ch.append(lst)
    fl,mat=fs[0][0],fs[0][1]
    for A,B in zip(ch,ch[1:]):
        i=j=0
        while i<len(A)-1 or j<len(B)-1:
            if j==len(B)-1 or (i<len(A)-1 and PV(A[i+1])[1]>=PV(B[j+1])[1]): r=[A[i],A[i+1],B[j]]; i+=1
            else: r=[A[i],B[j+1],B[j]]; j+=1
            n=np.cross(PV(r[1])-PV(r[0]),PV(r[2])-PV(r[0]))
            if n[2]*sd<0: r=r[::-1]
            T+=[fl]+([mat] if mat else [])+['refs 3']+['%d %.6f %.6f'%q for q in r]; cnt+=1
keepF=[f for k,f in enumerate(F) if k not in set(S)]; O=[]
for fl,mat,s in keepF: O+=[fl]+([mat] if mat else [])+['refs %d'%len(s)]+['%d %.6f %.6f'%q for q in s]
L[ns_line:end]=['numsurf %d'%(len(keepF)+cnt)]+O+T
vl=next(k for k in range(ns_line,0,-1) if L[k].startswith('numvert')); L[vl]='numvert %d'%(nv+len(VN)); L[vl+1+nv:vl+1+nv]=['%.6f %.6f %.6f'%tuple(p) for p in VN]
open(out,'w',encoding='latin-1').write('\n'.join(L)); print('new triangles',cnt)
