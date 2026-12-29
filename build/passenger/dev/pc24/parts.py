# parts.py: second half of prep.py (which runs it): doors, landing gear, aerials, and how all of it moves.
an=[]
def pt(p): x,y=p[0]*c_-p[2]*s_,p[0]*s_+p[2]*c_; return x,p[1],y # FlightGear's axes: x back, y right, z up
def one(kind,names,prop,ent,cen,ax):
    c=pt(cen); a=pt(ax); an.append('<animation><type>%s</type>'%kind+''.join('<object-name>%s</object-name>'%n for n in names)+'<property>%s</property><interpolation>'%prop+''.join('<entry><ind>%g</ind><dep>%g</dep></entry>'%e for e in ent)+'</interpolation><center><x-m>%.4f</x-m><y-m>%.4f</y-m><z-m>%.4f</z-m></center><axis><x>%.5f</x><y>%.5f</y><z>%.5f</z></axis></animation>'%(*c,*a))
rot=lambda *a:one('rotate',*a); mov=lambda *a:one('translate',*a); P_=lambda i:'gear/gear[%d]/position-norm'%i
# ---- pieces of the open doors that move against the door itself: folding hand rails, gas struts. A door has one movement for all its parts, so these go their own way: extras.py lays them into the finished arrays
EX=[]; XR=lambda v,k:(lambda c,s:A_([v[0],v[1]*c-v[2]*s,v[1]*s+v[2]*c]))(math.cos(R_(k)),math.sin(R_(k))) # turned about an axis along the body, degrees
def spin(P,c,k): c=A_(c,float); return c+XR(A_(P,float)-c,k)
def ang(a,b): return math.degrees(math.atan2(a[1]*b[2]-a[2]*b[1],a[1]*b[1]+a[2]*b[2])) # from one direction to another, about the same axis
def extra(name,door,ch,steps,draw): # drawn as it is while the door stands open; steps: (centre, [(how far open, degrees)]), the outermost first
    draw(part('x')); q=OUT.pop('x'); V=np.concatenate([A_(t[0],float).reshape(-1,3) for t in q.T])
    for c,v in steps[::-1]: V=A_([spin(p,c,v[0][1]) for p in V])
    tt=np.linspace(0,2*math.pi,721); d=[]
    for p in V: X,N=S.skin(np.full(721,p[0]),tt); i=np.hypot(X[:,1]-p[1],X[:,2]-p[2]).argmin(); d.append(float((X[i]-p)@N[i]))
    i=int(np.argmin(d)); print('  %s: %.0f mm inside the skin when shut, at'%(name,min(d)*1000),V[i].round(3)); EX.append(dict(name=name,door=door,ch=ch,steps=[dict(c=turn(c).tolist(),a=turn(A_([1.,0,0])).tolist(),v=[[float(u),float(k)] for u,k in v]) for c,v in steps],P=[turn(t[0]).tolist() for t in q.T],m=[dict(MATS)[t[3]] for t in q.T]))
def links(name,door,ch,hinge,total,A,B,r0,r1,m0,m1,cut=.52,n=7): # a rod in a tube between a place A on the frame and B on the door (both as they are when it is open)
    A,B=A_(A,float),A_(B,float); us=np.linspace(0,1,25); Q=[spin(B,hinge,-total*(1-u)) for u in us]; a=np.degrees(np.unwrap(np.radians([ang(B-A,q-A) for q in Q]))); b=np.degrees(np.unwrap(np.radians([ang(A-B,XR(A-q,total*(1-u))) for q,u in zip(Q,us)]))); a-=a[-1]; b-=b[-1]
    extra(name+' 1',door,ch,[(A,list(zip(us,a)))],lambda g:tube(g,A,A+(B-A)*cut,r0,m0,n)); extra(name+' 2',door,ch,[(hinge,[(0,-total),(1,0)]),(B,list(zip(us,b)))],lambda g:(tube(g,B,B+(A-B)*(1.03-cut),r1,m1,n,None,(1,0)),tube(g,B-[.012,0,0],B+[.012,0,0],r0*1.5,'steel',6)))
    return min(np.linalg.norm(q-A) for q in Q),np.linalg.norm(B-A)
# ---- passenger door: hinged at its foot, its inside is the stairs. Drawn as it stands open (o: out from the hinge, u: up from it) and turned back into the doorway
HX=(L.L1[0]+L.L1[1])/2; HY=L.L1[2]-.012; HZ=float(S.skin(HX,S.at(HX,HY))[0][2])-.012; TURN=141.; k0=R_(TURN); L1H=(HX,HY,HZ)
def shut(x,o,u): return A_([x,HY+o*math.sin(k0)+u*math.cos(k0),HZ+o*math.cos(k0)-u*math.sin(k0)]) # open -> closed
def inner(O,I_,deep,name,m,form=None): # inside of a door cut out of the skin: the same form set in (I_: its own outline, as many points), and the edge all round, dark where the rubber lies
    P,Q=[S.walk([tuple(p) for p in o],9.,True) for o in(O,I_)]; X,N=skinl(P[:,0],T.s_of(P[:,0],S.at(P[:,0],P[:,1])),1); g_=part(name)
    def deepen(P): X,N=S.skin(P[:,0],S.at(P[:,0],P[:,1])); return X-N*deep if form is None else form(X,N)
    M=X-N*.022; Y=deepen(Q); c=X.mean(0); n=len(X)
    for a,b_,e in((X,M,'seal'),(M,Y,'leg')):
        for i in range(n): j=(i+1)%n; r=X[i]+X[j]-2*c; r[2]=0; flat(g_,[a[i],a[j],b_[j]],e,r); flat(g_,[a[i],b_[j],b_[i]],e,r)
    x0,x1,y0,y1=Q[:,0].min(),Q[:,0].max(),Q[:,1].min(),Q[:,1].max(); V,F=cdt([tuple(p) for p in Q]+[((x0+x1)/2,y) for y in np.linspace(y0,y1,8)[1:-1]],[(i,(i+1)%n) for i in range(n)]); F=F[S.inside(V[F].mean(1),Q)]; Y=deepen(V)
    for f in F: q=Y[f]; k=np.cross(q[1]-q[0],q[2]-q[0]); tri(g_,q if k[2]<0 else q[::-1],None,None,m)
def rows(x0,x1,y0,y1,r,k,n=3,m=6): # an outline with as many points as its twin a little further in
    P=L.rounded(x0-k,x1+k,y0-k,y1+k,r+k,n); o=[]
    for i,p in enumerate(P):
        o.append(p); q=P[(i+1)%len(P)]
        if abs(q[1]-p[1])>.5: o+=[p+(q-p)*j/m for j in range(1,m)] # the long sides follow the round of the body
    return A_(o)
