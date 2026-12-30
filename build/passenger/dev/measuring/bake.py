# One image per livery for a type made by full.py.  usage: bake.py <type> <layoutdir> <outdir> [livery ...]
import sys,os,json,math; HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE)
import numpy as np
from PIL import Image, ImageFilter
Image.MAX_IMAGE_PIXELS=None
import cfgs; CFG=cfgs.load(); tid,ld,od=sys.argv[1:4]; C=CFG['types'][tid]; ROOT=CFG['root']; L=json.load(open(ld+'/layout.json')); W,H=L['W'],L['H']; os.makedirs(od,exist_ok=True)
mask=np.array(Image.open(ld+'/mask.png'))>0; cache={}
edge=np.array(Image.open(ld+'/mask.png').filter(ImageFilter.MinFilter(3)))>0
def load(p,main=False):
    if p not in cache:
        im=Image.open(p if p.startswith('/') else ROOT+p); 
        if im.mode in('P','LA'): im=im.convert('RGBA')
        im=im.convert('RGB')
        while main and im.width>4096: im=im.reduce(2)
        cache[p]=im
    return cache[p]
KLM=(.891,.958) # green and blue of KLM's light blue on the A330 and the Embraers, brought to that of the other types (0,164,226)
def tone(a,k): # colour correction: corners of the colour cube move, everything between follows
    if k=='klm':
        c=a.astype('f4'); w=((c[...,1]-c[...,0])/150).clip(0,1)*((c[...,1]/np.maximum(c[...,2],1)-.55)/.2).clip(0,1)*(c[...,2]>c[...,1]); c[...,1]*=1-(1-KLM[0])*w; c[...,2]*=1-(1-KLM[1])*w; return c.round().astype('u1')
    if k!='southwest': return a
    c=a.astype('f4')/255; r,g,b=c[...,0:1],c[...,1:2],c[...,2:3]; K={(0,0,0):(0,0,0),(1,1,1):(255,255,255),(0,0,1):(43,72,170),(1,1,0):(250,184,30),(1,0,0):(205,28,48),(0,1,0):(0,255,0),(0,1,1):(0,255,255),(1,0,1):(255,0,255)}
    o=0
    for (i,j,l),v in K.items(): o=o+(r if i else 1-r)*(g if j else 1-g)*(b if l else 1-b)*np.array(v,'f4')
    w=((a.max(-1,keepdims=True).astype('f4')-a.min(-1,keepdims=True)-6)/40).clip(0,1); return (o*w+a*(1-w)).clip(0,255).astype('u1') # greys stay grey (tyres turned green)
def bleed(a,m,n=14):
    a=a.astype('f4'); m=m.copy(); a[~m]=0
    for _ in range(n):
        s=np.zeros_like(a); c=np.zeros(m.shape,'f4')
        for dy,dx in ((0,1),(0,-1),(1,0),(-1,0)): r=np.roll(m,(dy,dx),(0,1)); s+=np.roll(a,(dy,dx),(0,1))*r[...,None]; c+=r
        f=(~m)&(c>0); a[f]=s[f]/c[f][:,None]; m|=f
    a[~m]=a[m].mean(0) if m.any() else 128
    return a.round().clip(0,255).astype('u1')
ENG=('CFM-LEAP.png','engine-leap1a.png','GEnx.png')
def cowl(im,c): # white engine covers in the airline's colour; metal and dark parts stay
    a=np.asarray(im).astype('f4'); mx,mn=a.max(2),a.min(2); w=((mx>225)&(mx-mn<18))[...,None]; return Image.fromarray(np.where(w,a/255*np.array(c,'f4'),a).astype('u1'))
def paintof(liv): # one airline's picture, with a part taken from a second picture where needed
    im=load(liv['paint'],True)
    if 'patch' in liv: p,a,b,c,d=liv['patch']; im=im.copy(); w,h=im.size; q=tuple(int(v) for v in (a*w,b*h,c*w,d*h)); im.paste(load(p,True).resize(im.size).crop(q),q[:2])
    return im
