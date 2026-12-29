# usage: paint.py   -> dev/cl60/cl60.png, cl60n.png, cl60w.png, cl60m.png, cl60g.png, cl60d.png: the plain white aircraft, drawn from numbers in the places of sheet.py. Run it after prep.py (it reads shape.json)
import sys,os,json,math,numpy as np
H=os.path.dirname(os.path.abspath(__file__))+'/'; sys.path.insert(0,H); import body as B, sheet as Q; from body import phi
from PIL import Image,ImageDraw,ImageFilter
I=json.load(open(H+'shape.json')); WHITE=(243,243,241); LINE=(219,220,220); SEAM=(203,204,204); FAINT=(234,234,232); FRAME=(196,203,212); SEAL=(212,214,215); HAIR=(146,149,152); RED=(196,58,48); BLACK=(34,35,37); STEEL=(176,179,183)
SS=2 # drawn twice as large, so that slanted lines are smooth
class Pic:
    def __init__(s,w,h,c=WHITE): s.w,s.h=w,h; s.im=Image.new('RGB',(w*SS,h*SS),c); s.d=ImageDraw.Draw(s.im)
    def line(s,L,c,w): L=[(x*SS,y*SS) for x,y in L]; s.d.line(L,fill=c,width=max(1,round(w*SS)),joint='curve'); r=w*SS/2; [s.d.ellipse((x-r,y-r,x+r,y+r),fill=c) for x,y in(L[0],L[-1])] if w>=2 else 0
    def fill(s,L,c): s.d.polygon([(x*SS,y*SS) for x,y in L],fill=c)
    def save(s,n): s.im.resize((s.w,s.h),Image.BOX).save(H+n)
def more(L,step=.06,closed=False):
    o=[]; L=L+L[:1] if closed else L
    for a,b in zip(L,L[1:]): k=max(1,math.ceil(math.dist(a,b)/step)); o+=[(a[0]+(b[0]-a[0])*i/k,a[1]+(b[1]-a[1])*i/k) for i in range(k)]
    return o+[L[-1]]
def rr(x0,x1,y0,y1,r):
    o=[]
    for cx,cy,a in((x0+r,y0+r,180),(x1-r,y0+r,270),(x1-r,y1-r,0),(x0+r,y1-r,90)): o+=[(cx+r*math.cos(math.radians(a+t)),cy+r*math.sin(math.radians(a+t))) for t in(0,22,45,68,90)]
    return o
