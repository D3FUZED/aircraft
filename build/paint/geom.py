# geom.py: where every point of an aircraft's picture lies on the aircraft, and which part it is. Reads only the game's own files (model.json through dump.mjs, meta.json, windows.json, Default.webp).
import os,json,re,numpy as np
from PIL import Image,ImageDraw
from comp import comps
from scipy.ndimage import map_coordinates
from PIL import Image,ImageDraw
H=os.path.dirname(os.path.abspath(__file__)); B=H+'/work'; A=os.path.abspath(H+'/../../assets/aircraft'); W,HT,SS=2048,1024,2
META=json.load(open(A+'/meta.json')); WIN=json.load(open(A+'/windows.json'))
BODY,FIN,ENG,TIP,GDOOR=1,2,3,4,5
WHITE={'e75s':'e175'} # has no white picture of its own, because nobody flies white in it: that of the other fits, both have the same places in it
RAD={'e175':1.505,'e75s':1.505,'e190':1.505,'e295':1.505,'at76':1.43,'at7f':1.43} # half the width where the measuring below goes wrong
SHAPE={'at7f':'at76','b75f':'b752','b76f':'b763'}
HUMP={'b74f','b48f'} # the upper deck of a 747: its crown is measured behind that hump, where all other types have theirs, and distances along the skin follow the real outline
RISES={'il76':([4,23.3],[4.2,6.2])} # the rear of the body rises so far that its underside lies above the middle of the front: how high the middle is, from where to where
BIG=HUMP|{'b77f','il76'} # freighters that never had cabin windows: there is nothing to paint over
REAR={'b74f':19.13,'b48f':21.93} # their rear door is only painted, so meta.json has none: its front edge
TIPS={'a319','a320','a321','a20n','a21n','b737','b738','b739','b38m','b39m','b752','a332','a333','a359','a388','e175','e75s','e190','e295','b74f','bcs1','bcs3','crj9','crjx','rj85'}
NARROW={'b190':.6,'b350':.6,'da62':.5} # half the width that a piece needs to count as the body
APART={'bcs1','bcs3'} # types whose parts were kept as pieces of their own: the fin, the aerials, what holds the engines
def sheet(t): return META[t].get('sheet',t) # whose pictures it wears: some shapes share those of a longer or shorter sister (sister.mjs)
def straight(t,P): # some aircraft stand a little nose down: turned back, so that a row of windows runs level
    w=WIN.get(t) or WIN.get(SHAPE.get(t)) or {}; k=w.get('k',SLOPE.get(t,0)); P=P.copy(); P[...,1]-=k*P[...,2]; return P
WY={'il76':4.55,'l410':1.995,'rj85':2.87,'crj9':3.16,'crjx':3.16,'a20n':4.40,'a319':4.38,'a320':4.38,'a321':4.36,'a332':6.18,'a333':6.22,'a359':5.97,'a388':6.25,'at76':2.32,'at7f':2.32,'b752':4.98,'b75f':4.98,'b763':5.15,'b76f':5.15,'b772':6.28,'b788':5.92,'e175':3.62,'e75s':3.62,'e190':3.56,'e295':3.86,'b77f':6.45,'b74f':6.35,'b48f':6.33} # height of the row of cabin windows, found with winrow.py, where windows.json has none. The big freighters have none: it is where the passenger aircraft has them, 1.2 m above the floor of the main deck
SLOPE={'crj9':0.0195,'crjx':0.0165,'a332':0.0255,'a333':0.024,'b772':0.009,'b788':0.0045,'b77f':0.0145,'bcs1':0.0125,'bcs3':0.0125}
for t,m in META.items(): # a longer or shorter shape has its windows and its body where the one has whose pictures it wears
    if 'sheet' in m:
        for D in (WY,SLOPE,RAD): D.update({t:D[m['sheet']]} if m['sheet'] in D and t not in D else {})
        if m['sheet'] in TIPS: TIPS.add(t)
def across(B,zz): # where the pieces B cross the plane at zz
    pts=[]
    for i,j in ((0,1),(1,2),(2,0)):
        z0,z1=B[:,i,2],B[:,j,2]; m=(z0-zz)*(z1-zz)<0; k=((zz-z0[m])/(z1[m]-z0[m]))[:,None]; pts.append(B[m][:,i]+k*(B[m][:,j]-B[m][:,i]))
    q=np.concatenate(pts); return q[np.abs(q[:,0])<3.8]
