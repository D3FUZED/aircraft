# parts.py : the small pictures of the 777F, all drawn here (no photo, nothing copied): the hold (hold.png with hold.json) and the front of the fan and the landing light in the wing root (own5.png, laid out like the source's AFR5).
import json,math,os,random
import numpy as np
from PIL import Image,ImageDraw,ImageFilter
D=os.path.dirname(os.path.abspath(__file__))+'/tex/'; os.makedirs(D,exist_ok=True); rnd=random.Random(7)
# ---- the hold: 100 pixels a metre, drawn three times larger. Each piece: x, y, w, h in pixels, metres wide, metres high
AT={'floor':(0,0,580,320,5.8,3.2),'dfloor':(0,330,580,372,5.8,3.72),'end':(0,712,580,310,5.8,3.1),'wall':(590,0,320,400,3.2,4.0),'ceil':(920,0,320,344,3.2,3.44),'doorin':(590,410,372,360,3.72,3.6),
    'lfloor':(970,410,340,246,3.4,2.46),'lwall':(970,666,246,190,2.46,1.9),'lend':(590,780,370,172,4.6,1.72),'lceil':(970,866,246,140,2.46,4.6)}
SZ=(1400,1040); K=3; S=100*K; im=Image.new('RGB',(SZ[0]*K,SZ[1]*K),(120,120,120))
def piece(n,col): # a clean piece to draw on, in metres from its lower left corner
    x,y,w,h,mw,mh=AT[n]; I=Image.new('RGB',(w*K,h*K),col); d=ImageDraw.Draw(I); fx,fy=w*K/mw,h*K/mh
    def box(x0,y0,x1,y1,c,o=None,wd=1):
        if x1*fx-1>=x0*fx and y1*fy-1>=y0*fy: d.rectangle([x0*fx,I.height-y1*fy,x1*fx-1,I.height-y0*fy-1],fill=c,outline=o,width=wd)
    return I,box,(lambda P,c,wd: d.line([(a*fx,I.height-b*fy) for a,b in P],fill=c,width=max(1,int(wd*fx)))),(lambda cx,cy,r,c: d.ellipse([(cx-r)*fx,I.height-(cy+r)*fy,(cx+r)*fx,I.height-(cy-r)*fy],fill=c)),d
def put(n,I,grain=3):
    a=np.asarray(I).astype('f4'); g=np.random.RandomState(len(n)*7).normal(0,grain,a.shape[:2]); g=sum(np.roll(g,(i,j),(0,1)) for i in range(3) for j in range(3))/3; x,y=AT[n][:2]; im.paste(Image.fromarray((a+g[...,None]).clip(0,255).astype('u1')),(x*K,y*K))
DECK,TRAY,ROLL,RAIL,YEL=(97,101,104),(168,172,175),(58,60,62),(186,189,192),(214,172,40)
def trays(box,X,L,y0=0.): # roller trays along the hold: a bright channel with dark rollers in it
    for x in X:
        box(x-.075,y0,x+.075,L,TRAY); box(x-.052,y0,x+.052,L,(120,124,127))
        for i in range(int((L-y0)/.16)+1): y=y0+.05+i*.16; box(x-.046,y,x+.046,min(L,y+.085),(204,206,208)); box(x-.046,y+.03,x+.046,min(L,y+.05),(236,237,238))
def rails(box,c,L): # guides at the sides and in the middle, with the locks between two pallets
    for x in (c-2.56,c+2.56): box(x-.04,0,x+.04,L,RAIL); box(x-.012,0,x+.012,L,(110,112,114))
    box(c-.035,0,c+.035,L,RAIL)
I,box,ln,dot,d=piece('floor',DECK)
for y in np.arange(.4,3.2,.8): box(0,y-.006,5.8,y+.006,(72,75,78)) # joints of the floor plates
for x in (.18,5.62): box(x-.1,0,x+.1,3.2,(76,79,82))
trays(box,[2.9+s*x for s in(-1,1) for x in(.42,1.0,1.62,2.2)],3.2); rails(box,2.9,3.2)
for x in (2.9-2.2,2.9-1.62,2.9-1.0,2.9-.42,2.9+.42,2.9+1.0,2.9+1.62,2.9+2.2): box(x-.09,.0,x+.09,.055,YEL); box(x-.05,.01,x+.05,.045,(60,58,50)) # locks at the end of every place
for x in (2.9-1.31,2.9+1.31): box(x-.11,1.45,x+.11,1.75,(42,43,45)); box(x-.08,1.53,x+.08,1.67,(150,92,40)) # driven roller
put('floor',I)
I,box,ln,dot,d=piece('dfloor',(150,154,157)) # in the doorway: plates full of balls, so that a pallet can turn
for x in np.arange(0,5.8,.725): box(x-.006,0,x+.006,3.72,(104,108,111))
for y in np.arange(0,3.73,.93): box(0,y-.006,5.8,y+.006,(104,108,111))
for x in np.arange(.09,5.8,.145):
    for y in np.arange(.08,3.72,.145): dot(x,y,.026,(92,96,99)); dot(x-.005,y+.006,.015,(232,234,236))
