# kit.py <airline|all> [type ...]: paints an airline on aircraft of the game from one short description, airlines/<Name>.json. See KIT.md.
# It reads only the game's own files and the drawings of the airlines' signs. Everything is placed by where it lies on the real aircraft, so one description fits every type.
import os,sys,json,re,subprocess,hashlib,math,copy,functools,numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter
import geom,sister,small; from geom import W,HT,SS,BODY,FIN,ENG,TIP,GDOOR,H,B
GAME=os.path.abspath(geom.A+'/../..'); Image.MAX_IMAGE_PIXELS=None
def rgb(c):
    if isinstance(c,(list,tuple)): return np.array(c[:3],'f4')
    c=c.lstrip('#'); c=''.join(x*2 for x in c) if len(c)==3 else c; return np.array([int(c[i:i+2],16) for i in (0,2,4)],'f4')
# ---------- drawings
def path_of(ref):
    k,v=ref.split(':',1) if ':' in ref else ('file',ref)
    if k=='game':
        for e in ('svg','png'):
            p=f'{GAME}/src/client/timetable/logos/{v}.{e}'
            if os.path.exists(p): return p
    if k in('flyt','symbol'):
        p=f'{B}/npm/node_modules/flyt-wingsuit-logo/logos/full/{v}.svg' if k=='flyt' else f'{B}/npm/node_modules/flyt-wingsuit-symbol/logos/symbol/{v}.svg'
        if os.path.exists(p): return p
    if k=='file':
        p=f'{H}/signs/{v}'
        if os.path.exists(p): return p
    raise SystemExit(f'no drawing {ref}')
def drawing(im): # {"logo":ref,...} or {"text":...}: a picture with a clear background, cut to its edges
    key=hashlib.md5(json.dumps({k:im.get(k) for k in ('logo','text','font','color','recolor','part','weight','italic','spacing','stretch','erase','slant')},sort_keys=True).encode()+(open(path_of(im['logo']),'rb').read() if 'logo' in im else b'')).hexdigest(); fn=f'{B}/cache/img_{key}.png'
    if os.path.exists(fn): return Image.open(fn)
    if 'logo' in im:
        src=path_of(im['logo']); s=src
        if im.get('recolor') and src.endswith('.svg'): # exact colours inside the drawing
            t=open(src,encoding='utf8').read()
            for a,b in im['recolor'].items(): t=re.sub(re.escape(a)+r'(?![0-9a-fA-F])',b,t,flags=re.I)
            s=f'{B}/cache/svg_{key}.svg'; open(s,'w',encoding='utf8').write(t)
        subprocess.run(['node',H+'/logos.mjs',json.dumps([[s,fn]])],check=True,env=os.environ); a=Image.open(fn).convert('RGBA')
        for x0,y0,x1,y1 in im.get('erase',[]): b=box(a); w,h=b[2]-b[0],b[3]-b[1]; a.paste((0,0,0,0),(int(b[0]+x0*w),int(b[1]+y0*h),int(b[0]+x1*w),int(b[1]+y1*h)))
        if 'part' in im: b=box(a); w,h=b[2]-b[0],b[3]-b[1]; x0,y0,x1,y1=im['part']; a=a.crop((int(b[0]+x0*w),int(b[1]+y0*h),int(b[0]+x1*w),int(b[1]+y1*h)))
        if im.get('color'): c=np.asarray(a).copy(); c[...,:3]=rgb(im['color']); a=Image.fromarray(c)
    else:
        f=ImageFont.truetype(font(im.get('font','inter'),im.get('weight',600),im.get('italic',False)),400); f=weight(f,im.get('weight',600)); sp=im.get('spacing',0)*400; x=100; w=int(sum(f.getlength(ch) for ch in im['text'])+abs(sp)*len(im['text'])+400); a=Image.new('L',(w,900),0); d=ImageDraw.Draw(a)
        if sp:
            for ch in im['text']: d.text((x,150),ch,255,font=f); x+=f.getlength(ch)+sp
        else: d.text((x,150),im['text'],255,font=f)
        c=np.zeros((900,w,4),'u1'); c[...,:3]=rgb(im.get('color','#000')); c[...,3]=np.asarray(a); a=Image.fromarray(c)
        if im.get('slant'): a=a.transform((a.width+300,a.height),Image.AFFINE,(1,im['slant'],-150*im['slant']-60,0,1,0),Image.BICUBIC)
    a=a.crop(box(a)); 
    if im.get('stretch'): a=a.resize((int(a.width*im['stretch']),a.height),Image.LANCZOS)
    a.save(fn); return a
