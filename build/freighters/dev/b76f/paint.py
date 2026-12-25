# 767-300 freighter liveries: FlightGear's background freighter paint (fgdata/AI/Aircraft/767/Textures/<airline>/76Y-tex.png, 1024 px, GPL; same layout as the 763 picture) -> 4096 px pictures.
# Painted door outlines, door windows and the outline of the main cargo door are taken out: the model cuts its own doors.  FedEx has no 767 picture in FlightGear: see fedex().
# places: right side px = 511.33-18.002*x, py = 296.22-18.002*z; left side px = 502.43+18.002*x, py = 1038.23-18.002*z  (x, z = FlightGear metres; nose at -26.91, ground at -.05)
import sys,os; W4='/work/w4'; sys.path.insert(0,W4)
import numpy as np; from PIL import Image,ImageDraw,ImageFont
A_='/work/originals/flightgear/fgdata/AI/Aircraft/'; OUT=W4+'/dev/b76f/paint/'; os.makedirs(OUT,exist_ok=True); K=4
src=open(W4+'/dev/b763/paint.py').read(); exec(src[src.index('def crisp'):src.index('def clean')]) # the sharpener of the passenger 767
BG=np.array((230,230,230),'f4')
XL=lambda s:502.43+18.002*(s-26.91); XR=lambda s:511.33-18.002*(s-26.91); YL=lambda h:1038.23-18.002*(h-.05); YR=lambda h:296.22-18.002*(h-.05) # metres from the nose, metres above the ground -> pixels of the 1024 px picture
def load(air): return np.asarray(Image.open(A_+f'767/Textures/{air}/76Y-tex.png').convert('RGB')).astype('f4').copy()
MASK=np.zeros((1024,1024),bool)
def acr(a,c,r0,r1,h=2): MASK[r0:r1,c-h:c+h+1]=1               # a vertical line in column c and its soft neighbours goes
def dwn(a,r,c0,c1,h=1,h2=None): MASK[r-h:r+(h if h2 is None else h2)+1,c0:c1]=1 # a horizontal line in row r
def ring(a,x0,x1,y0,y1,bar=0): # outline of a door: line pixels at x0, x1, y0, y1; bar = rows of sill plate below it
    dwn(a,y0,x0-2,x1+3,2); dwn(a,y1,x0-2,x1+3,2,2+bar); acr(a,x0,y0-2,y1+3+bar); acr(a,x1,y0-2,y1+3+bar); MASK[y0:y0+4,x0:x0+4]=MASK[y0:y0+4,x1-3:x1+1]=MASK[y1-3:y1+1,x0:x0+4]=MASK[y1-3:y1+1,x1-3:x1+1]=1
def dot(a,x,y,r=3): MASK[y-r:y+r+1,x-r:x+r+1]=1
def heal(a): # every marked pixel is mixed from the two unmarked pixels on a line through it; the direction in which both ends look most alike wins, so stripes and slanted edges run on
    ys,xs=np.nonzero(MASK); best=np.full(len(ys),1e9); col=np.zeros((len(ys),3),'f4'); D=[(1,0),(0,1),(1,1),(1,-1),(2,1),(2,-1),(1,2),(1,-2),(3,1),(3,-1),(1,3),(1,-3),(3,2),(3,-2),(2,3),(2,-3)]
    for dx,dy in D:
        L=np.hypot(dx,dy); E=[]
        for sg in (1,-1):
            t=np.zeros(len(ys)); ok=np.zeros(len(ys),bool); c=np.zeros((len(ys),3),'f4')
            for k in range(1,40):
                X=np.round(xs+sg*dx*k/max(abs(dx),abs(dy))).astype(int).clip(0,1023); Y=np.round(ys+sg*dy*k/max(abs(dx),abs(dy))).astype(int).clip(0,1023); n=~ok&~MASK[Y,X]; c[n]=a[Y[n],X[n]]; t[n]=k*L/max(abs(dx),abs(dy)); ok|=n
                if ok.all(): break
            E.append((t,c,ok))
        (t0,c0,o0),(t1,c1,o1)=E; g=np.abs(c0-c1).sum(1)+(t0+t1)*3.5+1e6*~(o0&o1); m=g<best; best[m]=g[m]; w=(t0/np.maximum(t0+t1,1e-6))[:,None]; col[m]=(c0*(1-w)+c1*w)[m]
    a[ys,xs]=col; MASK[:]=0
