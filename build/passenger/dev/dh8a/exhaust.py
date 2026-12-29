# exhaust.py: part of prep.py. The rear end of an engine's cover, made new: a flat plate of bare metal across its top, the long open end of the exhaust pipe with its burnt rim, and the round end below it.
# Laid over photos of C-GCFK from the left, from the front right and from the front left, and over a sharp one of a sister aircraft. S metres behind the nose, H metres above the ground, as in REPORT.md
import numpy as np,math
from scipy.interpolate import PchipInterpolator as Pch
ZC=3.9547
rimH=lambda S:3.37-.57*(S-11.1)/1.4-.22*((S-11.1)/1.4)*(1-(S-11.1)/1.4)-(.02 if S>12.45 else 0) # the open end from the side: steep first, then flatter
RIM=[(11.10,.0),(11.10,.12),(11.10,.225),(11.14,.246),(11.32,.250),(11.60,.250),(11.88,.246),(12.10,.228),(12.27,.193),(12.40,.140),(12.475,.075),(12.50,.0)] # and from above: a straight front edge, a round rear end
W_=Pch([10.5,11.0,11.63,11.9,12.15,12.36,12.5,12.6,12.67,12.705],[.392,.394,.384,.366,.332,.282,.228,.168,.100,.0]) # half its width
HB=Pch([10.9,11.48,11.63,11.96,12.2,12.43,12.56,12.66,12.705],[1.96,2.02,2.045,2.135,2.225,2.335,2.420,2.505,2.575]) # its lowest line
HT=Pch([12.5,12.56,12.63,12.68,12.705],[2.775,2.755,2.705,2.640,2.575]) # its highest line behind the opening
HM=Pch([10.5,11.63,12.1,12.5,12.705],[2.50,2.50,2.53,2.56,2.575]) # where it is widest
def edge(S): # half the width of the opening
    q=[(s,z) for s,z in RIM[2:]]; return float(np.interp(S,[a for a,b in q],[b for a,b in q]))
