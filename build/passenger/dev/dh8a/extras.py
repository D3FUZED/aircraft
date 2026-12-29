# extras.py: part of prep.py. What only the two patrol aircraft carry, and the small parts of the airframe, as plain bodies of their own.
# Places are measured on photos of C-GCFK and C-FCGE: S = metres behind the nose, H = metres above the ground, z = metres to the left of the middle line. What a photo does not show is named as a guess in REPORT.md
from mathutils.bvhtree import BVHTree
def tree(ns):
    V_,F_=[],[]
    for n in ns: o=OUT[n]; b=len(V_); V_+=o.V; F_+=[[b+q[0] for q in r] for a,m,r in o.F]
    return BVHTree.FromPolygons(V_,F_)
AX=lambda S:S-7.675; AY=lambda H_:H_+GROUND
SK=tree([n for n in OUT if n in('fuselageskin','fairing','panes','doorL1','doorC1')]); FN_=tree(['fin']); WG=tree([n for n in OUT if n in('wings','wingsboot','wingtip') or n[:4] in('flap','aile')])
def hit(o,d,t=None): # where a ray meets the skin, and the direction in which the skin faces there
    h=(t or SK).ray_cast(Vector(o),Vector(d).normalized(),30); assert h[0] is not None,('no skin',o,d); p,n=np.array(h[0]),np.array(h[1]); return p,(n if n@np.array(d,float)<0 else -n)
side=lambda S,H_,s,t=None: hit((AX(S),AY(H_),s*20 if t is WG else s*5),(0,0,-s),t)
belly=lambda S,z=0: hit((AX(S),-4,z),(0,1,0))[0][1]
roof=lambda S,z=0: hit((AX(S),4,z),(0,-1,0))[0][1]
def loft(g,m,R,close=True,out=1): # skin over rings with as many corners each; m: one material, or one for each strip
    N=len(R[0])
    for i,(r0,r1) in enumerate(zip(R,R[1:])):
        c=(sum(r0)+sum(r1))/(2*N)
        for k in range(N if close else N-1): q=[r0[k],r0[(k+1)%N],r1[(k+1)%N],r1[k]]; g.quad(q,m if isinstance(m,str) else m[i],(sum(q)/4-c)*out)
def frame(n): n=np.array(n,float); n/=np.linalg.norm(n); e=np.cross(n,[0,1.,0]) if abs(n[1])<.9 else np.cross(n,[1.,0,0]); e/=np.linalg.norm(e); return n,e,np.cross(n,e)
def ring(p,n,r,N,h=0): n,e,f=frame(n); return [p+n*h+(e*math.cos(t)+f*math.sin(t))*r for t in np.linspace(0,2*math.pi,N,endpoint=False)]
def flat(g,m,q,n,pic=None): # a flat round of corners, seen from n; with a place of the small picture on it, it is an object of its own
    if pic: g=ob(g.n+'pic',TEXS)
    for k in range(1,len(q)-1):
        i=(0,k,k+1); t=[q[j] for j in i]; i=i if np.cross(t[1]-t[0],t[2]-t[0])@np.array(n,float)>0 else i[::-1]; g.add([q[j] for j in i],None if pic is None else [small(pic,.5+.5*math.cos(2*math.pi*j/len(q)),.5+.5*math.sin(2*math.pi*j/len(q))) for j in i],m)
def knob(g,p,n,rings,m,N=12): # a round body that stands on the skin: rings (radius, height); the last one is closed
    R=[ring(p,n,max(r,1e-4),N,h) for r,h in rings]
    for i,(a,b) in enumerate(zip(R,R[1:])):
        for k in range(N): q=[a[k],a[(k+1)%N],b[(k+1)%N],b[k]]; w=sum(q)/4-p; u=frame(n)[0]; w=w-u*(w@u); w/=max(1e-9,np.linalg.norm(w)); g.quad(q,m if isinstance(m,str) else m[i],w*(rings[i+1][1]-rings[i][1])+u*(rings[i][0]-rings[i+1][0]))
    if rings[-1][0]>1e-3: flat(g,m if isinstance(m,str) else m[-1],R[-1],n)
def spot(g,p,n,r,m,N=8,h=.004,pic=None): flat(g,m,ring(np.array(p,float),n,r,N,h),n,pic)
def fin_(g,foot,tip,m='white',t=.013): # a flat blade between a foot and a tip, each (front, back) as points; t: half its thickness; outward is any side
    f0,f1=(np.array(q,float) for q in foot); t0,t1=(np.array(q,float) for q in tip); w=np.cross(f1-f0,(t0+t1-f0-f1)/2); w/=np.linalg.norm(w); mid=lambda a,b,k:a+(b-a)*k
    B=[f0,mid(f0,f1,.35)+w*t,f1,mid(f0,f1,.35)-w*t]; T_=[t0,mid(t0,t1,.35)+w*t*.7,t1,mid(t0,t1,.35)-w*t*.7]; c=(sum(B)+sum(T_))/8
    for i in range(4): q=[B[i],B[(i+1)%4],T_[(i+1)%4],T_[i]]; g.quad(q,m,sum(q)/4-c)
    g.quad(T_,m,sum(T_)/4-sum(B)/4)
def box(g,c,a,b,h,m): # a block: middle, two half sides and the way up, each as a vector
    c,a,b,h=(np.array(q,float) for q in(c,a,b,h)); lo=[c-a-b,c+a-b,c+a+b,c-a+b]; hi=[q+h for q in lo]
    for i in range(4): q=[lo[i],lo[(i+1)%4],hi[(i+1)%4],hi[i]]; g.quad(q,m,sum(q)/4-c-h/2)
    g.quad(hi,m,h)
