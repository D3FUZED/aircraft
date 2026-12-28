# doors.py (run by prep.py): places of the doors, holds and seals, and cfg/<id>.json out of them. Places: our notes (middle of each door behind the nose), sills chosen between the maker's lowest and highest.
DM=dict(M1=48.26,C1=13.34,C2=50.67,C3=54.28,L1=9.50) if F else dict(M1=44.70,C1=13.34,C2=45.09,C3=48.69,L1=9.50)
SI=dict(C1=2.95,C2=3.06,C3=3.25) if F else dict(C1=3.01,C2=3.06,C3=3.28)
ab_=lambda m,w:[round(m-w/2,3),round(m+w/2,3)]
CUTS={'L1':dict(side=-1,z=ab_(DM['L1'],1.07),y=[FLOOR,FLOOR+1.93],kind='slide',r=.17,line=0,move=dict(out=.45,fwd=1.3)),
 'M1':dict(side=-1,z=ab_(DM['M1'],3.40),y=[FLOOR,FLOOR+3.17],kind='main',r=.12,line=0,move=dict(axis='z',angle=76)),
 'C1':dict(side=1,z=ab_(DM['C1'],2.64),y=[SI['C1'],SI['C1']+1.68],kind='cargo',r=.12,line=0,move=dict(axis='z',angle=125,pivot='top')),
 'C2':dict(side=1,z=ab_(DM['C2'],2.64),y=[SI['C2'],SI['C2']+1.68],kind='cargo',r=.12,line=0,move=dict(axis='z',angle=125,pivot='top')),
 'C3':dict(side=1,z=ab_(DM['C3'],1.12),y=[SI['C3'],SI['C3']+1.24],kind='cargo',r=.10,line=0,move=dict(axis='z',angle=125,pivot='top'))}
# ---- holds: cross sections [half width, height, metres behind the nose] from floor to ceiling, never nearer than `gap` to the skin
def sec(s,H_,nom,gap=.15,slant=None): return [[round(max(.25,min(n_,side(slant(h) if slant else s,h)-gap)),3),round(h,3),round(slant(h) if slant else s,3)] for h,n_ in zip(H_,nom)]
la=lambda s:float(later(s)); H1=[FLOOR,5.7,6.4,7.05,7.45,7.63]; N1_=[3.09,3.11,3.0,2.74,2.3,1.80]; H2=[FLOOR,5.7,6.4,7.2,7.9,round(FLOOR+3.10,2)]; N2_=[3.09,3.11,3.0,2.66,2.12,1.80]; ST_=17.4
SM=[[[round(w,3),round(h,3),round(SL_(h)+.012,3)] for w,h in zip([1.78,1.82,1.72,1.50,1.36,1.26],[FLOOR,5.75,6.4,7.05,7.36,7.63])]]+[sec(s,H1,N1_,.17) for s in(5.35,6.2,7.4,9.,11.,13.5,ST_)]+[sec(s,H2,N2_) for s in(ST_,20.,la(30.),CUTS['M1']['z'][0]-.4,CUTS['M1']['z'][1]+.4,la(48.),la(50.),la(52.),la(54.),la(55.9))]
def low(s0,s1,f,ex): # a lower hold between two stations
    H_=[f,f+.30,f+.70,f+1.15,4.76]; nom=[2.05,2.38,2.68,2.92,3.05]; return [sec(s,H_,nom,.13) for s in sorted({s0,s1,*ex})]
C1E=21.7 if not F else 25.95; C1S=low(8.95,C1E,SI['C1'],(10.,11.2,12.6,14.8,18.,20.7)); C2S=low(la(36.1),la(47.4),SI['C2'],(la(39.5),CUTS['C2']['z'][0]-.1,CUTS['C2']['z'][1]+.1,la(47.)))
CUTS['M1']['deck']=dict(sections=SM,open=1,tracks=[-2.62,-1.9,-1.2,-.42,.42,1.2,1.9,2.62],lamps=[[5.6,ST_-.3,.95,7.62],[ST_+.4,la(54.),1.0,FLOOR+3.09]],wall=[206,206,198],floor=[104,107,110],track=[176,180,184])
CUTS['C1']['deck']=dict(sections=C1S,tracks=[-1.55,-.5,.5,1.55],lamps=[[9.4,C1E-.4,.9,4.75]],wall=[196,197,190],floor=[96,99,102]); CUTS['C2']['deck']=dict(sections=C2S,tracks=[-1.55,-.5,.5,1.55],lamps=[[la(36.6),la(46.8),.9,4.75]],wall=[196,197,190],floor=[96,99,102])
# ---- a dark seal behind the joint of every door: closed doors show a quiet line there and never daylight
def outline_(x0,x1,z0,z1,r,g,n=3): # rounded rectangle, grown by g; along the long sides points every .25 m
    r=max(.01,r+g); x0-=g; x1+=g; z0-=g; z1+=g; P_=[]
    for cx,cz,a in((x1-r,z1-r,0),(x0+r,z1-r,90),(x0+r,z0+r,180),(x1-r,z0+r,270)): P_+=[(cx+r*math.cos(math.radians(a+90*i/n)),cz+r*math.sin(math.radians(a+90*i/n))) for i in range(n+1)]
    Q=[]
    for i in range(len(P_)): a,b=A(P_[i]),A(P_[(i+1)%len(P_)]); k=max(1,int(np.linalg.norm(b-a)/.28)) if i%(n+1)==n else 1; Q+=[a+(b-a)*j/k for j in range(k)]
    return Q