box(0,0,.16,3.72,(196,199,201)); [box(.02,y,.14,y+.18,(60,62,64)) for y in np.arange(.1,3.6,.36)] # rollers on the sill
[box(5.64,y,5.8,y+3.72,(196,199,201)) for y in (0,)]; [box(5.66,y,5.78,y+.18,(60,62,64)) for y in np.arange(.1,3.6,.36)]
for x,y in ((1.5,.93),(1.5,2.79),(4.3,.93),(4.3,2.79),(2.9,1.86)): box(x-.17,y-.11,x+.17,y+.11,(44,45,47)); box(x-.13,y-.07,x+.13,y+.07,(150,92,40))
put('dfloor',I,2)
LIN,SEAM=(213,212,204),(176,175,168)
I,box,ln,dot,d=piece('wall',LIN)
for x in np.arange(0,3.2,.533): box(x-.007,0,x+.007,4.0,SEAM); box(x+.007,0,x+.02,4.0,(226,225,218))
box(0,0,3.2,.34,(168,168,163)); box(0,.33,3.2,.36,(120,121,120)) # kick plate
for x in np.arange(.267,3.2,.533): box(x-.17,.44,x+.17,.62,(188,187,181),(150,150,145),K); [box(x-.14,y,x+.14,y+.012,(140,140,136)) for y in(.48,.515,.55,.585)] # vents above it
box(0,1.72,3.2,1.735,SEAM); box(0,2.9,3.2,2.915,SEAM)
box(.35,1.95,.62,2.32,(196,52,44)); box(.38,2.02,.59,2.25,(238,236,230)) # sign, only a coloured plate
for x in (1.05,2.65): dot(x,1.2,.03,(120,121,120))
put('wall',I,2)
I,box,ln,dot,d=piece('ceil',(222,221,214))
for x in np.arange(0,3.2,.533): box(x-.006,0,x+.006,3.44,SEAM)
for y in (.72,2.72): box(0,y-.09,3.2,y+.09,(196,196,190)); [box(x,y-.065,x+1.2,y+.065,(255,255,250)) for x in (.2,1.8)]
box(0,1.68,3.2,1.76,(178,178,172)); put('ceil',I,1.5)
I,box,ln,dot,d=piece('end',(202,201,194)) # front and rear wall with the big net
box(0,0,5.8,.3,(150,151,150))
for x in np.arange(-3.2,9,.42): ln([(x,0),(x+3.1,3.1)],(146,140,116),.018); ln([(x+3.1,0),(x,3.1)],(146,140,116),.018)
for x in (.95,1.9,2.9,3.9,4.85): box(x-.035,0,x+.035,3.1,(178,170,140))
put('end',I,2)
I,box,ln,dot,d=piece('doorin',(196,195,187)) # inside of the main deck door: frames and lining, the hinge above, the latches below
for x in np.linspace(0,3.72,8): box(x-.045,0,x+.045,3.6,(168,169,164)); box(x-.012,0,x+.012,3.6,(214,213,206))
for y in (.62,1.5,2.4,3.1): box(0,y-.03,3.72,y+.03,(172,173,168))
for i in range(7): x=(i+.5)*3.72/7; box(x-.19,.72,x+.19,1.4,(210,209,201),(160,160,155),K); box(x-.19,1.62,x+.19,2.28,(210,209,201),(160,160,155),K); box(x-.19,2.52,x+.19,3.0,(210,209,201),(160,160,155),K)
box(0,0,3.72,.2,(120,123,126)); [box(x-.06,.02,x+.06,.24,(206,208,210)) for x in np.linspace(.23,3.49,8)]; box(0,.27,3.72,.33,(206,164,40)) # latches
box(0,3.42,3.72,3.6,(130,133,136)); [box(x-.08,3.3,x+.08,3.55,(200,202,204)) for x in (.55,1.86,3.17)]
put('doorin',I,2)
I,box,ln,dot,d=piece('lfloor',(104,108,111))
for y in (.615,1.845): box(0,y-.006,3.4,y+.006,(78,81,84))
trays(box,[1.7+s*x for s in(-1,1) for x in(.3,.95,1.42)],2.46); [box(x-.03,0,x+.03,2.46,RAIL) for x in (.05,3.35)]; box(1.7-.025,0,1.7+.025,2.46,RAIL)
for x in (.28,.75,1.4,2.0,2.65,3.12): box(x-.08,0,x+.08,.045,YEL)
box(1.7-.62-.08,1.1,1.7-.62+.08,1.32,(44,45,47)); box(1.7+.62-.08,1.1,1.7+.62+.08,1.32,(44,45,47)); put('lfloor',I)
I,box,ln,dot,d=piece('lwall',(206,206,198))
for x in np.arange(0,2.46,.615): box(x-.006,0,x+.006,1.9,SEAM)
box(0,0,2.46,.2,(160,161,157)); box(0,.95,2.46,.96,SEAM); put('lwall',I,2)
I,box,ln,dot,d=piece('lend',(198,198,190)); [box(x-.008,0,x+.008,1.72,SEAM) for x in np.arange(.57,4.6,.575)]; box(0,0,4.6,.16,(160,161,157)); put('lend',I,2)
I,box,ln,dot,d=piece('lceil',(214,213,206)); box(0,2.2,2.46,2.4,(190,190,184)); box(.6,2.24,1.86,2.36,(255,255,248)); put('lceil',I,1.5)
im.resize(SZ,Image.LANCZOS).save(D+'hold.png'); json.dump(dict(size=SZ,at=AT),open(D+'hold.json','w'))
# ---- own5: only the places that our objects use; the rest is plain grey
N=2048; a=np.full((N,N,3),(128,130,133),'f4')
def region(u0,v0,u1,v1): return slice(int((1-v1)*N),int((1-v0)*N)+1),slice(int(u0*N),int(u1*N)+1)
def grid(sl,k=4): # finer points of a region, in picture coordinates
    y0,y1,x0,x1=sl[0].start,sl[0].stop,sl[1].start,sl[1].stop; Y,X=np.mgrid[y0*k:y1*k,x0*k:x1*k]; return (X+.5)/k/N,1-(Y+.5)/k/N,k