inner(rows(*L.L1,.10,L.RUBBER),rows(*L.L1,.10,-.004),.065,'doorL1in','leg')
D0,D1=L.L1[0]+.160,L.L1[1]-.055; be=R_(TURN-90); st=part('doorL1steps')
T_=np.linspace(0,math.pi,721)
def room(x,o,u): p=shut(x,o,u); X,N=S.skin(np.full(721,x),T_); i=np.hypot(X[:,1]-p[1],X[:,2]-p[2]).argmin(); return float((X[i]-p)@N[i]) # how deep inside the skin it lies when the door is closed
def lift(o,u): # stairs follow the door, which is round: no corner may come out through the skin when it is closed
    while room(HX,o,u)<.045: u+=.005
    return u
def obox(o0,o1,u0,u1,x0,x1,m,skip=()): # a box of the open stairs
    v0,w0=lift(o0,u0),lift(o1,u0); c=[(x0,o0,v0),(x1,o0,v0),(x1,o1,w0),(x0,o1,w0),(x0,o0,u1),(x1,o0,u1),(x1,o1,u1),(x0,o1,u1)]; q=[shut(*p) for p in c]; mid=sum(q)/8
    for k,f in enumerate(((0,1,2,3),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7))):
        if k not in skip: w=[q[i] for i in f]; flat(st,w,m,sum(w)/4-mid)
def patch(a,b,x0,x1,m): # a flat piece on the stairs from the line a to the line b, both (out, up); seen from above and outside
    q=[shut(x0,*a),shut(x1,*a),shut(x1,*b),shut(x0,*b)]; flat(st,q,m,shut(HX,1.,1.)-shut(HX,0,0))
U_=(-.270,-.500,-.710,-.950); w0,w1=D0+.055,D1-.055
patch((.055,-.045),(.205,-.235),L.L1[0]+.13,L.L1[1]-.05,'leg'); patch((.095,-.088),(.150,-.158),w0,w1-.03,'dark') # a sloping plate from the sill to the first step, with a dark mat on it
for i,u in enumerate(U_): # four steps, each closed down to the next: a grey tread with a dark rough edge, a small lamp under it, and dark plates between them; the lower two carry a notice with a red strip
    o=-u/math.tan(be)+.035; f=o+(.115 if i<3 else .075); d=U_[i+1] if i<3 else u-.10; obox(o-.115,f,d,u,D0,D1,'leg',(0,2)); patch((o-.10,u+.003),(f-.045,u+.003),D0+.015,D1-.015,'tread'); patch((f-.045,u+.004),(f+.004,u+.004),D0-.004,D1+.004,'dark'); patch((f+.004,u+.004),(f+.004,u-.020),D0-.004,D1+.004,'dark'); x=(D0+D1)/2; patch((f+.003,u-.030),(f+.003,u-.047),x-.036,x+.036,'lens')
    if i<3:
        patch((f+.002,u-.062),(f+.002,d+.022),w0,w1,'dark')
        if i==1: patch((f+.004,d+.050),(f+.004,d+.028),w0+.01,w1-.01,'red'); patch((f+.004,u-.080),(f+.004,d+.062),x+.0,w1-.03,'rim')
        if i==2: patch((f+.004,u-.070),(f+.004,d+.03),w1-.045,w1-.01,'red')
hin=(HX,-HZ,HY); rot(['doorL1','doorL1in','doorL1steps'],'door/L1',[(0,0),(1,TURN)],hin,(1,0,0))
op=lambda x,o,u:A_([x,HY+u,HZ+o]) # a place of the open stairs
def rails(): # one strong rail in front with a knee and a stay, that folds down on the stairs; and on each side a thin one, a rod in a tube, from the frame to the lowest step
    x=L.L1[0]+.080; F_,E_,P_1=op(x,.30,-.60),op(x,.85,-.11),op(x,.03,.78); B0,B1=op(x,.37,.32),op(x+.004,-.02,.01); d=A_([0,-math.sin(be),math.cos(be)]); lo=XR(d,-20.); up=XR(-d,6.); a=ang(E_-F_,lo); b=ang(P_1-E_,up)-a; door=(L1H,[(0,-TURN),(1,0)])
    extra('L1 rail 1','L1','L',[door,(F_,[(0,a),(1,0)])],lambda g:(tube(g,F_,E_,.0125,'chrome',7),tube(g,F_-[.03,0,0],F_+[.02,0,0],.016,'steel',6),tube(g,E_-[.016,0,0],E_+[.016,0,0],.019,'steel',7)))
    extra('L1 rail 2','L1','L',[door,(F_,[(0,a),(1,0)]),(E_,[(0,b),(1,0)])],lambda g:tube(g,E_,P_1,.0145,'chrome',7)); B0=E_+(P_1-E_)*.483; c=ang(B1-B0,E_-B0)
    extra('L1 rail 3','L1','L',[door,(F_,[(0,a),(1,0)]),(E_,[(0,b),(1,0)]),(B0,[(0,c),(1,0)])],lambda g:(tube(g,B0,B1,.008,'chrome',5),tube(g,B0+[0,-.09,.03],B1+[0,.02,-.0],.006,'chrome',5,None,(0,0)))) # the stay folds down along the rail
    for q,k,w in((F_,a,E_),): e=spin(w,q,k); print('folded rail: knee at',[round(v,3) for v in spin(e,L1H,-TURN)],'top at',[round(v,3) for v in spin(spin(spin(P_1,E_,b),F_,a),L1H,-TURN)])
    for n,x,o in(('front',L.L1[0]+.022,0.),('rear',L.L1[1]-.022,.08)): print('thin rail',n,links('L1 '+n+' rail','L1','L',L1H,TURN,op(x,.10+o,.44+o/8),op(x,.72+o,-.93),.0095,.0068,'chrome','chrome'))
