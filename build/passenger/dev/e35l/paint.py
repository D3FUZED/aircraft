# usage: paint.py   -> dev/e35l/e35l_Default.png, xml/e35lw.png, xml/e35lm.png (what polished metal mirrors) and six small ones (frame of the windscreen, wheels, lamp, disc of a vane): the white aircraft, drawn from nothing with the places of sheet.py; run prep.py first (it writes the outlines)
import sys,os,json,math,numpy as np
from PIL import Image,ImageDraw
D_=os.path.dirname(os.path.abspath(__file__)); H=D_+'/../../'; sys.path.insert(0,D_)
import shape as G, sheet as SH
RR=G.R; O=json.load(open(H+'xml/e35l_lines.json')); rad=math.radians
WHITE=(246,247,247); GREY=(203,206,209); PALE=(224,226,228); LINE=(172,175,178); FAINT=(214,216,218); SEAL=(74,77,80); GLASS=(38,44,52); METAL=(196,199,201); BLACK=(24,25,27); BAND=(82,85,88); DARK=(52,54,57)
im={'A':Image.new('RGB',SH.A,WHITE),'B':Image.new('RGB',SH.B,GREY)}; dr={k:ImageDraw.Draw(v) for k,v in im.items()}
def pts(n,P): P=np.array(P,float); b,c,r=SH.px(n,P[:,0],P[:,1]); return b,[(float(x),float(y)) for x,y in zip(c,r)]
def line(n,P,w=.012,col=LINE,close=False): # width in metres
    b,q=pts(n,P); k=SH.P[n][3]; q=q+q[:2] if close else q; dr[b].line(q,fill=col,width=max(1,round(w*k)),joint='curve')
def area(n,P,col): b,q=pts(n,P); dr[b].polygon(q,fill=col)
def ring(x,s,a,b,k=24): return [(x+a*math.cos(t),s+b*math.sin(t)) for t in np.linspace(0,2*math.pi,k,endpoint=False)]
def rnd(x0,x1,y0,y1,r,k=5):
    o=[]
    for x,y,t0 in((x1-r,y1-r,0),(x0+r,y1-r,90),(x0+r,y0+r,180),(x1-r,y0+r,270)): o+=[(x+r*math.cos(rad(t0+90*i/k)),y+r*math.sin(rad(t0+90*i/k))) for i in range(k+1)]
    return o
def sk(P): P=np.array(P,float); return list(zip(P[:,0],G.angle(P[:,0],y=P[:,1])*RR)) # (x, height) -> the plane of the skin
g0=G.turn(G.MAING[0],G.MAING[1])[1]-G.MAING[2]
def high(x,h): return (h+g0-x*math.sin(G.PITCH))/math.cos(G.PITCH) # height above the ground -> y
def grow(P,d): # outline moved outward
    P=np.array(P,float); m=P.mean(0); a=np.roll(P,1,0); b=np.roll(P,-1,0); t=b-a; n=np.stack([t[:,1],-t[:,0]],1); n/=np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-9); s=np.sign(((P-m)*n).sum(1).sum()); return P+n*s*d
def shade(n,P,a,b): # an outline filled from colour a at its top to b at its foot
    k,q=pts(n,P); q=[(round(x),round(y)) for x,y in q]; m=Image.new('L',im[k].size); ImageDraw.Draw(m).polygon(pts(n,P)[1],fill=255); x0,y0,x1,y1=m.getbbox(); t=np.linspace(0,1,y1-y0)[:,None,None]; im[k].paste(Image.fromarray(np.broadcast_to(np.array(a)*(1-t)+np.array(b)*t,(y1-y0,x1-x0,3)).round().astype('u1')),(x0,y0),m.crop((x0,y0,x1,y1)))
