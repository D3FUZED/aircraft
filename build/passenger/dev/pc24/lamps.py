# usage: lamps.py [lights.json ...]   -> the lamps of the PC-24 into ../p4/lights.json (or the files named)
# Places after photos: red and green with a white flash behind the glass of the wing tips; in the clear cap at the end of the bullet on the fin a white light, a white flash and a red one;
# a red flash in a small dome under the belly; and a dark glass with small lamps on each side of the belly in front of the wing, for landing and taxiing. Each is moved out to 2.5 cm in front of the skin.
import sys,json,math,os,numpy as np
HERE=os.path.dirname(os.path.abspath(__file__)); W4=os.path.dirname(os.path.dirname(HERE))+'/'; sys.path[:0]=[W4,HERE]
from acn import parse
import shape as S,lines as L
A,_=parse(W4+'xml/pc24.ac'); TR=[]; lo=np.array([1e9]*3); hi=-lo
for o in A: # places here are as in shape.py, before the aircraft was turned level: x back, y up, z left
    V=np.array(o['V'],float).reshape(-1,3); lo,hi=np.minimum(lo,V.min(0)),np.maximum(hi,V.max(0))
    if o['name'][:4] in('gear','whee','stay','beac','cabi'): continue
    for f,m,r in o['S']:
        for k in range(1,len(r)-1): TR.append(V[[r[0][0],r[k][0],r[k+1][0]]])
mid,gr=(lo[0]+hi[0])/2,lo[1]; TR=np.array(TR); TR=np.stack([-TR[...,2],TR[...,1]-gr,TR[...,0]-mid],-1); g=L.DOWN
def at(x,y,z): c,s=math.cos(-g),math.sin(-g); return np.array([-z,x*s+y*c-gr,x*c-y*s-mid]) # -> x right, y up, z back, metres, standing
def out(p,d,far=.8): # the first skin that a ray from outside meets
    o=p+d*far; a,b,c=TR[:,0],TR[:,1],TR[:,2]; e,f=b-a,c-a; r=-d; q=np.cross(r,f); t=(e*q).sum(1); ok=abs(t)>1e-12; s=o-a; u=np.where(ok,(s*q).sum(1)/np.where(ok,t,1),-1); w=np.cross(s,e); v=np.where(ok,(w*r).sum(1)/np.where(ok,t,1),-1); l=np.where(ok,(f*w).sum(1)/np.where(ok,t,1),-1); h=(u>=0)&(v>=0)&(u+v<=1)&(l>0)&(l<far+.5); return (o-d*(l[h].min()-.025),True) if h.any() else (p,False)
if __name__=='__main__':
    Q=[]
    def lamp(k,p,d,a,c,pair=0,aim=None,**more): # d: the way out of the skin; aim: where it shines, if that is not the same
        d=np.array(d,float); d/=np.linalg.norm(d); q,hit=out(np.array(p,float),d); print('%-8s %s moved %.2f %s'%(k,np.round(q,2),np.linalg.norm(q-p),'' if hit else 'NO SKIN')); d=d if aim is None else np.array(aim,float)/np.linalg.norm(aim)
        for s in ((1,-1) if pair else (1,)): Q.append(dict(k=k,p=[round(float(x),3) for x in q*[s,1,1]],d=[round(float(x),3)+0. for x in d*[s,1,1]],a=a,c=c if not isinstance(c,tuple) else c[s<0],src='placed',**more))
    lamp('beacon',at(.075,-1.62,.08),(0,-1,0),98,'red'); Q[-1]['p'][1]=round(Q[-1]['p'][1]-.05,3) # it sits in a small dome
    lamp('beacon',at(8.34,2.60,0),(0,.35,1),98,'red'); lamp('strobe',at(8.36,2.535,0),(0,0,1),100,'white',aft=1); lamp('nav',at(8.33,2.432,0),(0,-.2,1),72,'white') # all behind the cap
    wing=lambda x,z:at(x,sum(float(S.wing((x-S.xle(z))/(S.xte(z)-S.xle(z)),z,q)[1]) for q in(0,1))/2,-z) # in the middle of the wing's thickness
    lamp('nav',wing(.412,8.302),(.80,.25,-.55),62,('green','red'),1,aim=(.769,0,-.639)); lamp('strobe',wing(.31,8.21),(.70,.25,-.70),112,'white',1)
    def eye(k,x,z,a,aim): p,n=S.skin(x,-float(L.belly_t(x,z))); lamp(k,at(*p),(-n[2],n[1],n[0]),a,'warm',1,aim=aim) # behind the dark glass; n is the way out of the skin on the right side
    eye('landing',*L.EYES[1],24,(0,-.07,-.998)); eye('taxi',*L.EYES[3],34,(.09,-.129,-.987)) # two of the five lamps in the glass
    E=dict(flash='a320neo',fin=[0,0,0,10000],lamps=Q)
    for f in sys.argv[1:] or [W4+'../p4/lights.json']: b=json.load(open(f)); b['types']['pc24']=E; json.dump(b,open(f,'w'),separators=(',',':'),ensure_ascii=False)
