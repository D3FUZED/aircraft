# Builds lights.json: every lamp on every type, in the model's own coordinates.
# src "model": from the FlightGear model's own light position. src "placed": put on our model where the real aircraft has it.
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from shape import *
OUT=sys.argv[1]; r3=lambda v:[round(float(x),3)+0. for x in v]
def unit(v): v=np.array(v,float); return v/np.linalg.norm(v)
FWD=unit([0,-.06,-1]); TAX=unit([0,-.13,-1]); AFT=np.array([0,0,1.])
HAL="warm"; SH={}
class Rig:
    def __init__(s,t): s.t=t; s.s=Shape(t); s.L=[]; s.dist={}
    def add(s,k,p,d,a,c,src,gear=0,aft=0,size=None,snap=True,park=0):
        p=np.array(p,float); q,dist=s.s.near(p)
        if gear: q=p; dist=0
        if snap and not gear and dist>.01: # stand 4 cm proud of the skin so the skin does not hide the lamp
            n=unit(p-q) if dist<.6 else unit(q-np.array([0,q[1],q[2]])) if abs(q[0])>.05 else np.array([0,1. if q[1]>4 else -1.,0]); p=q+n*.04
        l=dict(k=k,p=r3(p),d=r3(d),a=a,c=c,src=src)
        if gear: l['gear']=1
        if aft: l['aft']=1
        if size: l['s']=size
        if park: l['ground']=1
        s.L.append(l); s.dist.setdefault(k,[]).append(round(float(dist),2))
    def both(s,k,p,d,a,c,src,**o):
        for g in (1,-1): s.add(k,[p[0]*g,p[1],p[2]],[d[0]*g,d[1],d[2]],a,c,src,**o)
    def beacons(s,top,bot,c,src='model'): s.add('beacon',top,[0,1,0],98,c,src); s.add('beacon',bot,[0,-1,0],98,c,src)
    def tips(s,nav,strobe,src='model',aft=None,sa=112,saft=None):
        for g,c in ((1,'green'),(-1,'red')): s.add('nav',[nav[0]*g,nav[1],nav[2]],unit([.77*g,0,-.64]),62,c,src)
        s.both('strobe',strobe,unit([.75,0,-.66]),sa,'white',src)
        if aft is not None: s.both('nav',aft,unit([.25,0,1]),72,'white','placed')
        if saft is not None: s.both('strobe',saft,unit([.5,0,.87]),100,'white','placed',aft=1)
    def tail(s,p,src='model',twin=0,strobe=1,nav=1):
        if twin:
            if nav: s.both('nav',[.16,p[1],p[2]-.25],unit([.45,0,1]),75,'white',src)
            if strobe: s.both('strobe',[.18,p[1]+.05,p[2]-.3],unit([.45,0,1]),95,'white',src,aft=1)
        else:
            if nav: s.add('nav',p,AFT,70,'white',src)
            if strobe: s.add('strobe',[p[0],p[1]+.08,p[2]],AFT,100,'white',src,aft=1)
    def root(s,xl,xt,c,src='placed',taxi=0,turn='turnoff'): # landing and turnoff lamps in the wing root leading edge
        a=s.s.lead(xl); b=s.s.lead(xt); s.both('landing',a,FWD,24,c,src)
        if taxi: s.both('taxi',s.s.lead(xl+.18),TAX,30,c,src,size=.8)
        s.both(turn,b,unit([.55,-.12,-.83]),36,c,src)
    def scan(s,back,up,src='placed',c=HAL): # wing inspection: body side ahead of the wing, looking back along the leading edge
        a=s.s.lead(s.s.R+.35); h=s.s.side(a[1]+up,a[2]-back); s.both('wing',h,unit([.62,-.05,.78]),45,c,src)
    def logo(s,x,f,c=HAL,below=False,src='placed'):
        p=s.s.stab(x,f,below); F=s.s.fin(); z=np.median(F[:,2]); y=(s.s.crown+s.s.top)/2; s.both('logo',p,unit([-x,y-p[1],z-p[2]]),50,c,src); s.logo_=(p,x,below)
    def done(s,flash):
        SH[s.t]=s.s
        p,x,b=s.logo_; F=s.s.fin(); s.fin=[round(float(x),2),round(float(-p[1] if b else p[1]),2),round(float(p[2]),2),round(float(s.s.z0+s.s.L*.6),2)]; return dict(flash=flash,fin=s.fin,lamps=s.L)