def onskin(P): o=[]; [o.extend([(a+(c-a)*i/6,b+(d-b)*i/6) for i in range(6)]) for (a,b),(c,d) in zip(P[:-1],P[1:])]; return sk(o+[P[-1]])
def body(n,left):
    line(n,[(.59,rad(t)*RR) for t in range(-90,91,5)],.012,(205,208,210)); line(n,[(23.965,rad(t)*RR) for t in range(-90,91,5)],.014,(120,120,120))
    for t0,t1,x1 in((42,30,.58),(-52,-56,.56),(-70,-73,.56),(90,90,.61)): line(n,[(.21+(x1-.21)*k/3,rad(t0+(t1-t0)*k/3)*RR) for k in range(4)],.014,(160,163,166)) # strips on the nose cap that lead lightning away
    # cockpit windows: the frames are pieces of their own; what lies here is only seen from far
    area(n,O['metal'],METAL); area(n,O['rim2'],(150,153,156)); area(n,grow(O['rim2'],-.012),(214,216,218)); line(n,[(x,math.pi/2*RR-.004) for x in np.linspace(2.44,3.17,9)],.018,(108,111,114)) # the last one: the gap between the two halves of the frame
    for k in('frame1','frame2'): area(n,O[k],BLACK)
    for k in('pane1','pane2'): area(n,O[k],DARK)
    for t in np.arange(47,90,2.3): area(n,ring(3.60,rad(t)*RR,.0075,.0075,6),(188,191,194)) # screws from side to side over the roof
    def window(x):
        w,h=G.WINS; s0=float(G.angle(x,y=G.WINY)[0]*RR); f=lambda d,r:[(a,s0+b) for a,b in rnd(x-w/2+d,x+w/2-d,-h/2+d,h/2-d,r)]
        area(n,f(-.022,.112),(196,199,202)); area(n,f(-.006,.098),(120,124,129)); area(n,f(.004,.090),(40,44,50)); shade(n,f(.020,.076),(76,83,92),(34,39,46)) # rim, seal, and a pane that is lighter above: the light falls in from there
    for x in G.WIN: window(x)
    if left:
        line(n,O['L1'],.050,BAND,True); line(n,sk([(4.70,-.44),(4.70,-.71)]),.016,(100,103,106)); q=float(G.angle(4.97,y=-.26)[0]*RR); area(n,ring(4.97,q,.050,.050),(176,179,182)); area(n,ring(4.97,q,.040,.040),(204,206,208)); area(n,[(4.945,q-.008),(5.0,q-.008),(5.0,q+.010),(4.945,q+.010)],(88,91,95)) # the grey seal round the door, a mark, and its handle
        for i in range(4): area(n,sk([(4.905+.036*i,-.175),(4.930+.036*i,-.175),(4.930+.036*i,-.135),(4.905+.036*i,-.135)]),(150,98,92)) # a word too small to read: exit
        q=O['C1']; line(n,q,.010,(176,179,182),True); low=[v for v in q if v[1]<float(G.angle(19.,y=-.80)[0]*RR)]; low.sort(); line(n,low,.013,(112,115,119))
        area(n,sk([(18.94,-.792),(19.27,-.792),(19.27,-.768),(18.94,-.768)]),(104,44,40)); area(n,sk([(18.94,-.82),(18.972,-.82),(18.972,-.74),(18.94,-.74)]),(104,44,40)); area(n,sk([(18.72,-.915),(18.78,-.915),(18.78,-.865),(18.72,-.865)]),(104,44,40)) # its dark red handle, and a small lock
        line(n,sk(rnd(1.60,2.09,-.95,-.47,.07)),.010,(150,153,156),True) # hatch on the nose with four latches, and two round lids behind it
        for x0,x1,y0,y1 in((1.823,1.837,-.555,-.505),(2.005,2.055,-.597,-.583),(2.005,2.055,-.827,-.813),(1.833,1.847,-.935,-.900),(2.193,2.207,-.555,-.505),(3.633,3.647,-.555,-.510)): area(n,sk([(x0,y0),(x1,y0),(x1,y1),(x0,y1)]),(46,48,51))
        for x,y,a in((2.20,-.55,.072),(3.64,-.54,.062)): line(n,ring(x,float(G.angle(x,y=y)[0]*RR),a,a),.008,(188,191,194),True)
    else:
        line(n,sk(rnd(12.535,13.045,-.245,.655,.10)),.013,(150,153,156),True); window(12.79) # exit over the wing
        for x0,x1,h0,h1 in((17.55,17.78,1.88,2.05),(17.80,18.02,1.76,1.95),(19.75,20.0,1.50,1.66)): line(n,sk(rnd(x0,x1,high(x0,h0),high(x0,h1),.02,3)),.01,FAINT,True) # water, waste, engine start
        line(n,sk(rnd(10.07,10.62,-1.06,-.63,.03)),.01,(196,199,202),True) # refuelling: three photos show the outline of this panel, round the lamp
        area(n,sk([(23.41,.717),(23.49,.704),(23.505,.62),(23.52,.53),(23.55,.406),(23.48,.394),(23.455,.50),(23.43,.61)]),DARK) # air for the small engine in the tail, and the panel behind the slot
        line(n,sk([(23.57,.68),(23.75,.66),(23.93,.635),(23.93,.50),(23.93,.39),(23.75,.39),(23.60,.392)]),.012,(168,171,174)); line(n,sk([(23.80,.615),(23.72,.625),(23.72,.53),(23.72,.44)]),.013,(120,123,127)); line(n,sk([(23.72,.53),(23.79,.525)]),.013,(120,123,127))
        area(n,sk([(22.41,.07),(22.68,.055),(22.71,-.105),(22.44,-.12)]),(176,179,182))
    for i in range(6): line(n,sk([(1.890,-.075-.022*i),(1.980,-.022-.022*i)]),.010,(48,50,53)) # five black stripes between the tubes and the vanes on the nose
    s=float(G.angle(4.22,y=-.85)[0]*RR); area(n,ring(4.22,s,.105,.062),(168,171,174)); area(n,ring(4.22,s,.093,.053),(222,224,225)); area(n,ring(4.215,s,.032,.024),(58,60,63)) # bright plate that feels the still air
    s=float(G.angle(10.425,y=-.70)[0]*RR); area(n,ring(10.425,s,.118,.074),(196,199,201)); area(n,ring(10.425,s,.110,.068),(226,228,229)); area(n,ring(10.425,s,.094,.056),(48,53,59)); area(n,ring(10.415,s+.006,.034,.021),(128,136,143)) # lamp that shines on the front edge of the wing
    for x,a in((10.0,1),(10.75,-1)): # red corners: here the rescuers may cut the body open
        for y,b in((-.36,1),(.68,-1)): area(n,sk([(x,y),(x+a*.085,y),(x+a*.085,y+b*.028),(x+a*.028,y+b*.028),(x+a*.028,y+b*.085),(x,y+b*.085)]),(158,58,52))
    # the fairing: its seams, and the round windows of the fuel gauges
    for x in(6.33,10.0): line(n,[(x,t) for t in np.linspace(-math.pi/2,float(G.edge(x)),9)*RR],.010,(206,209,211))
    line(n,sk([(v,-.47+.0035*(v-6.96)) for v in np.linspace(6.96,9.86,12)]),.010,(206,209,211))
    for x in((6.85,7.50,7.95,8.82,9.36,9.74) if left else(6.88,7.51,7.94,8.87,9.385,9.785)): s=float(G.angle(x,y=-.88)[0]*RR); [line(n,ring(x,s,.095*k,.12*k,20),.008,(214,217,219),True) for k in(1,.80)]
    if not left:
        for x,y in((11.88,-.58),(11.50,-.61),(10.79,-.62),(10.66,-.76)): area(n,ring(x,float(G.angle(x,y=y)[0]*RR),.013,.013,8),(82,85,88))
    # underneath: seams across and along, the lids of a few latches, a large hatch behind the wing
    zl=lambda x,z:float(G.angle(x,z=z,low=True)[0]*RR); SB=-math.pi/2*RR; K=(204,206,208)
    for x,z in((2.62,.62),(3.62,.72),(4.40,.72),(11.92,.86),(12.92,.86),(15.62,.86),(16.42,.80),(17.90,.62),(19.92,.52),(21.10,.40)): line(n,[(x,zl(x,q)) if q else(x,SB) for q in np.linspace(0,z,6)],.010,K)
    for x0,x1,z in((2.62,4.40,.36),(10.0,11.92,.44),(15.62,17.90,.42),(19.92,21.10,.25)): line(n,[(x,zl(x,z)) for x in np.linspace(x0,x1,9)],.010,K)
    line(n,[(16.62,SB),(16.62,zl(16.62,.24)),(16.68,zl(16.68,.30)),(17.24,zl(17.24,.30)),(17.30,zl(17.30,.24)),(17.30,SB)],.012,(184,187,190)); [area(n,[(x+a,zl(x+a,.18+b)) for a,b in((-.035,-.035),(.035,-.035),(.035,.035),(-.035,.035))],(176,179,182)) for x in(4.05,16.70)]
    line(n,[(x,zl(x,.30)) for x in np.linspace(.58,2.26,9)],.010,(168,171,174)); line(n,O['mw'],.012,(150,153,156),True)
    for x,v in((23.25,.10),(23.38,.22),(23.12,-.02),(23.45,.02)): s=float(G.angle(x,y=v)[0]*RR); area(n,ring(x,s,.012,.012,8),(150,153,157))
