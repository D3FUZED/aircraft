# usage: lamps.py   -> the lamps of the DHC-8-100 into ../p4/lights.json. Run it after all.sh
# The landing lamps, those of the wing's tips, the red one on the fin and the white one in the tail are where photos of the two aircraft show them, at the lamps of the shape. The taxi lamp is the one below the box between the nose wheels. The red one under the belly and the lamp on the engine are the usual places of the type. Each is moved along its own direction to just outside the skin.
import json,math,numpy as np,sys
H='/work/'; sys.path.insert(0,H)
from acn import parse
A,_=parse(H+'xml/dh8a.ac'); TR=[]; GR,MID=-1.93,-7.684-json.load(open(H+'../p4/meta.json'))['dh8a']['nose'] # the ground and the middle of the aircraft in the axes of the .ac file
for o in A:
    if o['name'][:4] in('gear','whee','Cabi','door'): continue
    V=np.array(o['V'],float)
    for f,m,r in o['S']: TR.append(V[[r[0][0],r[1][0],r[2][0]]])
TR=np.array(TR); TR=np.stack([-TR[...,2],TR[...,1]-GR,TR[...,0]-MID],-1)
def out(p,d,far=.8): # the first skin that a ray from outside meets, and 2.5 cm back
    o=p+d*far; a,b,c=TR[:,0],TR[:,1],TR[:,2]; e,f=b-a,c-a; r=-d; q=np.cross(r,f); t=(e*q).sum(1); ok=abs(t)>1e-12; s=o-a; u=np.where(ok,(s*q).sum(1)/np.where(ok,t,1),-1); w=np.cross(s,e); v=np.where(ok,(w*r).sum(1)/np.where(ok,t,1),-1); l=np.where(ok,(f*w).sum(1)/np.where(ok,t,1),-1); h=(u>=0)&(v>=0)&(u+v<=1)&(l>0)&(l<far+.6); return (o-d*(l[h].min()-.025),True) if h.any() else (p,False)
L=[]
def lamp(k,p,d,a,c,src,pair=0,skin=1,**more): # p in the .ac file's axes: x back, y up, distance to the right
    p=np.array([p[2],p[1]-GR,p[0]-MID],float); d=np.array(d,float); d/=np.linalg.norm(d); q,hit=out(p,d) if skin else (p,True); print('%-8s %s moved %.2f %s'%(k,np.round(q,2),np.linalg.norm(q-p),'' if hit else 'NO SKIN'))
    for s in((1,-1) if pair else (1,)): L.append(dict(k=k,p=[round(float(x),3) for x in q*[s,1,1]],d=[round(float(x),3) for x in d*[s,1,1]],a=a,c=c if not isinstance(c,tuple) else c[s<0],src=src,**more))
lamp('beacon',(11.655,5.55,0),(0,1,0),98,'red','model'); lamp('beacon',(4.30,-1.2,0),(0,-1,0),98,'red','placed')
lamp('nav',(1.715,1.63,12.74),(.92,0,-.39),62,('green','red'),'model',1); lamp('strobe',(1.58,1.63,12.70),(.80,0,-.6),112,'white','model',1)
lamp('nav',(12.925,1.043,0),(0,0,1),70,'white','model',0,0); lamp('strobe',(12.925,1.05,0),(0,.1,.995),100,'white','placed',0,0,aft=1)
lamp('landing',(.80,1.37,4.60),(0,-.06,-.998),26,'warm','model',1); lamp('landing',(.83,1.38,4.90),(0,-.08,-.997),26,'warm','model',1)
lamp('taxi',(-6.255,-1.735,0),(0,-.03,-1),34,'warm','model',0,0,gear=1)
lamp('wing',(.35,.95,4.25),(.92,.22,.32),45,'warm','placed',1)
E=dict(flash='atr',fin=[0,0,0,10000],lamps=L,skip=dict(landing=['taxi']))
f=H+'../p4/lights.json'; b=json.load(open(f)); b['types']['dh8a']=E; json.dump(b,open(f,'w'),separators=(',',':'),ensure_ascii=False)
