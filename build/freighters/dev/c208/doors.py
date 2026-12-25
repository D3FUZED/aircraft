# door outlines in the model's own metres: x back (already stretched), z up; ground is z = -1.38, nose tip x = -6.328
import math
GR,NOSE=-1.38,-6.328
def rnd(P,r): # round the corners listed with a radius
    out=[]; n=len(P)
    for i,(x,z) in enumerate(P):
        q=r[i] if isinstance(r,(list,tuple)) else r
        if not q: out.append((x,z)); continue
        a,b=P[i-1],P[(i+1)%n]; da=math.hypot(a[0]-x,a[1]-z); db=math.hypot(b[0]-x,b[1]-z); pa=(x+(a[0]-x)*q/da,z+(a[1]-z)*q/da); pb=(x+(b[0]-x)*q/db,z+(b[1]-z)*q/db)
        m=((pa[0]+pb[0])/2,(pa[1]+pb[1])/2); m=(m[0]+(x-m[0])*.41,m[1]+(z-m[1])*.41); out+=[pa,m,pb]
    return out
box=lambda x0,x1,z0,z1:[(x0,z0),(x1,z0),(x1,z1),(x0,z1)]
SILL,MID,TOP=-.165,.42,1.105 # cargo door: 1.26 m wide, 1.27 m high, sill 1.215 m above the ground, two parts
crew=rnd([(-3.235,.055),(-2.478,.055),(-2.478,1.085),(-2.785,1.085),(-3.235,.735)],[.05,.05,.05,.04,.03])
D={'M1':(-1,rnd(box(-.07,1.19,MID,TOP),[0,0,.06,.06])),'C1':(-1,rnd(box(-.07,1.19,SILL,MID),[.05,.05,0,0])),'L1':(-1,crew),'R1':(1,crew),
   'C2':(-1,rnd(box(-3.12,-2.42,-.70,-.35),.05)),'C3':(-1,rnd(box(-.58,.12,-.70,-.35),.05))}
CLOSED=[rnd(box(-2.24,-1.62,-.71,-.35),.05),rnd(box(.74,1.40,-.62,-.35),.05)] # the other two pod doors are only painted
WINDOW=rnd([(-3.145,.665),(-2.565,.645),(-2.565,.975),(-2.735,1.03),(-2.90,.93)],[.045,.05,.05,.04,.05])
poly=lambda P:[[round(x-NOSE,4),round(z-GR,4)] for x,z in P]
