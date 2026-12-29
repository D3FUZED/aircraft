# shape.py: the outer shape of the Legacy 600/650 as smooth curves; prep.py makes the mesh from it, paint.py the picture, lamps.py finds the skin with it.
# Metres from the tip of the nose: x back, y up from the middle of the round body, z to the left. Read off the maker's drawing (Airport Planning Manual EMB-135, figure 2.2.1)
# and, where a Legacy differs from that airliner (long belly fairing, winglets, strakes), off photographs with the doors and windows as a ruler.
import math,numpy as np
from scipy.interpolate import PchipInterpolator as PC
R=1.14; LEN=26.46; PITCH=math.atan2(.346,12.43) # the drawing's ground line: the nose stands lower
def curve(t,root=0):
    x,y=np.array(t,float).T; f=PC(np.sqrt(x) if root else x,y); lo,hi=x[0],x[-1]; return lambda q:f(np.sqrt(np.clip(q,lo,hi)) if root else np.clip(q,lo,hi))
TOP=curve([(0,-.79),(.02,-.755),(.1,-.665),(.18,-.6),(.26,-.55),(.34,-.5),(.5,-.41),(.75,-.29),(1,-.175),(1.25,-.075),(1.5,.02),(1.75,.105),(2,.185),(2.25,.265),(2.44,.33),(2.54,.4),(2.75,.55),(3,.72),(3.25,.88),(3.5,1.005),(3.75,1.085),(4,1.125),(4.25,1.14),(19,1.14),(19.6,1.13),(20.2,1.105),(20.83,1.07),(21.23,1.043),(22.13,.96),(22.88,.863),(23.7,.735),(23.98,.675),(24.2,.628),(24.39,.59)],1)
BOT=curve([(0,-.79),(.02,-.828),(.1,-.89),(.18,-.92),(.26,-.94),(.34,-.958),(.5,-.99),(.75,-1.03),(1,-1.065),(1.25,-1.09),(1.5,-1.115),(2,-1.138),(2.5,-1.14),(18,-1.14),(19.25,-1.14),(19.5,-1.125),(19.75,-1.105),(20,-1.08),(20.25,-1.04),(20.5,-1.),(20.75,-.95),(21,-.9),(21.25,-.84),(21.5,-.775),(22,-.63),(22.5,-.465),(23,-.29),(23.5,-.075),(23.98,.17),(24.2,.283),(24.39,.378)],1)
WID=curve([(0,0),(.02,.078),(.1,.165),(.18,.215),(.26,.26),(.34,.3),(.5,.385),(.75,.5),(1,.61),(1.25,.71),(1.5,.79),(1.75,.865),(2,.93),(2.25,.985),(2.5,1.03),(2.75,1.06),(3,1.09),(3.25,1.11),(3.5,1.127),(4,1.14),(19,1.14),(19.5,1.13),(20,1.1),(20.5,1.05),(21,.985),(21.5,.9),(22,.81),(22.5,.7),(23,.57),(23.25,.5),(23.5,.43),(23.75,.352),(23.98,.278),(24.2,.178),(24.39,.108)],1)
MID=curve([(0,-.79),(.1,-.775),(.5,-.7),(1,-.6),(1.5,-.48),(2,-.38),(2.5,-.29),(2.73,-.25),(2.91,-.2),(3.1,-.12),(3.45,-.03),(3.86,0),(19,0),(20,.02),(21,.08),(22,.17),(23,.3),(24,.43),(24.39,.484)])
# the long fairing under the body, with the extra tanks: how deep, how wide, how square, and where its upper edge is
F0,F1=5.1,18.35
DEEP=curve([(5.1,1.14),(5.6,1.145),(6,1.165),(6.35,1.198),(6.8,1.243),(7.25,1.279),(7.8,1.322),(8.5,1.374),(9.2,1.422),(10,1.472),(10.68,1.507),(11.5,1.556),(12.35,1.597),(13.1,1.627),(14,1.632),(15.2,1.602),(15.87,1.542),(16.6,1.44),(17,1.36),(17.5,1.255),(18,1.172),(18.35,1.132)]) # the line of the belly on three photos from both sides, 2 cm apart at most
WIDE=curve([(5.1,1.0),(5.6,1.03),(6.2,1.07),(7,1.105),(8,1.122),(10,1.12),(15.4,1.12),(16.1,1.095),(16.9,1.045),(17.6,1.005),(18.35,.98)]) # upright walls, hardly wider than the round body: where a lamp and an opening sit in them was seen from the side and from the front. At both ends the walls draw in under the round body, so that the fairing dies away without an edge
SQU=curve([(5.1,2.05),(5.5,2.5),(6,3.4),(7,5),(8,6),(9,6.8),(10,7.6),(11,9.5),(13,10),(14.8,10),(15.4,8.2),(16,6.4),(16.6,4.6),(17.2,3.2),(17.8,2.5),(18.35,2.05)]) # upright walls right to both ends
EDGE=curve([(5.1,-90),(5.25,-72),(5.42,-53),(5.54,-40),(5.7,-34.5),(5.9,-29.5),(6.2,-25.5),(6.5,-23),(7,-20.7),(7.5,-19.8),(8,-19.2),(10,-18.8),(12,-19),(14,-19),(14.75,-19.2),(15.5,-20.7),(16,-23),(16.5,-27.2),(17,-32.6),(17.25,-38.2),(17.6,-47),(18,-59),(18.35,-71)]) # level at .43 below the middle from 7.5 to 15, then down to the belly: read off four photos from both sides
def edge(x): # height of the upper edge of the fairing as an angle; below the bottom where there is none. Blunt in front, a long point behind
    x=np.asarray(x,float); return np.radians(np.where((x<=F0)|(x>=F1),-90,EDGE(x)))