rails()
# ---- cargo door: one piece with the piece of the fairing below it, hinged at its top, swings out and up. Its inside is a smooth sheet; what covers the fairing stands off it like a box
CX=(L.C1[0]+L.C1[1])/2; CY=L.C1[3]+.01; CZ=float(S.skin(CX,S.at(CX,CY))[0][2])-.01; C1H=(CX,CY,CZ); HULL=lambda y:np.interp(y,[-1.55,-1.20,-1.05,-.92,-.78,-.60],[.640,.655,.690,.745,.800,1.]) # the hull goes on straight behind the fairing
def cform(X,N): Y=X-N*.075; z=np.minimum(Y[:,2],HULL(X[:,1])); k=np.clip((-.62-X[:,1])/.2,0,1); return np.stack([X[:,0],Y[:,1]*(1-k)+X[:,1]*k,np.minimum(z,X[:,2]-.022)],1)
def cring(k): # its outline, k further in
    P=A_(L.cargo(2)); o=[]
    for i,p in enumerate(P):
        o.append(p); q=P[(i+1)%len(P)]
        if abs(q[1]-p[1])>.9: o+=[p+(q-p)*j/7 for j in range(1,7)]
        elif np.linalg.norm(q-p)>.5: o+=[p+(q-p)*j/2 for j in range(1,2)]
    P=A_(o); a=np.roll(P,-1,0)-np.roll(P,1,0); n=np.stack([a[:,1],-a[:,0]],1)/np.linalg.norm(a,axis=1)[:,None]; c=P.mean(0); w=((P-c)*n).sum(1).sum(); return P-n*k*np.sign(w)
inner(cring(0.),cring(.012),.075,'doorC1in','leg',cform)
rot(['doorC1','doorC1in'],'door/C1',[(0,0),(1,-148)],(CX,-CZ,CY),(1,0,0))
for n,x in(('front',L.C1[0]+.045),('rear',L.C1[1]-.045)): # a gas strut on each side
    k=lambda y,d:(lambda p,q:p-q*d)(*(v[0] for v in S.skin(A_([x]),S.at(A_([x]),A_([y]))))); print('gas strut',n,links('C1 '+n+' strut','C1','C',(CX,CY,CZ),-148.,k(CY-.28,.085),spin(k(CY-.50,.080),C1H,-148.),.0125,.0065,'dark','chrome'))
# ---- what stands behind the open doors. It is drawn only while a door is open
g_=part('cabin',30)
def jamb(R,deep,m0,m1,lip=.0,out=1.): # the frame round an opening: a lip that shows as a ring, and the wall behind it
    X,N=skinl(R[0][:,0],T.s_of(R[0][:,0],S.at(R[0][:,0],R[0][:,1])),1); A=X-N*.010; X,N=S.skin(R[1][:,0],S.at(R[1][:,0],R[1][:,1])); B=X-N*.013; C=B-N*deep if not callable(deep) else deep(R[1],X,N); c=A.mean(0); n=len(A)
    for i in range(n): j=(i+1)%n; flat(g_,[A[i],A[j],B[j],B[i]],m0,N[i]+N[j]); r=2*c-B[i]-B[j]; r[2]=0; flat(g_,[B[i],B[j],C[j]],m1,r); flat(g_,[B[i],C[j],C[i]],m1,r)
def face(x,P,m,s): flat(g_,[(x,y,z) for y,z in P],m,(s,0,0)) # an upright wall across the body
def quad(p,q,m,r): p,q=A_(p,float),A_(q,float); w=[p,(p[0],q[1],p[2]),q,(q[0],p[1],q[2])]; flat(g_,w,m,r) # an upright one along it
def entrance(): # dark cupboards round a small lobby, with white frames
    x0,x1,y0,y1=L.L1; zz=lambda y:float(S.skin(HX,S.at(HX,y))[0][2])-.095; jamb((rows(x0,x1,y0,y1,.10,L.RUBBER,2,4),rows(x0,x1,y0,y1,.10,.006,2,4)),.085,'chrome','galley'); a,b=x0-.06,x1+.05; ys=[y0-.01,-.95,-.70,-.35,-.05,.12,.225]; zf=-.42; W=[(y,zz(max(y,-1.1))+.03) for y in ys]+[(.30,.25),(.31,zf),(y0-.01,zf)]
    face(a,W,'galley',1); face(b,W,'galley',-1); quad((a,y0-.01,zf),(b,.31,zf),'dark',(0,0,1)); flat(g_,[(a,y0-.01,zf),(b,y0-.01,zf),(b,y0-.01,W[0][1]),(a,y0-.01,W[0][1])],'bay',(0,1,0)); flat(g_,[(a,.31,zf),(b,.31,zf),(b,.30,.25),(a,.30,.25)],'galley',(0,-1,0)); flat(g_,[(a,.30,.25),(b,.30,.25),(b,W[6][0],W[6][1]),(a,W[6][0],W[6][1])],'galley',(0,-1,0))
    z=zf+.004; m=(a+b)/2+.02; quad((m,y0,z),(b,.30,z),'galley',(0,0,1)); z+=.004 # the far wall: cupboards of dark wood to the rear, a dark galley with white frames in front of it
    for y,h in((-.20,.030),(.17,.030)): quad((a+.02,y,z),(m-.02,y+h,z),'leg',(0,0,1))
    quad((m-.05,-.20,z),(m-.02,.20,z),'leg',(0,0,1)); quad((a+.04,-.52,z),(m-.06,-.44,z),'leg',(0,0,1)); quad((a+.05,-.50,z+.003),(a+.16,-.47,z+.003),'dark',(0,0,1)); quad((a+.02,-.79,z),(m-.02,-.765,z),'rim',(0,0,1)); quad((m+.03,-.62,z),(m+.045,-.52,z),'steel',(0,0,1)); quad((m+.10,y0+.06,z),(m+.104,.26,z),'dark',(0,0,1))
entrance()
def hold(): # the baggage room: light walls that follow the body, a dark floor, a window opposite; below the sill the white side of the hull with five hooks and two dark places for the hands
    x0,x1,y0,y1=L.C1; R=(cring(0.),cring(.014)); wall=lambda P,X,N:np.where((P[:,1]<y0+.01)[:,None],np.stack([X[:,0],X[:,1],np.minimum(.600,X[:,2]-.02)],1),(X-N*.10)); jamb(R,wall,'leg','leg'); a,b=x0-.10,x1+.055
    q=[(y0,.60),(y0,-.60),(-1.0,-.70),(-.78,-.785),(-.42,-.800),(.10,-.655),(.22,-.50),(.31,-.25),(.335,.0),(.30,.25),(.185,.575)]
    for i,(p,r) in enumerate(zip(q,q[1:])): m=((p[0]+r[0])/2,(p[1]+r[1])/2); flat(g_,[(a,*p),(b,*p),(b,*r),(a,*r)],'bay' if i==0 else 'dark' if i<3 else 'lining',(0,-.35-m[0],-m[1]))
    side=q[1:]+[(.12,.64),(-.05,.72),(-.35,.80),(-.65,.80),(-.95,.70),(y0,.665)]; face(a,side,'lining',1); face(b,side,'lining',-1); w=lambda y:-.800+(y+.42)*(.145/.52)
    xm,h=L.WIN['R'][-1],L.WW/2
    for k,m,e in((.035,'leg',.004),(-.012,'lens',.008)): P=L.rounded(xm-h-k,xm+h+k,L.WY[0]-k,L.WY[1]+k,.10+k*.8,2); flat(g_,[(x,y,w(y)+e) for x,y in P],m,(0,0,1))
    P=[p for p in cring(.014) if p[1]<y0+.01]; P=[(x0+.014,y0)]+sorted([tuple(p) for p in P],key=lambda p:p[0])+[(x1-.014,y0)]; flat(g_,[(x,y,min(.601,float(S.skin(x,S.at(x,y))[0][2])-.02)) for x,y in P],'leg',(0,0,1)); box(g_,(x0+.01,y0-.012,.585),(x1-.01,y0+.004,.640),'dark',((0,0),(0,1),(2,0)))
    for x in np.linspace(x0+.17,x1-.17,5): box(g_,(x-.020,y0-.085,.60),(x+.020,y0-.035,.628),'steel',((2,0),))
    for x in(x0+.48,x0+.86): flat(g_,[(x+u,y,.604) for u,y in((-.085,-1.262),(.085,-1.262),(.085,-1.318),(-.085,-1.318))],'dark',(0,0,1))
    flat(g_,[(x0+.62+u,y,.604) for u,y in((0,-1.30),(.09,-1.30),(.09,-1.325),(0,-1.325))],'seal',(0,0,1))