body('bodyL',True); body('bodyR',False)
from scipy.interpolate import PchipInterpolator
_N=[np.array(v) for v in zip(*G.NAC)]; _F=[PchipInterpolator(_N[0],v) for v in _N[1:]]
def reverser(x,t): # a direction seen from the middle of the engine -> the angle that the skin of the cover counts with
    T,B,I,O=(float(g(x)) for g in _F); w=np.radians(np.linspace(-90,90,361)); c,q=np.cos(w),np.sin(w); k=(np.abs(c)**2.12+np.abs(q)**2.12)**(-1/2.12); my=G.NC[0]+(x-17.35)*-math.tan(G.PITCH); return float(np.interp(rad(t),np.arctan2((T+B)/2+(T-B)/2*q*k-my,(O-I)/2*c*k),w))
for d in 'LR':
    n='fin'+d
    line(n,[(23.47,.81),(24.71,3.22)],.012,(178,181,184)); line(n,[(23.92,.74),(25.04,3.21)],.014,(140,143,147)) # the dark arch between the fixed piece under the tailplane and what moves with it is a piece of its own: see prep.py
    for x,y in((24.145,2.08),(23.97,1.74),(24.49,1.945),(24.31,1.53)): area(n,ring(x,y,.016,.016,8),(96,99,103)) # hinge points of the two halves of the rudder
    for q in 'oi':
        n='nac%s%s'%(d,q); D=(118,121,125); at=lambda x,t:(x+.0278*.57*math.sin(rad(t)),reverser(x,t)*.72) # the shells of the reverser stand on level ground, the cover leans a little: so its lines do too
        for g in(1,-1): # their outlines, exactly where the game cuts them out, with a small hook at the rear corner
            line(n,[at(20.12,g*t) for t in range(90,29,-5)]+[at(x,g*t) for x,t in((20.30,30),(20.55,30),(20.72,31),(20.86,32),(20.92,33.5),(20.94,37))]+[at(20.94,g*t) for t in range(47,91,5)],.011,D)
        a=lambda t:rad(t)*.72; line(n,[(17.62,a(t)) for t in range(-90,91,6)],.010,(212,214,216)); line(n,[(19.94,a(t)) for t in range(-90,91,6)],.010,(168,171,175))
        line(n,rnd(18.35,18.75,a(52),a(68),.03,2),.008,FAINT,True)
