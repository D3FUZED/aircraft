# usage: paint.py   -> dev/pc24/pc24_Default.png (4096 x 2048): a plain white PC-24, drawn from numbers alone (lines.py, places.py). Nothing of the source's picture or of a photo is in it.
import os,sys,math,numpy as np
from PIL import Image
HERE=os.path.dirname(os.path.abspath(__file__)); W4=os.path.dirname(os.path.dirname(HERE)); sys.path[:0]=[W4,HERE]
from scipy.ndimage import distance_transform_edt as edt
import bpy,shape as S,places as T,lines as L,root as Q
A=np.array; R_=np.radians; K=2; W,H=T.W*K,T.H*K; o=np.full((H,W,3),244.,'f4')
WHITE=244; LINE=(199,202,206); RUBBER=(160,163,168); METAL=(196,200,206); GLASS=(30,35,43)
def mirror(n): # polished metal, painted as what it mirrors: n is how much a place looks up (1) or down (-1). The sky, brightest just over the horizon; a sharp dark line where the land begins; the ground, lighter towards one's feet
    return np.stack([np.interp(n,[-1,-.62,-.30,-.05,-.005,.012,.10,.26,.60,1.],c) for c in((168,150,112,66,46,226,236,190,172,204),(164,147,110,66,47,232,241,204,190,215),(155,140,105,67,50,238,245,220,209,226))],-1).astype('f4')
def region(u0,v0,u1,v1): # a part of the picture, in pixels of 2048 x 1024: slice, and the middle of every pixel
    a=[int(round(q*K)) for q in(u0,v0,u1,v1)]; a[0],a[1]=max(a[0],0),max(a[1],0); a[2],a[3]=min(a[2],W),min(a[3],H); sl=(slice(a[1],a[3]),slice(a[0],a[2])); u,v=np.meshgrid((np.arange(a[0],a[2])+.5)/K,(np.arange(a[1],a[3])+.5)/K); return sl,u,v
def mix(sl,c,k): k=np.clip(k,0,1)[...,None]; o[sl]=o[sl]*(1-k)+A(c,'f4')*k
class Area: # a region with places in metres (a along, b across) and pixels a metre
    def __init__(s,box,ab,px): s.sl,u,v=region(*box); s.a,s.b=ab(u,v); s.px=px*K
    def cut(s,x0,x1,y0,y1): # the part of it round a box in metres
        m=(s.a>x0)&(s.a<x1)&(s.b>y0)&(s.b<y1); r=np.nonzero(m.any(1))[0]; c=np.nonzero(m.any(0))[0]
        if not len(r) or not len(c): return None
        q=object.__new__(Area); i=(slice(r[0],r[-1]+1),slice(c[0],c[-1]+1)); q.a,q.b,q.px=s.a[i],s.b[i],s.px; q.sl=(slice(s.sl[0].start+r[0],s.sl[0].start+r[-1]+1),slice(s.sl[1].start+c[0],s.sl[1].start+c[-1]+1)); return q
    def dist(s,P): P=A(P); d=S.edge(np.stack([s.a,s.b],-1),P); return np.where(S.inside(np.stack([s.a,s.b],-1),P),-d,d) # to an outline, inside is negative
    def near(s,P,m=.08): P=A(P); return s.cut(P[:,0].min()-m,P[:,0].max()+m,P[:,1].min()-m,P[:,1].max()+m)
    def fill(s,P,c,grow=0.,k=1.,m=.12):
        q=s.near(P,m+max(0,grow))
        if q: mix(q.sl,c,k*np.clip((grow-q.dist(P))*q.px+.5,0,1))
        return q
    def ring(s,P,c,w,at=0.,k=1.):
        q=s.near(P,.05+w+abs(at))
        if q: mix(q.sl,c,k*np.clip((w/2-abs(q.dist(P)-at))*q.px+.5,0,1))
    def line(s,P,c,w,k=1.):
        P=A(P,float); q=s.near(P,.03+w)
        if q: mix(q.sl,c,k*np.clip((w/2-S.edge(np.stack([q.a,q.b],-1),P,False))*q.px+.5,0,1))
    def dot(s,x,y,r,c,k=1.):
        q=s.cut(x-r-.03,x+r+.03,y-r-.03,y+r+.03)
        if q: mix(q.sl,c,k*np.clip((r-np.hypot(q.a-x,q.b-y))*q.px+.5,0,1))
B={}
for sd,mid in((1,T.LEFT),(-1,T.RIGHT)):
    hi,lo=mid-1.62*T.KY,mid+2.12*T.KY; f=(lambda u,v:(S.X0+(u-6)/T.KX,(T.LEFT-v)/T.KY)) if sd>0 else (lambda u,v:(S.X0+(T.W-u-6)/T.KX,(T.RIGHT-v)/T.KY)); B[sd]=Area((0,(0 if sd>0 else 317),2048,(317 if sd>0 else 632)),f,100.)
side=lambda P:L.side_s(P); xy=lambda x,y:(x,float(T.s_of(x,S.at(x,y)))); xt=lambda x,d:(x,float(T.s_of(x,R_(d))))
def way(P): P=S.walk([tuple(p) for p in P],.06); return [xy(*p) for p in P] # a line given by places on the side
girth=lambda x,d0,d1,n=40:[xt(x if np.isscalar(x) else x(d),d) for d in np.linspace(d0,d1,n)]
def soft(P,n=3): # corners cut off a little
    P=A(P)
    for _ in range(n): q=np.roll(P,-1,0); l=np.linalg.norm(q-P,axis=1)[:,None]; k=np.minimum(.25,.035/np.maximum(l,1e-9)); P=np.stack([P+(q-P)*k,q-(q-P)*k],1).reshape(-1,2)
    return P
