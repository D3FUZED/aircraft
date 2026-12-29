# sheet.py: the places in the picture, for prep.py (shape) and paint.py (colour). Everything is laid out in metres, 48 wide, at one scale.
# The body is unrolled around its own middle line, left and right apart; so are the engines. The fin, the wings and the tailplane are seen flat, each side in a place of its own.
import json,math,os,numpy as np
H='/work/'
W,HI=48.,15.; PX=4096; K=PX/W; PY=int(round(HI*K/16))*16; HI=PY/K
RB,RE=1.3,.62 # how many metres of the picture one radian around the body and around an engine takes
# place: corner (metres from the left, metres from the foot), size, and the source's x that lies at its left edge
PL={'bodyL':(.1,10.6,21.0,4.25,-7.78),'bodyR':(21.4,10.6,21.0,4.25,-7.78),'finL':(.1,5.75,12.3,4.7,2.46),'finR':(12.7,5.75,12.3,4.7,2.46),
 'engLO':(25.3,8.1,7.3,2.15,-2.0),'engLI':(32.9,8.1,7.3,2.15,-2.0),'engRO':(25.3,5.75,7.3,2.15,-2.0),'engRI':(32.9,5.75,7.3,2.15,-2.0),
 'fairL':(40.6,8.5,5.9,1.75,-.7),'fairR':(40.6,6.6,5.9,1.75,-.7),
 'wingLT':(.1,2.9,13.1,2.7,.55),'wingRT':(13.5,2.9,13.1,2.7,.55),'wingLB':(.1,.1,13.1,2.7,.55),'wingRB':(13.5,.1,13.1,2.7,.55),
 'tailLT':(27.0,2.9,4.2,2.3,12.0),'tailRT':(31.5,2.9,4.2,2.3,12.0),'tailLB':(27.0,.1,4.2,2.3,12.0),'tailRB':(31.5,.1,4.2,2.3,12.0)}
# photos of the two aircraft show the fin, its rudder and the tail's end further forward than the source has them, and the tailplane with them (metres; x and y as on the finished aircraft)
FWD=dict(tail=.17,cone=.20)
def _f(y): return 8.854+(y-1.2)/.9693*.6635,13.085+(y-1.14)*.3984,np.maximum(0,.28+(y-5.42)*.0584),.31-(y-1.14)*.0185 # front and rear edge at that height, and how far each moves
def finto(x,y): a,b,p,q=_f(y); return x-(p+(q-p)*np.clip((x-a)/(b-a),-.2,1.1)) # from the source's place to the real one
def finfrom(x,y): a,b,p,q=_f(y); return a+(x-a+p)/(1-(q-p)/(b-a)) # and back, for the lines drawn on it
def nose_glass(t): # the outline of the lamp's glass on the nose seen from above, as a part of half its size (left, back): nearly straight in front with tight corners, one arch behind
    c,n=math.cos(t),math.sin(t); p=2.0 if c>0 else 3.0; return np.sign(n)*abs(n)**(2/p)*.92,np.sign(c)*abs(c)**(2/p)*(.92 if c>0 else .96)
F=H+'dev/dh8a/lines.json'
class Lines: # middle, half height and half width along the body and along an engine (written by prep.py)
    def __init__(s,k): d=json.load(open(F))[k]; s.x,s.c,s.h,s.w=(np.array(d[q]) for q in 'xchw')
    def at(s,x): return np.interp(x,s.x,s.c),np.interp(x,s.x,s.h),np.interp(x,s.x,s.w)
class Sheet:
    def __init__(o): o.body=Lines('body'); o.eng=Lines('eng')
    def put(o,n,a,b): p=PL[n]; return np.stack([(p[0]+a)/W,(p[1]+b)/HI],-1)
    def around(o,n,L,P,side,zc,R): # side: 1 when the picture shows the skin on the +z side of the middle line zc
        c,h,w=L.at(P[:,0]); t=np.arctan2((P[:,1]-c)/h,side*(P[:,2]-zc)/w); t=np.where(t<-2.4,t+2*math.pi,t); return o.put(n,P[:,0]-PL[n][4],np.clip(R*(t+math.pi/2)+.08,.02,PL[n][3]-.02))
    def bodyuv(o,P): s=1 if P[:,2].mean()>0 else -1; return o.around('bodyL' if s>0 else 'bodyR',o.body,P,s,0,RB)
    def enguv(o,P): m=P[:,2].mean(); s=1 if m>0 else -1; q=1 if abs(m)>3.9547 else -1; return o.around('eng'+('L' if s>0 else 'R')+('O' if q>0 else 'I'),o.eng,P,s*q,s*3.9547,RE)
    def finuv(o,P): n='finL' if P[:,2].mean()>0 else 'finR'; return o.put(n,P[:,0]-PL[n][4],np.clip(P[:,1]-1.0,.02,4.68))
    def fairuv(o,P): n='fairL' if P[:,2].mean()>0 else 'fairR'; t=np.arctan2(np.abs(P[:,2]),P[:,1]-.2); return o.put(n,P[:,0]-PL[n][4],.05+1.15*t)
    def wing(o,P,up,k='wing'): n=k+('L' if P[:,2].mean()>0 else 'R')+('T' if up else 'B'); return o.put(n,np.abs(P[:,2]),np.clip(P[:,0]-PL[n][4],.02,PL[n][3]-.02))
# the small picture, 4 x 2 metres: glass, hubs and lamps, each seen from the front. place: metres from the left and from the top, size (written by small.py)
SM={'side':(.05,.05,1.25,.43),'front':(1.40,.05,1.25,.43),'win':(2.75,.05,.26,.36),'look':(3.10,.05,.37,.46),'win2':(3.55,.05,.26,.36),'hub':(.05,.65,.42,.42),'hubF':(.52,.65,.30,.30),'lamp':(.88,.65,.18,.18),'eye':(1.15,.65,.18,.18),'fit':(1.45,.65,.10,.10),'fit2':(1.65,.65,.18,.18),'landing':(.05,1.10,.72,.60),'oval':(.95,1.10,.24,.13),'burn':(1.30,1.10,1.60,.16),'plate':(1.30,1.35,.62,.50),'glass':(2.10,1.35,.34,.34),'port':(.95,1.30,.12,.12),'rose':(2.55,1.35,.24,.24)}
def small(n,u,v): x,y,w,h=SM[n]; u,v=min(1,max(0,u)),min(1,max(0,v)); return ((x+.004+(w-.008)*u)/4,1-(y+.004+(h-.008)*(1-v))/2)
def texels(n): # every pixel of a place: rows and columns in the picture, and its metres from the left and the foot of the place
    x,y,w,h,_=PL[n]; c=np.arange(int(x*K),int((x+w)*K)); r=np.arange(int(PY-(y+h)*K),int(PY-y*K)); a,b=np.meshgrid((c+.5)/K-x,(PY-r-.5)/K-y); return slice(r[0],r[-1]+1),slice(c[0],c[-1]+1),a,b