_SOFT=curve([(5.1,6),(15.5,6),(17,10),(18.35,18)]); SOFT=lambda x:np.radians(_SOFT(np.clip(x,5.1,18.35))) # over this angle the body goes over into the fairing: a crease in front and over the wing, softer and softer to the rear
def body(x,t): # point of the skin on the left at x, t: angle round the body, -90 underside, 0 widest, 90 top, in radians
    x,t=np.broadcast_arrays(np.asarray(x,float),np.asarray(t,float)); c,s=np.cos(t),np.sin(t); m,w=MID(x),WID(x); y=np.where(s>=0,(TOP(x)-m)*s,(m-BOT(x))*s); z=w*c
    k=np.clip((edge(x)-t)/SOFT(x),0,1); k=np.where((x>F0)&(x<F1),k*k*(3-2*k),0); r=np.hypot(z,y)+1e-12; n=SQU(x); q=np.where(k>0,(np.abs(z/r/WIDE(x))**n+np.abs(y/r/DEEP(x))**n+1e-9)**(-1/n),r); d=q-r; e=.028*np.clip((x-F0)/.8,0,1)*np.clip((F1-x)/.8,0,1); g=r+np.maximum(0,(d+np.sqrt(d*d+e*e))/2-.0004)*k # a round hollow where the fairing leaves the body
    return np.stack([x,m+y/r*g,z/r*g],-1)
def normal(f,a,b,h=1e-4,la=(0,1e9),lb=(-1e9,1e9)): # direction of a surface f(a,b), by small steps
    a,b=np.broadcast_arrays(np.asarray(a,float),np.asarray(b,float)); a0,a1=np.clip(a-h,*la),np.clip(a+h,*la); b0,b1=np.clip(b-h,*lb),np.clip(b+h,*lb); n=np.cross(f(a1,b)-f(a0,b),f(a,b1)-f(a,b0)); l=np.linalg.norm(n,axis=-1,keepdims=True); return n/np.maximum(l,1e-12)
def bodyn(x,t): # outward direction of the skin
    x,t=np.broadcast_arrays(np.asarray(x,float),np.asarray(t,float)); n=normal(body,np.maximum(x,2e-4),t,la=(1e-5,24.39)); n=np.where((x<.002)[...,None],np.array([-1.,0,0]),n)
    p=body(x,t); o=np.stack([np.where(x<.05,-.03,0),p[...,1]-MID(x),p[...,2]],-1); f=np.where(((n*o).sum(-1)<0),-1,1); return n*f[...,None]
def angle(x,y=None,z=None,low=False): # the angle at which the skin has this height, or this distance to the side (upper half, or the lower one)
    T=np.linspace(-math.pi/2,0 if low else math.pi/2,721) if low or y is not None else np.linspace(0,math.pi/2,721); x=np.atleast_1d(np.asarray(x,float)); o=[]
    v=np.atleast_1d(np.asarray(y if y is not None else z,float))
    for a,b in zip(*np.broadcast_arrays(x,v)):
        P=body(np.full(len(T),a),T); q=P[:,1] if y is not None else (P[:,2] if low else -P[:,2]); b=b if y is not None or low else -b; q=np.maximum.accumulate(q); o.append(np.interp(b,q,T))
    return np.array(o)