def nose(g,k,xs,y,d,a,c,src='placed',size=None):
    s=g.s; G=s.G[(s.G[:,2]<s.z0+s.L*.3)&(np.abs(s.G[:,0])<1.2)]; zc=np.median(G[np.abs(G[:,0])<.15][:,2]) if (np.abs(G[:,0])<.15).any() else np.median(G[:,2]); c0=[]
    for x in (0,.03,-.03,.07,-.07,.12):
        h=s.hit((x,y,s.z0-5),(0,0,1),s.g)
        if h is not None and h[2]<G[:,2].max()+.05: c0.append(h[2])
    z=min(c0) if c0 else zc-.1
    for x in xs: g.add(k,[x,y,z-.06],[d[0]*np.sign(x or 1),d[1],d[2]],a,c,src,gear=1,size=size)
T={}
full0,traffic0=full,traffic; NEWSH={}
def wrap(t,f):
    if t not in NEWSH: NEWSH[t]=warp(t,Shape(t)); print('warp',t,NEWSH[t][1])
    w=NEWSH[t][0]; return lambda p:w(f(p))
def full(t): f,i=full0(t); return wrap(t,f),i
def traffic(t): f,i,L=traffic0(t); return wrap(t,f),i,L
def ng(t):
    max_=t in('b38m','b39m'); g=Rig(t); s=g.s; root=s.lead(s.R+.35)[2]
    if t=='b739': f,_,L=traffic(t); nv,st=f(L['nav-right']),f(L['strobe-right']); st=nv+[.25,.12,.35]; bz=f(L['beacon-bottom'])
    else: f,_=full(t); nv,st=f([3.60,17.03,1.06]),f([3.64,17.01,1.06])+[.1,.06,.22]; bz=f([0,0,-1.5])
    z=s.z0+dict(b737=13.4,b738=16.2,b38m=16.2,b739=17.8,b39m=17.8)[t]; g.beacons([0,s.roof(z),z],[0,s.belly(bz[2]),bz[2]],'red'); g.tips(nv,st,aft=s.trail(s.span*.955)); lc='cool' if max_ else HAL
    g.tail(s.tailtip(),twin=max_,nav=max_,strobe=1); g.root(s.R+.52,s.R+.2,lc,taxi=max_)
    if not max_:
        p=[0,1.7,0] if t=='b739' else f([-15.78,0,-1.60]); nose(g,'taxi',[0],p[1],TAX,32,HAL,'model')
        q=f([-7.10,1.00,-1.30]) if t!='b739' else np.array([1.0,1.35,root-2.2]); g.both('landing',q,FWD,24,HAL,'model' if t!='b739' else 'placed')
    g.scan(1.3,1.15,c=lc); g.logo(2.1,.38,c=lc); T[t]=g.done('737max' if max_ else '737ng')
for t in ('b737','b738','b739','b38m','b39m'): ng(t)
def wide(t,flash,twin=0,nosey=2.3,tail=1,xl=.55,xt=.22,lc='neutral'):
    g=Rig(t); s=g.s
    if t=='b78x':
        f,_=full(t); L=dict(top=f([-20.06,0,4.58]),bot=f([-10.31,0,-1.77]),nav=f([9.62,27.25,3.43]),st=f([9.87,27.45,3.47]))
    else:
        f,_,M=traffic(t); L=dict(top=f(M['beacon-top']),bot=f(M['beacon-bottom']),nav=f(M['nav-right']),st=f(M['strobe-right']))
        L['st']=L['nav']+{'787':[.45,.03,.55],'777':[.4,.02,.65],'767':[.05,.02,.4]}[flash]
    for k in ('top','bot'): L[k][1]=s.roof(L[k][2]) if k=='top' else s.belly(L[k][2])
    led=flash=='787'; g.beacons(L['top'],L['bot'],'red'); g.tips(L['nav'],L['st'],aft=s.trail(s.span*.955),sa=112 if tail else 180)
    if tail: g.tail(s.tailtip(),twin=twin)
    g.root(s.R+xl,s.R+xt,lc); nose(g,'landing',[-.2,.2],nosey,FWD,24,lc); nose(g,'taxi',[-.2,.2],nosey-.38,TAX,32,lc); g.scan(1.6,1.5,c=lc); g.logo(2.9,.4,c=lc); T[t]=g.done(flash)
wide('b763','767',tail=0,nosey=2.0,lc=HAL); wide('b77w','777',nosey=2.4,lc=HAL)
for t in ('b788','b789','b78x'): wide(t,'787',twin=1)
def ejet(t):
    g=Rig(t); s=g.s; f,_,M=traffic(t); nv=f(M['nav-right']); tr=s.trail(s.span*.95); t0,b0=f(M['beacon-top']),f(M['beacon-bottom'])
    b0[2]=s.lead(s.R+.35)[2]+.6; g.beacons([0,s.roof(t0[2]),t0[2]],[0,s.belly(b0[2]),b0[2]],'red'); g.tips(nv,nv+[.12,.05,.25],aft=tr,saft=tr+[.12,.05,-.05],sa=112)
    g.root(s.R+.5,s.R+.22,HAL); nose(g,'landing',[.14],1.35,FWD,24,HAL); nose(g,'taxi',[-.14],1.35,TAX,32,HAL); g.scan(1.0,.95); g.logo(1.9,.4); T[t]=g.done('ejet'); T[t]['skip']=dict(takeoff=['taxi'],landing=['taxi'])
