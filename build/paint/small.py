# small.py: the private aircraft and the one of the Coast Guard. Their pictures were laid out with a place of its own for every part, so here each of those places (an island) is one part of the aircraft, and paint covers it to its edge.
# small.py <type> ...: which islands belong to which part, how large they are, and what stays as the model has it.
import json,os,numpy as np
from PIL import Image,ImageDraw
from scipy.ndimage import binary_opening,binary_closing,binary_propagation,binary_dilation,binary_erosion,binary_fill_holes,distance_transform_edt,gaussian_filter,label,median_filter
from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
import geom; from geom import W,HT,SS,BODY,FIN,ENG,TIP,GDOOR,META,A
from comp import comps
WING,PLANE,PYLON,STRAKE,SPIN,TOP,AERIAL=6,7,8,9,10,11,12 # the wing, the tailplane, what holds an engine, the small fins below the tail, the cap of a propeller, the pod where fin and tailplane meet, the flat aerials on both sides of a fin
NAMES={BODY:'body',FIN:'fin',ENG:'engine',TIP:'tip',GDOOR:'nosedoor',WING:'wing',PLANE:'tailplane',PYLON:'pylon',STRAKE:'strakes',SPIN:'spinner',TOP:'fintop',AERIAL:'aerials'}
# An island belongs to the first box that holds all of it: distance from the middle, height, place along the aircraft, each from and to, in metres. Whatever fits none has no paint.
PARTS={
 'cl60':[(TIP,9.5,9.9,1.5,2.9,1.6,2.9),(ENG,1.5,3,2.1,3.7,.5,2.9),(PYLON,.6,2.2,2.2,3.3,.8,5.2),(PLANE,0,3.2,5.6,6.1,7.4,10.5),(FIN,0,.25,2.6,6.5,3.7,9.9),(GDOOR,.7,1.75,.8,1.05,-1,-.3),(BODY,0,1.5,.7,3.8,-10.5,8.9),(WING,1,9.7,.6,1.7,-3.7,2.5)],
 'e35l':[(TIP,9.7,10.7,1.8,3.5,2.3,4),(ENG,1.4,2.8,2.2,3.85,3.7,8.1),(PYLON,.8,1.7,2.7,3.2,4.1,8),(PLANE,0,3.85,6.05,6.45,10.2,12.9),(TOP,0,.2,5.7,6.6,10.5,13.3),(FIN,0,.25,3,6.4,4.4,12.2),(STRAKE,.02,.7,1.6,2.95,7.9,11.1),(BODY,0,1.2,.5,3.7,-13.2,10.9),(WING,1,9.9,.9,2.05,-2.8,3.5)],
 'pc24':[(AERIAL,.1,.36,3.6,3.95,5.4,5.8),(TIP,8.05,8.6,1.4,1.7,.1,1.4),(ENG,1,1.95,1.85,2.95,2.4,5.25),(PYLON,.35,1.2,2.3,2.65,2.6,5),(PLANE,0,3.45,4.7,4.95,5.9,8.2),(FIN,0,.3,2.45,5.25,2.1,8.4),(STRAKE,0,.1,1.4,2.25,3.9,6.6),(GDOOR,.85,1.65,.65,1,-.3,.5),(BODY,0,1.1,.45,3.05,-8.5,7),(WING,.75,8.15,.7,1.65,-2.1,1.3)],
 'pc12':[(AERIAL,.13,.31,2.9,3.2,5,5.4),(TOP,0,.15,3.85,4.35,4.9,7.3),(PLANE,0,2.65,3.95,4.25,5.3,6.8),(FIN,0,.2,1.6,4.05,1.3,6.9),(STRAKE,.25,.75,1.2,2.1,2,4.7),(SPIN,0,.35,1.3,2,-7.3,-6.4),(WING,.38,1.05,.8,1.1,-.85,-.1),(BODY,0,1.05,.85,4,-6.7,6.2),(WING,.85,8.2,.75,2.15,-2.4,-.1)],
 'b190':[(SPIN,2.3,2.85,1.45,2,-4.7,-3.9),(ENG,2,3.4,.85,2.05,-4.1,-.2),(STRAKE,2.3,2.45,3.9,4.75,7.9,8.5),(PLANE,0,2.85,4.5,4.85,6.9,8.9),(TOP,0,.15,4.45,4.9,6.5,8.8),(STRAKE,.35,1.65,2.1,2.35,5,6.2),(STRAKE,0,.75,1,2.15,4.3,7.2),(FIN,0,.15,2.2,4.65,2.3,8.7),(BODY,0,.75,.8,3.15,-8.9,7.8),(WING,.55,8.9,.85,2.55,-2.8,.3)],
 'dh8a':[(PLANE,0,4.05,7.15,7.5,8.5,10.75),(FIN,0,.55,2.9,7.65,-.9,11.05),(ENG,3.4,4.5,1.9,3.55,-4.6,1.8),(BODY,0,1.45,.6,3.55,-11.1,9.7),(WING,1.15,13,3,3.65,-2.8,.1)],
 'f2th':[(ENG,1.05,2.4,2.15,3.6,3.1,6.8),(PYLON,.5,1.35,2.55,3,2.75,6.9),(PLANE,.05,3.85,3.85,4.3,6.1,10.15),(FIN,0,.2,3.05,7.15,4.6,9.45),(BODY,0,1.35,.85,3.65,-10.2,9.25),(WING,1.1,10.75,1.05,3,-2.4,4.8)],
 'f900':[(ENG,1.15,2.35,2.28,3.5,2.95,6.05),(PYLON,.7,1.45,2.65,3.08,2.8,6.65),(PLANE,.05,3.85,4.3,4.9,6.1,10.1),(BODY,0,.62,3.4,5.05,2.5,8.7),(FIN,0,.2,4.55,7.6,5.9,9.45),(BODY,0,1.3,.85,3.7,-10.2,9.4),(WING,1.1,10.75,1.1,3.05,-1.95,5.3)],
 'c56x':[(ENG,1.15,2.15,1.7,2.95,.9,4.4),(PYLON,.48,1.4,1.92,2.4,1.2,4.35),(PLANE,0,3.32,2.78,3.48,5.25,7.1),(BODY,0,.55,2.3,3.55,2,7.3),(FIN,0,.18,2.45,5.3,5.4,8.05),(STRAKE,0,.72,1.45,1.95,4.2,6.45),(BODY,0,1,.63,2.87,-8.1,7.4),(WING,.4,8.65,.65,1.48,-1.95,2.05)],
 'e55p':[(TIP,7.68,8,1.3,2.25,1.6,3.05),(ENG,1,1.95,1.77,2.87,1.3,3.97),(PYLON,.5,1.25,2.06,2.48,1.45,4),(TOP,0,.18,4.16,4.93,5.46,7.82),(PLANE,.07,3,4.51,4.8,5.5,7.82),(FIN,0,.18,2.35,4.8,1.6,7),(STRAKE,0,.06,1.34,1.9,4.45,6.33),(BODY,0,1.12,.38,2.8,-7.9,6.47),(WING,.97,8,.78,2.18,-1.86,3)],
 'b350':[(SPIN,2.35,2.9,1.3,1.8,-5.9,-5.35),(ENG,2.2,3.05,.8,1.95,-5.45,-.6),(TOP,0,.15,4.05,4.4,4.6,7.15),(PLANE,0,2.85,4.1,4.35,4.9,6.95),(STRAKE,0,.05,1.2,2.05,2.2,5.6),(FIN,0,.12,2.1,4.25,1.35,6.8),(BODY,0,.8,.85,2.68,-7.15,5.9),(WING,.4,8.9,.9,2.5,-3.1,-.5)],
 'da62':[(ENG,1.25,2.2,.75,1.65,-2.8,.12),(PLANE,0,1.87,2.6,2.86,3.45,4.6),(FIN,0,.1,1,2.8,1.4,4.6),(BODY,0,.7,.88,2.3,-4.6,3.85),(WING,.45,7.3,.88,1.86,-2,-.25)]}
