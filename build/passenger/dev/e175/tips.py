# tips.py <from> <to> [x,y,z ...]: the long wing tips of the Embraer 175 ("enhanced wingtip", on every one built since 2014) from the short upright ones of the model.
# Reads and writes the plain arrays in full/<type>/orig, so it comes after full.py and before finish.py. The places in the picture stay the same, so every paint of the short one fits.
# Measures: Embraer's planning manual, figures 2.1 and 2.2: 26.00 m wide with the short ones and 28.65 m with the long ones, both tops 4.44 to 4.63 m above the ground (tables 2.2 to 2.4).
import sys,os,json,shutil,numpy as np
H=os.path.dirname(os.path.abspath(__file__))+'/../../full/'; src,dst=sys.argv[1:3]
if src!=dst: shutil.rmtree(H+dst,ignore_errors=True); shutil.copytree(H+src,H+dst)
D=H+dst+'/orig/'; rd=lambda k,t,n:np.fromfile(D+'body.'+k,t).reshape(-1,n) if n>1 else np.fromfile(D+'body.'+k,t)
P,N,U,I,T,L=rd('P','f4',3).astype(float),rd('N','f4',3).astype(float),rd('U','f4',2).astype(float),rd('I','u4',3),rd('T','u1',1),rd('L','u1',1)
X0=12.173; HALF,TOP=14.325,4.60 # where the tip begins; half the new width and the height of its top
assert abs(np.abs(P[:,0]).max()-12.78)<.01,'these are not the short tips'
# The middle of the tip as seen from the front, before and now. The new one bends up more and more.
old=np.array([(X0,3.035),(12.30,3.068),(12.40,3.15),(12.455,3.25),(12.475,3.32),(12.752,4.60),(12.763,4.651)])
def bend(slope,over=1.45,first=.13): # the slope grows softly from that of the wing to that of the tip
    x=np.linspace(X0,HALF,41); q=np.clip((x-X0)/over,0,1); s=first+(slope-first)*q*q*(3-2*q); return np.c_[x,3.035+np.r_[0,np.cumsum((s[1:]+s[:-1])/2*np.diff(x))]]
lo,hi=.2,2.
for _ in range(50): m=(lo+hi)/2; lo,hi=(m,hi) if bend(m)[-1,1]<TOP else (lo,m)
SLOPE=lo; new=bend(SLOPE)
class Way: # along a line and beside it
    def __init__(s,q): s.q=q; d=np.diff(q,axis=0); s.l=np.hypot(*d.T); s.at=np.r_[0,np.cumsum(s.l)]; s.d=d/s.l[:,None]; s.len=s.at[-1]
    def find(s,p): # -> how far along, how far beside
        best=(9e9,0,0)
        for i in range(len(s.l)):
            r=p-s.q[i]; a=r@s.d[i]; c=np.clip(a,0 if i else -9,s.l[i] if i<len(s.l)-1 else 9); w=r-c*s.d[i]; o=np.hypot(*w)
            if o<best[0]: best=(o,s.at[i]+c,np.sign(s.d[i][0]*w[1]-s.d[i][1]*w[0])*o)
        return best[1:]
    def put(s,a,o):
        i=min(len(s.l)-1,max(0,int(np.searchsorted(s.at,a))-1)); dirs=s.d; mid=(s.at[:-1]+s.at[1:])/2 # the direction changes smoothly, or the skin would fold in the bend
        d=np.array([np.interp(a,mid,dirs[:,0]),np.interp(a,mid,dirs[:,1])]); d/=np.hypot(*d); return s.q[i]+(a-s.at[i])*s.d[i]+o*np.array([-d[1],d[0]])
A,B=Way(old),Way(new); far=np.abs(P[:,0])>X0+.004
# All of the tips, with the little rods behind them that let static electricity out
ids={}; g=np.array([ids.setdefault(tuple(np.round(p,3)),len(ids)) for p in P]); par=np.arange(len(ids))
def root(a):
    while par[a]!=a: par[a]=par[par[a]]; a=par[a]
    return a
for t in g[I]:
    a,b,c=map(root,t); par[b]=a; par[root(c)]=a
comp=np.array([root(i) for i in g]); mine=np.zeros(len(P),bool)
for c in set(comp[far]): w=comp==c; mine|=w if np.abs(P[w][:,0]).min()>X0-.01 else (w&(np.abs(P[:,0])>X0-.004))
F=mine[I].all(1)&(far[I].any(1)); sel=I[F]; print('faces of the tips',len(sel))
along=np.full(len(P),-1.); beside=np.zeros(len(P))
for i in np.unique(sel): along[i],beside[i]=A.find(np.array([abs(P[i,0]),P[i,1]]))
# Cut the long faces, so that the new front edge can be a curve
V=dict(P=list(P),N=list(N),U=list(U),T=list(T),L=list(L),a=list(along),o=list(beside)); fs=[tuple(f) for f in sel]
for lev in np.linspace(.09,A.at[5]-.06,11):
    seen={}; out=[]
    def mid(i,j):
        k=(min(i,j),max(i,j))
        if k not in seen:
            t=(lev-V['a'][i])/(V['a'][j]-V['a'][i]); seen[k]=len(V['P']); mix=lambda q:V[q][i]+(V[q][j]-V[q][i])*t
            V['P'].append(mix('P')); n=mix('N'); V['N'].append(n/np.linalg.norm(n)); V['U'].append(mix('U')); V['T'].append(V['T'][i]); V['L'].append(V['L'][i]); V['a'].append(lev); V['o'].append(mix('o'))
        return seen[k]
    for f in fs:
        s=[int(np.sign(round(V['a'][i]-lev,6))) for i in f]
        if not(1 in s and -1 in s): out.append(f); continue
        r=s.index(0) if 0 in s else next(r for r in range(3) if s[r] not in(s[r-1],s[r-2])); i,j,k=f[r],f[(r+1)%3],f[(r+2)%3] # this corner is alone on its side, or on the cut
        if 0 in s: q=mid(j,k); out+=[(i,j,q),(i,q,k)]
        else: q,w=mid(i,j),mid(i,k); out+=[(i,q,w),(q,j,k),(q,k,w)]
    fs=out
