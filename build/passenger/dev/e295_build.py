# usage: e295_build.py <out.ac>: Embraer E195-E2 put together from two models of the same source: body, doors, tail and gear of the E190 (longer by plain sections before and behind the wing), wing and engines of the E175-E2 (wider and bigger)
import sys,re,numpy as np
H='/work/w4/'; sys.path.insert(0,H)
from acn import parse
A,ma=parse(H+'dev/e190_gear.ac'); B,mb=parse('/work/originals/yv3399/e-jet-family-yv/Models/erj175-e2.ac')
XA,XB,DA,DB=-7.0,4.5,2.75,2.92; dx=lambda x: -DA if x<XA else DB if x>XB else 0.
W2,OF=1.14,.06
def nuv(p,u,v): # place in the new picture: right side, left side and the rest have a third each
    uR,uL=.793-.0246*(p[0]+12.96),.186+.0246*(p[0]+12.96); R=abs(u-uR)<abs(u-uL); d=.0246*dx(p[0])*(-1 if R else 1); return ((u+OF+d)/W2,(2+v)/3 if R else (1+v)/3)
MAIN=('blank190.png','blank.png'); O=[]
def add(name,tex,V,S,cr): O.append((name,tex,[tuple(v) for v in V],S,cr))
WING=re.compile(r'^(wing|flap|spoiler|aileron|pylon|nacelle|reverser|exhaust|fan|winglet|cylinder(\.001)?$)')
def comps(V,S): # loose pieces
    P={}; 
    def f(a):
        while P.setdefault(a,a)!=a: a=P[a]
        return a
    for s in S:
        for q in s[2][1:]: P[f(q[0])]=f(s[2][0][0])
    G={}
    for s in S: G.setdefault(f(s[2][0][0]),[]).append(s)
    return list(G.values())
npan=0
for o in A:
    n=o['name']; V=np.array(o['V'],float); S=o['S']; tex=o['tex'].split('/')[-1]
    if WING.search(n): continue
    if n.startswith('PassengerWindow'): # windows move with their part of the body; new ones fill the added sections
        G=comps(V,S); C=[(np.mean([V[q[0]][0] for s in g for q in s[2]]),g) for g in G]; nV=[];nS=[]; xs=sorted({round(c,1) for c,_ in C}); 
        def put(g,sh):
            global npan
            mp={}
            for s in g:
                r=[]
                for k,u,v in s[2]:
                    if k not in mp: mp[k]=len(nV); nV.append(V[k]+[sh,0,0])
                    r.append((mp[k],u,v))
                nS.append((s[0],s[1],r))
            npan+=1
        for c,g in C: put(g,dx(c))
        for side in (1,-1):
            q=sorted([(c,g) for c,g in C if np.mean([V[t[0]][2] for s in g for t in s[2]])*side>0],key=lambda t:t[0])
            for lim in (XA,XB):
                a=max((t for t in q if t[0]<lim),key=lambda t:t[0],default=None); b=min((t for t in q if t[0]>lim),key=lambda t:t[0],default=None)
                if not a or not b or b[0]-a[0]>1.2: continue
                x0,x1=a[0]+dx(a[0]),b[0]+dx(b[0]); k=int(round((x1-x0)/.79))
                for j in range(1,k): put(a[1],x0+(x1-x0)*j/k-a[0])
        add(n,tex,nV,nS,o['crease']); continue
    if tex in MAIN: S=[(a,m,[(k,)+nuv(V[k],u,v) for k,u,v in r]) for a,m,r in S]; tex='e295.png'
    V[:,0]+=[dx(x) for x in V[:,0]]
    # taller legs of the E2: 22 cm at the nose, 15 cm at the wing
    if n in ('gear.n','tire.n'): V[:,1]-=.12; V[V[:,1]<-1.25 if n=='gear.n' else slice(None),1]-=.22
    if n in ('tire.l','tire.r','gear.l.001','gear.r'): V[:,1]-=.15
    if n in ('gear.l','gear.r.001'): V[V[:,1]<-1.45,1]-=.15; V[V[:,1]>-.6,1]+=.12
    add(n,tex,V,S,o['crease'])
