# own pictures for the Cessna 208B: FedEx (Feeder) and plain white.  The FedEx lettering is traced from dogsaysmoo/atr-72-500 Models/FDX.png (GPL); everything else is drawn here
import sys; W4='/work/w4'; sys.path[:0]=[W4,W4+'/dev/c208']
import bpy,numpy as np; from mathutils.bvhtree import BVHTree; from PIL import Image,ImageDraw,ImageFont,ImageFilter; from acn import parse; from geo import *; from doors import *
OUT=W4+'/dev/c208/paint/'; ob={o['name']+o['tex']:o for o in parse(W4+'/xml/c208.ac')[0]}
class Skin: # the painted parts with their picture coordinates: a point on the side is looked up on the model itself
    def __init__(s,n):
        s.T=[];s.U=[]
        for o in ob.values():
            if o['name']!=n: continue
            for _,_,q in o['S']:
                for k in range(1,len(q)-1): t=(q[0],q[k],q[k+1]); s.T.append([(o['V'][a[0]][0],-o['V'][a[0]][2],o['V'][a[0]][1]) for a in t]); s.U.append([a[1:] for a in t])
        s.T=np.array(s.T); s.U=np.array(s.U); s.b=BVHTree.FromPolygons([tuple(v) for v in s.T.reshape(-1,3)],[(i*3,i*3+1,i*3+2) for i in range(len(s.T))]); s.ray_cast=s.b.ray_cast
    def uv(s,x,z,r):
        g=1 if r else -1; h=s.b.ray_cast((x+.0007,g*3,z),(0,-g,0),3)
        if h[0] is None: return None
        a,b,c=s.T[h[2]]; n=np.cross(b-a,c-a); p=np.array(h[0]); w=np.array([np.cross(b-p,c-p)@n,np.cross(c-p,a-p)@n,np.cross(a-p,b-p)@n])/(n@n); return tuple(w@s.U[h[2]])
hb,pb=Skin('Hull'),Skin('Pod')
def at(bv,x,z,r): q=bv.uv(x,z,r); return 1 if q else 0
Q=2; WHITE,PURPLE,ORANGE=(232,232,232),(42,0,123),(255,90,0)
px=lambda uv:(uv[0]*W*Q,(1-uv[1])*H*Q)
def onhull(P,r): return [px(q) for q in(hb.uv(x,z,r) for x,z in P) if q]
def onpod(P,r): return [px(q) for q in(pb.uv(x,z,r) for x,z in P) if q]
def dens(P,n=30): # more points along the edges, so that the outline follows the curved skin
    R=[]
    for (a,b),(c,d) in zip(P,P[1:]+P[:1]): R+=[(a+(c-a)*t/n,b+(d-b)*t/n) for t in range(n)]
    return R
class Sheet:
    def __init__(s): s.im=np.zeros((H,W,3),'f4')+np.array(WHITE,'f4')
    def fill(s,f,col,a=1.): # f(draw) paints a mask at double size
        m=Image.new('L',(W*Q,H*Q)); f(ImageDraw.Draw(m)); m=np.asarray(m.reduce(Q)).astype('f4')[...,None]/255*a; s.im=s.im*(1-m)+np.array(col,'f4')*m
    def line(s,pts,w,col,a=1.): s.fill(lambda d:d.line(pts,fill=255,width=max(1,int(round(w*S*Q))),joint='curve'),col,a)
    def stamp(s,m,box,col,flip): # mask laid into a rectangle of the picture (pixels), mirrored for the right side
        x0,y0,x1,y1=[int(round(v)) for v in box]; m=m.transpose(Image.FLIP_LEFT_RIGHT) if flip else m; m=np.asarray(m.resize((x1-x0,y1-y0),Image.LANCZOS)).astype('f4')[...,None]/255; s.im[y0:y1,x0:x1]=s.im[y0:y1,x0:x1]*(1-m)+np.array(col,'f4')*m
