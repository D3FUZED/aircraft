# paint.py: ../venv/bin/python -I dev/b190/paint.py (from w4, after prep.py). Paints the plain white 1900D: pic/*.png here, one picture for each piece in place.py. Nothing of the source's own picture is used
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from shape import *; from place import REG,SIZE,at; HP=math.pi/2
from PIL import Image,ImageDraw,ImageFilter,ImageChops
OUTD=H+'dev/b190/pic/'; os.makedirs(OUTD,exist_ok=True); Z=2; LINES=json.load(open(H+'dev/b190/outlines.json'))
WHITE=(247,248,249); GAP=(92,96,102); SEAM=(128,133,140); RUBBER=(31,32,34); GLASS=(33,39,47); METAL=(190,193,197)
IM={p:Image.new('RGB',(w*Z,h*Z),WHITE) for p,(w,h) in SIZE.items()}
def box_of(n): _,x,y,k,a0,a1,b0,b1,_,_=REG[n]; return [int(v*Z) for v in(x-6,y-6,x+(a1-a0)*k+6,y+(b1-b0)*k+6)]
def put(n,draw,col,k=1.,soft=0,clip=None): # paint through a mask that `draw` draws on, only within the piece's own place
    b=box_of(n); m=Image.new('L',(b[2]-b[0],b[3]-b[1]),0); s=REG[n][3]*Z; f=lambda p:tuple(v*Z-o for v,o in zip(at(n,*p),b)); draw(ImageDraw.Draw(m),f,s)
    if soft: m=m.filter(ImageFilter.GaussianBlur(soft*s))
    if clip: c=Image.new('L',m.size,0); clip(ImageDraw.Draw(c),f,s); m=ImageChops.multiply(m,c)
    if k<1: m=m.point(lambda v:int(v*k))
    IM[REG[n][0]].paste(col,(b[0],b[1]),m)
def poly(n,L,col,k=1.,soft=0,clip=None): put(n,lambda d,f,s:d.polygon([f(p) for p in L],fill=255),col,k,soft,clip)
def line(n,L,w,col=SEAM,k=.6,closed=False,clip=None): # w in metres
    def g(d,f,s):
        q=[f(p) for p in(L+L[:1] if closed else L)]; d.line(q,fill=255,width=max(1,round(w*s)),joint='curve')
    put(n,g,col,k,0,clip)
def dot(n,p,r,col,k=1.): put(n,lambda d,f,s:d.ellipse([f(p)[0]-r*s,f(p)[1]-r*s,f(p)[0]+r*s,f(p)[1]+r*s],fill=255),col,k)
def chain(E): # pairs of corners to closed outlines
    nx={}; R=[]
    for a,b,c,d in E: nx[(round(a,4),round(b,4))]=(round(c,4),round(d,4))
    while nx:
        s=c=next(iter(nx)); L=[]
        while c in nx: L.append(c); c=nx.pop(c)
        R.append(L)
    return R
def grow(L,d): # outline moved outwards by d
    P=np.array(L); n=len(P); e=np.roll(P,-1,0)-P; e/=np.maximum(1e-9,np.linalg.norm(e,axis=1))[:,None]; ar=np.sum(P[:,0]*np.roll(P[:,1],-1)-np.roll(P[:,0],-1)*P[:,1]); N=np.stack([e[:,1],-e[:,0]],1)*(1 if ar>0 else -1); m=N+np.roll(N,1,0); l=np.maximum(.35,(m*m).sum(1)/2); return [tuple(v) for v in P+m/2/np.maximum(.5,l)[:,None]*d] if d else L
