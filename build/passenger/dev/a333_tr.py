import sys,json,struct,numpy as np
from PIL import Image
def glb(p,name='body'):
    d=open(p,'rb').read(); n=struct.unpack('<I',d[12:16])[0]; J=json.loads(d[20:20+n]); B=d[28+n:]
    def acc(i):
        a=J['accessors'][i]; v=J['bufferViews'][a['bufferView']]; k={'SCALAR':1,'VEC2':2,'VEC3':3}[a['type']]; t={5126:'<f4',5123:'<u2',5125:'<u4'}[a['componentType']]
        return np.frombuffer(B,t,a['count']*k,v.get('byteOffset',0)+a.get('byteOffset',0)).reshape(-1,k)
    P=[];U=[]
    for nd in J['nodes']:
        if 'mesh' not in nd: continue
        for pr in J['meshes'][nd['mesh']]['primitives']:
            m=J['materials'][pr['material']]; tex='baseColorTexture' in m['pbrMetallicRoughness']
            q=acc(pr['attributes']['POSITION']); 
            if __name__=='__main__': print(nd.get('name'),m.get('name'),tex,len(q),q.min(0).round(2),q.max(0).round(2),nd.get('translation'))
            if nd.get('name')!=name or not tex: continue
            I=acc(pr['indices']).reshape(-1,3).astype(int); u=acc(pr['attributes']['TEXCOORD_0']).astype('f4').copy(); u[:,1]=1-u[:,1]; P.append(q[I]); U.append(u[I])
    return np.concatenate(P).astype(float),np.concatenate(U).astype(float)
def comps(P):
    par=list(range(len(P)*3)); at={}
    def f(i):
        while par[i]!=i: par[i]=par[par[i]]; i=par[i]
        return i
    for i,p in enumerate(P.reshape(-1,3)): 
        k=tuple(p.round(3)); par[f(i)]=f(at.setdefault(k,i))
    for t in range(len(P)): par[f(t*3+1)]=f(t*3); par[f(t*3+2)]=f(t*3)
    return np.array([f(t*3) for t in range(len(P))])
if __name__=='__main__':
    for t in('a333','a332'):
        P,U=glb(f'glb/fgai/{t}.glb'); c=comps(P); print(t,len(P))
        for k in np.unique(c):
            q=P[c==k].reshape(-1,3); u=U[c==k].reshape(-1,2)
            if len(q)>30: print(len(q)//3,'xyz',q.min(0).round(2),q.max(0).round(2),'uv',u.min(0).round(3),u.max(0).round(3))