def box(a): return Image.fromarray((np.asarray(a)[...,3]>40).astype('u1')*255).getbbox()
def font(n,w,it):
    if n.startswith('/'): return n
    D=B+'/fonts'; n=n.lower().replace(' ','-'); have=[f for f in os.listdir(D) if re.fullmatch(re.escape(n)+r'-\d+(-italic)?\.ttf',f)]; c=[f for f in have if ('italic' in f)==bool(it)] or have
    if not c: raise SystemExit(f'no font {n}; there are: '+' '.join(sorted({re.sub(r'-\d+(-italic)?.ttf','',f) for f in os.listdir(D)})))
    return D+'/'+min(c,key=lambda f:abs(int(re.search(r'-(\d+)',f)[1])-w))
def weight(f,w):
    try: ax=f.get_variation_axes(); f.set_variation_by_axes([w if (a.get('name') or b'') in (b'Weight','Weight') else a['default'] for a in ax])
    except OSError: pass
    return f
# ---------- places
class Aircraft:
    def __init__(s,t):
        g=geom.build(t); s.t=t; s.F=g['frame']; s.ys,s.xs,s.P,s.N,s.cls=(g[k] for k in ('ys','xs','P','N','cls')); s.rest,s.was=g.get('rest'),g.get('was'); s.small=t in small.PARTS; F=s.F; s.k=F['k']; s.yc=(F['crown']+F['belly'])/2
        P=s.P; s.side=np.where(P[:,0]>0,1,-1) # +1 is the right side of the aircraft (nose towards -z, right is +x)
        s.v=np.where(P[:,1]>F['win'],(P[:,1]-F['win'])/(F['crown']-F['win']),(P[:,1]-F['win'])/(F['win']-F['belly']))
        r=np.hypot(P[:,0],P[:,1]-s.yc); ang=np.arctan2(P[:,1]-s.yc,np.abs(P[:,0])); a0=math.asin(max(-1,min(1,(F['win']-s.yc)/F['R']))); s.arc=g['arc'] if 'arc' in g else (ang-a0)*F['R'] # up along the skin from the row of windows, in metres
        y=np.clip(P[:,1],F['crown'],None); le=np.polyval(F['le'],y); te=np.polyval(F['te'],y); s.sf=(P[:,2]-le)/(te-le); s.tf=(P[:,1]-F['crown'])/(F['fintop']-F['crown'])
    def x(s,p): # a place along the aircraft, in metres of the model: 0..1 of the length, or ["L1",1.5]: 1.5 A320-metres behind the front door
        if isinstance(p,(int,float)): return s.F['nose']+p*s.F['L']
        n,d=p[0],(p[1] if len(p)>1 else 0); b={'nose':s.F['nose'],'tail':s.F['tail'],'L1':s.F['L1'],'L2':s.F['L2'],'fin':s.F['finroot'],'finend':s.F['finend'],'wing':(s.wing0+s.wing1)/2,'wing0':s.wing0,'wing1':s.wing1,'mid':(s.F['nose']+s.F['tail'])/2}[n]; return b+d*s.k
    wing0=property(lambda s:s.F.get('wing0',s.F['nose']+.36*s.F['L'])); wing1=property(lambda s:s.F.get('wing1',s.F['nose']+.56*s.F['L']))
    def y(s,v): F=s.F; return F['win']+v*((F['crown']-F['win']) if v>0 else (F['win']-F['belly']))
    def finpt(s,p): # [s,t] on the fin; below the root it goes straight down
        F=s.F; y=F['crown']+p[1]*(F['fintop']-F['crown']); c=max(y,F['crown']); le,te=np.polyval(F['le'],c),np.polyval(F['te'],c); return le+p[0]*(te-le),y
