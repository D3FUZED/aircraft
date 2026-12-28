# lamps.py: places the lamps of the 777F on the finished shape and writes lamps.json (same form as an entry of lights.json). Begins with those of our 777-300ER, whose wing this one has, moved to the places of the 777F, and lays each on the skin.
# Model axes: x right, y up, z to the tail, 0 in the middle. Run after a build. b77w's own lamps came from its model ("model") or were placed by hand ("placed").
import sys,os,json,math,numpy as np; H=os.path.dirname(os.path.abspath(__file__)); W=os.path.dirname(os.path.dirname(H)); import bpy; from mathutils.bvhtree import BVHTree; from mathutils import Vector as V
T=[]
for n in('body','move'):
    P=np.fromfile(f'{W}/full/b77f/{n}.P','f4').reshape(-1,3); I=np.fromfile(f'{W}/full/b77f/{n}.I','u4').reshape(-1,3); T.append(P[I])
T=np.concatenate(T).astype(float); print('low',T[...,1].min(),'z',T[...,2].min(),T[...,2].max()); B=BVHTree.FromPolygons([tuple(p) for t in T for p in t],[(3*i,3*i+1,3*i+2) for i in range(len(T))]); nose=T[...,2].min()
A=json.load(open(f'{W}/../p4/lights.json'))['types']['b77w']; DW=.31; O=[]
def snap(p,d,out,reach=2.): # from outside along the beam's direction back to the skin
    h=B.ray_cast(V(p)+V(d)*reach,-V(d),reach*2.2); q=h[0]
    if q is None: q=B.find_nearest(V(p))[0]
    return [round(float(v),3) for v in V(q)+V(d)*out]
tail=T[(np.abs(T[...,0]).max(1)<.35)&(T[...,1].max(1)<8.2)&(T[...,1].min(1)>5)][...,2].max()
for l in A['lamps']:
    l=dict(l); x,y,z=l['p']; k=l['k']; d=l['d']
    if k=='beacon': z+=DW; p=snap([x,y,z],d,.04)
    elif k in('nav','strobe') and abs(x)<1: h=B.ray_cast(V([-.0,7.50 if k=='nav' else 7.60,tail+2]),V([0,0,-1]),6)[0]; p=[0.,round(h[1],3),round(h[2]+.04,3)]
    elif k in('nav','strobe'): z+=DW; q=B.find_nearest(V([x,y,z]))[0]; p=snap([x,q[1],z],d,.03)
    elif l.get('gear'): p=[x,y,round(nose+z+37.02,3)] # as far behind the nose as on b77w
    elif k in('landing','turnoff'): p=snap([x,y,z+DW],d,.03)
    elif k=='wing': p=snap([x,y,z+DW],[1 if x>0 else -1,0,0],.03)
    else: s=62.94-6.6; p=None # logo: on the tailplane, below
    if p is None:
        z0=nose+57.2; h=B.ray_cast(V([x,12,z0]),V([0,-1,0]),8); p=[x,round(h[0][1]+.03,3),round(z0,3)] if h[0] else [x,y,z0]
    l['p']=p; l['src']='placed'; O.append(l); print('%-8s'%k,p,'was',[x,y,z])
g=[l['p'] for l in O if l['k']=='logo'][0]; R={'flash':'777','fin':[g[0],round(g[1],2),round(g[2],2),0],'lamps':O}
top=T[(np.abs(T[...,0]).max(1)<.4)][...,1].max(); print('fin top',top,'b77w fin',A['fin'],'height 18.37'); R['fin'][3]=round(A['fin'][3]+(top-g[1])-(18.37-A['fin'][1]),2)
for l in O: # is it outside, and how far from the skin
    q=B.find_nearest(V(l['p'])); l_='%-8s %6.3f from the skin'%(l['k'],q[3]); print(l_,l['p'])
json.dump(R,open(H+'/lamps.json','w')); print('lamps.json',len(O))
