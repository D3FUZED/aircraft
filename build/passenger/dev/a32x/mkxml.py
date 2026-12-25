# mkxml.py: writes xml/a320.xml, for the whole A320 family.
# 1. the gear and gear door movements of the A320 family model as they are; 2. the folding braces (FlightGear "locked-track", which moves.py cannot read)
# worked out as ordinary turns with curves.
import sys,os,re,json,math; W=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0,W)
import numpy as np, moves
SRC='/work/originals/legoboyvdlp/a320-family/Models/Fuselage/fuselage.xml'
s=re.sub(r'<!--.*?-->','',open(SRC,encoding='latin-1').read(),flags=re.S); AN=moves.read(SRC)
def T(p): # turn of the leg (4x4, FlightGear metres) at a retraction value, from the source file
    def one(a,v):
        M=np.eye(4); R=moves.rot(a['axis'],v); c=np.array(a['cen']); M[:3,:3]=R; M[:3,3]=c-R@c; return M
    r={}
    for k,n in (('N','NLGFitting'),('L','MLGFittingL'),('R','MLGFittingR')):
        a=[a for a in AN if a['k']=='r' and n in a['names'] and 'position-norm' in a['prop']]; assert len(a)==1,(n,len(a)); r[k]=one(a[0],moves.value(a[0],p))
    return r
P=np.linspace(.2,.8,31)[::-1] # 1 = down
ap=lambda M,p:M[:3,:3]@np.array(p)+M[:3,3]
unit=lambda v:v/np.linalg.norm(v)
def frame(d,n): d=unit(d); n=unit(n-d*np.dot(n,d)); return np.stack([d,n,np.cross(d,n)],1)
def minrot(a,b):
    a,b=unit(a),unit(b); v=np.cross(a,b); c=np.dot(a,b); K=np.array([[0,-v[2],v[1]],[v[2],0,-v[0]],[-v[1],v[0],0]]); return np.eye(3)+K+K@K/(1+c)
def twobar(A,E0,B,n0,way): # A(p), B(p): ends; E0: joint when down; way: side to which the joint goes. returns the movement of both bars
    A0,B0=A[0],B[0]; l1,l2=np.linalg.norm(E0-A0),np.linalg.norm(B0-E0); n0=np.array(n0,float); R1=[];R2=[];Q=np.eye(3); last=B0-A0
    for a,b in zip(A,B):
        d=b-a; Q=minrot(last,d)@Q; last=d; n=unit(Q@n0-unit(d)*np.dot(Q@n0,unit(d))); L=np.linalg.norm(d); sm=''
        L=min(L,l1+l2-1e-6); x=(L*L+l1*l1-l2*l2)/(2*L); h=math.sqrt(max(0,l1*l1-x*x)); e=a+unit(d)*x+np.cross(n,unit(d))*h*way
        for R,o,f0,f in ((R1,A0,frame(E0-A0,n0),frame(e-a,n)),(R2,B0,frame(B0-E0,n0),frame(b-e,n))):
            M=np.eye(4); q=f@f0.T; M[:3,:3]=q; p1=a if R is R1 else b; M[:3,3]=p1-q@o; R.append(M)
    # the joint is not exactly on the solved place at the start (model tolerance): the first pose counts as zero
    i1,i2=np.linalg.inv(R1[0]),np.linalg.inv(R2[0]); return [m@i1 for m in R1],[m@i2 for m in R2]
def emit(names,prop,c,Ms): # translate x,y,z, then turn about z,y,x round c
    c=np.array(c); t=[];r=[]; pr=np.zeros(3)
    for M in Ms:
        t.append(ap(M,c)-c); R=M[:3,:3]; y=-math.asin(max(-1,min(1,R[2,0]))); e=np.degrees([math.atan2(R[2,1],R[2,2]),y,math.atan2(R[1,0],R[0,0])]); 
        e=np.array([v+360*round((q-v)/360) for v,q in zip(e,pr)]); pr=e; r.append(e)
    t,r=np.array(t),np.array(r); o=''; on=''.join(f'<object-name>{n}</object-name>' for n in names)
    ent=lambda v,k:'<interpolation>'+''.join(f'<entry><ind>{p:.4f}</ind><dep>{x:.{k}f}</dep></entry>' for p,x in sorted(zip(P,v)))+'</interpolation>'
    ax=lambda i:'<axis>'+''.join(f'<{q}>{int(i==j)}</{q}>' for j,q in enumerate('xyz'))+'</axis>'
    for i in range(3):
        if np.abs(t[:,i]).max()>.003: o+=f'<animation><type>translate</type>{on}<property>{prop}</property>{ent(t[:,i],4)}{ax(i)}</animation>\n'
    for i in (2,1,0):
        if np.abs(r[:,i]).max()>.2: o+=f'<animation><type>rotate</type>{on}<property>{prop}</property>{ent(r[:,i],2)}{ax(i)}<center><x-m>{c[0]}</x-m><y-m>{c[1]}</y-m><z-m>{c[2]}</z-m></center></animation>\n'
    return o
