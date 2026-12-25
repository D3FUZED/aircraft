# Letters, logos and flags as sharp masks, in metres. KLM and UNITED: corner places read off the background aircraft's sheets (fgdata AI/Aircraft/738, KLM by Gooneybird and UnitedAirlines, GPL v2); "Alaska" from art_title.py; other words in the free fonts Inter and Liberation Sans (SIL OFL); flags are plain facts.
import os,math,numpy as np
from PIL import Image,ImageDraw,ImageFont
H=os.path.dirname(os.path.abspath(__file__)); S=240 # points per metre
FONT={'inter':'Inter-Medium','interb':'Inter-Bold','inters':'Inter-SemiBold','lib':'LiberationSans-Regular','libb':'LiberationSans-Bold'}
def fpath(n):
    import subprocess; return subprocess.run(['fc-match','-f','%{file}',{'inter':'Inter:medium','interb':'Inter:bold','inters':'Inter:semibold','lib':'Liberation Sans','libb':'Liberation Sans:bold'}[n]],capture_output=True,text=True).stdout
FP={}
class Sign: # mask (0..1) with its lower left corner at (0,0); w,h in metres
    base=0.
    def __init__(s,a,sc): s.a=a.astype('f4'); s.sc=sc; s.h,s.w=a.shape[0]/sc,a.shape[1]/sc
    def at(s,u,v): # u to the right, v up, metres
        x=u*s.sc-.5; y=(s.h-v)*s.sc-.5; H_,W_=s.a.shape; ok=(x>-1)&(y>-1)&(x<W_)&(y<H_); o=np.zeros(np.shape(u),'f4'); x,y=x[ok],y[ok]; i=np.floor(x).astype(int); j=np.floor(y).astype(int); f,g=x-i,y-j; a=np.pad(s.a,1); i+=1; j+=1; o[ok]=(a[j,i]*(1-f)+a[j,i+1]*f)*(1-g)+(a[j+1,i]*(1-f)+a[j+1,i+1]*f)*g; return o
