# sheet.py <300|200> [livery ...] : one flat picture per airline for the sheet of prep.py
# AirFrance and white: from the 777-VMD's own pictures. The others: from FlightGear's background 777 (a side projection, 13.7 px per metre), its windows and doors
# taken out, enlarged four times with sharp edges, laid over the white 777-VMD paint so that panel lines, door signs and engine markings stay.
import sys,json,math,pickle,os; import numpy as np
from PIL import Image, ImageFilter, ImageDraw; Image.MAX_IMAGE_PIXELS=None
HD='/work/w4/dev/b77w/'; v=sys.argv[1]; J=json.load(open(HD+v+'.json')); SW,SH=4096,J['SHH']; PX=J['PX']
SRC='/work/originals/franck-vmd/boeing-777-flightgear/777-VMD/Models/Liveries-%sER/'%v; AI='/work/originals/flightgear/fgdata/AI/Aircraft/777/Textures/'
RAD=3.1; ROW,HB,FW,EW,EH,X0=(J[k] for k in('ROW','HB','FW','EW','EH','X0'))
# where the door panels of the source are, so that their signs can be drawn into the closed skin
sys.path.insert(0,HD); from lib import *; O,_=parse('/work/originals/franck-vmd/boeing-777-flightgear/777-VMD/Models/Liveries-%s.ac'%({'300':'300ER/777-300','200':'200ER/777-200'}[v])); by={o['name']:o for o in O}
sys.path.insert(0,HD); T=pickle.load(open(HD+v+'.pkl','rb')); WARP=json.load(open(HD+'warp%s.json'%v)); warp=lambda x: np.interp(np.asarray(x)-X0,WARP[0],WARP[1])+X0
mz=json.load(open(HD+'warp%s.json'%v))[2]; mid=lambda x: np.interp(np.asarray(x)-X0,mz[0],mz[1])
TX={}
def tex(n,red=2):
    if (n,red) not in TX:
        im=Image.open(SRC+n).convert('RGB'); im=im.reduce(red) if red>1 and im.width>2048 else im; TX[(n,red)]=np.asarray(im).astype('f4')
    return TX[(n,red)]
def bil(a,u,w): # u,w in 0..1, w up
    h,W=a.shape[:2]; x=(np.asarray(u)%1.0000001*W-.5).clip(0,W-1.01); y=((1-np.asarray(w)%1.0000001)*h-.5).clip(0,h-1.01); i,j=x.astype(int),y.astype(int); fx,fy=(x-i)[...,None],(y-j)[...,None]
    return (a[j,i]*(1-fx)+a[j,i+1]*fx)*(1-fy)+(a[j+1,i]*(1-fx)+a[j+1,i+1]*fx)*fy
def tri(p): # texels inside a triangle of sheet points
    p=np.array(p,float)-.5; lo=np.floor(p.min(0)-.6).astype(int).clip(0); hi=np.ceil(p.max(0)+.6).astype(int); hi=np.minimum(hi,[SW-1,SH-1])
    if (hi<lo).any(): return None
    X,Y=np.meshgrid(np.arange(lo[0],hi[0]+1),np.arange(lo[1],hi[1]+1)); d=(p[1,1]-p[2,1])*(p[0,0]-p[2,0])+(p[2,0]-p[1,0])*(p[0,1]-p[2,1])
    if abs(d)<1e-7: return None
    a=((p[1,1]-p[2,1])*(X-p[2,0])+(p[2,0]-p[1,0])*(Y-p[2,1]))/d; b=((p[2,1]-p[0,1])*(X-p[2,0])+(p[0,0]-p[2,0])*(Y-p[2,1]))/d; c=1-a-b; e=.75/max(1,math.sqrt(abs(d))); m=(a>=-e)&(b>=-e)&(c>=-e)
    return Y[m],X[m],a[m],b[m],c[m]