PARTS['f90p'],PARTS['c56p']=PARTS['f900'],PARTS['c56x'] # the same aircraft with plain tips, and the one that is 20 cm longer
TIPS={'e35l':9.5,'pc12':7.47,'b190':8.2,'f2th':10.05,'f900':10.05,'e55p':7.75,'b350':8.35,'da62':6.75} # from here on a wing bends up into its winglet, where both are one island
BARE={'cl60':[(2013,0,2048,110)],'e35l':[(1985,0,2048,165),(1050,827,1124,864)],'pc24':[(440,745,630,830),(1840,905,2048,1005)],'b190':[(199,917,317,965),(458,896,577,944),(1933,786,2023,864)],'dh8a':[(1753,0,1802,108)],'f2th':[(944,885,1161,993),(1416,898,1470,952)]} # places in the picture that never take paint: polished edges that several parts share, blinds of windows, lamps
PANES={'pc12':(1.95,2.5),'b190':(1.95,2.55)} # here a window is an island of its own with a rim in the colour of the body. Between these heights
STEP={'pc12','da62'} # the nose is lower than the cabin, so the top of the body is measured over the cabin
REAR={'b350':.441,'da62':1.2} # no door for bags behind the wing. L2 is the front edge of the only door on the King Air, which is not L1 here, and on the DA62 where the cabin ends
CABIN={'b350':(-3.9,.4),'da62':(-1.4,-.3)} # from where to where the width and the roof of the body are measured
REACH={'pc12':(4.4,2.62,6.2,2.33)} # the island of the body goes up into the fin: above the line from one place and height to the other it is fin
SHEEN={'pc24':{WING:([1.1,1.7,2.6,3],[.25,.25,.195,.18],9),PLANE:([0,4],[.21,.21],3.25)}} # the front edges of wing and tailplane are polished, nearly as light as the paint: at these places along the wing the strip is so wide, in metres, and here it ends
GLASS=('b350','da62') # their glass is a piece of its own that the lighter models leave out: these draw the panes that the white picture has under the glass, so a paint must leave them there. From close by nothing shows them
WORN={'pc12':[(838,480,882,491),(823,517,895,532)]} # grey in the white picture, but in the colour of the body on the real one: the handle of the front door and the plate at its foot. Of their grey only a third is kept, as shade
FRAMES={'pc24':[(540,57,633,199,0),(986,68,1058,134,1),(985,382,1062,451,1),(172,244,257,402,1)],'e55p':[(1459,907,1496,1003,0),(972,317,1048,374,0)]} # doors with a wide grey frame in the white picture, which not every airline has, and whether a line may be drawn there. The last one is the frame of the front door as a piece of its own, above the first one
GRILLES={'e55p':[(355,423,396,471),(308,484,347,527),(1641,76,1690,102),(1700,159,1739,222),(1705,234,1726,262)]} # openings with slats at the tail, grey in the white picture: the paint runs over them and only their shade stays, or they shine on a dark aircraft
SLOTS={'c56x':[(338,383,398,405)],'c56p':[(334,379,394,401)]} # a row of dark slots so close together that the kit took the row for one window and left the white between them: they stay dark, and what is between them takes paint
UNDER={'f2th','f900','f90p','c56x','c56p','e55p'} # under the panes, which are pieces of their own, the white picture has the windows once more: far away the skin closes over the panes, and there one sees these
FLAT={'b190','dh8a','b350','da62'} # the engines are flat on their sides, so signs on them go straight up and not round
TWICE,PLAIN={},{} # boxes in the picture of the body where bands are painted once more too, under those that are cut out of it: a lighter shape has the plain skin there. And plain colours at the foot of the picture that an airline may change: a name, and the box of that colour
# A shape that we don't give away has its rows in private.json: that file stays out of the public copy of this kit (onlyHanded in tools/aircraft-source.ts), and so does the shape.
if os.path.exists(geom.H+'/private.json'):
    for t,r in json.load(open(geom.H+'/private.json')).items(): PARTS[t]=[({v:k for k,v in NAMES.items()}[n],*b) for n,*b in r['parts']]; BARE.update({t:r['bare']} if 'bare' in r else {}); FRAMES.update({t:r['frames']} if 'frames' in r else {}); SLOTS.update({t:r['slots']} if 'slots' in r else {}); TIPS.update({t:r['tips']} if 'tips' in r else {}); UNDER|={t} if r.get('under') is True else set(); TWICE.update({t:r['under']} if isinstance(r.get('under'),list) else {}); PLAIN.update({t:r['plain']} if 'plain' in r else {})