def spline(P,closed): # a smooth line through the points
    P=np.asarray(P,'f8'); n=len(P)
    if n<3: return P
    Q=np.vstack([P[-1],P,P[0],P[1]]) if closed else np.vstack([2*P[0]-P[1],P,2*P[-1]-P[-2]]); out=[]; m=n if closed else n-1; u=np.linspace(0,1,16,endpoint=False)[:,None]
    for i in range(m):
        a,b,c,d=Q[i:i+4]; out.append(.5*(2*b+(c-a)*u+(2*a-5*b+4*c-d)*u**2+(3*b-a-3*c+d)*u**3))
    return np.vstack(out+([] if closed else [P[-1:]]))
class Painter:
    def __init__(s,ac): s.a=ac; s.C=np.full((len(ac.xs),3),255,'f4'); s.A=(~np.isin(ac.cls,(small.WING,small.PLANE,small.SPIN))).astype('f4'); s.O=None # A: how much of the model's own colour is covered: nothing on a wing until a description says so. O: the same over a picture that is there already (`over`)
    def lay(s,m,alpha,color): # alpha for the points m
        al=np.asarray(alpha,'f4'); al=np.broadcast_to(al,(m.sum(),))[:,None]
        if s.a.small: al=s.cover(m,al)
        if s.O is not None: s.O[m]=1-(1-s.O[m])*(1-al[:,0].clip(0,1))
        s.C[m]=s.C[m]*(1-al)+np.asarray(color,'f4')*al
    def cover(s,m,al): # paint on what has none yet covers it completely, however thin it is
        was=s.A[m][:,None]; now=was+(1-was)*al.clip(0,1); s.A[m]=now[:,0]; return np.where(was<1,al/np.maximum(now,1e-6),al)
    def mask(s,poly,z,y): # how much of every point lies inside an outline given in side view (z,y in metres)
        poly=np.asarray(poly); lo=np.array([z.min(),y.min()])-.2; hi=np.array([z.max(),y.max()])+.2; q=90/s.a.k if s.a.k<1.2 else 70/s.a.k; q=min(q,9000/(hi[0]-lo[0])); w,h=((hi-lo)*q).astype(int)+2; im=Image.new('L',(w*2,h*2)); ImageDraw.Draw(im).polygon([tuple(p) for p in ((poly-lo)*q*2)],255); im=np.asarray(im.resize((w,h),Image.BOX)).astype('f4')/255; return bil(im,(z-lo[0])*q-.5,(y-lo[1])*q-.5)
    def fill(s,m,e,z,y,poly,part=False):
        F=s.a.F; al=s.mask(poly,*((z[m],y[m]) if part else (z[m].clip(F['nose']-2,F['tail']+2),y[m].clip(F['belly']-2.5,F['fintop']+1)))) if poly is not None and m.any() else np.ones(m.sum(),'f4'); al=al*e.get('alpha',1); c=rgb(e['color'])
        if 'to' in e: # a gradual change between two colours: "from" and "until" are places, "way" x or y
            g=e['grad']; q=z[m] if e.get('way','x')=='x' else y[m]; k=((q-g[0])/(g[1]-g[0])).clip(0,1)[:,None]; c=rgb(e['color'])*(1-k)+rgb(e['to'])*k if e['to']!='none' else c; al=al*(1-k[:,0]) if e['to']=='none' else al
        s.lay(m,al,c)
    def image(s,m,im,cx,cy,h,U,V): # a drawing on the points m; U runs to the right as one reads it, V up, in metres; centre and height
        d=drawing(im); w=h*d.width/d.height; r=math.radians(im.get('rot',0)); u,v=U[m]-cx,V[m]-cy; u,v=u*math.cos(r)+v*math.sin(r),-u*math.sin(r)+v*math.cos(r)
        dots=((np.abs(u)<w/2)&(np.abs(v)<h/2)).sum()/(w*h); px=max(2.,1/s.texel(),min(dots,9e5)**.5 if s.a.small else 0); n=max(8,int(h*px)); # `dots`: how many lie on a square metre here. A place with a finer picture of its own shows a drawing sharper
        k=n/d.height; a=np.asarray(d.resize((max(1,round(d.width*k)),n),Image.LANCZOS).convert('RGBA')).astype('f4'); a=np.pad(a,((2,2),(2,2),(0,0))); a[...,:3]*=a[...,3:]/255; x=(u/w+.5)*(a.shape[1]-4)+1.5; y=(.5-v/h)*(a.shape[0]-4)+1.5
        q=(x>0)&(y>0)&(x<a.shape[1]-1)&(y<a.shape[0]-1); i=np.nonzero(m)[0][q]; c=bil(a,x[q],y[q]); al=c[:,3:]/255*im.get('alpha',1); s.C[i]=s.C[i]*(1-al)+c[:,:3]*im.get('alpha',1)
        if s.O is not None: s.O[i]=1-(1-s.O[i])*(1-al[:,0])
        return w
    def texel(s): return s.a.F['L']/ (W*SS*.95)
