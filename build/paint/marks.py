# marks.py [type ...]: where the game writes the registration on each aircraft, and in what colour. Without a type: on all of them, in about a minute and a half.
# Writes assets/aircraft/marks.json, which assets/aircraft/marks.js reads. `places` has the free spots of a type, `paint` what each paint uses: one of those and a colour, or a place of its own on the left and on the right side.
# marks.own.json says where an airline really writes it. `types`, from bare.py, is measured on the picture that came with the model. `at` is one of the SPOTS. All others get the first spot that is free, in the order of SPOTS. A spot is only free where there is skin on both sides and nothing is painted.
# A place: [edge, which, y, k, tall, high, wide, room, x0, x1] in metres of the model. `edge` is where it begins or ends along the aircraft; `which`: -1 when that is its front end, 1 its rear end, 0 its middle. y is the middle of the letters there, k how that climbs towards the tail. `tall`: how high a capital is straight up, `high` along the skin. `wide`: how wide letters are beside the usual ones. `room`: no longer than that. Between x0 and x1 from the middle of the aircraft there is skin, and further out wings and engines.
import sys,json,os,multiprocessing as mp,numpy as np
import geom,kit
from PIL import Image,ImageFont
FILE=geom.A+'/marks.json'; OWN=json.load(open(geom.H+'/marks.own.json')); HIGH,WIDE=.36,6.4 # how high the capitals are, in metres of an A320, and how many times that the longest usual registration is wide
DARK,WHITE='#23272f','#fafafa'
INVENTED={v['brand'].replace(' ','') for v in json.load(open(geom.H+'/../../src/client/airlines/invented.json'))['airlines'].values()} # these have no real registration to show
# Where it begins or ends, and how far its middle is above the row of windows, in metres of an A320. a: behind the rear door, b: ahead of it, o: above it.
SPOTS={'a+':.72,'a':.05,'b+':.78,'a-':-.72,'b-':-.72,'o':1.3}
GAP=.45
FONT=ImageFont.truetype('/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf',1000); CAP=-FONT.getbbox('H',anchor='ls')[1] # as wide as Arial
caps=lambda text:(lambda b:b[2]-b[0])(FONT.getbbox(text,anchor='ls'))/CAP # how long it is when a capital is 1 high
def doors(M,F): # the front and rear edge of the last door that is as high as a person, or where one would be
    L=[d for d in M['doors'] if d['name'][0]=='L' and d['lo'][2]>.1*F['L'] and d['hi'][1]-d['lo'][1]>1.2]
    if L: d=max(L,key=lambda d:d['lo'][2]); return d['lo'][2],d['hi'][2]
    return F['L2'],F['L2']+.9*F['k']
def beyond(t,a): # points on everything that reaches out from the body: wings, tailplanes, engines
    import small
    if t in small.PARTS: return a.P[~np.isin(a.cls,(geom.BODY,geom.GDOOR))]
    T=geom.frame(t)[1][...,:3]; T=T[T[...,2].max(1)>0]; u,v=[q.ravel() for q in np.meshgrid(np.linspace(0,1,25),np.linspace(0,1,25))]; i=u+v<=1; u,v=u[i],v[i]
    return np.einsum('kn,tnj->tkj',np.c_[1-u-v,u,v],T).reshape(-1,3)
