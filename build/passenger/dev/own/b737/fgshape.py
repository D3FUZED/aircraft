# shape of FlightGear's background 737s (glb/fgai/b738.glb, b739.glb, made from fgdata AI/Aircraft/738 and 739, GPL v2): triangles, places in the sheet (0..1, down), part names
import os,json,struct,numpy as np
W=os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
def glb(t):
    d=open(f'{W}/glb/fgai/{t}.glb','rb').read(); n=struct.unpack('<I',d[12:16])[0]; J=json.loads(d[20:20+n]); B=d[28+n:]
    def acc(i): a=J['accessors'][i]; v=J['bufferViews'][a['bufferView']]; k={'SCALAR':1,'VEC2':2,'VEC3':3}[a['type']]; y={5126:'<f4',5123:'<u2',5125:'<u4'}[a['componentType']]; return np.frombuffer(B,y,a['count']*k,v.get('byteOffset',0)+a.get('byteOffset',0)).reshape(-1,k)
    P=[];U=[];N=[]
    for nd in J['nodes']:
        if 'mesh' not in nd: continue
        for pr in J['meshes'][nd['mesh']]['primitives']:
            if 'baseColorTexture' not in J['materials'][pr['material']]['pbrMetallicRoughness']: continue
            I=acc(pr['indices']).reshape(-1,3).astype(int); P.append(acc(pr['attributes']['POSITION'])[I]); U.append(acc(pr['attributes']['TEXCOORD_0'])[I]); N+=[nd.get('name')]*len(I)
    return np.concatenate(P).astype('f8'),np.concatenate(U).astype('f8'),np.array(N)
