# one engine of an .ac file as corners with smooth normals, and a name for what each triangle is
import sys,json,re,math,numpy as np
sys.path.insert(0,'/work/x2'); import ac
f,out,kind=sys.argv[1:4]; m,o=ac.load(f); R=[]
AX=(5.63,-2.285) if kind=='v2500' else (5.63,-2.35)
for q in o:
    n=q['name']
    if not q['v'] or not q['tex'] or re.search('lacards|Fairing|^FanSp|^FanP|^FanL',n): continue
    P=np.array(q['v'])+np.array(q['base'])
    for fl,mat,r in q['s']:
        if (int(fl,16)&15)!=0 or len(r)<3: continue
        for e in range(2,len(r)):
            t=np.array([P[i] for i in (r[0][0],r[e-1][0],r[e][0])])
            if (t[:,2]<0).any(): continue
            t=t[:,[2,1,0]]  # x out, y up, z back
            R.append((n,t,(int(fl,16)>>5)&1))
print(len(R),'triangles')
def rad(t): c=t.mean(0); return math.hypot(c[0]-AX[0],c[1]-AX[1])
T=[]
for n,t,two in R:
    a=np.cross(t[1]-t[0],t[2]-t[0]); l=np.linalg.norm(a)
    if l<1e-9: continue
    a/=l; c=t.mean(0); out_=a[0]*(c[0]-AX[0])+a[1]*(c[1]-AX[1]); z=c[2]; r=rad(t)
    if n.startswith('Pylon'): k='pylon'
    elif n.startswith('Intake'): k='lip'
    elif re.match(r'Engine\w+$',n) or re.match(r'ReverserLDoor(PWPP)?$',n): k='cowl'
    elif n.startswith('Exhaust3'): k='cone'
    elif n.startswith('Exx'): k='band'
    elif n.startswith('Exhaust'): k='nozzle' if out_>0 else 'dark'
    elif n=='ReverserLDoorPWPP.Inner': k='dark'
    else: k='inner'
    T.append([k,n,t,a])
json.dump([[k,n,t.tolist(),a.tolist()] for k,n,t,a in T],open(out,'w'))
import collections
for k,c in collections.Counter((k,n) for k,n,_,_ in T).items(): print(k,c)
