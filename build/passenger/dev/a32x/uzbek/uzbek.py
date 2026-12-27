# uzbek.py: Uzbekistan Airways, drawn sharper on top of the sheets that mkpaint.py and dev/b78/cowl.py made. Run it before paint.sh.
#   a320.png a20n.png a21n.png   the name, the type and the registration written again: they came from a small picture, lay over the lower edge of the windows and had smudges
#   b788.png b763.png           only the yellow of the disc
#   leap.png cfm56.png genx.png  engine covers in their blue with the bird in its disc on both sides, laid on by place: every point asks where it is on the engine
# The bird comes from fgdata AI/Aircraft/767/Textures/UzbekistanAirways (GPL v2), the letters are Liberation Sans and Inter (SIL OFL).
import os,sys,subprocess; D=os.path.dirname(os.path.abspath(__file__)); W=os.path.dirname(os.path.dirname(os.path.dirname(D))); sys.path[:0]=[W,W+'/dev/b78']
import numpy as np; from PIL import Image,ImageDraw,ImageFont,ImageFilter
from aifit import tris
R=os.path.join(os.path.dirname(W),'src')+'/'; LV=R+'legoboyvdlp/a320-family-liveries/Liveries/'; FUS=R+'legoboyvdlp/a320-family/Models/Fuselage/res/'; AI=R+'flightgear/fgdata/AI/Aircraft/'
BLUE=(0,150,215); NAVY=(0,45,98); YELLOW=(255,196,20); GREEN=(46,145,62); RED=(214,36,40); MIR=1770
rgb=lambda p:np.asarray(Image.open(p).convert('RGB')).astype('f4')
def font(f,px): return ImageFont.truetype(subprocess.run(['fc-match','-f','%{file}',f],capture_output=True,text=True).stdout,px)
def word(t,f,w,h): # mask of w x h points: capitals fill it
    q=font(f,600); b=q.getbbox('H'); im=Image.new('L',(int(q.getlength(t))+200,b[3]-b[1]+40)); ImageDraw.Draw(im).text((90,20-b[1]),t,font=q,fill=255); a=np.asarray(im); x=np.nonzero(a.max(0)>20)[0]; k=h/(b[3]-b[1]); p=round(20*k); im=im.crop((x[0],0,x[-1]+1,im.height)).resize((w,h+2*p),Image.LANCZOS); return np.asarray(im)/255.,p
def write(I,B,t,f,x0,x1,r0,r1,wipe,col=NAVY): # rows r0..r1 are the capitals on the left side; wipe=(x,x,row,row) becomes the plain white sheet again
    m,p=word(t,f,x1-x0,r1-r0); a,b,c,d=wipe
    for s in (0,1):
        rows=slice(c,d) if not s else slice(MIR-d,MIR-c); I[rows,a:b]=B[rows,a:b]; g=m if not s else m[::-1,::-1]; q=slice(r0-p,r0-p+len(g)) if not s else slice(MIR-r1-p,MIR-r1-p+len(g)); e=g[...,None]; I[q,x0:x1]=I[q,x0:x1]*(1-e)+np.array(col,'f4')*(B[q,x0:x1]/255)*e
def amber(I): # the yellow of the disc on the fin is lemon in the small picture, amber on the aircraft
    w=((I[...,0]-215)/30).clip(0,1)*((I[...,1]-I[...,2]-60)/90).clip(0,1); I=I.copy(); I[...,1]*=1-.115*w; I[...,2]+=20*w; return I