for d,c in CUTS.items():
    s=c['side']; a=outline_(*c['z'],*c['y'],c['r'],.035); b=outline_(*c['z'],*c['y'],c['r'],-.012); sk=lambda q:(q[0],s*(side(q[0],q[1])-.035),q[1])
    for i in range(len(a)): j=(i+1)%len(a); f=[sk(a[i]),sk(a[j]),sk(b[j]),sk(b[i])]; face('Seals',f,(f[0][0],s*20,f[0][2]),3)
json.dump(dict(bodies=[dict(file=f'xml/{T}.ac',xml=[f'xml/{T}.xml'])],main=['hull.png'],textures={k:None for k in('hull.png','fair.png','wing.png','tip.png','stab.png','fin.png','cowl.png','pylon.png','fan.png')},doors=dict(N1=dict(parts='^N1$',kind='main',xml=['door-N1$',1],open=1)),cuts=CUTS,cutfrom='^Hull$',
 drop='^$',gear='^(Wing|Body|Nose)(Leg|Bogie|Brace)|^Brace',glass='^Glass$',metal='^$',dark='^$',low={'hull.png':[29.0 if not F else 26.8,28.5],'fin.png':[27,26],'wing.png':[17,17],'stab.png':[18,18],'tip.png':[30,30],'cowl.png':[32,32],'fair.png':[22,18],'pylon.png':[16,18],'fan.png':[34,34]},
 real=[70.67,64.44] if not F else [76.25,68.40],normals=f'xml/{T}_normals.npz',crease=38,keep='^Glass$|Lip$|LipIn$|Cowl$|^RootLamp$|^Beacon$|^Aerial$|^WingRoot$|^Fairing$',need=1,liveries={'Default':{},'Cargolux':{}}),open(W4+f'/cfg/{T}.json','w'),indent=1)
le_=lambda y:[y,float(ext(LE,y)),float(ext(ZL,y)+dz(y))]
json.dump(dict(floor=FLOOR,finfoot=[float(FNV[1][1][0,0]),float(FNV[1][0][-1,0])],winglet=[48.95,6.25],beacons=[[BE[0],1],[BE[1],0]],lamp=dict(nav=le_(33.3 if F else 30.9),strobe=le_(33.75 if F else 31.2)),rootlamps=[[le_(y)[0],le_(y)[2]] for y in(3.62,4.02)],tailmid=float(cx[2]),winglamp=21.,flaps=dict(flap=[[a,b,r,r] for a,b,r,_,_ in FLAPS],flapdeep=[[c,d] for _,_,_,c,d in FLAPS],slat=[[4.6,10.2],[13.2,19.4],[22.3,30.6]] if not F else [[4.6,10.6],[13.4,19.8],[22.6,31.]],aileron=[[9.55,12.2,.75],[21.4,27.6,.77]] if not F else [[9.65,12.1,.75],[21.9,28.4,.77]],spoiler=[[4.,9.2,2],[12.6,21.,4]]),logo=float(ext(SL,3.4))+2.,cuts={k:{a:b for a,b in v.items() if a!='deck'} for k,v in CUTS.items()},n1=[HX,HZ,KB,K],eng=[[float(x) for x in e] for e in ENG],cowl=[[float(x) for x in q] for q in cowl],core=[[float(x) for x in q] for q in core],F=bool(F),plug=PLUG,TOP=TOP,le=[list(map(float,q)) for q in LE],te=[list(map(float,q)) for q in TE],zl=[list(map(float,q)) for q in ZL],sl=[list(map(float,q)) for q in SL],st=[list(map(float,q)) for q in ST],len=float(LEN),mw=MW,nw=NW,wg=WG,bg=BG,bay=[B0,B1,B2,BY0,BY1],nbay=[NX0,NX1,NX2,NY,NY2],windows=W3,fin=[[float(zz(h)),float(finle(h)+dx),float(finte(h)+dx)] for h in FH]),open(HERE+'/shape.json','w'),indent=1)