way=lambda x,y:BODY.way(x,BODY.th(x,y)); sv=lambda L:[(x,way(x,y)) for x,y in L] # side view to way along the skin
def oval(c,a,b,n=40): return [(c[0]+a*math.cos(t),c[1]+b*math.sin(t)) for t in np.linspace(0,2*math.pi,n,endpoint=False)]
WL=[-1.90+.7685*i for i in range(8)]; WR=[-.416 if i==2 else x for i,x in enumerate(WL)]; WY=.205
X=lambda k,a,b,s=.1:[(x,k(x)) for x in np.arange(a,b+1e-6,s)]
for k in'LR':
    n='body'+k; O=defaultdict(list)
    for w,E in LINES[n]: O[w]+=chain(E)
    # joints of the skin
    for x,c in((-5.40,.30),(-4.98,.0),(-2.62,.30),(-1.52,.22),(.02,.22),(1.93,.22),(3.92,.34),(5.78,.36),(6.55,.30),(7.72,.30),(8.62,.36)): line(n,[(x,-1.45),(x,1.45)],.007,SEAM,c) if c else 0
    for y in(-.62,.62): line(n,sv([(x,y) for x in np.arange(-3.9,4.0,.2)]),.006,SEAM,.24)
    line(n,sv([(x,-.30) for x in np.arange(-5.4,-3.8,.2)]),.006,SEAM,.24); line(n,sv([(x,.33-(x-4)*.018) for x in np.arange(5.5,8.6,.2)]),.006,SEAM,.22)
    line(n,[(-6.63,-1.0),(-6.63,1.0)],.010,GAP,.75) # radome, .57 m long
    line(n,[(-5.93,-1.2),(-5.93,way(-5.93,-.62))],.006,SEAM,.28) if k=='L' else None; line(n,sv([(x,-.36+.17*(x+6.8)) for x in np.arange(-6.8,-5.3,.1)]),.006,SEAM,.22)
    for x0,x1,y0,y1 in((-6.36,-6.24,-.60,-.42),)+(((-5.72,-5.58,-.86,-.76),) if k=='L' else ())+((-5.28,-5.18,-.32,-.25),): line(n,sv(rounded(x0,x1,y0,y1,.02)),.005,SEAM,.38,True) # small plates
    dot(n,(-6.30,way(-6.30,-.56)),.010,GAP,.6); dot(n,(-6.30,way(-6.30,-.50)),.007,GAP,.5); dot(n,(-6.43,way(-6.43,-.71)),.058,(214,178,38)); dot(n,(-6.43,way(-6.43,-.71)),.016,(112,96,44),.9) # round yellow mark
    dot(n,(-4.44,way(-4.44,-.70)),.030,(150,155,161)); dot(n,(-4.44,way(-4.44,-.70)),.021,GLASS,.9) # small lens
    # doors
    for L in O['L1']: line(n,grow(L,.012),.045,(212,215,219),1,True); line(n,L,.012,GAP,.85,True)
    for L in O['C1']: line(n,L,.008,GAP,.62,True)
    if k=='L':
        for (x,y),w in(((-3.34,-.41),.17),((4.90,-.575),.20)): L=sv(rounded(x-w/2,x+w/2,y-.035,y+.035,.03)); poly(n,L,(176,180,185)); line(n,L,.008,GAP,.9,True); line(n,sv([(x-w*.33,y+.004),(x+w*.33,y+.004)]),.016,GAP,.95)
        dot(n,(4.37,way(4.37,-.56)),.040,METAL); dot(n,(4.37,way(4.37,-.56)),.028,GLASS)
        for x in(-3.45,-3.24): dot(n,(x,way(x,.60)),.012,GAP,.7)
    ex=[(.835,1.395,-.125,.735)]+([(-.754,-.193,-.13,.727)] if k=='R' else [])
    for e in ex: L=sv(dense(rounded(*e,.12,5),.08)); line(n,grow(L,.012),.036,(226,229,232),1,True); line(n,L,.007,GAP,.55,True); dot(n,((e[0]+e[1])/2,way(1,e[3]-.075)),.018,GAP,.55)
    for L in O['plate']+O['well']: line(n,L,.009,GAP,.7,True)
    # cabin windows: a light ring, black rubber, dark glass that is a little lighter above
    for x in(WL if k=='L' else WR):
        c=(x,way(x,WY)); h=way(x,WY+.207)-c[1]; poly(n,oval(c,.1375+.030,h+.030),(212,215,219)); line(n,oval(c,.1375+.030,h+.030),.005,SEAM,.5,True); poly(n,oval(c,.1375+.004,h+.004),RUBBER); L=oval(c,.1375-.014,h-.014); poly(n,L,GLASS)
        poly(n,oval((x+.01,c[1]+h*.52),.11,h*.42),(66,78,92),.75,.02,lambda d,f,s,L=L:d.polygon([f(p) for p in L],fill=255))
    # cockpit: grey riveted frames and black rubber round the glass
    size=lambda L:abs(sum(a[0]*b[1]-b[0]*a[1] for a,b in zip(L,L[1:]+L[:1])))
    for w,g in(('tri',.022),('pane',.024)):
        for n in('cwin'+k,):
            for L in O[w]: poly(n,grow(L,g),(212,215,219)); line(n,grow(L,g),.004,GAP,.45,True)
    n='body'+k
    g='frame'+k; L=max(O['frame'],key=size); poly(g,[(-6,-2),(-3,-2),(-3,3),(-6,3)],(104,107,112)); q=max(O['rubber'],key=size); poly(g,grow(q,.030),(112,115,120)); line(g,L,.007,(58,60,64),1,True); line(g,grow(q,.003),.005,(52,54,58),1,True) # dark grey metal with its screws
    q=grow(q,.0165)
    for a,b in zip(q,q[1:]+q[:1]):
        l=math.dist(a,b); m_=max(1,round(l/.042)); [(dot(g,(a[0]+(b[0]-a[0])*i/m_,a[1]+(b[1]-a[1])*i/m_),.0052,(70,72,76)),dot(g,(a[0]+(b[0]-a[0])*i/m_-.001,a[1]+(b[1]-a[1])*i/m_+.0015),.0026,(168,171,176))) for i in range(m_)]
    for w,n in(('screen','body'+k),('tri','cwin'+k),('pane','cwin'+k)):
        for L in O[w]:
            if w!='screen': poly(n,grow(L,.009),RUBBER)
            q=grow(L,.010 if w=='screen' else -.007); poly(n,q,(38,46,56)); t=max(b for _,b in L); b_=min(b for _,b in L); cl=lambda d,f,s,q=q:d.polygon([f(p) for p in q],fill=255)
            for i in range(6): y=b_+(t-b_)*(.45+.1*i); poly(n,[(-5.15,y),(-3.9,y),(-3.9,1.4),(-5.15,1.4)],(92,110,128),.09,.03,cl)
    n='body'+k
    # louvre before the fin, small plates
    L=sv(rounded(6.88,7.05,.44,.52,.012)); poly(n,L,(120,125,131),.8); [line(n,sv([(6.89,y),(7.04,y)]),.006,GAP,.9) for y in(.455,.475,.495,.510)]
    L=sv(rounded(7.35,7.75,.36,.50,.06)); line(n,L,.006,SEAM,.4,True); line(n,sv(rounded(7.30,7.72,-.02,.14,.07)),.006,SEAM,.4,True)
    # underside: drains and round plates of the aerials
    c=(-2.33,BODY.way(-2.33,BODY.under(-2.33,.38 if k=='L' else .26))); poly(n,oval(c,.240,.120),(214,217,221)); line(n,oval(c,.240,.120),.007,GAP,.75,True); poly(n,oval(c,.222,.102),(233,235,238)); line(n,oval(c,.222,.102),.005,SEAM,.7,True) # two ovals along the body, pale with a thin rim
    [dot(n,(c[0]+.231*math.cos(a),c[1]+.111*math.sin(a)),.004,GAP,.6) for a in np.linspace(0,2*math.pi,16,endpoint=False)]
    if k=='R': poly(n,oval((c[0]+.165,c[1]),.038,.052),(66,70,76)) # something dark behind glass at its rear end
    for x,z_ in((-1.05,.18),(3.37,.22),(3.79,.12),(4.54,.16)): dot(n,(x,BODY.way(x,BODY.under(x,z_))),.022,GAP,.6)
    # fin, rudder with its trim tab
    f='fin'+k; hx=lambda y:8.16+(y-.565)*.6407
    line(f,[(hx(.50),.50),(hx(2.52),2.52)],.014,GAP,.8)
    line(f,[(8.95,.44),(9.60,1.56),(9.60+.125,1.56)],.009,GAP,.6)
    line(f,[(6.95,.60),(7.20,1.02),(7.52,1.40),(7.63,1.50)],.007,SEAM,.5); line(f,[(7.63,1.50),(8.02,1.52),(hx(1.5),1.50)],.006,SEAM,.28); line(f,[(5.0,.85),(5.0,1.10)],.006,SEAM,.35); line(f,[(6.1,.85),(6.1,1.08)],.006,SEAM,.35)
    line('pod'+k,[(8.62,-.31),(8.62,.31)],.007,SEAM,.5); line('pod'+k,[(9.72,-.31),(9.72,.31)],.007,SEAM,.5)