def _down(im,k): return Sign(np.asarray(im.reduce(4)).astype('f4')/255,k)
def text(t,cap,font='interb',width=None,space=0,slant=0): # cap: height of the capitals in metres
    if font not in FP: FP[font]=fpath(font)
    px=800; f=ImageFont.truetype(FP[font],px); b=f.getbbox('H'); hc=b[3]-b[1]; k=cap*S*4/hc; f=ImageFont.truetype(FP[font],max(8,int(round(px*k)))); b=f.getbbox('H'); top=b[1]; hc=b[3]-b[1]; pen=0; xs=[]
    for c in t: xs.append(pen); pen+=f.getlength(c)+space*hc
    W=int(pen+hc*.6)+8; im=Image.new('L',(W+W%4,int(hc*1.5)//4*4),0); d=ImageDraw.Draw(im); y0=int(hc*.08)
    for c,x in zip(t,xs): d.text((x+4,y0-top),c,font=f,fill=255)
    if slant: im=im.transform((im.width+int(im.height*slant)//4*4,im.height),Image.AFFINE,(1,slant,-slant*hc,0,1,0),Image.BICUBIC)
    a=np.asarray(im); c=np.nonzero(a.max(0)>40)[0]; im=im.crop((max(0,c[0]-4),0,c[0]-4+(c[-1]+9-c[0]+3)//4*4,im.height))
    if width: im=im.resize((int(width*S)*4,im.height),Image.LANCZOS)
    s=_down(im,S*hc/(cap*S*4)*1.); s=Sign(s.a,s.a.shape[0]/(im.height/hc*cap)); s.base=s.h-(y0+hc)/hc*cap; s.cap=cap
    if width: s.scx=s.a.shape[1]/width; a=np.asarray(Image.fromarray(s.a,'F').resize((int(round(width*s.sc)),s.a.shape[0]),Image.LANCZOS)).clip(0,1); b=s.base; s=Sign(a,s.sc); s.base=b; s.cap=cap
    return s
def poly(shapes,w,h,flipy=True,sc=S): # shapes: list of (kind, points, on)
    k=sc*4; im=Image.new('L',(int(math.ceil(w*sc))*4,int(math.ceil(h*sc))*4),0); d=ImageDraw.Draw(im); T=lambda p:[(x*k,im.height-y*k) for x,y in p]
    for kind,p,on in shapes:
        if kind=='p': d.polygon(T(p),fill=255*on)
        else: (x,y,r)=p; q=T([(x,y)])[0]; d.ellipse([q[0]-r*k,q[1]-r*k,q[0]+r*k,q[1]+r*k],fill=255*on)
    s=_down(im,sc); s.base=0; return s
def klm(cap): # cap: height of the letters
    k=cap/17.2; X=lambda x:(x-692)*k; Y=lambda y:(691.7-y)*k; P=lambda *q:[(X(a),Y(b)) for a,b in q]; T,B=674.5,691.7; R=lambda a,b,c,d:P((a,b),(c,b),(c,d),(a,d))
    sh=[('p',R(692,T,698.2,B),1),('p',P((698.2,680.6),(704.1,T),(710.9,T),(704.6,682.35),(712.1,B),(704.8,B),(698.2,685.3)),1),('p',R(713.1,T,719.1,B),1),('p',R(713.1,687.5,730.1,B),1),
        ('p',P((732.1,T),(743.0,T),(745.9,683.9),(748.8,T),(759.2,T),(759.2,B),(753.15,B),(753.15,679.6),(749.1,B),(742.2,B),(738.1,679.6),(738.1,B),(732.1,B)),1),
        ('p',R(713.0,666.15,738.7,671.1),1),('p',R(724.85,651.2,726.85,658.5),1),('p',R(722.35,654.2,729.35,656.3),1)]+[('c',(X(x),Y(661.5),3.75*k),1) for x in(713.05,721.6,730.1,738.65)]
    return poly(sh,67.4*k,40.8*k)
def united(cap):
    k=cap/27.6; X=lambda x:(x-195)*k; Y=lambda y:(230.9-y)*k; P=lambda q:[(X(a),Y(b)) for a,b in q]; T,B=203.3,230.9; R=lambda a,b,c,d:P([(a,b),(c,b),(c,d),(a,d)]); E=lambda x,y,a,b,t0,t1:[(x+a*math.cos(t),y-b*math.sin(t)) for t in np.radians(np.linspace(t0,t1,60))]
    U=[(195,T)]+[(195,218.5)]+E(208.3,218.5,13.3,12.4,180,270)[1:]+E(215.3,218.5,13.3,12.4,270,360)+[(228.6,T),(220,T),(220,218.3)]+E(214.2,218.3,5.8,6.3,0,-90)+E(209.4,218.3,5.8,6.3,-90,-180)+[(203.6,T)]
    N_=[(244.9,T),(253.7,T),(270.2,219.6),(270.2,T),(278.7,T),(278.7,B),(270.0,B),(253.2,214.3),(253.2,B),(244.9,B)]
    D=[(413.8,T)]+E(433.4,217.1,14.0,13.8,90,-90)+[(413.8,B)]; Di=[(422.2,209.6)]+E(432.2,217.1,7.6,7.5,90,-90)+[(422.2,224.6)]
    U=[(x,y) for x,y in U]; sh=[('p',P(U),1),('p',P(N_),1),('p',R(297.9,T,306.7,B),1),('p',R(322,T,353.3,209.6),1),('p',R(333.2,T,342,B),1),('p',R(368.8,T,376.9,B),1),('p',R(368.8,T,397.3,209.6),1),('p',R(368.8,214.2,394.2,220),1),('p',R(368.8,224.7,397.3,B),1),('p',P(D),1),('p',P(Di),0)]
    return poly(sh,252.6*k,27.6*k)
def alaska(): # as in the background sheet: 25.05 points per metre there, 8 times as many here
    a=np.load(H+'/cache/alaska_title.npy'); s=Sign(a,8*1024/40.881); return s
def usflag(u,v,w,h): # colour and cover at places u,v from the lower left corner
    a=((u>=0)&(u<=w)&(v>=0)&(v<=h)).astype('f4'); st=((h-v)/(h/13)).astype(int).clip(0,12); c=np.where((st%2==0)[...,None],[178,34,52],[236,236,236]).astype('f4'); can=(u<w*.4)&(v>h*6/13); c=np.where(can[...,None],[42,50,104],c); x=(u/(w*.4)*5.5)%1-.5; y=((h-v)/(h*7/13)*4.5)%1-.5; c=np.where((can&(np.hypot(x*1.2,y)<.24))[...,None],[225,225,232],c); return c,a
def nlflag(u,v,w,h): a=((u>=0)&(u<=w)&(v>=0)&(v<=h)).astype('f4'); return np.where((v>h*2/3)[...,None],[200,30,45],np.where((v>h/3)[...,None],[238,238,238],[33,70,139])).astype('f4'),a
def euflag(u,v,w,h):
    a=((u>=0)&(u<=w)&(v>=0)&(v<=h)).astype('f4'); s=np.zeros(np.shape(u),bool)
    for i in range(12): s|=np.hypot(u-w/2-h/3*math.sin(i*math.pi/6),v-h/2-h/3*math.cos(i*math.pi/6))<h*.055
    return np.where(s[...,None],[250,205,20],[0,51,153]).astype('f4'),a
if __name__=='__main__':
    L=[klm(.44),united(1.1),alaska(),text('Royal Dutch Airlines',.29,'inters',4.1),text('N556AS',.28,'interb',space=.08),text('PH-BXZ',.3,'inters'),text('The Flying Dutchman',.17,'inters',slant=0)]; W=max(s.a.shape[1] for s in L); M=Image.new('L',(W,sum(s.a.shape[0]+10 for s in L)),60); y=0
    for s in L: M.paste(Image.fromarray((s.a*255).clip(0,255).astype('u1')),(0,y)); y+=s.a.shape[0]+10; print(round(s.w,2),round(s.h,2),s.a.shape)
    M.save(H+'/cache/signs.png')
