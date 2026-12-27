# livery.py [livery ...]: our own A380 paint sheets, livery_<name>.png (4096 x 2048), in the layout of the model's body picture.
# Drawn from the geometry (geo.py), from the doors in cfg/a388.json 'cuts' and from plain facts (window rows, sizes); airline colours, names and crests come from FlightGear's background A380 (art.py, fgdata, GPL v2); the flags of Singapore and Germany are drawn here; small registration letters: Aileron, the font inside Pillow (CC0).
import sys,json; import os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np; from PIL import Image,ImageFilter,ImageFont,ImageDraw
import art; from art import Art,Pic,px,PXM; from geo import *
W,HH=4096,2048; HERE=os.path.dirname(os.path.abspath(__file__)); CUT=json.load(open(H+'/cfg/a388.json'))['cuts']; c3=lambda *v:np.array(v,'f4')
sm=lambda x:np.clip(x,0,1)**2*(3-2*np.clip(x,0,1))
# ---------- small drawing tools: a = picture part (h,w,3), d = distance in metres (negative inside), g = size of one point in metres
def fill(a,cov,col): cov=np.asarray(cov,'f4')[...,None]; a[:]=a*(1-cov)+np.asarray(col,'f4')*cov
def cov(d,g): return (.5-d/g).clip(0,1)
def line(a,d,w,al,g): # joint line: darker on light paint, lighter on dark paint
    c=(cov(np.abs(d)-w/2,g)*np.minimum(1,1))*al; lum=a.mean(2,keepdims=True); k=sm((lum-60)/60); t=a*.36*k+(a*.8+44)*(1-k); a[:]=a*(1-c[...,None])+t*c[...,None]
def rrect(z,y,b,r): z0,z1,y0,y1=b; qx=np.abs(z-(z0+z1)/2)-(z1-z0)/2+r; qy=np.abs(y-(y0+y1)/2)-(y1-y0)/2+r; return np.hypot(np.maximum(qx,0),np.maximum(qy,0))+np.minimum(np.maximum(qx,qy),0)-r
def oval(z,y,rx,ry,p=2.6): q=((np.abs(z)/rx)**p+(np.abs(y)/ry)**p)**(1/p); return (q-1)*min(rx,ry)
def seg(z,y,p,q): p,q=np.array(p,float),np.array(q,float); v=q-p; t=(((z-p[0])*v[0]+(y-p[1])*v[1])/(v@v)).clip(0,1); return np.hypot(z-p[0]-t*v[0],y-p[1]-t*v[1])
class Text: # letters of Pillow's own font; height of the capitals in metres
    def __init__(s,t,col,bold=0,lean=0): f=ImageFont.load_default(160); b=f.getbbox(t); cap=f.getbbox('H'); im=Image.new('L',(b[2]+40,260)); ImageDraw.Draw(im).text((20,20),t,fill=255,font=f,stroke_width=bold); s.m=np.asarray(im)/255.; s.cap=cap[3]-cap[1]; s.top=20+cap[1]; s.w=(b[2]-b[0])/s.cap; s.col=c3(*col); s.lean=lean
    def put(s,a,u,v,h,g): # u: metres to the right in reading direction, v: metres above the line
        A=0
        for du in(-.25,.25):
            for dv in(-.25,.25): i=np.floor((u+du*g-s.lean*0+(-(v)*s.lean))/h*s.cap+20).astype(int); j=np.floor(s.top+s.cap-(v+dv*g)/h*s.cap).astype(int); ok=(i>=0)&(j>=0)&(i<s.m.shape[1])&(j<s.m.shape[0]); q=np.zeros(u.shape,'f4'); q[ok]=s.m[j[ok],i[ok]]; A=A+q/4
        fill(a,A,s.col)
