# paint.py : draws the white sheet of the 777F ourselves, 4096 x 1842, 54.6 pixels a metre (places: F.json from prep.py). No picture of anybody is read here: only the shape, from F.ac.
# Everything is placed by hand in metres: s = metres behind the nose, G = metres above the ground before finish.py tips the body, or a = metres along the skin from the top.
# Small signs are marks without words. Photos were only looked at.
import json,math,sys,numpy as np
from PIL import Image,ImageDraw
H='/work/dev/b77f/'; F=json.load(open(H+'F.json')); PX=F['PX']; SW,SH=4096,F['SHH']; ROW=F['ROW']; HB=F['HB']; FW=F['FW']; EW=F['EW']; EH=F['EH']; GR=5.768; S=2
# ---- where every pixel of the sheet lies on the aircraft
def ac(f):
    o=None; L=iter(open(f)); R=[]
    for l in L:
        w=l.split()
        if w[0]=='OBJECT': o=dict(n='',t='',V=[],F=[]); R.append(o)
        elif w[0]=='name': o['n']=l.split('"')[1]
        elif w[0]=='texture': o['t']=l.split('"')[1]
        elif w[0]=='numvert': o['V']=[tuple(map(float,next(L).split())) for _ in range(int(w[1]))]
        elif w[0]=='refs': o['F'].append([(int(q[0]),float(q[1]),float(q[2])) for q in (next(L).split() for _ in range(int(w[1])))])
    return R
pos=np.full((SH,SW,3),np.nan,np.float32)
for o in ac(H+'F.ac'):
    if o['t'] not in('body.png','skin.png') or 'door' in o['n']: continue
    for f in o['F']:
        for k in range(1,len(f)-1):
            t=(f[0],f[k],f[k+1]); U=np.array([(q[1]*SW,(1-q[2])*SH) for q in t]); X=np.array([(o['V'][q[0]][0]-F['X0'],-o['V'][q[0]][2],o['V'][q[0]][1]+GR) for q in t])
            x0,y0=np.floor(U.min(0)).astype(int); x1,y1=np.ceil(U.max(0)).astype(int); x0,y0=max(x0,0),max(y0,0); x1,y1=min(x1,SW),min(y1,SH)
            if x1<=x0 or y1<=y0: continue
            gx,gy=np.meshgrid(np.arange(x0,x1)+.5,np.arange(y0,y1)+.5); d=(U[1]-U[0])[0]*(U[2]-U[0])[1]-(U[1]-U[0])[1]*(U[2]-U[0])[0]
            if abs(d)<1e-6: continue
            b=((gx-U[0,0])*(U[2]-U[0])[1]-(gy-U[0,1])*(U[2]-U[0])[0])/d; c=((U[1]-U[0])[0]*(gy-U[0,1])-(U[1]-U[0])[1]*(gx-U[0,0]))/d; e=.3; m=(b>=-e/5)&(c>=-e/5)&(b+c<=1+e/5)
            pos[y0:y1,x0:x1][m]=(X[0]+b[...,None]*(X[1]-X[0])+c[...,None]*(X[2]-X[0]))[m]
if __name__=='__main__' and len(sys.argv)>1: np.save(sys.argv[1],pos)
def arc(sd,s,G): # height above the ground -> metres along the skin from the top
    r=0 if sd<0 else ROW; c=pos[r+8:r+ROW-16,int(s*PX+6),2]; ok=np.isfinite(c); i=np.where(ok)[0]; j=i[np.argmin(abs(c[ok]-G))]; return (j+.5)/PX
im=Image.new('RGB',(SW*S,SH*S),(253,253,253)); d=ImageDraw.Draw(im); q=lambda v:v*S
SEAM=(228,229,231); LAP=(236,237,238); EDGE=(196,198,201); GREY=(150,153,157); DARK=(52,54,58); RED=(196,58,52)
def P(sd,s,a): return (q(s*PX+6),q((0 if sd<0 else ROW)+8+a*PX))
def line(sd,p,col,w): d.line([P(sd,*t) for t in p],fill=col,width=max(1,round(q(w))),joint='curve')
def oval(sd,s,a,rs,ra,col,ring=None):
    x,y=P(sd,s,a); d.ellipse([x-q(rs*PX),y-q(ra*PX),x+q(rs*PX),y+q(ra*PX)],fill=col,outline=ring,width=round(q(1.2)))
