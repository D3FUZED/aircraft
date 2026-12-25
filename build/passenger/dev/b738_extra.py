# b738_extra.py <body .ac> <wing folder> <name>: writes xml/<name>_inside.ac: the inside of the passenger doors (lining, slide pack, small window)
# and xml/<name>_bay.ac: gear doors and wheel bay rings of the wings again, in the grey of the wing and dark instead of white
import sys,os; sys.path.insert(0,os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from acn import parse
import numpy as np
src,wing,name=sys.argv[1:4]; R='/work/originals/'; X=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/xml/'
COL=[(206,203,195),(176,178,178),(52,58,66),(120,122,124),(150,157,164),(74,77,80)] # lining, slide pack, window, edge, wing grey, wheel bay
def write(fn,objs): # objs: name, points (FlightGear metres), faces [(material, [ids])]
    L=['AC3Db']+['MATERIAL "m%d" rgb %.4f %.4f %.4f  amb 1 1 1  emis 0 0 0  spec 0 0 0  shi 0  trans 0'%(i,*[v/255 for v in c]) for i,c in enumerate(COL)]+['OBJECT world','kids %d'%len(objs)]
    for n,P,F in objs:
        L+=['OBJECT poly','name "%s"'%n,'numvert %d'%len(P)]+['%.5f %.5f %.5f'%(p[0],p[2],-p[1]) for p in P]+['numsurf %d'%len(F)]
        for m,ids in F: L+=['SURF 0x10','mat %d'%m,'refs %d'%len(ids)]+['%d 0 0'%i for i in ids]
        L+=['kids 0']
    open(X+fn,'w').write('\n'.join(L)+'\n')
O,_=parse(X+src[4:] if src.startswith('xml/') else R+src); out=[]
for nm in ('doorLF','doorRF','doorLR','doorRR'):
    o=[o for o in O if o['name']==nm][0]; V=np.array([(v[0],-v[2],v[1]) for v in o['V']]); s=1 if V[:,1].mean()>0 else -1; T=[]
    for f,mt,q in o['S']:
        u=np.array([c[1] for c in q])
        for k in range(1,len(q)-1):
            t=V[[q[0][0],q[k][0],q[k+1][0]]]; n=np.cross(t[1]-t[0],t[2]-t[0]); a=np.linalg.norm(n)
            if a>1e-6 and abs(n[1]/a)>.5: T.append(t)
    T=np.array(T); x0,x1,z0,z1=V[:,0].min(),V[:,0].max(),V[:,2].min(),V[:,2].max()
    def skin(x,z): # y of the skin (the innermost sheet: the handle stands outside)
        best=[]
        for t in T:
            a,b,c=t[:,[0,2]]; d=(b[1]-c[1])*(a[0]-c[0])+(c[0]-b[0])*(a[1]-c[1])
            if abs(d)<1e-10: continue
            u=((b[1]-c[1])*(x-c[0])+(c[0]-b[0])*(z-c[1]))/d; v=((c[1]-a[1])*(x-c[0])+(a[0]-c[0])*(z-c[1]))/d; w=1-u-v
            if min(u,v,w)>-.02: best.append(abs(u*t[0,1]+v*t[1,1]+w*t[2,1]))
        if best: return s*min(best)
        q=[r for r in (skin0(x-.16,z),skin0(x+.16,z),skin0(x,z-.16),skin0(x,z+.16)) if r is not None]; return sum(q)/len(q)
    def skin0(x,z):
        for t in T:
            a,b,c=t[:,[0,2]]; d=(b[1]-c[1])*(a[0]-c[0])+(c[0]-b[0])*(a[1]-c[1])
            if abs(d)<1e-10: continue
            u=((b[1]-c[1])*(x-c[0])+(c[0]-b[0])*(z-c[1]))/d; v=((c[1]-a[1])*(x-c[0])+(a[0]-c[0])*(z-c[1]))/d; w=1-u-v
            if min(u,v,w)>-.001: return u*t[0,1]+v*t[1,1]+w*t[2,1]
    def solid(x,z):
        for t in T:
            a,b,c=t[:,[0,2]]; d=(b[1]-c[1])*(a[0]-c[0])+(c[0]-b[0])*(a[1]-c[1])
            if abs(d)<1e-10: continue
            u=((b[1]-c[1])*(x-c[0])+(c[0]-b[0])*(z-c[1]))/d; v=((c[1]-a[1])*(x-c[0])+(a[0]-c[0])*(z-c[1]))/d
            if min(u,v,1-u-v)*abs(d)**.5>-.006: return True
        return False
    hole=np.array([(x,z) for x in np.arange(x0+.2,x1-.2,.01) for z in np.arange(z0+(1.1 if nm[-1]=='F' else .9),z1-.25,.01) if not solid(x,z)]); hx,hz=(hole.min(0)+hole.max(0))/2 if len(hole) else ((x0+x1)/2,z1-.45); print(nm,'spy hole',np.round([hx-x0,hz-z0],2),np.ptp(hole,0).round(2) if len(hole) else 0)
    P=[];F=[]
    def pt(x,z,d):
        y=skin(min(max(x,x0+.02),x1-.02),min(max(z,z0+.03),z1-.03)); P.append((x,y-s*d,z)); return len(P)-1
    def face(m,ids): # turned so that it faces the cabin
        p=np.array([P[i] for i in ids]); n=np.cross(p[1]-p[0],p[2]-p[0]); F.append((m,ids if n[1]*-s>=0 else ids[::-1]))
    def panel(xa,xb,za,zb,d0,d1,m,c,rows,edge): # a sheet that follows the skin at depth d1, with sides going back to depth d0
        zs=np.concatenate([[za,za+c*.35,za+c],np.linspace(za+c,zb-c,rows+1)[1:-1],[zb-c,zb-c*.35,zb]]); ins=lambda z:max(0,c-min(z-za,zb-z)); w=lambda z:(lambda e:c-(max(0,c*c-e*e))**.5)(ins(z)) if ins(z)>0 else 0
        g=[(pt(xa+w(z),z,d1),pt(xb-w(z),z,d1)) for z in zs]; b=[(pt(xa+w(z)-.0,z,d0),pt(xb-w(z),z,d0)) for z in zs]
        for i in range(len(zs)-1): face(m,[g[i][0],g[i][1],g[i+1][1],g[i+1][0]])
        cen=np.mean([P[i] for r in g+b for i in r],0)
        def sidef(ids):
            p=np.array([P[i] for i in ids]); n=np.cross(p[1]-p[0],p[2]-p[0]); F.append((edge,ids if n@(p.mean(0)-cen)>=0 else ids[::-1]))
        for i in range(len(zs)-1): sidef([g[i][0],g[i+1][0],b[i+1][0],b[i][0]]); sidef([g[i][1],g[i+1][1],b[i+1][1],b[i][1]])
        sidef([g[0][0],g[0][1],b[0][1],b[0][0]]); sidef([g[-1][0],g[-1][1],b[-1][1],b[-1][0]])
    e=.012; panel(x0+e,x1-e,z0+e,z1-e,.004,.075,0,.12,6,3)
    m=(x0+x1)/2; panel(m-.40,m+.40,z0+.10,z0+.62,.07,.20,1,.05,2,1)   # slide pack
    panel(hx-.09,hx+.09,hz-.09,hz+.09,.07,.095,2,.05,1,2)               # small window
    k=len(F); q=[pt(hx+a*.1,hz+b*.1,.045) for a,b in ((-1,-1),(1,-1),(1,1),(-1,1))]; face(2,q); F[k]=(2,F[k][1][::-1])          # dark behind the hole in the door, seen from outside
    panel(m-.20,m+.20,z0+.80,z0+.85,.07,.11,3,.01,1,3)                # handle
    out.append(('inside'+nm[4:],P,F))
write(name+'_inside.ac',out); print(name+'_inside.ac',[(n,len(P),len(F)) for n,P,F in out])
bay=[]
for f in ('LWing.ac','RWing.ac'):
    for o in parse(R+wing+f)[0]:
        m={'lhww':5,'rhww':5,'lhgdmid':4,'rhgdmid':4,'lhmgdouter':4,'lhmgdouter.001':4,'rhgdouter':4}.get(o['name'])
        if m is None: continue
        P=[(v[0],-v[2],v[1]) for v in o['V']]; F=[]
        for fl,mt,q in o['S']:
            F.append((m,[c[0] for c in q]))
            if fl&0x20 or m==4: F.append((m,[c[0] for c in q][::-1]))
        bay.append((o['name'],P,F))
if len(sys.argv)>4: sys.exit()
write(name+'_bay.ac',bay); print(name+'_bay.ac',[(n,len(F)) for n,P,F in bay])
