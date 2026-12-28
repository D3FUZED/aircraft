# paint.py: airline paint for bake.py. Cargolux, drawn by us from looking at photos: the name with a free font (Liberation Sans Bold), the three cubes, stripes and flags as shapes. The same file in dev/b74f and dev/b48f.
# Every function gets the pieces of the picture with s (behind the nose), y (right) and z (above the ground) for every point.
import numpy as np, math; from PIL import Image,ImageDraw,ImageFont
FONT='/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf'; PX=48 # points a metre in the masks
def words(t,size,track=-.05,squash=1.): # a mask of a word: size = height of the letters' square in metres. Returns mask, width in metres, height of the base line from the bottom in metres
    f=ImageFont.truetype(FONT,int(size*PX)); x=0; P=[]
    for ch in t: P.append(x); x+=f.getlength(ch)+track*size*PX
    w=int(x-track*size*PX)+4; h=int(size*PX*1.35); im=Image.new('L',(w,h)); d=ImageDraw.Draw(im); base=int(size*PX*1.0)
    for ch,q in zip(t,P): d.text((q+2,base),ch,255,font=f,anchor='ls')
    w2=int(w*squash); return np.asarray(im.resize((w2,h),Image.LANCZOS)).astype('f4')/255,w2/PX,(h-base)/PX
def look(m,u,v): # mask at u metres from its left edge, v metres above its bottom
    h,w=m.shape; x=u*PX-.5; y=h-v*PX-.5; ok=(x>0)&(x<w-1.01)&(y>0)&(y<h-1.01); x=np.where(ok,x,0);y=np.where(ok,y,0); i=x.astype(int);j=y.astype(int); a=x-i;b=y-j
    return ((m[j,i]*(1-a)+m[j,np.minimum(i+1,w-1)]*a)*(1-b)+(m[np.minimum(j+1,h-1),i]*(1-a)+m[np.minimum(j+1,h-1),np.minimum(i+1,w-1)]*a)*b)*ok
