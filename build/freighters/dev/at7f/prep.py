# ATR 72 freighter: own copy of the body with the real width.  dogsaysmoo/atr-72-500 (GPL v2, 3d model by Ryan Miller) has a body of 2.70 m, wheel track 3.84 m, engines 7.72 m apart, tailplane 6.86 m;
# the real ATR 72 has 2.865 m, 4.10 m, 8.10 m and 7.31 m. Only the sideways coordinate changes; span, length and heights stay. Writes xml/at7f.ac and xml/at7f.xml (movements with the same change).
import re,sys
W4='/work/w4/'; S='/work/originals/dogsaysmoo/atr-72-500/Models/ATR-72-500'
NOSE=.108; F=1.061; K=[(0,0),(1.17,1.241),(2.82,2.96),(3.48,3.67),(4.24,4.43),(13.6,13.6)]
def wing(y):
    s=1 if y>=0 else -1; y=abs(y)
    for (a,b),(c,d) in zip(K,K[1:]):
        if y<=c: return s*(b+(d-b)*(y-a)/(c-a))
    return s*y
def f(n):
    if re.match(r'Gear[LR](Strut|Bearing|Tires)',n): q=.12 if n[4]=='R' else -.12; return lambda y:y+q
    if re.match(r'GearN(Strut|Bearing|Tires)',n): return lambda y:y
    if re.match(r'Hstabs|Elevator',n): return lambda y:y*1.066
    if re.match(r'Wings|Aileron|Flap|Fairing[LRP]',n): return wing
    return lambda y:y*F
L=open(S+'.ac',encoding='latin-1').read().split('\n'); i=0; name=''; cnt={}
while i<len(L):
    if L[i].startswith('OBJECT'): name=''
    elif L[i].startswith('name '): name=L[i].split(None,1)[1].strip().strip('"')
    elif L[i].startswith('numvert '):
        n=int(L[i].split()[1]); g=f(name); cnt[name]=n
        for k in range(i+1,i+1+n):
            q=L[k].split(); q[2]='%.5f'%g(float(q[2])); L[k]=' '.join(q)   # .ac: x back, y up, z left; every map is odd, except the legs
        if re.match(r'Gear[LR](Strut|Bearing|Tires)',name): # z points left: the left leg goes to +z
            for k in range(i+1,i+1+n):
                q=L[k].split(); q[2]='%.5f'%(float(q[2])+(.24 if name[4]=='L' else -.24)); L[k]=' '.join(q)
        if re.match(r'GearN(Strut|Bearing|Tires)',name): # the nose wheel hung 0.11 m above the ground: longer leg
            for k in range(i+1,i+1+n):
                q=L[k].split()
                if name!='GearNStrutHi' or float(q[1])<-3.2: q[1]='%.5f'%(float(q[1])-NOSE); L[k]=' '.join(q)
        i+=n
    i+=1
open(W4+'xml/at7f.ac','w',encoding='latin-1').write('\n'.join(L)); print('points',sum(cnt.values()),'objects',len(cnt))
t=open(S+'.xml',encoding='latin-1').read(); R=[]
for b in re.findall(r'<animation>.*?</animation>',t,re.S):
    if not re.search(r'<type>(rotate|translate)</type>',b) or not re.search(r'gear/gear\[\d\]/(position|compression|steering)|door-positions/pax-right',b): continue
    o=re.search(r'<object-name>(.*?)</object-name>',b)[1]; g=f(o); s=(lambda m:m[1]+'%.4f'%g(float(m[2]))+m[3])
    if re.search(r'GearN',o) and 'Door' not in o: s=lambda m:m[0]
    if re.search(r'<y-m>0</y-m>',b): s=lambda m:m[0] # axis across the body: the place along it does not matter
    R.append(' '+re.sub(r'(<y[12]?-m>)([-\d.]+)(</y[12]?-m>)',s,b))