hold()
# ---- main legs: a strut with a fork at its foot, a link that trails behind it with two wheels at its end, a spring between them, a side stay with a knee, and a plate on the outside that closes the way of the leg
LEGZ,LEGY=1.397,-1.416; PZ=1.634; WZ=float(MAIN_W[2]); UP=lambda up,x:(up+L.GROUND-x*s_)/c_ # height above the ground -> y
def turned(n,c,sd,rows,N_): # a wheel: rows of (along its axis, outwards; radius; how the skin looks there (along, out); picture and place across it). Rows with the same `k` belong together
    c=A_(c,float); t=np.linspace(0,2*math.pi,N_+1); g_=part(n,60)
    for (a0,r0,n0,k0,v0),(a1,r1,n1,k1,v1) in zip(rows,rows[1:]):
        if k0!=k1: continue
        R=[];M=[];U=[]
        for a,r,nn,v in((a0,r0,n0,v0),(a1,r1,n1,v1)):
            R.append(np.stack([c[0]+r*np.cos(t),c[1]+r*np.sin(t),np.full(N_+1,c[2]+sd*a)],1)); q=A_(nn,float)/math.hypot(*nn); M.append(np.stack([q[1]*np.cos(t),q[1]*np.sin(t),np.full(N_+1,sd*q[0])],1)); U.append(T.uv(T.bit(k0,.5+.485*r*np.cos(t)/v,.5-.485*r*np.sin(t)/v) if k0!='tread' else T.bit('tread',.01+.98*t/2/math.pi,np.full(N_+1,v))))
        for i in range(N_):
            q=[(0,i),(1,i),(1,i+1),(0,i+1)]
            for w in((0,1,2),(0,2,3)): tri(g_,[R[q[x][0]][q[x][1]] for x in w],[M[q[x][0]][q[x][1]] for x in w],[U[q[x][0]][q[x][1]] for x in w])
def mainwheel(n,c,sd): # sd: the side that looks away from the aircraft, where a smooth bright disc covers it; bolts on the other
    h,r=MHW,MR; o,i='wheel','rim'; turned(n,c,sd,[(.074,.0,(1,0),o,r),(.081,.1536,(1,.12),o,r),(.081,.1536,(.9,-.35),o+'_',r),(.081,.1536,(.9,-.35),o,r),(h,.235,(1,.10),o,r),(h*.80,.286,(.62,.78),o,r),(h*.80,.286,(.62,.78),'tread',.02),(h*.54,.3035,(.16,1),'tread',.16),(-h*.54,.3035,(-.16,1),'tread',.84),(-h*.80,.286,(-.62,.78),'tread',.98),(-h*.80,.286,(-.62,.78),i,r),(-h,.235,(-1,.10),i,r),(-.080,.1536,(-.9,-.35),i,r),(-.080,.1536,(-.9,-.2),i+'_',r),(-.080,.1536,(-1,.2),i,r),(-.044,.0,(-1,0),i,r)],28)
def nosewheel(n,c): # with a rib on each side of the tyre that throws the water aside
    r=NR; s_=[(.060,.0,(1,0),'nose',r),(.070,.0836,(1,.1),'nose',r),(.070,.0836,(.9,-.5),'nose_',r),(.070,.0836,(.9,-.4),'nose',r),(.108,.148,(1,-.12),'nose',r),(.110,.163,(1,.15),'nose',r),(.110,.163,(.2,1),'rib',r),(.094,.171,(.35,1),'rib',r)]; turned(n,c,1,[(a,q,d,'nose' if k in('rib','nose_') else k,v) if k!='nose_' else (a,q,d,k,v) for a,q,d,k,v in s_[:2]+s_[3:6]]+[(.110,.163,(.3,1),'tread',.0),(.094,.170,(.75,.66),'tread',.03),(.064,.2125,(.55,.84),'tread',.17),(.0,.2255,(0,1),'tread',.5),(-.064,.2125,(-.55,.84),'tread',.83),(-.094,.170,(-.75,.66),'tread',.97),(-.110,.163,(-.3,1),'tread',1.)]+[(-a,q,(-d[0],d[1]),k,v) for a,q,d,k,v in (s_[:2]+s_[3:6])[::-1]],26)
K_=A_([-.03,UP(.285,-.03),WZ]); LINK=math.hypot(MAIN_W[0]-K_[0],MAIN_W[1]-K_[1]); LOW_=2.355; a0=math.asin((K_[1]-MAIN_W[1])/LINK); a1=math.asin(min(1,(K_[1]+LOW_)/LINK)); FREE=math.degrees(a1-a0); print('main legs: %.0f cm longer in the air'%(100*(MAIN_W[1]+LOW_)))
# the side stay: two bars with a knee that breaks inward while the leg folds. Its places are (out, up); angles count clockwise there
SA,SF=A_([WZ-.02,UP(.607,-.06)]),A_([.915,-1.625]); SH=A_([LEGZ,LEGY]); SL=np.linalg.norm(SA-SF); LA=SL*.5+.043; LB=SL*.5-.039; cw=lambda t:A_([[math.cos(t),math.sin(t)],[-math.sin(t),math.cos(t)]])
def knee(th): A=SH+cw(th)@(SA-SH); d=SF-A; l=np.linalg.norm(d); a=(LA**2-LB**2+l*l)/(2*l); h=math.sqrt(max(0,LA**2-a*a)); q=A_([-d[1],d[0]])/l; q=q if q@A_([-1.,-.3])>0 else -q; return A,A+d/l*a+q*h
KN=knee(0.)[1]; stay=[]
for g0 in np.linspace(.12,.90,14):
    th=R_(90*(1-(g0-.12)/.78)); A,K=knee(th); an_=lambda v,w:-math.degrees(math.atan2(v[0]*w[1]-v[1]*w[0],v@w)); stay.append((g0,an_(KN-SA,K-A)-math.degrees(th),an_(KN-SF,K-SF)))