# ---- the search radar: a dome that begins behind the nose wheel's bay, widest at S 9.2, and a black slope behind it down to the belly
def at_(S,**k): return float(np.interp(S,k['s'],k['v'])) # its outline from the side, its width where it meets the belly and how square its section is, laid over eight photos
PX_=[8.18,8.245,8.262,8.29,8.34,8.43,8.60,8.85,9.2,9.6,9.95,10.25,10.45,10.55]
keel=lambda S:min(belly(S)-GROUND-.006,at_(S,s=[8.18,8.245,8.262,8.29,8.34,8.43,8.60,8.85,9.2,9.5,9.8,10.1,10.3,10.45,10.55],v=[.645,.632,.565,.495,.430,.355,.278,.224,.20,.204,.225,.275,.335,.40,.43]))
wide_=lambda S:at_(S,s=[8.18,8.245,8.35,8.5,8.7,8.95,9.2,9.5,9.8,10.1,10.35,10.55],v=[.09,.23,.375,.50,.615,.70,.745,.76,.73,.65,.54,.445]); sq_=lambda S:at_(S,s=[8.25,8.4,8.8,10.2,10.5],v=[2.4,2.7,3.1,3.1,2.7])
def bowl(S,w,low,p,N=16): # half a ring under the belly, from skin to skin
    e=belly(S,w)+.02; return [np.array([AX(S),e-(e-AY(low))*abs(math.sin(t))**(2/p),w*np.sign(math.cos(t))*abs(math.cos(t))**(2/p)]) for t in np.linspace(0,math.pi,N+1)]
g=ob('radome'); R=[bowl(S,wide_(S),keel(S),sq_(S)) for S in PX_]; loft(g,'radome',R,False)
R=[bowl(10.545,.435,.418,2.6),bowl(10.575,.43,.420,2.8)]; loft(g,'seal',R,False)
R=[bowl(10.57,.415,.432,3.2),bowl(11.17,.41,.432,4),bowl(11.45,.39,.545,4),bowl(11.67,.37,.655,4)]; loft(g,'radome',R,False)
for S in np.linspace(10.62,11.02,6): fin_(ob('teeth'),([AX(S-.03),AY(.436),0],[AX(S+.03),AY(.436),0]),([AX(S+.0),AY(.392),0],[AX(S+.025),AY(.392),0]),'dark',.009)
# ---- the side-looking radar: a tube on each flank, level, on two white feet; in the middle its cable goes in, with a black plug below
for s in(1,-1):
    g=ob('slar'); TZ=1.235; at=lambda S:np.array([AX(S),AY(1.17+.03*(S-9.27)/3.06),s*TZ]); E=[(0,.002),(.010,.036),(.035,.064),(.08,.080)]; st=[(9.27+d,r) for d,r in E]+[(12.33-d,r) for d,r in E[::-1]]
    loft(g,'white',[[at(S)+np.array([0,r*math.sin(t),r*math.cos(t)]) for t in np.linspace(0,2*math.pi,10,endpoint=False)] for S,r in st])
    for S,m,l,t in((9.98,'white',.075,.022),(11.53,'white',.075,.022),(10.82,'dark',.05,.028)):
        c=at(S); d=np.array([0,float(SH.body.at(AX(S))[0])-c[1],-s*TZ]); d/=np.linalg.norm(d); p=hit(c-d*1.5,d)[0]; u=np.cross([1.,0,0],d); q=[c+u*.03,p+d*.03+u*.03]
        L=[[z_+np.array([dx,0,0])+u*dy for dx,dy in((-l,0),(0,t),(l,0),(0,-t))] for z_ in q]
        for i in range(4): k_=[L[0][i],L[0][(i+1)%4],L[1][(i+1)%4],L[1][i]]; ob('slarfeet').quad(k_,m,sum(k_)/4-(q[0]+q[1])/2)
    for S,l,m in((9.98,.060,'white'),(11.53,.060,'white'),(10.82,.024,'dark')): # what shows of the feet above the tube
        c=at(S)+np.array([0,.055,-.030*s]); p=side(S,1.305 if m=='white' else 1.27,s)[0]; h=p-c; u=np.cross([1.,0,0],h/np.linalg.norm(h)); box(ob('slarfeet'),c,(l,0,0),u*.020,h*1.15,m)
    knob(ob('slarfeet'),at(10.72)+np.array([0,-.075,0]),(0,-1,-.3*s),[(.03,-.01),(.03,.045)],'dark',6)
# ---- the camera ahead of the nose gear's doors: a white plate, a black collar, and below it a grey drum with a round bottom that turns (a part of its own, see the movements in prep.py). In the air its glasses look ahead and to the left: two side by side and a large one below;
# on the ground they are turned to the rear, and one sees a smooth ball in a fork with a dark slit above it
CAM_=3.312; TX=AX(CAM_); yb=belly(CAM_); g=ob('turret'); C_=np.array([TX,yb,0]); down=(0,-1,0)
T_=np.linspace(0,2*math.pi,14,endpoint=False); PR=[[C_+np.array([r*math.cos(t),0,r*math.sin(t)]) for t in T_] for r in(.250,.250,.165)]
for q in PR[0]: q[1]=belly(q[0]+7.675,q[2])+.03
for q in PR[1]: q[1]=min(belly(q[0]+7.675,q[2])-.006,yb+.004)
for q in PR[2]: q[1]=min(belly(q[0]+7.675,q[2])-.010,yb-.004)
loft(g,'white',PR); knob(g,C_,down,[(.160,-.02),(.160,.100)],'dark',14)
def turned(rings,N): # the drum and its bottom, with soft edges
    for i,(a,b) in enumerate(zip(rings,rings[1:])):
        A,B=ring(C_,down,a[0],N,a[1]),ring(C_,down,max(b[0],1e-4),N,b[1])
        for k in range(N): q=[A[k],A[(k+1)%N],B[(k+1)%N],B[k]]; w=sum(q)/4-C_; w[1]=0; w/=max(1e-9,np.linalg.norm(w)); ob('geardoorcam').quad(q,'cam2',w*(b[1]-a[1])-np.array([0,a[0]-b[0],0]))
