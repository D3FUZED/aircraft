# own wing.png for the E-jets (wings, tailplane, pylons, flap fairings, fan, exhaust, tail cone, tyres): everything is drawn here; places come from the geometry (full/e175) and stay the same as in the old picture, which held pieces of photos
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from draw import *
N=4096; K=N/1000; im=Image.new('RGB',(N,N),(196,199,202)); d=ImageDraw.Draw(im); D,_=full('e175'); T=D['tex']=='wing.png' # all numbers below: thousandths of the picture, y down
def P(l): return [(x*K,y*K) for x,y in l]
def poly(l,c): d.polygon(P(l),fill=c)
def line(l,c,w): d.line(P(l),fill=c,width=max(1,round(w*K)),joint='curve')
def hull(o):
    q=D['S'][T&(D['O']==o)].reshape(-1,2)*[1000,-1000]+[0,1000]; q=sorted(set(map(tuple,q.round(2)))); r=[]
    for s in(q,q[::-1]):
        h=[]
        for p in s:
            while len(h)>1 and (h[-1][0]-h[-2][0])*(p[1]-h[-2][1])-(h[-1][1]-h[-2][1])*(p[0]-h[-2][0])<=0: h.pop()
            h.append(p)
        r+=h[:-1]
    return r
def at(l,x): return float(np.interp(x,[p[0] for p in l],[p[1] for p in l]))
def lerp(a,b,t): return tuple(int(round(a[i]+(b[i]-a[i])*t)) for i in range(3))
def shade(box,f): # box filled by a function of (u,v) 0..1 -> colour array
    x0,y0,x1,y1=[int(round(v*K)) for v in box]; V,U=np.mgrid[0:y1-y0,0:x1-x0]; im.paste(Image.fromarray(np.asarray(f((U+.5)/(x1-x0),(V+.5)/(y1-y0))).clip(0,255).round().astype('u1')),(x0,y0))
SKIN,BOX,EDGE,LN,SLAT=(202,205,208),(170,173,177),(206,208,211),(118,121,125),(218,220,223)
# --- wing: front edge up, tip left
LE=[(0,797),(223,690),(474,558),(772,400),(955,290),(1000,263)]; TE=[(0,865),(223,797),(417,740),(474,725),(765,640),(1000,640)]; f=lambda t:[(x,at(LE,x)+(at(TE,x)-at(LE,x))*t) for x in(0,120,223,340,474,620,772,860,955,1000)]
poly([(0,at(LE,0)-40)]+[(x,y-40) for x,y in LE]+[(x,y+40) for x,y in TE[::-1]],SKIN); poly([(x,y-40) for x,y in LE]+f(.13)[::-1],SLAT); poly(f(.17)+f(.66)[::-1],BOX); line(f(.13),LN,.9); line(f(.17),(140,143,147),.7); line(f(.66),(140,143,147),.7)
for x in(300,398,560,668,815): a,b=at(LE,x),at(f(.13),x); line([(x-6,a-20),(x+3,b)],LN,.9) # gaps between the slats
for x in(286,372,474,566,668,772,868): a,b=at(f(.17),x),at(f(.66),x); line([(x,a),(x+4,b)],(153,156,160),.6)
for x in range(300,940,46): y=at(f(.42),x); s=-.47; line([(x-9,y+9*.47),(x+9,y-9*.47)],(156,159,163),3.4); line([(x-8,y+8*.47),(x+8,y-8*.47)],BOX,2.4) # tank hatches
for o in('aileron.l','flap.l.003','flap.l.005','flap.l.1'): h=hull(o); poly(h,(196,199,203)); line(h+h[:1],LN,1.)
for o in('spoiler.l.1','spoiler.l.2'): h=hull(o); poly(h,(186,189,193)); line(h+h[:1],LN,1.)
h=hull('spoiler.l.2'); x0,x1=min(p[0] for p in h),max(p[0] for p in h)
for t in(1/3,2/3): x=x0+(x1-x0)*t; yy=[p for p in np.linspace(at(f(.6),x),at(f(1),x),2)]; line([(x,min(yy)+14),(x+3,max(yy)-14)],LN,.8)
# --- tailplane: front edge below, tip right
h=[(20,455),(425,370),(425,490),(400,500),(75,745),(55,745)]; poly(h,SKIN); poly([(44,547),(400,418),(400,452),(60,655)],BOX); line([(44,547),(400,418),(400,452),(60,655),(44,547)],(142,145,149),.7)
F=[(68,735),(404,484)]; B=[(62,690),(404,460)]; poly([F[0],F[1],(425,470),(425,440),B[1],B[0],(50,745)],(222,224,227)); line(B,LN,.9)
for t in(.3,.62): line([(F[0][0]+(F[1][0]-F[0][0])*t,F[0][1]+(F[1][1]-F[0][1])*t+8),(B[0][0]+(B[1][0]-B[0][0])*t-4,B[0][1]+(B[1][1]-B[0][1])*t)],LN,.8)
h=hull('elevator.l'); poly(h,(196,199,203)); line(h+h[:1],LN,1.)
# --- pylons and main gear struts, flap fairings, cockpit window bars: light grey, few joints
poly([(400,0),(1000,0),(1000,135),(400,135)],(198,201,204)); shade((400,0,1000,135),lambda u,v:np.array([198,201,204])*(1.03-.10*v)[...,None])
for x,a,b in((462,34,52),(515,24,58),(548,12,80),(600,40,88),(662,38,88)): line([(x,a),(x,b)],(148,151,155),.6)
line([(548,60),(700,58)],(158,161,165),.6); line([(572,66),(588,66),(588,78),(572,78),(572,66)],(150,153,157),.6)
shade((400,140,1000,262),lambda u,v:np.array([204,207,210])*(1.02-.13*smooth(.35,1,v))[...,None]); line([(648,175),(648,250)],(150,153,157),.7); line([(560,190),(560,246)],(168,171,175),.5)
# --- engine: spinner with its white mark, fan blades, hot part; tail cone
shade((40,0,390,158),lambda u,v:np.full(u.shape+(3,),[40.,41,44])); poly([(97,112),(121,92),(121,100),(100,122)],(214,216,218))
def fan(u,v): t=1-np.abs(2*v-1); e=np.array([44,45,48])+(np.array([92,95,100])-[44,45,48])*(smooth(.30,.95,u)*(.35+.65*t))[...,None]; return e
shade((0,155,400,305),fan)
def hot(tint,rings,back=0): # brushed metal: bright above, dark below, a little warmer to the rear
    def g(u,v):
        c=metal((v*.94+.03).clip(0,1)); c=c*.72+38; w=smooth(.15,1,1-u if back else u)[...,None]; c=c*(1-w*tint)+c*np.array([.93,.84,.74])*w*tint
        for r,k in rings: c*=(1-k*np.exp(-((u-r)*340)**2))[...,None]
        return c
    return g