def pieces(U,P): # which triangles hang together in the picture and on the aircraft
    q=np.round(np.concatenate([U.reshape(-1,2)*8,P.reshape(-1,3)/.004],1)).astype('i8'); _,v=np.unique(q,axis=0,return_inverse=True); v=v.reshape(-1,3); n=v.max()+1
    _,l=connected_components(coo_matrix((np.ones(len(v)*2),(np.r_[v[:,0],v[:,1]],np.r_[v[:,1],v[:,2]])),shape=(n,n)),False); return l[v[:,0]]
def picture(t): return np.asarray(Image.open(f'{A}/{geom.sheet(t)}/Default.webp').convert('RGB')).astype('f4')
def islands(t,a,part,P,n,A3): # the part of every triangle, 0 for none
    U=a[...,3:]*[W,HT]; L=pieces(U,P); lum=picture(t).min(2); w=np.array([[.6,.2,.2],[.2,.6,.2],[.2,.2,.6],[1/3,1/3,1/3]]); q=np.einsum('kj,njd->nkd',w,U).astype(int).clip(0,[W-1,HT-1]); light=(lum[q[...,1],q[...,0]]>190).mean(1)
    moves=META[t]['moves']; gear={i+1 for i,m in enumerate(moves) if m['ch']=='G'}; doors={i for i in gear if 'door' in moves[i-1]['name'].lower()}; cls=np.zeros(len(P),'i1')
    for i in np.unique(L):
        m=L==i; u=U[m].reshape(-1,2); u0,u1=u.min(0),u.max(0); p=P[m].reshape(-1,3); x=np.abs(p[:,0]); parts=set(part[m].tolist())
        if u0[1]>HT-22 or (u1-u0).min()<2 or parts&(gear-doors): continue # a plain colour at the foot of the picture, a single dot, a wheel or a leg
        if any(u0[0]>=b[0] and u0[1]>=b[1] and u1[0]<=b[2] and u1[1]<=b[3] for b in BARE.get(t,[])): continue
        lo,hi=[x.min(),p[:,1].min(),p[:,2].min()],[x.max(),p[:,1].max(),p[:,2].max()]; k=next((r[0] for r in PARTS[t] if lo[0]>=r[1]-.03 and hi[0]<=r[2]+.03 and lo[1]>=r[3]-.03 and hi[1]<=r[4]+.03 and lo[2]>=r[5]-.03 and hi[2]<=r[6]+.03),0); s=(light[m]*A3[m]).sum()/A3[m].sum()
        pane=k==BODY and t in PANES and .1<s<.7 and lo[1]>PANES[t][0] and hi[1]<PANES[t][1]+.05 and np.abs(n[m,0]).mean()>.6
        if s>.7 or pane or k==SPIN or k==BODY and any(u0[0]>=b[0] and u0[1]>=b[1] and u1[0]<=b[2] and u1[1]<=b[3] for b in FRAMES.get(t,[])): cls[m]=k
    cls[(cls==BODY)&np.isin(part,list(doors))]=GDOOR; return cls,L,U