def body():
    for n,p in (('b788',W+'/dev/b78/b788_UzbekistanAirways.png'),('b763',W+'/dev/b763/paint/UzbekistanAirways.png')): Image.fromarray(amber(rgb(p)).round().clip(0,255).astype('u1')).save(f'{D}/{n}.png',compress_level=3); print(n)
    P=os.path.dirname(D)+'/paint/'
    for t,base,name,kind,reg in (('a320','a320',(690,1284),('AIRBUS A320',2758,2972),('UK32016',3282,3424)),('a20n','a320',(690,1284),('AIRBUS A320neo',2758,3028),('UK32029',3282,3424)),('a21n','a21n',(588,1088),('AIRBUS A321neo',2966,3192),('UK32101',3405,3525))):
        I,B=rgb(f'{P}{base}/UzbekistanAirways.png'),rgb(f'{P}{base}/Default.png'); x0,x1=name
        write(I,B,'UZBEKISTAN','Liberation Sans:bold:italic',x0,x1,429,496,(x0-50,x1+40,340,510)); k,a,b=kind; write(I,B,k,'Liberation Sans:bold:italic',a,b,430,448,(a-30,b+30,(414 if t=='a21n' else 420),462)); k,a,b=reg; write(I,B,k,'Inter:semibold',a,b,428,460,(a-6,b+16,418,470))
        im=Image.fromarray(amber(I).round().clip(0,255).astype('u1'))
        if t=='a20n': im=tips(im)
        im.save(f'{D}/{t}.png',compress_level=3); print(t,flush=True)
def tips(im): # the A320neo has tall wing tips: blue, and white and green at the foot
    sys.path.insert(0,os.path.dirname(D)); import mkbody; _,F=mkbody.scan(FUS+'A320-216.ac'); S=im.width; I=np.asarray(im).astype('f4'); m=Image.new('L',im.size); d=ImageDraw.Draw(m)
    for f in F:
        if f['o']=='Sharklet' and np.mean([q[2] for q in f['p']])>.62: u=[(r[1]*S,(1-r[2])*S) for r in f['r']]; d.polygon(u,fill=255); d.line(u+[u[0]],fill=255,width=7)
    lum=I.mean(2,keepdims=True)/255; return Image.fromarray(np.where((np.asarray(m)>0)[...,None],np.array(BLUE,'f4')*lum.clip(.55,1),I).round().clip(0,255).astype('u1'))
def bird(side): # the disc of 1 x 1, nose of the aircraft to the left (side 0) or right (1): colours, 480 x 480
    a=Image.open(AI+'767/Textures/UzbekistanAirways/763-tex.png').convert('RGB'); x,y=((928.5,847.5),(84.5,105.5))[side]; r=36; c=a.crop((round(x-r),round(y-r),round(x+r),round(y+r))); A=np.asarray(c.resize((r*16,r*16),Image.BICUBIC).filter(ImageFilter.GaussianBlur(3))).astype('f4'); g=((A[...,1]-A[...,0])>-35)&(A[...,0]<170); n=r*16; Y,X=np.mgrid[:n,:n]
    y_=(A[...,0]>190)&(A[...,1]>150)|g; q=y_&(np.hypot(X-n/2,Y-n/2)<n*.6); yy,xx=np.nonzero((A[...,0]>200)&(A[...,1]>170)); cx,cy=(xx.min()+xx.max())/2,(yy.min()+yy.max())/2; rr=(np.ptp(xx)+np.ptp(yy))/4; print('disc',side,round(cx/8-r,1),round(cy/8-r,1),round(rr/8,1)); g&=np.hypot(X-cx,Y-cy)<rr*.86; return g,cx,cy,rr
BIRDS=[bird(0),bird(1)]
def stamp(u,v,side): # u to the right, v up, in radii of the yellow disc -> colour, cover
    g,cx,cy,rr=BIRDS[side]; d=np.hypot(u,v); x=(cx+u*rr).round().astype(int).clip(0,g.shape[1]-1); y=(cy-v*rr).round().astype(int).clip(0,g.shape[0]-1); c=np.where(g[y,x][...,None],GREEN,YELLOW).astype('f4'); return np.where((d>1)[...,None],np.array(RED,'f4'),c),d<1.05
