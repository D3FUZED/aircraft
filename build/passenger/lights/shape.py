# finds places on a model by shooting rays at it: roof, belly, body side, wing root, wing tips, nose leg, tailplane, fin
from frame import *
import bpy
from mathutils.bvhtree import BVHTree
class Shape:
    def __init__(s,t,old=False):
        m=mesh(t,old); P,I=m['body']
        if 'door' in m: d=m['door']; I=np.concatenate([I,d[1]+len(P)]); P=np.concatenate([P,d[0]])
        s.t=t; s.P=P; s.b=BVHTree.FromPolygons(P.tolist(),I.tolist()); s.G=m['gear'][0][np.unique(m['gear'][1])]; s.GA=m['gear'][0]; s.g=BVHTree.FromPolygons(s.GA.tolist(),m['gear'][1].tolist())
        s.z0,s.z1=P[:,2].min(),P[:,2].max(); s.L=s.z1-s.z0; s.top=P[:,1].max(); s.span=np.abs(P[:,0]).max()
        s.crown=max(s.roof(s.z0+s.L*f) for f in (.2,.25,.3,.35,.4)); s.R=max(s.hit((9,y,s.z0+s.L*.2),(-1,0,0))[0] for y in np.arange(1.5,s.crown,.2) if s.hit((9,y,s.z0+s.L*.2),(-1,0,0)) is not None)
    def hit(s,o,d,b=None):
        r=(b or s.b).ray_cast(o,d,400)[0]; return None if r is None else np.array(r)
    def near(s,p): r=s.b.find_nearest(tuple(p)); return np.array(r[0]),r[3]
    def roof(s,z): h=s.hit((0.02,60,z),(0,-1,0)); return h[1]
    def belly(s,z): h=s.hit((0.02,-5,z),(0,1,0)); return h[1]
    def side(s,y,z): h=s.hit((s.R+.8,y,z),(-1,0,0)); return h
    def lead(s,x,ys=None): # most forward point of the wing at this distance from the centre line
        c=[]
        for y in (ys if ys is not None else np.arange(.8,s.top*.75,.04)):
            h=s.hit((x,y,s.z0-5),(0,0,1))
            if h is not None and abs(h[2])<s.L*.4: c.append(h)
        return min(c,key=lambda h:h[2]) if c else None
    def trail(s,x):
        c=[]
        for y in np.arange(.8,s.top*.95,.03):
            h=s.hit((x,y,s.z1+5),(0,0,-1))
            if h is not None and h[2]<s.L*.33: c.append(h)
        return max(c,key=lambda h:h[2]) if c else None
    def leg(s,frac): # front of the nose leg; frac 0 ground .. 1 where it meets the body
        G=s.G[(s.G[:,2]<s.z0+s.L*.3)&(np.abs(s.G[:,0])<1.2)]; zc=(G[:,2].min()+G[:,2].max())/2; y1=s.belly(zc); y=y1*frac
        for x in (.0,.04,-.04,.08,.12,.2): 
            h=s.hit((x,y,s.z0-5),(0,0,1),s.g)
            if h is not None and abs(h[2]-zc)<1.6: return np.array([0,y,h[2]])
        return np.array([0,y,zc-.2])
    def stab(s,x,f,below=False): # tailplane: at distance x, a fraction f of the way from front to back edge
        zs=[];
        for z in np.arange(s.z0+s.L*.8,s.z1+.2,.05):
            h=s.hit((x,s.crown+.6,z),(0,1,0)) if below else s.hit((x,60,z),(0,-1,0))
            if h is not None: zs.append(h)
        return zs[int(f*(len(zs)-1))]
    def tailtip(s): c=s.P[(np.abs(s.P[:,0])<.6)&(s.P[:,1]<s.crown+.3)&(s.P[:,2]>s.z0+s.L*.8)]; return c[c[:,2].argmax()]
    def fin(s): c=s.P[(np.abs(s.P[:,0])<.5)&(s.P[:,1]>s.crown+.4)&(s.P[:,2]>s.z0+s.L*.55)]; return c
def warp(t,new): # points of the older model -> the same place on the present model
    o=Shape(t,True); a,b=[(q.z0,q.lead(q.R+.35)[2],q.trail(q.R+3)[2],q.z1) for q in (o,new)]; ky=new.crown/o.crown; kx=new.span/o.span
    def f(p): p=np.array(p,float); return np.array([p[0]*kx if abs(p[0])>o.R+1 else p[0]*new.R/o.R,p[1]*ky if abs(p[0])<o.R+1 else p[1]+(new.lead(min(abs(p[0]),o.span*.93)*kx)[1]-o.lead(min(abs(p[0]),o.span*.93))[1]),float(np.interp(p[2],a,b))])
    return f,dict(z=(np.round(a,2).tolist(),np.round(b,2).tolist()),ky=round(ky,3),kx=round(kx,3))
if __name__=='__main__':
    r2=lambda v: None if v is None else np.round(v,2).tolist()
    for t in FULL+list(TRAFFIC):
        s=Shape(t); f=s.fin(); print(t,'R %.2f crown %.2f top %.2f span %.1f'%(s.R,s.crown,s.top,s.span),'root',r2(s.lead(s.R+.35)),r2(s.lead(s.R+.9)),'leg',r2(s.leg(.6)),'stab',r2(s.stab(2.5 if t!='at76' else 1.5,.4,t=='at76')),'tail',r2(s.tailtip()),'fin z',r2(np.percentile(f[:,2],[5,95])),'trail',r2(s.trail(s.span*.955)))