turned([(.150,.096),(.182,.098),(.188,.110),(.188,.285),(.177,.346),(.150,.400),(.108,.444),(.056,.471),(0,.480)],18)
look=lambda deg,h,r:(C_+np.array([-r*math.cos(math.radians(deg)),-h,r*math.sin(math.radians(deg))]),(-math.cos(math.radians(deg)),0,math.sin(math.radians(deg))))
for deg,h,r,k in((30,.195,.052,.012),(64,.195,.056,.012),(47,.345,.092,.004)):
    p,n=look(deg,h,.180 if h<.3 else .167); n=np.array(n)-np.array([0,.30 if h>.3 else 0,0]); u=n/np.linalg.norm(n); a,b_=ring(p,u,r+.010,10,-.02),ring(p,u,r+.010,10,k+.012); loft(ob('geardoorcam'),'cam2',[a,b_]); flat(ob('geardoorcam'),'small',b_,u,'eye')
def onball(deg,h,o=.0055): # a point on the drum or on its round bottom
    r=float(np.interp(h,[.110,.285,.346,.400,.444,.471],[.188,.188,.177,.150,.108,.056]))+o; a=math.radians(deg); return C_+np.array([-r*math.cos(a),-h,r*math.sin(a)])
SL=[(d,.150+.022*(1-((d-227)/33)**2)) for d in np.linspace(194,260,9)] # the slit above the ball, on the side that looks ahead when the aircraft stands
for (d0,h0),(d1,h1) in zip(SL,SL[1:]): e0,e1=[.017*max(.12,1-((d-227)/33)**2) for d in(d0,d1)]; q=[onball(d0,h0-e0),onball(d1,h1-e1),onball(d1,h1+e1),onball(d0,h0+e0)]; ob('geardoorcam').quad(q,'dark',sum(q)/4-C_)
J_=[(184,.112),(183,.170),(180,.225),(181,.285),(190,.335),(206,.372),(227,.388),(248,.372),(264,.335),(273,.285),(274,.225),(271,.170),(270,.112)] # the joint between the fork and the ball
for (d0,h0),(d1,h1) in zip(J_,J_[1:]):
    a,b_=onball(d0,h0),onball(d1,h1); m_=(a+b_)/2-C_; m_[1]=min(0,m_[1]+.28); w=np.cross(b_-a,m_); w*=.0035/np.linalg.norm(w); q=[a-w,b_-w,b_+w,a+w]; ob('geardoorcam').quad(q,'dark',m_)
for z_,h in((-.05,.035),(.0,.055),(.05,.035)): tube(ob('cables'),[(AX(3.45),yb-h-.02,z_),(AX(3.62),yb-h-.012,z_*.8),(AX(3.80),yb-h+.012,z_*.9),(AX(3.83),yb-.005,z_)],.017,'dark',4,False)
for S,z_ in((3.60,.0),(3.70,-.04),(3.785,.02)): box(ob('cables'),(AX(S),yb+.01,z_),(.028,0,0),(0,0,.026),(0,-.095,0),'dark')
# ---- the white pod behind it: half an egg on a plate; on each side three glasses in a row and one lower in front
def pod(g,m,x0,x1,hw,rings,N=16,p=2.3): # rings: (metres below the belly, part of its full size, metres that the ring lies further back)
    xm,a_=(x0+x1)/2,(x1-x0)/2; y0=belly(xm+7.675); T_=np.linspace(0,2*math.pi,N,endpoint=False); f=lambda t:(np.sign(math.cos(t))*abs(math.cos(t))**(2/p),np.sign(math.sin(t))*abs(math.sin(t))**(2/p))
    R=[[np.array([xm+dx+a_*s_*f(t)[0],y0-h,hw*s_*f(t)[1]]) for t in T_] for h,s_,dx in rings]
    for (r0,r1),(h0,s0,_),(h1,s1,_) in zip(zip(R,R[1:]),rings,rings[1:]):
        for k in range(N): q=[r0[k],r0[(k+1)%N],r1[(k+1)%N],r1[k]]; c=sum(q)/4; o=np.array([(c[0]-xm)/a_**2,0,c[2]/hw**2]); o/=max(1e-9,np.linalg.norm(o)); g.quad(q,m,o*max(h1-h0,1e-3)-np.array([0,(s0-s1)*a_,0]))
g=ob('vidar'); pod(g,'white',AX(3.94),AX(4.56),.215,[(-.05,1,0),(.012,1,0),(.013,.94,0),(.09,.90,-.004),(.150,.80,-.008),(.188,.62,-.012),(.206,.36,-.014),(.212,.02,-.015)],18,2.2); PD=tree(['vidar'])
for s in(1,-1):
    for S,H_,r in((4.115,.555,.030),(4.19,.555,.030),(4.265,.555,.030),(4.115,.470,.030)): p,n=side(S,H_,s,PD); spot(ob('vidareyes'),p,n,r+.008,'small',10,.005,'eye')