# wings: black rubber on the front edges, flaps, ailerons
for k in'LR':
    for s in'tb':
        n='wing'+s+k; 
        hf=(lambda z:float(np.interp(z,[.9,2.3,3.0,5.0],[1.02,1.00,.95,.72]))) if s=='t' else (lambda z:float(np.interp(z,[.9,2.3,3.0,5.0],[.90,.88,.84,.61]))); ha=lambda z:float(np.interp(z,[5.0,8.2],[.62,.235]))
        for a,b in((1.18,2.26),(2.97,4.95)): line(n,[(z,hf(z)) for z in np.linspace(a,b,8)],.018,GAP,.85); [line(n,[(z,hf(z)),(z,TEX(z))],.012,GAP,.8) for z in(a,b)]
        line(n,[(z,ha(z)) for z in np.linspace(5.0,8.2,8)],.016,GAP,.85); [line(n,[(z,ha(z)),(z,TEX(z))],.012,GAP,.8) for z in(5.0,8.2)]
        for q in(.18,.60): line(n,[(z,LEX(z)+(ha(z) if z>5 else hf(z))*0+q*(1.35 if z<4 else 1.0)-.02) for z in np.linspace(3.9 if q>.5 else 3.3,8.2,24)],.006,SEAM,.30)
        for z in(1.62,3.95,5.55,6.55,7.55,8.32): line(n,[(z,LEX(min(z,8.4))+.15),(z,(ha(z) if 5<z<8.2 else hf(z) if z<5 else .40)-.02)],.006,SEAM,.30)
        if s=='t':
            for z,x in((7.75,-.235),(1.58,.16)): dot(n,(z,x),.060,(205,208,212)); line(n,oval((z,x),.060,.060),.008,GAP,.8,True); line(n,[(z-.035,x),(z+.035,x)],.012,GAP,.8) # fuel caps
        else:
            for z in np.arange(3.7,8.0,.42): L=oval((z,-.06+(.02 if z<5 else -.02)),.115,.070); line(n,L,.006,SEAM,.45,True)
            for z in np.arange(1.25,2.2,.40):
                for x in(-.35,.25): line(n,oval((z,x),.115,.070),.006,SEAM,.45,True)
            hole=lambda L,c=(38,40,44): (poly(n,L,c),line(n,L,.006,GAP,.8,True))
            def slits(z0,z1,x0,x1,m,dark): # a plate in the colour of the skin with slits across it
                L=rounded(z0,z1,x0,x1,.010); poly(n,L,(226,229,232)); line(n,L,.006,GAP,.7,True); st=(x1-x0)/m
                for i in range(m): x=x0+st*(i+.5); poly(n,[(z0+.018,x-st*dark/2),(z1-.018,x-st*dark/2),(z1-.018,x+st*dark/2),(z0+.018,x+st*dark/2)],(44,46,50) if dark>.4 else (120,124,130))
            if k=='L': slits(1.60,1.75,-.611,-.191,6,.55); hole(rounded(.70,1.33,-.085,-.037,.008)); line(n,[(.70,-.094),(1.33,-.094)],.012,(206,209,213),1) # one long opening with its flap
            else: slits(1.50,1.70,-.341,-.141,9,.32); slits(.90,1.27,-.411,-.311,5,.32)
        if k=='L': line(n,[(5.08,(ha(5.08)+TEX(5.08))/2+.10),(6.0,(ha(6.0)+TEX(6.0))/2+.09),(6.0,TEX(6.0))],.009,GAP,.6) # trim tab
