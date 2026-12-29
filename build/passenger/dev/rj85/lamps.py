# usage: lamps.py [lights.json ...]  -> the lamps of the RJ85 into ../p4/lights.json (or the files named)
# Red one on the fin, the coloured ones and the flashes at the wing tips: places of the source's own list (Models/lights/all-lights.xml), moved out to the skin. All others are placed by hand.
import sys,json,math,numpy as np
H='/work/w4/'; sys.path.insert(0,H)
from acn import parse
A,_=parse(H+'xml/rj85.ac'); SX,DA,DB,XA,XB=1.0131,2*.47*1.0131,3*.47*1.0131,-5.325*1.0131,2.195*1.0131; TR=[]; lo=np.array([1e9]*3); hi=-lo; NM=[]
for o in A:
    V=np.array(o['V'],float).reshape(-1,3); lo,hi=np.minimum(lo,V.min(0)),np.maximum(hi,V.max(0))
    if o['name'][:4] in('gear','whee'): continue
    for f,m,r in o['S']:
        for k in range(1,len(r)-1): TR.append(V[[r[0][0],r[k][0],r[k+1][0]]])
mid,gr=(lo[0]+hi[0])/2,lo[1]; TR=np.array(TR); TR=np.stack([-TR[...,2],TR[...,1]-gr,TR[...,0]-mid],-1)
def src(x,y,z): x*=SX; x+=-DA if x<XA else DB if x>XB else 0; return np.array([y,z-gr,x-mid]) # x back, y right, z up of the source -> x right, y up, z back
def ac(x,right,h): return np.array([right,h,x-mid]) # x of the finished model, height above the ground
def out(p,d,far=.8): # the first skin that a ray from outside meets
    o=p+d*far; a,b,c=TR[:,0],TR[:,1],TR[:,2]; e,f=b-a,c-a; r=-d; q=np.cross(r,f); t=(e*q).sum(1); ok=abs(t)>1e-12; s=o-a; T=np.where(ok,t,1); u=np.where(ok,(s*q).sum(1)/T,-1); w=np.cross(s,e); v=np.where(ok,(w*r).sum(1)/T,-1); l=np.where(ok,(f*w).sum(1)/T,-1); h=(u>=0)&(v>=0)&(u+v<=1)&(l>0)&(l<far+.5); return (o-d*(l[h].min()-.025),True) if h.any() else (p,False)
L=[]
def lamp(k,p,d,a,c,src,pair=0,far=.8,**more):
    d=np.array(d,float); d/=np.linalg.norm(d); q,hit=out(np.array(p,float),d,far); print('%-8s %s moved %.2f %s'%(k,np.round(q,2),np.linalg.norm(q-p),'' if hit else 'NO SKIN'))
    for s in ((1,-1) if pair else (1,)): L.append(dict(k=k,p=[round(float(x),3) for x in q*[s,1,1]],d=[round(float(x),3) for x in d*[s,1,1]],a=a,c=c if not isinstance(c,tuple) else c[s<0],src=src,**more))
P=TR.reshape(-1,3); top=P[(abs(P[:,0])<.3)&(P[:,1]>7.6)]; tail=top[top[:,2].argmax()]; print('fin tip',top.min(0).round(2),top.max(0).round(2)); w=P[(abs(abs(P[:,0])-2.3)<.25)&(P[:,1]>3)&(P[:,1]<5)&(abs(P[:,2])<5)]; front=w[w[:,2].argmin()]*[-1,1,1]; front[0]=abs(front[0]); print('wing at 2.3 m, front',front.round(2)); st=P[(abs(P[:,0])>2)&(P[:,1]>7)]; print('stabiliser',st.min(0).round(2),st.max(0).round(2))
lamp('beacon',src(9.90885,0,4.2415),(0,1,0),98,'red','model'); lamp('beacon',ac(-2.6,0,1.3),(0,-1,0),98,'red','placed')
lamp('nav',src(-.32175,13.114,-1.1111),(.769,0,-.639),62,('green','red'),'model',1); lamp('strobe',src(-.27135,13.1413,-1.1115)+[0,0,.12],(.6,0,-.8),112,'white','model',1)
lamp('nav',tail,(0,0,1),72,'white','placed')
lamp('landing',front,(0,-.06,-.998),24,'warm','placed',1); lamp('turnoff',front+[.2,0,.05],(.548,-.12,-.828),36,'warm','placed',1)
nose=-14.164+2.0-mid
for s in(1,-1): L.append(dict(k='taxi',p=[.12*s,1.05,round(nose-.16,3)],d=[.06*s,-.1,-.993],a=32,c='warm',src='placed',gear=1))
lamp('wing',ac(-4.6,1.55,3.4),(.75,.1,.65),45,'warm','placed',1)
lamp('logo',np.array([1.9,8.0,float(st[:,2].min()+.9)]),(-.62,-.78,0),50,'warm','placed',1)
E=dict(flash='ejet',fin=[1.9,-round(float(L[-1]['p'][1]),2),round(float(L[-1]['p'][2]),2),4.9],lamps=L,skip=dict(takeoff=['taxi'],landing=['taxi']))
for q in sys.argv[1:] or [H+'../p4/lights.json']: b=json.load(open(q)); b['types']['rj85']=E; json.dump(b,open(q,'w'),separators=(',',':'),ensure_ascii=False)