ejet('e175'); ejet('e190')
def atr():
    g=Rig('at76'); s=g.s; f,_,M=traffic('at76'); b=f(M['beacon-bottom']); top=f(M['strobe-tail']); g.beacons([0,top[1],top[2]],[0,s.belly(b[2]),b[2]],'red')
    g.tips(f(M['nav-right']),f(M['strobe-right'])); g.tail(s.tailtip()); g.both('landing',s.lead(1.7,np.arange(.6,1.6,.03)),FWD,26,HAL,'placed'); nose(g,'taxi',[-.12,.12],1.0,TAX,34,HAL)
    h=s.side(2.3,s.z0+s.L*.24); g.both('wing',h,unit([.4,.12,.9]),45,HAL,'placed'); g.logo(1.3,.35,below=True); T['at76']=g.done('atr')
atr()
NEO={} # beacon and wing root places of the detailed A320 family also serve the simpler ceo models: same body
def a320(t):
    neo=t in('a20n','a21n'); g=Rig(t); s=g.s; lc='cool' if neo else HAL; tw={'a320':'a20n','a321':'a21n'}.get(t)
    if neo:
        f,_=full(t); nv,st,top,bot,lan,nose_,wi=f([1.544,16.38,.317]),f([2.31,17.10,.69]),f([-3.586,0,1.95]),f([-3.97,0,-2.504]),f([-2.0,2.23,-1.62]),f([-13.51,-.185,-2.307]),f([-9.995,1.978,-.203]); tn=nose_[1]; tu=f([-13.50,.209,-2.839])[1]; NEO[t]=(top,bot,lan,wi)
    else:
        f,_,M=traffic(t); nv=f(M['nav-right']); st=nv+[.12,.03,.3]; top,bot,lan,wi=[v.copy() for v in NEO[tw]]; h=s.hit((2.3,-3,lan[2]),(0,1,0)); lan=h; tn,tu=1.8,1.3; wi=s.side(4.1,wi[2])
    g.beacons([0,s.roof(top[2]),top[2]],[0,s.belly(bot[2]),bot[2]],'red'); g.tips(nv,st); g.tail(s.tailtip())
    g.both('landing',lan+[0,-.12,0],FWD,24,lc,'model',snap=False); src='model' if neo else 'placed'
    nose(g,'taxi',[.17],tn,TAX,36,lc,src); nose(g,'takeoff',[-.17],tn,FWD,24,lc,src); nose(g,'turnoff',[-.18,.18],tu,unit([.62,-.1,-.77]),36,lc,src)
    g.both('wing',wi,unit([.62,-.05,.78]),45,lc,'model'); g.logo(3.6,.38,c=lc); T[t]=g.done('a320neo' if neo else 'a320')
for t in ('a20n','a21n','a320','a321'): a320(t)
def awide(t):
    g=Rig(t); s=g.s; f,_,M=traffic(t); top,bot=f(M['beacon-top']),f(M['beacon-bottom']); led=t=='a359'; big=t=='a388'
    if t in('a332','a333'): bot[2]=s.lead(s.R+.35)[2]+1.2 # below the wing root
    lc='cool' if led else 'neutral' if big else HAL; nv=f(M['nav-right']); c='red'
    if big:
        for x in (.8,-.8): h=s.hit((x,60,top[2]),(0,-1,0)); g.add('beacon',h,[0,1,0],98,c,'placed')
        g.add('beacon',[0,s.belly(bot[2]),bot[2]],[0,-1,0],98,c,'model'); g.both('nav',f(M['strobe-right']),[1,0,0],180,'white','placed',size=.7,park=1) # steady obstruction light on each wingtip fence
    else: g.beacons([0,s.roof(top[2]),top[2]],[0,s.belly(bot[2]),bot[2]],c)
    g.tips(nv,nv+[.4,.05,.6]); g.tail(s.tailtip()); y=2.2
    for x in ((.5,.8) if big else (.6,)): g.both('landing',s.lead(s.R+x),FWD,24,lc,'placed')
    if big: g.both('taxi',s.lead(s.R+.25),TAX,32,lc,'placed',size=.8)
    if big: nose(g,'takeoff',[-.35,.001,.35],y+.35,FWD,24,lc); nose(g,'taxi',[0],y,TAX,36,lc)
    elif led: nose(g,'takeoff',[-.3,.3],y,FWD,24,lc); nose(g,'taxi',[0],y,TAX,36,lc)
    else: nose(g,'taxi',[-.2,.2],y,TAX,36,lc); nose(g,'takeoff',[-.2,.2],y+.02,FWD,24,lc)
    nose(g,'turnoff',[-.24,.24],y-.5,unit([.7,-.1,-.7]),36,lc); g.scan(6.0,1.4,c=lc)
    g.scan(3.6,1.2,c=lc) # a second pair looks at the engines
    g.logo(3.6,.4,c=lc); T[t]=g.done('a350' if led else 'a380' if big else 'a330')