def slices(T,ax,V): # where the triangles T cross planes along one axis: the front and the rear end there
    r=[]
    for v in V:
        z=[]
        for i,j in ((0,1),(1,2),(2,0)):
            a,b=T[:,i],T[:,j]; m=(a[:,ax]-v)*(b[:,ax]-v)<0; k=(v-a[m,ax])/(b[m,ax]-a[m,ax]); z.append(a[m,2]+k*(b[m,2]-a[m,2]))
        z=np.concatenate(z); r.append((z.min(),z.max()) if len(z) else (np.nan,np.nan))
    r=np.array(r); ok=~np.isnan(r[:,0]); return [np.interp(V,V[ok],r[ok,i]).tolist() for i in (0,1)]
def frame(t):
    F,a,part,c,n,A3=geom.frame(t); P=a[...,:3]; M=META[t]; cls,L,U=islands(t,a,part,P,n,A3); cen=P.mean(1); C1=next((d['lo'][2] for d in M['doors'] if d['name']=='C1' and d['lo'][2]>F['L1']),REAR.get(t)); hull=P[cls==BODY]
    cut=[]
    for z in np.linspace(max(F['L1']+.2,CABIN.get(t,(-99,0))[0]),min(1.,CABIN.get(t,(0,C1))[1]),12): q=geom.across(hull,z); cut.append((q[np.abs(q[:,0])<.35][:,1].max(),np.abs(q[q[:,1]>F['win']-.4][:,0]).max()))
    top,F['R']=map(float,np.median(cut,0)); F['crown']=F['hump']=top if t in STEP else F['crown']; F['D']=F['crown']-F['belly']; F['k']=F['R']/1.975; F['L2']=C1 # there is no rear door for passengers: the one for the bags
    wire=(np.ptp(P[...,2],1)>3)&(cls==0) # an aerial from the roof to the top of the fin
    fin=P[np.isin(cls,(FIN,TOP))]; F['fintop']=float(fin[...,1].max()); foot=P[cls==PLANE][...,1].min(); near=lambda y:slices(P[(np.abs(cen[:,0])<.3)&~wire&(cen[:,1]>F['crown']-.5)&(cen[:,2]>F['L']*.05)&(np.abs(n[:,0])>.35)],1,y) # the straight edges of the fin, between the fillet at its foot and the pod at its top. Where the tailplane sits low on it, they are above that
    head=P[cls==PLANE][...,1].max(); y=np.linspace(F['crown']+.45*(foot-F['crown']),foot-.12*(foot-F['crown']),12) if foot>(F['crown']+F['fintop'])/2 else np.linspace(head+.1*(F['fintop']-head),head+.8*(F['fintop']-head),12); e=near(y); F['le'],F['te']=(np.polyfit(y,q,1).tolist() for q in e); y=np.linspace(F['crown']+.12*(F['fintop']-F['crown']),F['fintop']-.05,14); F['lines']=np.c_[y,np.array(near(y)).T].tolist()
    F['finroot']=float(np.polyval(F['le'],F['crown'])); F['finend']=float(np.polyval(F['te'],F['crown']))
    F['chord']={}; far=np.abs(P[...,0]).max(1)
    for k,ax in ((WING,0),(PLANE,0),(TIP,1)): # the front and the rear edge at every place from the root to the end, with the polished strip in front
        m=cls==k
        if k==TIP and t in TIPS: m=(cls==WING)&(cen[:,1]>0)&(np.abs(cen[:,0])>TIPS[t]) | (cls==TIP)
        if not m.any(): continue
        T=P[m]; T=np.concatenate([np.abs(T[...,:1]),T[...,1:]],2); lo,hi=T[...,ax].min(),T[...,ax].max()
        if k==WING: lo,hi=max(lo,F['R']*1.25),min(hi,TIPS.get(t,99)) # where the winglet begins, the wing ends
        V=np.linspace(lo+.02*(hi-lo),hi-.02*(hi-lo),24); V[0],V[-1]=lo+.004*(hi-lo),hi-.004*(hi-lo); edge=slices(T,ax,V)
        if k!=TIP: # a strip of metal or rubber in front has no paint, but it is the front edge all the same. What sticks out further belongs to an engine
            x=np.abs(cen[:,0]); z=cen[:,2]-np.interp(x,V,edge[0]); q=(cls==0)&(part==0)&(far<=T[...,0].max()+.05)&(x>V[0])&(z>-.45)&(cen[:,2]<np.interp(x,V,edge[1]))&(P[...,1].min(1)>T[...,1].min()-.05)&(P[...,1].max(1)<T[...,1].max()+.05); more=P[q]; T=np.concatenate([T,np.concatenate([np.abs(more[...,:1]),more[...,1:]],2)]); edge=slices(T,ax,V)
        if k!=TIP: edge=[[2*q[1]-q[2],*q[1:-1],2*q[-2]-q[-3]] for q in edge] # both ends are round, and the lines go on straight
        if k==WING: edge[0]=median_filter(edge[0],7,mode='nearest').tolist() # an engine hides the front edge
        F['chord'][NAMES[k]]=[V.tolist(),*edge]
    w=F['chord']['wing']; F['wing0'],F['wing1']=w[1][0],w[2][0]; F['eng']=[]
    for s in (-1,1):
        m=(cls==ENG)&(cen[:,0]*s>0)
        if m.any(): p=P[m].reshape(-1,3); lo,hi=p.min(0),p.max(0); at=(json.load(open(A+'/engines.json')).get(t) or {}); at=next(iter(at.values()))['at'][0]; F['eng'].append({'x':s*at[0],'y':at[1] if t not in FLAT else float(lo[1]+hi[1])/2,'r':float((hi[0]-lo[0])/2 if t not in FLAT else (hi[1]-lo[1])/2),'z0':float(lo[2]),'z1':float(hi[2])})
    return F,P,n,cls,L,U
