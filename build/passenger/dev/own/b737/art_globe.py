# United's globe on the fin as clean shapes. Source: the fin of FlightGear's background 737-900 (fgdata AI/Aircraft/739/Textures/UnitedAirlines, GPL v2): its rings, stripes and white line are described by a few points each, which are then moved until the drawn shapes fit the pixels of that sheet best. The rudder line there (from the Default sheet beside it) is taken out by arithmetic. -> cache/united_globe.npy (8 points per sheet pixel, sheet place x 815.., y 55..), the same picture for both sides
import os,sys,json,math; H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H)
import numpy as np
from PIL import Image,ImageDraw
F='/work/originals/flightgear/fgdata/AI/Aircraft/739/Textures/'; X0,Y0,WD,HT=815,55,195,185
from art_united import BLUE,LIGHT,WHITE
SL,SB,SW=np.array([90,177,229.]),np.array([30,22,163.]),np.array([230.]*3); G=np.array([130.]*3)
# line rings: points (x, y, width); stripes: four corners. Places in sheet pixels from (815,55)
RINGS=[[(56,107,1.5),(63,105.5,1.6),(70,103.8,1.6),(77,101,1.6),(83,96.8,1.6),(87.7,91.5,1.6),(91,84.5,1.6),(91.5,78,1.4),(90.3,72,1.2),(88,66,1.2)],
 [(30,134.3,1.5),(45,135.6,1.5),(60,136.2,1.5),(73,134.6,1.5),(85,130.5,1.5),(97,124.8,1.5),(107,116.5,1.5),(113.3,107,1.4),(115.2,97,1.4),(113.3,87.5,1.3),(109,79,1.2),(103,71.3,1.),(96,64.8,.8)],
 [(6,157.5,1.6),(20,161.5,1.6),(35,164.8,1.6),(50,166,1.6),(66,165.8,1.6),(82,163,1.6),(98,157.3,1.6),(112,150,1.6),(123,140.3,1.5),(130,128.5,1.4),(133,115,1.3),(131.5,102.5,1.2),(126.5,92,1.),(119.5,83,.8),(110,73.6,.6)],
 [(124,182,1.6),(134.5,168.5,1.6),(141,157,1.6),(145.5,145,1.5),(147,132,1.4),(145,120.5,1.2),(140.5,109,.9),(132,97,.6)]]
STRIPES=[[(66,98),(66.3,104.5),(50,110),(50,98)],[(68.4,90),(77,102),(73,103.2),(64.3,90)],[(74,86),(84.5,96.5),(81.5,98.8),(71.5,86.5)],[(77,81.2),(89.5,89.5),(87,92),(75.5,82.7)],[(80,78),(91.5,83),(90.5,85.2),(79,79)],[(82,73.8),(91.5,75.5),(91.5,78),(82,75)],
 [(54.5,105),(59,135),(43.5,135),(42.8,105)],[(60.3,110.5),(69.8,108.8),(80.5,133),(67.5,135.5)],[(75.8,106.8),(81,104.5),(95.8,125.5),(88,129.5)],[(85.8,100.7),(89.2,98.4),(107.5,117),(103,121.5)],[(92,94),(94.2,91.6),(114,106.5),(111,111.5)],[(95.2,87),(96.3,84.6),(114.5,94.5),(114.5,98.8)],[(95.3,79),(96,76.7),(112.5,84),(113,87)],[(92,70.7),(92.6,68.3),(104,70.8),(106,74.8)],
 [(35.7,137.8),(33.4,163.5),(5,158),(5,137)],[(43.6,139.5),(60.2,139.5),(63,165),(42.5,165)],[(68.8,139.4),(81.8,136.6),(90,160.5),(74,164)],[(91,133.4),(99.6,129.8),(110.8,150),(100.3,156)],[(106.6,124.4),(110.7,121),(124.8,137.8),(119.8,143)],[(115.7,113.8),(118.3,110.3),(132,123),(129.8,129.3)],[(119.3,101.5),(120.5,98.6),(132.8,108),(133,112.5)],[(117.8,88.5),(118.3,86),(126.5,90.8),(129.5,96)],
 [(-5,160),(10,162.9),(20,165.4),(24,176)],[(77,167.8),(91,164.8),(97,185),(74,185)],[(102,160.5),(113,155.3),(126,186),(108,186)],[(122.8,147),(127,143),(138.5,162.5),(132,170)],[(132.8,132),(135,127.8),(146.5,141.5),(143.8,149)],[(136.3,115.5),(137,111.5),(144.8,119.5),(147,128)]]
