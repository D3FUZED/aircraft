# side.py <out.png> <type/paint> ...: quick look at a finished picture on the aircraft: left side, right side, and both close up at nose and tail. No lights, no shadows.
# side.py --grid <out.png> <type/paint> ...: with the numbers of the descriptions over it, to read a place off: behind L1, up the body, and s and t on the fin
# side.py --roof <out.png> <type/paint> ...: from above and from below, for a shape that goes on over the roof or under the belly
# side.py --round <out.png> <type/paint> ...: both sides, front, rear, above and below on one sheet. Together with --grid for the private aircraft: s and o on wing and tailplane as well
import sys,os,numpy as np; from PIL import Image,ImageDraw
import geom,small; from geom import B,W,HT
from comp import comps
def view(t,img,side,w,z0,z1,y0,y1):
    a,part,c=comps(t); P=a[...,:3]; U=a[...,3:]
    if side in ('above','below'): f=1 if side=='above' else -1; P=np.stack([-P[...,1]*f,P[...,0]*f,P[...,2]],2); side='left' # laid on its side, so that the rest stays the same
    if side in ('front','back'): f=1 if side=='front' else -1; P=np.stack([P[...,2]*f,P[...,1],-P[...,0]*f],2); side='left' # turned: from here on z goes across, from the right wing to the left one
    k=w/(z1-z0); h=int((y1-y0)*k); sg=-1 if side=='left' else 1
    q=np.stack([(P[...,2]-z0)*k if side=='left' else (z1-P[...,2])*k,(y1-P[...,1])*k],2); d=P[...,0]*sg; D=np.full((h,w),-99.,'f4'); X=np.zeros((h,w,3),'f4'); X[:]=(150,172,190); T=np.asarray(img).astype('f4')
    n=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]); n/=np.maximum(1e-9,np.linalg.norm(n,axis=1,keepdims=True)); vis=(n[:,0]*sg>.02); lit=.72+.28*np.clip(n[:,1]*.55+n[:,0]*sg*.75,0,1)
    for i in np.nonzero(vis)[0]:
        p=q[i]; lo=np.floor(p.min(0)).astype(int); hi=np.ceil(p.max(0)).astype(int)
        if hi[0]<0 or hi[1]<0 or lo[0]>=w or lo[1]>=h: continue
        lo=lo.clip(0); hi=np.minimum(hi,[w-1,h-1]); de=(p[1,1]-p[2,1])*(p[0,0]-p[2,0])+(p[2,0]-p[1,0])*(p[0,1]-p[2,1])
        if abs(de)<1e-9: continue
        xx,yy=np.meshgrid(np.arange(lo[0],hi[0]+1),np.arange(lo[1],hi[1]+1)); u=((p[1,1]-p[2,1])*(xx-p[2,0])+(p[2,0]-p[1,0])*(yy-p[2,1]))/de; v=((p[2,1]-p[0,1])*(xx-p[2,0])+(p[0,0]-p[2,0])*(yy-p[2,1]))/de; s=1-u-v; m=(u>=-.001)&(v>=-.001)&(s>=-.001); dd=u*d[i,0]+v*d[i,1]+s*d[i,2]; Y,XX=yy[m],xx[m]; ok=dd[m]>D[Y,XX]; Y,XX=Y[ok],XX[ok]
        D[Y,XX]=dd[m][ok]; tx=(u[m][ok]*U[i,0,0]+v[m][ok]*U[i,1,0]+s[m][ok]*U[i,2,0])*T.shape[1]-.5; ty=(u[m][ok]*U[i,0,1]+v[m][ok]*U[i,1,1]+s[m][ok]*U[i,2,1])*T.shape[0]-.5
        x0=tx.clip(0,T.shape[1]-2).astype(int); y_=ty.clip(0,T.shape[0]-2).astype(int); fx=(tx-x0).clip(0,1)[:,None]; fy=(ty-y_).clip(0,1)[:,None]
        X[Y,XX]=((T[y_,x0]*(1-fx)+T[y_,x0+1]*fx)*(1-fy)+(T[y_+1,x0]*(1-fx)+T[y_+1,x0+1]*fx)*fy)*lit[i]
    return Image.fromarray(X.clip(0,255).astype('u1'))
def grid(im,t,side,z0,z1,y1):
    F=geom.build(t)['frame']; d=ImageDraw.Draw(im); w,h=im.size; k=w/(z1-z0); tilt=-geom.straight(t,np.array([[0,0,1.]]))[0,1]; near=k*F['k']>45 # close up: every line has its number
    at=lambda z,y:((z-z0 if side=='left' else z1-z)*k,(y1-y-tilt*z)*k) # tilt: some aircraft stand a little nose down
    up=lambda v:F['win']+v*((F['crown']-F['win']) if v>0 else (F['win']-F['belly'])); fin=lambda s,q:(lambda y:at(np.polyval(F['le'],y)*(1-s)+np.polyval(F['te'],y)*s,y))(F['crown']+q*(F['fintop']-F['crown']))
    def line(a,b,c,n=None,dx=2): d.line([a,b],fill=c); n and d.text((a[0]+dx,a[1]),n,fill=(0,0,0))
    for i in range(-9,60):
        z=F['L1']+i*F['k']
        if z0<z<min(z1,F['tail']): line(at(z,F['belly']),at(z,up(1.3 if F.get('hump') else 1.1)),(255,225,0) if i%5==0 else (120,130,140),(f'{i}' if i else 'L1') if near or i%5==0 else None)
    for i in range(-5,6): e=[z0,z1] if side=='left' else [z1,z0]; line(at(e[0],up(i/5)),at(e[1],up(i/5)),(255,225,0) if i%5==0 else (120,130,140),f'{i/5:g}' if near or i%5==0 else None)
    for i in range(0,6): line(fin(i/5,1),fin(i/5,0),(0,220,255),f's{i/5:g}' if near else None); line(fin(1,i/5),fin(0,i/5),(0,220,255),f't{i/5:g}' if near else None,4)
    return im