def bil(a,x,y):
    h,w=a.shape[:2]; x=np.clip(x,0,w-1.001); y=np.clip(y,0,h-1.001); i,j=x.astype(int),y.astype(int); fx,fy=x-i,y-j
    if a.ndim==3: fx,fy=fx[:,None],fy[:,None]
    return (a[j,i]*(1-fx)+a[j,i+1]*fx)*(1-fy)+(a[j+1,i]*(1-fx)+a[j+1,i+1]*fx)*fy
def merge(a,b):
    for k,v in b.items(): a[k]=merge(a.get(k,{}) if isinstance(a.get(k),dict) else {},v) if isinstance(v,dict) and not ({'logo','text','color'}&set(v)) else copy.deepcopy(v)
    return a
def aslist(x): return [] if x is None else x if isinstance(x,list) else [x]
def paint(spec,t):
    spec=copy.deepcopy(spec); 
    for k in [re.sub('.$','',t)]+[g for g,l in GROUPS.items() if t in l]+([sister.ALL[t]['of']] if t in sister.ALL else [])+[t]: # the type itself has the last word
        if k in spec.get('types',{}): spec=merge(spec,spec['types'][k])
    a=Aircraft(t); F=a.F; p=Painter(a); P=a.P; body=(a.cls==BODY)|(a.cls==GDOOR); fin=np.isin(a.cls,(FIN,small.TOP)); eng=a.cls==ENG; tip=a.cls==TIP; z,y=P[:,2],P[:,1].copy(); y[(a.cls==GDOOR)&(not a.small)]=F['belly']+.02; g=a.k
    if 'over' in spec: # on top of a picture that came with the model: only what the description names is painted
        p.C[:]=0; p.O=np.zeros(len(p.C),'f4')
        for n,m in (('body',body),('fin',fin),('engine',eng),('tip',tip)):
            if n in spec: p.C[m]=rgb(spec[n]); p.O[m]=1
    else: p.C[body]=rgb(spec.get('body','#ffffff')); p.C[fin]=rgb(spec.get('fin',spec.get('body','#ffffff'))); p.C[eng]=rgb(spec.get('engine','#ffffff')); p.C[tip]=rgb(spec.get('tip','#ffffff'))
    if 'nosedoor' in spec: p.C[(a.cls==GDOOR)&(z<F['nose']+.25*F['L'])]=rgb(spec['nosedoor'])
    if a.small: # parts that have a word of their own on the small aircraft. Without it wings, tailplane and spinner stay as they are in the model
        for n,c in (('pylon',small.PYLON),('strakes',small.STRAKE),('fintop',small.TOP),('aerials',small.AERIAL)): p.C[a.cls==c]=rgb(spec.get(n,spec.get('fin',spec.get('body','#ffffff')) if n in('fintop','aerials') else spec.get('body','#ffffff')))
        for n,c in (('wing',small.WING),('tailplane',small.PLANE),('spinner',small.SPIN)):
            for face,v in (spec[n] if isinstance(spec[n],dict) else {'':spec[n]}).items() if n in spec else (): m=(a.cls==c)&((a.N[:,1]>.1)==(face=='top') if face else True); p.C[m]=rgb(v); p.A[m]=1
    far=9*max(F['L'],10)
    for e in aslist(spec.get('shapes')): # on the body, the fin or both, one after the other
        on=e.get('on','body'); part=on in('wing','tailplane','tip'); zz,yy=z,y
        if part: # [s,o]: 0 front edge to 1 rear edge, 0 root to 1 end
            if not a.small: # an upright wing tip of a large one: level stripes, by its height alone
                if on!='tip' or not tip.any(): continue
                lo,hi=np.percentile(P[tip,1],[2,98]); r=(tip,z[tip]-z[tip].mean(),(P[tip,1]-lo)/(hi-lo),1.,1.)
            elif on not in F['chord']: continue
            m,s,o,sc,oc=r if not a.small else small.along(a,{'wing':small.WING,'tailplane':small.PLANE,'tip':TIP}[on]); zz,yy=np.zeros_like(z),np.zeros_like(y); zz[m]=s*sc; yy[m]=o*oc; face=e.get('face'); m=m&((a.N[:,1]>.1)==(face=='top') if face in('top','under') else small.outer(a)==(face=='out') if face else True)
        else: m={'body':body,'fin':fin,'tail':body|fin,'all':body|fin,'strakes':a.cls==small.STRAKE}[on]
        sd=e.get('side'); m=m&(a.side==(1 if sd=='right' else -1)) if sd else m
        pt=(lambda q:(q[0]*sc,q[1]*oc)) if part else (lambda q:a.finpt(q)) if on in('fin','tail') and not e.get('xv') else (lambda q:(a.x(q[0]),a.y(q[1]))); sm=e.get('smooth',True)
        if 'grad' in e: e=dict(e); e['grad']=[pt([q,0])[0] if e.get('way','x')=='x' else pt([0,q])[1] for q in e['grad']]
        def line(c): c=spline([pt(q) for q in c],False) if sm else np.array([pt(q) for q in c]); return c
        if 'poly' in e: poly=np.array([pt(q) for q in e['poly']]); poly=spline(poly,True) if sm else poly
        elif 'below' in e: c=line(e['below']); poly=np.vstack([[c[0][0]-far,c[0][1]],c,[c[-1][0]+far,c[-1][1]],[far*2,-far],[-far*2,-far]])
        elif 'above' in e: c=line(e['above']); poly=np.vstack([[c[0][0]-far,c[0][1]],c,[c[-1][0]+far,c[-1][1]],[far*2,far],[-far*2,far]])
        elif 'between' in e: c,d=line(e['between'][0]),line(e['between'][1]); poly=np.vstack([c,d[::-1]])
        elif 'behind' in e: c=line(e['behind']); poly=np.vstack([c,[far*2,c[-1][1]],[far*2,c[0][1]]])
        elif 'before' in e: c=line(e['before']); poly=np.vstack([c,[-far*2,c[-1][1]],[-far*2,c[0][1]]])
        else: poly=None
        p.fill(m,e,zz,yy,poly,part)
    under=body&(a.N[:,1]<-.25) # what one sees from below, with the nose to the left: up is the left wing
    if t in BELOW: under&=a.ys>=BELOW[t]*SS
    for e in aslist(spec.get('belly')): # shapes and signs on the underside: along the body as always, and across in metres of an A320, + to the left wing
        if 'poly' in e: q=np.array([(a.x(c[0]),c[1]*g) for c in e['poly']]); p.lay(under,p.mask(spline(q,True) if e.get('smooth') else q,z[under],-P[under,0])*e.get('alpha',1),rgb(e['color']))
        else: h=e['h']*g; w=drawing(e); p.image(under,e,a.x(e['x'])+h*w.width/w.height/2,e.get('v',0)*g,h,z,-P[:,0])
    U=np.where(a.side<0,z,-z) # as one reads it: nose left on the left side, nose right on the right side
    for e in aslist(spec.get('titles')):
        for sd in ((-1,1) if e.get('side','both')=='both' else (1,) if e['side']=='right' else (-1,)):
            e1={**e,**(e.get('right',{}) if sd>0 else {})}; row=e1.get('row') or [e1]; I=[]
            for q in row: q={**{k:v for k,v in e1.items() if k not in('row','logo','text')},**q} if 'row' in e1 else q; h=q['h']*g; d=drawing(q); I.append([q,h,h*d.width/d.height])
            gap=e1.get('gap',.3)*g; w=sum(i[2] for i in I)+gap*(len(I)-1)
            if 'maxw' in e1 and w>e1['maxw']*F['L']:
                f=e1['maxw']*F['L']/w; w*=f; gap*=f
                for i in I: i[1]*=f; i[2]*=f
            x=a.x(e1['x']); al=e1.get('align','front'); x0=x if al=='front' else x-w if al=='back' else x-w/2 # the end nearest to the nose
            for q,h,wi in (I if sd<0 else I[::-1]): # one reads from left to right on both sides, so the last word is nearest to the nose on the right side
                c=x0+wi/2; x0+=wi+gap; wr=q.get('wrap',True); v=q.get('v',.5); cv=v*g if wr else v*((F['crown']-F['win']) if v>0 else (F['win']-F['belly']))
                m=body&(a.side==sd)&(np.abs(P[:,0])>.02); fl=sd>0 and q.get('flip'); p.image(m,q,c if sd<0 or fl else -c,cv,h,z if fl else U,a.arc if wr else y-F['win'])
    for e in aslist(spec.get('emblems')): # on the fin; "tail": also on the body below it
        for sd in ((-1,1) if e.get('side','both')=='both' else (1,) if e['side']=='right' else (-1,)):
            e1={**e,**(e.get('right',{}) if sd>0 else {})}; X,Y=a.finpt(e1['at']); h=e1['h']*(F['fintop']-F['crown']); m=(fin|body if e1.get('on')=='tail' else fin)&(a.side==sd); q=U
            if sd>0 and e1.get('flip'): q=z; p.image(m,e1,X,Y,h,q,P[:,1]) # the mirror image, so that a bird flies forward on both sides
            else: p.image(m,e1,X*(1 if sd<0 else -1),Y,h,U,P[:,1])
    for i,n in enumerate(F['eng']):
        m=eng&(np.abs(P[:,0]-n['x'])<n['r']*1.6)&(z>n['z0']-.3)&(z<n['z1']+.3)
        if not m.any(): continue
        ly=n['z1']-n['z0']; ang=np.arctan2(P[:,1]-n['y'],np.abs(P[:,0])-abs(n['x'])) # 0 is away from the body
        for e in aslist(spec.get('engineshapes')):
            zz=(z-n['z0'])/n['r']; yy=(P[:,1]-n['y'])/n['r']; poly=e.get('poly')
            if 'behind' in e: b=e['behind']; poly=[[b,-9],[99,-9],[99,9],[b,9]]
            if 'before' in e: b=e['before']; poly=[[b,-9],[-99,-9],[-99,9],[b,9]]
            if 'below' in e: b=e['below']; poly=[[-99,-9],[99,-9],[99,b],[-99,b]]
            al=p.mask(np.array(spline(poly,True) if e.get('smooth') else poly)*n['r'],zz[m]*n['r'],yy[m]*n['r'])*e.get('alpha',1); p.lay(m,al,rgb(e['color']))
        for e in aslist(spec.get('enginesigns')):
            for io in ('out','in') if e.get('face','both')=='both' else (e['face'],):
                sg=np.sign(n['x']); face=(np.abs(P[:,0])>abs(n['x'])) if io=='out' else (np.abs(P[:,0])<abs(n['x'])); left=(sg<0)==(io=='out') # seen from this side the nose points left
                arc=np.where(io=='out',ang,np.where(ang>0,math.pi-ang,-math.pi-ang))*n['r'] if t not in small.FLAT else P[:,1]-n['y']; u=z if left else -z; X=n['z0']+e.get('x',1.6)*n['r']; q=m&face; flip=e.get('flip') and not left
                p.image(q,e,X if left or flip else -X,e.get('v',.1)*n['r'],e['h']*n['r'],z if flip else u,arc)
    for e in aslist(spec.get('tipsigns')):
        for sd in ((-1,1) if e.get('side','both')=='both' else (1,) if e['side']=='right' else (-1,)):
            q=tip&(a.side==sd); 
            if not q.any(): continue
            for io in ('out','in'):
                if e.get('face','both') not in('both',io): continue
                face=q&((small.outer(a) if a.small else a.N[:,0]*sd>0)==(io=='out')); 
                if not face.any(): continue
                left=(sd<0)==(io=='out'); cx=(z[face].min()+z[face].max())/2+e.get('dx',0); lo,hi=P[face,1].min(),P[face,1].max(); u=z if left else -z; flip=e.get('flip') and not left; p.image(face,e,cx if left or flip else -cx,lo+e.get('at',.6)*(hi-lo),e['h']*(hi-lo),z if flip else u,P[:,1])
    if 'tipin' in spec: m=tip&(~small.outer(a) if a.small else a.N[:,0]*a.side<0); p.C[m]=rgb(spec['tipin']) if not isinstance(spec['tipin'],list) else p.C[m]
    return finish(p,t,spec)