ROWS=[10.36,10.50,10.72,10.95,11.10,11.14,11.32,11.63,11.88,12.10,12.27,12.40,12.475,12.50,12.56,12.63,12.68]
def build(add,old,s): # add(name, triangle, picture place or None, material); old(S,H,side): half width of the source's cover there; s: 1 left, -1 right engine
    side=[]; low=2.284
    for q in(1,-1): # both flanks of the engine
        R=[]
        for S in ROWS:
            w=float(W_(S)); hm=float(HM(S)); first=S<10.6
            if S<11.10: zr,hr=.235,3.352+.018*(S-10.5)/.6
            elif S<12.5: zr,hr=edge(S),rimH(S)
            else: zr,hr=.0,float(HT(S))
            if first: # these two lie in the source's skin
                L=[(.235,hr if S>10.4 else 3.20)]+[(max(old(S,h,q)-.003,.372 if 3.0<h<3.15 else 0),h) for h in((3.24,3.10,2.98,2.80,2.50) if S>10.4 else (3.18,3.10,2.98,2.80,2.50))] # at 3.10 the ray runs inside the wing: there it goes on as wide as just below
            else:
                hc=hm+.50*(hr-hm); L=[((1-t)**2*zr+2*t*(1-t)*w+t*t*w,(1-t)**2*hr+2*t*(1-t)*hc+t*t*hm) for t in(0,.18,.38,.58,.78,1)]
            hb=float(HB(S)) if S>11.62 else None
            if hb is None: L+=[(old(S,low,q)-.001,low)]*6 if S>10.6 else [(old(S,low,q)-.003,low)]*6
            elif S==11.63: e=.371 if q>0 else .401; L+=[(e-.003-d,h) for d,h in((0,2.284),(0,2.115),(.011,2.081),(.042,2.054),(.084,2.044))]+[(0,2.044)] # the wheel doors end here: their own outline, 3 mm inside it
            else:
                p=float(np.interp(S,[11.63,12.1,12.35,12.6],[4.6,3.3,2.6,2.0])); L+=[(w*max(0,math.cos(a))**(2/p),hm-(hm-hb)*math.sin(a)**(2/p)) for a in(.34,.62,.86,1.08,1.30,math.pi/2)]
            R.append([np.array([S-7.675,h-1.86,s*ZC+q*s*z]) for z,h in L])
        side.append(R)
    c=np.array([12.705-7.675,2.575-1.86,s*ZC])
    def quad(n,a,b,d,e,ref,mat='white',pic=None):
        P=[a,b,d,e]; nn=np.cross(d-a,e-b); 
        if nn@ref<0: P=P[::-1]; pic=pic[::-1] if pic else None
        for t in((0,1,2),(0,2,3)):
            T=np.array([P[i] for i in t])
            if np.linalg.norm(np.cross(T[1]-T[0],T[2]-T[0]))>1e-7: add(n,T,[pic[i] for i in t] if pic else None,mat)
    out=lambda p:np.array([0,p[1]-(2.5-1.86),p[2]-s*ZC])
    for R in side:
        for i in range(len(R)-1):
            for j in range(len(R[0])-1):
                if j>=6 and ROWS[i]<11.62: continue # the doors of the wheels are there
                a,b,d,e=R[i][j],R[i][j+1],R[i+1][j+1],R[i+1][j]; m=(a+b+d+e)/4; quad('nacelle',a,b,d,e,out(m)+[.3 if ROWS[i]>12.4 else 0,0,0])
        for j in range(len(R[0])-1): m=(R[-1][j]+R[-1][j+1])/2; quad('nacelle',R[-1][j],R[-1][j+1],c,c,np.array([1.,0,0])+out(m)*.2)
        # the step from the plate down to the doors' upper edge at S 11.63 is closed by the skin itself; where the lower half begins, its front edge stands inside the doors
    A,B=side; up=np.array([0,1.,0])
    quad('nacelle',B[0][0],A[0][0],A[1][0],B[1][0],up)
    for i in range(1,4): # the plate: bare metal with rows of rivets
        u=[(ROWS[k]-10.50)/.60 for k in(i,i+1)]; quad('stack',B[i][0],A[i][0],A[i+1][0],B[i+1][0],up,'small',[('plate',u[0],0),('plate',u[0],1),('plate',u[1],1),('plate',u[1],0)])
    pt=lambda S,z,q,dh=0,dz=0,ds=0:np.array([S+ds-7.675,rimH(S)-1.86+dh,s*ZC+q*s*max(0,z+dz)])
    n_=len(RIM)
    for q in(1,-1): # the rim, from the middle of its front edge round to the middle of its rear end: a band that lies on the cover, its crest, and the pipe inside
        L=[]
        for k,(S,z) in enumerate(RIM):
            f=min(1,max(0,(S-11.10)/.05)); g=max(0,(S-12.27)/.23); lip=.010+.030*g; back=.055*g
            o=pt(S,z,q,-.050*f*(1-.4*g)+.004,(.026*f*(1-g)+.006*f)*(z>0),.045*g); cr=pt(S,z,q,lip,.004*f*(z>0),back); i1=pt(S,z,q,lip-.012,-.022*(f if z>.03 else 0),(.020 if S<11.12 else 0)+back-.03*g); i2=pt(S,z,q,-.13+.05*g,-.055*(1 if z>.08 else 0),(.10 if S<11.12 else 0)-.10*g); L.append((o,cr,i1,i2,(S-11.1)/1.4))
        for k in range(n_-1):
            (o0,c0,a0,b0,u0),(o1,c1,a1,b1,u1)=L[k],L[k+1]; m=np.array([11.75-7.675,2.6-1.86,s*ZC]); u0,u1=(max(0,u0),max(0,u1)); uu=lambda v:[('burn',u0,v[0]),('burn',u0,v[1]),('burn',u1,v[1]),('burn',u1,v[0])]
            if RIM[k][0]>=11.10 and RIM[k+1][0]>11.10: quad('stack',o0,c0,c1,o1,(o0+c0+c1+o1)/4-m,'small',uu((.0,.45)))
            quad('stack',c0,a0,a1,c1,up,'small',uu((.45,.60))); mid=np.array([11.8-7.675,(a0[1]+b0[1])/2,s*ZC]); w=(a0+a1+b1+b0)/4; quad('stack',a0,b0,b1,a1,mid-w+up*.05,'small',uu((.62,1.)))
        F=[b for *_,b,u in L]; mid=np.array([11.92-7.675,2.36-1.86,s*ZC]) # deep, with steep walls: a flat floor shines grey wherever the sun is
        for k in range(n_-1): quad('stack',F[k],F[k+1],mid,mid,up,'pit')