lens=lambda x,y,a,b:[(x+a*t,y+b*(1-t*t)**.8) for t in np.linspace(-1,1,15)]+[(x+a*t,y-b*(1-t*t)**.8) for t in np.linspace(1,-1,15)] # pointed at both ends
ell=lambda x,y,a,b,t=0,n=28:[(x+a*math.cos(u)*math.cos(t)-b*math.sin(u)*math.sin(t),y+a*math.cos(u)*math.sin(t)+b*math.sin(u)*math.cos(t)) for u in np.linspace(0,2*math.pi,n,endpoint=False)]
# ==== body and fin
p=Pic(Q.W,Q.H)
FL=B.FL
bx=lambda s,L:[Q.bodypx(s,x,float(phi(x,y))) for x,y in L]; bp=lambda s,L:[Q.bodypx(s,x,a) for x,a in L] # by height, by direction
def ring(s,x,c=FAINT,w=1.6,a=-90,b=90): p.line([Q.bodypx(s,x,math.radians(t)) for t in np.linspace(a,b,60)],c,w)
def along(s,y,x0,x1,c=FAINT,w=1.6): p.line(bx(s,more([(x0,y),(x1,y)],.1)),c,w)
for s in(1,-1):
    # joints of the skin: faint
    for x in(3.62,5.40,8.10,10.72,12.62,14.05,16.02,17.72): ring(s,x)
    along(s,2.98,3.62,14.0); along(s,1.86,2.5,5.4); along(s,1.92,11.2,17.6); along(s,1.38,2.45,5.2)
    # radome: its joint, the lightning strips, the glass over the two landing lamps
    ring(s,.64,(222,223,223),1.6)
    for L in([(.22,1.73),(.63,1.86)],[(.22,1.49),(.59,1.43)]): p.line(bx(s,more(L,.04)),(66,68,71),3.8) # two dark strips against lightning
    p.fill(bp(s,[B.lampoval(t,h*.86) for t,h in B.LW]+[B.lampoval(t,-h*.86) for t,h in B.LW[::-1]]),(40,41,43)); p.fill(bp(s,[B.lampoval(.5+(t-.5)*.8,h*.72) for t,h in B.LW]+[B.lampoval(.5+(t-.5)*.8,-h*.72) for t,h in B.LW[::-1]]),(128,111,80)); p.fill(bp(s,[B.lampoval(.66+.030*math.cos(a)/.279,.030*math.sin(a)) for a in np.linspace(0,2*math.pi,16)]),(236,212,160)) # the glass over the nose lamp; close by a loose piece lies over it
    # windscreen: the metal frame; the glass itself is loose
    lo=[(x,2.606+.0045*(x-1.6)) for x in np.linspace(1.592,3.448,40)]; bk=[(3.456,2.70),(3.458,3.0)]; hi=[(x,3.104) for x in np.linspace(3.458,2.44,26)]; L=[Q.bodypx(s,1.592,math.pi/2)]+[Q.bodypx(s,x,float(phi(x,y))) for x,y in lo+bk+hi]+[Q.bodypx(s,2.42,math.pi/2)]; p.fill(L,FRAME)
    pp=I['loops']
    for k in('pane1','pane2'): L=bp(s,pp[k]); p.line(L+L[:1],(110,113,117),4)
    # nose: the round panel, ports, probes' plates
    L=[(1.930,1.300)]+[(2.078+.148*math.cos(t),1.362+.148*math.sin(t)) for t in np.radians(np.linspace(180,95,9))]+[(2.152+.148*math.cos(t),1.362+.148*math.sin(t)) for t in np.radians(np.linspace(85,0,9))]+[(2.300,1.300)]+[(2.215+.085*math.cos(t),1.295+.085*math.sin(t)) for t in np.radians(np.linspace(0,-90,6))]+[(2.015+.085*math.cos(t),1.295+.085*math.sin(t)) for t in np.radians(np.linspace(-90,-180,6))]
    L=more([(x+.10*(y-1.36),y) for x,y in L],.012,True) # an upright round hatch with a flat foot beside the nose gear; its rubber edge is dark grey, soft, and fades at the foot
    for wd,dk in((6.5,.18),(5,.40),(3.4,1)):
        for a,b in zip(L,L[1:]): k=dk*float(np.interp((a[1]+b[1])/2,[1.21,1.24,1.33],[.22,.40,1])); p.line(bx(s,[a,b]),tuple(int(v*(1-k)+q*k) for v,q in zip(WHITE,(84,86,88))),wd)
    p.fill(bx(s,ell(2.165,1.575,.038,.036)),(30,31,33)); 
    if s>0: p.line(bx(s,ell(4.03,2.05,.034,.034)+[(4.064,2.05)]),(150,152,154),2.4); p.fill(bx(s,ell(4.03,2.05,.016,.016)),(96,98,100)) # only on the left; on the right a small port and three round vents
    else: p.fill(bx(s,ell(3.66,2.21,.017,.017)),(120,122,124)); [(p.fill(bx(s,ell(x,2.19,.030,.030)),(196,198,199)),p.fill(bx(s,ell(x,2.19,.020,.020)),(140,142,144))) for x in(6.57,6.95,8.86)]
    p.fill(bx(s,ell(3.95,1.36,.026,.024)),(48,50,52)) # ports
    for x in(.88,1.133): p.line(bx(s,[(x,1.80),(x+.030,1.745)]),(62,64,66),2.8) # two slanted slots
    if s<0: L=bx(s,more([(.665,1.625),(.685,1.645),(1.15,1.556),(1.18,1.53),(1.165,1.425),(1.135,1.397),(.685,1.36),(.665,1.38)],.04)); p.line(L+L[:1],(180,182,183),1.6) # the panel of the air driven generator behind the radome, right
    # the line where the fairing begins, and its own panels
    for X in(np.linspace(5.25,6.62,20),np.linspace(10.98,12.64,30)): p.line(bx(s,[(float(x),float(FL(x))) for x in X]),(222,223,222),1.5)
    p.line(bx(s,[(float(x),float(FL(x))) for x in np.linspace(6.62,6.76,5)]),(233,234,233),1.4)
    fz_=lambda x,z:Q.bodypx(s,x,float(np.interp(z,B.S(x,np.radians(np.linspace(-90,-15,200)))[1],np.radians(np.linspace(-90,-15,200))))); p.line(bx(s,[(5.25,float(FL(5.25))),(5.185,1.16)])+[fz_(x,z) for x,z in((5.20,.72),(5.32,.65),(5.44,.60),(5.54,.56),(5.70,.45),(5.78,.32),(5.815,.17),(5.82,0))],(214,215,215),1.6); p.line([fz_(6.82,z) for z in np.linspace(0,1.17,24)],(213,214,214),1.5) # and from its front end round to the middle of the belly (n8)
    p.fill(bx(s,ell(6.81,1.53,.040,.040)),(26,27,29)); p.line(bx(s,ell(6.81,1.53,.044,.044)+[(6.854,1.53)]),(170,172,173),1.8)
    if s<0: [p.fill(bx(s,ell(x,y,r_,r_)),(70,72,74)) for x,y,r_ in((6.84,1.29,.014),(6.87,1.21,.017),(6.89,1.17,.013))]; [p.line(bx(s,[(x-.03,y+d),(x+.03,y+d)]),(168,170,171),1.3) for x,y in((7.23,1.55),(7.50,1.54)) for d in(-.012,.012)] # three small holes in front of the right wing, two small texts
    # oval outlet of the air system high on the tail's root
    [p.fill(bx(s,[(x,y) for x,y in ell(15.40,3.165,.120,.036) if x>=q-.001]),tuple(int(a_*(1-k)+b_*k) for a_,b_ in zip((46,43,40),(206,201,190)))) for q,k in((15.27,0),(15.36,.15),(15.39,.35),(15.42,.6),(15.45,.85),(15.475,1))]; p.line(bx(s,[(15.29,3.195),(15.40,3.203),(15.50,3.190)]),(222,223,222),2) # small scoop high on the tail's root, dark in front, pale behind
    for x,y in((15.57,1.82),(15.83,1.62)): p.fill(bx(s,ell(x,y,.016,.016)),(178,180,180))
