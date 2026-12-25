import sys,json; sys.path.insert(0,'/work/w4')
import numpy as np, struct
D=np.load('full/at76/tri.npz'); P,S,K,O=D['P'],D['S'],D['K'],D['O']
def glbtri(p):
    d=open(p,'rb').read(); n=struct.unpack('<I',d[12:16])[0]; J=json.loads(d[20:20+n]); B=d[28+n:]
    def acc(i):
        a=J['accessors'][i]; v=J['bufferViews'][a['bufferView']]; k={'SCALAR':1,'VEC2':2,'VEC3':3}[a['type']]; t={5126:'<f4',5123:'<u2',5125:'<u4'}[a['componentType']]
        return np.frombuffer(B,t,a['count']*k,v.get('byteOffset',0)+a.get('byteOffset',0)).reshape(-1,k)
    P=[];U=[]
    for nd in J['nodes']:
        if nd.get('name')!='body': continue
        for pr in J['meshes'][nd['mesh']]['primitives']:
            m=J['materials'][pr['material']]['pbrMetallicRoughness']
            if 'baseColorTexture' not in m: continue
            I=acc(pr['indices']).reshape(-1,3).astype(int); P.append(acc(pr['attributes']['POSITION'])[I]); U.append(acc(pr['attributes']['TEXCOORD_0']).astype('f4')[I])
    return np.concatenate(P),np.concatenate(U)
def fit(P,U,side,name,flip): # u=a z+b ; v(down)=c y+d
    n=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]); ar=np.linalg.norm(n,axis=1); n/=np.maximum(ar,1e-9)[:,None]
    m=(np.abs(P[:,:,0]).max(1)<1.6)&(n[:,0]*side>.5)&(ar>.002); p=P[m].reshape(-1,3); u=U[m].reshape(-1,2).copy()
    if flip: u[:,1]=1-u[:,1]
    for it in range(6):
        A=np.stack([p[:,2],np.ones(len(p))],1); a=np.linalg.lstsq(A,u[:,0],rcond=None)[0]; ra=np.abs(A@a-u[:,0]); B=np.stack([p[:,1],np.ones(len(p))],1); b=np.linalg.lstsq(B,u[:,1],rcond=None)[0]; rb=np.abs(B@b-u[:,1]); k=(ra<max(.002,np.percentile(ra,85)))&(rb<max(.002,np.percentile(rb,85))); p,u=p[k],u[k]
    print(name,side,'u=%.6f z + %.6f'%tuple(a),'v=%.6f y + %.6f'%tuple(b),'err',ra.max().round(4),rb.max().round(4),'n',len(p),'z',p[:,2].min().round(2),p[:,2].max().round(2),'y',p[:,1].min().round(2),p[:,1].max().round(2))
if __name__=='__main__':
    b=K==0
    for s in (1,-1): fit(P[b],S[b],s,'source',True)
    G,GU=glbtri('glb/fgai/at76.glb')
    print('ai',G.reshape(-1,3).min(0),G.reshape(-1,3).max(0))
    for s in (1,-1): fit(G,GU,s,'ai',False)
    L=json.load(open('full/at76/layout.json'))
    for d in L['doors']: print(d['name'],d['lo'],d['hi'])
    w=sorted([(round(p[2],3),round(p[1],3),p[3],p[4],round(p[0],2)) for p in L['panes']]); print(len(w),w[:4],w[-3:]); z=np.array([p[0] for p in w if p[4]>0]); print('right',z.round(2)); z=np.array([p[0] for p in w if p[4]<0]); print('left',z.round(2))