def rect(sd,s0,a0,s1,a1,col=None,edge=None,r=.03,w=1.):
    x0,y0=P(sd,s0,a0); x1,y1=P(sd,s1,a1); d.rounded_rectangle([x0,y0,x1,y1],radius=q(r*PX),fill=col,outline=edge,width=max(1,round(q(w))))
R=3.1; A=math.pi*R
for sd in(-1,1):
    # joints of the skin: round the body and along it. Where they are is a guess, they are hardly to be seen
    for s in(3.72,10.2,16.6,23.4,30.6,37.4,44.6,51.6,58.2): line(sd,[(s,0),(s,A)],SEAM,1.5)
    for s in(7.9,13.4,20.,27.,34.,40.9 if sd>0 else 38.6,48.2,54.9): line(sd,[(s,0),(s,A*.62)],LAP,1.)
    for t,s0,s1 in((.20,3.7,58.2),(.40,3.7,58.2),(.655,3.7,23.4),(.655,39.,58.2),(.80,3.7,20.5),(.80,41.,55.)): line(sd,[(s0,A*t),(s1,A*t)],LAP,1.2)
    # nose cone with its strips against lightning
    line(sd,[(.952,0),(.952,A)],(190,193,197),2.4)
    for t in(.12,.37,.63,.88): line(sd,[(.25,A*t),(.9,A*t)],SEAM,1.)
    # front door: window, handle, small signs without words. It is cut out by the pipeline
    a1=arc(sd,6.74,5.17); at=arc(sd,6.74,7.10); m=(a1+at)/2; q_=lambda f: at+(a1-at)*f
    rect(sd,6.97,q_(.36),7.14,q_(.52),(34,38,44),(170,173,177),.07,1.4)
    rect(sd,6.55,q_(.52),6.83,q_(.60),(226,228,230),GREY,.02,1.); line(sd,[(6.60,q_(.56)),(6.78,q_(.56))],GREY,2.4)
    for s,f,w,col in((6.52,.40,.17,RED),(6.52,.435,.12,GREY),(6.60,.67,.16,GREY),(6.60,.70,.10,GREY),(6.42,.88,.12,RED)): line(sd,[(s,q_(f)),(s+w,q_(f))],col,1.7)
    # probes and ports beside and below the cockpit
    oval(sd,2.92,arc(sd,2.92,5.05),.055,.055,DARK,GREY)
    for s,G in((2.42,3.78),(2.82,3.92),(3.22,3.80)): 
        a=arc(sd,s,G); line(sd,[(s-.09,a),(s+.09,a+.02)],DARK,3.4)
    oval(sd,4.9,arc(sd,4.9,4.05),.045,.045,GREY)
# left: valves and outlets below the hold, looked up on photos
for sd,L_ in((-1,[(13.2,4.42,.10,(214,216,218)),(13.2,4.02,.10,(214,216,218)),(14.3,3.80,.075,DARK),(15.3,3.98,.075,DARK),(16.8,3.52,.07,DARK),(17.22,3.52,.07,DARK),(9.6,3.70,.05,GREY)]),(1,[(16.6,6.3,.06,DARK),(15.0,3.60,.07,DARK),(15.45,3.60,.07,DARK),(14.4,4.1,.05,GREY),(20.4,4.6,.05,GREY)])):
    for s,G,r,col in L_: oval(sd,s,arc(sd,s,G),r,r,col,GREY)