for j in(1,2): v_=np.degrees(np.unwrap(np.radians([q[j] for q in stay]))); v_-=v_[-1]; stay=[q[:j]+(float(w),)+q[j+1:] for q,w in zip(stay,v_)]
OPEN=116. # degrees that the plate swings out
XF=K_[0]+LINK*math.cos(a1); tw=2*math.atan2((XF-L.WHEEL[0])/2,-(-LOW_-LEGY)); XP=(XF+L.WHEEL[0])/2; c1,s1=math.cos(tw),math.sin(tw); RM=A_([[c1,s1,0],[0,0,-1.],[-s1,c1,0]]); q_=A_([RM[2,1]-RM[1,2],RM[0,2]-RM[2,0],RM[1,0]-RM[0,1]]); FA=q_/np.linalg.norm(q_); FT=math.degrees(math.acos((np.trace(RM)-1)/2)); print('main legs fold %.1f degrees about'%FT,FA.round(3)) # it takes the wheel's axle to straight up, and its middle from XF to the middle of the round place
for s,n,i in((1,'L',1),(-1,'R',2)):
    m=A_([1,1,s]); g_=part('gear'+n); z=lambda *p:A_(p,float)*m; ST=-.055
    tube(g_,z(ST,-1.40,WZ-.008),z(ST+.008,UP(.45,0),WZ),.058,'leg',14); tube(g_,z(ST,SA[1]+.075,WZ-.003),z(ST,SA[1]-.075,WZ-.003),.070,'leg',12) # strut and the collar where the stay holds it
    tube(g_,z(ST-.105,SA[1],SA[0]),z(ST-.02,SA[1],SA[0]),.034,'leg',10,None,(1,0)); tube(g_,z(ST-.114,SA[1],SA[0]),z(ST-.10,SA[1],SA[0]),.021,'steel',8,None,(1,0))
    y0,y1,y2=UP(.465,0),UP(.40,0),UP(.255,0); box(g_,*(np.sort([z(-.115,y1,WZ-.098),z(-.002,y0,WZ+.098)],0)),'leg'); 
    for k in(-1,1): box(g_,*(np.sort([z(-.105,y2,WZ+k*.070),z(-.004,y1,WZ+k*.098)],0)),'leg',((1,1),)) # the fork
    tube(g_,z(K_[0]-.022,K_[1],WZ-.112),z(K_[0]-.022,K_[1],WZ+.112),.030,'steel',8); tube(g_,z(-.20,LEGY,LEGZ),z(.04,LEGY,LEGZ),.040,'leg',8) # its bolt, and the axle that the leg folds about
    g_=part('gear%slink'%n); e=A_([MAIN_W[0],MAIN_W[1],WZ]); bar(g_,z(*K_),z(*e),.108,.120,'leg',(0,1,0),.090,.105); tube(g_,z(e[0],e[1],WZ-.20),z(e[0],e[1],WZ+.20),.040,'steel',10); box(g_,*(np.sort([z(.19,e[1]-.03,WZ-.064),z(.40,e[1]+.085,WZ+.064)],0)),'steel') # with the brakes round the axle
    for o,k in((PAIR,s),(-PAIR,-s)): mainwheel('wheel'+n,z(e[0],e[1],WZ+o),k)
    u,v=A_([.125,-2.105,WZ]),A_([.035,-1.60,WZ-.01]); w=u+(v-u)*.45; tube(part('gear%srod'%n),z(*u),z(*(u+(v-u)*.72)),.026,'rim',10,None,(1,0)); tube(part('gear%sspring'%n),z(*w),z(*v),.045,'leg',10)
    g_=part('gear%sbrace'%n); bar(g_,z(-.10,SA[1],SA[0]),z(-.10,KN[1],KN[0]),.052,.092,'leg',(0,1,0),.052,.070); tube(g_,z(-.135,KN[1],KN[0]),z(-.065,KN[1],KN[0]),.026,'steel',8); g_=part('stay'+n); w=A_([KN[0]+(SF[0]-KN[0])*.42,KN[1]+(SF[1]-KN[1])*.42]); bar(g_,z(-.045,KN[1],KN[0]),z(-.045,w[1],w[0]),.050,.075,'leg',(0,1,0)); tube(g_,z(-.045,w[1],w[0]),z(-.045,SF[1],SF[0]),.026,'steel',10)
    # plate: straight along the wing, and with a foot bent like the fairing that it closes, cut round the tyre
    zi=A_([PZ-.004,1.50,1.34,1.18,1.15,1.10,1.05,1.0,.93,L.SLOTIN+.006]); X_=A_([np.linspace(L.SLOT[0]+.006,float(L.rear(v))-.006,5) for v in zi]).T; Z_=np.broadcast_to(zi,X_.shape); lk=np.vectorize(lowest)(X_,Z_)
    Q=np.stack([X_,lk,Z_],-1); nn=np.cross(np.gradient(Q,axis=0),np.gradient(Q,axis=1)); nn/=np.linalg.norm(nn,axis=-1,keepdims=True); nn*=np.where(nn[...,1:2]<0,1,-1); pl=part('geardoor'+n); grid(pl,Q*m,nn*m,T.uv(T.wing(X_,Z_,s,True))); I=(Q-nn*.022)*m; pin=part('geardoor%sin'%n); grid(pin,I,m='leg',ref=lambda c:(0,1,0)); Q=Q*m
    for a,b,r in((Q[0],I[0],(-1,0,0)),(Q[-1],I[-1],(1,0,0)),(Q[:,0],I[:,0],(0,0,s)),(Q[:,-1],I[:,-1],(0,0,-s))): grid(pin,np.stack([a,b]),m='leg',ref=lambda c,r=r:r)
    hy=float(lk[0,0])+.006; to=lambda p:(lambda q:A_([p[0],hy+q[1],(PZ+q[0])*s]))(cw(-R_(-OPEN))@A_([p[2]-PZ,p[1]-hy])) # a place at the open plate -> where it is while shut
    tube(pin,to((-.09,UP(.545,0),1.725)),to((-.09,UP(.452,0),WZ+.02)),.0075,'steel',5,None,(0,0)) # thin rod between plate and fork
    f=-s; leg=[q for q in OUT if q.startswith('gear'+n) or q.startswith('wheel'+n)] # FlightGear's y is to the right
    rot(leg,P_(i),[(0,-FT*f),(.12,-FT*f),(.90,0),(1,0)],(XP,LEGZ*f,LEGY),(FA[0],-FA[2]*s,FA[1]))
    rot(['gear%slink'%n,'wheel'+n],P_(i),[(0,FREE),(.90,FREE),(1,0)],(K_[0],K_[2]*f,K_[1]),(0,1,0)); rot(['gear%sspring'%n,'gear%srod'%n],P_(i),[(0,7),(.90,7),(1,0)],(.035,(WZ-.01)*f,-1.60),(0,1,0))
    mov(['gear%srod'%n],P_(i),[(0,.082),(.90,.082),(1,0)],(0,0,0),(lambda d:(d[0],-d[2]*s,d[1]))((u-v)/np.linalg.norm(u-v))); rot(['gear%sbrace'%n],P_(i),[(0,-f*stay[0][1])]+[(q[0],-f*q[1]) for q in stay]+[(1,0)],(0,SA[0]*f,SA[1]),(1,0,0)); rot(['stay'+n],P_(i),[(0,-f*stay[0][2])]+[(q[0],-f*q[2]) for q in stay]+[(1,0)],(0,SF[0]*f,SF[1]),(1,0,0))
    rot(['geardoor'+n,'geardoor%sin'%n],P_(i),[(0,0),(.22,OPEN*f),(1,OPEN*f)],(0,PZ*f,hy),(1,0,0))
