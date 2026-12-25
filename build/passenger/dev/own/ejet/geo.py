# reads the full models (full/<type>/tri.npz: place P, place in the source picture S, object O) and FlightGear's background models (glb/fgai/*.glb); shared by the scripts in this folder
import json,struct,os,math,numpy as np
W='/work/w4/'; FG='/work/originals/flightgear/fgdata/AI/Aircraft/'; EJ='/work/originals/yv3399/e-jet-family-yv/Models/'
OUT=W+'dev/own/ejet/'
MAIN={'e175':('blank175.png','blank.png'),'e190':('blank190.png','blank.png'),'e295':('e295.png',)}
def full(t):
    D=dict(np.load(f'{W}full/{t}/tri.npz')); L=json.load(open(f'{W}full/{t}/layout.json')); tx=np.array([s['tex'] for s in L['isl']]); D['tex']=tx[D['I']]; D['main']=np.isin(D['tex'],MAIN[t]); D['O']=D['O'].astype(str)
    for k in('P','S'): D[k]=D[k].astype(float)
    return D,L
def glb(t):
    d=open(f'{W}glb/fgai/{t}.glb','rb').read(); n=struct.unpack('<I',d[12:16])[0]; J=json.loads(d[20:20+n]); B=d[28+n:]
    def acc(i):
        a=J['accessors'][i]; v=J['bufferViews'][a['bufferView']]; k={'SCALAR':1,'VEC2':2,'VEC3':3}[a['type']]; ty={5126:'<f4',5123:'<u2',5125:'<u4'}[a['componentType']]
        return np.frombuffer(B,ty,a['count']*k,v.get('byteOffset',0)+a.get('byteOffset',0)).reshape(-1,k)
    P=[];U=[]
    for nd in J['nodes']:
        if 'mesh' not in nd: continue
        for pr in J['meshes'][nd['mesh']]['primitives']:
            m=J['materials'][pr['material']]['pbrMetallicRoughness']
            if 'baseColorTexture' not in m: continue
            I=acc(pr['indices']).reshape(-1,3).astype(int); u=acc(pr['attributes']['TEXCOORD_0']).astype(float).copy(); u[:,1]=1-u[:,1]; P.append(acc(pr['attributes']['POSITION'])[I].astype(float)); U.append(u[I])
    return np.concatenate(P),np.concatenate(U)
def lay(P,U,W_,H_,grow=.8): # picture texel -> place on the aircraft (U: 0..1, up)
    X=np.full((H_,W_,3),np.nan); N=np.zeros((H_,W_,3))
    for p,u in zip(P,U):
        q=np.stack([u[:,0]*W_-.5,(1-u[:,1])*H_-.5],1); lo=np.floor(q.min(0)-1).astype(int).clip(0); hi=np.minimum(np.ceil(q.max(0)+1).astype(int),[W_-1,H_-1])
        if (hi<lo).any(): continue
        A,B=np.meshgrid(np.arange(lo[0],hi[0]+1),np.arange(lo[1],hi[1]+1)); d=(q[1,1]-q[2,1])*(q[0,0]-q[2,0])+(q[2,0]-q[1,0])*(q[0,1]-q[2,1])
        if abs(d)<1e-9: continue
        a=((q[1,1]-q[2,1])*(A-q[2,0])+(q[2,0]-q[1,0])*(B-q[2,1]))/d; b=((q[2,1]-q[0,1])*(A-q[2,0])+(q[0,0]-q[2,0])*(B-q[2,1]))/d; c=1-a-b; e=grow/max(1,math.sqrt(abs(d))); m=(a>=-e)&(b>=-e)&(c>=-e)
        n=np.cross(p[1]-p[0],p[2]-p[0]); n/=max(1e-9,np.linalg.norm(n)); ys,xs=B[m],A[m]; X[ys,xs]=a[m][:,None]*p[0]+b[m][:,None]*p[1]+c[m][:,None]*p[2]; N[ys,xs]=n
    return X,N