def door(s,x0,x1,y0,y1,r,w=.042): # the seal: a light grey band, and only a hairline at its inner edge
    p.fill(bx(s,more(rr(x0,x1,y0,y1,r),.02)),SEAL); p.fill(bx(s,more(rr(x0+w,x1-w,y0+w,y1-w,max(.02,r-w*.6)),.02)),WHITE); L=bx(s,more(rr(x0+w,x1-w,y0+w,y1-w,max(.02,r-w*.6)),.02)); p.line(L+L[:1],HAIR,1.7); L=bx(s,more(rr(x0,x1,y0,y1,r),.02)); p.line(L+L[:1],(190,193,195),1.5)
def band(s,L,w): # the same along the edge of a door that is cut out: as wide everywhere on the curved skin
    q=np.array(more([(x,a*Q.RB) for x,a in L],.02,True)[:-1]); t=np.roll(q,-3,0)-np.roll(q,3,0); t/=np.linalg.norm(t,axis=1)[:,None]; n=np.stack([-t[:,1],t[:,0]],1); c=q.mean(0); n*=np.sign(((c-q)*n).sum(1).mean()); i=q+n*w; f=lambda z:[Q.bodypx(s,x,a/Q.RB) for x,a in z]
    p.fill(f(q),SEAL); p.fill(f(i),WHITE); p.line(f(i)+f(i)[:1],HAIR,1.7); p.line(f(q)+f(q)[:1],(190,193,195),1.5)