# engine housings
for k in'LR':
    for q in'oi':
        n='eng'+k+q
        for w,E in LINES[n]:
            for L in chain(E): line(n,L,.007,GAP,.6,True)
        ew=lambda x,y:ENG.way(x,ENG.th(x,y)); top_=lambda x:ENG.way(x,HP); s_=lambda L:[(x,ew(x,y)) for x,y in L]; lock=lambda x,b:poly(n,[(x-.012,b-.006),(x+.012,b-.006),(x+.012,b+.006),(x-.012,b+.006)],(108,113,120),.75) # small quick locks
        line(n,[(-2.270,-.9),(-2.270,.6)],.006,SEAM,.45); line(n,[(-1.45,-1.0),(-1.45,.7)],.007,GAP,.5); line(n,[(1.0,-.9),(1.0,.6)],.008,GAP,.6) # front ring, back of the cowl, the end that moves with the flap
        line(n,s_([(x,-.56-.02*x) for x in np.arange(-1.45,.75,.1)]),.006,SEAM,.30)
        for b in(-.42,-.28,-.14,0,.14,.28,.42): lock(-1.475,b)
        for b in(-.30,-.35,-.40): dot(n,(-1.36,ew(-1.36,b-.30)),.005,GAP,.6)
        poly(n,[(-2.300,top_(-2.29)-.045),(-2.284,top_(-2.29)-.045),(-2.284,.72),(-2.300,.72)],(44,46,50)) # slit on top of the front ring
        L=[(-2.215+a,ew(-2.215,-.29)+b) for a,b in rounded(-.026,.026,-.026,.026,.008)]; poly(n,L,(214,217,221)); line(n,L,.005,GAP,.7,True) # one small plate on each side of it
        dot(n,(-1.09,ew(-1.09,-.52)),.013,(58,61,66)) # and one small dot far behind the exhaust
        up=(k=='R')==(q=='o'); yo=lambda dx:-.255+dx*.2 if up else -.31
        poly(n,oval((-1.28,ew(-1.28,-.12 if up else -.30)),.30,.075),(196,176,156),.22,.05) # faint warm stain behind the exhaust pipe
        x0,x1=(-2.070,-1.755) if up else (-2.030,-1.765); c=((x0+x1)/2,ew(-1.92,-.318 if up else -.331)); poly(n,oval(c,(x1-x0)/2+.006,.121),(150,153,158)); poly(n,oval(c,(x1-x0)/2,.115),(20,20,22)) # plain oval hole, a dark gap round the pipe
        line(n,[(XC+.035,-1.0),(XC+.035,ew(XC+.035,-.93))],.005,SEAM,.55); line(n,[(-.95,-1.0),(-.95,ew(-.95,-.93))],.005,SEAM,.45)
