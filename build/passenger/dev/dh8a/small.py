# usage: small.py  -> dev/dh8a/small.png: glass, wheel hubs and lamps, 4 x 2 metres at 256 pixels a metre, drawn by formula at the places of sheet.py (SM)
import sys,math,numpy as np
from PIL import Image,ImageDraw,ImageFilter
H='/work/'; sys.path.insert(0,H+'dev/dh8a')
from sheet import SM,nose_glass
K,Q=256,4; o=Image.new('RGB',(4*K,2*K),(120,120,120))
def put(n,f): # f draws on a sheet of its own, four times as fine; u, v from 0 to 1, v downward
    x,y,w,h=SM[n]; W,G=int(round(w*K))+8,int(round(h*K))+8; im=Image.new('RGB',(W*Q,G*Q)); d=ImageDraw.Draw(im); P=lambda u,v:(4*Q+u*w*K*Q,4*Q+v*h*K*Q); im=f(im,d,P,(W*Q,G*Q)) or im; o.paste(im.resize((W,G),Image.LANCZOS),(int(round(x*K))-4,int(round(y*K))-4))
def shade(top,bottom,size): a=np.linspace(0,1,size[1])[:,None,None]; return Image.fromarray(np.broadcast_to(np.array(top,'f4')*(1-a)+np.array(bottom,'f4')*a,(size[1],size[0],3)).round().astype('u1').copy())
def poly(im,P,q,c,soft): # a soft shape
    m=Image.new('L',im.size); ImageDraw.Draw(m).polygon([P(*p) for p in q],fill=255); im.paste(Image.new('RGB',im.size,c),(0,0),m.filter(ImageFilter.GaussianBlur(soft)))
def side(im,d,P,z): # through the side pane: the seat, the wall behind it with its instruments, the light of the other side
    im=shade((58,57,54),(84,81,77),z); poly(im,P,[(.0,1.1),(.0,.55),(.10,.42),(.20,.50),(.26,1.1)],(64,62,59),9); poly(im,P,[(.30,1.1),(.31,.38),(.36,.20),(.45,.17),(.51,.30),(.55,1.1)],(44,42,41),7); poly(im,P,[(.76,1.1),(.76,.12),(1.0,.12),(1.0,1.1)],(84,79,73),9)
    for u,w,v0,v1,c in((.575,.020,.22,1.0,(98,94,87)),(.625,.035,.35,1.0,(66,62,58)),(.665,.012,.25,1.0,(110,106,98)),(.71,.030,.30,1.0,(72,68,63))): poly(im,P,[(u,v1),(u,v0),(u+w,v0),(u+w,v1)],c,4) # pipes and boxes behind the seat
    for v in np.arange(.34,.88,.085): poly(im,P,[(.845,v),(.935,v),(.935,v+.032),(.845,v+.032)],(56,53,50),3)
    poly(im,P,[(-.02,-.1),(1.02,-.1),(1.02,.10),(-.02,.06)],(44,42,41),10); return im
def front(im,d,P,z): # through the windscreen: the shield over the instruments, two head rests, the panel above; u runs from the middle outward
    im=shade((55,54,52),(90,87,83),z); poly(im,P,[(-.1,1.1),(-.1,.62),(.35,.58),(.8,.66),(1.1,.78),(1.1,1.1)],(39,39,38),7); poly(im,P,[(.10,.66),(.16,.32),(.48,.30),(.44,.70)],(112,116,117),13); poly(im,P,[(.40,.62),(.42,.25),(.50,.15),(.62,.15),(.68,.27),(.70,.64)],(48,46,45),8); poly(im,P,[(-.1,-.1),(1.1,-.1),(1.1,.10),(.5,.16),(-.1,.20)],(41,39,39),9); poly(im,P,[(.76,.20),(.95,.16),(1.05,.55),(.84,.58)],(119,117,113),12); return im
def win(top,bottom,rim):
    def f(im,d,P,z): # the pane lies a little inside its frame
        im=shade(top,bottom,z); poly(im,P,[(-.1,.72),(1.1,.55),(1.1,1.1),(-.1,1.1)],tuple(int(c*1.18) for c in bottom),14); return im.filter(ImageFilter.GaussianBlur(3))
    return f
def soft(im,q,c,blur): # a soft shape, corners in pixels
    m=Image.new('L',im.size); ImageDraw.Draw(m).polygon(q,fill=255); im.paste(Image.new('RGB',im.size,c),(0,0),m.filter(ImageFilter.GaussianBlur(blur)))