PAN=[] # door panels: middle in metres from the nose (source), half width, bottom, top, side
def base(blank): # the 777-VMD paint, unrolled
    im=np.full((SH,SW,3),255,'f4'); ok=np.zeros((SH,SW),bool); sw=lambda n: n.replace('AFR1.png','AFR1blanc.png').replace('AFR4.png','AFR4blanc.png').replace('AFR5.png','AFR5blanc.png') if blank else n
    for uvp,t,suv,pos,cls in T:
        if not t: continue
        r=tri(uvp)
        if r is None: continue
        y,x,a,b,c=r; u=a*suv[0][0]+b*suv[1][0]+c*suv[2][0]; w=a*suv[0][1]+b*suv[1][1]+c*suv[2][1]; n=~ok[y,x]|True; im[y,x]=bil(tex(sw(t)),u,w); ok[y,x]=True
    # door panels
    for n in ['entry%d%s'%(i,s) for i in(1,2,3,4,5) for s in 'lr']+['entry5r.001']:
        o=by.get(n)
        if not o or (n=='entry5r' and (v=='200' or 'entry5r.001' in by)): continue
        for c in groups(o,True):
            lo,hi,_,_=box(o,c)
            if not(15<len(c) and hi[0]-lo[0]>1.1 and hi[2]-lo[2]>1.9): continue
            if len(c)<60 or len(c)>140: continue
            sd=-1 if lo[1]+hi[1]<0 else 1; PAN.append(((lo[0]+hi[0])/2-X0,(hi[0]-lo[0])/2,lo[2],hi[2],sd))
            for sf in c:
                P=[(o['V'][q[0]][0],-o['V'][q[0]][2],o['V'][q[0]][1],q[1],q[2]) for q in sf[2]]; nn=np.cross(np.subtract(P[1][:3],P[0][:3]),np.subtract(P[2][:3],P[0][:3])) if len(P)>2 else [0,0,0]
                if nn[1]*sd<=0 or abs(nn[1])<.5*np.linalg.norm(nn): continue
                U=[]
                for p in P: rr=math.atan2(p[1]*sd,-(p[2]-float(mid(p[0])))); U.append(((float(warp(p[0]))-X0)*PX+6,(0 if sd<0 else ROW)+8+(math.pi-rr)*RAD*PX))
                for k in range(1,len(P)-1):
                    r=tri([U[0],U[k],U[k+1]])
                    if r is None: continue
                    y,x,a,b,c_=r; t=o['tex'].split('/')[-1]; t='AFR4.png' if t=='AFR1rac.png' and blank else t; im[y,x]=bil(tex(sw(t),8),a*P[0][3]+b*P[k][3]+c_*P[k+1][3],a*P[0][4]+b*P[k][4]+c_*P[k+1][4]); ok[y,x]=True
    return im,ok
def spread(im,ok,n=0): # fill what has no paint from its surroundings: averages of ever larger squares
    c,w=im.astype('f4').copy(),ok.astype('f4'); c[~ok]=0; L=[]
    while max(w.shape)>2:
        L.append((c,w)); h_,w_=w.shape; c=np.pad(c,((0,h_&1),(0,w_&1),(0,0)),mode='edge'); q=np.pad(w,((0,h_&1),(0,w_&1))); S=lambda a:a[::2,::2]+a[1::2,::2]+a[::2,1::2]+a[1::2,1::2]; t=S(q); c=S(c*q[...,None])/np.maximum(t,1e-6)[...,None]; w=np.minimum(t,1)
    for a,q in L[::-1]:
        u=np.asarray([np.asarray(Image.fromarray(c[...,k]).resize((q.shape[1]+(q.shape[1]&1),q.shape[0]+(q.shape[0]&1)),Image.BILINEAR)) for k in range(3)]).transpose(1,2,0)[:q.shape[0],:q.shape[1]]; c=a*q[...,None]+u*(1-q)[...,None]
    return c
def rows_fill(im,ok): # along the rows, between the nearest good texels; also gives the width of the gap and the step across it
    n=im.shape[1]; i=np.arange(n)[None]; L=np.maximum.accumulate(np.where(ok,i,-1),1); Q=np.minimum.accumulate(np.where(ok,i,n)[:,::-1],1)[:,::-1]; out=im.copy(); y,x=np.nonzero(~ok); l,q=L[y,x],Q[y,x]; nl,nq=l<0,q>=n
    l2=np.where(nl,q,l); q2=np.where(nq,l,q); g=~(nl&nq); y,x,l2,q2=y[g],x[g],l2[g],q2[g]; t=np.where(q2>l2,(x-l2)/np.maximum(q2-l2,1),0)[:,None]; out[y,x]=im[y,l2]*(1-t)+im[y,q2]*t
    gap=np.full(ok.shape,9e9); gap[y,x]=np.where(q2>l2,q2-l2,9e8); st=np.zeros(ok.shape); st[y,x]=np.abs(im[y,l2]-im[y,q2]).max(1); return out,gap,st