for n in('wLt','wRt','wLb','wRb'):
    top=n[2]=='t'; z=lambda P:[(x,-v) for x,v in P]; K=(150,154,158)
    b,c,r=SH.px(n,np.array([10.5,15.7]),np.array([-.9,-1.38])); dr['B'].rectangle([min(c),min(r),max(c),max(r)],fill=WHITE) # the round piece in front of the wing and the strip along the body have its colour
    line(n,z([(15.02,1.14),(14.98,3.79)] if top else [(14.97,1.14),(14.93,3.79)]),.02,K); line(n,z([(14.90,3.98),(15.63,7.47)]),.02,K); line(n,z([(14.92,3.80),(15.42,3.80)]),.02,K); line(n,z([(14.91,4.05),(15.42,3.92)]),.02,K); line(n,z([(15.63,7.47),(16.12,7.35)]),.02,K); line(n,z([(15.62,7.47),(16.22,9.74)]),.02,K); line(n,z([(16.20,9.74),(16.62,9.74)]),.02,K)
    if top:
        for a,b in((1.14,2.46),(2.50,3.82)): line(n,z([(14.61,a),(14.62,b),(14.99,b),(15.01,a)]),.018,K,True)
        line(n,z([(13.2,1.2),(13.55,3.8),(15.9,9.7)]),.014,(192,195,198))
        area(n,z([(x,v) for x,v in ring(14.05,5.40,.075,.075,16)]),(170,173,176)); area(n,z(ring(14.05,5.40,.05,.05,16)),(150,153,156)) # filler cap
        area(n,z([(13.35,1.2),(13.9,1.2),(14.02,2.1),(13.5,2.1)]),(203,206,209))
    else:
        line(n,z([(13.86,1.02),(13.83,1.46),(13.80,2.24),(14.50,2.24),(14.49,1.46),(14.49,1.02)]),.010,(140,144,148)); line(n,z([(13.83,1.50),(14.49,1.385)]),.008,(160,163,167)) # the door of the main leg: right on its cut edges (LEG in prep.py), and the seam to the piece that closes the hollow
        for i in range(9): x,v=12.95+i*.33,2.7+i*.8; line(n,z(ring(x,v,.17,.10,18)),.012,(189,192,195),True)