def hub(n,r0,r1,w0,w1,cap): # a deep dish of bright metal: n dark openings between thin spokes, from r0 to r1 of the radius, w0 and w1 wide as a part of what each has; a round cap in the middle
    def f(im,d,P,z):
        im=Image.new('RGB',z,(196,197,197)); d=ImageDraw.Draw(im); c=lambda r,col,dx=0,dy=0:d.ellipse([P(.5-r+dx,.5-r+dy),P(.5+r+dx,.5+r+dy)],fill=col)
        c(.5,(206,207,207)); c(.478,(120,121,122)); c(.465,(202,203,203)); c(r1/2+.018,(150,151,152)); c(r1/2+.008,(188,189,189)); c(r0/2,(150,151,151))
        for k in range(n):
            t=2*math.pi*k/n; a=math.pi/n; pt=lambda r,u:P(.5+r/2*math.cos(t+u*a),.5+r/2*math.sin(t+u*a)); q=[pt(r0+.02,-w0),pt(r0,0),pt(r0+.02,w0),pt((r0+r1)/2,(w0+w1)/2+.03),pt(r1-.03,w1),pt(r1,w1*.6),pt(r1+.006,0),pt(r1,-w1*.6),pt(r1-.03,-w1),pt((r0+r1)/2,-(w0+w1)/2-.03)]; d.polygon(q,fill=(38,37,37))
            q=[pt(r0+.10,-w0*.55),pt(r0+.10,w0*.55),pt(r1-.16,w1*.5),pt(r1-.16,-w1*.5)]; d.polygon(q,fill=(56,55,54))
        c(cap/2+.03,(104,105,105)); c(cap/2+.012,(205,206,205)); c(cap/2-.02,(186,187,186)); c(cap/2-.045,(204,205,204))
        for k in range(8): t=2*math.pi*(k+.5)/8; x,y=.5+cap*.38*math.cos(t),.5+cap*.38*math.sin(t); d.ellipse([P(x-.012,y-.012),P(x+.012,y+.012)],fill=(110,111,111))
        return im
    return f
def lamp(im,d,P,z): # the front of the metal box between the nose wheels: a pale plate with four dark slots
    im=Image.new('RGB',z,(176,178,178)); d=ImageDraw.Draw(im); d.rectangle([P(.03,.05),P(.97,.95)],outline=(120,122,122),width=3); d.rectangle([P(.17,.17),P(.83,.83)],fill=(226,227,226))
    for k in range(4): y=.27+.155*k; d.rectangle([P(.22,y-.032),P(.78,y+.032)],fill=(66,68,68))
    for x in(.09,.91):
        for y in(.13,.87): d.ellipse([P(x-.02,y-.035),P(x+.02,y+.035)],fill=(112,114,114))
    return im.filter(ImageFilter.GaussianBlur(1.6))
def eye(im,d,P,z):
    im=Image.new('RGB',z,(26,27,27)); d=ImageDraw.Draw(im); c=lambda r,col,dx=0,dy=0:d.ellipse([P(.5-r+dx,.5-r+dy),P(.5+r+dx,.5+r+dy)],fill=col); c(.5,(128,129,128)); c(.41,(20,20,21)); c(.36,(34,39,37)); c(.24,(27,29,29)); c(.07,(150,160,158),-.13,-.15); return im.filter(ImageFilter.GaussianBlur(4))
def fit(im,d,P,z):
    im=Image.new('RGB',z,(150,151,152)); d=ImageDraw.Draw(im); c=lambda r,col:d.ellipse([P(.5-r,.5-r),P(.5+r,.5+r)],fill=col); c(.5,(165,165,163)); c(.40,(120,120,118)); c(.33,(178,176,170)); c(.14,(52,52,51)); return im
def fit2(im,d,P,z): # an opening with a small hood above its front edge and a pale lip behind and below. On the aircraft this picture lies half a turn round: x to the rear, y down
    im=Image.new('RGB',z,(240,240,239)); d=ImageDraw.Draw(im); q=lambda x,y:P(1-x,1-y); e=lambda x,y,a,b_,c:d.ellipse([*q(x+a,y+b_),*q(x-a,y-b_)],fill=c)
    e(.545,.53,.43,.45,(205,205,202)); e(.525,.51,.405,.42,(172,171,167)); d.polygon([q(.02,.12),q(.50,.06),q(.50,.30),q(.14,.27)],fill=(66,64,61)); e(.50,.49,.375,.395,(56,55,53)); e(.47,.44,.28,.29,(44,43,42)); return im.filter(ImageFilter.GaussianBlur(3))
