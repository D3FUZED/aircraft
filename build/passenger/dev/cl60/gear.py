# gear.py: landing gear, its doors and the hollows for it. Part of prep.py, not to run by itself.
TR,TW,AX=.343,.216,(10.124,.343,1.59) # main tyre H27x8.5-14: radius and width; the axle's middle
NR_,NWD,NA=.2285,.112,(2.144,.2285,0) # nose tyre 18x4.4
def wheel(name,x,y,z,r,w,rim,nose,out,n):
    o=ob(name,'',40); k=r-rim; h=w/2; prof=[(-h*.70,rim),(-h*.99,rim+k*.30),(-h*.93,rim+k*.72),(-h*.56,r),(h*.56,r),(h*.93,rim+k*.72),(h*.99,rim+k*.30),(h*.70,rim)]; prof=[q for i,q in enumerate(prof) if i!=(2 if out>0 else 5)] # one row less on the side of the other wheel
    A=np.linspace(0,2*math.pi,n+1); G=[[(x+q*math.cos(a),y+q*math.sin(a),z+p) for a in A] for p,q in prof]; grid(o,G,None,'tyre',inside=np.array([(x,y,z+p) for p,q in prof]),close=True,normals=False)
    u=ob(name+'hub','cl60g.png',40); d=h*.70
    for sd in(1,-1): # a dish on both sides; the holes are paint
        o_=out*sd>0; P_=((d,rim),(d*.62,rim*.93),(d*.62,rim*.45),(d*1.05,rim*.28),(d*1.05,.0)) if o_ else ((d,rim),(d*.62,rim*.93),(d*.62,.0)); at_=lambda q,p=0:Q.hub(nose,(q[0]-x)/rim,(q[1]-y)/rim)
        for lo_,A_h in(((0,3),A),((2,5),A[::2])) if o_ else(((0,3),A[::2]),): g=[[(x+q*math.cos(a),y+q*math.sin(a),z+sd*p) for a in A_h] for p,q in P_[slice(*lo_)]]; grid(u,g,at_,'steel',inside=np.array([(x,y,z)]*len(g)),close=True,normals=False) # the rim on the outside is as round as the tyre
