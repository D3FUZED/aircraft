# extras.py: the stairs of the passenger door, aerials and other small parts. Part of prep.py, not to run by itself.
HY=DOOR[2]; HZ=float(B.S(4.705,np.array([float(phi(4.705,HY))]))[1][0]); TURN=159 # the hinge of the stairs: height, distance from the middle; degrees that it turns
def shut(z,y): # a place of the open stairs -> where it is while the door is closed
    a=D2(TURN); dz,dy=z-HZ,y-HY; return HZ+dz*math.cos(a)-dy*math.sin(a),HY+dz*math.sin(a)+dy*math.cos(a)
def sp(x,z,y): q=shut(z,y); return np.array([x,q[1],q[0]])
def prism(o,x0,x1,L,mat,edge=None): # a flat shape in (z,y) of the open stairs, made x1-x0 thick
    c=np.mean(L,0); n=len(L)
    for i in range(n): a,b=L[i],L[(i+1)%n]; m=((a[0]+b[0])/2-c[0],(a[1]+b[1])/2-c[1]); o.quad([sp(x0,*a),sp(x1,*a),sp(x1,*b),sp(x0,*b)],edge or mat,sp(0,HZ+m[0],HY+m[1])-sp(0,HZ,HY))
    for x,d in((x0,-1),(x1,1)):
        for i in range(1,n-1): t=[sp(x,*L[0]),sp(x,*L[i]),sp(x,*L[i+1])]; o.tri(t if np.cross(t[1]-t[0],t[2]-t[0])[0]*d>0 else t[::-1],None,mat)
def stairs():
    o=ob('doorL1steps','',30); XM=(DOOR[0]+DOOR[1])/2; w=.33; a=D2(-TURN); C=(HZ+(0-HZ)*math.cos(a)-(B.YM-HY)*math.sin(a),HY+(0-HZ)*math.sin(a)+(B.YM-HY)*math.cos(a)) # the middle of the body, turned with the door
    INFO['stairs']=dict(hinge=[HY,HZ],middle=C); ri=B.R-.082; edge=lambda z:C[1]-math.sqrt(max(0,ri*ri-(z-C[0])**2))
    top_=lambda z:np.interp(z,[HZ+.10,2.50],[HY-.05,.25]); zs=np.linspace(HZ+.10,2.50,7); L=[(z,top_(z)) for z in zs]+[(z,max(edge(z),0)) for z in zs[::-1] if edge(z)<top_(z)-.02]
    for x in(XM-w,XM+w): prism(o,x-.016,x+.016,L,'pale')
    for k in range(6): y=.275+.229*k; z=np.interp(y,[.25,HY-.05],[2.50,HZ+.10])-.03; prism(o,XM-w+.016,XM+w-.016,[(z-.13,y),(z+.115,y),(z+.115,y+.032),(z-.13,y+.032)],'step','pale'); prism(o,XM-w+.016,XM+w-.016,[(z-.128,y+.03),(z-.118,y+.03),(z-.118,y+.20),(z-.128,y+.20)],'pale') if k<5 else 0
    r=ob('railL1','',30)
    for x in(XM-w-.045,XM+w+.045): tube(r,sp(x,2.32,.34),sp(x,2.30,.98),.012,'steel',6); tube(r,sp(x,2.30,.98),sp(x,1.20,2.18),.012,'steel',6); tube(r,sp(x,1.80,.80),sp(x,1.78,1.55),.009,'steel',5)
    INFO['rail']=shut(2.32,.34)
stairs()
def blade(o,xa,xb,ya,xc,xd,yb,z=0,t=.016,mat='white'): # a swept blade: foot from xa to xb at ya, tip from xc to xd at yb
    f=[(xa,ya),(xb,ya),(xd,yb),(xc,yb)]; mid=[((xa*.6+xb*.4),ya),((xc*.6+xd*.4),yb)]
    for s in(1,-1):
        m=[np.array([*mid[0],z+s*t]),np.array([*mid[1],z+s*t*.6])]; e=[np.array([*p,z]) for p in f]; n=(-.3,0,s); o.quad([e[0],m[0],m[1],e[3]],mat,n); o.quad([m[0],e[1],e[2],m[1]],mat,(.3,0,s)); o.tri([e[3],m[1],e[2]] if (yb-ya)*s<0 else [e[2],m[1],e[3]],None,mat)
A_=ob('aerials','',30); blade(A_,5.36,5.58,3.575,5.565,5.70,3.89); blade(A_,10.25,10.47,3.575,10.47,10.605,3.89); blade(A_,6.60,6.73,3.578,6.675,6.735,3.632,0,.010); blade(A_,5.29,5.53,.905,5.61,5.74,.60)
def loft(o,R,mat): # a solid through rows of four corners
    c=np.mean(np.concatenate(R),0)
    for a_,b_ in zip(R,R[1:]):
        m=(sum(a_)+sum(b_))/8
        for i in range(4): j=(i+1)%4; o.quad([a_[i],a_[j],b_[j],b_[i]],mat,(a_[i]+a_[j]+b_[i]+b_[j])/4-m)
    e=R[-1]; o.quad(list(e),mat,sum(e)/4-c)