band(1,pp['L1'],.042) # passenger door, left
p.fill(bx(1,more([(4.20,1.584),(5.21,1.584),(5.21,1.612),(4.20,1.612)],.05)),(212,214,216)); p.line(bx(1,more([(4.20,1.583),(5.21,1.583)],.05)),(178,180,182),1.4); p.line(bx(1,ell(4.63,3.45,.019,.019)+[(4.649,3.45)]),(150,152,154),1.6); p.fill(bx(1,ell(4.63,3.45,.011,.011)),(70,72,74)) # thin pale plate under the sill, spy hole
p.fill(bx(1,lens(4.71,1.90,.172,.034)),(150,150,146)); p.fill(bx(1,lens(4.715,1.895,.150,.023)),(222,219,208)); p.line(bx(1,[(4.60,1.90),(4.83,1.90)]),(118,119,118),2) # handle: a pale sunken lens
p.fill(bx(1,[(4.838,1.988),(4.862,1.975),(4.952,2.122),(4.928,2.135)]),RED) # rises towards the rear
L=bp(1,pp['C1']); p.line(L+L[:1],(206,208,209),2.0); p.fill(bx(1,lens(11.75,1.78,.162,.026)),(44,45,47)) # baggage door, left: pale line, dark pointed handle
PALE=(231,178,172); [p.line(bx(1,[(12.02,y),(12.02+l,y)]),PALE,1.4) for y,l in((1.85,.10),(1.826,.08),(1.802,.095))]
[p.line(bx(1,[(x,1.655),(x,1.688)]),(186,188,188),2.4) for x in(12.735,12.79,12.845)]
for s in(1,-1): # cabin windows, 255 x 390 mm with their light frame, glass that is a little lighter at the top, or a pale blind; none in front on the left, where the door is
    for x in I['windows'][1 if s>0 else 0:]:
        w=lambda d,c,y0=2.455,y1=2.845:p.fill(bx(s,more(rr(x-.1275-d,x+.1275+d,y0-d,y1+d,.070+d),.03)),c); shut=I['windows'][1 if s>0 else 0:].index(x) in I['blinds']['l' if s>0 else 'r']
        w(-.010,(165,167,169)); w(-.026,(217,217,213) if shut else (38,41,46))
        if not shut: [w(-.026,(35+2*k,38+2*k,43+2*k),2.455+.05*k) for k in range(6)]