# bay of the main wheels: brown from the heat, black with soot towards the front, a few ribs and pipes
n='well'; poly(n,[(-2,-1),(2,-1),(2,1),(-2,1)],(104,76,50)); poly(n,[(-.19,-1),(2,-1),(2,1),(-.19,1)],(62,56,50)); rnd=np.random.RandomState(7)
for i in range(46): x,b=rnd.uniform(-.8,.1),rnd.uniform(-.72,.72); w,h=rnd.uniform(.05,.20),rnd.uniform(.006,.030); poly(n,oval((x,b),w,h),[(34,28,24),(60,44,32),(134,100,66)][i%3],.45,.012)
poly(n,[(-.80,-1),(-.62,-1),(-.62,1),(-.80,1)],(30,26,24),.55,.05); [poly(n,[(-.80,b-.07),(.72,b-.05),(.72,b+.05),(-.80,b+.07)],(26,23,22),.45,.03) for b in(-.33,.33,0)]
for x in(-.60,-.44,-.28,-.10,.08,.26,.44,.62): poly(n,[(x-.012,-1),(x+.012,-1),(x+.012,1),(x-.012,1)],(138,106,74) if x<-.19 else (92,84,76),.75); poly(n,[(x+.012,-1),(x+.024,-1),(x+.024,1),(x+.012,1)],(26,22,20),.8)
for b,w,c in((-.16,.011,(150,126,98)),(-.12,.007,(40,36,34)),(.19,.014,(120,110,100)),(-.52,.010,(140,118,92)),(.50,.012,(52,46,42))): line(n,[(-.72,b),(.70,b)],w,c,.9); line(n,[(-.72,b-w*.8),(.70,b-w*.8)],w*.5,(24,21,20),.7)
# polished metal: the sky above, the dark line of the horizon, the ground below
def mirror(n,w,stops):
    p=[v for v,_ in stops]
    for i in range(164): v=-.41+.005*i; c=[float(np.interp(v+.0025,p,[q[j] for _,q in stops])) for j in range(3)]; poly(n,[(-.05,v),(w+.05,v),(w+.05,v+.006),(-.05,v+.006)],tuple(int(round(q)) for q in c))