SIDE=C.get('paneSide',[1.2,2.3]) # how far from the middle the skin with the cabin windows lies: a small body needs its own, or the windows land on the engines
def bypane(D): # skin faces at a window that lie in the picture's mixed corner (the exits over the wing), so that no window is left out
    P=D['P']; c=P.mean(1); m=np.zeros(len(P),bool); tex=np.array([s['tex'] in C['main'] for s in L['isl']])[D['I']]
    for x0,y0,z0,h,l in L.get('panes') or []: m|=tex&(np.abs(P[:,:,0]).min(1)>SIDE[0])&(np.abs(P[:,:,0]).max(1)<SIDE[1])&(c[:,0]*x0>0)&(P[:,:,1].min(1)<y0+h)&(P[:,:,1].max(1)>y0-h)&(P[:,:,2].min(1)<z0+l)&(P[:,:,2].max(1)>z0-l)
    return m
def panes(a,P,N,ok): # cabin windows for bodies whose windows are not in the paint
    side=(np.abs(P[...,0])>SIDE[0])&(np.abs(P[...,0])<(SIDE[1] if 'paneSide' in C else 4)); m=ok&(np.abs(N[...,0])>.6)&side; z,y=P[...,2],P[...,1]; D=np.full(ok.shape,9.,'f4')
    if L.get('panes'):
        for x0,y0,z0,h,l in L['panes']:
            q=m&(np.abs(z-z0)<.3)&(np.abs(y-y0)<.35)&(P[...,0]*x0>0); r=.075; d=np.hypot(np.maximum(np.abs(z[q]-z0)-(l/2-r-.012),0),np.maximum(np.abs(y[q]-y0)-(h/2-r-.012),0))-r; D[q]=np.minimum(D[q],d)
    else:
        f=[d for d in L['doors'] if d['name']=='L1'][0]; r=[d for d in L['doors'] if d['name']=='L2'][0]; y0=f['lo'][1]+.97; z0=f['hi'][2]+1.15; z1=r['lo'][2]-.75; n=int((z1-z0)/.508); k=np.round((z-z0)/.508).clip(0,n); D=np.where(m,np.hypot(np.maximum(np.abs(z-z0-k*.508)-.055,0),np.maximum(np.abs(y-y0)-.10,0))-.075,9)
    t=(.5-D/.025).clip(0,1)[...,None]; t2=(.5-(D-.03)/.025).clip(0,1)[...,None]*.55; a=a*(1-t2)+np.array([150,154,160])*t2; return a*(1-t)+np.array([36,42,50])*t
def base(liv):
    if C.get('places'): return paintof(liv).convert('RGB').resize((W,H),Image.LANCZOS) # laid out for this type already: nothing moves
    im=Image.new('RGB',(W,H),(200,200,200))
    for s in L['isl']:
        t=s['tex']; src=paintof(liv) if t in C['main'] else load(liv.get('tex',{}).get(t) or C['textures'][t]);  x,y,w,h=s['pos']; b=s['box']; g=3
        if liv.get('cowl') and t in ENG: src=cowl(src,liv['cowl'])
        sw,sh=src.size; fx=(b[2]-b[0])/w; fy=(b[3]-b[1])/h
        im.paste(src.resize((w+2*g,h+2*g),Image.LANCZOS,box=(max(0,(b[0]-g*fx)*sw),max(0,(1-b[3]-g*fy)*sh),min(sw,(b[2]+g*fx)*sw),min(sh,(1-b[1]+g*fy)*sh))),(x-g,y-g))
    return im
def tiles(a): # the ramps of metal, glass and rubber (cfg: "tiles"): flat panes use a pixel or two of them, which got lost in the colour of their neighbours; the whole ramp stays, so nothing white lies beside a dark pane from far away either
    global edge
    a=np.asarray(a).copy(); edge=edge.copy()
    for t,B in C.get('tiles',{}).items():
        s=np.asarray(load(C['textures'][t]).convert('RGB').resize((W,H)))
        for x0,y0,x1,y1 in B: a[y0:y1,x0:x1]=s[y0:y1,x0:x1]; edge[y0:y1,x0:x1]=True
    return Image.fromarray(a)