ANG=95
SY=(17.56-1.33)/(14.28-1.33); CX,CY,CZ=-3.465,-.81,4.10; SE=1.28; NX,NY,NZ=-3.70,-.93,1.33+(4.10-1.33)*SY
for o in B:
    n=o['name']; V=np.array(o['V'],float); sg=np.sign(V[:,2].mean()); y=abs(V[:,2]); tex=o['tex'].split('/')[-1]; S=o['S']
    if re.search(r'^(nacelle|engine|fan)[LR]',n): V=np.stack([(V[:,0]-CX)*SE+NX,(V[:,1]-CY)*SE+NY,sg*((y-CZ)*SE+NZ)],1); n=n[:-1]+'.'+n[-1].lower()+'2'
    elif n.startswith('pylon'): V=np.stack([np.interp(V[:,0],[-4.45,.29],[-5.05,.35]),np.interp(V[:,1],[-.65,.47],[-.76,.62]),sg*((y-CZ)*SE+NZ)],1)
    elif re.search(r'^(wing|flap|spoiler|aileron)',n):
        e=np.maximum(0,y-1.33)
        if n.startswith('flapac'): m=y.mean(); e=np.full(len(y),m-1.33); V=np.stack([V[:,0],V[:,1]+e*.108*(SY-1),sg*(1.33+(m-1.33)*SY+(y-m)*1.15)],1)
        else: V=np.stack([V[:,0],V[:,1]+e*.108*(SY-1),sg*np.where(y>1.33,1.33+e*SY,y)],1)
    else: continue
    if tex=='embraerhouse.png': # engine covers: in the source both sides show the same picture, one of them mirrored. The left faces take the left cover of the picture; the duct inside gets no lettering
        V0=np.array(o['V'],float); T=[]
        for a,m,r in S:
            p=V0[[q[0] for q in r]]; k=np.cross(p[1]-p[0],p[2]-p[0]); c=p.mean(0); rad=np.array([0,c[1]-CY,c[2]-sg*CZ]); inner=k@rad<0 and np.linalg.norm(rad)<.9
            if inner and .27<np.mean([q[1] for q in r])<.44: r=[(q[0],.268+.02*(q[1]-.26),.80+.05*(q[2]-.8)) for q in r]
            elif c[2]-sg*CZ>0: r=[(q[0],.96-q[1],q[2]) for q in r]
            T.append((a,m,[(q,u/W2,v/3) for q,u,v in r]))
        S=T; tex='e295.png'
    add('e2.'+n,tex,V,[(a,m+len(ma),r) for a,m,r in S],o['crease'])
DU,DV=.1484,.7734 # a dark spot in wing.png
for sg in (1,-1): # dark wall behind the fan blades, seen from the front and from behind
    for d,xx in ((1,NX+(-4.36-CX)*SE),(-1,NX+(-4.30-CX)*SE)):
        t=np.linspace(0,2*np.pi,21)[:-1]; V=[(xx,NY,sg*NZ)]+[(xx,NY+.87*np.cos(q),sg*NZ+.87*np.sin(q)) for q in t]; F=[(0,1+i,1+(i+1)%20) for i in range(20)]
        n=np.cross(np.subtract(V[1],V[0]),np.subtract(V[2],V[0]))[0]; F=[g if n*-d>0 else g[::-1] for g in F]
        add('e2.fanwall.%d.%d'%(sg,d),'wing.png',V,[(0x10,0,[(i,DU,DV) for i in g]) for g in F],30)
# doors over the main wheel wells: the E2 closes them, the E190 has none. Outline and bend are taken from the edge of the well in the skin
fu=np.array(next(o for o in A if o['name']=='fuselage')['V'],float); ke=lambda v:tuple(np.round(v,3)); skin=set(); 
for o in A:
    if o['name']=='fuselage':
        for q in o['S']: skin|={ke(o['V'][r[0]]) for r in q[2]}