# ---- the row under the belly, from front to back
b=belly; g=ob('belly'); P3=lambda S,H_,z_=0:np.array([AX(S),AY(H_),z_]); on=lambda S,z_=0,d=.02:np.array([AX(S),b(S,z_)+d,z_])
# a swept blade left of the middle; small hooks on both sides of it, four more further back
for S,z_ in((4.79,.38),(5.44,.40),(4.74,-.42),(5.79,-.41),(6.87,.45),(6.87,-.45),(7.945,.45),(7.945,-.45)): e=np.array([.045,-.058,.030*np.sign(z_)]); fin_(g,(on(S-.045,z_),on(S+.045,z_)),(on(S-.005,z_,0)+e,on(S+.035,z_,0)+e*[1,.85,1]),'white',.010)
fin_(g,(on(4.98,.31),on(5.205,.31)),(P3(5.21,.36,.385),P3(5.36,.36,.385)),'white',.018)
knob(g,on(6.02,0,0),down,[(.105,-.03),(.105,.025),(.085,.028),(.085,.155),(.06,.178)],['dark','dark','white','white'],12)
knob(g,on(7.16,0,0),down,[(.145,-.03),(.140,.026),(.115,.036)],'white',12)
tube(g,[on(7.67,.19),P3(7.78,.47,.215),P3(7.88,.31,.24)],[.011,.008,.005],'white',4,False)
# ---- under the tail: a half teardrop, blunt in front and cut off behind
def drop(S,w,low,N=10): e=b(S,w)+.03; return [np.array([AX(S),e-(e-AY(low))*abs(math.sin(t))**(2/2.3),w*np.sign(math.cos(t))*abs(math.cos(t))**(2/2.3)]) for t in np.linspace(0,math.pi,N+1)]
g=ob('scanner'); hb=lambda S:b(S)-GROUND; R=[drop(S,w,h) for S,w,h in((18.455,.07,hb(18.455)-.012),(18.47,.115,hb(18.47)-.070),(18.515,.140,hb(18.515)-.128),(18.59,.152,1.698),(18.70,.155,1.680),(18.82,.152,1.697),(18.92,.142,1.750),(18.99,.128,1.830),(19.02,.115,hb(19.02)-.035))]; loft(g,'white',R,False); c=sum(R[-1])/len(R[-1])
for k in range(len(R[-1])-1): t=[c,R[-1][k],R[-1][k+1]]; g.add(t if np.cross(t[1]-t[0],t[2]-t[0])[0]>0 else t[::-1],None,'white')
t=[c,R[-1][-1],R[-1][0]]; g.add(t if np.cross(t[1]-t[0],t[2]-t[0])[0]>0 else t[::-1],None,'white')
g=ob('tailbits'); 
# two T-shaped blades, one in front on the left and one behind on the right, and across from each a thin rod that points backward and down
sk=lambda S,z_,d=.03:np.array([AX(S),b(S,z_)+d,z_])
for s,(r0_,r1_,zr),(t0_,t1_,H_,zt) in((1,(15.82,16.07,.57),(15.86,16.06,1.285,.695)),(-1,(18.05,18.29,.50),(18.14,18.35,1.780,.635))):
    fin_(g,(sk(r0_,s*zr),sk(r1_,s*zr)),([AX(t0_),AY(H_),s*zt],[AX(t1_),AY(H_),s*zt]),'white',.014); box(g,(AX((t0_+t1_)/2+.005),AY(H_-.020),s*(zt+.006)),(.165,0,0),(0,-.014*s,.044),(0,.020,.008*s),'white')
for s,S,zr,tip_ in((-1,15.82,.60,(15.95,1.30,.70)),(1,18.02,.53,(18.16,1.805,.62))): p=sk(S,s*zr,0); t=np.array([AX(tip_[0]),AY(tip_[1]),s*tip_[2]]); tube(g,[p-(t-p)*.1,p+(t-p)*.12,t],[.018,.010,.008],'white',5)
R=[] # a smooth oval dome right of the middle
for t in(0,.05,.18,.40,.66,.88,.975,1): S=15.96+.39*t; e=max(0,1-(2*t-1)**2)**.5; w,h=.13*e+.006,.135*e**.8; R.append([np.array([AX(S),b(S,-.22+w*math.cos(a))+.012-(h+.012)*math.sin(a)**.8,-.22+w*math.cos(a)]) for a in np.linspace(0,math.pi,7)])
loft(ob('domes'),'white',R,False)
# ---- on the left flank of the rear body: two half bullets on round riveted plates, each round in front and cut off upright behind, with a dark end
dm=ob('domes')
def bullet(S1,H_,r,l,s=1): # S1: where it is cut off
    p,n=side(S1-l*.5,H_,s); x_=np.array([1.,0,0]); x_-=n*(x_@n); x_/=np.linalg.norm(x_); u=np.cross(x_,n); knob(dm,p,n,[(.185,-.03),(.180,.010)],'white',14); R=[]
    for a in(0,.10,.32,.62,1,l/r): d=a*r; k=r*math.sqrt(max(0,1-(1-min(1,a))**2)); R.append([p+x_*(d-l*.5)+n*(max(k,.002)*math.sin(t)*1.0-.012*(t in(0,math.pi)))+u*(max(k,.002)*math.cos(t)) for t in np.linspace(0,math.pi,9)])
    loft(dm,'white',R,False)
    for ring_,m,o in((R[-1],'white',.0),):
        c=sum(ring_[1:-1])/7-n*r*.25; I=[c+(q-c)*.84-x_*.004 for q in ring_]
        for k in range(8): dm.quad([ring_[k],ring_[k+1],I[k+1],I[k]],'white',x_); t=[c-x_*.004,I[k],I[k+1]]; dm.quad([t[0],t[1],t[2],t[2]],'pit',x_)
        dm.quad([ring_[0],ring_[-1],I[-1],I[0]],'white',x_); dm.quad([c-x_*.004,I[-1],I[0],I[0]],'pit',x_)