def main(s):
    n='LR'[s<0]; m=np.array([1,1,s]); q=lambda *p:np.array(p)*m; g=ob('gear'+n,'',35); a=ob('gear%sarm'%n,'',35)
    for dz,o in((.2235,s),(-.2235,-s)): wheel('wheel'+n,AX[0],AX[1],s*(AX[2]+dz),TR,TW,.205,0,o,28)
    # one massive dark cylinder, a round joint where the side stay holds it, and at its foot a fork; from there one slim arm runs down to the axle between the wheels (n8, a4, a2)
    tube(g,q(9.77,1.22,1.55),q(9.7603,.92,1.5684),.100,'leg',14,caps=False); tube(g,q(9.7603,.93,1.568),q(9.7545,.75,1.579),.122,'leg',14); tube(g,q(9.7548,.76,1.5783),q(9.7515,.66,1.5844),.100,'leg',14,caps=False); tube(g,q(9.70,.845,1.42),q(9.70,.845,1.60),.060,'leg',10); tube(g,q(9.70,.845,1.405),q(9.70,.845,1.425),.036,'leglight',8)
    tube(g,q(9.752,.672,1.584),q(9.750,.622,1.586),.122,'leglight',14)
    for dz in(-.085,.085): box(g,q(9.752,.545,1.59+dz),.075,.085,.022,'leg') # the fork
    tube(g,q(9.742,.535,1.46),q(9.742,.535,1.72),.036,'steel',8); tube(g,q(9.86,1.185,1.58),q(9.865,1.00,1.585),.055,'leg',8)
    for A_h in([(9.655,1.17,1.60),(9.632,.92,1.655),(9.640,.70,1.66),(9.71,.56,1.70)],[(9.66,1.15,1.52),(9.622,.90,1.51),(9.635,.66,1.53),(9.72,.52,1.50)],[(9.83,1.05,1.67),(9.868,.80,1.69),(9.85,.62,1.68)]): # hoses with their yellow clamps
        for k in range(len(A_h)-1): tube(g,q(*A_h[k]),q(*A_h[k+1]),.011,'hose',5,caps=False)
        c0,c1=np.array(A_h[1]),np.array(A_h[2]); tube(g,(c0*.62+c1*.38)*m,(c0*.52+c1*.48)*m,.0135,'yellow',5,caps=False)
    tube(a,q(9.742,.535,1.59),q(10.085,.362,1.59),.062,'leg',10,.043); box(a,q(10.10,.355,1.59),.052,.050,.050,'leg') # the arm
    tube(a,q(10.00,.42,1.59),q(9.895,.80,1.587),.034,'oleo',8); tube(a,q(9.902,.76,1.587),q(9.870,1.04,1.585),.056,'leg',8); tube(a,q(AX[0],AX[1],AX[2]-.17),q(AX[0],AX[1],AX[2]+.17),.050,'leg',10)
    b=ob('gear%sbrace'%n,'',35); tube(b,BR0*m,BR1*m,.031,'leglight',8); tube(b,(BR0*.52+BR1*.48)*m,(BR0*.44+BR1*.56)*m,.044,'leg',8)
    # the plate on the leg: a piece of the wing's and the fairing's underside, flush when the gear is up
    o=ob('geardoor'+n,'cl60.png',35); w=ob('geardoor%sw'%n,'cl60w.png',35); i_=ob('geardoor%sin'%n,'',35); low=lambda x,z:min(belly(x,z),wing_low(x,z)) if z<1.45 else wing_low(x,z); xa=lambda u,z:sf(z)+.006+(sr(z)-sf(z)-.012)*u; ze=lambda x:float(np.interp(x,*zip(*EDGE)))+.004
    zt=[0,.10,.22,.34,.46,.58,.66,.72,.80,.90,1.]; us=[0,.15,.32,.47,.63,.80,1.]; cols=[]
    for u in us:
        z0=.9
        for _ in range(20): z0=ze(xa(u,z0))
        cols.append([(xa(u,z),low(xa(u,z),z),z) for z in(z0+(1.705-z0)*t for t in zt)])
    G=np.array(cols).transpose(1,0,2); xs=us; I_=G+[0,.026,0]; ctr=G.mean(1)+[0,.4,0]
    grid(o,G*m,lambda p,q_:Q.body(s,p[0],phz(p[0],min(abs(p[2]),1.36))),'white',inside=ctr*m,skip=lambda i,j:G[i+1][j][2]>1.40); grid(w,G*m,lambda p,q_:Q.wing(s,False,p[0],abs(p[2])),'white',inside=ctr*m,skip=lambda i,j:G[i+1][j][2]<=1.40)
    grid(i_,I_*m,None,'pale',inside=ctr*m,flip=True,normals=False)
    ed=[*G[0],*G[1:,-1],*G[-1][::-1][1:],*G[::-1][1:,0]]; ei=[*I_[0],*I_[1:,-1],*I_[-1][::-1][1:],*I_[::-1][1:,0]]; c=G.reshape(-1,3).mean(0)
    for k in range(len(ed)-1): i_.quad([ed[k]*m,ed[k+1]*m,ei[k+1]*m,ei[k]*m],'pale',((ed[k]+ed[k+1])/2-c)*m)
    tube(i_,q(9.72,low(9.72,1.32)+.035,1.32),q(9.74,low(9.74,1.60)+.05,1.60),.014,'leg',6)
    rb=G[0][2:]; g_=np.gradient(rb,axis=0); nx=np.stack([g_[:,2],0*g_[:,0],-g_[:,0]],1); nx/=np.linalg.norm(nx,axis=1)[:,None]; nx=nx*np.sign(-nx[:,2:3]); t0,t1=rb+[0,.004,0]-nx*.012,rb+nx*.046; t1[:,1]=[low(x,z)+.004 for x,_,z in t1] # a thick black rubber strip along the hollow edge
    for k in range(len(rb)-1):
        for h,d in((0,-1),(.018,1)): i_.quad([(v+[0,h,0])*m for v in(t0[k],t0[k+1],t1[k+1],t1[k])],'rubber',(0,d,0))
        i_.quad([(v+[0,h,0])*m for v,h in((t1[k],0),(t1[k+1],0),(t1[k+1],.018),(t1[k],.018))],'rubber',nx[k]*m)
    INFO['plate_hinge']=[float(low(9.80,1.70)),1.70]
    # the hollow above the opening
    y_=ob('mainbay','',30); w_=WELLXZ()[:-1]; cont=w_[4:]+[(SLOT[0],1.40),(SLOT[0],1.72),(SLOT[1],1.72),(SLOT[1],1.40)]+w_[:4]
    lo=[np.array([x,(low(x,z) if z<1.44 else wing_low(x,z)) if z!=1.40 else min(belly(x,z),wing_low(x,z))+0,z]) for x,z in cont]; hi=[np.array([x,min(1.20,wing_up(x,max(z,1.4))-.085),z]) for x,z in cont]; mid_=np.array([9.74,1.20,.88])
    for k in range(len(cont)): j=(k+1)%len(cont); c2=(lo[k]+lo[j])/2; y_.quad([lo[k]*m,lo[j]*m,hi[j]*m,hi[k]*m],'bay',((mid_-c2)*[1,0,1])*m); t=[hi[k]*m,hi[j]*m,mid_*m]; y_.tri(t if np.cross(t[1]-t[0],t[2]-t[0])[1]<0 else t[::-1],None,'bay')
