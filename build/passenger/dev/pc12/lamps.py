# usage: lamps.py [file ...]   -> the lamps of the PC-12 into ../p4/lights.json (or the files named). Run it after prep.py
# Places from the source's own list (pc-12-lights.xml), but the red and the green one, the white flash, the one on the nose leg and those in the outer covers of the flap arms sit in the lamps that prep.py puts there, and all of them are moved out to the skin. The light on the wing's front edge sits in the round window left of the cockpit, seen lit on a photo. The x of all of them is as in the other scripts: the source's own, before the 5 centimetres behind the spinner went out.
import sys,json,math,numpy as np
H=(__import__('os').path.abspath(__file__).rsplit('/',4)[0]+'/w4/'); sys.path.insert(0,H)
sys.path.insert(0,H+'dev/pc12'); import sheet as SH
from acn import parse
A,_=parse(H+'xml/pc12.ac'); TR=[]; lo=np.array([1e9]*3); hi=-lo
for o in A:
    V=np.array(o['V'],float).reshape(-1,3); lo,hi=np.minimum(lo,V.min(0)),np.maximum(hi,V.max(0)); TR+=[V[[r[0][0],r[1][0],r[2][0]]] for f,m,r in o['S'] if not o['name'].startswith('strut')]
mid,gr=(lo[0]+hi[0])/2,lo[1]; TR=np.array(TR); TR=np.stack([-TR[...,2],TR[...,1]-gr,TR[...,0]-mid],-1)
at=lambda x,y,z: np.array([y,z-gr,float(SH.warp(x))-mid]) # x back, y right, z up of the source -> x right, y up, z back, metres, standing
def out(p,d,far=.5): # the first skin that a ray from outside meets
    o=p+d*far; a,b,c=TR[:,0],TR[:,1],TR[:,2]; e,f=b-a,c-a; r=-d; q=np.cross(r,f); t=(e*q).sum(1); ok=abs(t)>1e-12; s=o-a; u=np.where(ok,(s*q).sum(1)/np.where(ok,t,1),-1); w=np.cross(s,e); v=np.where(ok,(w@r)/np.where(ok,t,1),-1); l=np.where(ok,(f*w).sum(1)/np.where(ok,t,1),-1); h=(u>=0)&(v>=0)&(u+v<=1)&(l>0)&(l<far+.4); return (o-d*(l[h].min()-.02),True) if h.any() else (p,False)
L=[]; A_=lambda a:mid+.05-a # so many metres ahead of the middle, for places behind the cockpit
def lamp(k,p,d,a,c,src,pair=0,**more):
    d=np.array(d,float); d/=np.linalg.norm(d); p=np.array(p,float); q,hit=out(p,d); print('%-8s %s moved %.2f %s'%(k,np.round(q,2),np.linalg.norm(q-p),'' if hit else 'NO SKIN'))
    for s in ((1,-1) if pair else (1,)): L.append(dict(k=k,p=[round(float(x),3) for x in q*[s,1,1]],d=[round(float(x),3) for x in d*[s,1,1]],a=a,c=c if not isinstance(c,tuple) else c[s<0],src=src,**more))
lamp('beacon',at(8.36,0,3.05),(0,1,0),98,'red','model'); lamp('beacon',at(A_(2.13),.27,-.37),(0,-1,0),98,'red','model')
lamp('nav',at(.83,8.150,.879),(.86,0,-.51),62,('green','red'),'model',1); lamp('strobe',at(.862,8.150,.879),(.97,0,-.24),112,'white','model',1); lamp('nav',at(8.90,0,2.91),(0,0,1),70,'white','model')
lamp('landing',at(.016,2.235,-.27),(0,-.06,-.998),26,'warm','model',1,gear=1); lamp('taxi',at(-3.094,0,-.445),(0,-.129,-.992),34,'warm','model',gear=1); lamp('landing',at(.246,4.924,.160),(0,-.06,-.998),26,'warm','model',1)
lamp('wing',at(A_(3.23),-.85,.6245),(-.62,-.30,.72),45,'warm','placed'); lamp('logo',at(7.80,1.0,2.80),(-.80,-.55,.10),50,'warm','model',1)
E=dict(flash='atr',fin=[round(L[-2]['p'][0],2),-round(L[-2]['p'][1],2),round(L[-2]['p'][2],2),2.6],lamps=L)
for f in sys.argv[1:] or [H+'../p4/lights.json']: b=json.load(open(f)); b['types']['pc12']=E; json.dump(b,open(f,'w'),separators=(',',':'),ensure_ascii=False)