rect(-1,49.3,arc(-1,49.3,3.35)-.13,49.75,arc(-1,49.3,3.35)+.13,(70,72,76),GREY,.05) # outflow valve at the rear, left
for sd in(-1,1): # panels for the services: water, electricity, fuel. Thin outlines
    for s0,s1,G in((3.95,4.35,2.95),(11.2,11.6,2.9) if sd<0 else (19.3,19.7,3.0),(46.9,47.4,3.1),(53.4,53.9,4.4)): a=arc(sd,(s0+s1)/2,G); rect(sd,s0,a-.17,s1,a+.17,None,EDGE,.04,1.)
    # fairing under the wing: its edge and panels
    e=[(20.6,2.95),(21.6,3.55),(23.0,3.95),(25.0,4.1)]; line(sd,[(s,arc(sd,s,G)) for s,G in e],SEAM,1.6)
    e=[(36.2,4.05),(38.6,3.75),(40.0,3.2)]; line(sd,[(s,arc(sd,s,G)) for s,G in e],SEAM,1.6)
    for s in(22.6,25.1,27.4,36.4,38.4): line(sd,[(s,arc(sd,s,3.7)),(s,A)],SEAM,1.3)
    line(sd,[(22.,arc(sd,22.,2.65)),(27.4,arc(sd,27.4,2.65))],SEAM,1.3)
    # ramp of the air conditioning's inlet in the front of the fairing: it leads up into the body, so it gets darker towards the rear
    for k in range(12):
        t0,t1=k/12,(k+1)/12; g=int(196-108*t0); r=0 if sd<0 else ROW; c=lambda t,e: (20.06+.77*t,abs(sd)*((1.89+.14*t) if e<0 else (2.30+.14*t)),(-2.71-.25*t) if e<0 else (-2.47-.25*t)); Qp=[]
        for t,e in((t0,-1),(t1,-1),(t1,1),(t0,1)): s_,y_,z_=c(t,e); an=math.atan2(y_,-z_); Qp.append((q(s_*PX+6),q(r+8+(math.pi-an)*R*PX)))
        d.polygon(Qp,fill=(g,g,g+2))
    # tail end
    line(sd,[(61.3,0),(61.3,A)],EDGE,1.2); line(sd,[(58.2,A*.31),(61.1,A*.33)],SEAM,1.2); line(sd,[(58.2,A*.70),(61.1,A*.68)],SEAM,1.2)
# ---- fin: metal front edge, line of the rudder, panels
for k in(0,1):
    ox=k*FW; U=lambda s,z:(q((s+F['X0']-F['FX0'])*PX+ox+6),q(HB+4+(F['FZ1']-z)*PX)); Q=pos[HB+4:,ox:ox+FW]; Z=np.arange(3.6,12.36,.1); fr=[]
    for z in Z:
        row=Q[int((F['FZ1']-z)*PX)]; g=row[np.isfinite(row[:,0]),0]; fr.append((g.min(),g.max()) if len(g) else (np.nan,np.nan))
    fr=np.array(fr); ok=np.isfinite(fr[:,0]); Z=Z[ok]; fr=fr[ok]; f0=lambda z:np.interp(z,Z,fr[:,0]); f1=lambda z:np.interp(z,Z,fr[:,1]); ch=lambda z,t:f0(z)+(f1(z)-f0(z))*t
    if k==0: print('fin: front and rear edge at',[(round(float(z),1),round(float(f0(z)),2),round(float(f1(z)),2)) for z in(3.8,6,9,12)])
    zz=np.linspace(4.3,12.3,30); d.polygon([U(f0(z)-.3,z) for z in zz]+[U(f0(z)+.17,z) for z in zz[::-1]],fill=(203,206,210))
    d.line([U(f0(z)+.17,z) for z in zz],fill=(176,179,184),width=q(1))
    hin=lambda z:np.interp(z,[2.6,12.0],[56.6,61.55]); zz=np.linspace(2.75,12.0,20); d.line([U(hin(z),z) for z in zz],fill=(126,129,134),width=round(q(2.2))); d.line([U(hin(z)+.16,z) for z in zz],fill=SEAM,width=q(1))
    d.line([U(ch(12.05,0),12.05),U(ch(12.05,1),12.05)],fill=EDGE,width=q(1)); d.line([U(ch(5.55,.72),5.55),U(ch(5.55,1),5.55)],fill=EDGE,width=q(1))
    for t in(.17,.40): zz=np.linspace(3.9,12.0,16); d.line([U(ch(z,t),z) for z in zz],fill=LAP,width=q(1))
    for z in(4.9,6.6,8.3,10.0): d.line([U(ch(z,.05),z),U(hin(z),z+.45)],fill=LAP,width=q(1))