PIC=lambda s,y:(s-8.408,y) # places read off the maker's straight side picture: metres from the nose tip, height over the middle line
def poly(P,n=6): return side(L.rounded_poly(P,[.05]*len(P) if np.isscalar(n) else n)) # an outline on the side, corners cut round
def patch(k,h): # the place with more pixels that belongs to an outline, in the same metres
    u,v,w,g=T.BIT[k]; h=A(h); lo,hi=h.min(0),h.max(0); return Area((u-3,v-3,u+w+3,v+g+3),lambda x,y:(lo[0]+(x-u)/w*(hi[0]-lo[0]),hi[1]-(y-v)/g*(hi[1]-lo[1])),min(w/(hi[0]-lo[0]),g/(hi[1]-lo[1])))
def soft_in(q,d,w): return np.clip(-d/w,0,1) # 0 at the edge, 1 further in than w
def pane(a,g,front): # clear glass by day: the sky on it, and dimly the panel, the seats and the pane across
    q=a.fill(g,(66,73,80)); g=A(g); d=q.dist(g); lo,hi=g.min(0),g.max(0); u=(q.a-lo[0])/(hi[0]-lo[0]); v=(q.b-lo[1])/(hi[1]-lo[1]); k=np.clip(-d*q.px+.5,0,1)
    mix(q.sl,(124,133,141),k*np.clip(v*1.1-.25,0,1)*.75)
    blob=lambda x,y,rx,ry,c,o_:mix(q.sl,c,k*o_*np.clip((1-np.hypot((u-x)/rx,(v-y)/ry))*4,0,1))
    if front: mix(q.sl,(38,40,43),k*.85*np.clip((.30-.10*u-v)*9,0,1)); blob(.80,.42,.09,.30,(40,45,52),.55)
    else: mix(q.sl,(166,174,180),k*.62*np.clip(np.minimum(np.minimum(u-.16-.30*(1-v)*.6,.86-u),np.minimum(v-.30,.86-v))*18,0,1)); blob(.42,.40,.10,.36,(42,44,47),.85); blob(.42,.20,.17,.24,(42,44,47),.85); blob(.74,.42,.085,.34,(50,52,55),.80); blob(.74,.18,.14,.24,(50,52,55),.80); mix(q.sl,(40,45,51),k*.8*np.clip((.16-v)*12,0,1))
    a.ring(g,(18,20,23),.012,-.004)
def window(a,g,kind): # grey glass in a dark edge of a centimetre; some blinds are down
    q=a.fill(g,(74,80,86)); d=q.dist(g); g=A(g); v=(q.b-g[:,1].min())/np.ptp(g[:,1]); u=(q.a-g[:,0].min())/np.ptp(g[:,0]); k=np.clip(-d*q.px+.5,0,1); mix(q.sl,(128,135,141),k*np.clip(v-.35,0,1)*1.1); mix(q.sl,(49,52,56),k*np.clip(.42-v,0,1)*1.5)
    if kind: y=(.50,.045)[kind-1]; mix(q.sl,(212,209,202),k*np.clip((v-y)*np.ptp(g[:,1])*q.px,0,1)); mix(q.sl,(150,148,143),k*np.clip((.012-abs((v-y)*np.ptp(g[:,1])))*q.px,0,1)); mix(q.sl,(180,178,172),k*.35*np.clip((.06+d)/.06,0,1)*(v>y))
    a.ring(g,(27,30,34),.013,-.0055)
def grille(a,g,fine=False): # round: level bars with one upright one on the left, a fine grid on the right
    g=A(g); c=(g.min(0)+g.max(0))/2; a.fill(g,(38,38,38)); q=a.near(g,.02); d=q.dist(g); k=np.clip((-d-.006)*q.px+.5,0,1); w,h=(.021,.0040) if fine else (.026,.0062)
    for z in(q.a-c[0],q.b-c[1]) if fine else (q.b-c[1],): mix(q.sl,(158,160,162),k*np.clip((h-abs((z+w/2)%w-w/2))*q.px+.5,0,1)*.9)
    if not fine: mix(q.sl,(158,160,162),k*np.clip((.006-abs(q.a-c[0]))*q.px+.5,0,1)*.9)
    a.ring(g,(176,179,182),.008,-.004)
def eye(a,g): # clear glass over a grey shining tray; dark along its outer edge and at the rear, where five lamps sit side by side
    q=a.fill(g,(150,155,160)); d=q.dist(g); g=A(g); X=np.stack([q.a,q.b],-1); k=np.clip(-d*q.px+.5,0,1); R=S.edge(X,L.belly_s(L.EYE[8:12]),False); U=S.edge(X,L.belly_s(L.EYE[1:7]),False)
    mix(q.sl,(196,201,205),k*np.clip(1-abs(U-.135)/.045,0,1)*.7); mix(q.sl,(62,65,69),k*np.clip((.060-U)/.05,0,1)*.85); mix(q.sl,(50,52,55),k*np.clip((.215-R)/.07,0,1)); mix(q.sl,(60,63,66),k*np.clip((.022+d)/.018,0,1)*.6)
    for x,z in L.EYES:
        x,y=L.belly_s([(x,z)])[0]; a.dot(x,y,.0285,(150,154,158)); a.dot(x,y,.0225,(88,92,96)); a.dot(x,y,.0155,(212,215,217)); a.dot(x-.004,y+.005,.0065,(252,252,250))
    a.ring(g,(44,45,47),.009,-.004)