for n in('hLt','hRt','hLb','hRb'):
    k=SH.P[n]; b,c,r=SH.px(n,np.array([23.3,26.3]),np.array([.02,-3.85])); dr['B'].rectangle([min(c)-8,min(r)-4,max(c)+8,max(r)+4],fill=PALE)
    line(n,[(24.77,-.17),(25.55,-3.27),(25.70,-3.30),(26.06,-3.32)],.02,(150,154,158)); line(n,[(24.03,-.12),(25.05,-3.3)],.012,(196,199,202)); 
    if n[2]=='t': line(n,[(25.53,-.18),(25.20,-.18),(25.68,-2.07),(25.86,-2.07)],.016,(150,154,158))
for n in('pLt','pRt','pLb','pRb'):
    b,c,r=SH.px(n,np.array([17.2,22.]),np.array([-.7,-1.85])); dr['B'].rectangle([min(c)-6,min(r)-4,max(c)+6,max(r)+4],fill=WHITE); line(n,[(19.95,-.8),(19.95,-1.8)],.014,LINE)
# what polished metal mirrors, from straight down (bottom row) to straight up: the ground, light and a little warm; a thin dark line at the horizon; bright low sky, blue above. prep.py picks the row by the way the surface looks. At its left side it goes over into white paint
M=np.zeros((512,64,3)); ev=90-180*(np.arange(512)+.5)/512; K=[(-90,(164,159,151)),(-60,(168,163,155)),(-30,(172,167,160)),(-14,(160,156,150)),(-6,(122,120,118)),(-2,(92,92,94)),(2,(112,115,119)),(6,(206,208,210)),(12,(218,220,222)),(25,(202,207,211)),(50,(184,192,201)),(90,(196,202,208))]; e,v=zip(*K); v=np.array(v); c=np.stack([np.interp(ev,e,v[:,i]) for i in range(3)],-1)
w=np.clip((np.arange(64)+.5)/64/.27-.12,0,1)[None,:,None]; w=w*w*(3-2*w); M=np.array(WHITE)*(1-w)+c[:,None]*w; Image.fromarray(M.round().astype('u1')).save(H+'xml/e35lm.png')
def small(name,W,H_,f,ground): # drawn four times as large
    i=Image.new('RGB',(W*4,H_*4),ground); d=ImageDraw.Draw(i); X=lambda x,y:(x*W*4,(1-y)*H_*4); f(lambda P,c:d.polygon([X(*p) for p in P],fill=c),lambda P,w,c:d.line([X(*p) for p in P],fill=c,width=max(1,round(w*W*4)),joint='curve')); i.resize((W,H_),Image.LANCZOS).save(H+'xml/e35l%s.png'%name)