def build(t): # the same as in geom.py, for every dot of the picture that lies on a painted part
    F,P,n,cls,L,U=frame(t); w,h=W*SS,HT*SS; cen=P.mean(1); idx=np.full((h,w),-1,'i4'); Q=(U*SS-.5).astype('f8'); Aff=np.full((len(P),3,3),np.nan)
    far=np.max([np.linalg.norm(Q[:,i]-Q[:,j],axis=1)/np.maximum(np.linalg.norm(P[:,i]-P[:,j],axis=1),1e-3) for i,j in ((0,1),(1,2),(2,0))],0); lie=far<20*np.median(far[cls>0]) # slivers along sharp edges begin in one island and end in another: they would drag their colour across the picture
    for k in sorted(np.nonzero((cls>0)&lie)[0],key=lambda k:-far[k]): # the ones that lie flat in the picture come last and win
        q=Q[k]; d=(q[1,1]-q[2,1])*(q[0,0]-q[2,0])+(q[2,0]-q[1,0])*(q[0,1]-q[2,1])
        if abs(d)<1e-6: continue
        Aff[k]=np.linalg.solve(np.c_[q,np.ones(3)],P[k].astype('f8')).T; lo=np.floor(q.min(0)).astype(int).clip(0); hi=np.minimum(np.ceil(q.max(0)).astype(int),[w-1,h-1]); X,Y=np.meshgrid(np.arange(lo[0],hi[0]+1),np.arange(lo[1],hi[1]+1))
        u=((q[1,1]-q[2,1])*(X-q[2,0])+(q[2,0]-q[1,0])*(Y-q[2,1]))/d; v=((q[2,1]-q[0,1])*(X-q[2,0])+(q[0,0]-q[2,0])*(Y-q[2,1]))/d; m=(u>=-1e-4)&(v>=-1e-4)&(1-u-v>=-1e-4); idx[Y[m],X[m]]=k
    ys,xs=np.nonzero(idx>=0); k=idx[ys,xs]; pos=np.einsum('nij,nj->ni',Aff[k],np.stack([xs,ys,np.ones(len(xs))],1)).astype('f4'); lo,hi=P.min(1)[k]-.02,P.max(1)[k]+.02; pos=np.clip(pos,lo,hi).astype('f4'); ck=cls[k].copy(); was=cls[k]
    if t in REACH: z0,y0,z1,y1=REACH[t]; ck[(ck==BODY)&(pos[:,2]>z0)&(np.abs(pos[:,0])<.25)&(pos[:,1]>y0+(pos[:,2]-z0)*(y1-y0)/(z1-z0))]=FIN
    if t in TIPS: ck[(ck==WING)&(np.abs(pos[:,0])>TIPS[t])]=TIP
    T=P[(cls==BODY)&~((cen[:,1]>F['belly']+.75*F['D'])&(np.abs(cen[:,0])<.25)&(cen[:,2]>F['L']*.2))]; r=geom.girth(None,None,None,F,pos,T)
    return F,dict(arc=r,ys=ys.astype('i2'),xs=xs.astype('i2'),P=pos,N=n[k].astype('f4'),cls=ck,was=was,rest=U[(cls==0)&lie].astype('f4'))