def covers(out,ac,sheet,names,xc,r,tint,k=3): # by place, k x k points for each point of the sheet
    im=Image.open(sheet).convert('RGB'); a=np.asarray(im).astype('f4'); S=a.shape[0]
    if tint: a=tint(a)
    P,U,N=tris(ac); m=np.isin(N,names); P,U=P[m],U[m]; ax=np.where(P[:,:,2].mean(1)>0,1,-1); mid={s:(P[ax==s][:,:,2].min()+P[ax==s][:,:,2].max())/2 for s in (-1,1)}; yc=(P[:,:,1].min()+P[:,:,1].max())/2; n=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]); c=P.mean(1); z=c[:,2]-np.where(ax>0,mid[1],mid[-1]); rad=np.stack([c[:,1]-yc,z],1); ok=((n[:,1:]*rad).sum(1)*FLIP>0)&(np.hypot(*rad.T)>RMIN*np.abs(P[:,:,1]-yc).max())
    M=S*k; acc=np.zeros((S*k,S*k,3),'f4') if S*k<=6200 else None; cov=np.zeros((S*k,S*k),bool); cnt=[0,0]
    for p,u,zz in zip(P[ok],U[ok],z[ok]):
        if p[:,0].min()>xc+r*1.1 or p[:,0].max()<xc-r*1.1 or np.abs(p[:,1]-yc).min()>r*1.1: continue
        side=0 if zz>0 else 1; q=np.stack([(u[:,0]%1)*M-.5,((1-u[:,1])%1)*M-.5],1); lo=np.floor(q.min(0)).astype(int).clip(0); hi=np.ceil(q.max(0)).astype(int).clip(None,M-1); X,Y=np.meshgrid(np.arange(lo[0],hi[0]+1),np.arange(lo[1],hi[1]+1)); T=(q[1,1]-q[2,1])*(q[0,0]-q[2,0])+(q[2,0]-q[1,0])*(q[0,1]-q[2,1])
        if abs(T)<1e-9: continue
        A=((q[1,1]-q[2,1])*(X-q[2,0])+(q[2,0]-q[1,0])*(Y-q[2,1]))/T; B=((q[2,1]-q[0,1])*(X-q[2,0])+(q[0,0]-q[2,0])*(Y-q[2,1]))/T; C=1-A-B; e=1e-3; i=(A>=-e)&(B>=-e)&(C>=-e); x=A*p[0,0]+B*p[1,0]+C*p[2,0]; y=A*p[0,1]+B*p[1,1]+C*p[2,1]; u_=(x-xc)/r*(1 if side==0 else -1); v_=(y-yc-LIFT)/r; col,w=stamp(u_,v_,side); w&=i; acc[Y[w],X[w]]=col[w]; cov[Y[w],X[w]]=True; cnt[side]+=1
    f=cov.reshape(S,k,S,k).mean((1,3),dtype='f4')[...,None]; s=acc.reshape(S,k,S,k,3).sum((1,3))/(k*k); a=a*(1-f)+s; Image.fromarray(a.round().clip(0,255).astype('u1')).save(f'{D}/{out}.png'); print(out,'faces left/right',cnt,'points',int(f.sum()),'middle',mid,round(yc,2),flush=True)
FLIP,RMIN,LIFT=1,.8,0
if __name__=='__main__':
    what=sys.argv[1:] or ['body','leap','cfm56','genx']
    if 'body' in what: body()
    if 'leap' in what:
        def t(a): # what bake.py's cowl() does with "cowl": white covers in the airline's colour
            import importlib.util; src=open(W+'/bake.py').read(); i=src.index('def cowl(im,c)'); ns={'np':np,'Image':Image}; exec(src[i:src.index('\ndef ',i+5)],ns); return np.asarray(ns['cowl'](Image.fromarray(a.astype('u1')),BLUE)).astype('f4')
        covers('leap',FUS+'CFMLEAP1A.ac',LV+'CFM-NEO/2k/CFM-LEAP-white.png',['EngineLEAPL','EngineLEAPR','ReverserLDoorLEAP','ReverserRDoorLEAP'],-5.85,.42,t)
    if 'cfm56' in what: covers('cfm56',FUS+'CFM56.ac',os.path.dirname(D)+'/paint/engine/UzbekistanAirways.png',['EngineCFM56L','EngineCFM56R']+[f'Reverser{s}Door{i}' for s in 'LR' for i in (1,2,3,4)],-5.85,.42,None)
    if 'genx' in what: covers('genx',R+'iskenderwang/787-family/Models/GEnx.ac',W+'/dev/b78/GEnx_Uzbek.png',['no1enge','no2enge','lhreverser','rhreverser'],-5.5,.60,None)