wall={ke(o['V'][r[0]]) for o in A if o['name']=='well.lining' for q in o['S'] for r in q[2]}
for sg,l in ((1,'l'),(-1,'r')):
    rim=np.array([k for k in skin&wall if k[2]*sg>.2 and -.02<k[0]<1.25 and k[1]<-1.0]); X,Y,Z=rim[:,0],rim[:,1],rim[:,2]*sg; M=lambda x,z:np.stack([np.ones_like(x),x,z,x*x,z*z,x*z],1); co=np.linalg.lstsq(M(X,Z),Y,rcond=None)[0]; print('well edge',l,len(rim),'x',X.min(),X.max(),'z',Z.min(),Z.max(),'y',Y.min(),Y.max(),'fit',abs(M(X,Z)@co-Y).max().round(3))
    c=np.array([(X.min()+X.max())/2,(Z.min()+Z.max())/2]); an=np.arctan2(Z-c[1],X-c[0]); o_=np.argsort(an); R_=np.stack([X,Z],1)[o_]; V=[]; n=len(R_)
    for t in (0,.5,1.015):
        for q in (R_ if t else R_[:1]): x,z=c+(q-c)*t; V.append((x,float((M(np.array([x]),np.array([z]))@co)[0])-.006,z*sg))
    F=[(0,1+i,1+(i+1)%n) for i in range(n)]+[g for i in range(n) for g in ((1+i,1+n+i,1+n+(i+1)%n),(1+i,1+n+(i+1)%n,1+(i+1)%n))]; T=[]
    for g in F:
        k=np.cross(np.subtract(V[g[1]],V[g[0]]),np.subtract(V[g[2]],V[g[0]])); g=g if k[1]<0 else g[::-1]
        T.append((0x10,0,[(i,((.186+.0246*(V[i][0]+12.96) if sg>0 else .793-.0246*(V[i][0]+12.96))+OF)/W2,((1 if sg>0 else 2)+(.049 if sg>0 else .453)+.03*(V[i][1]+1.15))/3) for i in g]))
    add('geardoor.m.'+l,'e295.png',V,T,45); HIN=globals().setdefault('HIN',{}); HIN[l]=(Z.min(),float((M(np.array([c[0]]),np.array([Z.min()]))@co)[0]))
print('windows',npan,'objects',len(O))
hdr=lambda f:[l for l in open(f,encoding='latin-1').read().split('\n')[1:] if l.startswith('MATERIAL')]
R=['AC3Db']+hdr(H+'dev/e190_gear.ac')+hdr('/work/originals/yv3399/e-jet-family-yv/Models/erj175-e2.ac')+['OBJECT world','kids %d'%len(O)]
for n,t,V,S,cr in O:
    R+=['OBJECT poly','name "%s"'%n,'crease %s'%cr]+(['texture "%s"'%t] if t else [])+['numvert %d'%len(V)]+['%.5f %.5f %.5f'%tuple(v) for v in V]+['numsurf %d'%len(S)]
    for a,m,r in S: R+=['SURF 0x%x'%a,'mat %d'%m,'refs %d'%len(r)]+['%d %.6f %.6f'%tuple(q) for q in r]
    R.append('kids 0')
open(sys.argv[1],'w',encoding='latin-1').write('\n'.join(R)+'\n')
# animation file: centres move along with their part of the body
s=open('/work/originals/yv3399/e-jet-family-yv/Models/E190-Model.xml',encoding='latin-1').read(); s=re.sub(r'(<x[12]?-m>\s*)(-?[\d.]+)(\s*</x[12]?-m>)',lambda m:m[1]+'%.4f'%(float(m[2])+dx(float(m[2])))+m[3],s); k=s.rindex('</PropertyList>'); s=s[:k]+''.join('''
<animation><type>rotate</type><object-name>geardoor.m.%s</object-name><property>gear/gear[%d]/position-norm</property>
<interpolation><entry><ind>0</ind><dep>0</dep></entry><entry><ind>0.2</ind><dep>%d</dep></entry><entry><ind>0.8</ind><dep>%d</dep></entry><entry><ind>1</ind><dep>0</dep></entry></interpolation>
<axis><x1-m>0</x1-m><y1-m>%.3f</y1-m><z1-m>%.3f</z1-m><x2-m>1.2</x2-m><y2-m>%.3f</y2-m><z2-m>%.3f</z2-m></axis></animation>
'''%(l,1 if l=='l' else 2,ANG*(1 if l=='l' else -1),ANG*(1 if l=='l' else -1),-g*z,y,-g*z,y) for l,g in (('l',1),('r',-1)) for z,y in [HIN[l]])+s[k:]
open(H+'xml/e295.xml','w',encoding='latin-1').write(s)
