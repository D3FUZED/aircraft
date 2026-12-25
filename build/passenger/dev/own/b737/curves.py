# The long curves along the body of United (blue line, grey belly) and KLM (blue, dark blue, white), measured in the background aircraft's sheets (fgdata AI/Aircraft/738, 739; GPL v2) and made smooth. y (height) as a function of z (metres from the nose), both in the background aircraft's own metres.
import numpy as np
from PIL import Image
F='/work/originals/flightgear/fgdata/AI/Aircraft/'
img=lambda f:np.asarray(Image.open(F+f).convert('RGB')).astype(float)
Z={'738':lambda px:40.881*(px+.5)/1024-20.571+19.692,'739':lambda px:44.2*(px+.5)/1024-1.0}
Y={'738':lambda py:40.895*(1-(py+.5)/1024)-28.153,'739':lambda py:44.2*(1-(py+.5)/1024)-29.4}
def fit(z,y,n,lo,hi):
    ok=np.ones(len(z),bool); t=lambda z:(np.asarray(z)-lo)/(hi-lo)*2-1
    for _ in range(12): c=np.polynomial.chebyshev.chebfit(t(z[ok]),y[ok],n); r=np.abs(np.polynomial.chebyshev.chebval(t(z),c)-y); s=max(.012,1.4826*np.median(r[ok])*3); ok=r<s
    return lambda q:np.polynomial.chebyshev.chebval(t(np.clip(q,lo,hi)),c),r[ok].max(),ok.mean()
def united(t):
    a=img('738/Textures/UnitedAirlines/738-tex.png' if t=='738' else '739/Textures/UnitedAirlines/73J-tex.png'); r0,r1=(196,300) if t=='738' else (240,330); z,ym,yg=[],[],[]
    b=np.clip((a[...,2]-a[...,0]-20)/140,0,1) # blueness
    for x in range(64 if t=='738' else 70,982 if t=='738' else 984):
        c=b[r0:r1,x]; g=a[r0:r1,x]
        rows=np.nonzero(c>.4)[0]
        if not len(rows): continue
        # lowest narrow blue run
        k=rows[-1]; j=k
        while j>0 and c[j-1]>.08: j-=1
        k2=k
        while k2<len(c)-1 and c[k2+1]>.08: k2+=1
        w=c[j:k2+1].sum()
        if k2-j>6 or w<.8: continue
        m=(np.arange(j,k2+1)*c[j:k2+1]).sum()/w; q=g[k2+1:k2+14].mean(1); e=np.nonzero(np.abs(q-200)<4)[0]
        if not len(e) or e[0]<1 or e[0]>9: continue
        top=q[:e[0]+1]; edge=k2+1+((top-200)/30).clip(0,1).sum()-.5+.0
        z.append(x); ym.append(r0+m); yg.append(r0+edge)
    z=Z[t](np.array(z)); m=Y[t](np.array(ym)-0.); g=Y[t](np.array(yg)); lo,hi=z.min(),z.max(); A=fit(z,m,7,lo,hi); B=fit(z,m-g,3,lo,hi); print('united',t,len(z),'z %.2f..%.2f'%(lo,hi),'rest',round(A[1],3),round(A[2],2),round(B[1],3),round(B[2],2)); return dict(line=A[0],gap=B[0],lo=lo,hi=hi)
def klm():
    a=img('738/Textures/KLM/738-tex.png'); r0,r1=205,285; D=np.array([0,65,130.]); z,p,q=[],[],[]
    dark=np.clip((184-a[...,1])/ (184-60),0,1)*(a[...,2]>90); 
    for x in range(30,975):
        c=dark[r0:r1,x]; u=a[r0:r1,x]; bl=(np.abs(u-[0,184,236]).max(1)<14); wh=np.abs(u-230).max(1)<4; k=np.nonzero(wh)[0]; k=[i for i in k if i>0 and not wh[i-1]]
        if not k: continue
        ok=False
        for e in k:
            s=np.nonzero(bl[:e])[0]
            if len(s) and 2<=e-s[-1]-1<=8 and dark[r0+s[-1]+2:r0+e-1,x].min(initial=1)>.8: ok=True; break
        if not ok: continue
        s=s[-1]; i=np.arange(s+1,e); first=u[s+1]; last=u[e-1]; f1=np.clip((184-first[1])/118,0,1); f2=np.clip((230-last[0])/228,0,1); top=s+.5+(1-f1); bot=e-.5-(1-f2); z.append(x); p.append(r0+top); q.append(r0+bot)
    z=Z['738'](np.array(z)); A,B=[Y['738'](np.array(v)) for v in(p,q)]; lo,hi=z.min(),z.max(); f=fit(z,A,11,lo,hi); g=fit(z,A-B,5,lo,hi); print('klm',len(z),'z %.2f..%.2f'%(lo,hi),'rest',round(f[1],3),round(f[2],2),round(g[1],3),round(g[2],2)); return dict(top=f[0],band=g[0],lo=lo,hi=hi)
if __name__=='__main__':
    for t in('738','739'): r=united(t); s=np.linspace(1,40,14); print(np.round(r['line'](s),2),np.round(r['gap'](s),3))
    r=klm(); s=np.linspace(0,39,14); print(np.round(r['top'](s),2),np.round(r['band'](s),3))