def finish(p,t,spec):
    if p.a.small: return small.finish(p,t,spec,nopanes)
    a=p.a; w,h=W*SS,HT*SS; C=np.zeros((h,w,3),'f4'); K=np.zeros((h,w),'f4'); C[a.ys,a.xs]=p.C; K[a.ys,a.xs]=1; E=np.zeros((h,w),'f4'); e=a.cls==ENG; E[a.ys[e],a.xs[e]]=1
    S=lambda q:q.reshape(HT,SS,W,SS,*q.shape[2:]).mean((1,3)); k=S(K); c=S(C)/np.maximum(k,1e-6)[...,None]; en=S(E)>.5
    base=np.asarray(Image.open(f'{geom.A}/{geom.WHITE.get(t,geom.sheet(t))}/Default.webp').convert('RGB')).astype('f4'); base=noplates(a,base) if spec.get('plates') is False else base; sk=k>.5; lum=base.min(2); wh=np.percentile(lum[sk&(lum>200)],70); f=(base/wh).clip(0,1.02)
    if spec.get('panes') is False and t not in geom.BIG: f=nopanes(a,f,sk)
    for q in spec.get('panes') or []: f=nopanes(a,f,sk,a.x(q[0]),a.x(q[1])) # only from here to there
    k=k.clip(0,1); ring=np.zeros((HT,W),bool); fr=np.zeros(len(a.xs),bool)
    for n in a.F['eng']: fr|=e&(np.abs(a.P[:,0]-n['x'])<n['r']*1.6)&(a.P[:,2]<n['z0']+.2*(n['z1']-n['z0']))
    ring[a.ys[fr]//SS,a.xs[fr]//SS]=True; metal=np.where(ring,((228-lum)/22).clip(0,1),((150-lum)/30).clip(0,1))*en; k=k*(1-metal); grey=(base.max(2)-lum<14)&(lum>150)&~en # panel lines are only a little darker than the paint round them
    if p.O is not None: o=np.zeros((h,w),'f4'); o[a.ys,a.xs]=p.O; o=S(o)/np.maximum(S(K),1e-6); base=np.asarray(Image.open(f"{geom.A}/{geom.sheet(a.t)}/{spec['over']}.webp").convert('RGB')).astype('f4'); return Image.fromarray((c*f*k[...,None]+base*(1-(o*k)[...,None])).round().clip(0,255).astype('u1'))
    out=c*f*k[...,None]+base*(1-k[...,None]); return Image.fromarray(out.round().clip(0,255).astype('u1'))
def nopanes(a,f,sk,z0=-99,z1=99): # a freighter has no windows: the row of windows is painted over
    m=(a.cls==BODY)&(np.abs(a.P[:,1]-a.F['win'])<.42*a.k)&(np.abs(a.N[:,0])>.6)&(a.P[:,2]>a.F['L1']+.25)&(a.P[:,2]<a.F['tail']-.12*a.F['L'])&(a.P[:,2]>z0)&(a.P[:,2]<z1); q=np.zeros((HT,W),bool); q[a.ys[m]//SS,a.xs[m]//SS]=True; f=f.copy(); f[q]=np.maximum(f[q],.985); return f
BELOW={'a388':920} # here the underside has room of its own in the picture, from this line down (belly.mjs). Above it, the walls of the wheel rooms share places with the sides
PLATES={'a388':(.78,-.17,1.15,.24)} # where our white picture has the sign of the engine's maker: from and to, in radii as for enginesigns
def noplates(a,base): # many airlines don't have it
    q=np.zeros((HT,W),bool)
    for n in a.F['eng']:
        if n['r']<1 or a.t not in PLATES: continue
        x0,v0,x1,v1=PLATES[a.t]; x=(a.P[:,2]-n['z0'])/n['r']; v=(a.P[:,1]-n['y'])/n['r']; m=(a.cls==ENG)&(np.abs(a.P[:,0]-n['x'])<n['r']*1.3)&(x>x0)&(x<x1)&(v>v0)&(v<v1); q[a.ys[m]//SS,a.xs[m]//SS]=True
    base=base.copy(); base[q]=np.median(base[q],0); return base
GROUPS={'small':list(small.PARTS),'pilatus':['pc12','pc24'],'a32x':['a319','a320','a321','a20n','a21n'],'b73x':['b737','b738','b739','b38m','b39m'],'b78':['b788','b789','b78x'],'b77':['b772','b77w','b77f'],'ejet':['e175','e75s','e190','e295'],'a33x':['a332','a333'],'wide':['a332','a333','a359','a388','b763','b76f','b772','b77w','b788','b789','b78x','b77f','b74f','b48f'],'b747':['b74f','b48f'],'cargo':['at7f','b75f','b76f','b77f','b74f','b48f']}
def spec_of(n): return json.load(open(f'{H}/{n}.json' if n=='test' else f'{H}/airlines/{n}.json'))
if __name__=='__main__':
    n=sys.argv[1]
    for n in ([f[:-5] for f in sorted(os.listdir(H+'/airlines')) if f.endswith('.json')] if n=='all' else n.split(',')):
        sp=spec_of(n)
        if n=='Own': import own; own.make(sys.argv[2:] or sp['on']); continue # it has no colours of its own
        if not sys.argv[2:] and sp.get('given'): print(n,'came with',*sp['given'],'and is not painted there. Name the type to paint it anyway, into work/ only')
        for t in sys.argv[2:] or [t for t in sp['on'] if t not in sp.get('given',[])]: os.makedirs(f'{B}/out/{t}',exist_ok=True); im=paint(sp,t); im=functools.reduce(lambda a,s:sister.join(a,paint(sp,s),s),sister.of(t),im); im.save(f'{B}/out/{t}/{n}.webp',quality=86,method=5); print(t,n,os.path.getsize(f'{B}/out/{t}/{n}.webp')//1024,'KB',flush=True)
