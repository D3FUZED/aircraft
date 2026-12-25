# United: globe on the fin of the 737-900 background aircraft (fgdata AI/Aircraft/739, GPL v2), left and right side, without the drawn rudder line, three times as large with sharp edges -> cache/united_<L|R>.npy; the blue is brought from violet to United's blue
import sys,os; H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H)
from art_flat import *
from art_alaska import BOX,flip
BLUE=(12,44,146); LIGHT=(88,174,226); WHITE=(230,230,230)
A=np.linalg.solve(np.array([(30,22,163),(90,177,229),(230,230,230)],float),np.array([BLUE,LIGHT,WHITE],float)); tone=lambda c:(c@A).clip(0,255)
if __name__=='__main__':
    a=img('739/Textures/UnitedAirlines/73J-tex.png'); d=img('739/Textures/Default/73J-tex.png'); a=noline(a,d)
    for s,b in BOX.items():
        c=flip(a[b[1]:b[3],b[0]:b[2]],s)[20:200,730:1024]; e=flip(d[b[1]:b[3],b[0]:b[2]],s)[20:200,730:1024]; u=flip(used('b739',-1 if s=='L' else 1)[b[1]:b[3],b[0]:b[2]],s)[20:200,730:1024]
        X,Y=np.meshgrid(np.arange(730,1024),np.arange(20,200)); fin=Y<181; line=(np.abs(e-230).max(2)>3)&(e[...,0]<178); ok=u&~line&fin; ok&=~dil(~u,1); q=dil(np.abs(e-230).max(2)>1,1); lo=np.full(c.shape,999.); hi=np.full(c.shape,-1.)
        for dy in range(-3,4): # where the line was: never darker or lighter than the paint beside it
            for dx in range(-3,4): r=np.roll(c,(dy,dx),(0,1)); g=(np.roll(~q&ok,(dy,dx),(0,1)))[...,None]; lo=np.where(g,np.minimum(lo,r),lo); hi=np.where(g,np.maximum(hi,r),hi)
        f=(q&ok)[...,None]&(hi>=lo); c=np.where(f,np.clip(c,lo,hi),c); Q=close(c,ok,60,6)
        k=3; h,w=ok.shape; up=lambda m,f:np.stack([np.asarray(Image.fromarray(m[...,i].astype('f4'),'F').resize((w*k,h*k),f)) for i in range(3)],2); g=up(Q,Image.BICUBIC); lo=Q.copy(); hi=Q.copy()
        for dy in(-1,0,1):
            for dx in(-1,0,1): r=np.roll(Q,(dy,dx),(0,1)); lo=np.minimum(lo,r); hi=np.maximum(hi,r)
        lo,hi=up(lo,Image.BILINEAR),up(hi,Image.BILINEAR); m=g
        for ax in(0,1): m=sum(np.roll(m,q,ax)*v for q,v in zip(range(-4,5),(1,3,6,9,10,9,6,3,1)))/48
        g=np.clip(g+(g-m)*1.8,lo,hi); g=tone(g); np.save(f'{H}/cache/united_{s}.npy',g.astype('f4')); Image.fromarray(g.astype('u1')).save(f'{H}/cache/united_{s}.png')
