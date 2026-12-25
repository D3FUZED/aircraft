# b737_body.py <body .ac> <out .ac in xml/> <op> ...     op: x0,width,del|dup    takes a slice out of the fuselage tube, or repeats one, so that the length and the
# place of the wing are right. The wing (x = 0) stays; what lies outside moves. Texture places are cut exactly, so windows stay whole when the width is a window frame (.508 m).
import sys,os; sys.path.insert(0,os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from acn import parse
import math
src,out,*ops=sys.argv[1:]; ops=[(float(a),float(b),c) for a,b,c in (o.split(',') for o in ops)]; SPLIT=[a for a,b,c in ops if c=='split']; ops=[o for o in ops if o[2]!='split'] # split: only divides the faces there, so that the hidden part under the wing fairing can be left out exactly
O,M=parse('/work/originals/'+src); new=[]
def clip(poly,x,side): # keeps the part with (X-x)*side >= 0
    r=[]
    for i in range(len(poly)):
        a,b=poly[i],poly[(i+1)%len(poly)]; ha,hb=(a[0]-x)*side,(b[0]-x)*side
        if ha>=0: r.append(a)
        if (ha>1e-9 and hb<-1e-9) or (ha<-1e-9 and hb>1e-9): t=ha/(ha-hb); r.append(tuple(p+(q-p)*t for p,q in zip(a,b)))
    c=[]
    for p in r:
        if not c or max(abs(u-v) for u,v in zip(p,c[-1]))>1e-6: c.append(p)
    if len(c)>1 and max(abs(u-v) for u,v in zip(c[0],c[-1]))<1e-6: c.pop()
    return c if len(c)>2 else []
import numpy as np
for o in O: # points close to a cut lie on it
    for x0,w,k in ops: o['V']=[(c,*v[1:]) if (c:=min((x0,x0+w),key=lambda q:abs(q-v[0]))) is not None and abs(c-v[0])<.004 else v for v in o['V']]
CZ=.58; F0=next(o for o in O if o['name']=='fuselage')
def loop(x): # radius of the tube at x by angle (from the top, both sides)
    A=[]
    for fl,mt,s in F0['S']:
        q=[F0['V'][k[0]] for k in s]
        for i in range(len(q)):
            a,b=q[i],q[(i+1)%len(q)]
            if (a[0]-x)*(b[0]-x)<0: t=(x-a[0])/(b[0]-a[0]); y=a[1]+(b[1]-a[1])*t-CZ; z=a[2]+(b[2]-a[2])*t; A.append((math.atan2(z,y),math.hypot(y,z)))
            elif abs(a[0]-x)<1e-9: A.append((math.atan2(a[2],a[1]-CZ),math.hypot(a[1]-CZ,a[2])))
    A=sorted(A); th=np.array([a for a,_ in A]); r=np.array([b for _,b in A]); g=np.linspace(-math.pi,math.pi,181); return g,np.interp(g,th,r,period=2*math.pi)
sh=lambda poly,d:[(p[0]+d,*p[1:]) for p in poly]
BEND=[] # the two ends that meet must fit: the outer part grows or shrinks a little, less and less over 4 m
for x0,w,k in ops:
    g,r0=loop(x0); g,r1=loop(x0+w); f=x0<0; join=(x0+w if k=='del' else x0) if f else (x0 if k=='del' else x0+w)
    q=r1/r0 if (k=='del')==f else r0/r1; print('slice at',x0,k,'ends differ by %.3f m'%np.abs(r0-r1).max()); BEND.append((f,join,g,q))
def bend(p):
    x,y,z=p[:3]
    for f,join,g,q in BEND:
        u=(join-x) if f else (x-join); t=1-u/4
        if u<-1e-6 or t<=0: continue
        m=1+(float(np.interp(math.atan2(z,y-CZ),g,q))-1)*t*t*(3-2*t); y=CZ+(y-CZ)*m; z*=m
    return (x,y,z,*p[3:])
def stitch(F): # both sides of a joint get the same points, so that nothing opens there
    for f,join,g,q in BEND:
        for xj in (join,):
            on=lambda p:abs(p[0]-xj)<2e-5; ang=lambda p:math.atan2(p[2],p[1]-CZ)
            def ring(L):
                C=[]
                for t,y,z in sorted(L):
                    if C and t-C[-1][0]<.0009: continue
                    C.append((t,y,z))
                return C
            inner=lambda p:(sum(v[0] for v in p)/len(p)>xj)==f
            A=ring((ang(p),p[1],p[2]) for a,b,f_ in F if inner(f_) for p in f_ if on(p)); B=ring((ang(p),p[1],p[2]) for a,b,f_ in F if not inner(f_) for p in f_ if on(p)); print('points inside and outside',len(A),len(B))
            if len(A)==len(B): # the same net on both sides: point goes to point
                nb=lambda t:min(range(len(B)),key=lambda i:abs(B[i][0]-t)); F=[(a,b,p if inner(p) else [(xj,*A[nb(ang(v))][1:],*v[3:]) if on(v) else v for v in p]) for a,b,p in F]; continue
            C=ring(A+B)
            near=lambda t:min(range(len(C)),key=lambda i:abs(C[i][0]-t)); G=[]; n=0
            for a,b,p in F:
                if not any(on(v) for v in p): G.append((a,b,p)); continue
                r=[]
                for i in range(len(p)):
                    v,w=p[i],p[(i+1)%len(p)]
                    if on(v): c=C[near(ang(v))]; v=(xj,c[1],c[2],*v[3:])
                    r.append(v)
                    if on(p[i]) and on(w):
                        i0,i1=near(ang(p[i])),near(ang(w)); t0,t1=C[i0][0],C[i1][0]
                        if abs(i1-i0)>1 and abs(t1-t0)<1.5:
                            for k in range(i0+(1 if i1>i0 else -1),i1,1 if i1>i0 else -1): t=(C[k][0]-t0)/(t1-t0); r.append((xj,C[k][1],C[k][2],p[i][3]+(w[3]-p[i][3])*t,p[i][4]+(w[4]-p[i][4])*t)); n+=1
                d=[]
                for v in r:
                    if not d or max(abs(u-v_) for u,v_ in zip(v[:3],d[-1][:3]))>1e-6: d.append(v)
                if len(d)>1 and max(abs(u-v_) for u,v_ in zip(d[0][:3],d[-1][:3]))<1e-6: d.pop()
                if len(d)<3: continue
                k=max(range(len(d)),key=lambda i:abs(d[i][0]-xj)); G.append((a,b,d[k:]+d[:k]))
            F=G; print('joint at %.3f: %d points, %d added'%(xj,len(C),n))
    return F
GLASS=[]
for o in O:
    if not o['V'] or not o['S']: continue
    F=[(fl,mt,[(*o['V'][q[0]],q[1],q[2]) for q in s]) for fl,mt,s in o['S']]; xs=[v[0] for v in o['V']]; tube=max(xs)-min(xs)>15
    if tube and 'windows' in o['name']: GLASS.append((o,F[0][:2])); continue
    if tube:
        for x in SPLIT: F=[(a,b,q) for a,b,p in F for q in (clip(p,x,1),clip(p,x,-1)) if q]
    for x0,w,k in ops:
        x1=x0+w; f=x0<0; d=w if k=='dup' else -w # front: outside = smaller x
        if not tube: c=(max(xs)+min(xs))/2; m=(-d if c<x0+w/2 else 0) if f else (d if c>x0+w/2 else 0); F=[(a,b,sh(p,m)) for a,b,p in F]; xs=[x+m for x in xs]; continue
        G=[]
        for a,b,p in F:
            inn=clip(p,x1,1) if f else clip(p,x0,-1); mid=clip(clip(p,x0,1),x1,-1); outp=clip(p,x0,-1) if f else clip(p,x1,1)
            if inn: G.append((a,b,inn))
            if mid and k=='dup': G+=[(a,b,mid),(a,b,sh(mid,-w if f else w))]
            if outp: G.append((a,b,sh(outp,-d if f else d)))
        F=G
    if tube or not any(q in o['name'] for q in ('windows','apu')): F=[(a,b,[bend(p) for p in f]) for a,b,f in F]
    if o['name']=='fuselage': F=stitch(F)
    ix={}; P=[]; S=[]
    for a,b,p in F:
        r=[]
        for v in p:
            key=tuple(round(q,5) for q in v[:3])
            if key not in ix: ix[key]=len(P); P.append(key)
            r.append((ix[key],v[3],v[4]))
        S.append((a,b,r))
    new.append((o,P,S))
# one small pane behind every window hole, instead of the long glass strips (of which parts were judged invisible and left out)
import collections
cnt=collections.Counter(); r3=lambda p:tuple(round(c,3) for c in p)
for q in [[(*r3(P[k[0]]),o['name']) for k in r] for o,P,S in new if o['name']=='fuselage' or o['name'].startswith('Eexit') for a,b,r in S]:
    for i in range(len(q)):
        e=tuple(sorted((q[i],q[(i+1)%len(q)])))
        if e[0]!=e[1]: cnt[e]+=1
par={}
def fd(p):
    par.setdefault(p,p)
    while par[p]!=p: p=par[p]
    return p
for e,n in cnt.items():
    if n==1 and all(.85<p[1]<1.4 and abs(p[2])>1.2 for p in e): par[fd(e[0])]=fd(e[1])
G=collections.defaultdict(list)
for p in list(par): G[fd(p)].append(p)
for o,(fl,mt) in GLASS:
    sg=np.sign(np.mean([v[2] for v in o['V']])); P=[]; S=[]
    for l in G.values():
        l=np.array([p[:3] for p in l],float)
        if l[0,2]*sg<0 or not .2<np.ptp(l[:,0])<.35 or not .28<np.ptp(l[:,1])<.42: continue
        A=np.c_[l[:,:2],np.ones(len(l))]; k=np.linalg.lstsq(A,l[:,2],rcond=None)[0]; (x0,y0,_),(x1,y1,_)=l.min(0)-.03,l.max(0)+.03
        q=[(x,y,float(k@[x,y,1])-sg*.012) for x,y in ((x0,y0),(x1,y0),(x1,y1),(x0,y1))]; q=q if sg>0 else q[::-1]
        S.append((fl,mt,[(len(P)+i,0,0) for i in range(4)])); P+=q
    print(o['name'],'panes',len(S)); new.append((o,P,S))
L=['AC3Db']+['MATERIAL "m%d" rgb %.4f %.4f %.4f  amb 1 1 1  emis 0 0 0  spec 0 0 0  shi 0  trans %.3f'%(i,*m[0],m[1]) for i,m in enumerate(M)]+['OBJECT world','kids %d'%len(new)]
for o,P,S in new:
    L+=['OBJECT poly','name "%s"'%o['name']]+(['texture "%s"'%o['tex'].split('/')[-1]] if o['tex'] else [])+['crease %g'%o['crease'],'numvert %d'%len(P)]+['%.5f %.5f %.5f'%p for p in P]+['numsurf %d'%len(S)]
    for a,b,r in S: L+=['SURF 0x%x'%a,'mat %d'%b,'refs %d'%len(r)]+['%d %.6f %.6f'%q for q in r]
    L.append('kids 0')
open(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/xml/'+out,'w').write('\n'.join(L)+'\n')
for o,P,S in new: print(o['name'],'x %.2f..%.2f'%(min(p[0] for p in P),max(p[0] for p in P)),len(S))