def box_(g): g=A(g); return g.min(0),g.max(0)
def lid(a,g,marks,hinge=None): # a panel with black latches: marks are (x, y) from its middle and how far they are turned
    lo,hi=box_(g); c=(lo+hi)/2; a.ring(g,(188,191,195),.007,-.004)
    for x,y,t,l in marks: e=A([math.cos(t),math.sin(t)])*l/2; p=c+[x,y]; a.line([p-e,p+e],(26,28,31),.015) if l>.02 else a.dot(*p,.012,(26,28,31))
    if hinge is not None: a.line([(lo[0]+.012,lo[1]+.03),(lo[0]+.012,hi[1]-.03)],(200,203,206),.010)
FUELM=[(-.0,.10,1.57,.045),(.155,.10,.8,.05),(.165,.0,0,.01),(.0,-.10,1.57,.045),(.155,-.10,-.8,.05)]; TOILM=[(.115,.055,0,.045),(.115,-.055,0,.045)]; POWM=[(-.11,.078,1.57,.034),(.0,.078,1.57,.034),(.11,.078,1.57,.034),(.142,.0,0,.034),(-.142,.0,0,.034)]
def louvre(a,g): lo,hi=box_(g); [a.line([(x-.006,y-.026),(x+.006,y+.026)],(38,41,45),.009) for y in(lo[1]+(hi[1]-lo[1])*.27,lo[1]+(hi[1]-lo[1])*.73) for x in np.linspace(lo[0]+.022,hi[0]-.022,14)]
def cut_out(a,k,h): # draws one of the cut out pieces
    if k=='black': a.fill(h,(36,36,36))
    elif k in('pane_f','pane_s'): pane(a,h,k=='pane_f')
    elif k=='rubber': a.ring(side(L.DOOR),RUBBER,L.RUBBER+.004,L.RUBBER/2)
    elif k[:3]=='win': window(a,h,int(k[3]))
    elif k[:6]=='grille': grille(a,h,k=='grille2')
    elif k=='eye': eye(a,h)
    elif k=='fuel': lid(a,h,FUELM)
    elif k=='toilet': lid(a,h,TOILM,1)
    elif k=='power': lid(a,h,POWM)
    elif k=='louvre': louvre(a,h)