shade((20,310,232,400),hot(.75,[(.22,.35),(.23,-.18),(.47,.3),(.48,-.14),(.70,.3),(.71,-.14),(.93,.4)]))
shade((330,780,447.5,980),hot(.9,[(.12,.25),(.55,.25),(.56,-.12)],1)); shade((447.5,780,610,980),hot(.45,[(.02,.5),(.30,.28),(.31,-.14),(.62,.28),(.63,-.14)],1))
# --- tyre with its wheel
cx,cy=790,822; x0,y0,x1,y1=[int(v*K) for v in(cx-145,cy-145,cx+145,cy+145)]; Y,X=np.mgrid[y0:y1,x0:x1]; r=np.hypot(X/K-cx,Y/K-cy); an=np.arctan2(Y/K-cy,X/K-cx); c=np.full(r.shape+(3,),[27.,27,29])
def ring(a,b,col,k=1.): m=(smooth(a-.4,a+.4,r)*(1-smooth(b-.4,b+.4,r))*k)[...,None]; c[:]=c*(1-m)+np.array(col,'f8')*m
ring(118,121,(36,36,38)); ring(96,98,(38,38,40)); ring(76,79,(18,18,19)); ring(0,69,(150,153,157)); ring(64.5,69,(178,181,184)); ring(60,63,(112,114,118)); ring(24,57,(138,141,145)); ring(0,20,(168,171,174)); ring(20,22.5,(96,98,101)); ring(0,8,(120,122,126))
q=((an/(2*np.pi)*12)%1-.5)*2*np.pi/12; hole=np.hypot(r*np.cos(q)-43,r*np.sin(q)*1.0); m=(1-smooth(6.6,7.4,hole))[...,None]; c=c*(1-m)+np.array([40,41,43])*m; q=(((an/(2*np.pi)*12)+.5)%1-.5)*2*np.pi/12; m=(1-smooth(1.6,2.3,np.hypot(r*np.cos(q)-30,r*np.sin(q))))[...,None]; c=c*(1-m)+np.array([92,94,98])*m
im.paste(Image.fromarray(c.clip(0,255).round().astype('u1')),(x0,y0))
im.resize((2048,2048),Image.LANCZOS).save(OUT+'wing.png'); print(OUT+'wing.png')