bullet(17.62,2.65,.125,.25); bullet(17.50,1.87,.125,.25)
p,n=side(16.94,2.62,1); n_,e_,f_=frame(n); flat(dm,'small',[p+n*.007+e_*.115*math.cos(t)+f_*.060*math.sin(t) for t in np.linspace(0,2*math.pi,14,endpoint=False)],n,'oval')
p,n=side(16.30,2.13,1); x_=np.array([1.,0,0]); u=np.cross(x_,n); q_=lambda t,k=1.,h=.006:p+n*h+(x_*math.cos(t)+u*math.sin(t))*.085*k # a round opening: its front half is dark and lies under a flat hood, its rear half is half a white ball
flat(dm,'white',[q_(t,1.12,.004) for t in np.linspace(0,2*math.pi,14,endpoint=False)],n); flat(dm,'pit',[q_(t,1,.007) for t in np.linspace(math.pi/2,1.5*math.pi,9)],n)
R=[[q_(t,k,h) for t in np.linspace(-math.pi/2,math.pi/2,8)] for k,h in((1,.004),(.90,.026),(.62,.044),(.02,.050))]; loft(dm,'white',R,False)
c=p+n*.004; [dm.quad([R[i][k],R[i+1][k],c,c],'pit',-x_) for i in range(3) for k in(0,-1)]
u=u if u[1]>0 else -u; hd=[p+x_*a+u*(.088-.35*(a+.03)**2)+n*b for a in(-.080,-.03,.020) for b in(-.01,.050)]; [box(dm,(hd[2*i]+hd[2*i+3])/2-u*.004,(hd[2*i+2]-hd[2*i])/2,(hd[2*i+1]-hd[2*i])/2,u*.008,'white') for i in(0,1)]
# ---- on the roof: a flat hump with a bolted rim over the wing's front edge, a swept blade, three low discs, a whip before the fin
HU=[(5.69,.09,.0),(5.72,.165,.030),(5.82,.190,.075),(5.95,.195,.085),(6.55,.195,.085),(6.68,.190,.075),(6.78,.165,.030),(6.81,.09,.0)]
def hump(S,w,h,N=8): y=roof(S); return [np.array([AX(S),(y+h if abs(z_)<w*.99 and h else roof(S,z_)-.01),z_]) for z_ in(w,)]+[np.array([AX(S),max(roof(S,z_)+.004,y+h*f),z_]) for z_,f in((w*.93,.45),(w*.80,.93),(0,1.0),(-w*.80,.93),(-w*.93,.45))]+[np.array([AX(S),roof(S,w)-.01,-w])]
g=ob('satcom'); R=[]
for S,w,h in HU: r_=hump(S,w,h); r_[0][1]=roof(S,w)-.015; r_[-1][1]=roof(S,w)-.015; R.append(r_)
loft(g,'white',R,False,1); w0=lambda S,z_:np.array([AX(S),roof(S,z_)+.006,z_])
RM=[(5.63,.0),(5.64,.14),(5.70,.215),(5.95,.235),(6.55,.235),(6.80,.215),(6.86,.14),(6.87,0)]; RI=[(5.72,0),(5.73,.10),(5.78,.15),(5.95,.185),(6.55,.185),(6.72,.15),(6.77,.10),(6.78,0)]
for s in(1,-1):
    for (a,b_),(c,d) in zip(zip(RM,RI),zip(RM[1:],RI[1:])): q=[w0(a[0],s*a[1]),w0(c[0],s*c[1]),w0(d[0],s*d[1]),w0(b_[0],s*b_[1])]; ob('satcomrim').quad(q,'white',(0,1,0))
g=ob('roofbits'); up_y=lambda S,d=-.02:np.array([AX(S),roof(S)+d,0]); fin_(g,(up_y(5.10),up_y(5.37)),(up_y(5.40,.28),up_y(5.56,.28)),'white',.016)
for S,r,h in((3.75,.062,.026),(4.46,.125,.032),(4.81,.060,.022)): knob(g,up_y(S,0),(0,1,0),[(r,-.02),(r*.85,h)],'white',10)
p=hit((AX(16.37),4,0),(0,-1,0),FN_)[0]; tube(g,[p-[0,.02,0],p+[.05,.16,0],p+[.12,.30,0]],[.010,.007,.004],'dark',4,False)
knob(ob('roofbits'),np.array([AX(12.07),RIDGE(AX(12.07)),0]),(0,1,0),[(.055,-.03),(.050,.03),(.02,.055)],'white',8) # a small white knob on the ridge ahead of the fin
# ---- on the nose: the short black probe low on the left and the bent ones behind the cockpit
for s in(1,-1):
    p,n=side(*((1.55,1.02) if s>0 else (1.53,.70)),s); tube(ob('probes'),[p-n*.02,p+n*.030,p+n*.036+np.array([.022,-.048,0])],[.013,.012,.010],'dark',5)
    p,n=side(3.43,1.24,s); g=ob('probes'); u=np.cross(n,[1.,0,0]); u/=np.linalg.norm(u); a=p+n*.140; box(g,p-n*.005,(.050,0,0),u*.030,n*.013,'white') # a flat white arm straight out, and at its end a thin tube that points ahead
    L_=[[c+np.array([dx,0,0])+u*dy for dx,dy in((-w,0),(-w*.4,t),(w*.7,t*.7),(w,0),(w*.7,-t*.7),(-w*.4,-t))] for c,w,t in((p,.034,.012),(a,.024,.010))]; loft(g,'white',L_); flat(g,'white',L_[1],n)
    tube(g,[a+np.array([.030,0,0])-n*.008,a+np.array([-.030,0,0])-n*.008,a+np.array([-.120,0,0])-n*.008],[.0105,.0100,.0065],'bright',6)
    for S,H_ in((1.80,1.81),(4.21,2.11),(7.07,1.50)): p,n=side(S,H_,s); spot(ob('fittings'),p,n,.030 if S<2 else .034,'small',10 if S<2 else 8,.005,'port' if S<2 else 'fit')
    # the wipers lie at the foot of the windscreen
    W_=[]
    for S,H_ in((1.58,2.17),(1.75,2.205),(1.95,2.215),(2.17,2.215)): z_=np.interp(S,[1.58,1.75,1.95,2.17],[.17,.24,.40,.62]); h=SK.find_nearest(Vector((AX(S),AY(H_),s*z_))); W_.append(np.array(h[0])+np.array(h[1])*(.016 if np.array(h[1])@np.array([-.5,.7,.3*s])>0 else -.016))
    tube(ob('wipers'),W_,.0095,'dark',4,False); knob(ob('wipers'),W_[0]-np.array([.0,.012,0]),(-.4,.8,.2*s),[(.030,-.02),(.022,.022)],'dark',6)