done=set()
for sd in(1,-1):
    b=B[sd]; mark=lambda P,c,w:b.line([xy(*PIC(*p)) for p in P],c,w); at_=lambda s_,y:xy(*PIC(s_,y))
    # joints of the skin
    b.line(girth(-7.908,0,180),(142,146,151),.009,.95) # the nose cone, of another material; strips of metal on it lead lightning away
    for d in(28,72,112,158): b.line([xt(x,d) for x in np.linspace(-8.30,-7.93,9)],(226,228,231),.010)
    for x,d0,d1 in((-3.42,0,112),(-1.25,0,112),(.72,0,96),(2.80,18,122)): b.line(girth(x,d0,d1),LINE,.007,.45)
    s1=lambda X,Y:((X/1.8-28)/178.9,.4515-((Y-66)/1.8)/178.9)
    door=poly([PIC(*s1(X,Y)) for X,Y in((525,344),(553,520),(545,553),(271,559),(269,470),(300,438))],[.06,.06,.08,.08,.06,.06]); b.ring(door,(186,189,193),.007,0.) # hatch in the nose
    for P,w,c in((((296,500),(328,490)),.026,(62,66,71)),(((477,433),(511,422)),.026,(62,66,71)),(((340,530),(342,566)),.024,(30,32,35)),(((495,525),(498,560)),.024,(30,32,35))): mark([s1(*p) for p in P],c,w)
    p=at_(2.018,-.530); b.dot(*p,.056,(96,99,103)); b.dot(*p,.049,(214,216,218)); b.dot(*p,.020,(150,153,157)) # round plate that the vane sits on
    for X,Y in((693,405),(693,523),(856,463)): x,y=s1(X,Y); mark([(x-.022,y+.010),(x+.022,y+.010)],(198,104,100),.008); mark([(x-.040,y-.010),(x+.040,y-.010)],(190,160,158),.006) # red words
    for X in(570,586,602): b.fill([at_(*s1(x,y)) for x,y in((X,610),(X+12,610),(X+20,628),(X+6,630))],(28,30,33)) # three slanted slots low on the nose, and a small plate in front of them
    b.ring([at_(*s1(x,y)) for x,y in((524,620),(551,620),(563,632),(540,634))],LINE,.007)
    # cockpit, windows, doors, panels: here as they show from afar; from close by they have places with more pixels
    reg=L.regions(sd)
    for k,h in reg:
        cut_out(b,k,L.past(h) if k=='black' else h)
        if k in T.BIT and k not in done: done.add(k); a=patch(k,h); o[a.sl]=(36,36,36) if k[:4]=='pane' else (244,244,244); cut_out(a,k,h)
    ex=side(L.rounded(*L.EXIT,.085)); b.ring(ex,RUBBER,.040,.004); b.fill(side(L.rounded(-.815,-.695,.150,.186,.006)),(186,48,44)) # emergency exit
    if sd>0:
        b.ring(side(L.cargo(5)),(136,140,145),.010,.001) # the cargo door shows only a joint
        x0,x1,y0,y1=L.HANDLE; h=side(L.rounded(x0,x1,y0,y1,.016)); b.fill(h,(224,226,229)); b.ring(h,(128,132,137),.007,-.002); b.line([xy(x0+.012,y1-.055),xy(x1-.012,y1-.055)],(150,154,158),.006); b.fill(side(L.rounded(x1+.045,x1+.155,-.745,-.690,.006)),(196,199,203),0,.8) # its handle, with a label behind it
        hr=side(L.rounded(-3.922,-3.838,-.741,-.452,.012)); b.fill(hr,(222,225,228)); b.ring(hr,(112,116,122),.008,-.002); b.line([xy(-3.920,-.500),xy(-3.840,-.500)],(130,134,140),.007) # handle of the front door
        b.line([xy(-3.985,-.545),xy(-3.945,-.505)],(110,114,120),.010); b.fill(side(L.rounded(-4.085,-3.965,-.625,-.570,.01)),(196,199,203),0,.8)
        s2=lambda X,Y:((X/1.8+1022)/178.9,.4515-((Y-155)/1.8)/178.9)
        for X,Y in((1183,398),(1536,398),(1188,540),(1183,566),(1255,568),(1324,570),(1463,578),(1522,581),(1536,566)): b.dot(*at_(*s2(X,Y)),.017,(34,37,41)) # its latches
        q=[xy(x,.207) for x in np.linspace(L.C1[0]+.05,L.C1[1]-.05,26)]; [b.dot(*p,.007,(136,140,145)) for p in q] # and its hinge
    b.dot(*xy(-3.515,-.530),.029,(26,28,31)); b.dot(*xy(-3.515,-.530),.029-.010,(48,52,57)) # round port behind the front door
    # the edge of the fairing is a crease: a hint of shade above it, and it catches the light
    f=L.fair_s(); i_=[int(np.argmax(f[:,0]>u)) for u in(-3.7,-3.35,-3.0)]+[len(f)-1]; [(b.line(f[i:j+1]+[0,.008],(206,209,213),.012,.8*k),b.line(f[i:j+1]+[0,-.010],(252,252,252),.014,.9*k)) for i,j,k in zip(i_,i_[1:],(.25,.6,1.))] # fades out at its front end
    mark([(10.605,-.93),(10.615,-1.31)],LINE,.008); mark([(10.74,-.865),(11.18,-.895)],LINE,.007); b.dot(*at_(11.01,-.857),.014,(40,43,47)); mark([(10.82,-1.27),(10.90,-1.25)],(84,88,94),.012); mark([(10.88,-1.29),(10.95,-1.28)],(84,88,94),.012)
    # the slanted joints of the tail
    mark([(13.982,.166),(13.654,-.3485),(13.399,-.700)],(190,193,197),.008); mark([(14.993,.150),(14.67,-.3485)],(190,193,197),.008); mark([(13.654,-.3485),(14.2,-.3485),(14.67,-.3485)],(190,193,197),.008)
    if sd<0: # small holes on the right side of the tail
        for j in range(4):
            for i in range(13-j): s_=14.17+.026*i+.013*j; b.dot(*at_(s_,-.374-.025*j-.050*(s_-14.17)),.0095,(52,56,61))
    # the black rubber line between wing and fairing, where the fairing starts on the wing
    cs=Q._cols(); s=A([(c[0][0],Q._s(c)[0]) for c in cs]); n=len(Q.CU); E=A(S.walk([tuple(p) for p in s],.03,True)); q=b.near(E,.05); P=np.stack([q.a,q.b],-1); d=q.dist(E); mix(q.sl,(38,38,38),np.clip((d+.004)*q.px,0,1)*np.clip((.013-d)*q.px+.5,0,1)*(S.edge(P,s[n+1:],False)<S.edge(P,s[:n+2],False)+.004)*(q.a<.80)) # on top of the wing the fairing has too little room in the picture for a line: there it is painted on the wing
    # across the belly: joints of the fairing, rims of the nose doors, two framed squares
    b.line(girth(lambda d:-1.862-.060*((180-d)/37.)**2,180,143),(78,81,85),.010,.9); b.line(girth(L.SLOT[0]-.0,180,158),(150,153,157),.008,.6); b.line(girth(2.20,122,180),LINE,.008,.7)
    n=L.belly_s(L.NOSE); b.line(n,(140,144,149),.010,.9); x=L.MIDDOOR; b.line([(x,float(T.s_of(x,math.pi))+.01),tuple(L.belly_s([(x,L.NOSEW(x))])[0])],(140,144,149),.010,.9); g_=np.linspace(-7.985,x,30); b.fill(np.concatenate([np.stack([g_,T.s_of(g_,0*g_+math.pi)+.0135],1),np.stack([g_,T.s_of(g_,0*g_+math.pi)-.05],1)[::-1]]),(172,176,180)) # the two doors meet at the keel, which is the border of the picture: painted wide enough to reach every triangle there
    if sd>0: x,z,h,w=L.GPU; b.ring(L.belly_s([(x-h,z-w),(x+h,z-w),(x+h,z+w),(x-h,z+w)]),(150,154,158),.007,0.); [b.line(L.belly_s([(x-h*.75,z+q),(x+h*.75,z+q)]),(110,113,117),.009,.9) for q in(-.022,.022)] # lid over the socket for ground power
    for s_,z in L.HATCH: # three round hatched places behind the wheels
        if z*sd>0: p=L.belly_s([(s_-8.408,abs(z))])[0]; q=b.cut(p[0]-.09,p[0]+.09,p[1]-.09,p[1]+.09); d=np.hypot(q.a-p[0],q.b-p[1]); mix(q.sl,(190,193,196),np.clip((.075-d)*q.px+.5,0,1)*.8); mix(q.sl,(120,124,128),np.clip((.071-d)*q.px+.5,0,1)*np.clip((.0055-abs((q.a+q.b+.011)%.022-.011)*.7)*q.px+.5,0,1)*.8)
    for x0,x1,w_,h_,n_ in L.DOMES: x,top=(x0+x1)/2,float(T.s_of((x0+x1)/2,0.)); rx,rz=(x1-x0)/2+.011,w_+.011; b.fill([(x+rx*math.cos(t),top-rz*math.sin(t)*(1-(.75 if x<-4 else 0)*(.5+.5*math.cos(t))**1.5)) for t in np.linspace(0,math.pi,17)]+[(x-rx,top+.02),(x+rx,top+.02)],(84,87,90)) # dark rims round the covers on the roof