E=(7.845,8.355,2.02,2.93); L=bx(-1,more(rr(*E,.085),.02)); p.line(L+L[:1],(176,179,181),1.9) # exit over the wing, right: one fine line round the fifth window, and a small pale red text under that window
[p.line(bx(-1,[(8.05,y),(8.05+l,y)]),PALE,1.4) for y,l in((2.362,.10),(2.340,.085),(2.318,.10))]
for a in((6.50,6.76,1.02,1.23),(4.40,4.62,1.18,1.36),(12.74,12.98,1.46,1.64),(11.20,11.44,1.40,1.62),(1.24,1.46,1.10,1.24)): L=bx(-1,more(rr(*a,.03),.04)); p.line(L+L[:1],(226,227,226),1.4) # guessed places of fuel, water, power, toilet: a hairline that is hardly there
p.fill(bx(-1,more([(13.50,2.05),(13.84,2.035),(13.885,2.24),(13.84,2.425),(13.50,2.435)],.05)),(176,166,155)) # soot round the trough of the tail engine's exhaust, which is a shape of its own
# belly: the door of the equipment bay at the back, drain and aerial plates
for s in(1,-1):
    f=lambda x,z:Q.bodypx(s,x,float(np.interp(z,B.S(x,np.radians(np.linspace(-90,-15,200)))[1],np.radians(np.linspace(-90,-15,200)))))
    p.line([f(x,.31) for x in np.linspace(13.42,14.55,12)],(196,198,198),1.6); p.line([f(14.55,z) for z in(0,.1,.2,.31)],(196,198,198),1.6); p.line([f(13.42,z) for z in(0,.1,.2,.31)],(150,152,153),3.4); p.line([f(13.39,z) for z in(0,.1,.2,.32)],(252,252,251),3) # the hatch under the tail with its raised front lip (b4, n8)
    for L in([(14.70,0),(14.70,.05),(15.15,.05),(15.15,0)],[(15.20,0)]+[(15.325-.125*math.cos(t),.075*math.sin(t)) for t in np.linspace(0,math.pi,9)][1:]): p.line([f(x,z) for x,z in more(L,.04)],(184,186,187),1.8) # and behind it a raised strip and an oval plate
    for x,z,r_,c in(((8.13,-.30,.150,(182,184,185)),(7.78,-1.10,.150,(212,213,213))) if s<0 else ((8.10,.36,.150,(182,184,185)),(8.12,.95,.150,(182,184,185)))): # round plates with a ring of bolts under the wing's middle (n8)
        p.line([f(x+r_*math.cos(t),abs(z)+r_*math.sin(t)) for t in np.linspace(0,2*math.pi,33)],c,1.6); [p.fill([f(x+(r_-.022)*math.cos(t)+.005*math.cos(q),abs(z)+(r_-.022)*math.sin(t)+.005*math.sin(q)) for q in np.linspace(0,6.28,6)],c) for t in np.linspace(0,2*math.pi,17)[:-1]]
    for x,z,r_ in(((7.62,-1.17,.020),(7.91,-.18,.012)) if s<0 else ((7.00,.21,.020),(7.62,.11,.012),(7.88,.18,.012),(6.55,.10,.016))): p.fill([f(x+r_*1.5*math.cos(t),abs(z)+r_*math.sin(t)) for t in np.linspace(0,6.28,12)],(78,80,82)) # drains
    for x in(2.62,3.1): p.line([f(x,z) for z in np.linspace(0,.5,8)],FAINT,1.6)
    p.line([f(x,z) for x,z in((.64,.31),(.8,.312),(1.0,.315),(1.2,.317),(1.42,.32))],(158,160,161),1.4) # the front doors of the nose gear: thin side lines, hardly anything in the middle (n8)
    for k in('nh','well'): L=bp(s,pp[k]); p.line(L+L[:1],(140,142,143),2.2)
# fin and rudder
F=I['fin']; hx=lambda y:17.31+(y-3.19)*.7273
for s in(1,-1):
    g=lambda x,y:Q.finpx(s,x,y); p.line([g(18.15,2.975),g(17.57,3.045),g(17.31,3.19),g(18.97,5.465),g(19.12,5.355),g(19.75,5.355)],(98,100,102),2.6) # the rudder; its top is a zigzag: up to a point, a little down, then level
    p.line([g(x,y-.004) for x,y in((17.90,5.74),(17.95,5.655),(18.04,5.525),(18.18,5.398),(18.36,5.355),(18.55,5.353),(18.79,5.400),(18.97,5.463),(19.3,5.543),(19.6,5.605),(19.85,5.663),(20.1,5.742))],(150,152,154),1.8) # the lower joint of the cover under the tailplane
    p.line([g(17.455,5.885),g(17.55,5.785)],(214,216,217),2.2) # the step where the metal of the front edge ends
    p.line([g(15.95,3.62),g(17.75,5.45)],FAINT,1.6)
    for y in(3.9,4.5,5.1): p.line([g(np.interp(y,F['y'],F['le'])+.12,y),g(hx(y)-.03,y)],FAINT,1.5)
    for y in(5.69,5.86): p.line([g(17.815,y),g(17.935,y)],(150,152,154),2.6) # marks for the tailplane's position
    p.fill([g(*a) for a in((17.84,5.066),(17.975,4.955),(18.24,4.955),(18.225,4.970),(17.985,4.980))],(168,170,171)) # the shadow of the louvre, which is a shape of its own
    p.fill([g(*a) for a in ell(16.47,3.94,.022,.022)],(70,72,74))