# ---- lettering
g=Image.open('/work/originals/dogsaysmoo/atr-72-500/Models/FDX.png').convert('RGB').crop((1550,362,1796,444)); a=np.asarray(g).astype('f4'); o_=(((a-a.min())*0)+1)[...,0]; dW,dP,dO=[np.linalg.norm(a-np.array(c,'f4'),axis=2) for c in((253,253,253),PURPLE,ORANGE)]
def big(m): return Image.fromarray((m.clip(0,1)*255).astype('u1')).resize((g.width*10,g.height*10),Image.BICUBIC).filter(ImageFilter.GaussianBlur(4)).point(lambda v:max(0,min(255,int((v-127)*5+127))))
E0=next(x for x in range(60,g.width) if dO[20:60,x].min()<25 and dO[:, x].min()<25 and (dO[20:60,x]<60).mean()>.8) # first orange column
ink=dW/np.where(np.arange(g.width)[None]<E0,np.linalg.norm(np.array((253,)*3)-np.array(PURPLE)),np.linalg.norm(np.array((253,)*3)-np.array(ORANGE))); full=big(ink); A_=np.asarray(full)
ys,xs=np.nonzero(A_>127); bx=(xs.min(),ys.min(),xs.max()+1,ys.max()+1); full=full.crop(bx); cut=E0*10-bx[0]; fw,fh=full.size; print('lettering',full.size,'colour change at',round(cut/fw,3),'aspect',round(fw/fh,3))
part=lambda a,b:Image.composite(full,Image.new('L',full.size),Image.fromarray(np.tile(((np.arange(fw)>=a)&(np.arange(fw)<b)).astype('u1')*255,(fh,1))))
FED,EX=part(0,cut),part(cut,fw)
def text(t,font,h=400,track=0.):
    f=ImageFont.truetype(font,h); x=20; im=Image.new('L',(h*len(t)+200,h*2)); d=ImageDraw.Draw(im)
    for c in t: d.text((x,h//3),c,fill=255,font=f); x+=f.getlength(c)+track*h
    return im.crop(im.getbbox())
INTER='/usr/share/fonts/opentype/inter/Inter-%s.otf'; BOLD='/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf'
def flagpic(w=570,h=300):
    f=Image.new('RGB',(w,h),(238,238,238)); d=ImageDraw.Draw(f)
    for i in range(0,13,2): d.rectangle((0,h*i/13,w,h*(i+1)/13),fill=(178,34,52))
    d.rectangle((0,0,w*.4,h*7/13),fill=(60,59,110))
    for r in range(9):
        for c in range(6 if r%2==0 else 5): x=w*.4*(.09+.165*c+(.08 if r%2 else 0)); y=h*7/13*(.1+.1*r); d.ellipse((x-4,y-4,x+4,y+4),fill=(238,238,238))
    return f
# ---- the aircraft
SL=lambda x:x*SX                                                # numbers read off the unstretched source
LE=lambda z:np.interp(z,[1.58,3.14],[SL(4.655),SL(5.575)])        # leading edge of the fin
DG=lambda z:SL(4.655)-(1.58-z)*(SL(5.575)-SL(4.655))/(3.14-1.58)  # the same line continued down through the rear body
def boxof(r,x0,x1,z0,z1,where): # picture rectangle for lettering on the flat part of the side
    f=(lambda x,z:onhull([(x,z)],r)[0]) if where=='hull' else (lambda x,z:px(fin(x,0,z,r))); a,b,c,d=[f(*q) for q in((x0,z0),(x1,z0),(x0,z1),(x1,z1))]; return [v/Q for v in(min(a[0],c[0]),min(c[1],d[1]),max(b[0],d[0]),max(a[1],b[1]))]
def logo(sh,r,x0,w,z1,where,col): # x0 = front edge in metres
    h=w*fh/fw; b=boxof(r,x0,x0+w,z1-h,z1,where); sh.stamp(FED,b,col,r); sh.stamp(EX,b,ORANGE,r); return h
def common(sh,livery):
    for r in(1,0):
        f=lambda P,r=r:onhull(P,r)
        if livery=='FedEx':
            zs=np.linspace(-.13,.98,60); L=[]
            for z in zs:
                x=DG(z); L.append(f([(x,z)])[0] if at(hb,x,z,r)>0 else None)
            L=[q for q in L if q]; x0,y0=RH['R' if r else 'L']; top,bot=y0*Q,(y0+2.02*S)*Q; right=(x0+(6.42-X0)*S)*Q; sl=(L[0][0]-L[4][0])/(L[0][1]-L[4][1]); lo=(L[0][0]+(bot-L[0][1])*sl*1.0,bot); s2=(L[-1][0]-L[-5][0])/(L[-1][1]-L[-5][1]); hi=(L[-1][0]+(top-L[-1][1])*s2,top)
            sh.fill(lambda d:d.polygon([lo]+L+[hi,(right,top),(right,bot)],fill=255),PURPLE)
            a,b=FI['R' if r else 'L']; k=lambda x,z:px(fin(x,0,z,r)); sh.fill(lambda d:d.polygon([k(DG(.70),.70),k(DG(1.9),1.9),k(DG(3.3),3.3),k(6.42,3.3),k(6.42,.70)],fill=255),PURPLE)
        # rubber de-icing boot on the fin
        k=lambda x,z:px(fin(x,0,z,r)); sh.fill(lambda d:d.polygon([k(LE(1.66)-.2,1.66),k(LE(1.66)+.115,1.66),k(LE(3.03)+.095,3.03),k(LE(3.03)-.2,3.03)],fill=255),(30,31,33))
        # door joints; crew door window
        for n,(s,P) in D.items():
            if s!=(1 if r else -1): continue
            q=(onpod if n in('C2','C3') else onhull)(dens(P),r); sh.line(q+q[:2],.007,(96,97,100))
        if not r:
            for P in CLOSED: q=onpod(dens(P),r); sh.line(q+q[:2],.007,(96,97,100))
            for P in [D['C2'][1],D['C3'][1]]+CLOSED: # two latches above each pod door handle side
                xs_=[p[0] for p in P]; zt=max(p[1] for p in P); 
                for x in(min(xs_)+.14,max(xs_)-.14): sh.fill(lambda d:d.rectangle((*onpod([(x-.035,zt-.055)],r)[0],*onpod([(x+.035,zt-.075)],r)[0]),fill=255),(120,122,126))
            c=[(x,.46) for x in(.50,.64)]; a_,b_=onhull(c,0); sh.fill(lambda d:d.rounded_rectangle((a_[0],a_[1]-8,b_[0],b_[1]+8),radius=6,fill=255),(120,122,126)) # handle of the upper cargo door
        q=onhull(dens(WINDOW),r); sh.fill(lambda d:d.polygon(q,fill=255),(28,32,38)); sh.line(q+q[:2],.018,(52,54,57))
        a_,b_=onhull([(-2.66,.44),(-2.53,.44)],r); sh.fill(lambda d:d.rounded_rectangle((a_[0],a_[1]-9,b_[0],b_[1]+9),radius=6,fill=255),(130,132,136))
        # joints of the engine cover
        for P in([(-4.30,z) for z in np.linspace(-.17,.80,40)],[(x,.30) for x in np.linspace(-5.75,-4.30,40)]): sh.line(onhull(P,r),.005,(172,173,175))
        # pod: black rubber nose
        a,b=PO['R' if r else 'L']; sh.fill(lambda d:d.rectangle((0 if 0 else (a-8)*Q,(b-6)*Q,onpod([(-3.84,-.5)],r)[0][0],(b+345)*Q),fill=255),(30,31,33))
        if livery=='FedEx':
            h=logo(sh,r,-2.27,1.86,.915,'hull',PURPLE); t=FEEDER; hh=.20; w=hh*t.width/t.height*(1.0); x1=-2.27+1.86; sh.stamp(t,boxof(r,x1-w,x1,.915-h-.085-hh,.915-h-.085,'hull'),PURPLE,r)
            logo(sh,r,LE(1.93)+.17,1.10,2.10,'fin',(240,240,240))
            t=REG; b=boxof(r,4.44,5.40,.295,.575,'hull'); sh.stamp(t,b,(240,240,240),r); b=[int(round(v)) for v in boxof(r,4.10,4.36,.36,.50,'hull')]; f_=flagpic().resize((b[2]-b[0],b[3]-b[1]),Image.LANCZOS); f_=f_ if not r else f_; sh.im[b[1]:b[3],b[0]:b[2]]=np.asarray(f_).astype('f4')
FEEDER=text('Feeder',INTER%'Regular'); REG=text('N771FE',BOLD,track=.02)
for liv in sys.argv[1:] or ['FedEx','Default']:
    sh=Sheet(); common(sh,liv); Image.fromarray(sh.im.round().clip(0,255).astype('u1')).save(OUT+liv+'.png'); print(liv)
# ---- wings, tailplane, struts: white with black rubber on the leading edges
wv,tv=Skin('Wing'),Skin('Tailplane'); im=Image.new('L',(WW*4,WH*4)); d=ImageDraw.Draw(im); g_=Image.new('L',im.size); dg=ImageDraw.Draw(g_); P4=lambda uv:(uv[0]*WW*4,(1-uv[1])*WH*4)
def front(bv,y,w=0): # foremost point of the section at y
    q=[bv.ray_cast((-4 if y<20 else 0,-y,z),(1,0,0),12)[0] for z in np.arange(-.3,1.7,.006)]; return min((h[0],h[2]) for h in q if h)
for v,fn,ys,c0,c1 in((wv,wing,(1.15,2,3,4,5,6,7,7.55),.115,.15),(tv,tail,(.62,1.2,1.8,2.4,2.85),.085,.085)):
    for top in(True,False):
        L=[front(v,y,.35) for y in ys]; c=c0 if top else c1; q=[P4(fn(x+c,y,z+(.05 if top else -.03),top)) for (x,z),y in zip(L,ys)]; e=[P4(fn(x-.25,y,z,top)) for (x,z),y in zip(L,ys)]; d.polygon(q+e[::-1],fill=255)
# thin joints: front of the flap, flap end, and the spoiler panel ahead of the outer flap (places from the source model)
def jline(pts,top):
    q=[]
    for (x0,y0),(x1,y1) in zip(pts,pts[1:]):
        for t in np.linspace(0,1,12):
            x,y=x0+(x1-x0)*t,y0+(y1-y0)*t; h=wv.ray_cast((x*SX,-y,4 if top else -1),(0,0,-1 if top else 1),6)[0]
            if h: q.append(P4(wing(h[0],y,h[2],top)))
    dg.line(q,fill=150,width=6)
FL=[(-.813,1.0),(-.828,1.475),(-.908,4.086),(-.961,5.828),(-.50,5.828)]
for top in(True,False): jline(FL,top)
jline([(-.915,4.28),(-1.103,4.28),(-1.157,5.828),(-.961,5.828)],True)
im=Image.fromarray(np.maximum(np.asarray(im),np.asarray(g_)))
m=np.asarray(im.reduce(4)).astype('f4')[...,None]/255; a=np.zeros((WH,WW,3),'f4')+np.array(WHITE,'f4'); a=a*(1-m)+np.array((30,31,33),'f4')*m; Image.fromarray(a.round().astype('u1')).save(OUT+'wing.png')
# ---- wheel discs: left half main wheel, right half nose wheel
t=Image.new('RGB',(1024,512),(22,22,23)); d=ImageDraw.Draw(t)
for cx,n in((256,8),(768,6)):
    e=lambda r,c,x=cx,y=256:d.ellipse((x-r,y-r,x+r,y+r),fill=c); e(236,(178,181,185)); e(214,(150,153,158)); e(196,(205,207,210))
    for i in range(n): q=2*np.pi*i/n; x,y=cx+128*np.cos(q),256+128*np.sin(q); e(30,(70,72,75),x,y)
    e(78,(168,171,176)); e(52,(120,123,128)); e(26,(60,62,66))
t.resize((512,256),Image.LANCZOS).save(OUT+'tyre.png')