# ---- fin, left and right
for sd in(1,-1):
    x0,y0,k=T.FIN if sd>0 else T.FINR; w=(8.45-T.FX0)*k; f=(lambda u,v:(T.FX0+(u-x0)/k,T.FY1-(v-y0)/k)) if sd>0 else (lambda u,v:(T.FX0+(w-(u-x0))/k,T.FY1-(v-y0)/k)); a=Area((x0-4,y0-6,x0+w+4,y0+214),f,k)
    G1=(192,195,199); a.line([(7.128,2.034),(6.203+.045,.636),(5.985,.228)],G1,.008,.9); a.line([(6.870,2.019),(7.128,2.034)],(110,113,117),.012,.95); a.line([(5.985,.228),(6.10,.206),(6.735,.196)],(110,113,117),.012,.9); a.fill([(6.151,.925),(6.247,.862),(6.137,.695),(6.041,.758)],(234,236,238)); a.line([(6.041,.758),(6.151,.925)],(130,134,139),.008)
    q=a.cut(5.7,7.2,.2,2.1); d1=S.edge(np.stack([q.a,q.b],-1),A([(6.870,2.019),(6.151,.925),(6.247,.862),(6.137,.695),(6.041,.758),(5.777,.356),(5.985,.228)]),False); band=S.inside(np.stack([q.a,q.b],-1),A([(7.128,2.034),(6.870,2.019),(6.151,.925),(6.247,.862),(6.137,.695),(6.041,.758),(5.777,.356),(5.985,.228),(6.248,.636)])); mix(q.sl,(120,124,130),band*np.clip(1-d1/.05,0,1)*.75) # shade in the slot in front of the rudder
    a.line([(6.70,1.687),(6.80,1.63)],(34,37,41),.030); a.line([(6.70,1.687),(6.80,1.63)],(130,133,137),.008) # hinge arm
    a.line([(6.52,.15),(7.23,1.46),(7.375,1.46)],G1,.009,.9) # tab
    a.line([(5.60,2.045),(6.2,2.07),(6.86,2.10),(7.42,2.17),(7.72,2.235)],LINE,.008,.9); a.line([(7.645,2.70),(7.645,2.20)],(182,185,189),.008,.95) # bullet
    for i in range(3): x=3.232+.1175*i; P=[(x-.024,.541),(x+.024,.541),(x+.164,.681),(x+.116,.681)]; a.fill(P,(36,37,38)); a.ring(P,(196,199,202),.007,.006) # three slits at its foot
    a.line([(4.30,.42),(4.32,.93)],LINE,.006,.5); a.line([(2.62,.48),(2.64,.72)],LINE,.006,.5)
    if sd>0: # the clear cap at the end of the bullet: dark frame, a red and a white flash one above the other, the white tail lamp below
        u,v,w_,h_=T.BIT['cap']; c=Area((u-2,v-2,u+w_+2,v+h_+2),lambda p,q:(8.19+(p-u)/w_*.21,2.715-(q-v)/h_*.355),w_/.21); e_=S.edge(np.stack([c.a,c.b],-1),A(S.CAP),False); mix(c.sl,(98,103,108),np.ones(c.a.shape)); mix(c.sl,(152,158,163),np.clip((c.b-2.50)/.15,0,1)*.7); mix(c.sl,(60,63,66),np.clip((2.46-c.b)/.05,0,1)*.6); c.line(S.CAP,(52,55,58),.016) # one smooth oval of glass over a grey inside
        c.dot(8.352,2.595,.022,(196,46,40)); c.dot(8.352,2.595,.009,(240,150,140)); c.dot(8.335,2.535,.020,(240,243,244)); c.dot(8.302,2.432,.021,(236,238,238)); c.dot(8.302,2.432,.010,(255,255,255))
    # engines: joints of the cover, the black edge at its end
    w=(T.NX1-T.NX0)*T.NAC[2]; n0=T.NAC[0]+(0 if sd>0 else 230); f=(lambda u,v:(T.NX0+(u-n0)/T.NAC[2],(T.NAC[1]+102-v)/(T.NR*T.NAC[3]))) if sd>0 else (lambda u,v:(T.NX0+(w-(u-n0))/T.NAC[2],(T.NAC[1]+102-v)/(T.NR*T.NAC[3])))
    a=Area((n0-6,T.NAC[1]-2,n0+w+6,T.NAC[1]+206),f,74.); a.b=a.b*.44 # around it in metres as well
    y=lambda g:g*.44; P=[(float(S.NOZZLE(t))-.030,y(t)) for t in np.linspace(-math.pi,math.pi,60)]; q=a; e=np.interp(q.b,[p[1] for p in P],[p[0] for p in P]); mix(q.sl,(34,34,34),np.clip((q.a-e-.014)*q.px+.5,0,1))
    JO=(188,191,195); X=lambda s_:s_-8.408; hi=lambda g:math.asin(np.clip((g-S.EY)/.455,-1,1)) # height above the middle line -> angle around it, on the outer side
    for x,c,k_ in((2.474,(120,124,129),1.),(X(11.21),JO,.9),(X(12.55),JO,.9)): a.line([(x,y(-math.pi)),(x,y(math.pi))],c,.009,k_)
    a.line([(2.474,y(hi(.034))),(X(13.36),y(hi(.034)))],JO,.008,.85) # one level line
    od=[(X(11.607),y(hi(.386))),(X(11.80),y(hi(.386))),(X(11.80),y(hi(.159))),(X(11.607),y(hi(.159)))]; a.ring(od,(176,179,183),.008) # oil door with two latches
    for g in(.333,.203): a.line([(X(11.632),y(hi(g))),(X(11.688),y(hi(g)))],(34,37,41),.016)
    for s_ in(11.10,11.27): a.dot(X(s_),y(hi(.012)),.011,(60,63,68))
    for k_ in(0,1): a.line([(X(10.94),y(hi(.012-.016*k_))),(X(11.04),y(hi(.012-.016*k_)))],(206,128,126),.009)
    el=lambda rx,rb,dx=0.:[(X(10.985)+dx+rx*math.cos(t),y(-1.571)+rb*math.sin(t)) for t in np.linspace(0,2*math.pi,29)[:-1]]; a.fill(el(.052,.095,.010),(206,209,212)); a.ring(el(.052,.095,.010),(168,171,175),.006); a.fill(el(.036,.080),(32,32,32)) # a lying oval slot under the lip, with a pale edge behind it
    a.line([(X(11.52),y(-1.45)),(X(11.60),y(-1.45))],(120,124,129),.026); [a.dot(X(11.72+.035*i),y(-1.40+.05*(i%2)),.008,(70,74,79)) for i in range(3)]; a.line([(X(11.42),y(-1.75)),(X(11.42),y(-1.62))],(40,43,47),.020)
    for g in(-2.2,): a.line([(X(11.21),y(g)),(X(12.55),y(g))],JO,.008,.8); [a.line([(X(s_),y(g)-.03),(X(s_),y(g)+.03)],(110,113,117),.012) for s_ in(11.5,11.95,12.35)] # latches along the lower joint on the inner side