mirror('spin',.74,[(-.40,(104,102,100)),(-.28,(126,122,116)),(-.14,(148,141,132)),(-.06,(132,124,114)),(-.030,(92,88,84)),(-.010,(40,43,48)),(.006,(58,64,72)),(.018,(226,232,238)),(.06,(246,249,252)),(.13,(214,225,238)),(.24,(166,186,212)),(.32,(206,217,230)),(.40,(150,170,198))])
for x in(.10,.30,.52): line('spin',[(x,-.41),(x,.41)],.004,(120,124,130),.10)
line('spin',[(.668,-.41),(.668,.41)],.010,(66,69,74),.55) # its rear edge
mirror('lip',.14,[(-.40,(104,98,90)),(-.20,(140,131,118)),(-.06,(116,109,100)),(-.02,(92,88,84)),(.03,(206,196,182)),(.12,(214,205,192)),(.26,(184,178,170)),(.40,(160,158,156))])
# small things with many pixels: wheels, exhaust, lamps
def ringed(n,r0,r1,col,k=1.,c=(0,0)): dot(n,c,r0,col,k) if not r1 else put(n,lambda d,f,s:(d.ellipse([f(c)[0]-r0*s,f(c)[1]-r0*s,f(c)[0]+r0*s,f(c)[1]+r0*s],fill=255),d.ellipse([f(c)[0]-r1*s,f(c)[1]-r1*s,f(c)[0]+r1*s,f(c)[1]+r1*s],fill=0)),col,k)
fill=lambda n,c:poly(n,[(-1,-1),(1,-1),(1,1),(-1,1)],c)
fill('hub',(196,199,203)); ringed('hub',.135,.112,(226,229,232)); ringed('hub',.113,.107,(92,96,102),.8); ringed('hub',.106,.058,(206,209,213)); ringed('hub',.058,.052,(120,124,130),.8)
for i in range(9): a=2*math.pi*(i+.5)/9; dot('hub',(.083*math.cos(a),.083*math.sin(a)),.0155,(44,46,50)); dot('hub',(.100*math.cos(a+.35),.100*math.sin(a+.35)),.0045,(110,114,120),.8)
ringed('hub',.050,0,(176,180,185)); ringed('hub',.034,0,(104,108,114)); ringed('hub',.026,0,(150,154,160)) # hub of a main wheel: bright rim, nine holes, cap of the axle
fill('nub',(188,191,196)); ringed('nub',.135,.110,(228,231,234)); ringed('nub',.110,.100,(70,73,78),.9); ringed('nub',.100,.070,(212,215,219)); ringed('nub',.070,.050,(64,67,72),.95); ringed('nub',.050,0,(198,202,206)); ringed('nub',.026,0,(92,96,102))
for i in range(6): a=2*math.pi*i/6; line('nub',[(.050*math.cos(a),.050*math.sin(a)),(.072*math.cos(a),.072*math.sin(a))],.016,(206,209,213),1); dot('nub',(.086*math.cos(a+.5),.086*math.sin(a+.5)),.005,(104,108,114))
fill('tyre',(37,37,39)); [poly('tyre',[(-1,s*.055),(1,s*.055),(1,s*.32),(-1,s*.32)],(43,43,45)) for s in(1,-1)]
for b in(-.030,0,.030): line('tyre',[(-1,b),(1,b)],.007,(17,17,18),1)
for b in(-.125,-.100,.100,.125): line('tyre',[(-1,b),(1,b)],.004,(60,60,62),.7)
P_=[(0,(88,74,60)),(.10,(108,88,68)),(.19,(116,90,66)),(.25,(100,86,82)),(.30,(88,82,90)),(.36,(96,76,58)),(.44,(72,58,48)),(.50,(48,41,37)),(.52,(42,36,33))]
for i in range(104): a=.005*i; poly('pipe',[(a,-.30),(a+.006,-.30),(a+.006,.30),(a,.30)],tuple(int(np.interp(a,[p for p,_ in P_],[c[j] for _,c in P_])) for j in range(3))) # exhaust: browned by the heat, darker at its mouth
poly('pipe',[(0,-.155),(.50,-.155),(.50,-.085),(0,-.085)],(214,196,178),.42,.012); poly('pipe',[(0,-.03),(.52,-.03),(.52,.03),(0,.03)],(48,38,32),.35,.014); poly('pipe',[(0,.09),(.52,.09),(.52,.15),(0,.15)],(170,146,120),.20,.014)
def lamp(n,c,r,glow=(246,248,250)): # round lamp behind glass: dark ring, mirror, bulb
    dot(n,c,r*1.16,(40,42,46)); dot(n,c,r,(150,156,164)); dot(n,(c[0],c[1]+r*.16),r*.80,(206,212,218),.9); dot(n,(c[0],c[1]+r*.30),r*.52,glow,.95); dot(n,c,r*.20,(120,126,134)); dot(n,c,r*.10,(236,238,240))
