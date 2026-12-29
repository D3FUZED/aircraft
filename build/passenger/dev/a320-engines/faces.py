import json,sys
import numpy as np
f=sys.argv[1]; write=len(sys.argv)>2
d=json.load(open(f)); AX=np.array([5.63,1.735])
for eng,levels in d.items():
    for lv,L in enumerate(levels):
        P=np.array(L['p'],float).reshape(-1,3)/1000; N=np.array(L['n'],float).reshape(-1,3)/127
        T=[];K=[]
        for k,l in L['of'].items():
            for i in range(0,len(l),3): T.append(l[i:i+3]);K.append((k,i))
        T=np.array(T); A,B,C=P[T[:,0]],P[T[:,1]],P[T[:,2]]; c=(A+B+C)/3; g=np.cross(B-A,C-A); l=np.linalg.norm(g,axis=1); g=g/np.maximum(l,1e-12)[:,None]
        rv=c[:,:2]-AX; r=np.linalg.norm(rv,axis=1); u=np.column_stack([rv/r[:,None],np.zeros(len(r))]); rad=(g*u).sum(1); vn=N[T].mean(1); agree=(vn*g).sum(1)
        body=np.array([k!='pylon' for k,_ in K]); e1,e2=B-A,C-A
        outer=np.zeros(len(T),bool)
        for t in range(len(T)):
            if not body[t]: continue
            o=c[t]+u[t]*0.004; h=np.cross(u[t],e2); a=(e1*h).sum(1); ok=np.abs(a)>1e-9; fi=np.where(ok,1/np.where(ok,a,1),0); s=o-A; uu=fi*(s*h).sum(1); q=np.cross(s,e1); vv=fi*(q@u[t]); tt=fi*(e2*q).sum(1)
            hit=ok&body&(uu>=0)&(vv>=0)&(uu+vv<=1)&(tt>1e-6); outer[t]=not hit.any()
        for k in L['of']:
            m=np.array([q[0]==k for q in K]); o=m&outer&(np.abs(rad)>.3); i=m&~outer&(np.abs(rad)>.3)
            print(eng,lv,k,'n',m.sum(),'| outermost facing out %.2f in %.2f m2'%(l[o&(rad>0)].sum()/2,l[o&(rad<0)].sum()/2),'| inside facing out %.2f in %.2f'%(l[i&(rad>0)].sum()/2,l[i&(rad<0)].sum()/2),'| normals against winding %.2f m2'%(l[m&(agree<0)].sum()/2), 'z %.2f..%.2f'%(c[m][:,2].min(),c[m][:,2].max()))