# ---- wing: front edge, rear edge, heights of both, thickest above and below the line between them, at places z to the left
WING=dict(z=[1.0,1.14,3.81,9.8],lx=[11.11,11.18,12.51,15.5],tx=[15.5,15.49,15.35,16.6],ly=[-1.03,-1.02,-.89,-.55],ty=[-1.19,-1.18,-.94,-.53],up=[.29,.285,.195,.072],lo=[.32,.315,.15,.05],band=[.41,.41,.36,.25])
W_=lambda k,z:np.interp(z,WING['z'],WING[k])
def foil(u): u=np.clip(u,0,1); return 5/.5002*(.2969*np.sqrt(u)-.126*u-.3516*u*u+.2843*u**3-.1036*u**4) # half thickness of a common wing section, 1 at its thickest
ROOT=1.37 # here the polished front edge begins; between it and the body a slim piece in the colour of the body runs out to a point, 10.5 behind the nose
FORE=.70 # so far ahead of the wing's own front edge
def glove(z): return 1-np.sqrt(1-np.clip((ROOT-np.asarray(z,float))/.264,0,1)**2) # 0 at the start of the wing's own front edge, 1 where that piece meets the body: a quarter of an ellipse, so it leaves the wing straight and ends flat against the wall of the body
def wing(u,z,side): # u 0 front edge to 1 rear edge; side 1 above, -1 below
    u,z=np.broadcast_arrays(np.asarray(u,float),np.asarray(z,float)); g=glove(z); lx=W_('lx',z)-FORE*g; tx=W_('tx',z); ly=W_('ly',z)-.01*g; ty=W_('ty',z); t=W_('up',z) if side>0 else -W_('lo',z); t=t*(1-g*.52*(1-np.clip((tx-lx)*u/1.75,0,1))**1.3) # thinner in front than the wing, a round snout seen from the side
    return np.stack([lx+(tx-lx)*u,ly+(ty-ly)*u+t*foil(u)+side*.0008*u,z],-1)
# ---- winglet: middle line, front and rear edge, half thickness, angle of the upper side
_T=np.array([(9.8,-.548,15.5,16.6,.061),(9.96,-.541,15.62,16.612,.056),(10.08,-.508,15.75,16.624,.051),(10.17,-.44,15.87,16.642,.046),(10.225,-.345,15.975,16.67,.042),(10.262,-.22,16.075,16.715,.037),(10.407,.32,16.46,16.905,.026),(10.55,.85,16.84,17.092,.016),(10.566,.915,16.885,17.115,.012),(10.577,.955,16.92,17.13,.009),(10.585,.985,16.975,17.142,.004)]) # z, y, front edge, rear edge, half thickness
def _tip(): # the same as one soft curve: eight steps in the bend, two up the blade, three at the rounded end
    d=np.r_[0,np.cumsum(np.hypot(np.diff(_T[:,0]),np.diff(_T[:,1])))]; f=PC(d,_T); e=f.derivative(); q=np.r_[np.linspace(0,d[5],9),d[6],d[7],d[8],d[9],d[10]]; o=[]
    for v in q: p=f(v); t=e(v); o.append((*[float(k) for k in p],math.degrees(math.atan2(t[1],t[0])) if v>0 else 2))
    return o
TIP=_tip()
# ---- engine cover, left: x, top, bottom, inner side, outer side
NAC=[(17.0,1.15,.005,1.548,2.662),(17.1,1.19,-.055,1.52,2.69),(17.25,1.235,-.12,1.49,2.72),(17.5,1.265,-.175,1.463,2.75),(17.75,1.285,-.205,1.455,2.762),(18,1.3,-.225,1.45,2.768),(18.35,1.303,-.238,1.45,2.77),(18.8,1.296,-.222,1.452,2.766),(19.3,1.278,-.175,1.468,2.752),(19.9,1.238,-.105,1.495,2.725),(20.4,1.168,-.03,1.53,2.682),(20.8,1.09,.048,1.585,2.615),(21.23,.965,.16,1.7,2.505)]
NC=(.585,2.105) # middle of the intake: height, distance from the middle of the aircraft
# ---- fin
_E=np.array([(1.0,17.6),(1.14,18.3),(1.29,19.0),(1.47,19.98),(1.565,20.5),(1.655,20.98),(1.73,21.33),(1.785,21.59),(1.835,21.80),(1.89,21.965),(1.96,22.095),(2.05,22.195),(2.2,22.325),(2.4,22.48),(2.72,22.725),(3.3,23.16),(3.9,23.61)]) # height, front edge: straight above, one soft curve into the long low front part (measured on two photos whose cameras were found)
_FLE=PC(_E[:,0],_E[:,1]); FLE=lambda y:_FLE(np.clip(y,1.0,3.9))
FTE=lambda y:np.interp(y,[.5,3.3,3.6],[24.42,25.415,25.52])
FLINE=lambda y:22.725+(np.asarray(y,float)-2.72)*.75-.045
CAPX,CAPY=23.93,3.865 # the fixed cap on the fin ends here, in front of the tailplane; its flat top
def finhalf(x,y):
    x,y=np.broadcast_arrays(np.asarray(x,float),np.asarray(y,float)); le,te=FLE(y),FTE(y); s=np.maximum(FLINE(y),le); H=np.interp(y,[1.1,3.3,3.72,3.80,3.84,3.865],[.185,.125,.118,.108,.085,.045]); a=H*foil((x-s)/(te-s)); d=np.maximum(x-le,0); far=np.clip((te-x)/2.,0,1); b=np.where(le<s-.02,(.075*(1-np.exp(-d/.9))+.03*(1-np.exp(-d/.08)))*np.minimum(1,far*2),0); m=np.maximum(a,b); e=.03; return np.where(d<=0,0,np.where(te-x<=0,.008,(a+b+np.sqrt((a-b)**2+e*e*np.minimum(1,b/.03)))/2*np.minimum(1,far*6)+.008*(1-np.minimum(1,far*6))))