for k in'LR':
    rib_=lambda n:[A(*[p for w,p in LINES[n] if w==e][0]) for e in('in','out')]; lean=lambda n,L:[(u+(lambda q,v:float(np.interp(-v,q[:,1],q[:,0]-q[3,0])))((lambda r:r[0]*(1-t)+r[1]*t)(rib_(n)),v),v) for u,v in L for t in(min(1.,max(0.,(u+.21)/.43)),)] # outline that leans with the ribs
    n='land'+k; fill(n,WHITE); L=lean(n,rounded(-.066,.066,-.125,.105,.062,8)); poly(n,grow(L,.007),(150,154,160)); poly(n,L,(46,50,56)); poly(n,grow(L,-.010),(70,75,82)); poly(n,[(-.05,.02),(.05,.02),(.05,.085),(-.05,.085)],(112,119,128),.55,.02); lamp(n,(0,-.012),.046) # clear round glass over a dark bowl, its border in the colour of the wing
    poly(n,oval((-.028,.056),.016,.026),(214,222,230),.65,.006)
    n='tip'+k; g=(28,158,88) if k=='R' else (206,34,28); d_=(14,96,56) if k=='R' else (126,20,18); fill(n,WHITE); L=lean(n,dense(rounded(-.205,.222,-.105,.112,.045,8),.02)); poly(n,grow(L,.006),(128,133,139)); poly(n,L,(196,201,206)); poly(n,[(-.21,-.12),(.23,-.12),(.23,-.045),(-.21,-.045)],(158,163,169),.8,.02,lambda d,f,s,L=L:d.polygon([f(p) for p in L],fill=255)); lamp(n,(-.120,.0),.040) # pale tray at the end of the wing: a white lamp inside, two coloured ones outside
    for a in(.060,.150): dot(n,(a,0),.037,(210,214,218)); dot(n,(a,0),.034,d_); dot(n,(a,.002),.029,g); dot(n,(a-.004,.009),.010,(240,200,190) if k=='L' else (196,242,218),.85)
n='face'; fill(n,(150,155,161)); dot(n,(0,0),.0885,(176,180,186)); [dot(n,(.0830*math.cos(a),.0830*math.sin(a)),.0036,(74,78,84)) for a in np.linspace(0,2*math.pi,10,endpoint=False)]; dot(n,(0,0),.0775,(48,50,55)); dot(n,(0,0),.073,(156,162,170)); dot(n,(0,.012),.058,(214,219,224)); dot(n,(0,.020),.036,(244,246,248)); [line(n,[(x,-math.sqrt(.070**2-x*x)),(x,math.sqrt(.070**2-x*x))],.0016,(120,126,134),.45) for x in np.arange(-.06,.061,.012)]; dot(n,(0,0),.013,(110,116,124)); dot(n,(0,0),.007,(238,240,242)) # lamp in the plate at the nose wheel
# tail
TL=lambda z:8.505+.3887*z; TT=lambda z:10.11+.0891*z
for k in'LR':
    for s in'tb':
        n='tail'+s+k; zs=np.linspace(0,2.84,20); hz=lambda z:TL(z)+(TT(z)-TL(z))*.63
        line(n,[(z,hz(z)) for z in(.10,2.62)],.014,GAP,.85); line(n,[(2.62,hz(2.62)),(2.62,TL(2.62)+.32),(2.83,TL(2.83)+.32)],.011,GAP,.7); line(n,[(.10,hz(.10)),(.10,10.2)],.010,GAP,.7); line(n,[(.22,TT(.22)-.10),(1.35,TT(1.35)-.09),(1.35,TT(1.35))],.008,GAP,.6)
        for z in(.75,1.55,2.43): line(n,[(z,TL(z)+.12),(z,hz(z)-.02)],.006,SEAM,.30)
    for q in'oi':
        n='let'+k+q; line(n,[(9.86,1.9),(9.86,2.68)],.006,SEAM,.35)
        n='plate'+k+q; line(n,[(6.35,-.45),(6.62,-.86)],.006,SEAM,.35); line(n,[(7.6,-.20),(7.85,-.68)],.006,SEAM,.35)
for p,im in IM.items(): w,h=SIZE[p]; im.resize((w,h),Image.LANCZOS).save(OUTD+p); print(p,(w,h))