TT=[T(p) for p in P]; v=np.array; new=''
G='gear/gear[0]/position-norm'
# nose: drag strut from the bay roof to the leg, lock stay from its joint to the leg
A=v([-14.6646,0,-1.17297]); E=v([-13.9746,0,-2.23817]); B=v([-13.6434,0,-2.7498])
d1,d2=twobar([A]*len(P),E,[ap(t['N'],B) for t in TT],[0,1,0],int(sys.argv[1]) if len(sys.argv)>1 else -1)
new+=emit(['NLGDragStrutAssembly1'],G,A,d1)+emit(['NLGDragStrutAssembly2'],G,B,[np.linalg.inv(a)@b for a,b in zip(d1,d2)])
a=v([-13.9064,0,-2.24031]); e=v([-13.701,0,-2.16679]); b=v([-13.5173,0,-2.09164])
l2,l1=twobar([ap(m,a) for m in d2],e,[ap(t['N'],b) for t in TT],[0,1,0],int(sys.argv[2]) if len(sys.argv)>2 else 1)
new+=emit(['NLGLockStay2'],G,a,[np.linalg.inv(m)@q for m,q in zip(d2,l2)])+emit(['NLGLockStay1'],G,b,[np.linalg.inv(m)@q for m,q in zip(l2,l1)])
info=dict(nose=[(round(float(p),2),ap(m,E).round(2).tolist()) for p,m in zip(P,d1)][::6])
for sd,k,g in ((-1,'L',1),(1,'R',2)): # main: side stay from the wing root to the leg, lock stay from the leg to the upper stay
    f=lambda x,y,z:v([x,-sd*y,z]); G=f'gear/gear[{g}]/position-norm'; A=f(-2.19175,-2.77511,-1.36926); B=f(-1.33776,-3.71481,-2.60177); E=f(-1.79538,-3.22299,-1.94457); n=v([.856519,-sd*.137070,.497581]) 
    s1,s2=twobar([A]*len(P),E,[ap(t[k],B) for t in TT],n,-sd*(int(sys.argv[3]) if len(sys.argv)>3 else 1))
    new+=emit([f'SideStay{k}1'],G,A,s1)+emit([f'SideStay{k}2'],G,B,s2)
    a=f(-1.97681,-3.87645,-1.45257); b=f(-1.84599,-3.23597,-1.85424); e=f(-1.88007,-3.47957,-1.72857)
    q1,q2=twobar([ap(t[k],a) for t in TT],e,[ap(m,b) for m in s1],n,-sd*(int(sys.argv[4]) if len(sys.argv)>4 else 1))
    new+=emit([f'MLGLockStay{k}1'],G,a,[np.linalg.inv(t[k])@m for t,m in zip(TT,q1)])+emit([f'MLGLockStay{k}2'],G,b,[np.linalg.inv(m)@q for m,q in zip(s1,q2)])
    info['stay'+k]=[(round(float(p),2),ap(m,E).round(2).tolist(),ap(t[k],B).round(2).tolist()) for p,m,t in zip(P,s1,TT)][::6]
# the legs stretch by OLEO metres when the wheels leave the ground, before they fold (tube and wheels slide out; axes from the "Compression" movements)
OLEO=.30
for g,on,ax in ((0,('NLGSlidingTubeAxle','NLGWheels'),(-.143,-.000065,-.93663)),(1,('MLGSlidingTubeAxleL','MLGWheelsL'),(.11407,.01594,-.82557)),(2,('MLGSlidingTubeAxleR','MLGWheelsR'),(.11407,-.01594,-.82556))):
    new+='<animation><type>translate</type>'+''.join(f'<object-name>{n}</object-name>' for n in on)+f'<property>gear/gear[{g}]/position-norm</property><interpolation><entry><ind>0</ind><dep>{OLEO}</dep></entry><entry><ind>.86</ind><dep>{OLEO}</dep></entry><entry><ind>1</ind><dep>0</dep></entry></interpolation><axis><x>{ax[0]}</x><y>{ax[1]}</y><z>{ax[2]}</z></axis></animation>\n'
for k,x in info.items(): print(k,x)
keep=[]
for a in re.findall(r'<animation(?:\s[^>]*)?>.*?</animation>',s,re.S):
    k=moves.tag(a,'type')
    if k not in('rotate','translate') or not re.search(r'gear',moves.tag(a,'property') or ''): continue
    if re.search(r'compression|steer|rollspeed|actuator|spin',a,re.I): continue
    a=re.sub(r'\s*<object-name>(SideStay[LR][12]|MLGLockStay[LR][12])</object-name>','',a)
    if '<object-name>' in a: keep.append(re.sub(r'\n\s*','',a))
base='\n'.join(keep)+'\n'+new; print(len(keep),'movements kept')
open(f'{W}/xml/a320.xml','w').write('<?xml version="1.0"?>\n<!-- made by dev/a32x/mkxml.py from legoboyvdlp/a320-family Models/Fuselage/fuselage.xml, GPL-2.0; used by a320, a321, a21n (full.py moves the centres along with a stretched body) -->\n<PropertyList>\n'+base+'</PropertyList>\n')