# ---- wings from above and from below
def metal(sl,t,m,r,low,px): # a polished front edge: t is how far behind the very front. Above it mirrors the sky, bright just over the horizon; below it is nearly black at the front and gets lighter to the rear. The line between the two is sharp. The first two rows are alike, since the picture is carried on from there over the round of the edge
    t=np.maximum(t,1.6/px)*.046/np.maximum(r,.030); n=np.interp(t,[0,.02,.055,.13,.24],[-.05,-.12,-.34,-.70,-1.] if low else [.10,.10,.16,.42,1.]); k=mirror(n); o[sl]=o[sl]*(1-m[...,None])+k*m[...,None]
WINGC=(240,242,243); skinend=lambda z:.528+.0561*(z-1.); SPF=lambda z:np.interp(z,[1.99,3.14,4.87,5.28,5.69],[.226,.288,.464,.505,.546]); fl=lambda z:.46+.026*(z-1.10); ail=lambda z:.66+.0878*(z-6.25)
for sd in(1,-1):
    for low in(False,True):
        k0=(0 if sd>0 else 1)+(2 if low else 0); u0=T.WING[0]+k0*372; w=7.82*T.WING[2]; flip=(sd>0)!=low; f=lambda u,v:(((w-(u-u0)) if flip else (u-u0))/T.WING[2]+.72,(v-T.WING[1])/T.WING[2]-2.08); a=Area((u0-3,T.WING[1]-4,u0+w+4,T.WING[1]+162),f,T.WING[2]); keep=None; x,z=a.b,a.a; on=(x>S.xle(z)-.03)*(z>.87); on=on*~((z>6.0)*(x<S.xle(z)-.10)); mix(a.sl,WINGC,on) # here a is out along the wing, b back; the corner in front of the tip is used by other things
        le=S.xle(z); d=np.interp(z,[1.,3.2,8.1],[.25,.155,.170]); m=np.clip((d-(x-le))*a.px+.5,0,1)*on; metal(a.sl,x-le,m,.046-.0034*z,low,a.px)
        for q in(2.55,4.35,6.15): a.line([(q,float(S.xle(q))),(q,float(S.xle(q))+float(np.interp(q,[1.,3.2,8.1],[.25,.155,.170])))],(150,154,159),.008,.6)
        rim_=[(q,float(S.xle(q))+float(np.interp(q,[1.,3.2,8.1],[.25,.155,.170]))) for q in np.linspace(1.,8.1,30)]; a.line(rim_,(176,179,183),.009,.8)
        e=fl if low else skinend; ln,w_,k_=((84,87,91),.015,.95) if low else ((96,99,104),.014,.95) # above, the skin goes on over the front of the flap, and the spoilers are its end
        TE=lambda q:float(S.xte(q))+.01; a.line([(.95,e(.95)),(5.69,e(5.69))],ln,w_,k_); a.line([(5.69,e(5.69)-(.05 if low else 0)),(5.69,TE(5.69))],ln,w_,k_); a.line([(.95,e(.95)),(.95,TE(.95))],ln,w_,k_); a.line([(3.585,e(3.585)),(3.585,TE(3.585))],ln,w_,k_)
        a.line([(6.25,ail(6.25)),(8.10,ail(8.10))],ln,w_,k_); a.line([(6.25,ail(6.25)),(6.25,TE(6.25))],ln,w_,k_); a.line([(6.25,.917),(6.91,.949),(6.91,TE(6.91))],(150,153,158),.011,.9) # aileron with its tab; the piece between it and the flap does not move
        if not low: a.line([(Q.ZUP(q)+.003,q) for q in np.linspace(float(S.xle(.915)),float(S.xte(1.02)),40)],(38,38,38),.010,.95)
        if not low:
            for z0,z1 in((2.0,4.87),(4.87,5.29),(5.29,5.69)): a.line([(z0,skinend(z0)),(z0,float(SPF(z0)))]+[(q,float(SPF(q))) for q in np.linspace(z0,z1,12)]+[(z1,skinend(z1))],(150,153,158),.011,.85)
            cx=(float(S.xle(6.6))+float(S.xte(6.6)))/2+.15; a.dot(6.6,cx,.076,(74,78,83)); a.dot(6.6,cx,.058,(212,214,216)); a.dot(6.6,cx,.034,(186,44,40)); a.line([(6.6-.03,cx),(6.6+.03,cx)],(236,180,176),.010) # where fuel can go in from above
        else:
            for i,q in enumerate(np.r_[np.arange(1.95,6.8,.60),7.17,7.75]): xm=float(S.xle(q))+(float(S.xte(q))-float(S.xle(q)))*.42; a.ring([(q+.125*math.cos(t),xm+.075*math.sin(t)) for t in np.linspace(0,2*math.pi,21)[:-1]],(204,207,210),.010,0,.8); a.dot(q,xm+.10,.010,(60,63,68)) if i in(9,) else None
            for q in np.arange(1.35,7.9,.42): a.dot(q,float(S.xle(q))+float(np.interp(q,[1.,3.2,8.1],[.25,.155,.170]))-.03,.007,(150,153,157),.8)
        # the last part of the wing has its own place: a clear cover with a sharp edge over the slanted front corner, dark inside, with white lamps and then the red or green one
        u,v,w_,h_=T.BIT['tip'+('L' if sd>0 else 'R')+('l' if low else '')]; c=Area((u-2,v-2,u+w_+2,v+h_+2),lambda p,q:(8.085+(q-v)/h_*.425,.17+(p-u)/w_*1.11),w_/1.11); mix(c.sl,WINGC,np.ones(c.a.shape)); zz,xx=c.a,c.b; le=S.xle(zz)+.0; m=np.clip((.170-(xx-S.xle(zz)))*c.px+.5,0,1)*(zz<8.128); metal(c.sl,xx-le,m,.018,low,T.WING[2]); c.line([(8.128,.10),(8.128,.345)],(150,154,160),.008); c.line([(8.10,ail(8.10)),(8.13,ail(8.13)),(8.13,1.3)],(86,90,96),.012)
        E=A([(8.135,.12),(8.21,.12),(8.36,.30),(8.40,.50),(8.40,.565)]); I=A([(8.355,.565),(8.33,.50),(8.27,.40),(8.20,.345),(8.135,.325)]); GL=np.concatenate([E,I]); c.fill(GL,(170,175,179)); q=c.near(GL,.02); d=q.dist(GL); kk=np.clip(-d*q.px,0,1); mix(q.sl,(216,221,224),kk*np.clip((q.b-.18)*1.6-(q.a-8.13)*1.2,0,1)*.7); mix(q.sl,(122,127,131),kk*np.clip((q.b-.36)/.10,0,1)*.7); c.line(I,(84,87,91),.007); c.line(E,(108,112,116),.006)
        for t in np.linspace(0,1,4): p=A([8.168,.275])+t*A([.082,.062]); e_=A([.012,.030]); c.line([p-e_,p+e_],(252,253,253),.013) # clear glass over a grey shining inside with four white bars
        c.dot(8.302,.418,.022,(190,38,34) if sd>0 else (32,146,80)); c.dot(8.302,.418,.009,(244,160,150) if sd>0 else (160,228,186))
        k1=(0 if sd>0 else 1); u1=T.TAIL[0]+k1*166; w1=3.42*T.TAIL[2]; v1=T.TAIL[1]+(103 if low else 0); f=lambda u,v:(((w1-(u-u1)) if flip else (u-u1))/T.TAIL[2],(v-v1)/(T.TAIL[2]*.94)+5.92); a=Area((u1-2,v1-3,u1+w1+3,v1+99),f,T.TAIL[2]); x,z=a.b,a.a; mix(a.sl,(243,244,245),np.ones(x.shape)); le,te=S.tx(z); m=np.clip((.19-(x-le))*a.px+.5,0,1)*(z<3.37); metal(a.sl,x-le,m,.018 if low else .026,low,a.px)
        EL=lambda z:7.07+(7.79-7.07)*(z-.134)/(3.085-.134); D_=(92,95,99); HL=[(.134,EL(.134)),(3.085,EL(3.085))]; a.line([(p,q_+.013) for p,q_ in HL],(254,254,254),.015); a.line(HL,D_,.013,.95); a.line([(.134,EL(.134)),(.134,7.75)],D_,.011,.9); a.line([(3.14,7.605),(3.085,EL(3.085))],D_,.012,.95); [a.line([(q,EL(q)-.03),(q,EL(q)+.03)],(120,123,127),.022) for q in(.55,1.62,2.72)]; a.line([(3.10,float(S.tx(3.1)[0])+.19),(3.10,7.55)],(196,199,203),.010,.9); a.line([(q,float(S.tx(q)[0])+.19) for q in np.linspace(.05,3.36,12)],(176,179,183),.009,.8) # elevator: a groove with a bright side, hinges, its horn, the tip of another material
