# sheets.py <mesh dir> <page> [type[:paint] ...]: finds places on the finished models where a second sheet of another colour lies less than 1.5 cm behind the visible skin (it can shine through or flicker)
import sys,json,os,glob,numpy as np; import bpy; from mathutils.bvhtree import BVHTree; from mathutils import Vector; from PIL import Image
sys.path.insert(0,'/work/w4'); import moves
md,page=sys.argv[1:3]; meta=json.load(open(page+'/meta.json')); G=[Vector((np.cos(a)*np.sqrt(1-z*z),np.sin(a)*np.sqrt(1-z*z),z)) for i in range(26) for z,a in [((2*i+1)/26-1,i*2.39996)]]
def load(t):
    PP,II,UU,NM=[],[],[],[]; o=0
    for n in ('body','move'):
        f=f'{md}/{t}.{n}'
        if not os.path.exists(f+'.P'): continue
        P=np.fromfile(f+'.P','<f4').reshape(-1,3).astype(float); I=np.fromfile(f+'.I','<u4').reshape(-1,3); U=np.fromfile(f+'.U','<f4').reshape(-1,2); T=np.fromfile(f+'.T','u1')
        if n=='move':
            for m,mv in enumerate(meta[t]['moves']): M=moves.mat(mv['steps'],0); q=T==m; P[q]=P[q]@M[:3,:3].T+M[:3,3]
        PP.append(P); II.append(I+o); UU.append(U); NM+=['body' if n=='body' else meta[t]['moves'][T[i[0]]]['name'] for i in I]; o+=len(P)
    return np.concatenate(PP),np.concatenate(II),np.concatenate(UU),NM
if __name__=='__main__':
    for a in sys.argv[3:] or sorted(meta):
        t,_,l=a.partition(':'); L=l.split(',') if l else [sorted(os.path.basename(x)[:-5] for x in glob.glob(f'{page}/{t}/*.webp'))[0]]; P,I,U,NM=load(t); im=[np.asarray(Image.open(f'{page}/{t}/{x}.webp').convert('RGB')).astype(float) for x in L]; H,W=im[0].shape[:2]
        c=P[I]; N=np.cross(c[:,1]-c[:,0],c[:,2]-c[:,0]); A=np.linalg.norm(N,axis=1)/2; N/=(2*A[:,None]+1e-12); B=BVHTree.FromPolygons([tuple(p) for p in P],[tuple(int(x) for x in i) for i in I]); R=[]
        def col(k,p):
            v=c[k]; M=np.array([v[1]-v[0],v[2]-v[0]]).T; s=np.linalg.lstsq(M,p-v[0],rcond=None)[0]; uv=U[I[k]]; q=uv[0]+s[0]*(uv[1]-uv[0])+s[1]*(uv[2]-uv[0]); x,y=int(np.clip(q[0]*W,0,W-1)),int(np.clip(q[1]*H,0,H-1)); return np.array([i[y,x] for i in im])
        for k in np.nonzero(A>.002)[0]:
            for w in ((.34,.33,.33),(.7,.15,.15),(.15,.7,.15),(.15,.15,.7)):
                p=w@c[k]
                for s in (1,-1):
                    n=N[k]*s; h=B.ray_cast(Vector(p-n*2e-4),Vector(-n),.015)
                    if h[0] is None or h[2]==k or abs(np.dot(N[h[2]],n))<.9: continue
                    q=Vector(p+n*.003)
                    if not any(B.ray_cast(q,g if g.dot(Vector(n))>0 else -g,200)[0] is None for g in G): continue
                    e=np.abs(col(k,p)-col(h[2],np.array(h[0]))).max(1)
                    if e.max()<40: continue
                    R.append((h[3],A[k]/4,p.round(1).tolist(),NM[k],NM[h[2]],int(e.max()),k)); break
        D={}
        for d,ar,p,a_,b_,e,k in R: z=D.setdefault((a_,b_,round(p[0]/1.5),round(p[1]/1.5),round(p[2]/2)),[0,0,9,0,p]); z[0]+=1; z[1]+=ar; z[2]=min(z[2],d); z[3]=max(z[3],e)
        print(t,'places',len(D),'area %.2f'%sum(z[1] for z in D.values()))
        for q,z in sorted(D.items(),key=lambda x:-x[1][1])[:14]: print('   ',q[0],'over',q[1],'at',z[4],'n',z[0],'area %.3f nearest %.4f colour %d'%(z[1],z[2],z[3]))
