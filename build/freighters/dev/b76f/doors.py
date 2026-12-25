# freighter: copy of dev/b763/doors.py with the crew door L1, the main cargo door M1 and the lower doors C1, C2, C3 (places come from cfg/b76f.json)
# doors of the 767: a little inwards, then up into the ceiling. The turn is about the middle line of the round cabin, so the door stays just inside the skin.
DUMMY=[]; NOSE=-26.91; GND=.05
import json; CU_=json.load(open(W4+'/cfg/b76f.json'))['cuts']; q_=lambda d:(CU_[d]['side'],*CU_[d]['z'],*CU_[d]['y']); PD={'L1':q_('L1')}
def skin(x,s,zc,a): h=T_fus.ray_cast((x,0,zc),(0,s*math.cos(a),math.sin(a)),6); return math.hypot(h[0][1],h[0][2]-zc)
T_fus=tree({FUS})
for d,(s,x0,x1,z0,z1) in PD.items():
    best=None; X_=[x0+NOSE+.03+(x1-x0-.06)*i/3 for i in range(4)]; Z=[z0-GND+(z1-z0)*i/8 for i in range(9)]
    P=[(x,abs(T_fus.ray_cast((x,s*6,z),(0,-s,0),9)[0][1]),z) for x in X_ for z in Z]
    for zc in np.arange(4.2,5.05,.05):
        need=0; a0=min(math.atan2(z-zc,y) for x,y,z in P); a1=max(math.atan2(z-zc,y) for x,y,z in P); full=a1-a0+math.radians(4)
        for t in np.linspace(0,full,14):
            for x,y,z in P: a=math.atan2(z-zc,y)+t; need=max(need,math.hypot(y,z-zc)-skin(x,s,zc,a))
        if best is None or need+.02*abs(zc-4.6)<best[0]+.02*abs(best[1]-4.6): best=(need,zc,math.degrees(full),math.degrees(a1)+math.degrees(full))
    need,zc,full,top=best; inn=need+.05; print(d,'axis height %.2f'%zc,'inwards %.3f'%inn,'turn %.1f'%full,'top edge ends at %.0f degrees'%top)
    rot(['cut'+d],'door-'+d,[(0,0),(.16,0),(.3,full*.08),(.9,full*.94),(1,full)],(s,0,0),(0,0,zc))
    X.append(f'<animation><type>translate</type><object-name>cut{d}</object-name><property>door-{d}</property><interpolation><entry><ind>0</ind><dep>0</dep></entry><entry><ind>.2</ind><dep>{inn:.3f}</dep></entry><entry><ind>1</ind><dep>{inn:.3f}</dep></entry></interpolation><axis><x>0</x><y>{-s}</y><z>0</z></axis></animation>')
    xm,zm=(x0+x1)/2+NOSE,(z0+z1)/2-GND; y=s*(abs(T_fus.ray_cast((xm,s*6,zm),(0,-s,0),9)[0][1])-.05); put('cut'+d,[(xm,y,zm),(xm+.01,y,zm),(xm,y,zm+.01)],None,2); DUMMY.append('cut'+d)
# a dark seal behind the joint of every door: closed doors show a quiet line there and never daylight
CD={d:(*q_(d),CU_[d]['r']) for d in ('C1','C2','C3','M1')}
def outline_(x0,x1,z0,z1,r,g,n=3): # rounded rectangle, grown by g; along the long sides points every .25 m
    r=max(.01,r+g); x0-=g; x1+=g; z0-=g; z1+=g; P=[]
    for cx,cz,a in ((x1-r,z1-r,0),(x0+r,z1-r,90),(x0+r,z0+r,180),(x1-r,z0+r,270)): P+=[(cx+r*math.cos(math.radians(a+90*i/n)),cz+r*math.sin(math.radians(a+90*i/n))) for i in range(n+1)]
    Q=[]
    for i in range(len(P)):
        a,b=A(P[i]),A(P[(i+1)%len(P)]); k=(1 if i%(n+1)!=n else 12 if (i//(n+1))%2 else 2); Q+=[a+(b-a)*j/k for j in range(k)]
    return Q
for s,x0,x1,z0,z1,r in [(*v,.11) for v in PD.values()]+list(CD.values()):
    a=outline_(x0+NOSE,x1+NOSE,z0-GND,z1-GND,r,.035); b=outline_(x0+NOSE,x1+NOSE,z0-GND,z1-GND,r,-.012); sk=lambda q:(q[0],s*(abs(T_fus.ray_cast((q[0],s*6,q[1]),(0,-s,0),9)[0][1])-.035),q[1])
    for i in range(len(a)):
        j=(i+1)%len(a); f=[sk(a[i]),sk(a[j]),sk(b[j]),sk(b[i])]; face('Seals',f,(f[0][0],s*20,f[0][2]),3)
DUMMY.append('Seals')
# bulk door: a little inwards, then up under the roof of the hold
s,x0,x1,z0,z1,_=CD['C3']; xm=(x0+x1)/2+NOSE; yt=min(abs(T_fus.ray_cast((x+NOSE,s*6,z1-GND),(0,-s,0),9)[0][1]) for x in (x0,x1))
rot(['cutC3'],'door-C3',[(0,0),(.15,0),(1,80)],(-s,0,0),(0,s*(yt-.02),z1-GND-.03))
X.append(f'<animation><type>translate</type><object-name>cutC3</object-name><property>door-C3</property><interpolation><entry><ind>0</ind><dep>0</dep></entry><entry><ind>.2</ind><dep>.16</dep></entry><entry><ind>1</ind><dep>.16</dep></entry></interpolation><axis><x>0</x><y>{-s}</y><z>0</z></axis></animation>')
zm=(z0+z1)/2-GND; y=s*(abs(T_fus.ray_cast((xm,s*6,zm),(0,-s,0),9)[0][1])-.05); put('cutC3',[(xm,y,zm),(xm+.01,y,zm),(xm,y,zm+.01)],None,2); DUMMY.append('cutC3')