own=re.search(r' <animation>.*</animation>',open(W4+'xml/at76.xml').read(),re.S)[0]
open(W4+'xml/at7f.xml','w').write('<?xml version="1.0"?>\n<!-- made by dev/at7f/prep.py from dogsaysmoo/atr-72-500 (GPL v2): gear and right door movements for the wider body; the fairings "move" 2 mm so that the skin behind their edges is kept -->\n<PropertyList>\n'+own+'\n'+'\n'.join(R)+'\n</PropertyList>\n'); print('movements',len(R))
# ---- the body between 3.1 m and 21.1 m from the nose again as one clean tube (no window plugs, no old doors), from the source's own 32-sided rings
import math; from collections import defaultdict
def block(n): # lines of one object: (first vertex line, count, first surface line, count)
    a=next(i for i,l in enumerate(L) if l.startswith('name ') and l.split(None,1)[1].strip().strip('"')==n); v=next(i for i in range(a,len(L)) if L[i].startswith('numvert ')); s=next(i for i in range(v,len(L)) if L[i].startswith('numsurf ')); return v,s
def surfs(s):
    R=[]; i=s+1
    for _ in range(int(L[s].split()[1])):
        j=i
        while not L[j].startswith('refs '): j+=1
        k=j+1+int(L[j].split()[1]); R.append(L[i:k]); i=k
    return R,i
def verts(v): return [tuple(map(float,x.split()[:3])) for x in L[v+1:v+1+int(L[v].split()[1])]]
refs=lambda sf:[int(x.split()[0]) for x in sf[next(i for i,l in enumerate(sf) if l.startswith('refs '))+1:]]
PT=[]; 
for n in('Fuselage','NoWindows','CargoDoor','LeftPAXDoor','RightPAXDoor'): v,s=block(n); PT+=verts(v)
CY=-1.78
def ring(x,ref=None): # 32 corners, from the bottom round the left side
    q=sorted({(round(a[1],4),round(a[2],4)) for a in PT if abs(a[0]-x)<.004}); t=max(p[0] for p in q); b=min(p[0] for p in q); c=(t+b)/2; r=(t-b)/2; w=max(p[1] for p in q); R=[]
    for k in range(32):
        a=k*math.pi/16; R.append(min(q,key=lambda p:abs(math.atan2((p[1]*math.cos(a)-(c-p[0])*(w/r)*math.sin(a)),((c-p[0])*(w/r)*math.cos(a)+p[1]*math.sin(a))))))
    assert len(set(R))==32,(x,len(set(R))); return R
KX=[min((a[0] for a in PT if abs(a[1]+1.78)<.35 and abs(a[2])>1),key=lambda q:abs(q-x)) for x in(-10.45,-2.0,1.81,5.85,6.45,7.5)]; print('rings at',KX); KR=[ring(x) for x in KX]; X=[]
for a,b in zip(KX,KX[1:]): n=max(1,math.ceil((b-a)/1.15)); X+=[a+(b-a)*i/n for i in range(n)]
X.append(KX[-1])
def at(x):
    for i,(a,b) in enumerate(zip(KX,KX[1:])):
        if x<=b+1e-9: t=(x-a)/(b-a); return [(p[0]+(q[0]-p[0])*t,p[1]+(q[1]-p[1])*t) for p,q in zip(KR[i],KR[i+1])]
RG=[at(x) for x in X]; low=lambda k:KR[0][k][0]<-2.05 or KR[0][(k+1)%32][0]<-2.05 # facets under y=-2.04: kept as they are between -2.0 and 1.81 (opening for the main wheels)
inmid=lambda x:KX[1]-2e-3<=x<=KX[2]+2e-3
def gone(p): # face of the old skin that the tube replaces
    x=[q[0] for q in p]; 
    if min(x)<KX[0]-2e-3 or max(x)>KX[-1]+2e-3: return False
    if inmid(min(x)) and inmid(max(x)): return min(q[1] for q in p)>-2.05
    return True