def outer(a): return a.N[:,0]*a.side-.6*a.N[:,1]>0 # the side of a winglet that goes on from the underside of the wing
def along(a,k): # the places of the dots of a wing, a tailplane or a winglet: 0 front edge to 1 rear edge, 0 root to 1 end
    V,le,te=(np.array(q) for q in a.F['chord'][NAMES[k]]); m=a.cls==k; o=a.P[m,1] if k==TIP else np.abs(a.P[m,0]); l=np.interp(o,V,le); return m,(a.P[m,2]-l)/np.maximum(np.interp(o,V,te)-l,.05),(o-V[0])/(V[-1]-V[0]),float(np.mean(te-le)),float(V[-1]-V[0])
def bare(a,base): # glass, rubber, metal, grilles: what stays as the model has it, and how light the paint of every part is in the white picture
    cls=np.zeros((HT,W),'i1'); cls[a.ys//SS,a.xs//SS]=a.was; lum=base.min(2); sat=base.max(2)-lum; level=np.ones((HT,W),'f4')*255; keep=np.zeros((HT,W),bool)
    for k in np.unique(cls[cls>0]): # by the island, not by the part: where a wing ends in a winglet the light and the dark of the model go on
        m=cls==k; q=lum[m]; level[m]=l=np.percentile(q,90) if k==SPIN else np.percentile(q[q>180],70)
        if k==SPIN: continue
        off=m&((lum<.80*l)|(sat>26)); off|=binary_closing(off,np.ones((9,9)))&m if k==TIP else False; core=binary_opening(off,np.ones((5,5))); wide=binary_propagation(core,mask=binary_dilation(core,iterations=4)&m&((lum<.92*l)|(sat>18))); holes=binary_fill_holes(wide)&~wide; lab,num=label(holes); size=np.bincount(lab.ravel()); wide|=holes&(size[lab]<900); keep|=wide # a light blind in a dark frame is part of the window
    level=level[tuple(distance_transform_edt(cls==0,return_distances=False,return_indices=True))] # the first row of dots outside an island takes its colour too, and hands it on to the empty places: with a light of its own it would be a pale or a dark seam from far away
    shine=np.zeros((HT,W),'f4')
    for k,(at,wide,end) in SHEEN.get(a.t,{}).items():
        V,le,_=(np.array(q) for q in a.F['chord'][NAMES[k]]); m=a.cls==k; x=np.abs(a.P[m,0]); c=(V>.4)&(V<end-.2); le=np.interp(x,V[c],le[c])+(x-x.clip(V[c][0],V[c][-1]))*(le[c][-1]-le[c][-2])/(V[c][-1]-V[c][-2]); on=np.zeros((HT*SS,W*SS),'f4'); on[a.ys[m],a.xs[m]]=((np.interp(x,at,wide)-(a.P[m,2]-le))/.02+.5).clip(0,1)*(x<end); shine=np.maximum(shine,on.reshape(HT,SS,W,SS).sum((1,3))/np.maximum(np.bincount((a.ys[m]//SS).astype(int)*W+a.xs[m]//SS,minlength=HT*W).reshape(HT,W),1))
    return keep,level,shine
def lightness(q): return q.min(2)
def beneath(a,on,dark): # the windows that the panes hide: dark places with the body on both sides. The windscreen reaches up to the edge of the island, where it is open. A light blind in a dark window belongs to it
    cls=np.zeros((HT,W),'i1'); cls[a.ys//SS,a.xs//SS]=a.was; body=cls[tuple(distance_transform_edt(cls==0,return_distances=False,return_indices=True))]==BODY; so=lambda q,ax:np.logical_or.accumulate(q,ax); back=lambda q,ax:np.flip(so(np.flip(q,ax),ax),ax); lies=binary_fill_holes(on)|body&so(on,1)&back(on,1)&(so(on,0)|back(on,0))
    return binary_fill_holes(binary_closing(lies&dark&~on,np.ones((3,3))))&~on
def finish(p,t,spec,nopanes):
    # Each pixel takes from its neighbours too, the less the farther away: between two pixels the graphics card mixes them evenly, and with the plain mean of its own four a line that climbs slowly along the body stood in steps for who looks from 4 metres away.
    a=p.a; soft=lambda q,i:(lambda e:sum(v*np.take(e,range(j,j+q.shape[i],SS),i) for j,v in enumerate((.125,.375,.375,.125))))(np.pad(q,[(1,2) if n==i else (0,0) for n in range(q.ndim)],'edge')); S=lambda q:soft(soft(q,0),1); w,h=W*SS,HT*SS; C=np.zeros((h,w,3),'f4'); K=np.zeros((h,w),'f4'); C[a.ys,a.xs]=p.C*p.A[:,None]; K[a.ys,a.xs]=p.A; on=np.zeros((h,w),'f4'); on[a.ys,a.xs]=1; k,c,on=S(K),S(C),S(on)
    c=c/np.maximum(k,1e-6)[...,None]; k=k/np.maximum(on,1e-6); base=picture(t); keep,level,shine=bare(a,base); f=(base/level[...,None]).clip(0,1.02); g=keep&binary_erosion(keep|(on==0)) # the border of a window takes paint, but not where the island itself ends
    for x0,y0,x1,y1 in WORN.get(t,[]): f[y0:y1,x0:x1]=1-(1-f[y0:y1,x0:x1])*.35; g[y0:y1,x0:x1]=False
    for x0,y0,x1,y1 in GRILLES.get(t,[]): g[y0:y1,x0:x1]=False
    for x0,y0,x1,y1 in SLOTS.get(t,[]): g[y0:y1,x0:x1]=False
    if 'frames' in spec: # the paint runs over the frames, and only a line in this colour stays
        for x0,y0,x1,y1,drawn in FRAMES.get(t,[]):
            at=np.s_[y0:y1,x0:x1]; q=(lightness(base[at])<.92*level[at])&(on[at]>0); lab,_=label(q); r=lab==lab[(y1-y0)//2,:12].max(); r=binary_dilation(r)&(on[at]>0); f[at][r]=1; g[at][r]=False; deep=gaussian_filter(distance_transform_edt(np.pad(binary_fill_holes(r),1))[1:-1,1:-1],1)
            if drawn: line=((1.7-np.abs(deep-3))*r).clip(0,1)[...,None]; c[at]=c[at]*(1-line)+line*[int(spec['frames'].lstrip('#')[i:i+2],16) for i in (0,2,4)]
    if 'panes' in spec: # windows that are painted over, all of them or from here to there
        q=nopanes(a,np.zeros_like(f),on>0) if spec['panes'] is False else np.max([nopanes(a,np.zeros_like(f),on>0,a.x(z[0]),a.x(z[1])) for z in spec['panes']] or [np.zeros_like(f)],0); q=q[...,0]>0; f[q]=np.maximum(f[q],.985); g&=~q
    near=lambda q:gaussian_filter(q.astype('f4'),.7,truncate=2); k=k*(1-near(g)/np.maximum(near(on>0),.05)).clip(0,1)*(1-shine); out=c*f*k[...,None]+base*(1-k[...,None])
    # Colour runs on over all of the empty places round an island, so that nothing shines through where a small picture is seen from far away, or where a sliver along an edge crosses from one island to the next.
    im=Image.new('L',(W,HT)); d=ImageDraw.Draw(im); [d.polygon([tuple(map(float,q-.5)) for q in T],fill=1) for T in a.rest]; full=((np.asarray(im)>0)&(np.arange(HT)[:,None]<=HT-24))|(on>0); dist,(j,i)=distance_transform_edt(~full,return_indices=True); m=(dist>0)&(on[j,i]>0)&(np.arange(HT)[:,None]<=HT-24); m&=~beneath(a,on>0,lightness(base)<150) if t in UNDER else True; out[m]=out[j[m],i[m]]
    for x0,y0,x1,y1 in TWICE.get(t,[]): # what is dark there stays as the white picture has it
        at=np.s_[y0:y1,x0:x1]; q=m[at]&(lightness(base[at])<.85*np.percentile(lightness(base[at]),95)); out[at][q]=base[at][q]
    for name,colour in spec.get('plain',{}).items(): # and the same colour where it is painted under a band
        x0,y0,x1,y1=PLAIN[t][name]; was=base[(y0+y1)//2,(x0+x1)//2]; to=[int(colour.lstrip('#')[i:i+2],16) for i in (0,2,4)]; out[y0:y1,x0:x1]=to
        for x0,y0,x1,y1 in TWICE.get(t,[]): at=np.s_[y0:y1,x0:x1]; q=m[at]&(np.abs(base[at]-was).max(2)<14); out[at][q]=to
    if t in GLASS: q=binary_dilation(binary_opening((dist>0)&(base.max(2)<90),np.ones((5,5))),iterations=2)&(dist>0); out[q]=base[q]
    return Image.fromarray(out.round().clip(0,255).astype('u1'))
if __name__=='__main__':
    import sys
    for t in sys.argv[1:] or PARTS:
        F,P,n,cls,L,U=frame(t); A3=np.linalg.norm(np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]),axis=1)/2; print(t,{k:round(v,2) if isinstance(v,float) else v for k,v in F.items() if k not in('lines','chord')})
        for k in NAMES: print('  %-10s %6.1f m2 '%(NAMES[k],A3[cls==k].sum()),sorted(set(L[cls==k].tolist()))[:40]) if (cls==k).any() else None
        rest=[i for i in np.unique(L[cls==0]) if A3[L==i].sum()>.15 and U[L==i][...,1].min()<HT-22]; print('  no paint  ',[(int(i),round(float(A3[L==i].sum()),2),P[L==i].reshape(-1,3).mean(0).round(1).tolist()) for i in sorted(rest,key=lambda i:-A3[L==i].sum())[:30]])