def lay(sl,c,k): h,w=c.shape[0]//k,c.shape[1]//k; a[sl]=c.reshape(h,k,w,k,3).mean((1,3))
sl=region(.085,.852,.229,.998); U,V,k=grid(sl); cx,cy,R=.157,.9255,.0643; r=np.hypot(U-cx,V-cy)/R; t=np.arctan2(V-cy,U-cx) # the fan, seen from the front: 22 wide curved blades with a bright front edge
sw=.62*np.clip(r-.34,0,1)-1.05*np.clip(r-.62,0,1)**1.6*1.3; ph=((t+sw)*22/(2*math.pi))%1.0 # how far round from the front edge of the blade
c=np.zeros(U.shape+(3,),'f4'); c[...]=(20,21,23); body=np.array([66,69,73],'f4'); sh=(1-ph)[...,None]; bl=(ph<.80)&(r>.33); c=np.where(bl[...,None],body*(.45+.85*sh)+4,c)
e=np.clip(1-ph*(2*math.pi*r*1.44/22)/.045,0,1)*(r>.36); c=c*(1-e[...,None])+np.array([186,189,193])*e[...,None]
c=np.where((r<=.345)[...,None],np.array([30,31,33])*(1.25-.7*r[...,None]/.345),c); q=np.abs(r-.045-.30*((t+2.2)%(2*math.pi))/(2*math.pi)*.62); comma=(((t+2.2)%(2*math.pi))>.7)&(q<.026)&(r<.25); c=np.where(comma[...,None],np.array([236,236,236]),c) # the white sign on the cone that shows whether it turns
c=np.where(((r>.345)&(r<.365))[...,None],np.array([96,99,103]),c); c=np.where((r>.985)[...,None],np.array([84,87,90]),c); lay(sl,c,k)
sl=region(.045,.645,.126,.835); U,V,k=grid(sl); g=np.interp(V,[.655,.70,.735,.752,.775,.825],[92,120,176,226,182,150]); c=np.stack([g*.985,g,g*1.02],-1); r=np.hypot(U-.0936,V-.7318)/.0122 # bare metal at the wing root, bright in the bend, and the landing light behind its glass
c=np.where((r<1)[...,None],np.array([58,64,72])+np.clip(1-r,0,1)[...,None]*np.array([150,156,160]),c); c=np.where(((r>.88)&(r<1.05))[...,None],np.array([120,124,128]),c); c=np.where((r<.22)[...,None],np.array([246,247,242]),c); lay(sl,c,k)
Image.fromarray(a.clip(0,255).astype('u1')).save(D+'own5.png')
# ---- wings: the source's picture without the walkway for passengers (dotted) and the dark strip beside it, on top of the wing at the body. A freighter needs neither (a guess: no photo from above)
w=np.asarray(Image.open(D+'../../b77w/tex/AFR6.png').convert('RGB')).copy(); m=Image.new('L',(w.shape[1],w.shape[0]),0); k=w.shape[1]/900
for q in([(690,690),(783,556),(808,562),(712,704)],[(712,742),(786,612),(836,612),(834,640),(748,760)]): ImageDraw.Draw(m).polygon([(x*k,y*k) for x,y in q],fill=255)
w[np.asarray(m)>0]=np.median(w[int(600*k):int(620*k),int(690*k):int(715*k)].reshape(-1,3),0); Image.fromarray(w).save(D+'AFR6.png')
print('hold.png own5.png AFR6.png')