def oval(im,d,P,z): # a long window with a pale frame
    im=Image.new('RGB',z,(214,213,209)); d=ImageDraw.Draw(im); e=lambda a,b_,c:d.ellipse([*P(.5-a,.5-b_),*P(.5+a,.5+b_)],fill=c); e(.5,.5,(206,205,200)); e(.435,.385,(126,112,101)); e(.395,.33,(108,96,87)); d.rounded_rectangle([*P(.20,.44),*P(.80,.60)],6,fill=(134,120,107)); return im.filter(ImageFilter.GaussianBlur(4))
def ramp(u,at): xs=[a for a,_ in at]; return np.stack([np.interp(u,xs,[c[k] for _,c in at]) for k in range(3)],-1)
def rough(shape,cell,seed): a=np.random.RandomState(seed).rand(*(max(2,int(math.ceil(n/cell))+1) for n in shape)); return np.asarray(Image.fromarray((a*255).astype('u1')).resize((shape[1],shape[0]),Image.BICUBIC),'f4')/255-.5
def burn(im,d,P,z): # the exhaust's rim laid flat: from its front edge (left) to the end over the engine's tip, above the pipe inside, below the band on the cover
    W_,G_=z; u=np.broadcast_to(((np.arange(W_)-4*Q)/(W_-8*Q))[None],(G_,W_)); v=np.broadcast_to(1-((np.arange(G_)-4*Q)/(G_-8*Q))[:,None],(G_,W_)); n=rough((G_,W_),46,3)+.6*rough((G_,W_),17,4); w=u+n*.05
    out_=ramp(w,[(0,(120,100,80)),(.03,(178,154,122)),(.12,(168,136,96)),(.30,(150,112,68)),(.50,(122,86,52)),(.68,(84,62,44)),(.82,(46,40,36)),(1,(30,28,27))]); top=out_*.86+10; ins=ramp(w,[(0,(96,76,56)),(.15,(104,76,46)),(.45,(74,54,37)),(.70,(40,32,27)),(1,(22,20,19))])*(1-.5*np.clip((v-.62)/.38,0,1))[...,None]
    a=np.where((v<.45)[...,None],out_*(1+n*.30)[...,None],np.where((v<.60)[...,None],top,ins*(1+n*.25)[...,None])); a[(v<.035)]=a[(v<.035)]*.55; im=Image.fromarray(a.clip(0,255).astype('u1')); d=ImageDraw.Draw(im)
    for x in np.arange(.015,1,.030):
        for y in(.12,.32): c=im.getpixel(tuple(int(q) for q in P(x,1-y))); r=.0042; d.ellipse([P(x-r,1-y-r*10),P(x+r,1-y+r*10)],fill=tuple(int(q*.52) for q in c))
    return im
def plate(im,d,P,z): # the bare metal ahead of the exhaust, seen from above; front on the left
    W_,G_=z; u=np.broadcast_to(((np.arange(W_)-4*Q)/(W_-8*Q))[None],(G_,W_)); n=rough((G_,W_),60,7)+.5*rough((G_,W_),20,8); a=ramp(u+n*.04,[(0,(92,76,62)),(.06,(140,118,95)),(.16,(178,160,136)),(.36,(190,174,150)),(.60,(196,180,154)),(.90,(182,156,120)),(1,(150,120,86))])*(1+n*.10)[...,None]; im=Image.fromarray(a.clip(0,255).astype('u1')); d=ImageDraw.Draw(im)
    d.rectangle([P(.372,-.1),P(.386,1.1)],fill=(84,72,60))
    for x in(.06,.335,.425,.90):
        for y in np.arange(.05,1,.075): d.ellipse([P(x-.008,y-.010),P(x+.008,y+.010)],fill=(118,102,84))
    for y in(.04,.96):
        for x in np.arange(.10,.98,.055): d.ellipse([P(x-.008,y-.010),P(x+.008,y+.010)],fill=(118,102,84))
    return im
