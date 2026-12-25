# bake_own.py <type> <folder for the pictures> [paint ...]: the shared bake.py with our own copy of the settings (cfg/ in this folder: airline sheets as in the real settings today, parts from this folder), so nobody else's files are touched.
# As in dev/own/a330/bake330.py, islands that show our own pictures are used up to their very edge (bake.py takes one point off all round).
import sys,os,json,glob; D=os.path.realpath(os.path.dirname(os.path.abspath(__file__))); W=os.path.realpath(D+'/../../..'); t,out,*paints=sys.argv[1:]; sys.path.insert(0,W)
import cfgs; load_=cfgs.load
def load(): C=load_(); C['types'][t]=json.load(open(f'{D}/cfg/{t}.json')); return C
cfgs.load=load; sys.argv=['bake.py',t,f'{W}/full/{t}',out,*paints]; __file__=W+'/bake.py'; src=open(__file__).read(); a='def load(p,main=False):'; assert src.count(a)==1
add='''
OWN=[i for i,s in enumerate(L['isl']) if s['tex'] in C['main'] or str(C['textures'].get(s['tex'])).find('/dev/own/')>0]; D_=np.load(ld+'/tri.npz')
for u in D_['U'][np.isin(D_['I'],OWN)]:
    q=np.stack([u[:,0]*W-.5,(1-u[:,1])*H-.5],1); lo=np.floor(q.min(0)).astype(int).clip(0); hi=np.minimum(np.ceil(q.max(0)).astype(int),[W-1,H-1]); X,Y=np.meshgrid(np.arange(lo[0],hi[0]+1),np.arange(lo[1],hi[1]+1)); d=(q[1,1]-q[2,1])*(q[0,0]-q[2,0])+(q[2,0]-q[1,0])*(q[0,1]-q[2,1])
    if abs(d)<1e-9 or not X.size: continue
    a=((q[1,1]-q[2,1])*(X-q[2,0])+(q[2,0]-q[1,0])*(Y-q[2,1]))/d; b=((q[2,1]-q[0,1])*(X-q[2,0])+(q[0,0]-q[2,0])*(Y-q[2,1]))/d; e=.7/max(.7,abs(d)**.5); edge[Y,X]|=(a>-e)&(b>-e)&(a+b<1+e)
'''
exec(compile(src.replace(a,add+a),__file__,'exec'))