LOCK={0,1,2,3,4,5,6,14,22,23,24} # stripes that run out of the picture: their outer corners only slide
ARC=[(88,49,2.),(101,57.5,2.),(113,66.5,2.),(124,76,2.),(134.5,87,2.),(144,99.5,2.),(152,113,2.),(160,130,2.)] # white line
def path(p,n=14): # smooth line through the points
    p=np.array(p,float); q=np.vstack([2*p[0]-p[1],p,2*p[-1]-p[-2]]); o=[]
    for i in range(1,len(q)-2):
        t=np.linspace(0,1,n,endpoint=False)[:,None]; a,b,c,d=q[i-1:i+3]; o.append(.5*((2*b)+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
    return np.vstack(o+[p[-1:]])
def band(p): # outline of a line of changing width
    c=path(p); d=np.gradient(c[:,:2],axis=0); d/=np.hypot(*d.T)[:,None]; n=np.c_[-d[:,1],d[:,0]]; w=np.maximum(c[:,2:3],.15)/2; return np.vstack([c[:,:2]+n*w,(c[:,:2]-n*w)[::-1]])
def draw(R,S,box,k): # share of blue; box in sheet pixels, k points per pixel
    x0,y0,x1,y1=box; im=Image.new('L',((x1-x0)*k,(y1-y0)*k),0); d=ImageDraw.Draw(im); T=lambda p:[((x-x0)*k-.5,(y-y0)*k-.5) for x,y in p]
    for s in S: d.polygon(T(s),fill=255)
    for r in R: d.polygon(T(band(r)),fill=255)
    return im
def data():
    a,d=[np.asarray(Image.open(F+f+'/73J-tex.png').convert('RGB')).astype(float) for f in('UnitedAirlines','Default')]; c=a[Y0:Y0+HT,X0:X0+WD]; e=d[Y0:Y0+HT,X0:X0+WD]; line=np.abs(e-230).max(2)>2
    M=np.stack([SL-G,SB-G],1); q=np.linalg.lstsq(M,(c-G).reshape(-1,3).T,rcond=None)[0].reshape(2,HT,WD); t1=q[1]/np.maximum(q.sum(0),.05) # paint under a half see-through grey line
    U=np.linalg.solve(np.stack([np.r_[v,300.] for v in(SL,SB,SW)],1)[:3],c.reshape(-1,3).T).reshape(3,HT,WD); return np.where(line,t1,U[1]).clip(0,1),np.where(line,0,U[2]).clip(0,1),line
def arcy(x): c=path(ARC_); return np.interp(x,c[:,0],c[:,1])
if __name__=='__main__':
    t,w,line=data(); Y,X=np.mgrid[0:HT,0:WD]+.5; ARC_=ARC
    front=150.6-.8667*(Y-.5); rear=181.5-.2917*(Y-15.5); foot=np.interp(X,[0,40,110],[165.2,165.6,167.4])
    fin=(X>front+1.2)&(X<rear-1.2)&(Y<foot-.3); low=Y>arcy(X)+2.6; use=fin&low
    # the white line and the blue behind it
    def arcerr(A):
        im=Image.new('L',(WD*6,HT*6),0); ImageDraw.Draw(im).polygon([(x*6-.5,y*6-.5) for x,y in band(A)],fill=255); m=np.asarray(im.reduce(6)).astype(float)/255; g=fin&~line&(np.abs(Y-arcy(X))<6); return ((m-w)[g]**2).sum()
    A=[list(p) for p in ARC]; best=arcerr(A)
    for st in(.5,.25,.12,.06,.03):
        for _ in range(3):
            for i in range(len(A)):
                for j in(1,2):
                    for s in(st,-st):
                        A[i][j]+=s; e=arcerr(A)
                        if e<best: best=e
                        else: A[i][j]-=s
    ARC_=A; print('white line rest',round(best,2),'widths',[round(p[2],2) for p in A]); low=Y>arcy(X)+1.6; use=fin&low
    R=[[list(p) for p in r] for r in RINGS]; S=[[list(p) for p in s] for s in STRIPES]; K=6
    def err(box): x0,y0,x1,y1=box; m=np.asarray(draw(R,S,box,K).reduce(K)).astype(float)/255; q=use[y0:y1,x0:x1]; return ((m-t[y0:y1,x0:x1])[q]**2).sum()
    full=(0,0,WD,HT); print('before',round(err(full),1),'pixels',int(use.sum()))
    def around(pts,m=5): p=np.array(pts)[:,:2]; lo=np.floor(p.min(0)-m).astype(int); hi=np.ceil(p.max(0)+m).astype(int); return max(0,lo[0]),max(0,lo[1]),min(WD,hi[0]),min(HT,hi[1])
    for st in(.6,.3,.15,.08,.04):
        for _ in range(3):
            for si,s in enumerate(S):
                for i in range(4):
                    b=around([s[i-1],s[i],s[(i+1)%4]]); e0=err(b)
                    for dx,dy in((st,0),(-st,0),(0,st),(0,-st),(st,st),(-st,-st),(st,-st),(-st,st)):
                        if si in LOCK and abs(s[i][1]-Y0)>999: continue
                        s[i][0]+=dx; s[i][1]+=dy; e=err(b)
                        if e<e0-1e-4: e0=e
                        else: s[i][0]-=dx; s[i][1]-=dy
            for r in R:
                for i in range(len(r)):
                    b=around(r[max(0,i-2):i+3]); e0=err(b)
                    for j,q in((0,st),(0,-st),(1,st),(1,-st),(2,st/2),(2,-st/2)):
                        r[i][j]+=q; e=err(b)
                        if e<e0-1e-4 and r[i][2]>.3: e0=e
                        else: r[i][j]-=q
        print('step',st,'rest',round(err(full),1),flush=True)
    json.dump(dict(R=R,S=S,A=A),open(H+'/cache/united_globe.json','w'))
    # the fade to light blue at the top: one direction, one smooth course
    top=fin&(Y<arcy(X)-3)&~line&(w<.05); v=1-t; ang=min(np.radians(np.arange(-90,91,2)),key=lambda a:(lambda s:sum(np.var(v[top][(s>=q)&(s<q+3)])*((s>=q)&(s<q+3)).sum() for q in np.arange(s.min(),s.max(),3)))(X[top]*math.cos(a)+Y[top]*math.sin(a)))
    s=X[top]*math.cos(ang)+Y[top]*math.sin(ang); vv=v[top]; best=None
    for a in np.arange(s.min(),s.max(),1.):
        for b in np.arange(a+8,a+80,1.):
            for sg in(1,-1):
                for f in(0,1):
                    u=((s-a)/(b-a)).clip(0,1); u=u if sg>0 else 1-u; u=u*u*(3-2*u) if f else u; e=((u-vv)**2).sum()
                    if best is None or e<best[0]: best=(e,a,b,sg,f)
    print('fade: direction',round(math.degrees(ang)),'rest per point',round((best[0]/top.sum())**.5,3),best[1:]); _,a,b,sg,f=best
    k=8; m=np.asarray(draw(R,S,full,k*4).reduce(4)).astype('f4')/255; Yk,Xk=(np.mgrid[0:HT*k,0:WD*k]+.5)/k; q=((Xk*math.cos(ang)+Yk*math.sin(ang)-a)/(b-a)).clip(0,1); q=q if sg>0 else 1-q; q=q*q*(3-2*q) if f else q
    m=np.where(Yk<arcy(Xk),1-q,m)[...,None]; C=np.array(LIGHT,'f4')*(1-m)+np.array(BLUE,'f4')*m; im=Image.new('L',(WD*k*4,HT*k*4),0); ImageDraw.Draw(im).polygon([(x*k*4-.5,y*k*4-.5) for x,y in band(A)],fill=255); g=(np.asarray(im.reduce(4)).astype('f4')/255)[...,None]; C=C*(1-g)+np.array(WHITE,'f4')*g
    np.save(H+'/cache/united_globe.npy',C.round().astype('u1')); Image.fromarray(C.round().astype('u1')).save(H+'/cache/united_globe.png')
    d=np.asarray(draw(R,S,full,K).reduce(K)).astype(float)/255; Image.fromarray(((d-t)*use*127+128).clip(0,255).astype('u1')).resize((WD*6,HT*6),Image.NEAREST).save(H+'/cache/united_globe_rest.png')