def glass(im,d,P,z): # the lamp on top of the nose behind its glass, seen from above; front is below
    im=Image.new('RGB',z,(240,240,239)); d=ImageDraw.Draw(im); O=lambda k:[P(.5+.5*k*u,.5-.5*k*v) for u,v in map(nose_glass,np.linspace(0,2*math.pi,96))]
    d.polygon(O(.985),fill=(134,136,138)); d.polygon(O(.955),fill=(240,241,241)); d.polygon(O(.79),fill=(176,177,176)); d.polygon(O(.765),fill=(74,75,67))
    for k in range(14): u,v=nose_glass(2*math.pi*(k+.5)/14); x,y=.5+.5*.875*u,.5-.5*.875*v; d.ellipse([P(x-.012,y-.012),P(x+.012,y+.012)],fill=(96,97,98))
    g=Image.new('RGB',z,(104,103,91)); e=ImageDraw.Draw(g)
    def el(u,v,a,b,col,s): m=Image.new('L',z); ImageDraw.Draw(m).ellipse([P(u-a,v-b),P(u+a,v+b)],fill=255); g.paste(Image.new('RGB',z,col),(0,0),m.filter(ImageFilter.GaussianBlur(s)))
    el(.5,.42,.30,.18,(128,125,108),16); el(.5,.47,.15,.13,(150,146,126),12); el(.5,.45,.07,.06,(170,166,146),9); poly(g,P,[(.1,.64),(.9,.64),(.9,.98),(.1,.98)],(72,73,64),16)
    m=Image.new('L',z); ImageDraw.Draw(m).polygon(O(.75),fill=255); im.paste(g,(0,0),m.filter(ImageFilter.GaussianBlur(3))); return im
def port(im,d,P,z): # a beige disc with small holes
    im=Image.new('RGB',z,(226,225,221)); d=ImageDraw.Draw(im); c=lambda r,col,x=.5,y=.5:d.ellipse([P(x-r,y-r),P(x+r,y+r)],fill=col); c(.47,(168,166,160)); c(.43,(205,196,178)); c(.33,(192,181,160)); c(.30,(207,198,180))
    for k in range(6): t=math.pi/3*k; c(.035,(96,90,80),.5+.17*math.cos(t),.5+.17*math.sin(t))
    c(.035,(96,90,80)); return im
def rose(im,d,P,z): # seven small dark holes in a round plate
    im=Image.new('RGB',z,(240,240,239)); d=ImageDraw.Draw(im); c=lambda r,col,x=.5,y=.5:d.ellipse([P(x-r,y-r),P(x+r,y+r)],fill=col); c(.48,(216,216,214)); c(.465,(238,238,237))
    for k in range(6): t=math.pi/3*k+.26; c(.082,(170,170,168),.5+.30*math.cos(t),.5+.30*math.sin(t)); c(.068,(44,43,42),.5+.30*math.cos(t),.5+.30*math.sin(t))
    c(.082,(170,170,168)); c(.068,(44,43,42)); return im
def landing(im,d,P,z): # the two panes in the wing's front edge, laid flat: across is along the wing from the engine outward, down is round the edge from above to below
    im=Image.new('RGB',z,(240,240,239)); rr=lambda a,b,c,e,r,col,s:(lambda m:(ImageDraw.Draw(m).rounded_rectangle([P(a,b),P(c,e)],r,fill=255),im.paste(Image.new('RGB',z,col),(0,0),m.filter(ImageFilter.GaussianBlur(s)))))(Image.new('L',z))
    def el(u,v,a,b,col,s): m=Image.new('L',z); ImageDraw.Draw(m).ellipse([P(u-a,v-b),P(u+a,v+b)],fill=255); im.paste(Image.new('RGB',z,col),(0,0),m.filter(ImageFilter.GaussianBlur(s)))
    for a,c,u,k in((.055,.455,.27,.93),(.535,.965,.785,1)):
        rr(a,.10,c,.88,52,(120,119,116),2); rr(a+.012,.115,c-.012,.865,46,(50,48,45),3); rr(a+.03,.60,c-.03,.85,30,(74,71,66),22); rr(a+.03,.13,c-.03,.24,30,(84,86,86),20) # frame, dark inside, floor, the sky in the glass above
        el(u,.49,.158,.190,(116,112,105),3); el(u,.49,.145,.174,tuple(int(q*k) for q in(192,185,170)),4); el(u,.45,.115,.120,tuple(int(q*k) for q in(138,130,118)),14); el(u,.57,.085,.055,(214,206,188),12); el(u,.50,.030,.034,(226,220,204),7)
    return im
put('landing',landing); put('oval',oval); put('side',side); put('fit',fit); put('fit2',fit2); put('front',front); put('win',win((64,61,56),(80,77,71),0)); put('look',win((54,51,47),(70,67,62),0)); put('win2',win((118,118,116),(140,140,137),0)); put('hub',hub(16,.38,.83,.42,.62,.30)); put('hubF',hub(10,.42,.76,.40,.60,.32)); put('burn',burn); put('plate',plate); put('glass',glass); put('port',port); put('rose',rose); put('lamp',lamp); put('eye',eye)
o.save(H+'dev/dh8a/small.png'); print('small picture',o.size)