p.save('cl60.png')
# ==== engine covers
n=Pic(Q.NW,Q.NH)
for s in(1,-1):
    g=lambda x,a:Q.nacpx(s,x,a); A=np.radians(np.linspace(-180,180,60))
    n.line([g(12.44,a) for a in A],(208,210,211),1.6) # where the sliding part begins
    for x in(11.62,13.0): n.line([g(x,a) for a in A],(232,233,231),1.4)
    for a in(-2,176): n.line([g(x,math.radians(a)) for x in(11.16,12.44)],(206,208,209),1.5) # the level split of the cover
    if s>0: n.fill([g(11.61+.028*math.cos(t),math.asin(-.665)+.041*math.sin(t)) for t in np.linspace(0,2*math.pi,20)],(20,21,22)) # only on the left engine
    [n.fill([g(x,q+d) for x,d in((12.475,-.010),(12.54,-.010),(12.54,.010),(12.475,.010))],(166,168,170)) for q in(-.27,-.084)] # two faint dashes, .13 apart
    [n.fill([g(x,a) for x,a in((q,-.205),(q+.017,-.205),(q+.017,-.172),(q,-.172))],PALE) for q in(11.60,11.625,11.65,11.675,11.70)]
n.save('cl60n.png')
# ==== wings, tailplane, pylons
w=Pic(Q.WW,Q.WH); le=lambda z:6.965+.668*(z-1.366) if z<3.9 else 8.6577+.5077*(z-3.9); te=lambda z:10.985+.044*(z-1.44) if z<3.85 else 11.091+.297*(z-3.85)
fl=lambda z:np.interp(z,[1.4,4.0,7.55],[10.40,10.52,11.93]); al=lambda z:np.interp(z,[7.55,9.33],[11.80,12.36])
for s in(1,-1):
    for top in(True,False):
        g=lambda x,z:Q.wingpx(s,top,x,z); ln=lambda L,c,wd:w.line([g(*a) for a in L],c,wd)
        zz=np.linspace(1.45,9.2,30); ln([(le(z)+.16*(te(z)-le(z)),z) for z in zz],LINE,1.5); ln([(le(z)+.62*(te(z)-le(z)),z) for z in zz if z>1.8],LINE,1.5) # spars
        for z in(2.6,3.9,5.2,6.5,7.6,8.6): ln([(le(z)+.16*(te(z)-le(z)),z),(le(z)+.62*(te(z)-le(z)),z)],FAINT,1.4)
        D=(158,160,162)
        if top:
            ln([(10.62,1.42),(10.66,3.93)],D,2.6); ln([(10.66,3.99),(12.02,7.55)],D,2.6) # the flap's front edge under the back of the wing
            for a,b,x0,x1 in((1.95,3.75,(10.15,10.60),(10.20,10.63)),(4.15,5.35,(10.36,10.74),(10.82,11.20))): L=[(x0[0],a),(x1[0],b),(x1[1],b),(x0[1],a)]; ln(L+L[:1],(140,142,143),2.2) # spoilers
            L=[(10.05,1.55),(10.05,1.9),(10.6,1.9)]
        else:
            ln([(fl(z),z) for z in(1.42,3.95)],(170,172,174),2.4); ln([(fl(z),z) for z in(4.0,7.55)],(170,172,174),2.4)
            be=lambda z,d=.022:le(z)+.045*(te(z)-le(z))+d # just behind the metal edge: six groups of three small slots, and further out a round black vent (n8)
            for z in np.linspace(2.40,2.98,6): [ln([(be(z+d),z+d),(be(z+d+.022),z+d+.022)],(92,94,96),1.5) for d in(0,.030,.060)]
            w.fill([g(*q) for q in ell(be(4.77,.05),4.77,.026,.040)],(34,35,37))
            for z in(2.7,5.0,6.1,7.2,8.2): w.fill([g(*q) for q in ell(le(z)+.38*(te(z)-le(z)),z,.10,.055)],FAINT); w.line([g(*q) for q in ell(le(z)+.38*(te(z)-le(z)),z,.10,.055)],LINE,1.4)
        ln([(fl(7.55)-.08,7.55),(te(7.55),7.55)],D,2.8)
        ln([(le(9.36)-.02,9.36),(te(9.36)+.05,9.36)],(196,198,199),2.0); ln([(al(7.6),7.6),(al(9.33),9.33)],D,2.6); ln([(al(9.33),9.33),(te(9.3)+.02,9.33)],D,2.6)
        if not top: ln([(9.64,1.4),(9.64,1.72),(10.02,1.72),(10.02,1.4)],(150,152,153),2.4)
        t=lambda x,z:Q.tailpx(s,top,x,z); hl=lambda z:18.98+.445*(z-.24); w.line([t(hl(.2),.2),t(hl(2.9),2.9),t(20.72,2.98)],D,2.0); w.line([t(17.95+.662*.2+.18,.2),t(17.95+.662*2.9+.10,2.9)],FAINT,1.5)
    # nothing on the winglets: a line there would be .08 wide in the game's picture, and no photo shows one