print('folded wheels: middle %.3f out, lower side %.3f, belly there %.3f'%(LEGZ-(LEGY+LOW_),LEGY-(WZ+PAIR+MHW-LEGZ),lowest(.16,.46)))
# ---- nose leg: folds forward; its lower part slides, and carries one wheel in a wide fork
NX,NY=-6.604,-1.165; w=NOSE_W; YU=lambda up,x=-6.66:(up+L.GROUND-x*s_)/c_; ax=A_([w[0]-NX,w[1]-NY,0.]); ax/=np.linalg.norm(ax); on_=lambda up:A_([NX,NY,0])+ax*(YU(up)-NY)/ax[1]; at_=lambda dx,up,z=0.:A_([w[0]+dx,YU(up,w[0]+dx),z]) # places on the leg at a height above the ground; or so far behind the axle. It leans seven degrees
g_=part('gearF'); tube(g_,on_(1.17),on_(.80),.0435,'leg',12,None,(0,0)); tube(g_,on_(.868),on_(.780),.064,'leg',12); tube(g_,A_([NX,NY,-.125]),A_([NX,NY,.125]),.026,'steel',8) # upper part, and the broad collar that steers it
for q in(-1,1):
    bar(g_,on_(1.150)+[0,0,q*.088],on_(.862)+[0,0,q*.036],.046,.050,'leg',(1,0,0)); box(g_,*np.sort([on_(.858)+[-.036,0,q*.055],on_(.792)+[.036,0,q*.082]],0),'leg'); tube(g_,on_(.826)+[0,0,q*.080],on_(.826)+[0,0,q*.094],.015,'steel',6,None,(q>0,q<0)) # a double arm like an A on the sides of the leg, and the collar's bolts
bar(g_,on_(1.150)+[.012,0,-.09],on_(1.150)+[.012,0,.09],.030,.040,'leg',(0,1,0)); bar(g_,on_(.885)+[-.030,0,0],at_(-.150,1.13),.070,.040,'leg',(0,1,0),.070,.040) # its cross piece, and the short stay in front
KA,KB,KK=at_(.150,.796),at_(.105,.512),at_(.268,.628); g_=part('gearF'); bar(g_,on_(.805),KA,.060,.040,'leg',(0,1,0)); AIR=.10 # the scissors: two links with a knee behind the leg. In the air the leg is this much longer, and they open
def link(n,a): 
    g_=part(n)
    for q in(-1,1): bar(g_,a+[0,0,q*.030],KK+[0,0,q*.011],.016,.034,'leg',(0,1,0),.014,.024)
link('gearFup',KA); link('gearFdown',KB); tube(part('gearFup'),KK-[0,0,.026],KK+[0,0,.026],.014,'steel',7); tube(part('gearFup'),KA-[0,0,.042],KA+[0,0,.042],.012,'steel',6)
g_=part('gearFslide'); tube(g_,on_(.800),on_(.530),.0275,'chrome',12,None,(0,0)); tube(g_,on_(.548),on_(.492),.045,'leg',10); bar(g_,on_(.515),KB,.056,.040,'leg',(0,1,0)); bar(g_,on_(.522),at_(-.060,.520),.036,.030,'leg',(0,1,0)); tube(g_,KB-[0,0,.042],KB+[0,0,.042],.012,'steel',6)
for q in(-1,1): # the fork
    P=[on_(.518)+[0,0,q*.026],on_(.490)+[0,0,q*.088],on_(.425)+[0,0,q*.146],A_([w[0]+.002,w[1]-.024,q*.151])]
    for a,b,h0,h1 in zip(P,P[1:],(.072,.070,.066),(.070,.066,.048)): bar(g_,a,b,.026,h0,'leg',(1,0,0),.026,h1)
    tube(g_,w+[0,0,q*.066],w+[0,0,q*.172],.018,'steel',8,None,(0,1) if q>0 else (0,1)); tube(g_,w+[0,0,q*.160],w+[0,0,q*.180],.028,'leg',8)
nosewheel('wheelF',w)
F=[q for q in OUT if q.startswith('gearF') or q.startswith('wheelF')]; rot(F,P_(0),[(0,91),(.14,91),(.88,0),(1,0)],(NX,0,NY),(0,1,0)); mov(['gearFslide','gearFdown','wheelF'],P_(0),[(0,AIR),(.88,AIR),(1,0)],(0,0,0),(ax[0],0,ax[1]))
def scissors(): # how far both links turn when the leg gets longer
    B=KB+ax*AIR; l0,l1=np.linalg.norm(KK-KA),np.linalg.norm(KK-KB); d=B-KA; l=np.linalg.norm(d); a=(l0*l0-l1*l1+l*l)/(2*l); h=math.sqrt(max(0,l0*l0-a*a)); e=A_([-d[1],d[0],0])/l; e=e if e[0]>0 else -e; K=KA+d/l*a+e*h; cc=lambda u,v:math.degrees(math.atan2(u[0]*v[1]-u[1]*v[0],u[:2]@v[:2])); return -cc(KK-KA,K-KA),-cc(KK-KB,K-B)