loft(A_,[[np.array(p) for p in((x0,y0,w),(x1,y1,w*.7),(x1,y1,-w*.7),(x0,y0,-w))] for x0,y0,x1,y1,w in((16.38,1.585,16.62,1.64,.060),(16.50,1.548,16.67,1.575,.046),(16.60,1.522,16.74,1.530,.024))],'pale') # a bent hook like a leaf under the tail (pp, a2, a4)
def pad(o,x,l,w,h): # a rounded pad on the roof, like a flat drop
    P_=[[(x+l*k*(math.cos(a)*.5+.05*math.cos(2*a)),float(B.top(x+l*k*.5*math.cos(a)))-(w*k*math.sin(a))**2/2.7+q,w*k*math.sin(a)*(1-.28*math.cos(a))) for a in np.linspace(0,2*math.pi,11)] for k,q in((1,-.006),(.78,h*.75),(.0,h))]; grid(o,P_,None,'white',inside=np.array([x,3.4,0]),close=True,normals=False)
pad(A_,3.99,.30,.10,.022); pad(A_,4.94,.30,.085,.020); pad(A_,3.60,.14,.05,.014)
def cover(x,rx,d=.042): # a flat round aerial cover on the belly
    P_=[[(x+rx*k*math.cos(a),float(belly(x+rx*k*math.cos(a),abs(rx*k*math.sin(a))))-h,rx*k*math.sin(a)) for a in np.linspace(0,2*math.pi,17)] for k,h in((1,-.004),(.86,d*.72),(.0,d))]; grid(A_,P_,None,'white',inside=np.array([x,1.5,0]),close=True,normals=False)
cover(4.00,.26,.045); cover(4.58,.13,.030) # n8, a4, b4
y_=float(belly(2.87,.25)); box(A_,(2.87,y_-.035,.25),.035,.045,.008,'white'); box(A_,(2.87,y_-.082,.25),.030,.006,.055,'white') # a small T aerial
for x,z in((1.17,.25),(1.17,-.25),(.51,0)): y_=float(belly(x,abs(z))); tube(A_,(x-.012,y_+.01,z),(x+.004,y_-.030,z),.015,'dark',6,.012); box(A_,(x+.040,y_-.012,z),.022,.010,.010,'steel') # drains with a small scoop under the chin (n8)
bc=ob('beacons','',40); lathe(bc,[(0,.054),(.018,.052),(.033,.040),(.041,.018),(.042,.002)],(7.34,3.580,0),10,mat='red',axis=(0,1,0),up=(1,0,0),normals=False); yb=float(belly(12.0,0)); lathe(bc,[(-.01,.040),(.030,.038),(.052,.026),(.058,.003)],(12.0,yb,0),8,mat='darkred',axis=(0,-1,0),up=(1,0,0),normals=False)
def onskin(x,y,s=1): p=float(phi(x,y)); return B.P(np.array([x]),np.array([p]))[0]*[1,1,s],B.N(np.array([x]),np.array([p]))[0]*[1,1,s]
for s in(1,-1):
    p,n=onskin(1.82,2.00,s); f_=np.array([1.,0,0]); f_=unit(f_-n*(f_@n)); u_=np.cross(n,f_); box(A_,p+n*.032,.034,.040,.009,'probe',[f_,n,u_]); tube(A_,p+n*.070+f_*.055,p+n*.074-f_*.060,.015,'probe',7,.013); tube(A_,p+n*.074-f_*.060,p+n*.076-f_*.105,.013,'probe',7,.005,caps=False) # pitot tube: a T of a short flat mast and a tube along the flow (n8, a1, a4)
    p,n=onskin(3.35,2.53,s); tube(A_,p-n*.01,p+n*.028,.024,'probe',6); tube(A_,p+n*.030+[.02,0,0],p+n*.033-[.10,.006,0],.009,'probe',5) # vane
    p,n=onskin(3.65,1.92,s); tube(A_,p-n*.01,p+n*.006,.030,'probe',8); q_=np.array([.62,.78,0]); q_=unit(q_-n*(q_@n)); tube(A_,p-n*.01,p+n*.050,.014,'probe',6); tube(A_,p+n*.050+q_*.030,p+n*.052-q_*.065,.012,'probe',6,.009); tube(A_,p+n*.050+q_*.028-[.030,0,0],p+n*.050+q_*.028+[.040,0,0],.010,'probe',5) # dark probe like a T (a1, a2, a4)
    p,n=onskin(.60,1.70,s); tube(A_,p-n*.01,p+n*.030,.022,'dark',8,.018); tube(A_,p+n*.022,p+n*.020+[.070,0,0],.011,'probe',5,.007) # temperature probe at the edge of the radome
# cabin windows: loose panes; the pipeline paints them on the skin (410 x 255 mm on the 605 and 650)
pn=ob('CabinPane','',30)
for s in(1,-1):
    for x in WX[1 if s>0 else 0:]: pn.quad([(x-.1275,2.445,s*1.42),(x+.1275,2.445,s*1.42),(x+.1275,2.855,s*1.42),(x-.1275,2.855,s*1.42)],'glass',(0,0,s))
INFO['windows']=WX
# the lamp at the very end of the tail
lathe(A_,[(19.03,.050),(19.12,.046),(19.215,.038),(19.25,.026),(19.268,.003)],(0,2.545,0),9,mat='pale',normals=False)