w.save('cl60w.png')
# ==== polished metal: what it mirrors, by how far the skin looks up (sky above, a bright edge, then the ground)
v=np.linspace(1,-1,Q.MH); K=[(-1,(126,121,113)),(-.6,(146,141,133)),(-.30,(168,164,157)),(-.10,(122,120,117)),(-.02,(150,151,152)),(.04,(240,243,246)),(.16,(226,232,239)),(.40,(196,207,221)),(.70,(172,187,207)),(1,(158,175,198))] # below: the ground, brighter further out and dark at the horizon; above: a bright horizon and the sky
m=np.stack([np.interp(v,[a for a,_ in K],[c[i] for _,c in K]) for i in range(3)],-1); Image.fromarray(np.repeat(m[:,None],Q.MW,1).round().astype('u1')).save(H+'cl60m.png')
# ==== wheels: seven round holes in the main wheel, a white cover on the nose wheel
g=Pic(Q.GW,Q.GH,(150,152,154)); C=lambda k,r,f,x=0,y=0,**a:g.d.ellipse([SS*(128+256*k+x-r),SS*(128+y-r),SS*(128+256*k+x+r),SS*(128+y+r)],fill=f,**a)
C(0,122,(104,99,93)); C(0,113,(124,118,110)); C(0,101,(106,100,93)) # dull brownish metal with seven oval holes (a4, pp, s6)
for t in np.linspace(0,2*math.pi,8)[:-1]: g.fill([(128+76*math.cos(t)+21*math.cos(q)*math.cos(t)-15*math.sin(q)*math.sin(t),128+76*math.sin(t)+21*math.cos(q)*math.sin(t)+15*math.sin(q)*math.cos(t)) for q in np.linspace(0,6.28,18)],(22,22,22))
C(0,45,(138,132,124)); C(0,35,(108,104,98)); C(0,21,(140,136,130)); C(0,9,(60,58,56))
C(1,122,(206,207,206)); C(1,112,(236,236,234)); C(1,70,(222,222,220)); C(1,64,(238,238,236)); C(1,30,(150,152,154)); C(1,16,(70,72,74)); [C(1,5,(120,122,124),92*math.cos(t),92*math.sin(t)) for t in np.linspace(0,2*math.pi,10)[:-1]]
g.save('cl60g.png')
# ==== the lining of the intake: dark grey with rows of small holes, darker behind the lip
e=Pic(Q.DW,Q.DH,(54,56,59)); [e.d.rectangle((0,k*SS,Q.DW*SS,(k+1)*SS),fill=(max(24,54-(7-k)*6),max(25,56-(7-k)*6),max(27,59-(7-k)*6))) for k in range(8)]
for i in range(7):
    for j in range(6): e.d.ellipse([SS*(5+9*i+(4.5 if j%2 else 0)-1.5),SS*(15+10*j-1.5),SS*(5+9*i+(4.5 if j%2 else 0)+1.5),SS*(15+10*j+1.5)],fill=(66,68,71))
e.save('cl60d.png'); print('painted')