o=lambda r,x=0,y=0,k=40:[(.5+.48*(x+r*math.cos(t)),.5+.48*(y+r*math.sin(t))) for t in np.linspace(0,2*math.pi,k,endpoint=False)]
def frame(area,line): # bare metal round the windscreen: two rows of screws
    x0,x1,y0,y1=O['FR']; f=lambda P:[((a-x0)/(x1-x0),(b-y0)/(y1-y0)) for a,b in P]; q=f(O['metal']); area(q,METAL); line(q+q[:1],.012,(128,131,134))
    for L in O['screws']:
        L=np.array(L+L[:1]); d=np.r_[0,np.cumsum(np.hypot(*np.diff(L,axis=0).T))]
        for v in np.arange(.02,d[-1],.043): x,y=np.interp(v,d,L[:,0]),np.interp(v,d,L[:,1]); area(f(ring(x,y,.0085,.0085,8)),(132,135,138))
small('f',460,392,frame,(236,238,239))
def main(area,line): area(o(1),(150,153,156)); area(o(.93),(226,228,229)); line(o(.80)+o(.80)[:1],.012,(196,199,201)); area(o(.30),(206,208,210)); area(o(.25),(228,230,231)); area(o(.055,.52,.34),(64,66,69)); [area(o(.028,.72*math.cos(t),.72*math.sin(t),8),(164,167,170)) for t in np.linspace(0,2*math.pi,10,endpoint=False)]
small('wo',168,168,main,(150,153,156))
def inner(area,line): # the side that looks to the belly: slots all round, the brake behind
    area(o(1),(160,163,165)); area(o(.92),(196,198,199)); area(o(.42),(92,94,96)); area(o(.30),(132,135,137))
    for t in np.linspace(0,2*math.pi,16,endpoint=False): c,q=math.cos(t),math.sin(t); area([(.5+.48*(a*c-b*q),.5+.48*(a*q+b*c)) for a,b in((.56,-.055),(.80,-.095),(.84,-.05),(.84,.05),(.80,.095),(.56,.055))],(34,35,37))
small('wi',168,168,inner,(160,163,165))
def nose(area,line): area(o(1),(172,175,177)); area(o(.92),(224,226,227)); [area(o(.095,.60*math.cos(t),.60*math.sin(t),12),(52,54,57)) for t in np.linspace(0,2*math.pi,10,endpoint=False)]; area(o(.34),(178,181,183)); area(o(.27),(212,214,216))
small('wn',120,120,nose,(172,175,177))
def lamp(area,line): area(o(1),(112,115,118)); area(o(.95),(226,229,231)); area(o(.80),(196,203,208)); area(o(.62),(168,176,183)); area(o(.36),(120,127,134)); area(o(.20),(212,217,221))
small('l',56,56,lamp,(112,115,118))
def disc(area,line): # polished, so half of it mirrors the ground
    area(o(1),(124,127,130)); q=o(.95); area(q,(222,225,227)); area([p for p in q if p[1]<.47],(176,174,170)); [area(o(.055,.80*math.cos(t),.80*math.sin(t),8),(70,73,76)) for t in np.linspace(.2,2*math.pi+.2,8,endpoint=False)]
small('d',72,72,disc,(124,127,130))
im['A'].save(D_+'/e35l_Default.png'); im['B'].save(H+'xml/e35lw.png'); print('pictures',SH.A,SH.B)