def fill2(im,ok,across=None,down=None): # across the narrower direction, unless the colours differ there and agree in the other one
    h,gh,sh=rows_fill(im,ok); v_,gv,sv=rows_fill(im.transpose(1,0,2),ok.T); v_=v_.transpose(1,0,2); gv=gv.T; sv=sv.T
    u=np.where((sv>40)!=(sh>40),sv>40,gh<=gv)
    if across is not None: u|=across
    if down is not None: u&=~down
    o=np.where(u[...,None],h,v_); both=(sv>40)&(sh>40)&~ok
    if both.any() and across is not None and down is None: o=np.where(both[...,None],spread(im,ok),o)
    o[ok]=im[ok]; return o
def pos(): # position of every texel of the sheet
    Y,X=np.mgrid[0:SH,0:SW]; x=(X+.5-6)/PX+X0; P=np.zeros((SH,SW,3),'f4'); kind=np.zeros((SH,SW),'i1')
    for i,sd in ((0,-1),(1,1)):
        m=(Y>=i*ROW)&(Y<(i+1)*ROW); r=math.pi-(Y+.5-8-i*ROW)/PX/RAD; P[...,0][m]=x[m]; P[...,1][m]=(sd*RAD*np.sin(r))[m]; P[...,2][m]=(-RAD*np.cos(r))[m]; kind[m]=1 # height on the round body; tail and nose are corrected below
    return P,kind,X,Y
def dil(m,n=1):
    for _ in range(n): m=m|np.roll(m,1,0)|np.roll(m,-1,0)|np.roll(m,1,1)|np.roll(m,-1,1)
    return m
