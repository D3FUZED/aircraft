# writes xml/<name>_{l,r,n}.xml: gear of the 737 NG/MAX as FlightGear animations over one value: 0 = parked, 1 = up (property own/up)
# usage: b738_gearxml.py <name> <main leg squeezed by, m> <nose leg squeezed by, m> [x of nose leg pivot]     The models hang on unloaded legs; parked they are pushed in, after take-off they get long again.
import math,numpy as np,sys,os
NAME=sys.argv[1]; COMP=float(sys.argv[2]); NC=float(sys.argv[3]); O=[]
def rx(t): c,s=math.cos(math.radians(t)),math.sin(math.radians(t)); return np.array([[c,-s],[s,c]]) # turns (y,z) round x
def head(k,names,ent): return ' <animation>\n  <type>'+k+'</type>\n'+''.join(f'  <object-name>{n}</object-name>\n' for n in names)+'  <property>own/up</property>\n  <interpolation>\n'+''.join(f'   <entry><ind>{a:.4f}</ind><dep>{b:.3f}</dep></entry>\n' for a,b in ent)+'  </interpolation>\n'
def rot(names,cen,axis,ent): O.append(head('rotate',names,ent)+'  <center><x-m>%g</x-m><y-m>%g</y-m><z-m>%g</z-m></center>\n  <axis><x>%g</x><y>%g</y><z>%g</z></axis>\n </animation>\n'%(*cen,*axis))
def up_(names,m): O.append(head('translate',names,[(0,m),(.12,0),(1,0)])+'  <axis><x>0</x><y>0</y><z>1</z></axis>\n </animation>\n')
smooth=lambda u,a,b:(lambda t:t*t*(3-2*t))(max(0,min(1,(u-a)/(b-a))))
UP=82.9; us=np.linspace(0,1,21); P=np.array([2.88,-.6]); A=np.array([1.88,-.61]); B=np.array([2.35,-1.12]); C=np.array([2.89,-1.63]); la,lb=np.linalg.norm(B-A),np.linalg.norm(C-B)
leg=lambda u:-UP*smooth(u,.08,.94)
up,lo=[],[]
for u in us: # side strut: two bars between the wing and the leg, knee on the outboard side
    c=P+rx(leg(u))@(C-P); d=c-A; D=min(np.linalg.norm(d),la+lb-1e-6); a=(la*la-lb*lb+D*D)/(2*D); h=math.sqrt(max(0,la*la-a*a)); e=d/np.linalg.norm(d); n=np.array([-e[1],e[0]]); n=n if n[0]>0 else -n; b=A+e*a+n*h
    ang=lambda v,w: math.degrees(math.atan2(w[1],w[0])-math.atan2(v[1],v[0])); wr=lambda t:(t+180)%360-180
    up.append((u,wr(ang(B-A,b-A)))); lo.append((u,wr(ang(B-C,b-c))-leg(u)))
q0,q1=up[0][1],lo[0][1]; up=[(u,v-q0*(1-u)) for u,v in up]; lo=[(u,(v-q1*(1-u)+180)%360-180) for u,v in lo]
S=dict(r=dict(leg=['mgrhouterstrut','rhdragstrut','rhsidestrutl'],lu='mgrhlinkupper',low=['mgrhlinklower','mgrhlowerstrut','mgrhaxle'],sl='rhsidestrutl',su='rhsidestrutu',md='rhgdmid',gd='geardoorrh',out=['rhgdouter']),
       l=dict(leg=['mgouterstrut','lhdragstrut','sidestrutl'],lu='mglhlinkupper',low=['mglhlinklower','mglhlowerstrut','mglhaxle'],sl='sidestrutl',su='sidestrutu',md='lhgdmid',gd='geardoor',out=['lhmgdouter','lhmgdouter.001']))
def side(k):
    s=1 if k=='r' else -1; d=S[k]; wh=['Bearing','Tires']
    rot(d['leg']+[d['lu'],d['md'],d['gd']]+d['low']+wh,(0,s*2.88,-.6),(1,0,0),[(u,s*leg(u)) for u in us])
    up_(d['low']+wh,COMP); up_([d['lu']],COMP*.5); up_([d['md']],COMP*.45); up_([d['gd']],COMP*.62)
    rot([d['sl']],(0,s*2.89,-1.63),(1,0,0),[(u,s*v) for u,v in lo]); rot([d['su']],(0,s*1.88,-.61),(1,0,0),[(u,s*v) for u,v in up])
    rot([d['gd']],(0,s*2.99,-1.66),(1,0,0),[(0,s*42),(.1,s*42),(.55,0),(1,0)])
    rot(d['out'],(0,s*3.0,-.67),(1,0,0),[(0,s*110),(.55,s*110),(.94,0),(1,0)])
def nose():
    low=['nlinklower','nlowerstrut','Bearing','Tires','noseaxle']
    rot(['nouterstrut','rhsteercyl','lhsteercyl','collar','nlinkupper']+low,(-15.5,0,-1.22),(0,1,0),[(u,120*smooth(u,.05,.8)) for u in us])
    up_(low,NC); up_(['nlinkupper'],NC*.5)
    rot(['rhngdoor'],(-16.55,.48,-1.09),(1,0,-.1),[(0,90),(.72,90),(.98,0),(1,0)])
    rot(['lhngdoor'],(-16.55,-.53,-1.09),(1,0,-.09),[(0,-90),(.72,-90),(.98,0),(1,0)])
H='<?xml version="1.0"?>\n<!-- own file: 737 landing gear, with the pivots of the FlightGear 737-800 (NoseGear.xml, RWing.xml, LWing.xml); written by dev/b738_gearxml.py -->\n<PropertyList>\n'
d=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/xml/'
for n,f in (('r',lambda:side('r')),('l',lambda:side('l')),('n',nose)): O.clear(); f(); open(d+f'{NAME}_{n}.xml','w').write(H+''.join(O)+'</PropertyList>\n')