u_,v_=scissors(); print('nose leg: links turn %.0f and %.0f degrees'%(u_,v_)); rot(['gearFup'],P_(0),[(0,u_),(.88,u_),(1,0)],(KA[0],0,KA[1]),(0,1,0)); rot(['gearFdown'],P_(0),[(0,v_),(.88,v_),(1,0)],(KB[0],0,KB[1]),(0,1,0))
for s,n in((1,'L'),(-1,'R')): # the two long doors shut again behind the leg; the small one stays open
    a,b=next(q for q in L.NOSE if q[0]==-7.80),(L.MIDDOOR,L.NOSEW(L.MIDDOOR)); p,q=[A_([x,-s*z,float(S.skin(x,L.belly_t(x,z))[0][1])]) for x,z in(a,b)]; rot(['geardoorF'+n,'geardoorF%sin'%n],P_(0),[(0,0),(.12,-96*s),(.88,-96*s),(1,0)],tuple(p),tuple(q-p))
rot(['geardoorFC','geardoorFCin'],P_(0),[(0,0),(.12,-128),(1,-128)],(L.NOSE[-1][0],0,float(S.skin(L.NOSE[-1][0],math.pi)[0][1])),(0,1,0))
for n in('L','R','C'): # their insides
    g_=part('geardoorF%sin'%n); T_=[t[0] for t in OUT['geardoorF'+n].T]; key=lambda p:tuple(np.round(p,4)); E={}
    for t in T_:
        for k in range(3): E[key(t[k]),key(t[(k+1)%3])]=(t[k],t[(k+1)%3])
        tri(g_,(t+[0,.014,0])[::-1],None,None,'leg')
    c=np.mean([t.mean(0) for t in T_],0)
    for (a,b),(p,q) in E.items():
        if (b,a) not in E and not(abs(p[2])<1e-6 and abs(q[2])<1e-6 and n=='C'): r=(p+q)/2-c; r[1]=0; up=A_([0,.014,0]); flat(g_,[p,q,q+up,p+up],'leg',r)
    if n=='C':
        for q in(-.055,0,.055): y=lambda x:float(S.skin(x,math.pi)[0][1])+.020; flat(g_,[(-6.862,y(-6.862),q-.009),(-6.862,y(-6.862),q+.009),(-6.775,y(-6.775),q+.009),(-6.775,y(-6.775),q-.009)],'dark',(0,1,0)) # three short slots near its end
        hx=L.NOSE[-1][0]; hy_=float(S.skin(hx,math.pi)[0][1]); tc=lambda p:(lambda d:A_([hx+d[0],hy_+d[1],p[2]]))(cw(-R_(-128.))@A_([p[0]-hx,p[1]-hy_])); tube(g_,tc(at_(.110,.915)),tc(at_(.345,.915)),.007,'steel',5,None,(0,0)) # the thin rod that holds it to the leg
# ---- aerials and small things
white=lambda P:T.uv(T.pod(np.full(len(P),.3),np.full(len(P),-.02)))
def blade(n,foot,tip,th,side=0): # a thin aerial: foot and tip are (front, back) places
    f0,f1,t0,t1=[A_(p,float) for p in(*foot,*tip)]; up=(t0+t1-f0-f1)/2; w=np.cross(f1-f0,up); w/=np.linalg.norm(w); g_=part(n); 
    for a,b,h in((f0,t0,0),):
        for s in(1,-1):
            m0,m1=f0+(f1-f0)*.38+w*s*th,t0+(t1-t0)*.38+w*s*th*.6
            for q in([f0,m0,m1,t0],[m0,f1,t1,m1]):
                k=np.cross(q[1]-q[0],q[2]-q[0]); k/=np.linalg.norm(k); k*=np.sign(k@w)*s; 
                for v in((0,1,2),(0,2,3)): P=A_([q[i] for i in v]); tri(g_,P,A_([k]*3),white(P))
            P=A_([t0,m1,t1]); tri(g_,P,A_([up/np.linalg.norm(up)]*3),white(P))
def on(x,t,out=0.): p,n_=S.skin(x,t); return p+n_*out
r0=lambda x:float(S.roof(x)); b0=lambda x:float(S.skin(x,math.pi)[0][1])
blade('aerials',((-.83,r0(-.83)-.02,0),(-.47,r0(-.47)-.02,0)),((-.52,.735,0),(-.345,.735,0)),.022)
blade('aerials',((-4.85,b0(-4.85)+.02,0),(-4.55,b0(-4.55)+.02,0)),((-4.52,-1.72,0),(-4.35,-1.72,0)),.022)
blade('aerials',((-1.25,r0(-1.25)-.01,0),(-1.17,r0(-1.17)-.01,0)),((-1.215,.525,0),(-1.17,.525,0)),.012)
def tee(x,z): # a small one like a T on a round foot
    p,n_=S.skin(x,float(L.belly_t(x,abs(z)))*(1 if z>=0 else -1)); g_=part('aerials'); tube(g_,p-n_*.006,p+n_*.010,.036,'leg',9,.032,(0,1)); q=p+n_*.062+[.012,0,0]; bar(g_,p+n_*.008,q,.012,.034,'leg',(1,0,0),.010,.024); flat(g_,[q+[-.030,0,-.012],q+[.055,0,-.012],q+[.055,0,.012],q+[-.030,0,.012]],'leg',n_); bar(g_,q-[.030,0,0],q+[.055,0,0],.024,.008,'leg',(0,1,0))
for x,z in((-5.608,.0),(-4.178,.07),(-3.008,.05)): tee(x,z)
blade('aerials',((-4.36,b0(-4.36)+.01,.10),(-4.24,b0(-4.24)+.01,.10)),((-4.27,b0(-4.3)-.075,.10),(-4.19,b0(-4.2)-.075,.10)),.009)
blade('aerials',((1.33,b0(1.33)+.01,.0),(1.72,b0(1.72)+.01,.0)),((1.38,b0(1.38)-.055,.0),(1.70,b0(1.70)-.05,.0)),.035)
p,n_=S.skin(3.79,-R_(33)); blade('aerials',(p-n_*.01-[.09,0,0],p-n_*.01+[.09,0,0]),(p+n_*.13+[.015,0,0],p+n_*.13+[.110,0,0]),.010) # a small white one on the right
def dome(n,c,up,rx,rz,h,m='white',N=14,drop=0.): # a low round cover: half lengths along the body and across, and its height
    c=A_(c,float); d=A_(up,float); d/=np.linalg.norm(d); e=A_([1.,0,0]); e-=d*(e@d); e/=np.linalg.norm(e); f=np.cross(d,e); g_=part(n,60); w=np.linspace(0,2*math.pi,N,endpoint=False); R=[[c+e*rx*k*math.cos(t)+f*rz*k*math.sin(t)*(1-drop*(.5+.5*math.cos(t))**1.5)+d*z*h for t in w] for k,z in(((1.02,-.3),(.96,.66),(.70,.97)) if rx>.1 else ((1.02,-.3),(.88,.80)))]+[[c+d*h]*N]; P=A_(R); q=P-c+d*h*.6; no=q/np.linalg.norm(q,axis=-1,keepdims=True)*A_([1,1,1]); no=no-0*d; no=(q/A_([rx,h*1.6,rz])**1); no/=np.linalg.norm(no,axis=-1,keepdims=True)
    if m=='white': grid(g_,P,no,white(P.reshape(-1,3)).reshape(P.shape[:2]+(2,)),ring=True)
    else: grid(g_,P[:-1],m=m,ref=lambda q:q-c+d*h*.6,ring=True); flat(g_,P[-2],m,d)
