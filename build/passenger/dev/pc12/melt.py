# melt.py: two bodies become one with a soft fillet between them, as putty would do it. Both are given as distances on a grid of small cubes (less than 0 inside); the skin is drawn through the zero of the melted one, made coarser, and gets its directions from the grid, so that a few hundred triangles look round
import math,numpy as np,bpy
def melt(a,b,k): h=np.maximum(k-abs(a-b),0)/k; return np.minimum(a,b)-h*h*k/4
def nets(D,o,h): # triangles through the zero of D: one point in every cube that the skin passes, one square for every edge it crosses
    s=D<0; n=np.array(D.shape); C=np.zeros((*(n-1),3)); W=np.zeros(n-1)
    for ax in range(3):
        sl=lambda i:tuple(slice(i,D.shape[q]-1+i) if q==ax else slice(None) for q in range(3)); a,b=D[sl(0)],D[sl(1)]; x=(s[sl(0)]!=s[sl(1)]); t=np.where(x,a/np.where(x,a-b,1),0)
        for i in(0,1):
            for j in(0,1):
                e=[q for q in range(3) if q!=ax]; v=[slice(None)]*3; v[e[0]]=slice(i,n[e[0]]-1+i); v[e[1]]=slice(j,n[e[1]]-1+j); m=x[tuple(v)]; W+=m; tt=t[tuple(v)]; C[...,ax]+=m*tt; C[...,e[0]]+=m*i; C[...,e[1]]+=m*j
    on=W>0; I=-np.ones(n-1,int); I[on]=np.arange(on.sum()); P=(np.stack(np.nonzero(on),1)+C[on]/W[on][:,None])*h+o; F=[]
    for ax in range(3):
        u,v=(ax+1)%3,(ax+2)%3; a=np.take(s,range(n[ax]-1),ax); b=np.take(s,range(1,n[ax]),ax); x=np.argwhere(a!=b); x=x[(x[:,u]>0)&(x[:,v]>0)&(x[:,u]<n[u]-1)&(x[:,v]<n[v]-1)]; way=a[tuple(x.T)]; q=[]
        for du,dv in((-1,-1),(0,-1),(0,0),(-1,0)): y=x.copy(); y[:,u]+=du; y[:,v]+=dv; q.append(I[tuple(y.T)])
        q=np.stack(q,1); q=np.where(way[:,None],q,q[:,::-1]); F+=[q[:,[0,1,2]],q[:,[0,2,3]]]
    F=np.concatenate(F); return P[F]
def thin(T,want): # coarser, with the rim left as it is where that is possible
    at={}; F=[[at.setdefault(tuple(np.round(p,6)),len(at)) for p in t] for t in T]; F=[f for f in F if len(set(f))==3]; me=bpy.data.meshes.new('m'); me.from_pydata([list(map(float,k)) for k in at],[],F); o=bpy.data.objects.new('m',me); bpy.context.scene.collection.objects.link(o); d=o.modifiers.new('d','DECIMATE'); d.ratio=min(1,want/len(F)); e=o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); e.calc_loop_triangles(); return np.array([[tuple(e.vertices[v].co) for v in t.vertices] for t in e.loop_triangles],float)
def sample(D,o,h,P): # D between its points, and which way it grows
    q=(np.asarray(P,float)-o)/h; i=np.clip(np.floor(q).astype(int),0,np.array(D.shape)-2); f=q-i; r=0; 
    for a in(0,1):
        for b in(0,1):
            for c in(0,1): r=r+D[i[...,0]+a,i[...,1]+b,i[...,2]+c]*(f[...,0] if a else 1-f[...,0])*(f[...,1] if b else 1-f[...,1])*(f[...,2] if c else 1-f[...,2])
    return r
def slope(D,o,h,P,e=1.6):
    P=np.asarray(P,float); g=np.stack([sample(D,o,h,P+np.eye(3)[a]*h*e)-sample(D,o,h,P-np.eye(3)[a]*h*e) for a in range(3)],-1); return g/np.maximum(np.linalg.norm(g,axis=-1,keepdims=True),1e-9)