def spots(t,a):
    F=a.F; k=a.k; M=geom.META[t]; z0,z1=doors(M,F); h=max(.26,HIGH*min(1.25,k**.6)); w=h*WIDE; out={}; slope=(geom.WIN.get(t) or {}).get('k',geom.SLOPE.get(t,0)); body=np.isin(a.cls,(geom.BODY,geom.GDOOR))&(np.abs(a.P[:,0])<F['R']*1.3)
    away=beyond(t,a); hidden=[]
    for n,v in SPOTS.items():
        v=v*k; lo,hi={'a':(z1+GAP*k,z1+GAP*k+w),'b':(z0-GAP*k-w,z0-GAP*k),'o':((z0+z1-w)/2,(z0+z1+w)/2)}[n[0]]; z=a.P[:,2]; mid=(lo+hi)/2; c=body&(np.abs(z-mid)<.5*k)&(np.abs(a.arc-v)<h*.75); s=[]; M_=np.zeros(len(z),bool); ok=True; grid=.07
        for side in (-1,1): # it stands level, also where the skin below it narrows towards the tail
            i=c&(a.side==side); p=a.P[i]
            if len(p)<60: ok=False; break
            e=np.linalg.lstsq(np.c_[np.ones(len(p)),p[:,2]-mid,a.arc[i]-v],p[:,1],rcond=None)[0]; tall=max(.25,float(e[2]))
            i=body&(a.side==side)&(z>lo-.1)&(z<hi+.1)&(np.abs(a.P[:,1]-e[0])<h*.75*tall); p=a.P[i]; M_|=i
            g=np.zeros((int(w/grid),max(1,int(h*tall*1.2/grid))),bool); u=((p[:,2]-lo)/grid).astype(int); j=((p[:,1]-e[0]+h*tall*.6)/grid).astype(int); q=(u>=0)&(u<g.shape[0])&(j>=0)&(j<g.shape[1]); g[u[q],j[q]]=True
            if g.mean()<.97 or len(p)<200: ok=False; break
            s.append((e[0],tall,np.abs(p[:,0]).min(),np.percentile(np.abs(p[:,0]),99.5)))
        if not ok or abs(s[0][0]-s[1][0])>.15*k: continue
        m=M_&(z>lo)&(z<hi); cell=lambda q:(((q[:,2]-lo)/(hi-lo)*24).astype(int).clip(0,23),((q[:,1]-(s[0][0]+s[1][0])/2)/(h*s[0][1])*4+2).astype(int).clip(0,3)); wall=np.zeros((24,4)); np.maximum.at(wall,cell(a.P[m]),np.abs(a.P[m][:,0]))
        q=away[(away[:,2]>lo)&(away[:,2]<hi)&(np.abs(away[:,1]-(s[0][0]+s[1][0])/2)<h*s[0][1]*.5)]; c=cell(q); i=(np.abs(q[:,0])>wall[c]+.08)&(wall[c]>0); seen=np.zeros((24,4),bool); seen[c[0][i],c[1][i]]=True
        if seen.any(1).mean()>.12: hidden.append(n); continue # a tailplane or an engine stands before it
        y,dr,_,_=np.mean(s,0); which={'a':-1,'b':1,'o':0}[n[0]]; edge=(lo,mid,hi)[which+1]; out[n]={'z':(lo,hi),'m':(M_,v),'is':place(edge,which,float(y)+slope*edge,slope,h*float(dr),h,1,w,min(s[0][2],s[1][2]),max(s[0][3],s[1][3]))}
    return out
place=lambda edge,which,y,k,tall,high,wide,room,x0,x1:[round(float(edge),2),which,round(float(y),3),round(float(k),4),round(float(tall),3),round(float(high),3),round(float(wide),2),round(float(room),2),round(float(x0)-.15,2),round(float(x1)+.15,2)]
def measured(t,a,n,e): # the places that bare.py has found on the picture of this paint
    F=a.F; M=geom.META[t]; d0,d1=doors(M,F); slope=(geom.WIN.get(t) or {}).get('k',geom.SLOPE.get(t,0)); body=np.isin(a.cls,(geom.BODY,geom.GDOOR)); im=np.asarray(Image.open(f'{geom.A}/{geom.sheet(t)}/{n}.webp').convert('RGB')); f=im.shape[1]/(geom.W*geom.SS); out={}; ink=[]; under=[]
    for l,side in (('l',-1),('r',1)):
        g=e[l]
        if isinstance(g,list): out[l]=g; continue
        if g=='same': continue
        z0,z1=g['z']; zc=(z0+z1)/2; z=a.P[:,2]; up=a.arc-g['v']-g['m']*(z-zc); near=body&(a.side==side)&(z>z0-.8)&(z<z1+.8)&(np.abs(up)<g['h']*.75); m=near&(z>z0)&(z<z1); p=a.P[m]; A=np.c_[np.ones(len(p)),p[:,2]-zc,up[m]]
        y,x=[np.linalg.lstsq(A,p[:,k],rcond=None)[0] for k in (1,0)]; high=g['h']*np.hypot(y[2],x[2]); wide=(z1-z0)/(caps(g['was'])*high)
        c=im[(a.ys[near]*f).astype(int).clip(0,im.shape[0]-1),(a.xs[near]*f).astype(int).clip(0,im.shape[1]-1)].astype('f4'); q=z[near]; mid=np.median(c[(q>z0)&(q<z1)],0); off=np.abs(c-mid).max(1)>40; busy=[np.mean(off[w])>.12 if w.any() else False for w in ((q<z0-.06),(q>z1+.06))] # a flag or a door stands beside it: that end stays where it is
        row=lambda w:[u for u in np.arange(0,.8,.04) if (k:=w&(np.abs(q-(z0-u-.02 if w is before else z1+u+.02))<.02)).any() and off[k].mean()>.5]; before,behind=q<z0,q>z1; n0,n1=row(before) if busy[0] else [],row(behind) if busy[1] else []; push=max(0,.12-n0[0]) if n0 else -max(0,.12-n1[0]) if n1 else 0 # not too close to the flag
        which=(-1 if busy[0] else 1) if busy[0]!=busy[1] else 0 if busy[0] else -1 if z0>d0 else 1; edge=(z0,zc,z1)[which+1]+push; k=y[1]+slope; out[l]=place(edge,which,y[0]+slope*zc+k*(edge-zc),k,g['h']*y[2],high,wide,(z1-z0)*(1.02 if which==0 else 1.2),np.abs(p[:,0]).min(),np.percentile(np.abs(p[:,0]),99.5))
        ink.append(g.get('color')); under.append(mid)
    for x,y in ('lr','rl'): out.setdefault(x,out.get(y))
    hexed=lambda h:np.array([int(h[i:i+2],16) for i in (1,3,5)],float); c=e.get('color') or next((c for c in ink if c),DARK); c=c if 'color' in e else '#%02x%02x%02x'%tuple(int(round(u)) for u in (under[0]+(hexed(c)-under[0])*1.25).clip(0,255)) # thin letters in a small picture have lost some of their colour
    out['c']=c; return out
