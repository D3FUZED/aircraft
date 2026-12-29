# usage: lamps.py [lights.json ...]  -> the lamps of the Il-76 into ../p4/lights.json (or the files named). The source has none, so all are placed by hand:
# red ones above and below the body, the coloured ones at the wing tips, the white one at the end of the tail, large lamps in the front edge of the wing beside the body and on the nose leg
import sys,json,math,numpy as np
H='/work/w4/'; sys.path.insert(0,H)
from acn import parse
A,_=parse(H+'xml/il76.ac'); SX=1.0033; TR=[]; lo=np.array([1e9]*3); hi=-lo
for o in A:
    V=np.array(o['V'],float).reshape(-1,3); lo,hi=np.minimum(lo,V.min(0)),np.maximum(hi,V.max(0))
    if o['name'][:4] in('gear','whee','hold'): continue
    for f,m,r in o['S']:
        for k in range(1,len(r)-1): TR.append(V[[r[0][0],r[k][0],r[k+1][0]]])
gr=lo[1]; TR=np.array(TR); mid=(TR[...,0].min()+TR[...,0].max())/2*SX; TR=np.stack([-TR[...,2],TR[...,1]-gr,TR[...,0]*SX-mid],-1)
at=lambda x,right,h:np.array([right,h,x-mid],float) # x of the finished model from its middle, metres to the right, height above the ground
def out(p,d,far=.8): # the first skin that a ray from outside meets
    o=p+d*far; a,b,c=TR[:,0],TR[:,1],TR[:,2]; e,f=b-a,c-a; r=-d; q=np.cross(r,f); t=(e*q).sum(1); ok=abs(t)>1e-12; s=o-a; T=np.where(ok,t,1); u=np.where(ok,(s*q).sum(1)/T,-1); w=np.cross(s,e); v=np.where(ok,(w*r).sum(1)/T,-1); l=np.where(ok,(f*w).sum(1)/T,-1); h=(u>=0)&(v>=0)&(u+v<=1)&(l>0)&(l<far+.5); return (o-d*(l[h].min()-.025),True) if h.any() else (p,False)
L=[]
def lamp(k,p,d,a,c,pair=0,far=.8,**more):
    d=np.array(d,float); d/=np.linalg.norm(d); q,hit=out(np.array(p,float),d,far); print('%-8s %s moved %.2f %s'%(k,np.round(q,2),np.linalg.norm(q-p),'' if hit else 'NO SKIN'))
    for s in ((1,-1) if pair else (1,)): L.append(dict(k=k,p=[round(float(x),3) for x in q*[s,1,1]],d=[round(float(x),3) for x in d*[s,1,1]],a=a,c=c if not isinstance(c,tuple) else c[s<0],src='placed',**more))
P=TR.reshape(-1,3); tip=P[P[:,0]>P[:,0].max()-.5]; print('wing tip',tip.min(0).round(2),tip.max(0).round(2)); end=(lambda q:q[q[:,2].argmax()])(P[abs(P[:,0])<.12]); print('end of the tail',end.round(2))
w=P[(abs(P[:,0]-3.9)<.6)&(P[:,1]>4.5)&(P[:,1]<8)&(abs(P[:,2])<14)]; front=w[w[:,2].argmin()].copy(); print('wing at 3.9 m, front',front.round(2)); st=P[(abs(P[:,0])>3)&(P[:,1]>13)]; print('tailplane',st.min(0).round(2),st.max(0).round(2))
tf=tip[tip[:,2].argmin()]
lamp('beacon',at(-6,0,7.3),(0,1,0),98,'red',far=2); lamp('beacon',at(-6.5,0,1.4),(0,-1,0),98,'red',far=1.2)
lamp('nav',tf+[-.05,0,.5],(.85,0,-.5),62,('green','red'),1); lamp('strobe',tf+[-.05,0,.85],(.8,0,-.6),112,'white',1)
lamp('nav',end,(0,0,1),72,'white')
lamp('landing',front,(0,-.06,-.998),24,'warm',1); lamp('turnoff',front+[.35,0,.1],(.548,-.12,-.828),36,'warm',1)
nose=-14.709*SX-mid
for s in(1,-1): L.append(dict(k='taxi',p=[.16*s,1.75,round(nose-.2,3)],d=[.06*s,-.1,-.993],a=32,c='warm',src='placed',gear=1))
lamp('wing',at(-15.5,2.1,4.4),(.75,.1,.65),45,'warm',1)
lamp('logo',np.array([3.6,14.3,float(st[:,2].min()+1.6)]),(-.62,-.78,0),50,'warm',1)
E=dict(flash='ejet',fin=[1.9,-round(float(L[-1]['p'][1]),2),round(float(L[-1]['p'][2]),2),6.4],lamps=L,skip=dict(takeoff=['taxi'],landing=['taxi']))
for q in sys.argv[1:] or [H+'../p4/lights.json']: b=json.load(open(q)); b['types']['il76']=E; json.dump(b,open(q,'w'),separators=(',',':'),ensure_ascii=False)