# Front and back edge of the old tip, measured on its faces
Q=np.array(V['P']); a=np.array(V['a']); body=[f for f in fs if np.ptp([Q[i][2] for i in f])>.0 and all(U_[0]>.5 for U_ in [V['U'][i] for i in f])]
lev=np.linspace(0,A.len-.012,60); front=np.full(60,9.); back=np.full(60,-9.); O=np.array(V['o']); upper=np.full(60,-9.); lower=np.full(60,9.)
for f in body:
    for i,j in((f[0],f[1]),(f[1],f[2]),(f[2],f[0])):
        lo,hi=sorted((a[i],a[j])); w=np.where((lev>=lo-1e-9)&(lev<=hi+1e-9))[0]
        for n in w: t=0 if abs(a[j]-a[i])<1e-9 else (lev[n]-a[i])/(a[j]-a[i]); z=Q[i][2]+(Q[j][2]-Q[i][2])*t; front[n]=min(front[n],z); back[n]=max(back[n],z); q=O[i]+(O[j]-O[i])*t; upper[n]=max(upper[n],q); lower[n]=min(lower[n],q)
ok=front<8; print('front',front[ok][::10].round(2),'back',back[ok][::10].round(2),'length before',round(A.len,2),'now',round(B.len,2),'at',round(float(np.degrees(np.arctan(SLOPE))),1),'degrees')
F0=lambda s:np.interp(s,lev[ok],front[ok]); K0=lambda s:np.interp(s,lev[ok],back[ok])
# How thick it is: the old one gets thin at once where it stands up, the new one bit by bit, always the same part of its depth
U0=lambda s:np.interp(s,lev[ok],upper[ok]); D0=lambda s:np.interp(s,lev[ok],lower[ok]); print('thick before',(upper-lower)[ok][::6].round(3))
PART=.1; END=lev[ok][-6]
def thick(s,o,c):
    s1=min(s,END); q=np.clip(s/.4,0,1); q=q*q*(3-2*q); a,b=D0(s1),U0(s1); return o+q*((o-(a+b)/2)*PART*c/max(b-a,.02)-o) if s>0 else o
def edges(x): # the new outline from above, by metres from the middle: it goes on as the wing does and turns back more and more
    u=np.clip((x-X0)/(HALF-X0),0,1.02); w=HALF-X0; f0,c0=F0(0),K0(0)-F0(0); f=f0+w*(.47*u+.50*u*u); return f,c0-.10*u-(c0-.10-.36)*u*u
def move(s,o,z):
    r=B.len/A.len; b=s*r; x,_=B.put(b,0); f,c=edges(x); w=max(K0(s)-F0(s),.05); q=B.put(b,thick(s,o,c)); return np.array([q[0],q[1],f+(z-F0(s))/w*c])
new_=[]; P2=list(V['P']); N2=list(V['N']); used=set(i for f in fs for i in f)
for i in used:
    p=V['P'][i]
    if abs(p[0])<X0+.004: continue
    sd=np.sign(p[0]); s,o,z=V['a'][i],V['o'][i],p[2]; m=move(s,o,z); P2[i]=np.array([sd*m[0],m[1],m[2]])
    # the normal goes with it: how the map stretches things there
    e=.004; base=np.array([abs(p[0]),p[1],z]); J=np.zeros((3,3))
    for a_ in range(3):
        d=np.zeros(3); d[a_]=e; r=[]
        for g_ in(1,-1): q=base+g_*d; s1,o1=A.find(q[:2]); r.append(move(s1,o1,q[2]))
        J[:,a_]=(r[0]-r[1])/(2*e)
    n=V['N'][i]*np.array([sd,1,1])
    try: n=np.linalg.inv(J).T@n
    except np.linalg.LinAlgError: pass
    n/=np.linalg.norm(n) or 1; N2[i]=n*np.array([sd,1,1])
I2=np.vstack([I[~F],np.array(fs,'u4')]); w=lambda k,a,t:np.array(a,t).tofile(D+'body.'+k)
w('P',P2,'f4'); w('N',N2,'f4'); w('U',V['U'],'f4'); w('T',V['T'],'u1'); w('L',V['L'],'u1'); w('I',I2,'u4')
for f in(D+'layout.json',H+dst+'/layout.json'): # it counts as not finished again
    j=json.load(open(f)); j['tris']['body']=len(I2) if not isinstance(j['tris']['body'],list) else j['tris']['body']; j['id']=dst; json.dump(j,open(f,'w'))
R=np.array(P2); print('half width',R[:,0].max().round(3),R[:,0].min().round(3),'top',R[np.abs(R[:,0])>14][:,1].max().round(3),'faces',len(I),'->',len(I2))
for a in sys.argv[3:]: # where a lamp of the short tip lies now: x,y,z on the right side
    x,y,z=map(float,a.split(',')); s,o=A.find(np.array([x,y])); print('lamp',a,'->',*(move(s,o,z) if x>X0+.004 else (x,y,z)))