# ---- covers of the engines: joint between the front part and the sleeve of the reverser, latches, red line of the danger area, small marks
def E(k,x,a): return (q(2*FW+8+(k%2)*EW+(x-F['EX0'])*PX+6),q(HB+4+(k//2)*EH+a*PX))
RE=2.0; AE=math.pi*RE
for k in range(4):
    out_=k in(0,3)
    for x,col,w in((-4.62,EDGE,1.4),(-2.23,(204,206,209),1.6)): d.line([E(k,x,0),E(k,x,AE)],fill=col,width=round(q(w)))
    d.line([E(k,-4.62,AE*.965),E(k,1.,AE*.965)],fill=EDGE,width=round(q(1.4)))
    d.line([E(k,-3.35,AE*.60),E(k,-3.35,AE*.93)],fill=RED,width=round(q(2.)))
    for x,a,r in((-3.05,.70,.10),(-4.05,.68,.07),(-1.2,.56,.07)): c=E(k,x,AE*a); d.ellipse([c[0]-q(r*PX),c[1]-q(r*PX),c[0]+q(r*PX),c[1]+q(r*PX)],outline=GREY,fill=(238,239,240),width=q(1))
    if out_: a=E(k,-3.9,AE*.40); b=E(k,-3.35,AE*.40+.62); d.rounded_rectangle([a[0],a[1],b[0],b[1]],radius=q(3),outline=EDGE,width=round(q(1.2))) # flap to the oil
    for i,x in enumerate(np.linspace(-4.3,-.4,7)): a=E(k,x,AE*.955); d.rectangle([a[0],a[1],a[0]+q(7),a[1]+q(4)],fill=GREY)
    for w,x,a in((.16,-3.2,.63),(.12,-3.2,.645),(.14,-4.3,.55)): d.line([E(k,x,AE*a),E(k,x+w,AE*a)],fill=RED if x>-4 and w>.13 else GREY,width=round(q(1.4)))
im=im.resize((SW,SH),Image.BOX)
# end of the body, left only: the exhaust of the small turbine in a plate of bare metal. By place and not by angle, because the body is a thin blade there
def tail(a):
    s,g=pos[:ROW,:,0],pos[:ROW,:,2]; lay=lambda col,dist: a.__setitem__(slice(0,ROW),a[:ROW]*(1-(m:=np.where(np.isfinite(s),np.clip(dist*PX+.5,0,1),0))[...,None])+np.array(col,'f4')*m[...,None])
    ring=lambda cs,cg,rs,rg: (1-np.hypot((s-cs)/rs,(g-cg)/rg))*min(rs,rg) # the opening itself is in the shape: middle 61.92 behind the nose, 6.995 up
    lay((177,179,181),np.minimum(s-np.interp(g,[6.2,6.6,6.85,7.0,7.3,7.7],[62.45,61.80,61.46,61.40,61.60,62.2]),7.66-g))
    lay((128,129,131),ring(61.92,6.995,.385,.345)); lay((40,40,42),ring(61.92,6.995,.325,.29)); return a
im=Image.fromarray((tail(np.asarray(im).astype('f4'))+.5).clip(0,255).astype('u1')); im.save(H+'paint/Default.png'); print('sheet',im.size,'covered',int(np.isfinite(pos[...,0]).sum()))

# ---- one airline as a sample: Qatar Cargo. Signs from signs.py, drawn by us. No registration, no name of an aircraft
sys.path.insert(0,H); import signs
TOP,LOW,FINC,MAR,SLATE,BAND=(202,205,202),(251,250,247),(230,231,228),(124,27,67),(133,141,142),(196,201,199)
yy=np.arange(SH); K=np.zeros((SH,SW,3),np.float32); K[:]=TOP; G_=pos[...,2]; edge=5.17 # grey above the sill of the main deck, white below
for r in (0,ROW):
    b=slice(r,r+ROW); g=G_[b]; a0=np.array([np.interp(x,[0,6,60,63],[(math.pi-math.acos(max(-1,min(1,(z+.0)/R))))*1. for z in(-.02,-.6,-.6,-.6)]) for x in np.arange(SW)/PX]); fb=((np.arange(ROW)[:,None]-8)/PX>4.0+a0[None]*0+1.5); al=np.where(np.isfinite(g),np.clip((edge-g)*PX+.5,0,1),fb)
    K[b]=K[b]*(1-al[...,None])+np.array(LOW)*al[...,None]
K[HB:, :2*FW+4]=FINC
cv=Image.fromarray(np.clip(K+.5,0,255).astype('u1')).resize((SW*S,SH*S),Image.BICUBIC)
def put(sign,at,col,scale,clip=None): # at: place in the sign -> pixel of the sheet; scale: pixels of the sheet for 1 in the sign
    M=Image.new('L',cv.size,0); m=ImageDraw.Draw(M); one=1.
    for kind,pts,on in sign:
        Q_=[tuple(v*S for v in at(p[0],p[1])) for p in pts]
        if kind=='p': m.polygon(Q_,fill=255 if on else 0)
        else:
            w_=kind[1]*scale*S; m.line(Q_,fill=255,width=max(1,round(w_)),joint='curve')
            for a_,b_ in((Q_[0],Q_[1]),(Q_[-1],Q_[-2])): pass
    if clip: C_=Image.new('L',cv.size,0); ImageDraw.Draw(C_).rectangle([v*S for v in clip],fill=255); M=Image.fromarray(np.minimum(np.asarray(M),np.asarray(C_)))
    cv.paste(Image.new('RGB',cv.size,col),(0,0),M)
def body(sd,s0,s1,G0,G1,w): # a word between two places along the body, its feet at height G0 and its top at G1, laid on the skin; w: its width in letters
    a0,a1=arc(sd,(s0+s1)/2,G0),arc(sd,(s0+s1)/2,G1); r=0 if sd<0 else ROW
    return lambda x,y:((s0+(s1-s0)*x/w if sd<0 else s1-(s1-s0)*x/w)*PX+6, r+8+(a0+(a1-a0)*y)*PX)
for sd in(-1,1):
    f_=body(sd,7.80,22.15,5.20,7.50,6.60); put(signs.QATAR,f_,MAR,1)
    put(signs.CARGO,body(sd,*((11.25,19.70) if sd<0 else (10.10,18.55)),3.86,4.84,8.90),SLATE,8.45/8.9*PX)
    put(signs.ARAB,body(sd,24.8,31.2,7.12,8.08,6.45),SLATE,(31.2-24.8)/6.45*PX)
    # flag, small, behind the wing: white and maroon with a jagged edge. White is at the front on both sides, as on photos
    x0,x1=48.0,48.9; g0,g1=7.0,7.5; b_=body(-1,x0,x1,g0,g1,1.) if sd<0 else (lambda x,y,f=body(1,x0,x1,g0,g1,1.): f(1-x,y)); put([('p',[(0,0),(1,0),(1,1),(0,1)],1)],b_,(250,250,248),1); put([('p',[(1,0),(1,1)]+[p for i in range(9) for p in((.30,1-i/9),(.40,1-(i+.5)/9))]+[(.30,0)],1)],b_,(122,30,66),1)
# fin
def homography(A,B):
    M=[];b=[]
    for (x,y),(u,v_) in zip(A,B): M+=[[x,y,1,0,0,0,-u*x,-u*y],[0,0,0,x,y,1,-v_*x,-v_*y]]; b+=[u,v_]
    h=np.linalg.solve(np.array(M,float),np.array(b,float)); return lambda x,y:((h[0]*x+h[1]*y+h[2])/(h[6]*x+h[7]*y+1),(h[3]*x+h[4]*y+h[5])/(h[6]*x+h[7]*y+1))
hm=homography(signs.SHEET,signs.FIN)
for k in(0,1):
    def at(x,y,k=k): s,z=hm(x,y); return ((s+F['X0']-F['FX0'])*PX+k*FW+6,HB+4+(F['FZ1']-z)*PX)
    box=(k*FW,HB,k*FW+FW-1,SH-1); put(signs.stripes(),at,BAND,1,box); put(signs.HEAD,at,MAR,1,box)
# engines: grey, with a small head on both sides
K2=Image.new('RGB',cv.size,TOP); m=Image.new('L',cv.size,0); ImageDraw.Draw(m).rectangle([(2*FW+4)*S,HB*S,SW*S,SH*S],fill=255); cv.paste(K2,(0,0),m)
for k in range(4):
    def at(x,y,k=k): c=E(k,-3.95+x*.0031,AE*.335+(y-40)*.0031); return (c[0]/S,c[1]/S)
    e0=E(k,F['EX0'],0); e1=E(k,F['EX0']+F['EW']/PX,AE); box=(e0[0]/S,e0[1]/S,e1[0]/S-4,e1[1]/S)
    put([('p',signs.curve([(x1,y,1),(x0,y-4,1),(x0,y+4,1)]),1) for y,x0,x1 in((150,150,330),(190,110,290),(230,70,250),(270,40,210),(310,20,170),(350,10,130),(390,0,100))],at,BAND,1,box); put(signs.HEAD,at,MAR,1,box)
white=np.asarray(im,np.float32)/253.; q=np.asarray(cv.resize((SW,SH),Image.BOX),np.float32)*np.minimum(1,white); Image.fromarray(np.clip(q+.5,0,255).astype('u1')).save(H+'paint/Qatar.png'); print('Qatar done')
