# drawing tools for the E-jet paint sheets: a blank aircraft drawn from its own geometry (doors, windows, joints, engine covers), lettering, and artwork of FlightGear's background aircraft carried over with sharp edges
# sources: full/<type>/tri.npz + layout.json (places), fgdata AI/Aircraft/E70|E90 sheets (GPL v2) for the artwork. Everything else is drawn here.
import sys,os,itertools; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter
from geo import *
SW,SH=4096,2048; F='/usr/share/fonts/'; FONT=dict(inter=F+'opentype/inter/Inter-%s.otf',disp=F+'opentype/inter/InterDisplay-%s.otf',free=F+'truetype/liberation/LiberationSans-%s.ttf')
# place on FlightGear's model -> its picture (1024 wide): side view, px per metre, x at z=0, y at height 0; crown and window heights differ from ours by dy
FGM={'e175':dict(s=30.9,L=(519.72,1054.67),R=(504.03,330.91),dy=.27),'e190':dict(s=27.2,L=(519.35,1030.98),R=(504.44,296.24),dy=.48)}
def smooth(e0,e1,x): t=((x-e0)/(e1-e0)).clip(0,1); return t*t*(3-2*t)
def grownear(a,m,n):
    a=a.copy(); m=m.copy()
    for _ in range(n):
        for dy,dx in ((0,1),(0,-1),(1,0),(-1,0)): q=np.roll(m,(dy,dx),(0,1))&~m; a[q]=np.roll(a,(dy,dx),(0,1))[q]; m|=q
    return a
def spline(P,n=12): # smooth line through points
    P=np.array(P,float); Q=np.concatenate([[2*P[0]-P[1]],P,[2*P[-1]-P[-2]]]); t=np.linspace(0,1,n,endpoint=False)[:,None]; r=[.5*(2*Q[i]+(Q[i+1]-Q[i-1])*t+(2*Q[i-1]-5*Q[i]+4*Q[i+1]-Q[i+2])*t*t+(-Q[i-1]+3*Q[i]-3*Q[i+1]+Q[i+2])*t**3) for i in range(1,len(Q)-2)]; return [tuple(p) for p in np.concatenate(r+[P[-1:]])]
def mark(add,cut,w,h,q=8,S=6): # shapes (lists of smooth pieces, sharp corners between them) -> soft-edged picture 0..1, q pixels a unit
    im=Image.new('L',(w*q*S,h*q*S),0); d=ImageDraw.Draw(im)
    for L,f in((add,255),(cut,0)):
        for sh in L: d.polygon([(x*q*S,y*q*S) for pc in sh for x,y in(spline(pc) if len(pc)>2 else pc)],fill=f)
    return np.asarray(im.resize((w*q,h*q),Image.BOX)).astype('f4')/255
