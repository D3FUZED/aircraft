# room.py <type> [heights ...]: how wide is the body inside?  From full/<type>/tri.npz, the shape as frt.py made it (before finish.py tips it onto its legs), so in the same measures as cuts and decks in cfg/<type>.json.
# prints the half width of the skin (smaller side) at every metre from the nose, then checks every "deck": the room has to stay about .12 m inside the skin.
import sys,os,json,numpy as np; W4=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); os.chdir(W4)
import bpy; from mathutils.bvhtree import BVHTree
t=sys.argv[1]; D=np.load(f'full/{t}/tri.npz'); C=json.load(open(f'cfg/{t}.json')); L=json.load(open(f'full/{t}/layout.json')); main=np.array([s['tex'] in C['main'] for s in L['isl']])[D['I']]
P=D['P'].astype(float)[main&(np.abs(D['P'][:,:,0]).max(1)<4.2)]; nose=P[:,:,2].min(); P[:,:,2]-=nose; T=BVHTree.FromPolygons([tuple(v) for p in P for v in p],[(3*i,3*i+1,3*i+2) for i in range(len(P))])
def skin(z,y): # half width of the skin at z metres behind the nose and y above the ground: from the middle outwards, the first thing hit (the rooms themselves are not in tri.npz)
    r=[]
    for s in (1,-1): h=T.ray_cast((s*.02,y,z),(s,0,0),7)[0]; r.append(abs(h[0]) if h else 0.)
    return min(r)
lo,hi=(lambda q:(q.min(),q.max()))(P[(np.abs(P[:,:,2].mean(1)-P[:,:,2].max()*.4)<2)][:,:,1])
Y=[float(a) for a in sys.argv[2:]] or [round(float(y),2) for y in np.linspace(lo+.3,hi-.15,14)]
print('  behind\n  nose  height '+' '.join('%5.2f'%y for y in Y))
for z in np.arange(1,P[:,:,2].max(),1): print('%6.1f         '%z+' '.join('%5.2f'%skin(z,y) for y in Y))
for d,c in C.get('cuts',{}).items():
    k=c.get('deck')
    if not k: continue
    W=np.array(k['w']); N=np.array(k.get('narrow',[[0,0],[1,0]])); ins=lambda z:np.interp(z,N[:,0],N[:,1]); half=lambda y,z:np.interp(y,W[:,1],W[:,0])-ins(z); worst=(9,); gone=0
    for z in np.arange(k['z'][0],k['z'][1]+.01,.25):
        for y in np.linspace(W[0,1]+.01,W[-1,1]-.01,40):
            if skin(z,y)==0: gone+=1; continue
            worst=min(worst,(round(float(skin(z,y)-half(y,z)),3),round(float(z),2),round(float(y),2)))
    print(f"{d}: room {k['z'][0]} to {k['z'][1]} m, {W[-1,1]-W[0,1]:.2f} high, floor {2*W[0,0]:.2f} wide; nearest to the skin {worst[0]} m at {worst[1]} m behind the nose, height {worst[2]}",'' if worst[0]>.05 else '  << TOO CLOSE, or outside', f'| {gone} points without skin (inside the wing, or past the end of the body)' if gone else '')
