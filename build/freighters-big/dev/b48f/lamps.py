# lamps.py: places the lamps of the 747 freighters on the finished shape and writes lamps.json (the form of an entry in lights.json). Run after a build, then node dev/big/reg.mjs <type>. The same file in dev/b74f and dev/b48f.
# Places are given as metres right of the middle, metres behind the nose; the height comes from the skin. Model axes: x right, y up, z towards the tail, 0 in the middle.
import sys,os,json,math,numpy as np; H=os.path.dirname(os.path.abspath(__file__)); W=os.path.dirname(os.path.dirname(H)); t=os.path.basename(H); F=t=='b48f'
import bpy; from mathutils.bvhtree import BVHTree; from mathutils import Vector as V
L=json.load(open(f'{W}/full/{t}/layout.json')); at=[m['name'] for m in L['moves']].index('N1'); T=[]
for n in('body','move'):
    P=np.fromfile(f'{W}/full/{t}/{n}.P','f4').reshape(-1,3); I=np.fromfile(f'{W}/full/{t}/{n}.I','u4').reshape(-1,3); k=np.ones(len(I),bool) if n=='body' else (np.fromfile(f'{W}/full/{t}/{n}.T','u1')[I[:,0]]==at); T.append(P[I[k]])
T=np.concatenate(T).astype(float); nose=T[...,2].min(); tail=T[...,2].max(); B=BVHTree.FromPolygons([tuple(p) for q in T for p in q],[(3*i,3*i+1,3*i+2) for i in range(len(T))]); O=[]
def ray(p,d,far=30): h=B.ray_cast(V(p),V(d),far)[0]; return None if h is None else np.array(h)
def lamp(k,p,d,a,c,**x):
    d=np.array(d,float); d/=np.linalg.norm(d); O.append(dict(k=k,p=[round(float(v),3) for v in p],d=[round(float(v),3) for v in d],a=a,c=c,src='placed',**x))
def up(x,s): return ray((x,30,nose+s),(0,-1,0))
def dn(x,s): return ray((x,-3,nose+s),(0,1,0))
S=json.load(open(H+'/shape.json')); sh=(lambda s:s+(4.06 if s>26 else 0)+(1.52 if s>41.6 else 0)) if F else (lambda s:s)
for s_,top in S['beacons']: p=up(0,s_) if top else dn(0,s_); lamp('beacon',p+[0,.03 if top else -.03,0],(0,1 if top else -1,0),98,'red')
# ends of the wings
tip=T[...,0].max()
for sd in(1,-1):
    Q=S['lamp']; x,s,h=Q['nav']; p=ray((sd*x,h,nose+s-6),(0,0,1),12); lamp('nav',p+[0,0,-.03],(.769*sd,0,-.639),62,'green' if sd>0 else 'red')
    x,s,h=Q['strobe']; p=ray((sd*x,h,nose+s-6),(0,0,1),12); lamp('strobe',p+[sd*.02,0,-.03],(.751*sd,0,-.661),112,'white')
s=L.get('len') or tail-nose; e=ray((0,S['tailmid']+.42,tail+3),(0,0,-1)); lamp('nav',e+[0,0,.04],(0,0,1),70,'white'); lamp('strobe',ray((0,S['tailmid']+.52,tail+3),(0,0,-1))+[0,0,.04],(0,0,1),100,'white',aft=1)
for sd in(1,-1):
    for x,h in S['rootlamps']: p=ray((sd*x,h,nose+14),(0,0,1),25); lamp('landing',p+[0,0,-.03],(0,-.06,-.998),24,'warm')
g=nose+S['nw']-.54
for sd in(1,-1): lamp('taxi',(sd*.12,2.24,g),(0,-.129,-.992),32,'warm',gear=1)
for sd in(1,-1): lamp('turnoff',(sd*.24,2.22,g+.10),(.62*sd,-.12,-.775),36,'warm',gear=1)
for sd in(1,-1): p=ray((sd*8,6.0,nose+S['winglamp']),(-sd,0,0)); lamp('wing',p+[sd*.03,0,0],(.621*sd,-.05,.782),45,'warm')
ls=S['logo']
for sd in(1,-1): p=up(sd*3.4,ls); lamp('logo',p+[0,.03,0],(-.40*sd,.86,.32),50,'warm')
lp=O[-2]['p']; R=dict(flash='787' if F else '777',fin=[lp[0],round(lp[1],2),round(lp[2],2),round(nose+sh(56.3),2)],lamps=O)
for l in O: q=B.find_nearest(V(l['p'])); print('%-8s %6.3f from the skin'%(l['k'],q[3]),l['p'],l['d'])
json.dump(R,open(H+'/lamps.json','w')); print('lamps.json',len(O),R['fin'],'nose %.2f tail %.2f'%(nose,tail))