TT={'300':'77W','200':'77L'}[v]; k_,uL,vL,uR,vR,LN={'300':(.01333,.5087,.7205,.4911,-.0081,37.15),'200':(.01539,.5043,.7035,.4955,-.0209,31.77)}[v]
TITLE={'BritishAirways':(8.3,20.2,-1.1,.2),'Turkish':(8.6,25.0,.85,2.5),'Emirates':(8.0,24.2,-1.0,2.4)} if v=='300' else {'BritishAirways':(7.9,19.6,-1.1,.2)}
HT=(49.9,53.6) if v=='300' else (39.7,43.3)
CR=([0,1.2,4.2,8,LN*2-16,LN*2-1.5],[6.2,6.6,8.2,8.62,8.62,7.55]) # top of the background aircraft
ACT={'300':([0,6.8,17.1,32.68,46.58,59.64,72.6],[0,6.8,17.1,32.9,46.45,59.64,73.0]),'200':J.get('act') or ([0,1],[0,1])}[v] # our metres from the nose -> theirs
def clean(name):
    f=lambda n: np.asarray(Image.open(AI+n+'/%s-tex.png'%TT).convert('RGB')).astype('f4'); a,d=f(name),f('Default'); H,W=a.shape[:2]; yy=np.arange(H)[:,None]; z=lambda v0:((1-(yy+.5)/H)-v0)/k_-5.73
    strip=np.zeros((H,W),bool); band=strip.copy()
    for v0 in (vL,vR): zz=np.broadcast_to(z(v0),(H,W)); strip|=(zz>-3.9)&(zz<13.5); band|=(zz>.28)&(zz<.90)
    dm=(np.abs(d-230).max(2)>7)&strip; m=dil(dm,1); core=dm&band&(d.mean(2)<150); flat=np.zeros((H,W),bool); xx=(np.arange(W)+.5)/W
    for v0,u0,sg in ((vL,uL,1),(vR,uR,-1)):
        zz=z(v0)[:,0]; r=np.nonzero((zz>.10)&(zz<1.05))[0]; r0,r1=r[0],r[-1]+1; c=core[r0:r1].any(0); sx=(xx-u0)/k_*sg+LN; door=np.min([abs(sx-q) for q in ACT[1][1:-1]],0)<.75; x=0
        while x<W: # which windows of the plain aircraft does this airline have?
            if not c[x] or door[x]: x+=1; continue
            e=x
            while e<W and c[e]: e+=1
            q=core[r0:r1,x:e]
            if np.median(np.abs(a-d).max(2)[r0:r1,x:e][q])>=60: m[r0:r1,max(0,x-1):e+1]=False
            else: flat[r0:r1,max(0,x-1):e+1]=True
            x=e
        if name=='BritishAirways': # blue dots behind the doors; the thin line of the freight hatch runs through the name: not taken out there
            if sg>0:
                for q in (7.5,17.95): t=(np.abs(sx-q)<.38)[None]&(z(v0)>.12)&(z(v0)<.86)&(a[...,2]>a[...,0]+20); t=dil(t,1); m|=t; flat|=t
            else: q=((sx>8)&(sx<15.4))[None]&(z(v0)>-1.15)&(z(v0)<.02)&(np.abs(d-230).max(2)<60); m&=~q; lt=q&dil(np.abs(d-230).max(2)>2)&(a.min(2)>165); a=a.copy(); a[lt]=230
        if v=='200': # some airlines have windows here that the plain aircraft lacks
            zb=(zz>.05)&(zz<1.1); q=(a.mean(2)<125)&(np.ptp(a,axis=2)<45)&zb[:,None]&~door[None]&~m; c2=q[r0:r1].sum(0)>=3; x=0
            while x<W:
                if not c2[x]: x+=1; continue
                e=x
                while e<W and c2[e]: e+=1
                if e-x<=8: t=np.zeros_like(m); t[r0-1:r1+1,max(0,x-2):e+2]=True; m|=t; flat|=t; print('  extra window',name,sg,round(float(sx[x]),1))
                x=e
        if name=='KLM': # corner marks under the doors
            for q in ACT[1][1:-1]: t=(np.abs(sx+.15-q)<1.45)[None]&(z(v0)>-1.75)&(z(v0)<-.70); m|=t; flat|=t
        for t,f,s0,s1,z0,z1,col in TXT.get(name,()): q=((sx>s0-.25)&(sx<s1+.25))[None]&(z(v0)>z0-.12)&(z(v0)<z1+.12)&(np.abs(a-np.median(a,axis=1,keepdims=True)).max(2)>0); m|=q; flat&=~q
        if sg<0: # the hatch of the background aircraft is narrower for some airlines
            q=((sx>HT[0])&(sx<HT[1]))[None]&(z(v0)>-3.0)&(z(v0)<-.5); w=np.nonzero(q.any(0))[0]; md=np.median(a[:,w[0]:w[-1]+1],1)[:,None]; e=dil(q&(np.abs(a-md).max(2)>9)&(np.ptp(a,axis=2)<40),1)&q; m|=e; flat|=e
    ok=~m
    if name in TITLE: # the two sides carry the same word in other places: what a window or a door frame hides here is free there
        s0,s1,z0,z1=TITLE[name]; px=lambda q,u0,sg: int(((q-LN)*k_*sg+u0)*W); py=lambda q,v0: int((1-(k_*(q+5.73)+v0))*H); x0,x1,y0,y1=px(s0,uL,1),px(s1,uL,1)+1,py(z1,vL),py(z0,vL)+1; L=(slice(y0,y1),slice(x0,x1)); best=(9e9,0,0); bg=np.median(a[L].reshape(-1,3),0); ink=np.abs(a[L]-bg).max(2)>25
        dy0=round((vL-vR)*H)
        for dy in (dy0-1,dy0,dy0+1):
            for dx in range(px(s1,uR,-1)-40-x0,px(s1,uR,-1)+40-x0):
                Q=(slice(y0+dy,y1+dy),slice(x0+dx,x1+dx))
                if Q[1].start<0 or Q[1].stop>W: continue
                g=ok[L]&ok[Q]&(ink|(np.abs(a[Q]-bg).max(2)>25)); best=min(best,(float(np.abs(a[L]-a[Q]).max(2)[g].mean()),dx,dy))
        print('  same word on the other side: difference %.1f at %d %d'%best)
        if best[0]<45: Q=(slice(y0+best[2],y1+best[2]),slice(x0+best[1],x1+best[1])); la,ra,lk,rk=a[L].copy(),a[Q].copy(),ok[L].copy(),ok[Q].copy(); a=a.copy(); i=~lk&rk; a[L]=np.where(i[...,None],ra,la); i2=~rk&lk; a[Q]=np.where(i2[...,None],la,ra); ok[L]|=i; ok[Q]|=i2
    b=fill2(a,ok,None if name=='Emirates' else flat,flat if name=='Emirates' else None)
    I=Image.fromarray(b.clip(0,255).astype('u1')); up=np.asarray(I.resize((W*4,H*4),Image.BICUBIC)).astype('f4') # four times larger, edges made sharp again
    U=Image.fromarray(up.astype('u1')); mn=np.asarray(U.filter(ImageFilter.MinFilter(7))).astype('f4'); mx=np.asarray(U.filter(ImageFilter.MaxFilter(7))).astype('f4'); t=(up-mn)/np.maximum(mx-mn,1); t=((t-.5)*2.4+.5).clip(0,1); t=t*t*(3-2*t); r=np.where(mx-mn>10,mn+(mx-mn)*t,up)
    lo=r.min(2,keepdims=True); g=((lo-150)/70).clip(0,1); return r*(1+g*(250/230-1)),b