p,n=side(1.65,.78,-1); spot(ob('fittings'),p,n,.084,'small',14,.005,'rose') # seven small holes low on the right (on C-GCFK; not to be seen on C-FCGE)
# ---- the lamp on top of the nose behind its glass, in a thin frame with screws. The glass lies in the skin; the lamp is in the picture
c0,n0=hit((AX(.83),4,0),(0,-1,0)); n0=frame(sum(hit((AX(.83)+dx,4,dz),(0,-1,0))[1] for dx in(-.1,0,.1) for dz in(-.08,.08)))[0]; bk=np.array([-n0[1],n0[0],0]); bk=bk if bk[0]>0 else -bk
def gl(k,t): # a point of the glass: k from the middle to the frame's edge
    b_,a=(k*.5*float(v) for v in nose_glass(t)); q=c0+bk*a*.41+np.array([0,0,b_*.325]); h=SK.ray_cast(Vector(q+n0*.5),Vector(-n0),2)[0]; return np.array(h)+n0*(.0035 if k>.9 else .005),small('glass',.5+b_,.5+a) # behind is above in the picture
g=ob('fittingspic',TEXS); t_=np.linspace(0,2*math.pi,721); q_=np.array([nose_glass(t) for t in t_]); l_=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(q_,axis=0),axis=1))]); T_=np.interp(np.linspace(0,l_[-1],20,endpoint=False),l_,t_) # corners at even distances
for k0,k1 in((0,.5),(.5,.985)):
    for i in range(20):
        L_=[gl(k0,T_[i]),gl(k1,T_[i]),gl(k1,T_[(i+1)%20]),gl(k0,T_[(i+1)%20])]
        for t in((0,1,2),(0,2,3)):
            q=[L_[k] for k in t]; nn=np.cross(q[1][0]-q[0][0],q[2][0]-q[0][0])
            if np.linalg.norm(nn)>1e-8: q=q if nn@n0>0 else q[::-1]; g.add([a for a,_ in q],[b for _,b in q],'small')
# ---- on both sides of the fin a rod like a handle, bowed outward between two feet (the second line on photos taken in the sun is its shadow)
for s in(1,-1):
    p0,n0=side(19.33,5.66,s,FN_); p1,n1=side(19.81,5.68,s,FN_); g=ob('finrods'); tube(g,[p0+(p1-p0)*t+[0,0,s*h] for t,h in((0,-.01),(.07,.075),(.27,.128),(.73,.128),(.93,.075),(1,-.01))],.014,'white',4)
    for p,n in((p0,n0),(p1,n1)): knob(g,p,n,[(.034,-.01),(.030,.012)],'white',6)
