# usage: lamps.py [lights.json ...]   -> the lamps of the Legacy into ../p4/lights.json, or into the files named; run prep.py first
# Places are given in the metres of shape.py (x back from the nose, y up from the middle of the body, z left) and moved along their own direction to 2.5 cm outside the skin of xml/e35l.ac.
# Where each lamp sits was read off photographs of Legacy 600s and ERJ-145s: green or red and white behind one glass in the front edge of the wing just before the winglet, a white one at the rear end of the body on the fin, red domes above and below,
# landing lamps under the front edge at the very root of the wing, two lamps on the nose leg, one on each side of the body that shines on the front edge of the wing, two under the tailplane that shine on the fin.
import sys,os,json,math,numpy as np
D_=os.path.dirname(os.path.abspath(__file__)); H=D_+'/../../'; sys.path[:0]=[D_,H]
import shape as G; from acn import parse
A,_=parse(H+'xml/e35l.ac'); TR=[]; lo=np.array([1e9]*3); hi=-lo
for o in A:
    V=np.array(o['V'],float).reshape(-1,3); lo,hi=np.minimum(lo,V.min(0)),np.maximum(hi,V.max(0))
    if o['name'][:4] in('gear','whee'): continue
    for f,m,r in o['S']:
        for k in range(1,len(r)-1): TR.append(V[[r[0][0],r[k][0],r[k+1][0]]])
mid,gr=(lo[0]+hi[0])/2,lo[1]; page=lambda V:np.stack([-V[...,2],V[...,1]-gr,V[...,0]-mid],-1); TR=page(np.array(TR))
def at(x,y,z): a,b=G.turn(x,y); return page(np.array([a,b,z],float))
def out(p,d,far=.6): # the first skin that a ray from outside meets
    o=p+d*far; a,b,c=TR[:,0],TR[:,1],TR[:,2]; e,f=b-a,c-a; r=-d; q=np.cross(r,f); t=(e*q).sum(1); ok=abs(t)>1e-12; t1=np.where(ok,t,1); s=o-a; u=np.where(ok,(s*q).sum(1)/t1,-1); w=np.cross(s,e); v=np.where(ok,(w*r).sum(1)/t1,-1); l=np.where(ok,(f*w).sum(1)/t1,-1)
    h=(u>=0)&(v>=0)&(u+v<=1)&(l>0)&(l<far+.4); return (o-d*(l[h].min()-.025),True) if h.any() else (p,False)
L=[]; LZ=1.40 # the landing lamp, as in prep.py
def lamp(k,p,d,a,c,pair=0,skin=True,**more):
    d=np.array(d,float); d/=np.linalg.norm(d); q,hit=out(p,d) if skin else (p,True); print('%-8s %s moved %.2f %s'%(k,np.round(q,2),np.linalg.norm(q-p),'' if hit else 'NO SKIN'))
    for s in((1,-1) if pair else(1,)): L.append(dict(k=k,p=[round(float(x),3) for x in q*[s,1,1]],d=[round(float(x),3) for x in d*[s,1,1]],a=a,c=c if isinstance(c,str) else c[s<0],src='placed',**more))
lamp('beacon',at(10.79,1.15,0),(0,1,0),98,'red'); lamp('beacon',at(8.81,-1.45,0),(0,-1,0),98,'red')
lamp('nav',at(15.617,-.541,-9.953),(.70,0,-.71),62,('green','red'),1); lamp('strobe',at(15.40,-.56,-9.60),(.55,0,-.835),112,'white',1)
tail=at(26.475,3.935,0); lamp('nav',tail,(0,-.1,1),72,'white'); lamp('strobe',at(26.2,4.03,0),(0,.5,.87),100,'white',aft=1)
lamp('landing',at(*G.wing(.195**2,LZ,-1)[:2],-LZ),(0,-.35,-.937),24,'warm',1)
for z in(.20,-.20): lamp('taxi',at(2.14,-1.405,z),(0,-.129,-.992),32,'warm',skin=False,gear=1)
lamp('wing',at(10.42,-.69,-1.1),(.75,-.06,.65),45,'warm',1); fl=at(24.65,3.60,-1.5); lamp('logo',fl,(-.55,-.80,-.25),50,'warm',1); q=L[-2]['p']
E=dict(flash='ejet',fin=[round(q[0],2),-round(q[1],2),round(q[2],2),2.62],lamps=L,skip=dict(takeoff=['taxi'],landing=['taxi']))
for f in sys.argv[1:] or [H+'../p4/lights.json']: b=json.load(open(f)); b['types']['e35l']=E; json.dump(b,open(f,'w'),separators=(',',':'),ensure_ascii=False)