def positions():
    P=np.zeros((SH,SW,3),'f4'); K=np.zeros((SH,SW),'i1'); 
    for uvp,t,suv,pos,cls in T:
        r=tri(uvp)
        if r is None: continue
        y,x,a,b,c=r; p=np.array(pos,'f4'); P[y,x]=a[:,None]*p[0]+b[:,None]*p[1]+c[:,None]*p[2]; K[y,x]={'body':1,'fin':2,'eng':3}[cls]
    return P,K
def united(): # the letters drawn anew as shapes, 200 px per metre, measured on the background picture (there the windows run through them)
    q=200; w,h=int(14.34*q),int(1.66*q); I=Image.new('L',(w,h),0); d=ImageDraw.Draw(I); X=lambda x:(x-9.84)*q; b=lambda x0,x1,y0,y1:d.rectangle([X(x0),y0*q,X(x1),y1*q],fill=255); t=.51; g=.36
    b(9.84,11.76,0,.80); d.ellipse([X(9.84),0,X(11.76),h-1],fill=255); d.rectangle([X(9.84+t),0,X(11.76-t),.80*q],fill=0); d.ellipse([X(9.84+t),.36*q,X(11.76-t),h-1-g*q],fill=0)
    b(12.70,12.70+t-.04,0,2); b(14.58-t+.04,14.58,0,2); d.polygon([(X(12.70),0),(X(13.17),0),(X(14.58),h),(X(14.10),h)],fill=255); b(15.68,16.18,0,2); b(17.02,18.84,0,g); b(17.67,18.18,0,2)
    b(19.66,20.17,0,2); b(19.66,21.32,0,g); b(19.66,21.12,.66,.96); b(19.66,21.32,1.66-g,1.66)
    d.rounded_rectangle([X(22.22),0,X(24.18),h-1],.83*q,fill=255); b(22.22,23.0,0,2); d.rounded_rectangle([X(22.22+t),g*q,X(24.18-t),h-1-g*q],.46*q,fill=0); d.rectangle([X(22.22+t),g*q,X(23.0),h-1-g*q],fill=0)
    return np.asarray(I).astype('f4')[...,None]/255,9.84,.10,14.34,1.66,(28,20,160),1.76
CB,BI='/usr/share/fonts/truetype/crosextra/Carlito-Bold.ttf','/usr/share/fonts/truetype/crosextra/Carlito-BoldItalic.ttf'
TXT={'KLM':[('Royal Dutch Airlines',CB,9.62,12.86,-1.20,-.90,(0,52,110)),('The Flying Dutchman',CB,53.5,56.1,-1.17,-.94,(0,52,110)),('BOEING 777',BI,60.48,62.35,.80,.98,(0,46,102))],'BritishAirways':[('BOEING 777',BI,60.48,62.5,-1.18,-.95,(8,46,108))]} if v=='300' else {'BritishAirways':[('G-YMMG',CB,46.2,47.96,-1.32,-.99,(0,36,100))],'KLM':[('Royal Dutch Airlines',CB,9.90,12.77,-1.20,-.93,(0,52,110)),('The Flying Dutchman',CB,43.47,46.09,-1.17,-.94,(0,52,110)),('BOEING 777',BI,50.4,52.2,.77,.95,(0,46,102))]} # small lettering that the background picture cannot hold: words, font, metres from the nose, height from the axis
def words(t,f):
    from PIL import ImageFont; q=ImageFont.truetype(f,96); b=q.getbbox(t); I=Image.new('L',(b[2]-b[0]+4,b[3]-b[1]+4),0); ImageDraw.Draw(I).text((2-b[0],2-b[1]),t,font=q,fill=255); return np.asarray(I).astype('f4')[...,None]/255
