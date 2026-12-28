# usage: lamps.py crj9|crjx   -> their lamps into ../p4/lights.json (or the files named after the type)
# Places of the lamps in the source's own list, moved out to the skin. Placed by hand: the white one at the tail, the ones for the wing, the runway edge and the airline's sign.
import sys,json,math,numpy as np
H='/work/w4/'; sys.path.insert(0,H)
from acn import parse
T=sys.argv[1]; LONG=T=='crjx'; A,_=parse(H+'xml/%s.ac'%T); g=math.radians(1.06 if LONG else 1.15); TR=[]; lo=np.array([1e9]*3); hi=-lo
for o in A:
    V=np.array(o['V'],float).reshape(-1,3); lo,hi=np.minimum(lo,V.min(0)),np.maximum(hi,V.max(0))
    if o['name'][:4] in('gear','whee') : continue
    for f,m,r in o['S']:
        for k in range(1,len(r)-1): TR.append(V[[r[0][0],r[k][0],r[k+1][0]]])
mid,gr=(lo[0]+hi[0])/2,lo[1]; TR=np.array(TR); TR=np.stack([-TR[...,2],TR[...,1]-gr,TR[...,0]-mid],-1); K=((26.17 if LONG else 24.85)/2-2.5)/((12.581131 if LONG else 11.954875)-2.5)
def at(x,y,z): # x back, y right, z up of the source -> x right, y up, z back, metres, standing
    y=math.copysign(2.5+(abs(y)-2.5)*K,y) if abs(y)>2.5 else y; return np.array([y,x*math.sin(g)+z*math.cos(g)-gr,x*math.cos(g)-z*math.sin(g)-mid])
def out(p,d,far=.8): # the first skin that a ray from outside meets
    o=p+d*far; a,b,c=TR[:,0],TR[:,1],TR[:,2]; e,f=b-a,c-a; r=-d; q=np.cross(r,f); t=(e*q).sum(1); ok=abs(t)>1e-12; s=o-a; u=np.where(ok,(s*q).sum(1)/np.where(ok,t,1),-1); w=np.cross(s,e); v=np.where(ok,(w*r).sum(1)/np.where(ok,t,1),-1); l=np.where(ok,(f*w).sum(1)/np.where(ok,t,1),-1); h=(u>=0)&(v>=0)&(u+v<=1)&(l>0)&(l<far+.5); return (o-d*(l[h].min()-.025),True) if h.any() else (p,False)
L=[]
def lamp(k,p,d,a,c,src,pair=0,**more):
    d=np.array(d,float); d/=np.linalg.norm(d); q,hit=out(np.array(p,float),d); print('%-8s %s moved %.2f %s'%(k,np.round(q,2),np.linalg.norm(q-p),'' if hit else 'NO SKIN'))
    for s in ((1,-1) if pair else (1,)): L.append(dict(k=k,p=[round(float(x),3) for x in q*[s,1,1]],d=[round(float(x),3) for x in d*[s,1,1]],a=a,c=c if not isinstance(c,tuple) else c[s<0],src=src,**more))
dx=1.35 if LONG else 0; tip=at(3.988,12.187,-1.866) if LONG else at(3.647,11.588,-1.866)
lamp('beacon',at(-7.226-dx,0,.3),(0,1,0),98,'red','model'); lamp('beacon',at(-8.247-dx,0,-2.386),(0,-1,0),98,'red','model')
lamp('nav',tip,(.769,0,-.639),62,('green','red'),'model',1); lamp('strobe',tip+[-.12,0,-.12],(.6,0,-.8),112,'white','model',1)
tail=at(17.551+dx,0,2.723); lamp('strobe',tail,(0,0,1),100,'white','model',aft=1); lamp('nav',tail-[0,.22,0],(0,0,1),72,'white','placed')
w=.15 if LONG else 0; lamp('landing',at(-2.406+w,1.75,-2.199),(0,-.06,-.998),24,'warm','model',1); lamp('taxi',at(-2.574+w,1.511,-2.203),(.1,-.129,-.985),32,'warm','model',1); lamp('turnoff',at(-2.36+w,1.85,-2.199),(.548,-.12,-.828),36,'warm','placed',1)
nose=at(-16.824-dx,.034,-2.37); L.append(dict(k='landing',p=[.1,round(float(nose[1]),3),round(float(nose[2]),3)],d=[0,-.06,-.998],a=24,c='warm',src='model',gear=1)); L.append(dict(k='landing',p=[-.1,round(float(nose[1]),3),round(float(nose[2]),3)],d=[0,-.06,-.998],a=24,c='warm',src='model',gear=1)); print('nose',nose.round(2))
lamp('wing',at(-5.2,1.3,-.9),(.75,-.1,.65),45,'warm','placed',1); top=at((8.736 if not LONG else 10.086)-.2,2.27,.35); lamp('logo',top,(-.42,.80,.43),50,'warm','placed',1)
fin=[round(abs(L[-1]['p'][0]),3),round(L[-1]['p'][1],3),round(L[-1]['p'][2],3),3.4]; fin=[1.6,3.9,round(11.4+dx,2),3.4]
E=dict(flash='ejet',fin=fin,lamps=L,skip=dict(takeoff=['taxi'],landing=['taxi']))
for f in sys.argv[2:] or [H+'../p4/lights.json']: b=json.load(open(f)); b['types'][T]=E; json.dump(b,open(f,'w'),separators=(',',':'),ensure_ascii=False)