BR0,BR1=np.array([9.70,.845,1.50]),np.array([9.58,1.06,.98]) # the folding side stay: at the leg, in the body
for s in(1,-1): main(s)
def nose():
    g=ob('gearF','',35)
    for s in(1,-1): wheel('wheelF',NA[0],NA[1],s*.146,NR_,NWD,.140,1,s,24)
    # a thick dark leg with a collar and the two steering jacks across, below it a slimmer cylinder and the bright piston; stays in front, the folding links behind (n8, a4, pp)
    tube(g,(2.050,1.27,0),(2.0908,.87,0),.088,'leg',14,caps=False); tube(g,(2.090,.88,0),(2.101,.775,0),.112,'leg',14); tube(g,(2.101,.775,0),(2.104,.745,0),.092,'leglight',14); tube(g,(2.103,.76,0),(2.120,.59,0),.066,'leg',12); tube(g,(2.119,.605,0),(2.122,.575,0),.078,'leglight',12)
    tube(g,(2.121,.59,0),(2.139,.26,0),.037,'oleo',10); tube(g,(2.144,.2285,-.10),(2.144,.2285,.10),.032,'leg',8); box(g,(2.140,.262,0),.040,.048,.045,'leg')
    for s in(1,-1):
        tube(g,(2.03,.825,s*.055),(2.03,.835,s*.205),.034,'leg',8); tube(g,(2.03,.836,s*.20),(2.03,.838,s*.225),.022,'steel',6); box(g,(2.07,.83,s*.125),.045,.050,.030,'leg')
        tube(g,(2.17,.665,s*.030),(2.335,.470,s*.022),.018,'leg',6); tube(g,(2.335,.470,s*.022),(2.170,.300,s*.032),.018,'leg',6)
        tube(g,(2.055,.88,s*.080),(1.835,1.13,s*.105),.027,'leg',8); tube(g,(1.90,1.055,s*.099),(1.955,.995,s*.093),.036,'leg',8); tube(g,(2.11,.86,s*.070),(2.175,1.17,s*.110),.022,'leg',6)
    box(g,(2.00,.70,0),.030,.050,.062,'leg'); box(g,(2.015,1.03,0),.05,.07,.10,'leg')
    for A_h in([(2.14,1.10,.060),(2.185,.86,.085),(2.165,.66,.055)],[(1.99,1.08,-.085),(1.965,.88,-.125),(2.03,.70,-.075)],[(2.13,1.05,-.09),(2.195,.84,-.075),(2.17,.64,-.04)]):
        for k in(0,1): tube(g,A_h[k],A_h[k+1],.010,'hose',5,caps=False)
        tube(g,np.array(A_h[1])*.85+np.array(A_h[2])*.15,np.array(A_h[1])*.75+np.array(A_h[2])*.25,.012,'yellow',5,caps=False)
    # front doors: the inside
    for s,n in((1,'L'),(-1,'R')): inner('geardoorF%sin'%n,'geardoorF'+n,.022,'pale')
    # the plate behind the leg: made closed, flush with the skin
    x0,x1=NOSE[1]+.006,NOSE[2]-.006; zz=np.linspace(-NZ[1]+.005,NZ[1]-.005,5); xs=np.linspace(x0,x1,4); G=np.array([[(x,belly(x,abs(z)),z) for z in zz] for x in xs]); o=ob('geardoorFC','cl60.png',35); i_=ob('geardoorFCin','',35)
    for s in(1,-1): grid(o,G[:,2:] if s>0 else G[:,:3],lambda p,q,s=s:Q.body(s,p[0],phz(p[0],abs(p[2]))),'white',inside=np.array([2.1,1.6,0]))
    I_=G+[0,.022,0]; grid(i_,I_,None,'pale',inside=np.array([2.1,1.6,0]),flip=True,normals=False); [i_.quad([(x-.012,belly(x,.09)+.024,-.12),(x+.012,belly(x,.09)+.024,-.12),(x+.012,belly(x,.09)+.024,.12),(x-.012,belly(x,.09)+.024,.12)],'frame',(0,1,0)) for x in(1.75,1.84,1.93,2.02)]; ed=[*G[0],*G[1:,-1],*G[-1][::-1][1:],*G[::-1][1:,0]]; ei=[*I_[0],*I_[1:,-1],*I_[-1][::-1][1:],*I_[::-1][1:,0]]
    for k in range(len(ed)-1): i_.quad([ed[k],ed[k+1],ei[k+1],ei[k]],'pale',(ed[k]+ed[k+1])/2-G.reshape(-1,3).mean(0))
    y_=ob('nosebay','',30); X=[NOSE[0],.85,1.1,1.3,1.42,1.54,NOSE[1]]; L=[(x,ND(x)) for x in X]+[(NOSE[1],NZ[1]),(NOSE[2],NZ[1])]; L+=[(x,-z) for x,z in L[::-1]]; lo=[np.array([x,belly(x,abs(z)),z]) for x,z in L]; hi=[p*[1,0,1]+[0,1.62,0] for p in lo]; c=np.array([1.5,1.62,0])
    for k in range(len(L)): j=(k+1)%len(L); y_.quad([lo[k],lo[j],hi[j],hi[k]],'bay',(c-(lo[k]+lo[j])/2)*[1,0,1]+[1e-6,0,1e-6]); t=[hi[k],hi[j],c]; y_.tri(t if np.cross(t[1]-t[0],t[2]-t[0])[1]<0 else t[::-1],None,'bay')
nose()