for n in('NoWindows','CargoDoor','LeftPAXDoor','RightPAXDoor','CargoDoorInt','LeftPAXDoorInt','RightPAXDoorInt','Stairs','StairHandles','Windows'):
    v,s=block(n); P=verts(v); R,e=surfs(s); K_=[q for q in R if n=='NoWindows' and not gone([P[i] for i in refs(q)])]; print(n,'faces',len(R),'->',len(K_)); L[s:e]=['numsurf %d'%len(K_)]+[l for q in K_ for l in q]
v,s=block('Fuselage'); P=verts(v); R,e=surfs(s); K_=[q for q in R if not gone([P[i] for i in refs(q)])]; b=len(P); N=[]
for x,r in zip(X,RG): P+=[(x,y,z) for y,z in r]
for i in range(len(X)-1):
    for k in range(32):
        if inmid(X[i]) and inmid(X[i+1]) and low(k): continue
        j=(k+1)%32; q=[b+i*32+k,b+(i+1)*32+k,b+(i+1)*32+j,b+i*32+j]; A,B,C=[P[t] for t in q[:3]]; u=[B[t]-A[t] for t in range(3)]; w=[C[t]-A[t] for t in range(3)]; ny,nz=u[2]*w[0]-u[0]*w[2],u[0]*w[1]-u[1]*w[0]
        if ny*(A[1]-CY)+nz*A[2]<0: q=q[::-1]
        left=sum(P[t][2] for t in q)>0; uv=(lambda t:(.03649613*P[t][0]+.50048873,.03649614*P[t][1]+.59922128) if left else (-.03649613*P[t][0]+.50056364,.03649614*P[t][1]+.8570338))
        N.append(['SURF 0x10','mat 0','refs 4']+['%d %.6f %.6f'%(t,*uv(t)) for t in q])
print('Fuselage faces',len(R),'->',len(K_),'+',len(N)); K_+=N
L[s:e]=['numsurf %d'%len(K_)]+[l for q in K_ for l in q]; L[v:v+1+b]=['numvert %d'%len(P)]+['%.5f %.5f %.5f'%p for p in P]
open(W4+'xml/at7f.ac','w',encoding='latin-1').write('\n'.join(L))

# ---- plates inside the gap between fin and rudder: past the rear edge of the fin one could see the sky
G=[]; Vg=[]
for pts,w in(([(11.215,-.74),(12.335,2.47)],(.11,0)),([(12.36,2.499),(12.58,2.499)],(0,.06)),([(12.60,2.52),(12.735,2.79)],(.08,0)),([(12.75,2.82),(13.13,3.58)],(.07,0))):
    for s in(1,-1):
        (a,b),(c,d)=pts; q=[(a-w[0],b-w[1]),(c-w[0],d-w[1]),(c+w[0],d+w[1]),(a+w[0],b+w[1])]; area=sum(q[i][0]*q[(i+1)%4][1]-q[(i+1)%4][0]*q[i][1] for i in range(4)); q=q[::-1] if (area>0)!=(s>0) else q; n=len(Vg); Vg+=[(x,y,s*(.05 if b<2.8 else .035)) for x,y in q]
        uv=(lambda x,y:(.03649613*x+.50048873,.03649614*y+.59922128) if s>0 else (-.03649613*x+.50056364,.03649614*y+.8570338)); G+=['SURF 0x10','mat 0','refs 4']+['%d %.6f %.6f'%(n+i,*uv(*q[i])) for i in range(4)]
i=next(i for i,l in enumerate(L) if l.startswith('OBJECT world')); k=next(j for j in range(i,len(L)) if L[j].startswith('kids ')); L[k]='kids %d'%(int(L[k].split()[1])+1)
L[k+1:k+1]=['OBJECT poly','name "GapFill"','texture "EXK.png"','numvert %d'%len(Vg)]+['%.5f %.5f %.5f'%v for v in Vg]+['numsurf %d'%(len(G)//7)]+G+['kids 0']
open(W4+'xml/at7f.ac','w',encoding='latin-1').write('\n'.join(L)); print('gap plates',len(G)//7)