def sheet(t,img,full=1800,lines=False):
    look=view if not lines else lambda t,i,s,w,z0,z1,y0,y1:grid(view(t,i,s,w,z0,z1,y0,y1),t,s,z0,z1,y1)
    M=geom.META[t]; L=M['len']; y0,y1=-.2,M['height']+.4; a=[look(t,img,s,full,M['nose']-.5,M['tail']+.5,y0,y1) for s in ('left','right')]; n=.24*L; w=full//2; cr=M['crown']
    b=[look(t,img,s,w,M['nose']-.3,M['nose']+n+4,0,cr+1.2) for s in ('left','right')]+[look(t,img,s,w,M['tail']-n*1.25,M['tail']+.4,cr*.35,y1) for s in ('left','right')]
    h=sum(i.height for i in a)+b[0].height+b[2].height+30; o=Image.new('RGB',(full,h),(255,255,255)); y=0
    for i in a: o.paste(i,(0,y)); y+=i.height+10
    for i,j in ((0,1),(2,3)): o.paste(b[i],(0,y)); o.paste(b[j],(w,y)); y+=b[i].height+5
    return o
def spread(im,t,s,z0,z1,y1): # s and o on wing and tailplane, seen from above or from below
    F=geom.build(t)['frame']; d=ImageDraw.Draw(im); k=im.size[0]/(z1-z0); f=1 if s=='above' else -1
    for part in ('wing','tailplane'):
        V,le,te=(np.array(q) for q in F['chord'][part]); o=np.linspace(0,1,11); x=V[0]+o*(V[-1]-V[0]); a,b=np.interp(x,V,le),np.interp(x,V,te)
        for w in (-1,1):
            at=lambda z,q:((z-z0)*k,(y1-q*w*f)*k)
            for i in range(11): d.line([at(a[i],x[i]),at(b[i],x[i])],fill=(255,225,0) if i%5==0 else (120,130,140)); i%(2 if part=='wing' else 5)==0 and d.text((at(b[i],x[i])[0]+3,at(b[i],x[i])[1]-5),f'o{o[i]:g}',fill=(0,0,0))
            for q in (0,.25,.5,.75,1): d.line([at(a[i]+(b[i]-a[i])*q,x[i]) for i in range(11)],fill=(0,220,255)); q in ((0,.5,1) if part=='wing' else (0,1)) and d.text(at(a[5]+(b[5]-a[5])*q+.05,x[5]),f's{q:g}',fill=(0,0,0))
    return im
def around(t,img,full=1800,lines=False):
    M=geom.META[t]; z=(M['nose']-.3,M['tail']+.3); h=M['span']/2+.5; y=(-.2,M['height']+.2); w=(full-10)//2; a=[]
    for s,q in (('left',(*z,*y)),('right',(*z,*y)),('front',(-h,h,*y)),('back',(-h,h,*y)),('above',(*z,-h,h)),('below',(*z,-h,h))):
        i=view(t,img,s,w,*q); a.append(i if not lines else grid(i,t,s,*z,y[1]) if s in ('left','right') else spread(i,t,s,*z,h) if s in ('above','below') and t in small.PARTS else i)
    o=Image.new('RGB',(full,sum(a[i].height+10 for i in (0,2,4))),(255,255,255)); y=0
    for i in (0,2,4): o.paste(a[i],(0,y)); o.paste(a[i+1],(w+10,y)); y+=a[i].height+10
    return o
def roof(t,img,full=1800):
    M=geom.META[t]; h=M['span']/2+.5 if t in small.PARTS else 13; a=[view(t,img,s,full,M['nose']-.5,M['tail']+.5,-h,h) for s in ('above','below')]; o=Image.new('RGB',(full,a[0].height*2+10),(255,255,255)); o.paste(a[0],(0,0)); o.paste(a[1],(0,a[0].height+10)); return o
if __name__=='__main__':
    o=[]; lines='--grid' in sys.argv; lines and sys.argv.remove('--grid'); over='--roof' in sys.argv; over and sys.argv.remove('--roof'); whole='--round' in sys.argv; whole and sys.argv.remove('--round')
    for a in sys.argv[2:]: t,n=a.split('/'); f=f'{B}/out/{t}/{n}.webp'; f=f if os.path.exists(f) else f'{geom.A}/{geom.sheet(t)}/{n}.webp'; i=Image.open(f).convert('RGB'); o.append(roof(t,i) if over else around(t,i,lines=lines) if whole else sheet(t,i,lines=lines))
    w=max(i.width for i in o); r=Image.new('RGB',(w,sum(i.height+20 for i in o)),(255,255,255)); y=0
    for i in o: r.paste(i,(0,y)); y+=i.height+20
    r.save(sys.argv[1])