class Sheet:
    def __init__(s,t,lift=.024): # lift: the fin's paint ends this far (m) above the crown, about one texel of the baked picture, so that none of it lands on the crown beside the fin
        s.t=t; s.D,s.L=full(t); ck=W+f'tmp/ejet/lay_{t}.npz'; body=np.array(['nacelle' not in o and 'reverser' not in o and 'winglet' not in o for o in s.D['O']]); s.names=sorted(set(s.D['O'][s.D['main']]))
        if os.path.exists(ck) and os.path.getmtime(ck)>os.path.getmtime(f'{W}full/{t}/tri.npz'): q=np.load(ck); s.X,s.OB,s.ok=q['X'],q['OB'],q['ok']
        else:
            s.X=np.zeros((SH,SW,3),'f4'); s.OB=np.full((SH,SW),-1,'i2'); s.ok=np.zeros((SH,SW),bool)
            for pas in ([o for o in s.names if o.startswith('geardoor')],[o for o in s.names if not o.startswith('geardoor') and 'nacelle' not in o and 'reverser' not in o and 'winglet' not in o]):
                for o in pas:
                    m=(s.D['O']==o)&s.D['main']; X,N=lay(s.D['P'][m],s.D['S'][m],SW,SH); k=~np.isnan(X[...,0]); s.X[k]=X[k]; s.OB[k]=s.names.index(o); s.ok|=k
            np.savez_compressed(ck,X=s.X,OB=s.OB,ok=s.ok)
        # which half of the sheet shows which side: from the picture, not from x (some middle triangles use the other side's half)
        m=s.D['main']&(s.D['K']<2)&np.isin(s.D['O'],['fuselage','fuselage.001','door.l1','door.r1']); c=s.D['S'][m].mean(1); u=s.D['S'][m]; p=s.D['P'][m]; du=(u[:,1]-u[:,0])[:,0]*(p[:,1]-p[:,0])[:,2]+(u[:,2]-u[:,0])[:,0]*(p[:,2]-p[:,0])[:,2]
        uz={}
        for sd,sg in(('L',1),('R',-1)): q=du*sg>1e-9; A=np.stack([p[q][:,:,2].ravel(),p[q][:,:,1].ravel(),np.ones(q.sum()*3)],1); uz[sd]=[np.linalg.lstsq(A,u[q][:,:,i].ravel(),rcond=None)[0] for i in(0,1)]
        s.uz=uz; Y,XX=np.mgrid[0:SH,0:SW]; U=(XX+.5)/SW; U=U.astype('f4'); Vv=(1-(Y+.5)/SH).astype('f4'); e=[sum(np.abs(uz[k][i][0]*s.X[...,2]+uz[k][i][1]*s.X[...,1]+uz[k][i][2]-c) for i,c in((0,U),(1,Vv))) for k in 'LR']; s.left=e[0]<e[1]; del e
        s.z=s.X[...,2]; s.y=s.X[...,1]; s.x=s.X[...,0]; s.sx=np.where(s.left,s.z,-s.z); s.img=np.zeros((SH,SW,3),'f4'); s.gx=XX.astype('f4')/2; s.gy=Y.astype('f4')/2 # gx,gy: pixels of the 2048 picture
        s.tips_=np.zeros((SH,SW),bool)
        for o in('winglet.l','winglet.r'):
            m=(s.D['O']==o)&s.D['main']; X,N=lay(s.D['P'][m],s.D['S'][m],SW,SH); k=~np.isnan(X[...,0])&~s.ok; s.X[k]=X[k]; s.tips_|=k; s.left[k]=o.endswith('l')
        s.z=s.X[...,2]; s.y=s.X[...,1]; s.x=s.X[...,0]; s.sx=np.where(s.left,s.z,-s.z)
        s.doors={d['name']:d for d in s.L['doors']}; s.mpp=1/(abs(uz['L'][0][0])*SW)
        s.fin=np.isin(s.OB,[s.names.index(o) for o in s.names if o in('vstab','rudder')])&(s.y>4.35); n=14
        lab=np.where(s.ok,np.where(s.fin,3,1)+s.left,0).astype('i2')[...,None]; lab=grownear(lab,s.ok,n)[...,0]; new=(lab>0)&~s.ok&~s.tips_; s.fin|=new&(lab>2); s.left=np.where(new,(lab==2)|(lab==4),s.left); s.ok|=new; m=s.ok&~s.fin
        V=1-(Y+.5)/SH
        for part in('body','fin'):
            q=m if part=='body' else s.fin
            for sd in 'LR':
                k=q&(s.left if sd=='L' else ~s.left); A=uz[sd]
                if part=='fin': # the fin has its own scale in the E190 picture
                    tr=s.D['main']&(s.D['O']=='vstab')&(s.D['P'][:,:,1].max(1)>5); pp,ss=s.D['P'][tr],s.D['S'][tr]; r=np.abs(np.abs((ss[:,1]-ss[:,0])[:,0]*(pp[:,2]-pp[:,0])[:,2]-0)); mid=ss.mean(1)[:,0]; side_=(mid>.5) if sd=='L' else (mid<.5); B=np.stack([pp[side_][:,:,2].ravel(),pp[side_][:,:,1].ravel(),np.ones(side_.sum()*3)],1); A=[np.linalg.lstsq(B,ss[side_][:,:,i].ravel(),rcond=None)[0] for i in(0,1)]; print('fin',sd,'fit error',round(max(np.abs(B@A[i]-ss[side_][:,:,i].ravel()).max() for i in(0,1)),5))
                M=np.linalg.inv(np.array([A[0][:2],A[1][:2]])); u=U[k]-A[0][2]; v=V[k]-A[1][2]; s.X[k,2]=M[0,0]*u+M[0,1]*v; s.X[k,1]=M[1,0]*u+M[1,1]*v
        s.z=s.X[...,2]; s.y=s.X[...,1]; s.sx=np.where(s.left,s.z,-s.z)
        # where the fin stands on the body: a line just under the crown (the picture of both lies on top of each other there)
        q=s.D['P'][s.D['main']&np.char.startswith(s.D['O'],'fuselage')]; Zs=np.arange(7.,q[:,:,2].max(),.1); yc=[]
        for z0 in Zs:
            a,b=np.concatenate([q[:,[0,1]],q[:,[1,2]],q[:,[2,0]]]).transpose(1,0,2); m=(a[:,2]-z0)*(b[:,2]-z0)<0; t=(z0-a[m,2])/(b[m,2]-a[m,2]); yc.append((a[m,1]+t*(b[m,1]-a[m,1])).max() if m.any() else np.nan)
        yc=np.array(yc); k=np.nan_to_num(yc)>4.2; v=s.D['P'][s.D['main']&(s.D['O']=='vstab')]; t=np.linspace(0,1,41)[:,None,None]; v=np.concatenate([(v[:,i]*(1-t)+v[:,(i+1)%3]*t).reshape(-1,3) for i in(0,1,2)]); s.fz=float(v[v[:,1]>np.interp(v[:,2],Zs[k],yc[k])-.02][:,2].min()); print('crown',yc[k][::12].round(2),'fin from z',round(s.fz,2))
        yb=np.zeros(s.ok.shape,'f4')
        for sd in 'LR': k2=s.left if sd=='L' else ~s.left; A=uz[sd]; M=np.linalg.inv(np.array([A[0][:2],A[1][:2]])); yb[k2]=(M[1,0]*(U-A[0][2])+M[1,1]*(V-A[1][2]))[k2]
        s.foot=yb-np.interp(s.z,Zs[k],yc[k]).astype('f4')-lift; s.finold=s.fin; s.fin=s.ok&(s.z>s.fz-.04)&(s.foot>-.02)&(s.y>3.5)
    def standing(s,base): # the fin's paint ends smoothly at its foot; base: picture before the fin was painted
        a=(.5+s.foot/s.mpp).clip(0,1)[...,None]; m=s.fin; s.img[m]=base[m]*(1-a[m])+s.img[m]*a[m]
    def put(s,m,c,a=1.):
        c=np.asarray(c,'f4'); 
        if np.isscalar(a): s.img[m]=s.img[m]*(1-a)+c*a
        else: aa=a[m][:,None]; s.img[m]=s.img[m]*(1-aa)+(c if c.ndim==1 else c[m])*aa
    def side(s,sd): return s.ok&(s.left if sd=='L' else ~s.left)
    def line(s,m,d,w,c,a): # d: distance in metres, w: width
        s.put(m&(d<w/2+.02),c,a*(.5+(w/2-d)/s.mpp).clip(0,1))
    # --- artwork of the background aircraft
    def art(s,sd,sheet,box,pal,out,at,scale=1.,where=None,crisp=6,uv=None,pos=None,median=0,disc=0,grey=0):
        """box: part of the sheet (pixels of its 1024 version); pal: colours that occur there; out: the colour we paint for each (None = leave); at: (place in the sheet, (sx,y) on our aircraft)"""
        k=sheet.width/1024; q=[int(round(v*k)) for v in box]; pad=3; a=np.asarray(sheet.crop((q[0]-pad,q[1]-pad,q[2]+pad,q[3]+pad)).convert('RGB')).astype('f4'); P=np.array(pal,'f4'); n=len(P)
        if grey: # thin grey joints of that aircraft across the artwork: filled from around
            i=a.astype('u1'); g=(np.ptp(a,-1)<34)&(a.mean(-1)>45)&(a.mean(-1)<190); g|=np.roll(g,1,1)|np.roll(g,-1,1); a=np.where(g[...,None],np.asarray(Image.fromarray(i).filter(ImageFilter.MedianFilter(grey))).astype('f4'),a)
        if median: a=np.asarray(Image.fromarray(a.astype('u1')).filter(ImageFilter.MedianFilter(median))).astype('f4')
        best=np.full(a.shape[:2],1e9); mem=np.zeros(a.shape[:2]+(n,),'f4')
        for i,j in itertools.combinations(range(n),2):
            d=P[j]-P[i]; t=(((a-P[i])@d)/(d@d)).clip(0,1); r=((a-P[i]-t[...,None]*d)**2).sum(-1); b=r<best-1e-3; best[b]=r[b]; v=np.zeros((b.sum(),n),'f4'); v[:,i]=1-t[b]; v[:,j]=t[b]; mem[b]=v
        h,w=a.shape[:2]; c=max(1,round(crisp/k)); up=np.stack([np.asarray(Image.fromarray(mem[...,i]).resize((w*c,h*c),Image.BICUBIC)) for i in range(n)],-1); lab=up.argmax(-1); b=max(1,int(round(c*k*FGM[s.t]['s']/scale*s.mpp/2))) # half a texel of our sheet
        cov=np.stack([np.asarray(Image.fromarray(((lab==i)*255).astype('u1')).filter(ImageFilter.BoxBlur(b))) for i in range(n)],-1).astype('f4')/255
        ps=FGM[s.t]['s']; m=s.side(sd) if where is None else where; X_,Y_=pos if pos is not None else (s.sx,s.y)
        if uv is not None: U,V=uv[0]*k-q[0]+pad,uv[1]*k-q[1]+pad
        else: (fx,fy),(x0,y0)=at; U=((X_-x0)/scale*ps+fx)*k-q[0]+pad; V=((y0-Y_)/scale*ps+fy)*k-q[1]+pad
        U=U*c-.5; V=V*c-.5; i=np.floor(U).astype('i4'); j=np.floor(V).astype('i4'); e=pad*c; m=m&(i>=e)&(j>=e)&(i<w*c-e)&(j<h*c-e)
        if disc: m&=np.hypot((U+.5)/c-(at[0][0]*k-q[0]+pad),(V+.5)/c-(at[0][1]*k-q[1]+pad))<disc*k # only a round piece
        j,i,g,f=j[m],i[m],(V[m]-j[m])[:,None],(U[m]-i[m])[:,None]; A=(cov[j,i]*(1-f)+cov[j,i+1]*f)*(1-g)+(cov[j+1,i]*(1-f)+cov[j+1,i+1]*f)*g; s.img[m]=sum(A[:,z:z+1]*(s.img[m] if o is None else np.array(o,'f4')) for z,o in enumerate(out))/A.sum(-1,keepdims=True)
    def poly(s,pts,c,where): # filled shape in (z,y) with smooth edges
        X_,Y_=s.z[where],s.y[where]; d=np.full(X_.shape,1e9,'f4'); ins=np.zeros(X_.shape,bool); n=len(pts)
        for i in range(n):
            (ax,ay),(bx,by)=pts[i],pts[(i+1)%n]; ex,ey=bx-ax,by-ay; t=(((X_-ax)*ex+(Y_-ay)*ey)/(ex*ex+ey*ey)).clip(0,1); d=np.minimum(d,np.hypot(X_-ax-t*ex,Y_-ay-t*ey)); q=(ay>Y_)!=(by>Y_)
            if ey: ins^=q&(X_<ax+(Y_-ay)*ex/ey)
        a=(.5+np.where(ins,d,-d)/s.mpp).clip(0,1)[:,None]; s.img[where]=s.img[where]*(1-a)+np.array(c,'f4')*a
    # --- lettering: cap height h in metres; x is the left (or with align 'r' the right) end as seen from that side
    def text(s,sd,t,h,x,y,c,font='inter',st='Bold',align='l',stretch=1.,track=0.,a=1.,where=None):
        Q=200; fo=ImageFont.truetype(FONT[font]%st,Q); H_=-fo.getbbox('H',anchor='ls')[1]; tr=track*Q; w=int(fo.getlength(t)+tr*len(t))+120; im=Image.new('L',(w,int(Q*1.7)),0); d=ImageDraw.Draw(im)
        if tr:
            for i,ch in enumerate(t): d.text((40+fo.getlength(t[:i])+tr*i,int(Q*1.25)),ch,font=fo,fill=255,anchor='ls')
        else: d.text((40,int(Q*1.25)),t,font=fo,fill=255,anchor='ls')
        T=np.asarray(im).astype('f4')/255; k=H_/h; W_=(im.getbbox()[2]-im.getbbox()[0])/k*stretch; x0=x if align=='l' else x-W_ if align=='r' else x-W_/2; m=s.side(sd) if where is None else where
        U=(s.sx-x0)/stretch*k+im.getbbox()[0]; V=(y-s.y)*k+int(Q*1.25); m=m&(U>0)&(V>0)&(U<T.shape[1]-1.01)&(V<T.shape[0]-1.01); u,v=U[m],V[m]; i=u.astype(int); j=v.astype(int); f=u-i; g=v-j; r=(T[j,i]*(1-f)+T[j,i+1]*f)*(1-g)+(T[j+1,i]*(1-f)+T[j+1,i+1]*f)*g
        A=np.zeros(m.shape,'f4'); A[m]=r*a; s.put(m,c,A); return W_
    def stamp(s,sd,T,q,c,at,scale,col,m,mirror=1,pos=None): # own drawn mark: T (0..1, q pixels a unit, unit = pixel of the background picture), c its middle in units; mirrored on the left side
        X_,Y_=pos if pos is not None else (s.sx,s.y); k=FGM[s.t]['s']/scale; X=X_-at[0]; U=((X if sd=='R' or not mirror else -X)*k+c[0])*q-.5; V=((at[1]-Y_)*k+c[1])*q-.5; m=m&(U>=0)&(V>=0)&(U<T.shape[1]-1.01)&(V<T.shape[0]-1.01); u,v=U[m],V[m]; i=u.astype(int); j=v.astype(int); f=u-i; g=v-j; A=np.zeros(m.shape,'f4'); A[m]=(T[j,i]*(1-f)+T[j,i+1]*f)*(1-g)+(T[j+1,i]*(1-f)+T[j+1,i+1]*f)*g; s.put(m,col,A)
    def ring(s,c,r,w,col,m,pos=None): # circle line, sharp
        X_,Y_=pos if pos is not None else (s.sx,s.y); d=np.abs(np.hypot(X_-c[0],Y_-c[1])-r); m=m&(d<w/2+.03); s.put(m,col,(.5+(w/2-d)/s.mpp).clip(0,1))
    def raw(s,sd,sheet,box,at,scale=1.): # small mark with many shades, taken as it is
        k=sheet.width/1024; ps=FGM[s.t]['s']; (fx,fy),(x0,y0)=at; a=np.asarray(sheet).astype('f4'); U=((s.sx-x0)/scale*ps+fx)*k-.5; V=((y0-s.y)/scale*ps+fy)*k-.5; m=s.side(sd)&(U>=box[0]*k)&(U<box[2]*k)&(V>=box[1]*k)&(V<box[3]*k); u,v=U[m],V[m]; i=u.astype(int); j=v.astype(int); f=(u-i)[:,None]; g=(v-j)[:,None]
        s.img[m]*=((a[j,i]*(1-f)+a[j,i+1]*f)*(1-g)+(a[j+1,i]*(1-f)+a[j+1,i+1]*f)*g)/255
    def onengine(s,h): # place on an engine cover seen from outside: (reading direction, height) in metres from the front edge of the cover and its middle
        return (s.gx-903 if h=='R' else s.gx-1065)/175,(190-s.gy)/175,(s.gy<352)&((s.gx>=520)&(s.gx<903) if h=='R' else (s.gx>=1065)&(s.gx<1450))
    def tipmid(s,sd,y): # middle of the wing tip fence at a height
        m=s.tips_&(s.left if sd=='L' else ~s.left)&(np.abs(s.y-y)<.05); z=s.z[m]; return (z.min()+z.max())/2*(1 if sd=='L' else -1),m
    def flag(s,sd,kind,x,y,h,align='l'): # small national flags, drawn
        r=dict(DE=5/3,US=1.9,CA=2,NL=1.5,PL=1.6,FI=18/11,EU=1.5)[kind]; w=h*r; x0=x if align=='l' else x-w; u=(s.sx-x0)/w; v=(y+h-s.y)/h; m=s.side(sd)&(u>=0)&(u<1)&(v>=0)&(v<1)
        if kind=='DE': s.put(m&(v<1/3),(15,15,15)); s.put(m&(v>=1/3)&(v<2/3),(205,20,25)); s.put(m&(v>=2/3),(250,200,20))
        if kind=='PL': s.put(m&(v<.5),(250,250,250)); s.put(m&(v>=.5),(214,24,52)); e=m&((u<.03)|(u>.97)|(v<.05)); s.put(e,(200,202,206))
        if kind=='NL': s.put(m&(v<1/3),(174,28,40)); s.put(m&(v>=1/3)&(v<2/3),(250,250,250)); s.put(m&(v>=2/3),(33,70,139))
        if kind=='FI': s.put(m,(250,250,250)); uu=u if sd=='L' else 1-u; s.put(m&((np.abs(v-.5)<1.5/11)|(np.abs(uu-6.5/18)<1.5/18)),(0,47,108)) # the upright of the cross is nearer to the nose
        if kind=='EU':
            s.put(m,(0,51,153))
            for i in range(12): a=i*np.pi/6; s.put(m&(np.hypot((u-.5)*w-np.cos(a)*h/3,(v-.5)*h-np.sin(a)*h/3)<h*.05),(255,204,0))
        if kind=='US':
            st=np.floor(v*13).astype(int); s.put(m&(st%2==0),(178,34,52)); s.put(m&(st%2==1),(250,250,250)); fl=(sd=='R'); uu=1-u if fl else u; c=m&(uu<.4)&(v<7/13); s.put(c,(40,50,105)); a=(uu/.4*6)%1; b=(v/(7/13)*5)%1; s.put(c&(np.hypot((a-.5)*w*.4/6,(b-.5)*h*7/13/5)<h*.022),(245,245,245))
        return w
    def flag2(s,sd,sheet,box,at): # small flag from the background picture: red and white parts
        return s.art(sd,sheet,box,[(230,230,230),(228,36,44),(250,250,250)],[None,(214,30,40),(250,250,250)],((box[0]+2,box[3]-2),at))
    # --- the fin: our edges and those of the background aircraft (z at height 6 or 7, slope), heights by crown and tip
    FIN=dict(e175=((10.19,.867,6),(14.13,.2335,6),(11.29,.857,7),(14.56,.25,7),(4.64,4.90,.98)),e190=((11.95,.829,6),(16.34,.2225,6),(13.39,.86,7),(16.83,.24,7),(4.60,5.08,.857)))
    def finfg(s,sd,z,y): # our (z,y) -> pixel of the background picture: front edge to front edge, rear edge to rear edge
        a,b,c,d,(y0,y1,k)=s.FIN[s.t]; Y=y1+(y-y0)*k; le=a[0]+(y-a[2])*a[1]; te=b[0]+(y-b[2])*b[1]; LE=c[0]+(Y-c[2])*c[1]; TE=d[0]+(Y-d[2])*d[1]; Z=LE+(z-le)/(te-le)*(TE-LE); q=FGM[s.t]; return q[sd][0]+(Z if sd=='L' else -Z)*q['s'],q[sd][1]-Y*q['s']
    def finpt(s,sd,fx,fy): # pixel of the background picture on the fin -> our (sx,y)
        a,b,c,d,(y0,y1,k)=s.FIN[s.t]; q=FGM[s.t]; Y=(q[sd][1]-fy)/q['s']; Z=(fx-q[sd][0])/q['s']*(1 if sd=='L' else -1); y=y0+(Y-y1)/k; le=a[0]+(y-a[2])*a[1]; te=b[0]+(y-b[2])*b[1]; LE=c[0]+(Y-c[2])*c[1]; TE=d[0]+(Y-d[2])*d[1]; z=le+(Z-LE)/(TE-LE)*(te-le); return (z if sd=='L' else -z),y
    def cockpit(s): # distance to the cockpit glass (its triangles have no picture: they take a dark colour patch of the baked picture)
        d=f'{W}full/{s.t}/body.'; P=np.fromfile(d+'P','<f4').reshape(-1,3); U=np.fromfile(d+'U','<f4').reshape(-1,2); I=np.fromfile(d+'I','<u4').reshape(-1,3); sw=[i for i,c in enumerate(s.L['swatches']) if c==[30,35,42]][0]
        g=((1-U[:,1])*s.L['H']>s.L['H']-16)&(np.floor(U[:,0]*s.L['W']/16)==sw); n0=s.D['P'][s.D['main']][:,:,2].min(); T=P[I[g[I].all(1)]]; T=T[(T[:,:,2].max(1)<n0+4)&(np.abs(T[:,:,1]).min(1)>3)]; m=s.ok&(s.z<n0+4.2)&(s.y>2.8); Q=s.X[m]; r=np.full(len(Q),9.,'f4')
        for A,B,C in T: # distance to a triangle: points spread over it are close enough (5 mm)
            n=max(2,int(max(np.linalg.norm(B-A),np.linalg.norm(C-A),np.linalg.norm(C-B))/.05)); K=np.array([A+(B-A)*i/n+(C-A)*j/n for i in range(n+1) for j in range(n+1-i)]); near=(np.abs(Q[:,2]-(K[:,2].min()+K[:,2].max())/2)<np.ptp(K[:,2])/2+.4)&(np.abs(Q[:,1]-(K[:,1].min()+K[:,1].max())/2)<np.ptp(K[:,1])/2+.4)
            idx=np.nonzero(near)[0]
            for o in range(0,len(idx),20000): ii=idx[o:o+20000]; r[ii]=np.minimum(r[ii],np.sqrt(((Q[ii][:,None]-K[None])**2).sum(-1)).min(1))
        D=np.full(s.ok.shape,9.,'f4'); D[m]=r; print('cockpit glass',len(T),'triangles',T.reshape(-1,3).min(0).round(2),T.reshape(-1,3).max(0).round(2)); return D
    # --- the bare aircraft
    def bare(s,white=(246,247,248),detail=1.):
        s.white=np.array(white,'f4'); s.img[:]=s.white
        return s
    def details(s,windows=1): # joints, hatches, probes, doors, windows
        def ln(m,d,w,a):
            q=m&(d<w/2+.02)&s.ok; al=a*(.5+(w/2-d[q])/s.mpp).clip(0,1); L=s.img[q].mean(-1); c=np.where((L>95)[:,None],s.img[q]*.42+20,s.img[q]*.62+58); s.img[q]=s.img[q]*(1-al[:,None])+c*al[:,None]
        s.ln=ln; t=s.t; z,y=s.z,s.y; fus=s.ok&~s.fin; F_={'e175':([-12.15,-7.35,-2.95,3.3,6.05,9.35],(-2.1,5.25,2.58)),'e190':([-14.65,-10.25,-4.2,2.95,6.05,8.75,12.05],(-2.5,5.45,2.52))}[t]
        for q in F_[0]: ln(fus&(y>.9),np.abs(z-q),.012,.28)
        ln(fus&(z>F_[0][0])&(z<F_[0][-1]),np.abs(y-(3.0 if t=='e175' else 2.95)),.010,.16)
        zc,a,top=F_[1]; e=((z-zc)/a).clip(-1,1); g=1.05+(top-1.05)*np.sqrt(np.maximum(0,1-e**4)); ln(fus&(y>1.3)&(np.abs(e)<1),np.abs(y-g)/np.sqrt(1+(np.gradient(g,axis=1)*0)**2),.014,.42) # edge of the wing fairing
        def box(sd,z0,z1,y0,y1,r=.05,w=.012,al=.45):
            d=np.hypot(np.maximum(np.abs(z-(z0+z1)/2)-(z1-z0)/2+r,0),np.maximum(np.abs(y-(y0+y1)/2)-(y1-y0)/2+r,0))-r; i=(np.abs(z-(z0+z1)/2)<(z1-z0)/2-r)|(np.abs(y-(y0+y1)/2)<(y1-y0)/2-r); d2=np.maximum(np.abs(z-(z0+z1)/2)-(z1-z0)/2,np.abs(y-(y0+y1)/2)-(y1-y0)/2); d=np.where(i,d2,d); ln(s.side(sd)&~s.fin,np.abs(d),w,al)
        n0=float(s.D['P'][s.D['main']][:,:,2].min()); r2=s.doors['L2']['hi'][2]
        box('R',n0+1.55,n0+2.0,1.98,2.3); box('L',n0+1.9,n0+2.35,1.86,2.14); box('L',n0+3.15,n0+3.75,1.52,1.78); box('R',n0+3.3,n0+3.62,1.5,1.74,.03) # nose hatches, ground power
        box('L',r2+1.05,r2+1.5,2.62,2.92); box('R',r2+1.2,r2+1.48,2.78,3.02,.03); box('R',zc-3.4,zc-3.05,1.35,1.6,.03); box('L',zc+.6,zc+1.35,1.15,1.62); box('R',zc+.75,zc+1.5,1.15,1.62) # service panels, air outlets
        for sd in 'LR': # probes
            for dz,yy in((1.62,2.52),(1.95,2.2)): q=s.side(sd)&(np.hypot((z-n0-dz)*.6,y-yy)<.032); s.put(q,(70,72,76))
        # gaps round the passenger doors (exactly on the cut) and the rudder
        for k,d in s.doors.items():
            if d['kind']!='cargo': box('L' if d['side']<0 else 'R',d['lo'][2],d['hi'][2],d['lo'][1],d['hi'][1],.12,.02,.62)
        m=s.D['main']&(s.D['O']=='rudder'); q=s.D['P'][m].reshape(-1,3); Yr=np.arange(q[:,1].min()+.02,q[:,1].max(),.05); T=s.D['P'][m]; zf=[]
        for yy in Yr:
            c=[]
            for tr in T:
                for i,j in((0,1),(1,2),(2,0)):
                    if (tr[i,1]-yy)*(tr[j,1]-yy)<=0 and abs(tr[i,1]-tr[j,1])>1e-6: c.append(tr[i,2]+(tr[j,2]-tr[i,2])*(yy-tr[i,1])/(tr[j,1]-tr[i,1]))
            zf.append(min(c))
        k=np.polyfit(Yr[3:-3],np.array(zf)[3:-3],1); s.hinge=k; f=s.fin&(y>Yr[0])
        ln(f,np.abs(z-np.polyval(k,y))/np.sqrt(1+k[0]**2),.022,.55); ln(s.fin&(z>np.polyval(k,Yr[0])),np.abs(y-Yr[0]-.03),.018,.5)
        if windows: s.windows()
        return s
    def windows(s): # same places and size as bake.py paints them
        for x0,y0,z0,h,l in s.L['panes']:
            r=.075; m=s.side('R' if x0>0 else 'L')&(np.abs(s.z-z0)<.3)&(np.abs(s.y-y0)<.35); d=np.hypot(np.maximum(np.abs(s.z[m]-z0)-(l/2-r-.012),0),np.maximum(np.abs(s.y[m]-y0)-(h/2-r-.012),0))-r
            t2=((.5-(d-.03)/.025).clip(0,1)*.55)[:,None]; t=(.5-d/.025).clip(0,1)[:,None]; a=s.img[m]*(1-t2)+np.array([150,154,160])*t2; s.img[m]=a*(1-t)+np.array([36,42,50])*t
    def tailplate(s,z0,z1,y0,h,c): # bare plate where the tailplane moves
        u=(s.z-z0)/(z1-z0); v=np.abs(2*u-1); dy=s.y-y0-.05*u; F_=1-v**3-(dy/h)**2; d=F_/np.maximum(1e-3,np.hypot(6*v*v/(z1-z0),2*dy/h/h)); m=s.ok&~s.fin&(u>-.05)&(u<1.05)&(d>-.05); s.put(m,c,(.5+d/s.mpp).clip(0,1))
    # --- engine covers and wing tips are drawn in the picture itself (2048 pixels)
    def engines(s,c=None):
        c=s.white if c is None else np.array(c,'f4'); dark=c.mean()<95; ln=c*.62+58 if dark else c*.45+20
        for x0,x1,f in((520,960,1),(1010,1450,-1)): # f: nose to the right / left
            m=(s.gx>=x0)&(s.gx<x1)&(s.gy<352); s.img[m]=c; X=(903-s.gx) if f>0 else (s.gx-1065) # pixels behind the metal lip
            for q,w,a in((0,1.6,.75),(63,1.,.28),(196,1.7,.7),(206,.9,.25)): d=np.abs(X-q); k=m&(d<w+1); al=(a*(w/2+.5-d[k])).clip(0,a)[:,None]; s.img[k]=s.img[k]*(1-al)+ln*al
            def rr(a0,a1,b0,b1,r,w,al_):
                U=np.abs(X-(a0+a1)/2)-(a1-a0)/2+r; V=np.abs(s.gy-(b0+b1)/2)-(b1-b0)/2+r; d=np.abs(np.where((U>0)&(V>0),np.hypot(U,V),np.maximum(U,V))-r); k=m&(d<w+1); al=(al_*(w/2+.5-d[k])).clip(0,al_)[:,None]; s.img[k]=s.img[k]*(1-al)+ln*al
            rr(88,150,226,286,8,1.1,.6); rr(24,46,150,172,4,1.,.45); rr(100,132,130,150,4,1.,.4); rr(226,262,214,262,6,1.,.45)
        lips(s.img,2)
    def tips(s,c=None): # wing tip fences
        c=s.white if c is None else np.array(c,'f4'); s.img[(s.gx>=1455)&(s.gy<365)]=c
    def save(s,name,mask=None):
        a=grownear(s.img,s.ok|((s.gy<365)&(s.gx>500)),14); p=OUT+name; Image.fromarray(a.round().clip(0,255).astype('u1')).save(p); print(p,flush=True); return p
PRO=[(0,118,124,132),(.10,150,156,164),(.24,203,208,214),(.36,240,242,244),(.44,226,229,232),(.50,158,162,167),(.545,96,98,102),(.60,104,104,105),(.72,140,137,133),(.86,164,160,154),(.95,132,130,128),(1,104,104,106)]
def metal(t): p=np.array(PRO); return np.stack([np.interp(t,p[:,0],p[:,i]) for i in(1,2,3)],-1)
def lips(a,k): # polished metal ring at the front of the engine covers, own drawing; a: picture k times 2048 wide
    g=metal(((np.arange(a.shape[0])+.5)/k-44)/286)
    for x0,x1 in((903,985),(985,1065)): i=slice(int(x0*k),int(x1*k)); y=slice(int(24*k),int(350*k)); a[y,i]=g[y][:,None]
    return a