def finish(a,liv,name):
    if C.get('tiles'): a=tiles(a)
    if C.get('holes'): # panes that are glass of their own leave holes in the skin's picture; the last level has no holes any more and shows what is painted there
        from scipy.ndimage import binary_fill_holes,binary_erosion; keep=edge|(binary_erosion(binary_fill_holes(mask)&~mask)&(np.asarray(a).max(-1)<90)); a=bleed(np.asarray(a),keep)
    else: a=bleed(a,edge)
    for i,c in enumerate(L['swatches']): a[H-16:,i*16:i*16+16]=c
    im=Image.fromarray(a); im.save(f'{od}/{name}.png'); im.save(f'{od}/{name}.webp',quality=86,method=5); print(tid,name,os.path.getsize(f'{od}/{name}.webp')//1024,'KB',flush=True)
def lay(tri,sel): # position of every texel of the chosen triangles
    P,N,ok=np.zeros((H,W,3),'f4'),np.zeros((H,W,3),'f4'),np.zeros((H,W),bool); tri={k:tri[k] for k in ('P','U')}
    for k in np.nonzero(sel)[0]:
        p,u=tri['P'][k],tri['U'][k]; q=np.stack([u[:,0]*W-.5,(1-u[:,1])*H-.5],1); lo=np.floor(q.min(0)-1).astype(int).clip(0); hi=np.ceil(q.max(0)+1).astype(int); hi=np.minimum(hi,[W-1,H-1])
        X,Y=np.meshgrid(np.arange(lo[0],hi[0]+1),np.arange(lo[1],hi[1]+1)); d=(q[1,1]-q[2,1])*(q[0,0]-q[2,0])+(q[2,0]-q[1,0])*(q[0,1]-q[2,1])
        if abs(d)<1e-9: continue
        a=((q[1,1]-q[2,1])*(X-q[2,0])+(q[2,0]-q[1,0])*(Y-q[2,1]))/d; b=((q[2,1]-q[0,1])*(X-q[2,0])+(q[0,0]-q[2,0])*(Y-q[2,1]))/d; c=1-a-b; e=.6/max(1,math.sqrt(abs(d))); m=(a>=-e)&(b>=-e)&(c>=-e)
        n=np.cross(p[1]-p[0],p[2]-p[0]); n/=max(1e-9,np.linalg.norm(n)); ys,xs=Y[m],X[m]; P[ys,xs]=a[m][:,None]*p[0]+b[m][:,None]*p[1]+c[m][:,None]*p[2]; N[ys,xs]=n; ok[ys,xs]=True
    return P,N,ok
def glbtri(p): # the simple traffic models: one body, one picture
    import struct; d=open(p,'rb').read(); n=struct.unpack('<I',d[12:16])[0]; J=json.loads(d[20:20+n]); B=d[28+n:]
    def acc(i):
        a=J['accessors'][i]; v=J['bufferViews'][a['bufferView']]; k={'SCALAR':1,'VEC2':2,'VEC3':3}[a['type']]; t={5126:'<f4',5123:'<u2',5125:'<u4'}[a['componentType']]
        return np.frombuffer(B,t,a['count']*k,v.get('byteOffset',0)+a.get('byteOffset',0)).reshape(-1,k)
    P=[];U=[]
    for nd in J['nodes']:
        if nd.get('name')!='body': continue
        for pr in J['meshes'][nd['mesh']]['primitives']:
            m=J['materials'][pr['material']]['pbrMetallicRoughness']
            if 'baseColorTexture' not in m: continue
            I=acc(pr['indices']).reshape(-1,3).astype(int); u=acc(pr['attributes']['TEXCOORD_0']).astype('f4').copy(); u[:,1]=1-u[:,1]; P.append(acc(pr['attributes']['POSITION'])[I]); U.append(u[I])
    return np.concatenate(P).astype('f4'),np.concatenate(U).astype('f4')
def crown(P): # height of the roof line: median of rays from above
    import bpy; from mathutils.bvhtree import BVHTree
    b=BVHTree.FromPolygons([tuple(map(float,v)) for v in P.reshape(-1,3)],[(i*3,i*3+1,i*3+2) for i in range(len(P))]); h=[b.ray_cast((.12,30,z/2),(0,-1,0),60)[0] for z in range(-20,9)]; return float(np.median([q[1] for q in h if q]))
def other(liv,D):
    st=liv.get('from','b738'); SC=CFG['types'][st]; sl=SC['liveries'][liv['move']]; sd=os.path.dirname(ld.rstrip('/'))+'/'+st; SL=json.load(open(sd+'/layout.json')); S=np.load(sd+'/tri.npz')
    d0=[d for d in SL['doors'] if d['name']=='L1'][0]; d1=[d for d in L['doors'] if d['name']=='L1'][0]; shift=np.array([0,0,SL['mid']],'f4') if liv.get('unstretch') else np.array([0,((d1['lo'][1]+d1['hi'][1])-(d0['lo'][1]+d0['hi'][1]))/2,((d1['lo'][2]+d1['hi'][2])-(d0['lo'][2]+d0['hi'][2]))/2],'f4')
    main=np.array([s['tex'] in SC['main'] for s in SL['isl']])[S['I']]&(S['K']<2); wide=np.abs(S['P'][:,:,0]).max(1); src=main&((wide<2.3)|(wide>16)); print('source triangles',src.sum(),'shift',shift.round(2)); return S['P'][src]+shift,S['S'][src],sl
def moved(liv): # paint taken from another aircraft of the same width, by place on the body
    import bpy; from mathutils.bvhtree import BVHTree; from mathutils import Vector
    from mathutils.interpolate import poly_3d_calc
    D=np.load(ld+'/tri.npz')
    if 'traffic' in liv:
        SP,SS=glbtri(HERE+'/glb/fgai/'+liv['traffic']+'.glb'); wide=np.abs(SP[:,:,0]).max(1); n=np.cross(SP[:,1]-SP[:,0],SP[:,2]-SP[:,0]); src=(wide<2.6)|(wide>16); SP=SP[src].copy(); SS=SS[src]; dp=D['P'][D['K']==0]; dy=crown(dp)-crown(SP); SP[:,:,1]+=dy; print('source triangles',src.sum(),'up by',round(dy,2)); sl=dict(paint=liv['picture'],tone=liv.get('tone')); 
    else:
        SP,SS,sl=other(liv,D)
    x_of=lambda z:z
    if liv.get('unstretch'): # a longer body: repeat whole window frames where the source is shorter
        ka,b_=C['cut']; mid=L['mid']; fr=.5334
        def x_of(z):
            x=z+mid; X0,pl=liv['unstretch']; ad=ka[1]-b_[1]
            if X0<=x<ka[2]: return x
            if x<X0: return x+ad if x<X0-ad else X0+(x-X0+ad)%pl # the airline's name stays whole; plain window frames repeat behind it
            for k in range(len(ka)-1):
                if b_[k]<=x<b_[k+1] or k==len(ka)-2:
                    if b_[k+1]-b_[k]>ka[k+1]-ka[k]+.1 and k not in(0,len(ka)-2): p=int((ka[k+1]-ka[k])/fr)*fr; return ka[k]+(x-b_[k])%p
                    return ka[k]+(x-b_[k])
    bv=BVHTree.FromPolygons([tuple(map(float,v)) for v in SP.reshape(-1,3)],[(i*3,i*3+1,i*3+2) for i in range(len(SP))])
    di=np.array([s['tex'] in C['main'] and s['cen']>.8 for s in L['isl']]); wl=np.array([s['tex'] in C['main'] and s['cen']<.8 and s['up']<.6 for s in L['isl']])
    P,N,ok=lay(D,di[D['I']]|(wl[D['I']]&(np.abs(D['P'][:,:,0]).min(1)>16)))
    img=np.asarray(paintof(sl)).astype('f4'); sh,sw=img.shape[:2]; a=np.asarray(base(liv)).copy(); ys,xs=np.nonzero(ok); keep=np.asarray(base(liv)).astype(int)
    # windows, windscreen and belly grey stay as they are on the new body
    ck=ld+'/uv_'+(liv.get('traffic') or liv.get('from','b738'))+('_s' if liv.get('unstretch') else '')+'.npz'
    if os.path.exists(ck) and os.path.getmtime(ck)>os.path.getmtime(ld+'/tri.npz'): z=np.load(ck); uv,good=z['uv'],z['good']
    else:
        uv=np.zeros((len(ys),2),'f4'); good=np.zeros(len(ys),bool)
        for k,(y,x) in enumerate(zip(ys,xs)):
            p=P[y,x].copy(); p[2]=x_of(float(p[2])); nn=N[y,x]; o=Vector(p.tolist()); d=Vector(nn.tolist()); hit=None
            h=bv.ray_cast(o+d*.6,-d,1.6)
            if h[0] is None or h[1].dot(d)<.3: h=bv.find_nearest(o)
            if h[0] is None: continue
            i=h[2]; w=poly_3d_calc([Vector(v.tolist()) for v in SP[i]],h[0]); uv[k]=sum(w[j]*SS[i][j] for j in range(3)); good[k]=True
        np.savez_compressed(ck,uv=uv,good=good)
    ux=(uv[:,0]*sw-.5).clip(0,sw-1.01); uy=((1-uv[:,1])*sh-.5).clip(0,sh-1.01); x0=ux.astype(int);y0=uy.astype(int);fx=(ux-x0)[:,None];fy=(uy-y0)[:,None]
    col=(img[y0,x0]*(1-fx)+img[y0,x0+1]*fx)*(1-fy)+(img[y0+1,x0]*(1-fx)+img[y0+1,x0+1]*fx)*fy
    a[ys[good],xs[good]]=tone(col[good].round().clip(0,255).astype('u1'),sl.get('tone'))
    if liv.get('windows'): a=panes(a.astype('f4'),P,N,ok).round().clip(0,255).astype('u1')
    return a
ECK={}
def cowls(a,liv): # the engine covers take the paint of the older engine, place by place
    E=C['engine']; st=E['from']; SC=CFG['types'][st]; sd=os.path.dirname(ld.rstrip('/'))+'/'+st; sl=SC['liveries'][liv['cowls']]
    if not ECK:
        import re,bpy; from mathutils.bvhtree import BVHTree; from mathutils import Vector; from mathutils.interpolate import poly_3d_calc
        SL=json.load(open(sd+'/layout.json')); S=dict(np.load(sd+'/tri.npz')); D=dict(np.load(ld+'/tri.npz')); so=np.array([bool(re.search(E['src'],n)) for n in S['O']]); to=np.array([bool(re.search(E['dst'],n)) for n in D['O']]); print('engine triangles',so.sum(),to.sum())
        P,N,ok=lay(D,to); SP=S['P'][so]; SS=S['S'][so]; bv=BVHTree.FromPolygons([tuple(map(float,v)) for v in SP.reshape(-1,3)],[(i*3,i*3+1,i*3+2) for i in range(len(SP))]); ys,xs=np.nonzero(ok); uv=np.zeros((len(ys),2),'f4'); good=np.zeros(len(ys),bool); g0,g1=E['a']; h0,h1=E['b']; cy=[E['cy'][0]-float(L['ground']),E['cy'][1]-float(L['ground'])]
        for k,(y,x) in enumerate(zip(ys,xs)):
            p=P[y,x]; s=1 if p[0]>0 else -1; dx,dy=p[0]-s*E['cz'],p[1]-cy[0]; r=math.hypot(dx,dy)
            if N[y,x][0]*dx+N[y,x][1]*dy<0: continue
            q=Vector((s*E['cz']+dx*E['r'],cy[1]+dy*E['r'],h0+(p[2]+L['mid']-g0)/(g1-g0)*(h1-h0)-SL['mid'])); h=bv.find_nearest(q); i=h[2]; w=poly_3d_calc([Vector(v.tolist()) for v in SP[i]],h[0]); uv[k]=sum(w[j]*SS[i][j] for j in range(3)); good[k]=True
        ECK.update(uv=uv[good],ys=ys[good],xs=xs[good])
    img=np.asarray(paintof(sl)).astype('f4'); sh,sw=img.shape[:2]; uv=ECK['uv']; c=img[((1-uv[:,1])*sh-.5).round().clip(0,sh-1).astype(int),(uv[:,0]*sw-.5).round().clip(0,sw-1).astype(int)]; a=a.copy(); a[ECK['ys'],ECK['xs']]=tone(c.round().clip(0,255).astype('u1'),sl.get('tone')); return a
def outline(a): # thin joint lines around doors that were cut out of the skin
    cu={d:c for d,c in L.get('cuts',{}).items() if C['cuts'][d].get('line',1)}
    if not cu: return a
    if 'q' not in OCK:
        D=dict(np.load(ld+'/tri.npz')); m_=np.array([s['tex'] in C['main'] for s in L['isl']])[D['I']]&(D['K']<2); c3=D['P'].mean(1); sel=np.zeros(len(c3),bool)
        for c in cu.values(): sel|=m_&(D['P'][:,:,2].max(1)>c['z'][0]-.1)&(D['P'][:,:,2].min(1)<c['z'][1]+.1)
        OCK['q']=lay(D,sel)
    P,N,ok=OCK['q']; a=np.asarray(a).astype('f4'); w=C.get('lineWidth',.018)
    for c in cu.values():
        b=c['face']=='belly'; u=P[...,0] if b else P[...,1]; m=ok&((N[...,1]<-.3) if b else ((P[...,0]*c['side']>.4)&(np.abs(N[...,0])>.2))); (z0,z1),(y0,y1),r=c['z'],c['y'],c['r']
        d=np.hypot(np.maximum(np.abs(P[...,2]-(z0+z1)/2)-(z1-z0)/2+r,0),np.maximum(np.abs(u-(y0+y1)/2)-(y1-y0)/2+r,0))-r; d=np.where((np.abs(P[...,2]-(z0+z1)/2)<(z1-z0)/2-r)&(np.abs(u-(y0+y1)/2)<(y1-y0)/2-r),np.maximum(np.abs(P[...,2]-(z0+z1)/2)-(z1-z0)/2,np.abs(u-(y0+y1)/2)-(y1-y0)/2),d)
        t=np.where(m,(1.4-np.abs(d)/w).clip(0,1)*.5,0)[...,None]; lum=a.mean(-1,keepdims=True); a=a*(1-t)+np.where(lum>70,a*.35+20,a*.6+70)*t
    return a.round().clip(0,255).astype('u1')
def erase(a): # a door that the source painted in the wrong place: the skin beside it is drawn across (place by place, from both ends)
    if not C.get('erase'): return a
    D=dict(np.load(ld+'/tri.npz')); m_=np.array([s['tex'] in C['main'] for s in L['isl']])[D['I']]&(D['K']<2); a=np.asarray(a).astype('f4')
    for e in C['erase']:
        (z0,z1),(y0,y1),sd=[v-next(C['cuts'][k]['z'][0]-c['z'][0] for k,c in L['cuts'].items()) for v in e['z']],e['y'],e['side']; T=D['P']; sel=m_&(T[:,:,2].max(1)>z0-.4)&(T[:,:,2].min(1)<z1+.4)&(T[:,:,1].max(1)>y0-.1)&(T[:,:,1].min(1)<y1+.1); P,N,ok=lay(D,sel); ok=ok&(P[...,0]*sd>.3); y,z=P[...,1],P[...,2]; sc=[]
        for lo,hi in((z0-.12,z0-.03),(z1+.03,z1+.12)):
            q=ok&(z>lo)&(z<hi)&(y>y0-.1)&(y<y1+.1); o=np.argsort(y[q]); yy=y[q][o]; cc=a[q][o]; g=np.linspace(y0,y1,60); sc.append(np.stack([np.interp(g,yy,np.convolve(np.pad(cc[:,k],(4,4),'edge'),np.ones(9)/9,'valid')) for k in range(3)],1))
        q=ok&(z>=z0)&(z<=z1)&(y>=y0)&(y<=y1); g=np.linspace(y0,y1,60); w=0 if e.get('front') else ((z[q]-z0)/(z1-z0))[:,None]; a[q]=np.stack([np.interp(y[q],g,sc[0][:,k]) for k in range(3)],1)*(1-w)+np.stack([np.interp(y[q],g,sc[1][:,k]) for k in range(3)],1)*w; print('erased',int(q.sum()),'points')
    return a.round().clip(0,255).astype('u1')
CLN={}
def clean(a,liv): # paint that came from another model of the type: its own windows and doors sit elsewhere, so they are taken out and the doors of this model get their line
    q=liv.get('clean')
    if not q: return a
    from PIL import ImageFilter
    if 'q' not in CLN: D=dict(np.load(ld+'/tri.npz')); CLN['q']=lay(D,np.array([s['tex'] in C['main'] for s in L['isl']])[D['I']]&(D['K']<2))
    P,N,ok=CLN['q']; n0=L['nose'] if 'nose' in L else P[...,2][ok].min(); z,y=P[...,2]-n0,P[...,1]; sd=ok&(np.abs(P[...,0])>.9)&(np.abs(N[...,0])>.25); wd=ok&(np.abs(P[...,0])>.3)&(y>1.4); a=np.asarray(a).astype('u1').copy()
    for b in q.get('doors',[]):
        m=wd&(z>b[0])&(z<b[1])&(y>b[2])&(y<b[3])&((P[...,0]*b[5]>0) if len(b)>5 else True)
        if len(b)>4 and b[4]=='across': # bands that run along the aircraft: drawn across from both ends, height by height
            for sg in (1,-1):
                ms=wd&(P[...,0]*sg>0)&(y>b[2]-.1)&(y<b[3]+.1); g=np.linspace(b[2],b[3],90); ends=[]
                for lo,hi in((b[0]-.16,b[0]-.02),(b[1]+.02,b[1]+.16)):
                    e_=ms&(z>lo)&(z<hi); o=np.argsort(y[e_]); yy=y[e_][o]; cc=a[e_][o].astype('f4'); ends.append(np.stack([np.interp(g,yy,cc[:,j]) for j in range(3)],1))
                w=ms&(z>=b[0])&(z<=b[1])&(y>=b[2])&(y<=b[3]); t=((z[w]-b[0])/(b[1]-b[0]))[:,None]; a[w]=(np.stack([np.interp(y[w],g,ends[0][:,j]) for j in range(3)],1)*(1-t)+np.stack([np.interp(y[w],g,ends[1][:,j]) for j in range(3)],1)*t).round().clip(0,255).astype('u1')
            continue
        if len(b)>4 and b[4]=='flat':
            c=a[m].astype('f4'); k=(c[:,2]-c[:,0]>.3*(230-c[:,0])+3)&(c[:,0]<225); fill=np.where(k[:,None],c,np.median(c[~k],0)); K=np.zeros(m.shape,'u1'); wide=wd&(z>b[0]-.5)&(z<b[1]+.5)&(y>b[2]-.3)&(y<b[3]+.3); cw=a[wide].astype('f4'); K[wide]=((cw[:,2]-cw[:,0]>.3*(230-cw[:,0])+3)&(cw[:,0]<225))*255
            qz=q.get('mend',1); im_=Image.fromarray(K).filter(ImageFilter.MaxFilter(qz)).filter(ImageFilter.MinFilter(qz)); k2=(np.asarray(im_)[m]>0)&~k # letters that the old door line had cut through
            if (k&(c[:,0]<60)).any(): fill[k2]=np.median(c[k&(c[:,0]<60)],0)
            a[m]=fill.astype('u1')
        else:
            for _ in range(2): md=np.asarray(Image.fromarray(a).filter(ImageFilter.MedianFilter(q.get('size',15)))); a[m]=md[m]
    if q.get('cockpit'): # the other model's painted cockpit windows: dark spots around them take the colour of the skin next to them
        b=q['cockpit']; m=ok&(z>b[0])&(z<b[1])&(y>b[2])&(y<b[3]); base_=np.median(a[m&(a.max(-1)>120)],0); dk=m&(np.abs(a.astype('f4')-base_).max(-1)>28); dk=np.asarray(Image.fromarray((dk*255).astype('u1')).filter(ImageFilter.MaxFilter(7)))>0; a[dk&m]=base_.astype('u1'); print('cockpit paint',int(m.sum()),int((dk&m).sum()),base_)
    y0,y1=q['band']; f=a.astype('f4')
    for s,fr,to,up in [(s,*p) for s in (1,-1) for p in q['parts']]:
        m=sd&(P[...,0]*s>0)&(z>fr)&(z<to); edge=m&((y>y1)&(y<y1+.07) if up else (y<y0)&(y>y0-.07)); o=np.argsort(z[edge]); g=np.arange(fr,to,.02); zz=z[edge][o]; cc=f[edge][o]; k=np.searchsorted(zz,g).clip(0,len(zz)-1)
        w=m&(y>=y0)&(y<=y1); c=f[w]; new=np.stack([np.interp(z[w],g,np.array([np.median(cc[max(0,i-25):i+25,j]) for i in k])) for j in range(3)],1); keep=((c[:,2]-c[:,0]>45)&(not q.get('white'))|(c.min(1)>(190 if q.get('white') else 215)))&(z[w]<q.get('letters',0)); f[w]=np.where(keep[:,None],c,new)
    f=panes(f,P,N,ok); t=np.zeros(ok.shape,'f4')
    for d in L['doors']:
        if d['kind']=='cargo': continue
        (y0,y1),(z0,z1)=(d['lo'][1],d['hi'][1]),(d['lo'][2]-n0,d['hi'][2]-n0); r=.12; e=np.hypot(np.maximum(np.abs(z-(z0+z1)/2)-(z1-z0)/2+r,0),np.maximum(np.abs(y-(y0+y1)/2)-(y1-y0)/2+r,0))-r; e=np.where((np.abs(z-(z0+z1)/2)<(z1-z0)/2-r)&(np.abs(y-(y0+y1)/2)<(y1-y0)/2-r),-9,e); t=np.maximum(t,np.where(wd&(P[...,0]*d['side']>0),(1.6-np.abs(e)/.022).clip(0,1)*.55,0))
    t=t[...,None]; lum=f.mean(-1,keepdims=True); f=f*(1-t)+np.where(lum>90,f*.45+30,f*.5+110)*t; return f.round().clip(0,255).astype('u1')
OCK={}
only=sys.argv[4:]
PL=None
for n,liv in C['liveries'].items():
    if only and n not in only: continue
    if 'move' in liv or 'traffic' in liv: a=clean(moved(liv),liv)
    else:
        a=tone(np.asarray(base(liv)),liv.get('tone'))
        if L.get('panes') or liv.get('windows'):
            if PL is None:
                import time; t0=time.time(); lf=ld+'/lay.npy'; D=dict(np.load(ld+'/tri.npz'))
                if os.path.exists(lf) and os.path.getmtime(lf)>os.path.getmtime(ld+'/tri.npz'): Q=np.load(lf); PL=(Q[...,:3],Q[...,3:6],Q[...,6]>0)
                else: PL=lay(D,(np.array([s['tex'] in C['main'] and s['cen']>.8 for s in L['isl']])[D['I']]|bypane(D))&(D['K']==0)); np.save(lf,np.concatenate([PL[0],PL[1],PL[2][...,None]],2).astype('f4'))
                print('positions',round(time.time()-t0,1),'s',flush=True)
            a=panes(a.astype('f4'),*PL).round().clip(0,255).astype('u1')
    if 'cowls' in liv: a=cowls(np.asarray(a),liv)
    finish(outline(erase(a) if liv.get('erase',1) else a),liv,n)