for x0,x1,w,h,N in L.DOMES: x=(x0+x1)/2; dome('aerials',(x,r0(x),0),(0,1,0),(x1-x0)/2,w,h,'white',N,.75 if x<-4 else 0)
for x,z in((-1.758,-.28),(-1.758,.33)): p,n_=S.skin(x,float(L.belly_t(x,abs(z)))*(1 if z>0 else -1)); p,n_=(lambda s_:(p+n_*float(L.lift(x,T.s_of(x,L.belly_t(x,abs(z))))),n_))(0); dome('aerials',p,n_,.095,.075,.030,'white',11)
p,n_=S.skin(.075,float(L.belly_t(.075,.08))); dome('beacon',p,n_,.17,.055,.045,'lens',12)
def keel(): # a long low cover along the middle of the belly, thin at both ends
    xs=A_([-1.95,-1.88,-1.72,-1.40,-.95,-.62,-.44,-.385]); wd=A_([.012,.045,.078,.105,.118,.095,.050,.012]); dp=A_([.002,.028,.050,.060,.060,.050,.028,.002]); g_=part('keel'); v=A_([-1,-.72,0,.72,1]); d=A_([-.10,.72,1,.72,-.10])
    Q=A_([[(x,float(S.skin(x,L.belly_t(x,abs(w*k)))[0][1])-h*e,w*k) for k,e in zip(v,d)] for x,w,h in zip(xs,wd,dp)]); N=np.cross(np.gradient(Q,axis=0),np.gradient(Q,axis=1)); N/=np.linalg.norm(N,axis=-1,keepdims=True); N*=np.where(N[...,1:2]<0,1,-1); q=Q.copy(); u=np.stack([T.body(q[...,0],T.s_of(q[...,0],L.belly_t(q[...,0],np.abs(q[...,2]))),1)],0)[0]; grid(g_,Q,N,T.uv(u))
keel()
def probe(x,y,sd,long): # an oval black foot, a dark stem that stands off the skin and leans forward, and a thin pipe that points ahead; the short one has no pipe
    g_=part('probes'); t=float(S.at(x,y))*sd; p,n_=S.skin(x,t); f=A_([1.,0,0])-n_*n_[0]; f/=np.linalg.norm(f); e=np.cross(n_,f); K=[p+n_*.005+f*.062*math.cos(a)+e*.038*math.sin(a) for a in np.linspace(0,2*math.pi,11)[:-1]]; flat(g_,K,'dark',n_)
    if long: q=p+n_*.118-f*.075; bar(g_,p-n_*.004,q,.018,.080,'probe',f,.013,.040); tube(g_,q+f*.024,q+[-.205,-.014,0],.0105,'probe',7,.006)
    else: q=p+n_*.070-f*.020; bar(g_,p-n_*.004,q,.020,.052,'probe',f,.016,.040); tube(g_,q+f*.016,q-f*.075,.012,'probe',6,.010)
for sd in(1,-1):
    for x,y,k in(((-6.415,-1.044,1),(-5.909,-.891,1)) if sd>0 else ((-6.408,-1.106,1),(-5.888,-.945,0))): probe(x,y,sd,k)
    x,y=-6.390,-.530; t=float(S.at(x,y))*sd; p,n_=S.skin(x,t); e=S.skin(x,t+.02)[0]-p; e/=np.linalg.norm(e); g_=part('probes'); tube(g_,p-n_*.004,p+n_*.030,.014,'leg',7,None,(0,0)); bar(g_,p+n_*.030-e*.074,p+n_*.030+e*.074,.006,.030,'leg',(1,0,0),.006,.022) # a thin white vane across the round plate
    x,y=-6.395,-.760; p,n_=S.skin(x,float(S.at(x,y))*sd); tube(g_,p-n_*.004,p+n_*.008,.020,'dark',8,None,(0,1)); bar(g_,p+n_*.006,p+n_*.058+[.030,0,0],.010,.040,'probe',(1,0,0),.006,.026) # and a dark one below it
    # the aerial on the side of the fin: a flat swept plate
    h=[float(S.fin(x,1.324)[0])-.012 for x in(5.46,5.73)]; blade('finlamp',((5.46,1.324,sd*h[0]),(5.73,1.324,sd*h[1])),((5.60,1.330,sd*(h[1]+.215)),(5.745,1.330,sd*(h[1]+.215))),.011)
    tube(part('finlamp'),(3.05,S.EY-float(S.nacelle(3.05,-1.5708))+.01,sd*S.EZ),(3.06,S.EY-float(S.nacelle(3.05,-1.5708))-.035,sd*S.EZ),.008,'steel',6,None,(0,1)) # drain under the engine
def wick(p,d,l=.13): p=A_(p,float); tube(part('wicks'),p,p+A_(d,float)/np.linalg.norm(d)*l,.0022,'steel',3,.0014,(0,0))
for sd in(1,-1):
    for z in(6.9,7.6,8.25,8.47): q=S.wing(1.,z,False); wick((q[0]-.01,q[1],sd*z),(1,-.05,0))
    for z in(2.3,2.9,3.37): q=S.tail(1.,z,False); wick((q[0]-.01,q[1],sd*z),(1,-.05,0))
for x,y in((7.655,2.03),(7.50,1.69)): wick((x,y,0),(1,-.1,0))
lo,hi=dump(W4+'/xml/pc24.ac',W4+'/xml/pc24_normals.npz',turn,'pc24')
np.savez(W4+'/xml/pc24_far.npz',q=A_(FAR)) # see far.py
open(W4+'/xml/pc24.xml','w').write('<?xml version="1.0"?>\n<PropertyList>\n'+'\n'.join(an)+'\n</PropertyList>\n')
import json; json.dump(EX,open(W4+'/xml/pc24_extra.json','w'))