# ---- round the wing: covers of the flaps' tracks, two arms at the aileron, lamps in the leading edge and at the tips
def lowest(x,z_): return WG.ray_cast(Vector((x,-1,z_)),Vector((0,1,0)),9)[0]
for s in(1,-1):
    for z_,x1 in((6.65,3.28),(9.5,2.93)): # part of the length, top and bottom below the wing, half width; round the back runs a dark joint, further forward at the top
        x0=AX(9.15); L=x1-x0; te=3.265-(z_-4.35)*.0587; low_=lambda x:lowest(min(x,te-.13),z_)[1]; R=[]; J=[]
        for t,up_,d,w in((0,0,.015,.012),(.08,-.03,.085,.05),(.22,-.04,.20,.10),(.45,-.05,.32,.139),(.785,-.05,.350,.147),(.793,-.05,.348,.146),(.91,.04,.300,.118),(1,.18,.205,.012)):
            b_=low_(x0+L*t); c,k_=b_-(up_+d)/2,(d-up_)/2; R.append([np.array([x0+L*t-(.11*math.sin(a) if .7<t<.8 else 0),c+k_*math.sin(a),s*(z_+w*math.cos(a))]) for a in np.linspace(0,2*math.pi,8,endpoint=False)]); J.append('step' if t==.785 else 'white')
        loft(ob('trackcovers'),J,R)
    for z_,x0,L,d_,w_ in((10.75,1.94,.57,.125,.050),(11.40,2.06,.38,.095,.036)): # two small ones at the aileron
        R=[]
        for t,up_,d,w in((0,0,.08,.15),(.28,-.02,.75,.85),(.68,-.02,1,1),(1,.35,.62,.10)): b_=lowest(x0+L*t,z_)[1]; c,k_=b_-(max(up_,0)*d_+d*d_)/2+(.02 if up_<0 else 0),(d*d_-max(up_,0)*d_)/2+(.02 if up_<0 else 0); R.append([np.array([x0+L*t,c+k_*math.sin(a),s*(z_+w*w_*math.cos(a))]) for a in np.linspace(0,2*math.pi,6,endpoint=False)])
        loft(ob('arms'),'white',R)
    # dark slots, thin strips on the skin: below, the whole way between the wing and the outer flap and at its outer end; above, from the engine to the first spoiler
    def strip(L_,up,w=.016,g=ob('trackcovers')): # L_: (x, z) of its two ends
        d=-1 if up else 1; e=np.array([L_[-1][0]-L_[0][0],L_[-1][1]-L_[0][1]]); e=np.array([-e[1],e[0]])/np.linalg.norm(e)*w; at_=lambda x,z:next(np.array([x,h[0][1]-.004*d,s*z]) for t in(0,-.01,.01,-.02,.02,-.04,.04) for h in[WG.ray_cast(Vector((x-abs(t),5 if up else -1,s*(z+t))),Vector((0,d,0)),9)] if h[0] is not None)
        A_,B_=np.array(L_[0]),np.array(L_[-1]); N_=int(np.hypot(*(B_-A_))/.12)+2; Q=[A_+(B_-A_)*t for t in np.linspace(0,1,N_)]; h_=[max((at_(q[0]+k*e[0],q[1]+k*e[1])[1] for k in(-1,1)),key=lambda v:-d*v) for q in Q]
        keep={0,N_-1} # it follows the skin within 3 mm with as few corners as that takes
        while True:
            k_=sorted(keep); y_=np.interp(range(N_),k_,[h_[i] for i in k_]); i=int(np.argmax(np.abs(y_-h_)))
            if abs(y_[i]-h_[i])<.003: break
            keep.add(i)
        P_=[[np.array([Q[i][0]+k*e[0],h_[i],s*(Q[i][1]+k*e[1])]) for k in(-1,1)] for i in sorted(keep)]; print('strip',round(L_[0][0],2),'corners',len(keep),end=' ')
        for (a,b_),(c,q) in zip(P_,P_[1:]): g.quad([a,b_,q,c],'pit',(0,-d,0))
    def gap(z0,z1,g=ob('trackcovers')): # the slot ahead of the outer flap, from below: from the rear edge of the wing's lower skin up to the flap, which lies up to 5 cm higher
        low_=lambda x,z:WG.ray_cast(Vector((x,-1,s*z)),Vector((0,1,0)),9)[0][1]; R=[]; zs=np.linspace(z0,z1,60)
        for z in zs:
            X=np.arange(2.05,2.26,.004); H_=[low_(x,z) for x in X]; i=int(np.argmax(np.diff(H_))); R.append((X[i],H_[i]-.004,low_(X[i]+.034,z)-.004)) # where the skin jumps up most
        R=np.array(R); R[:,0]=[min(np.median(R[max(0,i-3):i+4,0]),2.176) for i in range(60)]; R[:,1]=[low_(x-.004,z)-.002 for x,z in zip(R[:,0],zs)]; R[:,2]=[low_(x+.034,z)-.004 for x,z in zip(R[:,0],zs)]
        keep={0,59}
        while True:
            k_=sorted(keep); er=np.max([np.abs(np.interp(range(60),k_,R[k_,c])-R[:,c])/w for c,w in((0,.008),(1,.004),(2,.012))],0); i=int(np.argmax(er))
            if er[i]<1: break
            keep.add(i)
        k_=sorted(keep); print("gap",len(k_),'corners, edge from S %.3f to %.3f'%(R[0,0]+7.675,R[-1,0]+7.675),end=' ')
        P_=[[np.array([R[i,0]-.001,R[i,1],s*zs[i]]),np.array([R[i,0]+.034,R[i,2],s*zs[i]])] for i in k_]
        for (a,b_),(c,q) in zip(P_,P_[1:]): g.quad([a,b_,q,c],'pit',(0,-1,0))
    gap(4.365,10.12); strip([(2.14,10.166),(2.93,10.166)],False,.009); strip([(2.18,4.55),(2.18,6.22)],True,.017)
    # the tips: the lamp behind the smoked glass
    p,n=side(9.39,3.49,s,WG); spot(ob('tiplamps'),p,n,.040,'redlamp' if s>0 else 'greenlamp',8,.006); p,n=side(9.255,3.49,s,WG); spot(ob('tiplamps'),p,n,.030,'cam',6,.006)
    # static wicks on the ailerons, the elevators and the rudder
    for z_ in(10.7,11.5,12.2,12.7):
        x=te_=3.265-(z_-4.35)*.0587; h=WG.ray_cast(Vector((x-.03,5,s*z_)),Vector((0,-1,0)),9)[0]
        if h: tube(ob('wicks'),[(x-.04,h[1]-.006,s*z_),(x+.13,h[1]-.012,s*z_)],.0045,'dark',3,False)
    for z_ in(2.2,3.0,3.8): x=14.05-FWD['tail']; tube(ob('wicks'),[(x,5.42,s*z_),(x+.17,5.415,s*z_)],.0045,'dark',3,False)
# ---- on the tailplane: a white bracket with a dark opening in front on both sides, five small humps ahead of the rear edge
TL=tree(['hstab','elevator','hstabboot'])
for s in(1,-1):
    y=hit((AX(20.85),9,s*1.1),(0,-1,0),TL)[0][1]; c=np.array([AX(20.85),y-.004,s*1.1]); g=ob('tailplanebits')
    for dz in(-.045,.045): fin_(g,(c+[-.075,0,dz],c+[.095,0,dz]),(c+[-.060,.092,dz],c+[.045,.092,dz]),'white',.010)
    box(g,c+np.array([-.008,.082,0]),(.054,0,0),(0,0,.052),(0,.016,0),'white'); g.quad([c+[-.050,.002,-.040],c+[-.050,.002,.040],c+[-.046,.086,.040],c+[-.046,.086,-.040]],'pit',(-1,.1,0))
    for z_ in(1.33,1.69,2.65,3.05,3.40):
        x0,x1=AX(21.17),AX(21.43); a,b_=[hit((x,9,s*z_),(0,-1,0),TL)[0][1] for x in(x0,x1)]; R=[[np.array([x,(a+(b_-a)*(x-x0)/(x1-x0))-.006+(h+.006)*math.sin(t),s*z_+w*math.cos(t)]) for t in np.linspace(0,math.pi,4)] for x,w,h in((x0,.010,.004),(x0+.05,.026,.022),(x1-.07,.028,.026),(x1,.012,.004))]; loft(g,'white',R,False)
    for d in(1,-1): # the narrow slot ahead of the elevator's horn, from the rubber's rear edge back
        for S0,S1 in((20.38,20.50),(20.50,20.62)): q=[hit((AX(S_),5.4+4*d,s*z_),(0,-d,0),TL) for S_,z_ in((S0,3.541),(S1,3.541),(S1,3.565),(S0,3.565))]; g.quad([p_+n_*.004 for p_,n_ in q],'dark',(0,d,0))
