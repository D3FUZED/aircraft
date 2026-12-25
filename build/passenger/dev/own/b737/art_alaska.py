# Alaska from the 737-900 background aircraft (fgdata AI/Aircraft/739, GPL v2), left and right side: the head on the fin as a large sharp picture (cache/alaska_<L|R>.npy, 3 x the sheet), the waves on the body as smooth curves (cache/alaska_waves.npz)
import sys,os; H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H)
from art_flat import *
PAL=[(230,230,230),(0,65,106),(15,123,182),(70,168,198),(177,215,138),(160,170,180),(255,255,255),(128,167,202)]
BOX={'L':(0,40,1024,316),'R':(0,728,1024,1004)}; ORDER=[0,5,4,3,2,1] # white, grey, green, light blue, blue, dark blue: from the front to the tail
N=np.polynomial.chebyshev
def flip(a,s): return a if s=='L' else a[:,::-1]
if __name__=='__main__':
    a=img('739/Textures/AlaskaAirlines/73J-tex.png'); a=noline(a,img('739/Textures/Default/73J-tex.png')); PTS=[[] for _ in ORDER[1:]]
    for s,b in BOX.items():
        c=flip(a[b[1]:b[3],b[0]:b[2]],s); u=flip(used('b739',-1 if s=='L' else 1)[b[1]:b[3],b[0]:b[2]],s); M,ok=members(c,PAL,16); white=np.abs(c-230).max(2)<=2
        ok&=~((white|(M[...,0]>.02))&~u); K=ok&~dil(~ok&u,1); X,Y=np.meshgrid(np.arange(1024),np.arange(276)) # from here on the nose is left in both; row 0 = row 40 of the left side
        for k in range(1,len(ORDER)): # places where the paint changes from "before k" to "k and after"
            G=M[...,ORDER[:k]].sum(2)+M[...,6]+M[...,7]; r=(Y>150)&(X>580)&(X<870)&~((X>680)&(X<764)&(Y>189)&(Y<209)); i=np.nonzero(K[:,:-1]&K[:,1:]&(G[:,:-1]>=.5)&(G[:,1:]<.5)&r[:,:-1]); f=(G[i]-.5)/(G[i]-G[i[0],i[1]+1]); PTS[k-1].append(np.stack([i[1]+f,i[0]*1.],1))
            i=np.nonzero(K[:-1]&K[1:]&(G[:-1]>=.5)&(G[1:]<.5)&r[:-1]); f=(G[i]-.5)/(G[i]-G[i[0]+1,i[1]]); PTS[k-1].append(np.stack([i[1]*1.,i[0]+f],1))
        Q=close(M,K); I=cut(Q,PAL); np.save(f'{H}/cache/alaska_{s}.npy',I.astype('f4')); Image.fromarray(I.clip(0,255).astype('u1')).save(f'{H}/cache/alaska_{s}.png')
    R={}
    for k,p in enumerate(PTS):
        p=np.concatenate(p); p=p[p[:,0]-p[:,1]<=(658,658,657,678,700)[k]]; t=p[:,0]-p[:,1]; n=p[:,0]+p[:,1]; o=np.argsort(t); t,n=t[o],n[o]; lo,hi=t[0],t[-1]; w=lambda t:(t-lo)/(hi-lo)*2-1; g=np.ones(len(t),bool)
        # n(t): t runs along the wave (up and back), n across it
        for _ in range(15): C=N.chebfit(w(t[g]),n[g],12); r=np.abs(N.chebval(w(t),C)-n); g=r<max(.25,3*1.4826*np.median(r[g]))
        print('wave',k,len(t),'t %.0f..%.0f'%(lo,hi),'rest',r[g].max().round(2),g.mean().round(2),'least gap ok',np.diff(t[g]).max().round(1)); R[f'c{k}']=C; R[f'r{k}']=np.array([lo,hi])
    np.savez(f'{H}/cache/alaska_waves.npz',**R)