lum=lambda c:(lambda l:.2126*l[...,0]+.7152*l[...,1]+.0722*l[...,2])(np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4))
def inks(t,a,S,n): # what lies below each spot in one paint: how even it is, and which ink shows best on it
    im=np.asarray(Image.open(f'{geom.A}/{geom.sheet(t)}/{n}.webp').convert('RGB')); f=im.shape[1]/(geom.W*geom.SS); out={}
    for s,p in S.items():
        m,_=p['m']; c=im[(a.ys[m]*f).astype(int).clip(0,im.shape[0]-1),(a.xs[m]*f).astype(int).clip(0,im.shape[1]-1)].astype('f4')/255; z=a.P[m][:,2]; u=(z>p['z'][0])&(z<p['z'][1]); rough=0; L=[]
        for side in (-1,1):
            q=c[u&(a.side[m]==side)]; mid=np.median(q,0); rough=max(rough,float(np.mean(np.abs(q-mid).max(1)>.11))); L.append(float(lum(mid)))
        con=lambda ink:min((max(l,ink)+.05)/(min(l,ink)+.05) for l in L); d,w=con(.02),con(.95); out[s]=(round(rough,3),DARK if d>=w*.8 else WHITE,round(max(d,w),1))
    return out
def work(t):
    a=kit.Aircraft(t); S=spots(t,a); M=geom.META[t]; chosen={}; notes=[]
    for n in M['paint']:
        if n=='Own' or n in INVENTED: continue
        e=OWN.get(n,{}); e={**e,**e.get('types',{}).get(t,{})}
        if e.get('on') is False: continue # it stands in the picture already, or this aircraft has none
        if 'l' in e: chosen[n]=measured(t,a,n,e); continue
        I=inks(t,a,S,n); order=([e['at']] if 'at' in e else [])+[s for s in SPOTS if s in I]; best=next((s for s in order if s in I and (I[s][0]<.06 or s==e.get('at') and I[s][0]<.35)),None)
        if best is None: best=min((s for s in I),key=lambda s:I[s][0],default=None); notes.append(f'{t}/{n}: no free spot, {best} {I.get(best)}')
        elif 'at' in e and best!=e['at']: notes.append(f"{t}/{n}: {e['at']} is {I.get(e['at'],'not there')}, so {best}")
        if best: chosen[n]=[best,e['color'] if best==e.get('at') and 'color' in e else I[best][1]]
    return t,{'places':{s:p['is'] for s,p in S.items()},'paint':chosen},notes
if __name__=='__main__':
    try: old=json.load(open(FILE))
    except FileNotFoundError: old={}
    types=sys.argv[1:] or list(geom.META); new=dict(old) if sys.argv[1:] else {}
    with mp.Pool(4) as pool:
        for t,r,notes in pool.imap_unordered(work,types): new[t]=r; print(t,list(r['places']),len(r['paint']),*notes,sep='\n  ' if notes else ' ',flush=True)
    dump=lambda v:json.dumps(v,separators=(',',':'))
    open(FILE,'w').write('{\n'+',\n'.join(f'{dump(t)}:{dump(new[t])}' for t in sorted(new))+'\n}\n')