def frame(t): # the measures that places are counted from
    M=META[t]; a,part,c=comps(t); a=a.copy(); a[...,:3]=P=straight(t,a[...,:3]); cen=P.mean(1); A3=np.linalg.norm(np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]),axis=1)/2; crown=M['crown']; L=M['len']
    mid=(np.abs(cen[:,2])<L*.32)&(np.abs(cen[:,0])<3.8)&(cen[:,1]<crown+.05)&(cen[:,1]>crown*.45); z=cen[:,2]
    n=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]); n/=np.maximum(1e-9,np.linalg.norm(n,axis=1,keepdims=True))
    front=(z>M['nose']+L*.17)&(z<M['nose']+L*.30)&(np.abs(cen[:,0])<3.8)&(A3>.004)&(part==0); q=P[front].reshape(-1,3); q=q[q[:,1]>crown*.12]
    cuts=[] # cut the body across in front of the wing: its top, its underside and its width
    big=[P[c==i] for i in np.unique(c) if (part[c==i]==0).mean()>.2 and np.abs(P[c==i][...,0]).min()<.6 and np.abs(P[c==i][...,0]).max()>NARROW.get(t,.8)]; B=np.concatenate(big) if big else P[part==0]
    for zz in np.linspace(M['nose']+L*.17,M['nose']+L*.30,12):
        q=across(B,zz)
        if len(q)>5: cuts.append((q[np.abs(q[:,0])<.6][:,1].max(),q[np.abs(q[:,0])<.6][:,1].min(),np.abs(q[:,0]).max()))
    cuts=np.array(cuts); hump=crown=float(np.median(cuts[:,0]))
    if t in HUMP: hump=float(cuts[:,0].max()); crown=float(np.median([(lambda q:q[np.abs(q[:,0])<.6][:,1].max())(across(B,zz)) for zz in np.linspace(M['nose']+L*.60,M['nose']+L*.68,8)]))
    belly=float(np.median(cuts[:,1])); R=RAD.get(t) or float(np.median(cuts[:,2])); D=crown-belly
    fin=(np.abs(cen[:,0])<.7)&(cen[:,1]>crown+.15)&(z>L*.1)&(np.abs(n[:,0])>.35); f=P[fin].reshape(-1,3); top=f[:,1].max()
    T=P[fin]; lines=[]
    for y in np.linspace(crown+.12*(top-crown),crown+.94*(top-crown),14):
        zs=[]
        for i,j in ((0,1),(1,2),(2,0)):
            y0,y1=T[:,i,1],T[:,j,1]; m=(y0-y)*(y1-y)<0; k=(y-y0[m])/(y1[m]-y0[m]); zs.append(T[m,i,2]+k*(T[m,j,2]-T[m,i,2]))
        zs=np.concatenate(zs); 
        if len(zs): lines.append((y,zs.min(),zs.max()))
    l=np.array(lines); up=l[len(l)//3:]; le=np.polyfit(up[:,0],up[:,1],1); te=np.polyfit(up[:,0],up[:,2],1) # straight edges of the fin, without the fillet in front of it
    win=WIN.get(t) or {}; wy=WY.get(t) or win.get('y') or belly+.60*D; d={x['name']:x for x in M['doors']}
    f={'t':t,'crown':crown,'belly':float(belly),'R':float(R),'D':float(D),'hump':hump,'win':float(wy),'nose':M['nose'],'tail':M['tail'],'L':L,'k':float(R/1.975),'fintop':float(top),'le':le.tolist(),'te':te.tolist(),'span':M['span'],
       'lines':l.tolist()}
    f['L1']=d['L1']['hi'][2] if 'L1' in d and d['L1']['hi'][2]<0 else M['nose']+.14*L; back=[x for x in M['doors'] if x['name'][0]=='L' and x['lo'][2]>L*.12]; f['L2']=max(back,key=lambda x:x['lo'][2])['lo'][2] if back else REAR.get(t,M['tail']-.22*L); f['finroot']=float(np.polyval(le,crown)); f['finend']=float(np.polyval(te,crown))
    return f,a,part,c,n,A3
def engines(P,part,c,A3,n,L,R,arms=True): # the covers: large round pieces under the wings, outside of the body. Without `arms`, what holds them under the wing isn't one of them
    out=[]; box={}
    for i in np.unique(c):
        m=c==i; p=P[m].reshape(-1,3); lo,hi=p.min(0),p.max(0); box[i]=(m,lo,hi,A3[m].sum())
    for side in (-1,1):
        E=[(i,)+b for i,b in box.items() if b[1][0]*side>1.2 and b[2][0]*side>1.2 and 1.<b[2][2]-b[1][2]<9 and b[3]>2 and .55<(b[2][0]-b[1][0])/(b[2][1]-b[1][1])<1.6 and (part[b[0]]==0).all() and b[2][0]-b[1][0]>.7]
        groups=[]
        for e in sorted(E,key=lambda e:-e[4]):
            x=(e[2][0]+e[3][0])/2; g=[q for q in groups if abs(q['x']-x)<1.2]
            if g or abs(x)<R: continue
            groups.append({'x':x,'y':(e[2][1]+e[3][1])/2,'r':max(e[3][0]-e[2][0],e[3][1]-e[2][1])/2,'lo':e[2],'hi':e[3],'id':e[0]})
        for g in groups:
            ids=[]
            for i,(m,lo,hi,ar) in box.items():
                p=P[m].reshape(-1,3); r=np.hypot(p[:,0]-g['x'],p[:,1]-g['y'])
                if ar>.25 and np.median(r)>.72*g['r'] and r.max()<1.22*g['r'] and (part[m]==0).all() and hi[2]>g['lo'][2]-4 and lo[2]<g['hi'][2]+.6 and (arms or hi[2]<g['hi'][2]+.6): ids.append(i)
            ids=ids or [g['id']]; q=P[np.isin(c,ids)].reshape(-1,3); out.append({'x':float(g['x']),'y':float(g['y']),'r':float(g['r']),'z0':float(q[:,2].min()),'z1':float(q[:,2].max()),'ids':ids})
    return out
def hull(P,part,c,F): # the body, without fin and tailplane: the longest piece that crosses the middle and is as wide as the body
    q=[(np.ptp(P[c==i][...,2]),i) for i in np.unique(c) if (part[c==i]==0).any() and np.abs(P[c==i][...,0]).min()<.6 and np.abs(P[c==i][...,0]).max()>F['R']*.9]; return P[c==max(q)[1]]
def middle(P,part,c,F): # half way between the top and the underside of the body, from nose to tail
    big=hull(P,part,c,F); r=[]
    for z in np.arange(F['nose']+.5,F['tail'],1.):
        q=across(big,z); q=q[np.abs(q[:,0])<.6][:,1]
        if len(q): r.append((z,(q.max()+q.min())/2))
    return np.array(r).T
def skin(P,part,c,F,Z): # the height of the body just beside the fin
    big=hull(P,part,c,F); r=[]
    for z in Z:
        q=across(big,min(z,F['tail']-1)); q=q[(np.abs(q[:,0])>.3)&(np.abs(q[:,0])<.9)&(q[:,1]>F['crown']-1.5)][:,1]; r.append(q.max() if len(q) else np.nan)
    r=np.array(r); ok=~np.isnan(r); return np.interp(Z,Z[ok],r[ok])
def girth(P,part,c,F,pos,big=None): # metres along the skin, up from the row of windows, for a body that isn't round: its outline every half metre, as distances from its middle in 60 directions
    big=hull(P,part,c,F) if big is None else big; yc=(F['crown']+F['belly'])/2; A=np.radians(np.linspace(-90,90,61)); Z=np.arange(F['nose']+1,F['tail']-2,.5); T=[]
    for z in Z:
        q=across(big,z); q[:,0]=np.abs(q[:,0])
        if not len(q): T.append(T[-1]); continue # behind the last skin that takes paint
        g=np.arctan2(q[:,1]-yc,q[:,0]); d=np.hypot(q[:,0],q[:,1]-yc); k=np.rint((g+np.pi/2)/(np.pi/60)).astype(int); r=np.array([d[k==i].max() if (k==i).any() else np.nan for i in range(61)]); ok=~np.isnan(r); r=np.interp(A,A[ok],r[ok]); x,y=r*np.cos(A),yc+r*np.sin(A)
        s=np.r_[0,np.cumsum(np.hypot(np.diff(x),np.diff(y)))]; T.append(s-np.interp(F['win'],y[10:],s[10:]) if y[-1]>F['win'] else s-s[-1])
    a=np.arctan2(pos[:,1]-yc,np.abs(pos[:,0])); return map_coordinates(np.array(T),[(pos[:,2]-Z[0])/.5,(a+np.pi/2)/(np.pi/60)],order=1,mode='nearest').astype('f4')
def build(t,force=False):
    import small
    if t in small.PARTS: F,r=small.build(t); r['frame']=F; return r # made in a few seconds, so no copy is kept
    fn=f'{B}/cache/{t}.npz'; src=[f'{B}/geo/{t}.f32',os.path.abspath(__file__)]
    if not force and os.path.exists(fn) and os.path.getmtime(fn)>max(map(os.path.getmtime,src)):
        d=np.load(fn,allow_pickle=False); r={k:d[k] for k in d.files if k!='frame'}; r['frame']=json.loads(str(d['frame'])); return r
    F,a,part,c,n,A3=frame(t); P=a[...,:3]; U=a[...,3:]; E=engines(P,part,c,A3,n,F['L'],F['R'],t not in BIG and t not in APART); F['eng']=[{k:v for k,v in e.items() if k!='ids'} for e in E]; cen=P.mean(1); M=META[t]
    cls=np.zeros(len(P),'i1'); half=F['span']/2; crown=F['crown']; hump=np.where(cen[:,2]<0,F['hump'],crown); yc=(crown+F['belly'])/2
    ym=yc if t not in HUMP|RISES.keys() else np.interp(cen[:,2],*(RISES.get(t) or middle(P,part,c,F))) # the rear of the body rises, and its underside lies above the middle of the front
    G={i+1 for i,m in enumerate(M['moves']) if m['ch']=='G'}; GD=[i for i in G if re.search(r'door|gd|gear_cover|dr\d',M['moves'][i-1]['name'],re.I)]; gear=np.isin(part,list(G)); gdoor=np.isin(part,GD)
    rad=np.c_[cen[:,0],cen[:,1]-ym]; rn=np.linalg.norm(rad,axis=1); out=(n[:,:2]*rad).sum(1)/np.maximum(rn,1e-6)
    one=np.zeros(len(P),bool) # wings, tailplanes and engines: pieces on one side only that reach out
    for i in np.unique(c): q=P[c==i][...,0]; one[c==i]=(q.min()>-.35 or q.max()<.35) and np.abs(q).max()>F['R']*1.35
    b=~one&(np.abs(cen[:,0])<F['R']+.12)&((cen[:,1]<hump+.12)|((np.abs(n[:,0])<.5)&(cen[:,1]<crown+.9*F['k'])))&((out>.05)|(np.abs(n[:,2])>.5)|((cen[:,2]>F['tail']-3)&(n[:,0]*cen[:,0]>0)&(np.abs(n[:,0])>.5)))&~gear&(cen[:,1]>F['belly']-.75*F['k']); cls[b]=BODY
    f=(np.abs(cen[:,0])<.75)&(cen[:,1]>crown)&(cen[:,2]>F['L']*.05)&(np.abs(n[:,0])>.3)&(cen[:,1]<F['fintop']+.1)
    if t in APART: tall=[i for i in np.unique(c[f]) if np.ptp(P[c==i][...,1])>.6 and np.abs(P[c==i][...,0]).max()<1]; b=f&~np.isin(c,tall); cls[b]=BODY; f&=~b; aerial=np.isin(c,[i for i in np.unique(c[b]) if len(P[c==i])<60]) # aerials and a strip of the roof are not the fin
    cls[f]=FIN
    fc={i for i in np.unique(c[f]) if (f&(c==i)).sum()>.6*(c==i).sum()}; cls[np.isin(c,list(fc))&(np.abs(n[:,0])>.3)]=FIN
    for k,e in enumerate(E):
        m=np.isin(c,e['ids']); r=np.c_[cen[:,0]-e['x'],cen[:,1]-e['y']]; o=(n[:,:2]*r).sum(1)/np.maximum(np.linalg.norm(r,axis=1),1e-6); nr=np.linalg.norm(n[:,:2],axis=1); cls[m&(o>(.12 if t in('at76','at7f') else .6)*np.maximum(nr,.2))&(cen[:,1]<e['y']+1.08*e['r'])]=ENG
    cls[(np.abs(cen[:,0])>half*(.97 if t in HUMP else .9))&(np.abs(n[:,0])>.45)&(cls==0)&(t in TIPS)]=TIP
    if t=='e175': cls[(np.abs(cen[:,0])>12.55)&(cls==0)]=TIP # bent up so softly that no direction says where it begins. This is where the colour of the short one ends in the same picture
    if t=='a388': r=np.ptp(P,1); cls[(cls==TIP)&(r[:,0]>1.2*r[:,1])]=0 # the front edge of the wing faces outwards too, so far does it sweep back
    cls[gdoor&(np.abs(cen[:,0])<F['R']+(.2 if t in BIG else 1.2))&(cen[:,1]>F['belly']-2.2*F['k'])]=GDOOR
    if t in APART: cls[(cls==GDOOR)&(cen[:,2]>-F['L']*.2)]=0 # the doors on the main legs have the grey of the wing, and share its picture
    if t=='il76': cls[(cls==0)&(part==0)&(np.abs(cen[:,0])<3.7)&(cen[:,1]<3.8)&(np.abs(cen[:,2])<12)&(U[...,1].max(1)<1-512/HT)]=BODY # the covers of the main wheels belong to the body
    if t=='c208': # two pieces that the measures above miss: the lower part of the rudder and the lower half of the pod under the belly
        cls[(cls==0)&(part==0)&(np.abs(cen[:,0])<.12)&(np.abs(n[:,0])>.8)&(cen[:,1]>2)&(cen[:,2]>4.6)]=FIN
        side=n[:,0]*np.sign(cen[:,0]); cls[(cls==0)&((part==0)|((part==5)&(side>.9)))&(np.abs(cen[:,0])<.75)&(cen[:,1]>.4)&(cen[:,1]<1.12)&(cen[:,2]>-4.1)&(cen[:,2]<2.6)&(side>-.2)&(n[:,1]<.5)]=BODY
    if t=='l410': # small and with everything at another place: the engines sit close to the body, the pods for the wheels belong to the belly, and tanks are its wing tips
        on=(cls==0)&(part==0)&(U[...,1].max(1)<1-20/HT); q=np.abs(cen[:,0]); near,wide=(np.array([f(np.abs(P[c==i][...,0])) if (c==i).any() else 0 for i in range(c.max()+1)])[c] for f in(np.min,np.max)) # not the plain colours at the foot of the picture
        cls[on&(q>9.4)]=TIP; cls[on&(near>1.75)&(wide<2.9)&(cen[:,1]>1.9)&(cen[:,1]<3.1)]=ENG; cls[on&(q<1.85)&(cen[:,1]<1.2)&(cen[:,2]<1.2)&(cen[:,2]>-2.6)]=BODY
        cls[on&(q<.17)&(cen[:,1]>2.95)&(cen[:,2]>4.2)]=FIN # also the narrow gap in front of the rudder
        small=np.array([(c==i).any() and np.ptp(P[c==i][...,2])<.5 and np.ptp(P[c==i][...,0])<.12 for i in range(c.max()+1)])[c]; cls[small&(part==0)&((cen[:,1]>2.78)|(cen[:,1]<.86))&(cen[:,2]<3.3)]=0 # aerials keep their white
        F['eng']=[{'x':x,'y':2.54,'r':.5,'z0':-3.45,'z1':-.87} for x in(-2.33,2.33)]
    w,h=W*SS,HT*SS; idx=np.full((h,w),-1,'i4'); Q=np.stack([U[...,0]*w-.5,U[...,1]*h-.5],2).astype('f8'); order=np.nonzero(cls)[0]
    if t in('a388','l410'): o=(cls[order]==TIP)&(n[order,0]*cen[order,0]>0)&((t=='a388')|(cen[order,0]<0)); order=np.r_[order[~o],order[o]] # both sides of the tip share a little of the picture, and more people see the outside
    Aff=np.full((len(P),3,3),np.nan)
    for k in order:
        q=Q[k]; d=(q[1,1]-q[2,1])*(q[0,0]-q[2,0])+(q[2,0]-q[1,0])*(q[0,1]-q[2,1])
        if abs(d)<1e-6: continue
        Aff[k]=np.linalg.solve(np.c_[q,np.ones(3)],P[k].astype('f8')).T; lo=np.floor(q.min(0)).astype(int).clip(0); hi=np.minimum(np.ceil(q.max(0)).astype(int),[w-1,h-1]); X,Y=np.meshgrid(np.arange(lo[0],hi[0]+1),np.arange(lo[1],hi[1]+1))
        u=((q[1,1]-q[2,1])*(X-q[2,0])+(q[2,0]-q[1,0])*(Y-q[2,1]))/d; v=((q[2,1]-q[0,1])*(X-q[2,0])+(q[0,0]-q[2,0])*(Y-q[2,1]))/d; m=(u>=-1e-4)&(v>=-1e-4)&(1-u-v>=-1e-4); idx[Y[m],X[m]]=k
    # The covers under the flaps and the undersides of the wings of some types lie right beside the belly in the picture, or on its edge. They have no paint, so the belly gives way.
    away=Image.new('L',(w,h)); pen=ImageDraw.Draw(away)
    for k in np.nonzero((cls==0)&(np.abs(cen[:,0])>F['R']*2.4))[0]: pen.polygon([tuple(map(float,q)) for q in Q[k]],fill=255)
    # Only the belly itself: doors, and the rear of the body on the A321 and the A330, share a place there with something else.
    belly=(cls==BODY)&(part==0)&(cen[:,2]<M['nose']+M['len']*.75); away=np.asarray(away)>0; idx[away&(idx>=0)&belly[idx]&(n[idx,1]<0)]=-1
    other=Image.new('L',(w,h),0); d=ImageDraw.Draw(other); [d.polygon([tuple(p+.5) for p in Q[k]],fill=1) for k in np.nonzero(cls==0)[0]]; other=np.asarray(other)>0
    brim=np.zeros((h,w),bool) # one piece touches the edge of the picture and would go on at the other side. It does on the 737s too, but there the signs on wing tips are placed with that in mind
    if t=='a388': brim[[0,-1]]=brim[:,[0,-1]]=True
    for i in range(10): # run on a little past the edge of every piece, but not from the tip of a wing onto the wing: a red tip left red marks on it
        for dy,dx in ((0,1),(0,-1),(1,0),(-1,0)):
            r=np.roll(idx,(dy,dx),(0,1)); m=(idx<0)&(r>=0)&~(away&belly[r])&~brim; m[m]=~(other[m]&(cls[r[m]]==TIP)); idx[m]=r[m]
    ys,xs=np.nonzero(idx>=0); k=idx[ys,xs]; pos=np.einsum('nij,nj->ni',Aff[k],np.stack([xs,ys,np.ones(len(xs))],1)).astype('f4')
    top=[]; bz=(cls==BODY)&(np.abs(cen[:,0])>.42*F['k'])&(np.abs(cen[:,0])<.95*F['k'])&(n[:,1]>.3)&(cen[:,1]>yc); zz=np.linspace(0,F['tail'],40)
    for z in zz: m=bz&(P[:,:,2].min(1)<=z)&(P[:,:,2].max(1)>=z); top.append(P[m][:,:,1].max() if m.any() else np.nan)
    top=np.array(top); ok=~np.isnan(top); root=np.interp(np.linspace(0,F['tail'],40),zz[ok],top[ok])
    if t in BIG: root=skin(P,part,c,F,zz)
    F['root']=[zz.tolist(),root.tolist()]; ck=cls[k]; near=((ck==FIN)|(ck==BODY))&(pos[:,2]>0)&(np.abs(pos[:,0])<.62*F['k']); nx=np.abs(n[k,0]); up=pos[:,1]>np.interp(pos[:,2],zz,root)+.05*F['k']; past=(t in BIG)&(pos[:,2]>np.polyval(F['te'],pos[:,1])+.15)|(t in APART and aerial[k]); isfin=near&up&((nx>.45)|(t in APART and np.isin(c,tall)[k]))&~past; ck=np.where(near&~isfin&(past|(pos[:,1]<np.interp(pos[:,2],zz,root)+.05*F['k'])),BODY,np.where(isfin,FIN,ck)).astype('i1')
    if t in APART: lo,hi=P.min(1)[k]-.1,P.max(1)[k]+.1; pos=np.clip(pos,lo,hi).astype('f4') # a face that is a line in the picture says nothing about its places
    r=dict(ys=ys.astype('i2'),xs=xs.astype('i2'),P=pos,N=n[k].astype('f4'),cls=ck)
    if t in HUMP: r['arc']=girth(P,part,c,F,pos)
    np.savez(fn,frame=json.dumps(F),**r); r['frame']=F; return r
if __name__=='__main__':
    import sys,time
    for t in (sys.argv[1:] or sorted(META)):
        t0=time.time(); g=build(t,True); F=g['frame']; print(t,{k:(round(v,2) if isinstance(v,float) else v) for k,v in F.items() if k not in('lines','eng')},[{k:round(v,2) for k,v in e.items()} for e in F['eng']],{n:int((g['cls']==i).sum()/4) for n,i in (('body',1),('fin',2),('eng',3),('tip',4),('gdoor',5))},round(time.time()-t0,1),'s')