# behind the cap: a narrow hump over the tailplane that rises to the rear and is cut off there, and a slim piece under it
BUL=dict(top=curve([(23.93,3.80),(23.97,3.825),(24.2,3.855),(24.6,3.905),(25.1,3.965),(25.6,4.01),(26.0,4.032),(26.24,4.034),(26.36,4.032),(26.43,4.022),(26.46,3.998)]),bot=curve([(23.55,3.60),(23.80,3.56),(23.90,3.50),(23.95,3.40),(24.0,3.32),(24.08,3.295),(24.5,3.288),(25.44,3.288),(25.48,3.31),(25.51,3.44),(25.56,3.50),(25.68,3.56),(25.8,3.605),(26,3.675),(26.2,3.74),(26.36,3.815),(26.43,3.848),(26.46,3.873)]),
    half=curve([(23.93,.085),(23.97,.095),(24.4,.10),(25.2,.105),(25.7,.098),(26.05,.090),(26.24,.084),(26.36,.080),(26.43,.074),(26.46,.056)]),low=curve([(23.55,.03),(23.85,.085),(23.92,.112),(23.98,.130),(24.1,.137),(24.8,.139),(25.3,.136),(25.5,.124),(25.7,.106),(26.05,.090),(26.24,.084),(26.36,.080),(26.43,.074),(26.46,.056)]),
    mid=curve([(23.5,3.77),(26.0,3.77),(26.2,3.80),(26.36,3.90),(26.43,3.93),(26.46,3.935)])) # its top was read off four photos from both sides, 3 cm apart at most
# ---- tailplane: z, front edge, rear edge, half thickness (height 3.765)
HT=dict(z=[0,.12,3.27,3.52,3.66,3.73,3.77],lx=[23.6,23.66,24.82,24.885,24.97,25.10,25.32],tx=[25.5,25.53,26.045,26.09,26.115,26.122,26.128],h=[.128,.125,.044,.040,.035,.030,.022],y=[3.768]*7)
HORN=3.27 # outside of this the elevator reaches forward, up to a slanting line: from here to the tip the front part belongs to the fixed plane
HLINE=lambda z:np.interp(z,[3.27,3.73],[25.32,25.10]); HAXIS=(25.55,14) # the front of that horn; the line that the elevator turns about there, and by how many degrees its rear edge hangs down on a parked aircraft
TRIM=math.radians(3); TPIV=24.9 # a parked aircraft has the front edge of the whole tailplane turned down by this much
H_=lambda k,z:np.interp(z,HT['z'],HT[k])
def tail(u,z,side): u,z=np.broadcast_arrays(np.asarray(u,float),np.asarray(z,float)); lx,tx=H_('lx',z),H_('tx',z); x=lx+(tx-lx)*u; return np.stack([x,H_('y',z)+(x-TPIV)*math.tan(TRIM)+side*(H_('h',z)*foil(u)+.0008*u),z],-1)
# ---- places
WIN=[7.52,8.21,8.90,9.58,10.37,11.18,11.99,12.79,13.70,14.53,15.32]; WINY=.30; WINS=(.325,.355) # cabin windows: the same on both sides; width and height
NOSEG=(2.20,-1.94,.245); MAING=(14.63,-2.15,.381,2.055) # wheels: x, y, radius, distance of the pair from the middle
def turn(x,y): c,s=math.cos(PITCH),math.sin(PITCH); return x*c-y*s,x*s+y*c # to level ground: x back, y up