def cubes(r,stroke=.27): # the three cubes round their common corner: full in `line`, faces left open. mask and its middle
    s=4; n=int(4.4*r*PX*s); im=Image.new('L',(n,n)); d=ImageDraw.Draw(im); c=n/2; k=PX*s; P=lambda x,y:(c+x*k,c-y*k)
    def hexa(cx,cy,q): return [P(cx+q*math.cos(math.radians(30+60*i)),cy+q*math.sin(math.radians(30+60*i))) for i in range(6)]
    C=[(0,r),(-r*math.cos(math.radians(30)),-r/2),(r*math.cos(math.radians(30)),-r/2)]
    for cx,cy in C: d.polygon(hexa(cx,cy,r*(1+stroke*.42)),fill=255)
    for cx,cy in C: # faces: rhombi between the spokes, made smaller round their own middle
        for a in(90,210,330):
            q=[(0,0),(r*math.cos(math.radians(a-60)),r*math.sin(math.radians(a-60))),(r*math.cos(math.radians(a)),r*math.sin(math.radians(a))),(r*math.cos(math.radians(a+60)),r*math.sin(math.radians(a+60)))]; m=(q[2][0]/2,q[2][1]/2); f=1-stroke*1.12; d.polygon([P(cx+m[0]+(x-m[0])*f,cy+m[1]+(y-m[1])*f) for x,y in q],fill=0)
    im=im.resize((n//s,n//s),Image.LANCZOS); return np.asarray(im).astype('f4')/255,n/s/PX/2
def cargolux(PS,Z,mix,rrect,seg,CFG):
    F=Z['F']; fl=Z['floor']; RED,BLUE,INK=((213,22,45),(30,128,194),(20,21,25)) if F else ((205,27,36),(26,70,164),(17,18,21)); BODY=(231,233,230) if F else None
    size=4.15 if not F else 4.25; m,wide,low=words('cargolux',size,-.055); s0=11.0 if not F else 11.5; base=5.30 if not F else 5.32 # the word begins behind the crew door
    end=s0+wide; cu,half=cubes(1.36 if not F else 1.42); cs,hs=cubes(.30); LEN=Z['len']
    if not F: up=lambda s:np.interp(s,[40,58,68],[0,.12,.50]); red=lambda s:(5.98+up(s),6.66+up(s)); blue=lambda s:(5.20+up(s),5.88+up(s))
    else:
        # Four lines in the view from the side, the same ones for body and fin, so that they meet at the fin's foot. The upper edge of the red comes up to the crown and goes on over the fillet to the front edge of the fin, where it closes in a point. Behind that it runs far above the fin, which is red up to its top.
        # The lower edge of the blue comes up to the crown where the fin ends (REAR), so the blue closes there and what is behind it stays white.
        X_=np.arange(-20,101,.1); K_=np.exp(-.5*(np.arange(-40,41)/11)**2); K_/=K_.sum(); smooth=lambda a,b:(lambda t:(lambda s:np.interp(s,X_,t)))(np.convolve(np.pad(np.interp(X_,a,b),40,'edge'),K_,'valid')) # a drawn curve, no corners
        REAR=Z['finfoot'][1]
        lo=smooth([0,50,56,61,65,68.5,71,72.7,75],[6.00,6.00,6.20,6.65,7.40,8.40,9.50,10.50,12.]); hi=smooth([0,51,54.5,56.5,58,59.3,60.3,61.2,61.8,62.3,63.5,66],[6.66,6.69,6.98,7.44,8.02,8.70,9.20,9.90,10.6,11.8,16.,40.]); red=lambda s:(lo(s),hi(s))
        under=smooth([0,50,56,61,65,68.5,70.6,REAR,74],[5.21,5.21,5.41,5.86,6.60,7.60,8.45,9.33,10.4]); line=smooth([0,64,68.5,71,75],[.09,.09,.16,.34,.55]); blue=lambda s:(under(s),lo(s)-line(s)) # `line`: the white one between them, wide on the fin
    fc=lambda h:(64.35,13.55) if not F else (69.75,13.65)
    for o in PS:
        s,y,z=o.s,o.y,o.z; det=np.clip(o.a/247.,0,1)
        if F and o.tex=='hull.png': det=np.where((s>LEN-11)[...,None],1-(1-det)*.35,det) # the plates by the tailplane hardly show under colour
        def put(col,t): o.a=o.a*(1-t[...,None])+np.array(col,'f4')*det*t[...,None]
        soft=lambda d:(d/o.px+.5).clip(0,1)
        if F and o.tex in('hull.png','fair.png','cowl.png','pylon.png','fin.png'): o.a=o.a*np.array(BODY,'f4')/247.
        if o.tex=='hull.png':
            sd=np.abs(y)>.04; band=lambda q,a,b:soft(z-q(s)[0])*soft(q(s)[1]-z)*soft(s-a)*soft(b-s)
            put(RED,band(red,end+.12,LEN)); put(BLUE,band(blue,end+.12,LEN-(0 if F else 5.2)))
            u=np.where(y<0,s-s0,end-s); put(INK,look(m,u,z-base+low)*sd)
            # flag of the European Union, the owner's small name by the nose
            a,b,c,d=9.35,10.35,8.02,8.69; t=soft(-rrect(s,z,a,b,c,d,.01))*sd; put((24,58,150),t)
            for k in range(12): q=math.radians(30*k); put((250,205,40),soft(.034-np.hypot(s-(a+b)/2-.225*math.cos(q),z-(c+d)/2-.225*math.sin(q)))*sd)
        elif o.tex=='fin.png':
            cx,cz=fc(0); hx=.5
            if F: put(RED,soft(z-lo(s))*soft(hi(s)-z)); put(BLUE,soft(blue(s)[1]-z))
            u=np.where(y<0,s-cx,cx-s); put((RED if not F else (238,240,238)),look(cu,u+half,z-cz+half))
            q=np.array(Z['fin']); te=np.interp(z,q[:,0],q[:,2]); a=te-1.62; t=soft(-rrect(s-te,z,-1.55,-.32,17.75,18.50,.01)); st=(np.floor((z-17.75)/.075)%2>0); put((240,242,244),t); put((40,110,190),t*st); put((200,40,50),soft(-rrect(s-te,z,-1.10,-.78,17.85,18.40,.08))) # flag of Luxembourg, far too small for the lion
        elif o.tex=='tip.png' and not F:
            q=Z['winglet']; u=np.where(y<0,s-q[0],q[0]-s); put(RED,look(cs,u+hs,z-q[1]+hs))
LIV={'Cargolux':cargolux}