for t in ('a332','a333','a359','a388'): awide(t)
FL=dict( # seconds. A pattern lights up at (start, length) inside each period; soft = LED lamps that swell and fade
 a320neo=dict(name='LED: white double flash on the wings, single at the tail, red half a second later',locked=1,strobe=dict(period=1.0,on=[[0,.05],[.11,.05]]),strobeAft=dict(period=1.0,on=[[0,.11]]),beacon=dict(period=1.0,on=[[.5,.2]]),sure='high'),
 a320=dict(name='Xenon: white double flash on the wings, single at the tail',locked=1,strobe=dict(period=1.07,on=[[0,.045],[.2,.045]]),strobeAft=dict(period=1.07,on=[[0,.045]]),beacon=dict(period=1.07,on=[[.55,.06]]),sure='medium'),
 a330=dict(name='Xenon: white double flash on the wings, single at the tail',locked=1,strobe=dict(period=1.0,on=[[0,.045],[.2,.045]]),strobeAft=dict(period=1.0,on=[[0,.045]]),beacon=dict(period=1.0,on=[[.5,.06]]),sure='medium'),
 a350=dict(name='Double flash as seen by observers; pulse lengths copied from the A320neo, slower cycle assumed',locked=1,strobe=dict(period=1.25,on=[[0,.05],[.11,.05]]),strobeAft=dict(period=1.25,on=[[0,.11]]),beacon=dict(period=1.25,on=[[.62,.2]]),sure='low'),
 a380=dict(name='Xenon: white double flash on the wings; rate assumed',locked=1,strobe=dict(period=1.15,on=[[0,.045],[.2,.045]]),strobeAft=dict(period=1.15,on=[[0,.045]]),beacon=dict(period=1.15,on=[[.58,.06]]),sure='medium'))
FL['737ng']=dict(name='Xenon: one sharp white flash, tail at its own pace',strobe=dict(period=1.25,on=[[0,.05]]),strobeAft=dict(period=1.0,on=[[.3,.05]]),beacon=dict(period=1.33,on=[[0,.06]]),sure='medium')
FL['737max']=dict(name='LED: one long soft white flash',strobe=dict(period=1.33,on=[[0,.3]],soft=1),beacon=dict(period=1.36,on=[[.5,.3]],soft=1),sure='medium')
FL['767']=dict(name='Xenon: one sharp white flash, none at the tail',strobe=dict(period=1.25,on=[[0,.05]]),beacon=dict(period=1.27,on=[[.5,.06]]),sure='medium')
FL['777']=dict(name='Xenon: one sharp white flash, 48 a minute',strobe=dict(period=1.25,on=[[0,.05]]),beacon=dict(period=1.27,on=[[.5,.06]]),sure='medium')
FL['787']=dict(name='LED: one long soft flash, about 42 a minute',strobe=dict(period=1.42,on=[[0,.35]],soft=1),beacon=dict(period=1.45,on=[[.7,.35]],soft=1),sure='medium')
FL['ejet']=dict(name='Xenon: front pair, then rear pair',strobe=dict(period=1.15,on=[[0,.05]]),strobeAft=dict(period=1.15,on=[[.3,.05]]),beacon=dict(period=1.2,on=[[.6,.06]]),sure='medium')
FL['atr']=dict(name='One white flash; rate assumed',strobe=dict(period=1.1,on=[[0,.05]]),beacon=dict(period=1.15,on=[[.5,.06]]),sure='low')
exec(open(os.path.dirname(os.path.abspath(__file__))+'/phases.py').read())
ORDER=['b737','b738','b739','b38m','b39m','a320','a20n','a321','a21n','e175','e190','at76','b763','b788','b789','b78x','a332','a333','a359','b77w','a388']
json.dump(dict(version=2,units='metres; x right, y up, z towards the tail; origin on the ground at the middle of the aircraft',phases=PH,flash=FL,types={t:T[t] for t in ORDER}),open(OUT,'w'),separators=(',',':'))
for t in ORDER: print(t,len(T[t]['lamps']),'fin',T[t]['fin'],{k:sum(l['k']==k for l in T[t]['lamps']) for k in dict.fromkeys(l['k'] for l in T[t]['lamps'])},'far',[(l['k'],l['p']) for l in T[t]['lamps'] if not l.get('gear') and Shape.near(SH[t],l['p'])[1]>.3])
