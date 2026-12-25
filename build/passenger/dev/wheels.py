# wheels.py: finds the round pieces (tyres, rims) in the gear parts of a type. As a module: find(t) -> list of dicts
import json,sys,os,glob; import numpy as np
H=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def comps(J,n): # connected pieces of triangles over welded points
    lab=np.arange(n)
    while True:
        m=lab[J].min(1); new=lab.copy(); np.minimum.at(new,J.ravel(),np.repeat(m,3)); new=new[new]
        if (new==lab).all(): return lab[J[:,0]]
        lab=new
def load(t,n='move',d=None):
    d=d or f'{H}/full/{t}'; L=json.load(open(d+'/layout.json')); r=lambda k,ty,w:np.fromfile(f'{d}/{n}.{k}',ty).reshape(-1,w) if w>1 else np.fromfile(f'{d}/{n}.{k}',ty)
    return L,r('I','<u4',3),r('T','u1',1),r('P','<f4',3).astype(float),r('N','<f4',3).astype(float),r('U','<f4',2).astype(float)
def find(t):
    L,I,T,P,N,U=load(t); k=np.unique(np.round(P,3),axis=0,return_inverse=True)[1].ravel(); C=comps(k[I],k.max()+1); out=[]
    for q in np.unique(C):
        f=np.nonzero(C==q)[0]; F=I[f]; p=P[np.unique(F)]; m=int(T[F[0,0]])
        if L['moves'][m]['ch']!='G' or len(p)<8: continue
        a,b=p.min(0),p.max(0); s=b-a; r=(s[1]+s[2])/4
        if r<.1 or abs(s[1]-s[2])>.12*r or s[0]>1.8*r: continue
        ct=(a+b)/2; ra=np.hypot(p[:,1]-ct[1],p[:,2]-ct[2]); w=ra>.97*r
        ang=len(np.unique(np.round(np.degrees(np.arctan2(p[w][:,1]-ct[1],p[w][:,2]-ct[2]))/3)))
        if ang<6: continue
        out.append(dict(part=L['moves'][m]['name'],m=m,r=r,w=s[0],c=ct,f=f,n=len(F),seg=ang))
    return out
if __name__=='__main__':
    for t in sys.argv[1:] or sorted(os.path.basename(x)[:-4] for x in glob.glob(H+'/full/*.log')):
        o=find(t); print(t,len(o),[(x['part'][:12],round(x['r'],2),round(x['w'],2),x['c'].round(1).tolist(),x['n'],x['seg']) for x in sorted(o,key=lambda x:-x['r'])[:7]])