def put(a,box,dx,dy,b): x0,x1,y0,y1=box; a[y0:y1,x0:x1]=b[y0+dy:y1+dy,x0+dx:x1+dx]
REG={'UPS':((233,265,199,210),(748,780,940,952),'N329UP',(255,255,255),'LiberationSans-Regular.ttf'),'ATI':((258,295,186,197),(717,756,928,938),'N395CM',(70,72,78),'LiberationSans-Regular.ttf'),
     'AmazonAir':((186,223,213,225),(790,822,955,967),'N1217A',(255,255,255),'LiberationSans-Bold.ttf'),'TasmanCargo':((236,280,196,211),(734,776,938,953),'',None,'')} # places of the registration, right and left; the Tasman Cargo one is left out, it is not a DHL aircraft of the USA
def clean(air):
    a=load(air); new=air in('UPS','TasmanCargo') # two generations of the template: doors sit 3 px apart
    if new: R1,L1=(883,902,187,222),(110,130,929,964)
    else: R1,L1=(886,905,188,222),(107,127,929,963)
    if air=='UPS': MASK[935:957,99:111]=MASK[192:214,902:915]=1 # red marks beside the doors
    for x0,x1,y0,y1 in REG[air][:2]: MASK[y0:y1,x0:x1]=1        # registration: written again, sharper, in extras()
    if air=='TasmanCargo': # titles and stripes are drawn again as clean shapes: dhl()
        Y=a[180,560].copy(); MASK[192:214,902:915]=MASK[935:957,99:111]=1; a[185:233,600:940]=Y; a[212:233,18:1024]=Y; a[927:975,75:410]=Y; a[954:975,0:1006]=Y
        for x0,x1,r0,r1 in ((46,155,109,127),(858,968,851,869)): a[r0:r1,x0:x1]=Y
        for x in range(790,852): # root fillet of the fin: yellow right up to its edge on both sides
            t=int(np.interp(x,[795,806,816,826,836,846,860],[908,904.5,900,894,885.5,875.5,861])); a[t:918,x]=Y; a[t-742:176,1013-x]=Y
        a[150:241,994:1024]=Y; a[241:270,980:1024]=a[250,900]; a[900:982,0:20]=Y; a[982,0:20]=a[982,300]; a[983:1012,0:20]=a[990,300]
    if air=='UPS': # root fillet of the fin: brown right up to its edge
        B=a[912,850].copy()
        for x in range(796,852): t=int(np.interp(x,[795,806,816,826,836,846,860],[906,902.5,898,892,883.5,873.5,859])); a[t:918,x]=B; a[t-742:176,1013-x]=B
    # windows of the doors, then outlines
    dot(a,(R1[0]+R1[1])//2+(0 if new else 1),199 if new else 199,3); dot(a,(L1[0]+L1[1])//2,941,3); ring(a,*R1,2); ring(a,*L1,2)
    if not new: dot(a,234,200,3); dot(a,780,942,3); ring(a,224,243,188,222,2); ring(a,770,789,929,963,2) # rear passenger doors
    ring(a,756,821,223,256); ring(a,309,341,221,257)
    acr(a,741,974,1002); acr(a,760,974,1002); dwn(a,975,743,759); dwn(a,998,743,759,2) # bulk door
    for c,r0,r1 in ((983,204,240),(997,204,240)): acr(a,c,r0,r1)                        # a rectangle at the nose tip that no 767 has
    dwn(a,206,985,997); dwn(a,237,985,997); acr(a,15,945,982); acr(a,30,945,982); dwn(a,948,17,30); dwn(a,979,17,30)
    heal(a); b=a.copy() # main cargo door on the left side and its sill plate: titles come from the other side
    ring(a,202,266,914,965); MASK[959:972,195:275]=1; heal(a)
    if air=='UPS': put(a,(152,326,919,941),541,-742,b); put(a,(186,402,941,960),428,-742,b); a[960:972,194:276]=BG
    if air=='ATI': b[213:221,727:845]=BG; a[213:221,727:845]=BG; a[954:963,155:273]=BG
    if air=='ATI': put(a,(158,290,919,931),571,-741,b); put(a,(158,285,931,961),571,-741,b); a[961:973,194:276]=BG
    if air=='AmazonAir': put(a,(133,397,917,963),484,-742,b); a[963:973,194:276]=BG
    return a
def blank(): # a white freighter: UPS picture without brown, titles and marks
    a=clean('UPS'); yy,xx=np.mgrid[0:1024,0:1024]
    wing=(xx>=103)&(yy>238.5+.6623*(xx-105)); win=(yy>190)&(yy<206)&(xx>940)|(yy>932)&(yy<948)&(xx<73)|(np.abs(xx-949.5)<3)&(yy>212)&(yy<228)|(np.abs(xx-63.8)<3)&(yy>954)&(yy<970)
    m=((yy<264)&~wing|(yy>886))&~win; m|=(yy>742)&(yy<=886)&(xx>600); a[m]=BG; e=(yy>232)&(yy<330)&(xx>99)&(xx<250)&(a[...,0]<150); a[e]=np.where(wing[e][:,None]&(xx[e]>104)[:,None],(176,183,186),BG); return a
def extras(im,sill=(150,150,150),plate=.2): # in the 4096 px picture: window and sill plate of the crew door, sill plate of the main cargo door
    d=ImageDraw.Draw(im); P=lambda s,h:(XL(s)*K-.5,YL(h)*K-.5)
    x,y=P(5.71,5.43); r=.085*18*K; d.ellipse([x-r,y-r*1.2,x+r,y+r*1.2],fill=(40,46,52))
    a,b=P(5.26,4.175),P(6.16,4.115); d.rectangle([a[0],a[1],b[0],b[1]],fill=(105,107,110))
    if sill: a,b=P(10.2,4.18),P(13.86,4.18-plate); d.rectangle([a[0],a[1],b[0],b[1]],fill=sill)
    return im
SL=.725; q=lambda x0,x1,y,h0,h1:[(x0-SL*(h0-y),h0),(x1-SL*(h0-y),h0),(x1-SL*(h1-y),h1),(x0-SL*(h1-y),h1)] # leaning bar: x0..x1 at height y, from h0 to h1
DHL=[[(667.8,187.3),(727,187.3),(731.8,188.6),(734.9,190.6),(736.8,193),(738,195.6),(738.6,198.5),(738.5,201.2),(737.5,203.4),(735.7,205.7),(731.2,212.1),(705.6,212.1),(713.2,201.6),(712.6,200.2),(658.7,200.2)], # letters traced from the outlines in the Tasman Cargo picture (right side, 1024 px coordinates)
 [(674.1,203.9),(699.8,203.9),(693.3,213.6),(694.2,216),(728.2,216),(725,220.3),(721.8,223.4),(718.4,225.9),(713.4,228.3),(707.4,229.8),(701,230.1),(655,230.1)],
 [(758.4,187.3),(785.8,187.3),(775.4,202.1),(788.1,202.1),(798.7,187.3),(826,187.3),(807.8,212.1),(740.4,212.1)],q(737.6,764.7,216.5,216,230.1),q(777.6,804.6,216.5,216,230.1),
 q(834.7,863.6,188.5,187.3,212.1),[(814.8,216),(876.7,216),(866.5,230.1),(820,230.1),(815.6,229.4),(812.2,227.6),(810.4,225.2),(810.2,222.8),(811.3,220.2),(813,218)]]
ST=((216.1,218.65),(221.65,224.25),(227.4,230.05)) # three stripes
def dhl(im): # titles and stripes on both sides and on the fin
    def draw(PP,box,col): # polygons in 1024 px coordinates, soft edges
        x0,y0,x1,y1=box; n=16; m=Image.new('L',((x1-x0)*n,(y1-y0)*n),0); d=ImageDraw.Draw(m)
        for P in PP: d.polygon([((x-x0)*n,(y-y0)*n) for x,y in P],fill=255)
        m=m.resize(((x1-x0)*K,(y1-y0)*K),Image.BOX); im.paste(Image.new('RGB',m.size,col),(x0*K,y0*K),m)
    R=(216,0,18); end=lambda x,y0,y1:[(x-SL*(y0-216.5),y0),(x-SL*(y1-216.5),y1)]
    def bars(L,rear,front,mid): # left of D and right of L, slanted beside the letters
        P=[]
        for y0,y1 in ST: a,b=end(659.,y0,y1); P.append([(rear,y0),a,b,(rear,y1)]); a,b=end(881.8,y0,y1); P.append([a,(front,y0),(front,y1),b])
        return P+[[(x0,y0),(x1,y0),(x1,y1),(x0,y1)] for x0,x1 in mid for y0,y1 in ST]
    draw(DHL+bars(0,615.5,916.5,[(24,607.5),(924.5,1024)]),(18,184,1024,234),R)
    mv=lambda PP,dx,dy,k=1,cx=0,cy=0:[[((x-cx)*k+cx+dx,(y-cy)*k+cy+dy) for x,y in P] for P in PP]
    draw(mv(DHL,-517.8,742),(75,926,410,976),R); draw(mv(bars(0,615.5,916.5,[(521,607.5),(924.5,1507)]),-517.8,742),(0,954,1006,976),R)
    for y in (216.5,224.5): # small holes beside the windscreen
        for x,dy in ((949.8,0),(64.2,742)): d=ImageDraw.Draw(im); d.ellipse([(x-1)*K,(y-1+dy)*K,(x+1)*K,(y+1+dy)*K],fill=(25,25,28))
    hinge(im,(214,178,60)); k=.3275; T=DHL+bars(0,611.,920.,[])
    for X,Y in ((64.4,125.3),(876.7,867.3)): draw([[((x-655)*k+X,(y-230.1)*k+Y) for x,y in P] for P in T],(int(X)-18,int(Y)-18,int(X)+92,int(Y)+4),R)
    return im
def text(im,s,cx,cy,h,col,font='LiberationSans-Regular.ttf',anchor='mm'): # h = height of the capitals in metres; cx, cy in 1024 px coordinates
    f=ImageFont.truetype('/usr/share/fonts/truetype/liberation/'+font,int(round(h*18.002*K/.716))); ImageDraw.Draw(im).text((cx*K,cy*K),s,font=f,fill=col,anchor=anchor)
LE=[(972,748),(966,754),(846,876),(836,886),(826,894.5),(816,900.5),(806,905),(795,908.5)] # front edge of the fin and its root fillet, left side
def edge(im,out=7.,inn=1.2): # the colour of the fin runs a little over its front edge, otherwise the edge gets a white seam
    a=np.asarray(im).astype('f4').copy(); src=a.copy()
    for side in (0,1):
        P=np.array(LE,float) if side==0 else np.array([(1013.76-x,y-742) for x,y in LE]); sg=1 if side==0 else -1; P=P[::-1] if side else P
        x0,x1=int((P[:,0].min()-9)*K),int((P[:,0].max()+4)*K); y0,y1=max(0,int((P[:,1].min()-9)*K)),int((P[:,1].max()+1)*K); yy,xx=np.mgrid[y0:y1,x0:x1]; Q=np.stack([(xx+.5)/K,(yy+.5)/K],-1); best=np.full(xx.shape,1e9); D=np.zeros(xx.shape); NN=np.zeros(xx.shape+(2,))
        for p,q_ in zip(P[:-1],P[1:]):
            d=q_-p; l=np.hypot(*d); d=d/l; n=np.array([d[1],-d[0]]); n=n if n[1]>0 else -n; w=Q-p; t=(w@d).clip(0,l); e=np.hypot(*(np.moveaxis(w,-1,0)-(t[None]*d[:,None,None]))); m=e<best-1e-9; best[m]=e[m]; D[m]=np.where((w@n)>0,e,-e)[m]; NN[m]=n   # D > 0 inside the fin
        m=(D<inn)&(D>-out); g=Q[m]+NN[m]*(inn+1.2-D[m])[:,None]; a[yy[m],xx[m]]=src[(g[:,1]*K).astype(int).clip(0,4095),(g[:,0]*K).astype(int).clip(0,4095)]
    return Image.fromarray(a.round().clip(0,255).astype('u1'))
def hinge(im,c): # rudder line, as in the other pictures
    d=ImageDraw.Draw(im); d.line([(996*K,747*K),(894*K,920*K)],fill=c,width=3); d.line([((1013.76-996)*K,5*K),((1013.76-894)*K,178*K)],fill=c,width=3)
def flag(im,cx,cy,w,canton): # US flag, w metres wide; the blue field faces forward
    n=int(w*18*K); m=int(n*.6); q=Image.new('RGB',(n,m),(236,236,236)); d=ImageDraw.Draw(q)
    for i in range(0,13,2): d.rectangle([0,i*m/13,n,(i+1)*m/13],fill=(190,30,45))
    b=[0,0,n*.42,m*7/13] if canton=='l' else [n*.58,0,n,m*7/13]; d.rectangle(b,fill=(45,55,110)); im.paste(q,(int(cx*K-n/2),int(cy*K-m/2)))
def fedex(): # white body, purple fin and tail, titles from FlightGear's FedEx MD-11 (the largest and cleanest FedEx lettering there), no invented markings
    PU=(43,0,124); m=np.asarray(Image.open(A_+'M11/Textures/FedEx/M1F-tex.png').convert('RGB')).astype('f4'); L=np.zeros((86,186,3),'f4')+BG
    L[:49]=m[919:968,655:841]; L[49:]=m[230:267,184:370] # upper part from its right side, lower part from its left side: each one is free of door lines there
    L[49:,179:]=BG; L[53:,:104]=BG; L[79:]=BG
    im=crisp(Image.fromarray(blank().round().clip(0,255).astype('u1'))); d=ImageDraw.Draw(im); S=lambda P,dy=0:[(x*K,(y+dy)*K) for x,y in P]
    F=[(966,744),(966,754),(846,876),(836,886),(826,894.5),(816,900.5),(806,905),(795,908.5),(692,1012),(692,1024),(1024,1024),(1024,744)] # front edge of the fin, then on in the same direction down to the belly
    big=Image.new('L',(4096,4096),0); q=ImageDraw.Draw(big); q.polygon(S(F),fill=255); q.polygon([((1013.76-x)*K,(y-742)*K) for x,y in F],fill=255)
    yy,xx=np.mgrid[0:4096,0:4096].astype('f4'); keep=((yy>1054)&(yy<2900))|((xx>=412)&(yy>954+.6623*(xx-420))&(yy<2900)); a=np.asarray(im).copy(); a[(np.asarray(big)>127)&~keep]=PU; im=edge(Image.fromarray(a))
    a=np.asarray(im).copy(); X,Yy=(xx+.5)/K,(yy+.5)/K; WH=a[int(880*K),int(780*K)].copy() # front of the purple: one straight line, also over the root fillet
    a[(X+Yy<1703.7)&(X>770)&(X<812)&(Yy>880)&(Yy<918)]=WH; a[((1013.76-X)+Yy+742<1703.7)&(X>201.8)&(X<243.8)&(Yy>138)&(Yy<176)]=WH; im=Image.fromarray(a); d=ImageDraw.Draw(im)
    H=2.25; w=H*172.5/50; z0=10.0; f=H/50*18.002 # FedEx letters 2.25 m high (estimate from the same author's A300, 757 and MD-11), beginning just ahead of the main cargo door
    lg=crisp(Image.fromarray(L.round().clip(0,255).astype('u1'))); lg=lg.resize((int(round(lg.width*f)),int(round(lg.height*f))),Image.LANCZOS); o=(5.25*f*K,2.*f*K) # corner of the F inside the piece
    for X,Y in ((XL(z0),YL(6.55)),(XR(z0+w),YR(6.55))): im.paste(lg,(int(round(X*K-o[0])),int(round(Y*K-o[1]))))
    for box,X,Y in (((866,134,943,160),930,851),((79,873,156,899),1013.76-930,851-742)): # white and orange FedEx on the fin
        t=crisp(Image.fromarray(m[box[1]:box[3],box[0]:box[2]].astype('u1'))); g=18.002/17.1; t=t.resize((int(t.width*g),int(t.height*g)),Image.LANCZOS); im.paste(t,(int(X*K-t.width/2),int(Y*K-t.height/2)))
    hinge(im,(96,72,150)); grey=(120,122,126)
    for X,Y in ((XL,YL),(XR,YR)): text(im,'The World On Time',X(3.75),Y(3.72),.22,grey)
    text(im,'N103FE',XL(39.6),YL(5.75),.3,(60,60,70),anchor='mm'); flag(im,XL(38.35),YL(5.75),.5,'l'); text(im,'N103FE',XR(39.6),YR(5.75),.3,(60,60,70)); flag(im,XR(38.35),YR(5.75),.5,'r')
    # grey belly, as on the other FedEx types of the same source
    a=np.asarray(im).copy(); g=np.array((180,180,180),'u1')
    for X,Y,s in ((XL,YL,1),(XR,YR,-1)):
        y0,y1=int(Y(2.42)*K),int(Y(1.7)*K); c0,c1=sorted((int(X(7.)*K),int(X(37.)*K))); r=a[y0:y1,c0:c1]; w_=(np.abs(r.astype(int)-230).max(2)<12); ww=np.mgrid[y0:y1,c0:c1]; 
        sz=(ww[1]/K-502.43)/18.002+26.91 if s>0 else (511.33-ww[1]/K)/18.002+26.91; hh=(1038.23-ww[0]/K)/18.002+.05 if s>0 else (296.22-ww[0]/K)/18.002+.05; w_&=(sz>9.5)|(((9.5-sz)/2.5)**2+((hh-1.75).clip(0)/.67)**2<1) # round front end
        if s<0: w_&=~((ww[1]>=412)&(ww[0]>954+.6623*(ww[1]-420)))
        r[w_]=g
    im=Image.fromarray(a); d=ImageDraw.Draw(im)
    for cx in (817,918): d.rectangle([(cx-33)*K,634*K,(cx+30)*K,680*K],fill=(230,230,230)); text(im,'103',cx,659,1.45,(25,25,25)) # nose gear door: last figures of the registration
    return extras(im,None)
SRC={'UPS':'UPS','DHL':'TasmanCargo','AmazonAir':'AmazonAir','ATI':'ATI'}
for n in sys.argv[1:] or ['UPS','FedEx','DHL','AmazonAir','ATI','Default']:
    if n=='FedEx': im=fedex()
    else:
        a=blank() if n=='Default' else clean(SRC[n]); 
        if n=='Default': a[634:680,784:847]=a[634:680,884:948]=BG
        im=crisp(Image.fromarray(a.round().clip(0,255).astype('u1')))
        if n in('UPS','DHL','AmazonAir'): im=edge(im)
        if n=='DHL': im=dhl(im)
        im=extras(im,plate=.07 if n=='DHL' else .2); g=REG.get(SRC.get(n))
        if g and g[2]:
            for x0,x1,y0,y1 in g[:2]: text(im,g[2],(x0+x1)/2,(y0+y1)/2,.31,g[3],g[4])
        if n=='ATI': # the small line under the title again, sharper
            f=ImageFont.truetype('/usr/share/fonts/truetype/liberation/LiberationSans-BoldItalic.ttf',30); t='AIR TRANSPORT INTERNATIONAL'; f=ImageFont.truetype(f.path,30*110.5*K/f.getlength(t)); d=ImageDraw.Draw(im); [d.text((x*K,y*K),t,font=f,fill=(62,62,70),anchor='mm') for x,y in ((784.8,216.4),(213.6,957.9))]
        if n=='Default': hinge(im,(196,198,200))
    im.save(OUT+n+'.png'); print(n,im.size)