# lamps in the wing: two panes that go on round the front edge as the skin does, with a white rib between them; the lamps behind them are in the picture, so there is no hole in the wing from above
for a,P in tris(D['wing.glass']):
    uv=[]
    for x,y,z_ in P: z_=abs(z_); dx,dy=(z_-4.445)*.099,max(0,z_-4.728)*.035; uv.append(small('landing',(z_-4.445)/.562,.5+math.degrees(math.atan2(y-dy-1.365,.90-(x-dx)))/220))
    ob('landlamps',TEXS).add(P,uv,'small')
RV=np.array(OUT['rudder'].V); r1_=RV[RV[:,0].argmax()]; r0_=RV[RV[:,1]<RV[:,1].min()+.25]; r0_=r0_[r0_[:,0].argmax()] # the two ends of the rudder's rear edge
for t in(.19,.32,.49,.72,.93): p=r1_+(r0_-r1_)*t; tube(ob('wicks'),[(p[0]-.02,p[1],0),(p[0]+.15,p[1]-.004,0)],.0045,'dark',3,False)
# the red lamp on top of the fin and the white one in the tail's end
FT=hit((AX(19.33),8,0),(0,-1,0),FN_)[0]; knob(ob('finlamp'),FT,(0,1,0),[(.06,-.02),(.055,.018),(.035,.045)],['grey','redlamp','redlamp'],10)
g=ob('taillamp'); box(g,(12.850,1.005,0),(.050,.008,0),(0,0,.030),(-.006,.052,0),'white'); knob(g,np.array([12.897,1.040,0]),(1,.12,0),[(.027,-.01),(.025,.014),(.014,.026)],['grey','cam','cam'],8) # above the open end, on its upper edge
# ---- the engines: the rubber lip of the intake, its grey duct, yellow marks on the spinner
def oval(x,hw,hh,s,cy=.345,N=18,p=3.0): return [np.array([x,cy+hh*np.sign(math.sin(t))*abs(math.sin(t))**(2/p),s*3.945+hw*np.sign(math.cos(t))*abs(math.cos(t))**(2/p)]) for t in np.linspace(0,2*math.pi,N,endpoint=False)]
for s,nm in((1,'L'),(-1,'R')):
    g=ob('lip'+nm); In=[oval(x,w,h,s) for x,w,h in((-.80,.26,.088),(-1.08,.285,.098),(-1.150,.298,.108),(-1.182,.322,.138))]; Ou=[oval(x,w,h,s) for x,w,h in((-1.182,.322,.138),(-1.165,.346,.167),(-1.125,.355,.179),(-1.090,.358,.180),(-1.082,.330,.150))]
    loft(g,['duct','rubber','rubber'],In,True,-1); loft(g,'rubber',Ou); flat(g,'dark',In[0],(-1,0,0))
    # four yellow marks around the spinner beside the roots of the blades
    rs=lambda x:float(np.interp(x,[p[0] for p in pr_],[p[1] for p in pr_]))+.003
    for k in range(4):
        t0=math.pi/2*k-(.129 if s>0 else 0) # in front of each blade, as they stand in the game with the engines off
        c=lambda x,t:np.array([x,.98+rs(x)*math.sin(t),s*3.9547+rs(x)*math.cos(t)]); T3=[t0-.095,t0,t0+.095]
        for t,u in zip(T3,T3[1:]): q=[c(-1.53,t),c(-1.53,u),c(-1.45,u),c(-1.45,t)]; ob('spinner'+nm).quad(q,'yellow',(0,math.sin((t+u)/2),math.cos((t+u)/2)))
# ---- a rubber lip around the doors of the nose wheel, so that a closed door stands in a dark line and not in a slit with light behind it
def lip(i,out=.008,in_=.010,up_=.007):
    E={}
    for a,P in tris(D['geardoorF%d'%i]):
        n=np.cross(P[1]-P[0],P[2]-P[0])
        if n[1]<-.6*np.linalg.norm(n):
            k=[tuple(np.round(p,4)) for p in P]
            for u,v in((0,1),(1,2),(2,0)): E[(k[u],k[v])]=1
    E={u:v for u,v in E if (v,u) not in E}; u=min(E); L_=[u]
    while E.get(L_[-1],u)!=u and len(L_)<99: L_.append(E[L_[-1]])
    assert len(L_)>5,(i,len(L_)); L_=[np.array(p) for p in L_]
    K=[]
    for j,p in enumerate(L_): # corners on a straight line are left out
        a,b=L_[j-1],L_[(j+1)%len(L_)]; a=K[-1] if K else a
        if np.linalg.norm(p-a)>.02 and np.linalg.norm(np.cross(p-a,b-a))/(np.linalg.norm(b-a)+1e-9)>.0035: K.append(p)
    c=np.mean(K,0); W=[]
    for j,p in enumerate(K):
        a,b=p-K[j-1],K[(j+1)%len(K)]-p; m=[]
        for d in(a,b): o=np.array([d[2],0,-d[0]]); o/=np.linalg.norm(o); m.append(o)
        o=m[0]+m[1]; o/=max(.5,o@m[0]); o=o if o@(p-c)>0 else -o; W.append((p+o*out+[0,up_,0],p-o*in_+[0,up_,0]))
    for j in range(len(W)): (a,b),(d,e)=W[j-1],W[j]; ob('geardoorF%din'%i).quad([a,d,e,b],'step' if i<3 else 'leg',(0,-1,0))
for i in range(1,5): lip(i)
