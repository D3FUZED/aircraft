# room.py: is every hold inside the skin?  Own copy of dev/big/room.py for the 747: the holds are given as sections (half width, height, metres behind the nose), because the nose narrows the main deck.
import sys,os,json,numpy as np; HERE=os.path.dirname(os.path.abspath(__file__)); t=os.path.basename(HERE); os.chdir(os.path.dirname(os.path.dirname(HERE)))
import bpy; from mathutils.bvhtree import BVHTree
D=np.load(f'full/{t}/tri.npz'); C=json.load(open(f'cfg/{t}.json')); L=json.load(open(f'full/{t}/layout.json')); main=np.array([s['tex'] in C['main'] for s in L['isl']])[D['I']]
P=D['P'].astype(float)[main&(np.abs(D['P'][:,:,0]).max(1)<4.2)]; P[:,:,2]-=P[:,:,2].min(); T=BVHTree.FromPolygons([tuple(v) for p in P for v in p],[(3*i,3*i+1,3*i+2) for i in range(len(P))])
def skin(z,y):
    r=[]
    for s in (1,-1): h=T.ray_cast((s*.02,y,z),(s,0,0),7)[0]; r.append(abs(h[0]) if h else 0.)
    return min(r)
for d,c in C['cuts'].items():
    k=c.get('deck')
    if not k: continue
    S=[np.array(s) for s in k['sections']]; w=[]; gone=0; Z=[s[0][2] for s in S]
    for a,b in zip(S,S[1:]):
        for u in np.linspace(0,1,9):
            q=a*(1-u)+b*u
            for y in np.linspace(q[0,1]+.02,q[-1,1]-.02,25):
                h=float(np.interp(y,q[:,1],q[:,0])); z=float(np.interp(y,q[:,1],q[:,2])); s=skin(z,y)
                if s==0: gone+=1; continue
                w.append((round(s-h,3),round(z,2),round(float(y),2)))
    w.sort(); print(f"{d}: hold {min(Z):.1f} to {max(Z):.1f} m, floor {S[0][0][1]:.2f}, {2*max(s[0][0] for s in S):.2f} wide on the floor, {S[len(S)//2][-1][1]-S[len(S)//2][0][1]:.2f} high; nearest to the skin {w[0]}",'' if w[0][0]>.05 else '<< TOO CLOSE',f'| {gone} points without skin (door openings, wing)' if gone else '')
# The same against everything that is drawn: the fairing under the belly, the wing root, the fillets and the closed doors of the legs. From the middle of every hold outwards nothing may come before the wall. Only a door that opens has its frame and arms in there (.2 m to both sides of it).
TY=dict(P='f4',I='u4',T='u1'); R=lambda n,k,w: np.fromfile(f'full/{t}/{n}.{k}',TY[k]).reshape(-1,w)
def tree(n,ok=None):
    P=R(n,'P',3).astype(float); I=R(n,'I',3); P[:,2]+=ZN; I=I if ok is None else I[ok[I[:,0]]]; return BVHTree.FromPolygons([tuple(p) for p in P],[tuple(map(int,q)) for q in I]),P,I
ZN=C['real'][0]/2; O=[('outside',tree('body')[0]),('moving parts',tree('move')[0])]; bad=0
for d,c in C['cuts'].items():
    k=c.get('deck')
    if not k: continue
    S=[np.array(s) for s in k['sections']]; Z=[s[0][2] for s in S]; own=c['z']; f=[]
    for z in np.arange(min(Z)+.05,max(Z)-.04,.05):
        i=max(0,min(len(S)-2,int(np.searchsorted(Z,z))-1)); u=(z-Z[i])/max(1e-6,Z[i+1]-Z[i]); q=S[i]*(1-u)+S[i+1]*u
        for y in np.arange(q[0,1]+.06,q[-1,1]-.05,.08):
            h=float(np.interp(y,q[:,1],q[:,0]))
            for s in(1,-1):
                for n,T_ in O:
                    p=T_.ray_cast((s*.013,y,z),(s,0,0),h-.004)[0]
                    if p and not(n=='moving parts' and any(v['lo'][2]-.2<z-ZN<v['hi'][2]+.2 and v['lo'][0]<s*h and s*h-.5<v['hi'][0] for v in L['doors'])): f.append((round(h-abs(p[0]),2),n,round(float(z),2),s,round(float(y),2)))
    f.sort(reverse=True); bad+=len(f); print(f'{d}: {len(f)} places where something from outside stands in the hold',f[:4],'<< THROUGH THE WALL' if f else '')
if bad: sys.exit(1)