class Flag: # Singapore's flag in a box of the sheet: red over white, crescent and five stars at the staff; back: staff on the right
    def __init__(s,box,back=False):
        k=40; x0,y0,x1,y1=box; w,h=(x1-x0)*k,(y1-y0)*k; u=h/48; im=Image.new('RGB',(w,h),(250,250,251)); d=ImageDraw.Draw(im); red=(236,40,56); R=lambda x,y,r,c:d.ellipse([(x-r)*u,(y-r)*u,(x+r)*u,(y+r)*u],fill=c)
        d.rectangle([0,0,w,h/2],fill=red); R(15.5,12,9.2,(252,252,252)); R(19.3,12,9.2,red)
        for i in range(5):
            a=2*np.pi*i/5-np.pi/2; cx,cy=20.8+5.1*np.cos(a),12+5.1*np.sin(a); d.polygon([((cx+q*np.cos(b))*u,(cy+q*np.sin(b))*u) for j in range(10) for q,b in((2.1 if j%2==0 else .85,j*np.pi/5-np.pi/2),)],fill=(252,252,252))
        d.rectangle([0,0,w-1,h-1],outline=(196,120,126),width=k//4)
        s.t=np.asarray(im.transpose(Image.FLIP_LEFT_RIGHT) if back else im).astype('f4'); s.k=k; s.box=box
    def at(s,x,y,step):
        R=np.zeros(x.shape+(3,),'f4'); A=np.zeros(x.shape,'f4'); h,w=s.t.shape[:2]
        for i_ in range(16): dx,dy=(i_%4-1.5)/4,(i_//4-1.5)/4; i=np.floor((x+dx*step-s.box[0])*s.k).astype(int); j=np.floor((y+dy*step-s.box[1])*s.k).astype(int); ok=(i>=0)&(j>=0)&(i<w)&(j<h); A+=ok/16.; R[ok]+=s.t[j[ok],i[ok]]/16.
        return R/np.maximum(A,1e-6)[...,None],A
# ---------- the airlines
WHITE=(247,248,249); em=(184,132,65)
BIG=lambda *a,soft=1.1,**k:Art(*a,thin=False,soft=soft,**k)
def layers(n): # what lies on the paint: (kind, art, side, offset in the sheet or None, mirrored)
    A=[]; add=lambda k,a,sd,off=(0,0),flip=None:A.append((k,a,sd,off,flip))
    both=lambda k,a,l,r,flip=False:(add(k,a,-1),add(k,a,1,(r[0]-l[0],r[1]-l[1]),(l[2]+r[0]) if flip else None))
    fin=lambda box,inks,**k:(add('fin',a:=BIG(n,box,inks,**k),1),add('fin',a,-1)) # the right side's fin paint serves both sides, mirrored
    if n=='Emirates':
        fin((13,9,376,286),[(221,29,28),(0,0,0),(24,132,76)],void=[(200,30,376,120),(200,255,258,286),(40,212,64,242),(368,236,380,264)])
        a=Art(n,(603,30,847,87),[em],ground=(221,29,28),marks=False,snap=False,soft=.9); add('scaled',a,-1,(157,904,360,952)); add('scaled',a,1,(671,211,872,259))
        a=Art(n,(565,220,648,242),[em],soft=.35,twin=(377,913,460,935)); add('name',a,-1,(377-565,913-220)); add('name',a,1) # from the right side, where no window touches the letters
    if n=='BritishAirways':
        fin((13,9,240,250),[((230,40,30),[(152,28,20),(244,156,152),(200,36,26),(238,110,102)]),((0,36,100),[(0,22,60),(72,96,140),(140,152,178),(0,30,82)])],shaded=True,void=[(48,9,68,24)],extra=[(40,212,64,242)])
        low=[(206.2,913),(213,912.2),(220,910.95),(230.8,909),(238,907.5),(243.4,906.4),(247,905.3)] # lower edge of the ribbon's end, which runs behind the windows
        both('name',Art(n,(108,901,248,936),[((252,0,8),[(255,60,68),(255,120,124),(255,180,183),(245,7,19),(225,20,35)]),((40,60,130),[(23,46,119),(60,92,163),(46,75,148)])],shaded=True,void=[(158,920,260,945),(239,905,260,918)],soft=.4,patch=[([(206,906)]+low+[(229,904.7),(206,905.5)],1),(low+[(262,905.3),(262,920),(206,920)],0)],twin=(776,208,916,243),flip=True),(108,901,248,936),(776,208,916,243),True)
        box=lambda a,b,c,d:([(a,b),(c,b),(c,d),(a,d)],1); both('name',Art(n,(165,925,368,943),[(0,36,100)],soft=.3,twin=(656,232,859,250),patch=[box(293,927,296.3,942),box(243.8,938,247.1,942.4)]),(165,925,368,943),(656,232,859,250)); both('name',Pic(n,(381,923,403,944),clear=(230,230,230)),(381,923,403,944),(621,230,643,251))
    if n=='Singapore':
        n='SingaporeAirlines'; fin((13,9,275,191),[(0,28,92),(172,136,72),(232,136,36)],soft=.8); box=lambda a,b,c,d:([(a,b),(c,b),(c,d),(a,d)],1); both('name',Art(n,(127,915,584,941),[(20,32,84)],soft=.5,twin=(437,222,894,248),patch=[box(465.9,917.7,471.2,938.1),box(465.9,934.7,484.4,938.1)]),(127,915,584,941),(437,222,894,248)); add('name',Flag((605,917,633,933)),-1); add('name',Flag((391,224,419,240),True),1)
    if n=='Lufthansa':
        add('bird',(a:=Art(n,(98,134,174,174),[(230,230,230)],ground=(0,32,92),soft=.2)),1); add('bird',a,-1); both('name',Art(n,(119,916,282,943),[(4,20,76)],soft=.3,twin=(742,223,905,250)),(119,916,282,943),(742,223,905,250))
    if n=='AirFrance':
        fin((14,9,236,190),[(0,32,84),(236,28,36)],soft=.8); both('name',Art(n,(127,913,387,935),[(0,32,84),((236,28,36),[(150,22,28)])],shaded=True,soft=.5,twin=(636,220,896,242)),(127,913,387,935),(636,220,896,242))
    if n=='Qantas':
        y_,x_=np.mgrid[:1024,:1024]; fin((13,60,246,262),[(230,230,230)],ground=(235,0,10),soft=.5,out=(x_>13.7+(y_-10)*.4645+1.6)|(y_>262))
        both('name',Art(n,(111,917,290,942),[(28,28,28)],soft=.3,twin=(731,224,910,249)),(111,917,290,942),(731,224,910,249)); both('name',Art(n,(310,919,447,938),[(68,70,70)],soft=.25,twin=(578,225,715,244)),(310,919,447,938),(578,225,715,244)); add('name',Pic(n,(637,929,655,938)),-1,(637-637,0)); add('name',Pic(n,(369,236,386,245)),1)
    if n=='Etihad':
        g=(234,232,225); y_,x_=np.mgrid[:1024,:1024]; out=(x_<np.interp(y_,[0,15,83,102.5,157,182,195],[78,84,144,162,211.6,235,253])-2)|(y_>=195) # its facets stop just short of the fin's front edge: run on
        fin((13,9,661,309),[(168,168,168),(212,124,32),(255,255,255),(80,28,12),(40,0,20)],ground=g,soft=.7,out=out,void=[(250,211,284,223),(330,230,392,250),(610,222,661,250),(396,262,425,288),(250,9,661,160)],extra=[(40,212,64,242),(366,249,380,261),(427,211,441,222),(253,160,276,194),(408,280,420,310)])
        a=Art(n,(527,18,865,106),[(192,136,0)],marks=False,void=[(820,0,900,33),(820,80,900,120),(865,0,900,120)],soft=.7); add('scaled',a,-1); add('scaled',a,1)
        both('name',Art(n,(117,922,161,941),[(192,136,0)],ground=g,soft=.3),(117,922,161,941),(862,229,906,248)); both('name',Pic(n,(375,917,394,942),clear=g),(375,917,394,942),(630,223,649,248))
    return A
INFO={ # belly colour, base, registration: text, z of its front end on the left side, y, height
 'Default':dict(),'Emirates':dict(reg=('A6-EES',55.35,5.42,.40,(25,25,28)),web=('www.emirates.com',12.9,5.52,.36,(28,30,33))),'BritishAirways':dict(belly=((0,34,96),4.14),reg=('G-XLEA',50.4,5.05,.36,(25,40,80))),
 'Singapore':dict(reg=('9V-SKA',56.2,4.95,.40,(30,32,45))),'Lufthansa':dict(reg=('D-AIMA',46.35,5.42,.38,(8,26,84)),flag=1),'AirFrance':dict(reg=('F-HPJA',50.1,5.42,.42,(35,37,42))),'Qantas':dict(reg=('VH-OQJ',47.05,6.93,.30,(60,62,66))),
 'Etihad':dict(base=(240,236,226),belly=((240,236,226),-9),reg=('A6-APA',54.1,8.98,.34,(30,26,26)),web=('etihad.com',46.9,7.45,.42,(206,122,36)))}
CROWN=(50.9,53.3,55.8,58.2,60.7,63.1,63.8,65.5,68),(10.80,10.77,10.51,10.20,9.92,9.67,9.60,9.42,9.20) # the body's top line under the fin: metres from the nose, height
WR=.638 # window pitch: one window in every frame
ROW=[(7.83,12),(18.69,20),(34.16,14),(46.91,9)],[(12.94,11),(22.70,26),(41.84,10),(50.74,5)] # main deck, upper deck: first window and number, left side
PLUG=[{0:[11],1:[0,19],2:[13],3:[]},{0:[10],1:[0,2],2:[0],3:[4]}]
SHADE=[{(0,4),(1,3),(1,11),(1,12),(2,6),(3,2)},{(0,7),(1,5),(1,14),(1,21),(2,3)}]
def blind(d,g,k): return ((d*37+g*101+k*53+(k*k*7)%11)%13)/13
def side(z,y,sd,isfin,isfair,x,nz,n,LAY,g): # paint of one side at (z,y)
    I=INFO[n]; dz=-.13 if sd>0 else 0; base=c3(*I.get('base',WHITE)); a=np.empty(z.shape+(3,),'f4'); a[:]=base; dirt=sm((3.4-y)/1.6)*.035; a*=(1-dirt)[...,None]
    yl,yu=(6.18,9.10) if sd>0 else (6.33,9.27) # window rows
    if 'belly' in I and I['belly'][1]>0: fill(a,cov(y-I['belly'][1],g)*(~isfin),I['belly'][0])
    if n=='Singapore': # the stripes, by the measures of the background sheet, set round the window row
        q=np.interp(z,[7.24,20.9,28.2,35.5,42.7,50,57.3,61.7,64.6,67.2,71],[-.82,-.86,-.94,-1.05,-1.21,-1.44,-1.79,-2.07,-2.33,-2.63,-3.2]); f=y-yl; yf=((y*.024189-.01484)+.015808)/.024606 if sd<0 else ((y*.024454+.395999)-.395516)/.024663; k_=np.interp(z,[17,26,43,51],[0,1,1,0]); fb=np.where(isfair,f,f+(yf-y)*k_) # body and fairing share a strip of the sheet, a few centimetres apart: the lower edge slides over from one to the other
        front=z-(7.10+dz+(f+.82)*.37); lim=np.maximum(-front*.94,(z-69.1)); body=~isfin
        for lo,hi,c in((-9,-.60,(198,164,86)),(-.60,.47,(0,30,93)),(-.475,-.355,(236,138,38))): fill(a,cov(np.maximum(np.maximum(f-hi,q-fb if lo==-9 else lo-f),lim),g)*body,c)
    k=sm((y-10.95)/1.5)*.18
    if n in('Lufthansa','Qantas'): # the whole tail in one colour, cut off in front and behind along the edges of the fin
        d=55.85+(y-12)*.965-z; d=np.where(isfin,d,np.maximum(d,z-66.75-(y-11)*.46)); fill(a,cov(d,g),(0,32,92) if n=='Lufthansa' else (232,0,8))
    body=~isfin&~isfair
    for kind,A,s_,off,flip in LAY:
        if s_!=sd: continue
        if kind=='bird':
            X,Y=px(z-.18,y,1); d=np.hypot(z-.18-63.74,y-13.92); c,m=A.at(X,Y,PXM*g); fill(a,m*(d<2.62)*isfin,(252,252,252)); fill(a,cov(np.abs(d-2.70)-.065,g)*isfin,(252,252,252))
            zc,yc,k_=3.045,5.87,.1745; Z,Y_=(z-zc)/k_,(y-yc)/k_; d=np.hypot(Z,Y_); q=PXM*g/k_; X,Y=px(63.74+Z,13.92+Y_,1); m=sum(A.at(X+i*q/4,Y+j*q/4,q/2)[1] for i in(-1,1) for j in(-1,1))/4; fill(a,m*(d<2.62)*body,(4,20,76)); fill(a,cov(np.abs(d-2.70)*k_-.0135,g)*body,(4,20,76)); continue # the same crest, small, on the nose
        if kind=='fin':
            zz,yy=(z-.18 if n in('AirFrance','Singapore') else z-k),y
            foot=np.interp(z,CROWN[0],CROWN[1])+.23 # these two end at the foot of the fin; on the right the lowest strip of the fin shares its place in the sheet with the body's top line and stays white
            if n=='Singapore': y0=11.1; low=isfin&(y<y0); zz=np.where(low,z+.4646*(y0-y),zz); yy=np.where(low,y0,yy); on=isfin*cov(foot-y,g)
            elif n=='AirFrance': yy=24.1-(24.1-y)*(24.1-11.03)/(24.1-foot); on=isfin*cov(foot-y,g) # the sheet's fin is a little shorter: 5 % higher
            else: on=np.ones(z.shape,bool)
            X,Y=px(zz,yy,1); c,m=A.at(X,Y,PXM*g); c=np.where((c.min(-1,keepdims=True)>245),255,c)
            if n=='Qantas': c=c*0+252; m=m*(z>56.9+(y-12)*.965)*(isfin|(z<66.5+(y-11)*.46))
            fill(a,m*on,1); a+=0; a[:]=a+((c-1)*(m*on)[...,None])
        else:
            dy=(.12 if sd<0 else -.04) if y is not None else 0; X,Y=px(z,y-dy,sd)
            if kind=='scaled':
                if n=='Etihad': # the big clean name, set where the sheet has it
                    s_k=184/330.; x0,y0=(169,924) if sd<0 else (671,230.5); X=(X-x0)/s_k+528; Y=(Y-y0)/s_k+45.5; st=PXM*g/s_k
                else: s_k=(off[2]-off[0])/244.; X=(X-off[0])/s_k+603; Y=(Y-off[1])/s_k+30; st=PXM*g/s_k
                c,m=A.at(X,Y,st)
            else: X=(flip-X) if flip is not None else X-off[0]; c,m=A.at(X,Y-off[1],PXM*g)
            fill(a,m*(~isfin),1); a[:]=a+(c-1)*(m*(~isfin))[...,None]
    if n=='Singapore': fill(a,cov(66.75+(y-11)*.4525-.80-z,g)*isfin*cov(np.interp(z,CROWN[0],CROWN[1])+.23-y,g),(236,138,38)) # orange rear edge
    body=~isfin&~isfair; nodoor=np.ones(z.shape,'f4'); D=[(v['z'],v['y'],v['r'],v['kind'],k_) for k_,v in CUT.items() if v['side']==sd]
    yb,yt=(5.07,8.09) if sd>0 else (5.19,8.25); D+=[((32.18+dz,33.36+dz),(yb,yb+2.21),.2,'slide','M3'),((39.81+dz,40.99+dz),(yt,yt+2.06),.2,'slide','U2')] # the middle doors stay painted
    for (z0,z1),(y0,y1),r,kd,_ in D: nodoor*=1-cov(rrect(z,y,(z0,z1,y0,y1),r)-.05,g)
    B=lambda d,w,al:line(a,np.where(body&(nodoor>.5),d,9),w,al,g)
    # joints between the body sections and along the skin panels; the frames lie between the windows
    for q,lo in((8.149,0),(14.53,0),(22.19,5.2),(29.2,5.4),(38.77,5.4),(45.79,0),(50.9,4.3),(56.64,0),(61.2,0),(66.3,0)): B(np.where(y>lo,z-q-dz,9),.022,.20)
    for q,z0,z1 in((7.74,8.15,61.2),(10.50,12.3,56.6),(4.62,3.2,19.5),(4.62,50.9,58.5)): B(np.where((z>z0)&(z<z1),y-q,9),.02,.13)
    B(np.where((y<9.5),z-1.28-(y-4.9)*.10,9),.025,.28) # radome
    # tailplane plate, grey, on which the tailplane root moves
    c_=7.50+(z-58)*.035; hh=np.interp(z,[57.5,59.6,62,67.2,68.2],[.12,.86,.92,.40,.14]); d=np.maximum(np.abs(y-c_)-hh,np.maximum(57.7-z,z-68.0)); fill(a,cov(d,g)*body*.85,(203,206,210)); line(a,np.where(body,d,9),.02,.22,g)
    # tail end: metal collar, dark outlet
    d=69.35-z; fill(a,cov(d,g)*body,1); a[:]=a+np.stack([np.interp(y,[7.3,7.9,8.4,9.1],q) for q in((108,168,196,150),(106,164,191,146),(103,158,184,141))],2)*(cov(d,g)*body)[...,None]; line(a,np.where(body,d,9),.03,.4,g); fill(a,sm((z-70.18)/.16)*body*cov(7.50-y,g*2),(30,29,29))
    # cockpit: dark seal round the window panes
    near=body&(z<6)&(y>5.8)&(y<8.5)
    if near.any(): q=np.stack([x[near],y[near],z[near]],1); fill(a[:],np.zeros(z.shape),0); dd=np.full(len(q),9.); 
    if near.any():
        for p0,p1 in GLASS:
            if (p0[0]+p1[0])*sd<-.05 and max(abs(p0[0]),abs(p1[0]))>.3: continue
            v=p1-p0; t=(((q-p0)@v)/max(v@v,1e-9)).clip(0,1); dd=np.minimum(dd,np.linalg.norm(q-p0-t[:,None]*v,axis=1))
        f=np.zeros(z.shape,'f4'); f[near]=(1.0-(dd-.03)/.05).clip(0,1); fill(a,f*.62,(128,132,138))
    # windows
    for deck,(row,yc) in enumerate(zip(ROW,(yl,yu))):
        for gr,(z0,cnt) in enumerate(row):
            z0=z0+dz; i=np.round((z-z0)/WR).clip(0,cnt-1); u=z-z0-i*WR; v=y-yc; m=body&(np.abs(u)<.34)&(np.abs(v)<.4)
            if not m.any(): continue
            js,is_=np.nonzero(m); b=(slice(js.min(),js.max()+1),slice(is_.min(),is_.max()+1)); p,u,v,mm=a[b],u[b],v[b],m[b]; ii=i[b].astype(int); plug=np.isin(ii,PLUG[deck][gr]); o=oval(u,v,.168,.238); o=np.where(mm,o,9); gl=np.where(plug,9,oval(u,v,.122,.190))
            line(p,o,.018,.34,g); fill(p,cov(o,g)*np.where(plug,.12,.72),(208,211,215))
            t=((v+.19)/.38).clip(0,1)[...,None]; dark=c3(66,77,90)*(1-t)+c3(31,38,47)*t; h=np.array([1. if (gr,k) in SHADE[deck] else 0 for k in range(cnt)])[ii.clip(0,cnt-1)]*(.35+.5*np.array([blind(deck+(sd>0),gr,k) for k in range(cnt)])[ii.clip(0,cnt-1)]); pane=dark*1.; bl=(cov(.19-.38*h-v,g)*(h>0))[...,None]; pane=pane*(1-bl)+c3(196,195,190)*bl; q=(cov(gl,g)*mm)[...,None]; p[:]=p*(1-q)+pane*q
    # doors
    for (z0,z1),(y0,y1),r,kd,nm in D:
        m=body|((nm=='M3')&~isfin); near=m&(z>z0-.3)&(z<z1+.3)&(y>y0-.3)&(y<y1+.3)
        if not near.any(): continue
        js,is_=np.nonzero(near); b=(slice(js.min(),js.max()+1),slice(is_.min(),is_.max()+1)); p,zz,yy=a[b],z[b],y[b]; ok=m[b]; d=np.where(ok,rrect(zz,yy,(z0,z1,y0,y1),r),9); w=z1-z0
        if kd=='slide':
            line(p,d,.028,.62,g); wx=z0+w*.70; wy=y0+(y1-y0)*.67; o=np.where(ok,oval(zz-wx,yy-wy,.115,.165),9); line(p,o,.018,.35,g); fill(p,cov(o,g)*.7,(208,211,215)); fill(p,cov(np.where(ok,oval(zz-wx,yy-wy,.078,.125),9),g),(38,46,56))
            hx=z0+w*.40; q=np.where(ok,rrect(zz,yy,(hx-.13,hx+.13,wy-.62,wy-.52),.03),9); line(p,q,.016,.45,g); fill(p,cov(q+.02,g)*.35,(90,94,100)); fill(p,cov(np.where(ok,rrect(zz,yy,(z0+.14,z1-.14,y0-.075,y0-.03),.02),9),g)*.55,(122,125,130)) # window, handle, sill plate
        elif nm in('C1','C2'):
            line(p,d,.026,.55,g); hinge=np.where(ok&(np.abs(yy-y1-.03)<.05)&(zz>z0+.1)&(zz<z1-.1),np.abs(((zz-z0)/.31)%1-.5)*.31-.10,9); fill(p,cov(hinge,g)*.28,(110,113,118))
            for i in range(6): fill(p,cov(np.where(ok,np.hypot(zz-(z0+w*(i+.5)/6),yy-y0-.12)-.03,9),g)*.45,(96,99,104))
            q=np.where(ok,rrect(zz,yy,(z0+w*.5-.16,z0+w*.5+.16,y0+.34,y0+.46),.03),9); line(p,q,.016,.4,g)
        else: line(p,d,.024,.55,g); line(p,np.where(ok,rrect(zz,yy,(z0+w*.42,z0+w*.58,y0+.1,y0+.18),.02),9),.016,.4,g)
    # small things: probes, static ports, service panels, outflow valves
    for q,v in((2.62,4.98),(2.80,4.62),(3.02,4.30)): fill(a,cov(np.where(body,rrect(z,y,(q-.10,q+.10,v-.022,v+.022),.02),9),g)*.8,(58,60,64)); line(a,np.where(body,oval(z-q,y-v,.15,.075,2),9),.014,.22,g)
    for q,v in((9.05,4.98),(9.30,4.98)): fill(a,cov(np.where(body,np.hypot(z-q-dz,y-v)-.028,9),g)*.55,(88,91,96))
    for bx in ((3.95,4.35,3.35,3.62),(8.55,9.15,3.02,3.36),(58.05,58.45,5.0,5.28),(58.95,59.5,5.55,5.85),(62.4,62.75,6.2,6.42)): line(a,np.where(body,rrect(z-dz,y,bx,.05),9),.016,.34,g)
    if sd>0:
        for v in(5.0,): q=np.where(body,rrect(z,y,(55.0,55.55,v-.2,v+.2),.08),9); line(a,q,.02,.5,g); fill(a,cov(q+.03,g)*.25,(120,123,128))
    if n not in('Lufthansa','Default'): T=Text('A380-800',INFO[n].get('type',(60,62,68)),bold=3,lean=.18); wd=T.w*.27; u=(z-2.45) if sd<0 else (2.45+wd-z); T.put(a,np.where(body,u,-9),y-5.52,.27,g)
    for bx in((3.95,4.35,3.35,3.62),(11.35,11.62,2.30,2.46)): fill(a,cov(np.where(body,np.abs(rrect(z-dz,y,(bx[0]-.07,bx[1]+.07,bx[2]-.07,bx[3]+.07),.06))-.018,9),g)*.7,(200,48,40))
    # wing-body fairing: joints, cooling air inlets and outlets
    if isfair.any():
        F_=lambda d,w,al:line(a,np.where(isfair,d,9),w,al,g)
        for q in(19.9,23.4,33.6,40.6,43.9): F_(z-q,.022,.24)
        F_(np.where((z>19.9)&(z<43.9),y-4.15+.0*z,9),.02,.14); F_(np.where((z>40.6)&(z<46),y-3.1,9),.02,.14)
        for q,v,w,h in((20.9,3.05,.95,.17),(22.1,2.62,.70,.13)): d=np.where(isfair,np.maximum(rrect(z,y,(q-w/2,q+w/2,v-h/2,v+h/2),.06),0-9),9); fill(a,cov(d,g)*.85,(56,58,62)); line(a,d,.02,.4,g)
        for i in range(7): fill(a,cov(np.where(isfair,rrect(z,y,(41.2+i*.17,41.29+i*.17,2.42,2.86),.03),9),g)*.45,(84,87,92))
    if n!='Default' and 'reg' in I:
        t,z0,yy,h,c=I['reg']; T=Text(t,c,bold=5); wd=T.w*h; u=(z-z0) if sd<0 else (z0+wd-z); T.put(a,np.where(isfin,-9,u),y-yy,h,g)
        if I.get('flag'): # German flag beside it
            for i,cc in enumerate(((20,20,22),(214,20,28),(250,202,20))): fill(a,cov(np.where(body,rrect(z,y,(48.75,49.55,5.42+.127*(2-i),5.42+.127*(3-i)),.0),9),g),cc)
    if 'web' in I: t,z0,yy,h,c=I['web']; T=Text(t,c,bold=3); wd=T.w*h; u=(z-z0) if sd<0 else (z0+wd-z); T.put(a,np.where(isfin,-9,u),y-yy-(0 if sd<0 else .14),h,g)
    # fin: rudder gap lines, few panel joints
    if isfin.any():
        f_=lambda d,w,al:line(a,np.where(isfin,d,9),w,al,g); le=lambda y_:np.interp(y_,[10.2,11,11.5,12,23.4,24.1],[53.0,54.76,55.89,56.38,67.42,68.4]); te=lambda y_:66.75+(y_-11)*.4525; hg=lambda y_:np.interp(y_,[9.4,24.1],[HINGE[0],HINGE[1]])
        f_(z-hg(y),.035,.45); f_(np.where(z>hg(y),y-14.43,9),.03,.4); f_(z-le(y)-.62,.022,.20)
        for q in(13.3,16.6,19.6,22.1): f_(np.where(z<hg(y),y-q-(z-hg(y))*.18,9),.02,.14)
        f_(np.where((y>12.2),z-(le(y)*.45+hg(y)*.55),9),.02,.12)
    return a
def fence(z,y,n,sd,arts,g): # wing tip fence
    a=np.empty(z.shape+(3,),'f4'); a[:]=c3(*WHITE)
    red={'BritishAirways':(230,41,31)}
    if n=='Singapore': a[:]=c3(0,28,92)
    if n=='Qantas': a[:]=c3(232,0,8)
    if n=='Etihad': a[:]=c3(212,124,32)
    if n=='Lufthansa' or n=='AirFrance': a[:]=c3(*WHITE)
    if n in red: fill(a,cov(np.abs(y-7.33)-.10,g),red[n]) # just below the joint with the wing tip
    if n=='Singapore':
        te=lambda y_:51.48+np.maximum(y_-8.03,0)*1.0; fill(a,cov(np.abs(z-te(y)+.10)-.055,g),(232,138,40))
    if n=='Emirates' and 'script' in arts: A=arts['script']; s=64/.92; u=(z-50.97) if sd<0 else (50.97-z); c,m=A.at(u*s+128.5,632-(y-7.64)*s,s*g); fill(a,m,1); a[:]=a+(c-1)*m[...,None]
    return a
def cowl(ze,y,n,view,arts,g): # engine cover seen from one side; ze: metres behind its middle, y: above the engine's axis; view: 'out'/'in', side of the aircraft the viewer stands on
    out,sd=view; a=np.empty(ze.shape+(3,),'f4'); a[:]=c3(*({'BritishAirways':(0,34,96)}.get(n,WHITE)))
    u=ze if sd<0 else -ze # to the right as the viewer sees it
    if n=='Emirates': A=arts['script']; s=64/2.45; c,m=A.at((u-(-.30 if sd<0 else .30))*s+128.5,632-(y-.05)*s,s*g); fill(a,m,1); a[:]=a+(c-1)*m[...,None]
    if n=='AirFrance': A=arts['crest']; s=36/1.35; c,m=A.at((u-(-.45 if sd<0 else .45))*s+128,636.5-(y-.05)*s,s*g); fill(a,m,1); a[:]=a+(c-1)*m[...,None]
    if n=='Qantas': A=arts['roo']; s=61/2.0; v=u if sd>0 else -u; c,m=A.at((v+2.66)*s+17,652-(y+.95)*s,s*g); fill(a,m,1); a[:]=a+(c-1)*m[...,None]
    if n in('Default','BritishAirways') and out: A=arts['rr']; s=20/.62; c,m=A.at((u-(-1.36 if sd<0 else 1.36))*s+147.5,639-(y-.1)*s,s*g); fill(a,m,1); a[:]=a+(c-1)*m[...,None]
    line(a,ze+1.66,.024,.42,g); line(a,ze-.50,.024,.42,g); line(a,np.where((ze>.5),y+1.02-.05*ze,9),.018,.18,g); line(a,np.where(ze<-1.66,y-.95,9),.018,.14,g)
    line(a,rrect(ze,y,(-.98,-.50,-1.28,-.86),.06),.018,.34,g); line(a,rrect(ze,y,(-.42,-.14,.98,1.20),.05),.018,.28,g); line(a,np.hypot(ze-1.55,y+.72)-.11,.016,.26,g); fill(a,cov(rrect(ze,y,(-2.55,-2.31,-.93,-.84),.03),g)*.5,(92,95,100))
    if not out: fill(a,cov(seg(ze,y,(-2.05,1.12),(-1.20,1.30))-.030,g)*.55,(118,121,126)) # small vane that guides the air over the wing
    fill(a,cov(2.80-ze,g)*(0 if n=='Qantas' else .9),(160,162,165)); return a
if __name__=='__main__':
    todo=sys.argv[1:] or list(INFO); ck=os.environ.get('A380TMP',HERE)+'/_body.npz'; main=np.isin(TEX,['F-WWDD.png','livery_fin.png'])
    if os.path.exists(ck): q=np.load(ck); X,N,I=q['X'],q['N'],q['I']
    else:
        # where two parts share a strip of the sheet, the first one counts: the fairing covers the body there
        o=[np.nonzero(main&np.isin(O,k))[0] for k in(['bodyfairing'],['fuselage_'],['vstab','upperrudder','lowerrudder'])]; u=S[:,:,0]; v=S[:,:,1]; e=np.zeros(len(O)); 
        for sg,(a_,b_,c_,d_) in((1,(-.012277,.8948,.024454,.396)),(-1,(.01227,.108625,.024189,-.01484))): m=P[:,:,0].mean(1)*sg>0; e[m]=np.maximum(np.abs(P[m][:,:,2]*a_+b_-u[m]),np.abs(P[m][:,:,1]*c_+d_-v[m])).max(1) # stray triangles, whose picture place is elsewhere, stay out
        X,N,I=raster(np.concatenate([k[e[k]<.012] for k in o]),W,HH); np.savez_compressed(ck,X=X,N=N,I=I)
    # window holes in the nose: edges that belong to one triangle only
    from collections import Counter; ct=Counter(); kp={}
    for t in np.nonzero((O=='fuselage_')&(P[:,:,2].min(1)<6)&(P[:,:,1].max(1)>5.5))[0]:
        q=[tuple(np.round(a,3)) for a in P[t]]
        for i in range(3): k=frozenset((q[i],q[(i+1)%3])); ct[k]+=1; kp[k]=(np.array(q[i]),np.array(q[(i+1)%3]))
    GLASS=[kp[k] for k,c in ct.items() if c==1 and len(k)==2]; GLASS=[(p,q) for p,q in GLASS if max(p[2],q[2])<5.2 and min(p[1],q[1])>5.9 and max(p[1],q[1])<8.2]
    r=P[O=='upperrudder'].reshape(-1,3); lo=P[O=='lowerrudder'].reshape(-1,3); HINGE=[float(np.interp(9.4,*zip(*sorted(((lo[lo[:,1]<10.6][:,1].min(),lo[lo[:,1]<10.6][:,2].min()),(14.43,r[r[:,1]<14.6][:,2].min())))))),float(r[r[:,1]>23.9][:,2].min())]; print('rudder line',HINGE)
    arts={'script':Art('Emirates',(103,600,154,664),[em],twin=(656,600,707,664)),'crest':Art('AirFrance',(108,616,148,657),[(0,32,84)],twin=(253,616,293,657),flip=True,cut=.46),'roo':Art('Qantas',(4,574,82,655),[(232,0,8)],marks=False,patch=[([(18.6,595.2),(18.6,654.25),(-2,654.25),(-2,576.5)],1),([(19.2,613.7),(18.5,612.65),(8,599.5),(-2,588),(-2,592),(8,603.6),(18.5,616.1),(19.2,617.2)],0)]),'rr':Pic('Default',(142,630,153,648))}
    V,U=np.meshgrid(1-(np.arange(HH)+.5)/HH,(np.arange(W)+.5)/W,indexing='ij'); fin=np.isin(I,ids('vstab','upperrudder','lowerrudder')); fair=np.isin(I,ids('bodyfairing')); R=[]
    for sd in(1,-1): # each side with a margin of paint round it
        m=(I>0)&((U<.9)&(V>.43)&~((U>.88)&(V<.56)) if sd>0 else V<.60)
        if sd>0: m&=~((U>.62)&(V<.43))
        m&=(X[...,0]*sd>-.02) | True; js,is_=np.nonzero(m); R.append(m)
    lr=np.where(X[...,0]>0,1,-1); u_r=(.8948-U)/.012277; ok=I>0; right=ok&(np.abs(u_r-X[...,2])<.3)&(np.abs((V-.395999)/.024454-X[...,1])<1.); left=ok&~right
    big=lambda m,k:np.asarray(Image.fromarray((m*255).astype('u1')).filter(ImageFilter.MaxFilter(k)))>0
    for n in todo:
        LAY=layers(n); b=INFO[n]; sheet=np.empty((HH,W,3),'f4'); sheet[:]=c3(*(b['belly'][0] if 'belly' in b else np.array(WHITE)*.965))
        for sd,m in((1,right),(-1,left)):
            mm=big(m,25)&~(right if sd<0 else left); js,is_=np.nonzero(mm); c=(slice(js.min(),js.max()+1),slice(is_.min(),is_.max()+1)); u,v,i=U[c],V[c],I[c]; f=fin[c]|(big(fin&m,25)[c]&(i==0)); fa=fair[c]|(big(fair&m,25)[c]&(i==0)&~f)
            z=np.where(f,(.895435-u)/.012279,(.8948-u)/.012277) if sd>0 else np.where(f,(u-.109822)/.012247,(u-.108625)/.01227); y=np.where(f,(v-.390215)/.024848,np.where(fa,(v-.395516)/.024663,(v-.395999)/.024454)) if sd>0 else np.where(f,(v+.01956)/.024832,np.where(fa,(v+.015808)/.024606,(v+.01484)/.024189))
            p=side(z.astype('f4'),y.astype('f4'),sd,f,fa,X[c][...,0],N[c][...,2],n,LAY,.0200); sheet[c]=np.where(mm[c][...,None],p,sheet[c])
        for (u0,u1,v0,v1),fu,fv,view in(((.475,.605,.68,.835),(.0177,.5336),(.0327,.7592),(1,-1)),((.475,.605,.835,1.),(-.0178,.5416),(.0331,.9101),(0,1)),((.61,.745,.68,.835),(-.0177,.6841),(.0327,.7640),(1,1)),((.61,.745,.835,1.),(.0178,.6761),(.0331,.9149),(0,-1))):
            c=(slice(int((1-v1)*HH),int((1-v0)*HH)),slice(int(u0*W),int(u1*W))); sheet[c]=cowl(((U[c]-fu[1])/fu[0]).astype('f4'),((V[c]-fv[1])/fv[0]).astype('f4'),n,view,arts,.0138)
        for (u0,u1),fu,fv,sd in(((.03,.118),(.03266,-1.58534),(.06069,-.11919),-1),((.118,.215),(-.03196,1.79662),(.06202,-.12806),1),((.25,.345),(.03324,-1.3925),(.06179,-.12734),-1),((.345,.44),(-.03222,2.03336),(.06121,-.12125),1)):
            c=(slice(int(.575*HH),int(.735*HH)),slice(int(u0*W),int(u1*W))); q=fence(((U[c]-fu[1])/fu[0]).astype('f4'),((V[c]-fv[1])/fv[0]).astype('f4'),n,sd,arts,.0076); sheet[c]=q
        Image.fromarray(sheet.round().clip(0,255).astype('u1')).save(f'{HERE}/livery_{n}.png'); print('livery',n,flush=True)
