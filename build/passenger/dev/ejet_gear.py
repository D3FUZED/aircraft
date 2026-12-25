# usage: ejet_gear.py <in.ac> <out.ac> <dark u> <dark v>: wheel wells of the E-jet models get a dark lining (in the source they carry pieces of the airline's paint), the rear nose gear doors get the belly paint next to them (black in the source)
import sys,re,numpy as np
src,out=sys.argv[1:3]; DU,DV=map(float,sys.argv[3:5]); L=open(src,encoding='latin-1').read().split('\n')
def find(name):
    i=next(k for k,l in enumerate(L) if l.strip()=='name "%s"'%name); a=i
    while not L[a].startswith('OBJECT'): a-=1
    t=None
    while not L[i].startswith('numvert'):
        if L[i].startswith('texture'): t=i
        i+=1
    vl=i; n=int(L[i].split()[1]); V=np.array([[float(x) for x in l.split()[:3]] for l in L[i+1:i+1+n]]); i+=1+n
    while not L[i].startswith('numsurf'): i+=1
    sl=i; ns=int(L[i].split()[1]); i+=1; F=[]
    for _ in range(ns):
        b=i; i+=1
        if L[i].startswith('mat'): i+=1
        k=int(L[i].split()[1]); F.append((b,i+1,i+1+k)); i+=1+k
    while not L[i].startswith('kids'): i+=1
    return dict(a=a,t=t,vl=vl,V=V,sl=sl,F=F,e=i)
ids=lambda f:[int(l.split()[0]) for l in L[f[1]:f[2]]]
def uv(f,fn,V):
    for j in range(f[1],f[2]): k=int(L[j].split()[0]); L[j]='%d %.6f %.6f'%((k,)+tuple(fn(V[k])))
W=next(l for l in L if l.startswith('texture') and 'wing.png' in l)
for n in ('box','box.001','box.002'):
    o=find(n); L[o['t']]=W
    for f in o['F']: uv(f,lambda p:(DU,DV),o['V'])
side=lambda p,s:(.186+.0246*(p[0]+12.96) if s>0 else .793-.0246*(p[0]+12.96), (.049 if s>0 else .453)+.0535*(p[1]+.93))
for n,s in (('geardoor.b.l',1),('geardoor.b.r',-1)):
    o=find(n)
    for f in o['F']: uv(f,lambda p:side(p,s),o['V'])
LIFT=float(sys.argv[5]) if len(sys.argv)>5 else 0 # the source aircraft hangs on unloaded legs: nose leg and nose wheels go up into the hull (the main wheels do this by their compression value in cfg)
for n in ('gear.n','tire.n'):
    o=find(n)
    for k in range(len(o['V'])): x,y,z=o['V'][k]; L[o['vl']+1+k]='%.5f %.5f %.5f'%(x,y+LIFT,z)
# main wells: wall faces go to an object of their own, plus a dark sheet just under the hull that crosses the well
b=find('fuselage.001'); X=.62; cut={1:[],-1:[]}
for f in b['F']:
    P=b['V'][ids(f)]; h=[]
    for p,q in zip(P,np.roll(P,-1,0)):
        if (p[0]-X)*(q[0]-X)<0: h.append(p+(q-p)*(X-p[0])/(q[0]-p[0]))
    for p in h:
        if p[1]<-.2: cut[1 if p[2]>0 else -1].append((round(abs(p[2]),3),round(p[1],3)))
n0=lambda f:o['V'][ids(f)][:,1].max()<-1.28
o=find('fuselage'); wall=[]; C=np.array([.62,-.95,.85])
for f in o['F']:
    P=o['V'][ids(f)]*[1,1,1]; c=P.mean(0); s=np.sign(c[2]); P=P*[1,1,s]; c=P.mean(0)
    if n0(f) or P[:,0].min()<0 or P[:,0].max()>1.25 or P[:,1].max()>-.3 or P[:,2].min()<.2 or P[:,2].max()>1.62 or len(P)<3: continue
    q=o['V'][ids(f)]*[1,1,s]; n=np.cross(q[1]-q[0],q[2]-q[0])*s; n/=max(1e-9,np.linalg.norm(n))
    if n@(C-c)>.05 and abs(n@(C-c))>0: wall.append(f)
print('well walls',len(wall)); NF=[]; mv=0
for f in o['F']: # the narrow belly strip between the wells takes its paint from 1.6 m further back, next to painted skin (alone it is one pixel high and the picture maker would fill it with a mean colour)
    P=o['V'][ids(f)]; c=P.mean(0)
    if abs(P[:,2]).max()<.5 and c[1]<-1.2 and -.35<c[0]<1.35:
        mv+=1
        for j in range(f[1],f[2]): k,u,v=L[j].split()[:3]; u=float(u); v=float(v); L[j]='%s %.6f %.6f'%(k,u+(-.0394 if v>.3 else .0394),v)
    elif abs(P[:,2]).max()<.5 and c[1]<-1.2 and c[0]<-.35 and P[:,0].max()>-.35:
        mv+=1
        for j in range(f[1],f[2]): k,u,v=L[j].split()[:3]; u=float(u); v=float(v); d=max(0,o['V'][int(k)][0]+.35)*.0246; L[j]='%s %.6f %.6f'%(k,u+(d if v>.3 else -d),v)
print('belly strip faces',mv)
for f in wall:
    NF+=L[f[0]:f[1]]+['%d %.6f %.6f'%(int(l.split()[0]),DU,DV) for l in L[f[1]:f[2]]]
nv=len(o['V']); EV=[]; cnt=len(wall)
for s in (1,-1):
    z=np.array(sorted(set(cut[s]))); print('hull section',s,z.tolist()); zz=np.unique(np.concatenate([[.2,1.45],[q for q in z[:,0] if .2<q<1.45]])); yy=np.interp(zz,z[:,0],z[:,1])-.012
    base=nv+len(EV); EV+=[(x,y,q*s) for q,y in zip(zz,yy) for x in (.03,1.22)]
    for k in range(len(zz)-1):
        r=[base+2*k,base+2*k+1,base+2*k+3,base+2*k+2]; p=[np.array(EV[i-nv]) for i in r[:3]]
        if np.cross(p[1]-p[0],p[2]-p[0])[1]>0: r=r[::-1]
        NF+=[L[wall[0][0]]]+L[wall[0][0]+1:wall[0][1]-1]+['refs 4']+['%d %.6f %.6f'%(i,DU,DV) for i in r]; cnt+=1
head=[('name "well.lining"' if l.startswith('name') else W if l.startswith('texture') else l) for l in L[o['a']:o['vl']]]
new=head+['numvert %d'%(nv+len(EV))]+L[o['vl']+1:o['vl']+1+nv]+['%.5f %.5f %.5f'%p for p in EV]+L[o['vl']+1+nv:o['sl']]+['numsurf %d'%cnt]+NF+['kids 0']
drop={j for f in wall for j in range(f[0],f[2])}; L[o['sl']]='numsurf %d'%(len(o['F'])-len(wall)); assert L[o['e']].strip()=='kids 0',L[o['e']]
R=[l for j,l in enumerate(L[:o['e']+1]) if j not in drop]+new+L[o['e']+1:]
w=next(k for k,l in enumerate(R) if l.startswith('OBJECT world')); 
while not R[w].startswith('kids'): w+=1
R[w]='kids %d'%(int(R[w].split()[1])+1); open(out,'w',encoding='latin-1').write('\n'.join(R))