# ---- shelf that holds the engine: a joint near its rear edge
for sd in(1,-1):
    for low in(False,True):
        u0=T.SMALL[0]+(0 if sd>0 else 158); v0=T.SMALL[1]+(46 if low else 0); a=Area((u0-2,v0-3,u0+152,v0+36),lambda u,v:((u-u0)/64+2.55,(v-v0)/48+.60),56.); a.line([(2.80,.55),(2.80,1.3)],(84,87,91),.012,.9); a.line([(3.42,.55),(3.42,1.3)],LINE,.012,.9); a.line([(4.25,.55),(4.25,1.3)],LINE,.012,.9); a.line([(2.80,.86),(4.25,.86)],LINE,.012,.9)
        mix(a.sl,(196,203,211) if not low else (120,122,124),np.clip((2.715-a.a)*a.px+.5,0,1))
# ---- the polished ring of the engines, seen from the front and the side
sl,u,v=region(1838,903,1954,964); w_=(v-908)/9.; f=np.interp(w_,range(6),R_([4,30,58,90,130,168])); c_=np.cos(np.clip((u-1842)/108*math.pi,0,math.pi)); n=c_*np.where(f<math.pi/2,np.cos(f)*.88+.12,.30+.35*np.maximum(0,-np.cos(f))*0); o[sl]=mirror(np.where(w_>3.2,c_*.5+.02,n)); mix(sl,(246,248,250),np.clip((.42-abs(w_-3.55))/.12,0,1)); mix(sl,(64,68,73),np.clip((w_-4.15)/.25,0,1)*.85) # sharp bands of sky, land and ground; at its inner edge a thin bright ring all round, then it goes in and gets dark
# ---- the strake under the tail: its joint
for sd in(1,-1): u0=T.SMALL[0]+(0 if sd>0 else 168); a=Area((u0-2,T.SMALL[1]+94,u0+162,T.SMALL[1]+142),lambda u,v:((u-u0)/62+3.92,-.30-(v-T.SMALL[1]-96)/62),62.); a.line([(4.99,-.5),(4.99,-1.)],(190,193,197),.010,.9)
# ---- one even colour each
for n,c in dict(black=(36,36,36),rubber=RUBBER,white=(244,)*3,metal=(198,201,205),dull=(150,153,157),cap=(206,212,217),groove=(54,54,55),bright=(222,224,226),hot=(120,114,108),tyre=(52,50,48),grey=(170,173,177),lens=(226,229,231),red=(186,44,40),dark=(46,45,44),bay=(92,90,87),leg=(224,226,228)).items(): u,v,w,h=T.CELL[n]; o[region(u-1,v-1,u+w+1,v+h+1)[0]]=c
# ---- wheels, as they look along their axis: a smooth bright disc outside, bolts inside; the nose wheel; the tread with its grooves
def disc(k,r,body):
    u,v,w,h=T.BIT[k]; a=Area((u-2,v-2,u+w+2,v+h+2),lambda p,q:((p-u-w/2)/(.485*w/r),-(q-v-h/2)/(.485*h/r)),.485*w/r); mix(a.sl,(50,48,46),np.ones(a.a.shape)); body(a,np.hypot(a.a,a.b))
