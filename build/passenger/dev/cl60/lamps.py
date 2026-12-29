# usage: lamps.py [other lights.json ...]  -> the lamps of the Challenger 650 into ../p4/lights.json. all.sh runs it at the end
# Places: x back from the nose, y up, z to the left, metres, read off photographs; every lamp is then moved along its own direction until it stands .025 m outside the skin.
import sys,os,json,numpy as np
P=os.path.dirname(os.path.abspath(__file__))+'/'; H=os.path.abspath(P+'../..')+'/'; sys.path.insert(0,H)
from acn import parse
A,_=parse(H+'xml/cl60.ac'); TR=[]
for o in A:
    if o['name'][:4] in('gear','whee'): continue
    V=np.array(o['V'],float).reshape(-1,3)
    for f,m,r in o['S']:
        for k in range(1,len(r)-1): TR.append(V[[r[0][0],r[k][0],r[k+1][0]]])
TR=np.array(TR); TR=np.stack([TR[...,2],TR[...,1],TR[...,0]],-1); MID=(TR[...,2].min()+TR[...,2].max())/2; TR[...,2]-=MID
if abs(TR[...,2].min()+10.426)>.02: raise SystemExit('the nose is not where it should be')
at=lambda x,y,z: np.array([-z,y,x-MID]) # -> x right, y up, z to the tail from the middle
def out(p,d,far=.5): # the first skin that a ray from outside meets
    o=p+d*far; a,b,c=TR[:,0],TR[:,1],TR[:,2]; e,f=b-a,c-a; r=-d; q=np.cross(r,f); t=(e*q).sum(1); ok=abs(t)>1e-12; s=o-a; u=np.where(ok,(s*q).sum(1)/np.where(ok,t,1),-1); w=np.cross(s,e); v=np.where(ok,(w*r).sum(1)/np.where(ok,t,1),-1); l=np.where(ok,(f*w).sum(1)/np.where(ok,t,1),-1); h=(u>=0)&(v>=0)&(u+v<=1)&(l>0)&(l<far+.4); return (o-d*(l[h].min()-.025),True) if h.any() else (p,False)
L=[]; INFO=json.load(open(P+'shape.json'))
def lamp(k,p,d,a,c,src,pair=0,**more): # pair: also on the other side; c: colour, or (on the right, on the left)
    d=np.array(d,float); d/=np.linalg.norm(d); q,hit=out(np.array(p,float),d); print('%-8s %s moved %.2f %s'%(k,np.round(q,2),np.linalg.norm(q-p),'' if hit else 'NO SKIN'))
    for s in ((1,-1) if pair else (1,)): L.append(dict(k=k,p=[round(float(x),3) for x in q*[s,1,1]],d=[round(float(x),3) for x in d*[s,1,1]],a=a,c=c if not isinstance(c,tuple) else c[s<0],src=src,**more))
lamp('beacon',at(7.34,3.60,0),(0,1,0),98,'red','photo'); lamp('beacon',at(12.0,.80,0),(0,-1,0),98,'red','photo')
(xn,yn,zn),(xf,yf,zf)=INFO['tiplamps']; lamp('nav',at(xn,yn,-zn),(.86,0,-.51),62,('green','red'),'photo',1); lamp('strobe',at(xf,yf,-zf),(.95,0,-.30),112,'white','photo',1) # the two small lamps behind the dark glass of the wing tip
lamp('nav',at(19.26,2.545,0),(0,0,1),72,'white','photo'); lamp('strobe',at(19.19,2.585,0),(0,.35,.94),100,'white','placed',aft=1)
(xt,yt,zt),(xl,yl,zl)=INFO['rootlamps']; lamp('landing',at(xl,yl,-zl),(0,-.06,-.998),24,'warm','photo',1); lamp('taxi',at(xt,yt,-zt),(.1,-.129,-.985),32,'warm','photo',1) # the two lamps in the window at the wing's root
lamp('landing',at(.30,1.40,-.27),(.03,-.10,-.99),24,'warm','photo',1)
lamp('wing',at(6.81,1.53,-1.2),(.75,-.1,.65),45,'warm','photo',1); lamp('logo',at(18.8,5.90,-1.1),(-.5,-.80,.0),50,'warm','placed',1)
E=dict(flash='ejet',fin=[1.5,3.9,5.2,3.4],lamps=L,skip=dict(takeoff=['taxi'],landing=['taxi']))
for f in sys.argv[1:] or [H+'../p4/lights.json']: b=json.load(open(f)); b['types']['cl60']=E; json.dump(b,open(f,'w'),separators=(',',':'),ensure_ascii=False)