def livery(name,P,K,only=None): # colours of the background aircraft on our sheet; 255 = nothing
    up,_=clean(name); out=np.full((SH,SW,3),255,'f4')
    for kd in (1,2,3):
        if only and kd not in only: continue
        m=K==kd; x,y,z=P[m].T
        if kd<3:
            s=(np.interp(x-X0,WARP[0],WARP[1]) if kd==1 else x-X0+J['dt']); xa=np.minimum(np.interp(s,*ACT),99 if name!='UnitedAirlines' or kd==2 else 68.0 if v=='300' else 57.9)-LN; za=z+5.73+(0 if kd==1 else (z-2.4)*.013); l=y<0; Y=np.nonzero(m); za=za-(np.maximum(0,mid(x)-mid(X0+(68.8 if v=='300' else 58.63))) if kd==1 and name=='UnitedAirlines' else 0); za=np.clip(za,2.66,np.interp(s,CR[0],CR[1])) if kd==1 else za; l=(Y[0]<ROW) if kd==1 else (Y[1]<FW)
            u=np.where(l,k_*xa+uL,-k_*xa+uR); w=k_*za+np.where(l,vL,vR)
        else:
            xa=-11.60+(x+5.31)/5.62*5.33; za=z+5.73; Y,X=np.nonzero(m); q=((X-2*FW-8)//EW)+2*((Y-HB-4)//EH); u=np.where((q==0)|(q==2),.02745*xa+.7978,-.02745*xa+.0870); w=.02747*za+np.where(q<2,.2665,.1365)
        out[m]=bil(up,u.clip(.002,.998),w.clip(.002,.998))
        for t,f,s0,s1,z0,z1,col in TXT.get(name,()) if kd==1 else ():
            L=words(t,f); a=np.where(l,s-s0,s1-s)/(s1-s0); h=(z-z0)/(z1-z0); i=(a>0)&(a<1)&(h>0)&(h<1); c=out[m]; q=bil(L,a[i].clip(0,.9999),h[i].clip(.0001,.9999)); c[i]=c[i]*(1-q)+np.array(col)*q; out[m]=c
        if kd==1 and name=='UnitedAirlines':
            L,x0,z0,wd,ht,col,_=united(); a=np.where(l,s-x0,24.18-s); cl=(a>-.45)&(a<wd+.45)&(z>z0-(.12 if v=='300' else .34))&(z<z0+ht+.15)|(a>-2.4)&(a<wd+1.8)&(z>.1)&(z<1.0); c=out[m]; c[cl]=250; i=(a>0)&(a<wd)&(z>z0)&(z<z0+ht); k=bil(L,(a[i]/wd).clip(0,.9999),((z[i]-z0)/ht).clip(.0001,.9999)); c[i]=250*(1-k)+np.array(col)*k; out[m]=c
    return out
def edge(im,K): # the leading edge of the fin: colour of the paint just behind it instead of torn bits
    for o in (0,FW):
        q=K[HB:,o:o+FW]==2
        for y in np.nonzero(q.sum(1)>40)[0]: x=int(np.argmax(q[y]))+o; im[HB+y,max(o,x-6):x+11]=np.median(im[HB+y,x+12:x+22],0)
def rect(s0,s1,z0,z1,sd): # sheet box of a place on the body: metres from the nose (source), height from the axis
    r=lambda z: (math.pi-math.acos(max(-1,min(1,-z/RAD))))*RAD*PX; ys=sorted((r(z0),r(z1))); o=(0 if sd<0 else ROW)+8; xs=[(float(warp(s+X0))-X0)*PX+6 for s in(s0,s1)]; return int(xs[0]),int(o+ys[0]),int(xs[1])+1,int(o+ys[1])+1

DR={'300':[(-24.38,-22.87),(-13.79,-12.30),(1.87,3.13),(16.02,17.28),(29.01,30.48)],'200':J.get('doors') or []}[v]
def where(P,K): # side, metres from the nose in the source, height from the axis
    Y=np.mgrid[0:SH,0:SW][0]; return np.where(Y<ROW,-1,1)*(K==1),P[...,0]-X0,P[...,2]
def tidy(im,ok,P,K): # door frames become skin again, the outflow valves get a plain cover, the brown tail end gets the colour of the skin, door windows become dark
    ok=ok.copy(); win=[]; ac=np.zeros_like(ok); dn=ac.copy(); sd,S,Z=where(P,K); body=sd!=0; im=spread(im,ok&~(dil(~ok&body,5)&body&(S>8)&(S<62))); ok[:]=True; lo,hi=im.min(2),im.max(2); navy=(im[...,2]>im[...,0]+15)&(lo<70); grey=(hi-lo<14)&(hi<247)&(lo>110); dark=hi<90
    for a,b in DR:
        for side in (-1,1):
            q=[p for p in PAN if p[4]==side and a-X0-.5<p[0]<b-X0+.5]; c,h,z0,z1=q[0][:4] if q else ((a+b)/2-X0,.55,-.46,1.62); win.append((c+.375,.665,side))
            me=sd==side; box_=lambda g:me&(abs(S-c)<h+g)&(Z>z0-g)&(Z<z1+g); ring=box_(.08)&~box_(-.145); ac|=ring&(Z>z0+.145)&(Z<z1-.145); dn|=ring&(abs(S-c)<h-.145); ok&=~ring
            q=me&(abs(S-c)<h+.35)&(Z<z0+.05)&(Z>z0-.5); ok&=~(q&dil(q&((hi<150)&(hi-lo<40)),3))
            if a==DR[-1][0]: # the last door has gaps in its signs: they come from the second one
                q=me&(abs(S-c)<h-.145)&(Z>z0+.145)&(Z<z1-.145); c2=[p for p in PAN if p[4]==side and 14<p[0]<20][0][0]; y,x=np.nonzero(q); zz=Z[q]; x2=x-(c-c2)*(1 if v=='300' else 1)*PX+((float(warp(c+X0))-c)-(float(warp(c2+X0))-c2))*-PX; y2=(0 if side<0 else ROW)+8+(math.pi-np.arccos((-zz/RAD).clip(-1,1)))*RAD*PX; t=im[y2.round().astype(int).clip(0,SH-1),x2.round().astype(int).clip(0,SW-1)]; t[zz>1.2]=250; im[y,x]=t; ok[y,x]=True
    for s0,s1,z0,z1 in VAL:
        q=body&(S>s0-.4)&(S<s1+.4)&(Z>z1-.7)&(Z<z0+.5); ok&=~(q&(dil(dark&q,3)|((S>s0)&(S<s1)&(Z>z1)&(Z<z0))))
    a,b=J['rat']; q=(sd==1)&(S>a)&(S<b)&(Z<-1.6); ok&=~(q&dil(q&(dark|(im[...,0]>im[...,2]+40)|(hi<200)),4))
    if v=='200': # two placards are black holes in this picture
        q=np.zeros_like(ok)
        for o in (0,ROW): q[o+328:o+368,976:1060]=True
        ok&=~(q&dil(q&((hi<110)|(im[...,0]>im[...,2]+30)),3))
    im=fill2(im,ok,ac,dn); e=body&(S>TA)&(S<TAIL)
    for y in np.nonzero(e.any(1))[0]: x=np.nonzero(e[y])[0]; im[y,x]=np.median(im[y,max(0,x[0]-9):max(1,x[0]-1)],0)
    I=Image.fromarray(im.clip(0,255).astype('u1')); d=ImageDraw.Draw(I)
    for s0,s1,z0,z1 in VAL:
        for side in (-1,1):
            y,x=np.nonzero((sd==side)&(S>s0+.06)&(S<s1-.06)&(Z>z1+.05)&(Z<z0-.05))
            if len(y): d.rectangle([x.min(),y.min(),x.max(),y.max()],outline=(150,152,155),width=2)
    return np.asarray(I).astype('f4'),win
TA,TAIL=(70.4,73.0) if v=='300' else J.get('tailend',(60.3,62.9))
PANE=by['glassehublot']; PANE=[(float((lo[0]+hi[0])/2-X0),float((lo[2]+hi[2])/2),-1 if lo[1]+hi[1]<0 else 1,float(hi[0]-lo[0]),float(hi[2]-lo[2])) for lo,hi,_,_ in (box(PANE,c) for c in groups(PANE))]
def windows(im,win,P,K):
    I=Image.fromarray(im.clip(0,255).astype('u1')); d=ImageDraw.Draw(I)
    side,S,Z=where(P,K)
    for s,z,sd in win:
        y,x=np.nonzero((side==sd)&(abs(S-s)<.115)&(abs(Z-z)<.235)); x0,y0,x1,y1=x.min(),y.min(),x.max(),y.max(); d.rounded_rectangle([x0,y0,x1,y1],6,fill=(150,154,160)); d.rounded_rectangle([x0+2,y0+2,x1-2,y1-2],5,fill=(36,42,50))
    a=np.asarray(I).astype('f4'); D=np.full(K.shape,9.,'f4') # cabin windows, where the source has its panes
    for s,z,sd,l,h in PANE:
        if not(.15<l<.4 and .2<h<.6): continue
        x=int((float(warp(s+X0))-X0)*PX+6); y0=0 if sd<0 else ROW; w=(slice(y0+60,y0+ROW-60),slice(x-16,x+17)); q=np.hypot(np.maximum(abs(S[w]-s)-(l/2-.087),0),np.maximum(abs(Z[w]-z)-(h/2-.087),0))-.075; D[w]=np.where((side[w]==sd),np.minimum(D[w],q),D[w])
    t=(.5-D/.03).clip(0,1)[...,None]; t2=(.5-(D-.03)/.03).clip(0,1)[...,None]*.55; a=a*(1-t2)+np.array([150,154,160])*t2; a=a*(1-t)+np.array([36,42,50])*t; return Image.fromarray(a.clip(0,255).astype('u1'))
VAL={'300':[(7.03,7.77,-1.86,-2.62),(60.69,61.29,-1.10,-1.59)],'200':J.get('val') or []}[v]
REG={'300':(55.5,60.6),'200':(45,50.6)}[v]
def deblue(im,boxes): # take the maker's name and the registration off the white aircraft
    r,g,b=im[...,0],im[...,1],im[...,2]; m=np.zeros(im.shape[:2],bool); n=(b>r+14)&(r<225)
    side,S,Z=where(*boxes); S=np.interp(S,WARP[0],WARP[1]); m=n&(side!=0)&(((S>1)&(S<9.6)&(Z<.3))|((S>REG[0])&(S<REG[1])&(Z>.3)&(Z<2.95)))
    return spread(im,~dil(m,3),20)
if __name__=='__main__':
    import time; want=sys.argv[2:]; OUT=HD+'paint%s/'%v; os.makedirs(OUT,exist_ok=True); t0=time.time(); ck=HD+'base%s.npz'%v
    raw=HD+'raw%s.npz'%v
    if not os.path.exists(raw) or os.path.getmtime(raw)<os.path.getmtime(HD+v+'.pkl'):
        P,K=positions(); w,ok=base(1); a,oa=base(0); np.savez(raw,P=P,K=K,w=w.clip(0,255).astype('u1'),ok=ok,a=a.clip(0,255).astype('u1'),oa=oa,pan=np.array(PAN)); print('raw',round(time.time()-t0),'s')
    if not os.path.exists(ck) or os.path.getmtime(ck)<max(os.path.getmtime(raw),os.path.getmtime(HD+'sheet.py')):
        Z=np.load(raw); P,K,ok,oa=Z['P'].copy(),Z['K'],Z['ok'],Z['oa']
        for s0,s1,z0,z1 in VAL: # behind the outflow valves the inner parts were measured: straight across instead
            for sd in (-1,1):
                x0,y0,x1,y1=rect(s0,s1,z0,z1,sd); x0-=5; x1+=6; t=np.linspace(0,1,x1-x0+1)[None,:,None]; q=slice(y0-14,y1+14); P[q,x0:x1+1]=P[q,x0:x0+1]*(1-t)+P[q,x1:x1+1]*t
        x0,x1=[int((float(warp(q+X0))-X0)*PX+6) for q in ((71.1,73.0) if v=='300' else (60.8,62.7))]; t=np.linspace(0,1,x1-x0+1)[None,:,None]; q=slice(0,2*ROW); P[q,x0:x1+1]=P[q,x0:x0+1]*(1-t)+P[q,x1:x1+1]*t # the same at the tail end
        PAN+=[tuple(q) for q in Z['pan']]; w,win=tidy(Z['w'].astype('f4'),ok,P,K); w=deblue(w,(P,K)); a,_=tidy(Z['a'].astype('f4'),oa,P,K); edge(w,K); edge(a,K); np.savez(ck,w=w.astype('u1') if 0 else w.clip(0,255).astype('u1'),a=a.clip(0,255).astype('u1'),win=np.array(win),P=P,K=K); print('base',round(time.time()-t0),'s')
    Z=np.load(ck); w,a,win,P,K=Z['w'].astype('f4'),Z['a'].astype('f4'),Z['win'],Z['P'],Z['K']
    for n in want or ['Default']:
        if n=='Default': im=w
        elif n=='AirFrance': c=livery('AirFrance',P,K,(3,)); im=np.where((K==3)[...,None],w*c/250,a)
        else: c=livery(n,P,K); im=w*c/250
        windows(im,win,P,K).save(OUT+n+'.png'); print(n,round(time.time()-t0),'s',flush=True)