def ringed(a,d,r0,w,c,k=1.): mix(a.sl,c,k*np.clip((w/2-abs(d-r0))*a.px+.5,0,1))
def main_(a,d): mix(a.sl,(188,192,197),np.clip((.1535-d)*a.px+.5,0,1)); mix(a.sl,(210,213,217),np.clip((.1535-d)*a.px+.5,0,1)*np.clip(a.b/.15*.6+.3,0,1)); ringed(a,d,.150,.008,(120,124,129)); a.dot(.050,-.087,.014,(40,42,45)); ringed(a,d,.200,.004,(66,64,61)); ringed(a,d,.262,.004,(62,60,57))
def rim_in(a,d):
    mix(a.sl,(216,218,220),np.clip((.150-d)*a.px+.5,0,1)); ringed(a,d,.147,.008,(150,153,157)); ringed(a,d,.082,.006,(176,179,182)); mix(a.sl,(188,191,194),np.clip((.060-d)*a.px+.5,0,1))
    for t in np.arange(10)*2*math.pi/10: a.dot(.112*math.cos(t),.112*math.sin(t),.0165,(56,56,56)) # a pale rim with ten round holes
def nose_(a,d):
    mix(a.sl,(206,209,212),np.clip((.0835-d)*a.px+.5,0,1)); ringed(a,d,.080,.006,(120,124,129)); mix(a.sl,(150,154,159),np.clip((.030-d)*a.px+.5,0,1)); ringed(a,d,.153,.005,(70,68,65)); ringed(a,d,.120,.004,(62,60,57))
    for t in np.arange(8)*2*math.pi/8: a.dot(.055*math.cos(t),.055*math.sin(t),.010,(52,56,61))
disc('wheel',L.MR,main_); disc('rim',L.MR,rim_in); disc('nose',L.NR,nose_)
u,v,w,h=T.BIT['tread']; sl,p,q=region(u-1,v-1,u+w+1,v+h+1); t=(q-v)/h; o[sl]=(50,48,46)
for c in(.24,.41,.59,.76): mix(sl,(22,21,20),np.clip((.022-abs(t-c))*h*K+.5,0,1))
# ---- the inside of the exhaust pipe: nearly black, with one soft band where light falls in. The plate that closes the tail: light grey, with slits
u,v,w,h=T.BIT['pipe']; sl,p,q=region(u-1,v-1,u+w+1,v+h+1); x,y=(p-u)/w*2*math.pi,np.clip((q-v)/h,0,1); br=40+66*np.clip(1-abs(((x-1.9+math.pi)%(2*math.pi))-math.pi)/.8,0,1)**1.5*(1-y); br=np.where(y<.05,96,br); o[sl]=np.stack([br,br*.985,br*.96],-1)
u,v,w,h=T.BIT['rear']; sl,p,q=region(u-1,v-1,u+w+1,v+h+1); o[sl]=(186,189,192)
for y in np.linspace(.12,.88,7): mix(sl,(58,59,61),np.clip((.040-abs((q-v)/h-y))*h*K+.5,0,1)*np.clip((.40-abs((p-u)/w-.5))*w*K+.5,0,1))
im=Image.fromarray(o.round().clip(0,255).astype('u1')); im.save(HERE+'/pc24_Default.png'); print('picture',im.size)
