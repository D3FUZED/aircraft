# finish.py <type> [...]: last step before the build. Reads the plain arrays of full/<type> (kept once in full/<type>/orig), corrects how the aircraft stands, and gives every door its real way of opening:
# the path from doorspec.json, the hinge arm that carries it, an inner lining, the slide pack, struts at the cargo doors, and the seconds it takes. Nothing is painted again: new surfaces use the plain colours that every livery already holds.
# Page metres: x right, y up, z towards the tail. In plan a door lives in (o, f): o outward from the aircraft's middle, f towards the nose.
import sys,os,json,shutil,math; import numpy as np; import warnings; warnings.filterwarnings('ignore',message='Mean of empty')
H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H); import moves,thinsheets
SPEC=json.load(open(H+'/doorspec.json')); K=33; US=np.linspace(0,1,K); r3=lambda v:[round(float(x),3) for x in v]
ease=lambda x:(lambda t:t*t*(3-2*t))(np.clip(x,0,1)); soft=lambda x:(lambda t:.5*t+.5*t*t*(3-2*t))(np.clip(x,0,1))
FILES=[f'{n}.{k}' for n in('body','move','box') for k in 'PNUTLI']+['layout.json']
TY=dict(P='<f4',N='<f4',U='<f4',T='u1',L='u1',I='<u4'); WI=dict(P=3,N=3,U=2)
def load(d):
    L=json.load(open(d+'/layout.json')); G={}
    for n in('body','move','box'):
        if L['tris'].get(n): G[n]={k:np.fromfile(f'{d}/{n}.{k}',t).reshape((-1,WI[k]) if k in WI else -1).copy() for k,t in TY.items()}
    return L,G
class Mesh: # loose triangles in one plain colour
    def __init__(s): s.P=[];s.N=[];s.C=[]
    def tri(s,a,b,c,col,ref=None):
        a,b,c=map(np.asarray,(a,b,c)); n=np.cross(b-a,c-a); l=np.linalg.norm(n)
        if l<1e-9: return
        n=n/l
        if ref is not None and np.dot(n,ref)<0: b,c=c,b; n=-n
        s.P+=[a,b,c]; s.N+=[n]*3; s.C+=[col]*3
    def quad(s,a,b,c,d,col,ref=None): s.tri(a,b,c,col,ref); s.tri(a,c,d,col,ref)
    def box(s,o,x,y,z,col): # corner o and three edges
        o,x,y,z=(np.asarray(v,float) for v in(o,x,y,z)); m=o+(x+y+z)/2
        for a,b,c in((x,y,z),(y,z,x),(z,x,y)):
            for q in(o,o+c): s.quad(q,q+a,q+a+b,q+b,col,q+(a+b)/2-m)
    def bar(s,pts,ts,y0,y1,side,col): # upright strip along a line in plan: pts (o,f), thickness and height at each point; pivot at (0,0)
        pts=np.asarray(pts,float); ok=np.r_[True,np.linalg.norm(np.diff(pts,axis=0),axis=1)>1e-4]; pts,ts,y0,y1=pts[ok],np.asarray(ts)[ok],np.asarray(y0)[ok],np.asarray(y1)[ok]; n=len(pts); T=np.gradient(pts,axis=0); T/=np.linalg.norm(T,axis=1)[:,None]; Q=np.stack([-T[:,1],T[:,0]],1); W=lambda p,y:np.array([side*p[0],y,-p[1]])
        A=[pts[i]+Q[i]*ts[i]/2 for i in range(n)]; B=[pts[i]-Q[i]*ts[i]/2 for i in range(n)]
        for i in range(n-1):
            up=np.array([0,1.,0]); wq=W(Q[i],0)
            s.quad(W(A[i],y0[i]),W(A[i+1],y0[i+1]),W(A[i+1],y1[i+1]),W(A[i],y1[i]),col,wq); s.quad(W(B[i],y0[i]),W(B[i+1],y0[i+1]),W(B[i+1],y1[i+1]),W(B[i],y1[i]),col,-wq)
            s.quad(W(A[i],y1[i]),W(A[i+1],y1[i+1]),W(B[i+1],y1[i+1]),W(B[i],y1[i]),col,up); s.quad(W(A[i],y0[i]),W(A[i+1],y0[i+1]),W(B[i+1],y0[i+1]),W(B[i],y0[i]),col,-up)
        for i,g in((0,-1),(n-1,1)): s.quad(W(A[i],y0[i]),W(B[i],y0[i]),W(B[i],y1[i]),W(A[i],y1[i]),col,g*W(T[i],0))
    def rod(s,a,b,r,col,n=6):
        a,b=np.asarray(a,float),np.asarray(b,float); d=(b-a)/np.linalg.norm(b-a); e=np.cross(d,[0,0,1.] if abs(d[2])<.9 else [0,1.,0]); e/=np.linalg.norm(e); g=np.cross(d,e); R=[r*(math.cos(t)*e+math.sin(t)*g) for t in np.linspace(0,2*math.pi,n+1)]
        for i in range(n): s.quad(a+R[i],a+R[i+1],b+R[i+1],b+R[i],col,R[i]+R[i+1])
class Job:
    def __init__(s,t):
        s.t=t; d=f'{H}/full/{t}'; o=d+'/orig'; fresh=not json.load(open(d+'/layout.json')).get('finished')
        if fresh: os.makedirs(o,exist_ok=True); [shutil.copy2(f'{d}/{f}',f'{o}/{f}') for f in FILES if os.path.exists(f'{d}/{f}')]
        s.d=d; s.L,s.G=load(o); q=SPEC['types'][t]; b=SPEC['types'].get(q.get('like'),{}); s.sp={k:({**b.get(k,{}),**q.get(k,{})} if k in('all','doors') else q.get(k,b.get(k))) for k in{**b,**q}}; s.nose=float(s.G['body']['P'][:,2].min()); s.new=[]
    def col(s,rgb): return int(np.argmin([sum((a-b)**2 for a,b in zip(c,rgb)) for c in s.L['swatches']]))
    def uv(s,k): W,Hh=s.L['W'],s.L['H']; return ((k*16+8)%W/W,8/Hh)
    def add(s,n,m,T):
        g=s.G[n]; b=len(g['P']); k=len(m.P)
        if not k: return
        g['P']=np.concatenate([g['P'],np.array(m.P,'<f4')]); g['N']=np.concatenate([g['N'],np.array(m.N,'<f4')]); g['U']=np.concatenate([g['U'],np.array([s.uv(c) for c in m.C],'<f4')]); g['T']=np.concatenate([g['T'],np.full(k,T,'u1')]); g['L']=np.concatenate([g['L'],np.ones(k,'u1')]); g['I']=np.concatenate([g['I'],np.arange(b,b+k,dtype='<u4')])
    # ---- the skin: distance from the middle at height y and place z, on one side
    def skin(s,side,Y,Z,lim):
        if not hasattr(s,'_sk'): s._sk={}
        if side not in s._sk:
            B=s.G['body']; T=B['P'][B['I'].reshape(-1,3)].astype(float); s._sk[side]=T[(T[:,:,0]*side).min(1)>.05]
        return s.across(s._sk[side],side,Y,Z,lim)
    def panel(s,X,Y,Z): # the same on the door itself, closed
        P=s.G['move']['P'].astype(float); T=P[X['F']]; r=s.across(T,X['side'],Y,Z,99); b=[float(np.median((X['P'][:,0]*X['side'])[np.argsort(abs(X['P'][:,1]-y)+.3*abs(X['P'][:,2]-z))[:6]])) for y,z in zip(Y,Z)]; return np.where(np.isnan(r),b,r)
    def across(s,T,side,Y,Z,lim):
        Y=np.asarray(Y,float); Z=np.asarray(Z,float); out=np.full(len(Y),np.nan)
        T=T[(T[:,:,1].max(1)>=Y.min())&(T[:,:,1].min(1)<=Y.max())&(T[:,:,2].max(1)>=Z.min())&(T[:,:,2].min(1)<=Z.max())&((T[:,:,0]*side).max(1)<lim)]
        a,b,c=T[:,0],T[:,1],T[:,2]; den=(b[:,1]-c[:,1])*(a[:,2]-c[:,2])+(c[:,2]-b[:,2])*(a[:,1]-c[:,1]); ok=abs(den)>1e-9; a,b,c,den=a[ok],b[ok],c[ok],den[ok]
        for i in range(len(Y)):
            u=((b[:,1]-c[:,1])*(Z[i]-c[:,2])+(c[:,2]-b[:,2])*(Y[i]-c[:,1]))/den; v=((c[:,1]-a[:,1])*(Z[i]-c[:,2])+(a[:,2]-c[:,2])*(Y[i]-c[:,1]))/den; w=1-u-v; m=(u>=-1e-4)&(v>=-1e-4)&(w>=-1e-4)
            if m.any(): out[i]=(side*(u*a[:,0]+v*b[:,0]+w*c[:,0]))[m].max()
        return out
    def keep(s,q): # a part of the body that is not simplified close up: all triangles in a box [x from, to (both sides), y from, to, z from, to (from the nose)]. Mark 2 = kept; the points on its edge are held in place
        g=s.G['body']; P=g['P']; I=g['I'].reshape(-1,3); X=np.stack([np.abs(P[:,0]),P[:,1],P[:,2]-P[:,2].min()],1); b=np.array(q).reshape(3,2); k=((X>=b[:,0])&(X<=b[:,1])).all(1)[I].all(1)
        w=np.unique(np.round(P,4),axis=0,return_inverse=True)[1].ravel(); edge=np.intersect1d(w[I[k]],w[I[~k]]); g['L'][np.isin(w,edge)]=1; v,j=np.unique(I[k],return_inverse=True); n=len(P); I=I.copy(); I[k]=n+j.reshape(-1,3); g['I']=I.reshape(g['I'].shape).astype('<u4')
        for c in 'PNULT': g[c]=np.concatenate([g[c],g[c][v] if c!='T' else np.full(len(v),2,'u1')])
        return int(k.sum())
    # ---- how the aircraft stands
    def stance(s):
        q=s.sp.get('stance')
        if not q: return
        piv=np.array([0,0,s.nose+q['z']]); R=moves.rot([1,0,0],q['pitch']); sh=np.array([0,q.get('up',0),0]); z=((s.G['body']['P'].astype(float)-piv)@R.T+piv)[:,2]; sh[2]=-(z.min()+z.max())/2; f=lambda P:(P-piv)@R.T+piv+sh
        for g in s.G.values(): g['P'][:]=f(g['P'].astype(float)); g['N'][:]=g['N']@R.T
        for p in s.L['moves']:
            for e in p['steps']: e['c']=r3(f(np.array(e['c'],float))) if e['k']=='r' else e['c']; e['a']=[round(float(x),5) for x in R@np.array(e['a'],float)]
        nm=[p['name'] for p in s.L['moves']]; g=s.G['move']; zm=lambda k:float(g['P'][g['T']==k][:,2].mean()) if (g['T']==k).any() else 0; hm=float(s.G['body']['P'][:,2].min())+q['z']-3; at=lambda n:[k for k,x in enumerate(nm) if x==n.lstrip('^') and s.L['moves'][k]['ch']=='G' and (n[0]!='^' or zm(k)<hm)]
        for leg in q.get('legs',[]): # the wheels go back to the ground: the sliding part of the leg moves in or out, a one-piece strut is made shorter or longer
            low=min(float((g['P'][g['T']==k].astype(float)@M[:3,:3].T+M[:3,3])[:,1].min()) for n in leg.get('low',leg['wheels']) for k in at(n) for M in [moves.mat(s.L['moves'][k]['steps'],0)]); by=-low; print(s.t,'leg',leg.get('low',leg['wheels'])[0],'moved by %.3f'%by)
            for n in leg['wheels']+leg.get('with',[]):
                for k in at(n):
                    g['P'][g['T']==k]+=np.array([0,by,0],'f4')
                    for e in s.L['moves'][k]['steps'][1:]:
                        if e['k']=='r': e['c']=r3(np.array(e['c'],float)+[0,by,0]) # joints on the leg go along; the first one is on the aircraft
            for n in leg.get('squash',[]):
                for k in at(n): m=g['T']==k; y=g['P'][m][:,1]; a,b=y.min()+leg.get('keep',0),y.max(); g['P'][m,1]=y+by*np.clip((b-y)/(b-a),0,1)
        for d in s.L['doors']:
            i=[p['name'] for p in s.L['moves']].index(d['name']); P=s.G['move']['P'][s.G['move']['T']==i]; d['lo'],d['hi']=r3(P.min(0)),r3(P.max(0))
    # ---- doors
    def door(s,i):
        d=s.L['doors'][i]; p=next(p for p in s.L['moves'] if p['name']==d['name']); T=s.L['moves'].index(p); M=s.G['move']; sel=M['T']==T; side=d['side']; sp=dict(SPEC['default'].get(d['kind'],{})); sp.update(s.sp.get('all',{}).get(d['kind'],{})); sp.update(s.sp.get('doors',{}).get(d['name'],{})); d['way']=sp.get('way'); 
        P=M['P'][sel].astype(float); lo,hi=P.min(0),P.max(0); X=s.X=dict(d=d,p=p,T=T,side=side,sp=sp,lo=lo,hi=hi,w=hi[2]-lo[2],h=hi[1]-lo[1],c=(lo+hi)/2,P=P,lim=np.abs(P[:,0]).max()*1.12)
        B=s.G['body']; near=np.nonzero(((B['P']>lo-.05)&(B['P']<hi+.05)).all(1))[0]
        if len(near): B['L'][near[(np.linalg.norm(P[:,None]-B['P'][near][None],axis=2).min(0)<.006)]]=1
        F=M['I'].reshape(-1,3); F=F[(M['T'][F]==T).all(1)]; X['F']=F; inner=(M['N'][sel][:,0]*side<-.5).mean()
        m=Mesh(); lin=s.col(sp.get('lining',[196,190,180])); rim=s.col([150,146,140])
        if inner<.12: s.line(m,F,side,sp.get('thick',.1),lin,rim,sp.get('kind_axis','x'))
        y=lo[1]+.52*X['h']; X['ya']=y; near=P[abs(P[:,1]-y)<.35*X['h']]; X['zc']=(lo[2]+hi[2])/2
        X['xo']=X['side']*np.interp(y,*(lambda a:(a[:,1],a[:,0]))(near[np.argsort(near[:,1])])) if len(near) else abs(X['c'][0]); X['xi']=X['xo']-max(.1,sp.get('thick',.1))
        if sp.get('pack') and not sp.get('has_pack'): s.pack(m,X)
        s.add('move',m,T); X['all']=s.G['move']['P'][s.G['move']['T']==T].astype(float)
        getattr(s,'way_'+sp['way'])(X); p['secs']=sp['secs']
        if sp.get('ch'): p['ch']=sp['ch']
        if sp.get('steps'): s.airsteps(X)
        return X
    def line(s,m,F,side,t,lin,rim,axis): # inside of a door that is only an outer skin: the same shape set in, and the edge all round
        M=s.G['move']; P=M['P'].astype(float); N=M['N'].astype(float); key=lambda v:tuple(np.round(P[v],3)); E={}
        off=lambda v:P[v]-np.array([side*t,0,0]) if axis=='x' else P[v]-N[v]*t
        for f in F:
            a,b,c=(off(v) for v in f); m.tri(a,c,b,lin); 
            for j in range(3): e=(key(f[j]),key(f[(j+1)%3])); E[e]=(f[j],f[(j+1)%3]); 
        cen=P[np.unique(F)].mean(0)
        for (a,b),(i,j) in E.items():
            if (b,a) in E or a==b: continue
            r=(P[i]+P[j])/2-cen; r[0]=0; m.quad(P[i],P[j],off(j),off(i),rim,r)
    def pack(s,m,X): # the slide pack on the lower part of the inside
        side=X['side']; w=X['w']*.68; h=min(.5,X['h']*.24); y0=X['lo'][1]+.1; z0=X['zc']-w/2; dp=X['sp'].get('packdeep',.14)
        x4=s.panel(X,[y0,y0,y0+h,y0+h],[z0,z0+w,z0,z0+w])-X['sp'].get('thick',.1)-.01; c1=s.col([196,190,180]); D=np.array([-side*dp,0,0]); a,aw,b,bw=(np.array([side*x,y,z]) for x,(y,z) in zip(x4,((y0,z0),(y0,z0+w),(y0+h,z0),(y0+h,z0+w)))); C=(a+bw+D)/2
        for q4 in((a+D,aw+D,bw+D,b+D),(a,aw,aw+D,a+D),(b,bw,bw+D,b+D),(a,a+D,b+D,b),(aw,aw+D,bw+D,bw)): m.quad(*q4,c1,sum(q4)/4-C)
    def path(s,X,o,f,up,yaw,att): # steps of the panel: carried by its fixing point `att` (o,f), turned about it
        side=X['side']; p=X['p']; v=lambda a,e=4:moves.thin([[u,x] for u,x in zip(US,a)],2e-3 if e==4 else .15); S=[]
        for a,x in(([side,0,0],o),([0,0,-1],f),([0,1,0],up)):
            if np.abs(x).max()>1e-3: S.append(dict(k='t',c=[0,0,0],a=a,v=v(x)))
        if np.abs(yaw).max()>.05: S.append(dict(k='r',c=r3([side*att[0],0,-att[1]]),a=[0,1,0],v=v(side*yaw,1)))
        p['steps']=S; p['lin']=1
    def arm(s,X,piv,r,al,mesh,name='arm',ch=None): # a carrying arm: mesh drawn round the pivot (0,0) as it is when closed; al = angle over the opening, degrees
        side=X['side']; q=dict(name=X['d']['name']+' '+name,ch=X['p']['ch'],door=X['d']['name'],arm=1,lin=1,steps=[dict(k='r',c=r3([side*piv[0],0,-piv[1]]),a=[0,1,0],v=moves.thin([[u,float(side*(x-al[0]))] for u,x in zip(US,al)],.15))])
        for i in range(len(mesh.P)): mesh.P[i]=mesh.P[i]+np.array([side*piv[0],0,-piv[1]])
        s.L['moves'].append(q); s.add('move',mesh,len(s.L['moves'])-1)
    def clear(s,X,u,skip=0): # smallest distance between the open door and the skin beside it (negative = inside)
        M=moves.mat(X['p']['steps'],u); Q=X['all']@M[:3,:3].T+M[:3,3]; Q=Q[Q[:,0]*X['side']>.05]; k=s.skin(X['side'],Q[:,1],Q[:,2],X['lim']); d=X['side']*Q[:,0]-k; d=d[~np.isnan(d)]; return float(d.min()) if len(d) else 9.
    def airsteps(s,X): # folding steps of its own below a door, as on the RJ85: once the door is out of the way they swing out of the doorway, and their lower half slides down to the ground
        q=X['sp']['steps']; side=X['side']; part=q.get('part',.45); zc=X['zc']; sill=X['lo'][1]; a=math.radians(q.get('slope',47)); L_=s.L['moves']
        for p in L_: # the door itself is done after this part of the time
            if (p.get('door') or p['name'])==X['d']['name'] and p['ch']!='G':
                for e in p['steps']: e['v']=[[round(u*part,4),v] for u,v in e['v']]+[[1,e['v'][-1][1]]]
        o0=float(s.skin(side,[sill-.06],[zc],X['lim'])[0])-q.get('deep',.10); y0=sill-q.get('under',.05); d=np.array([math.cos(a),-math.sin(a)]); n=np.array([math.sin(a),math.cos(a)]); W=lambda o,y,z:np.array([side*o,y,zc+z]); at=lambda t,h,z:W(*(np.array([o0,y0])+d*t+n*h),z)
        n_=q.get('n',7); gap=q.get('ground',.07); rise=sill/(n_+1); full=(y0-gap)/math.sin(a); half=full*.5+.09; k,kt,kr=s.col([196,199,203]),s.col([112,116,112]),s.col([228,230,232]); w=q.get('w',.70)/2; meet=full-half
        up=Mesh(); lo=Mesh()
        for m,t0,t1,ww in((up,0,half,w),(lo,meet,full,w-.035)):
            for z in(-ww,ww): m.box(at(t0,-.16,z-.014),at(t1,-.16,z)-at(t0,-.16,z),at(t0,.03,z)-at(t0,-.16,z),W(0,0,.028)-W(0,0,0),k) # the two cheeks
            for i in range(1,n_+1): # treads lie level when it is out
                y=sill-rise*i; t=(y0-y+.0)/math.sin(a)
                if (t<=half-.04) if m is up else (t>half-.04): c=at(t,0,0); m.box(c+np.array([-side*.125,-.03,-ww+.014]),[side*.25,0,0],[0,.035,0],[0,0,2*ww-.028],kt)
            for z in(-ww,ww): # hand rails on posts
                g=lambda t,h:at(t,h,z); r0,r1=t0+(.12 if m is up else .10),t1-.10; hh=q.get('rail',.62)
                for t in(r0,(r0+r1)/2,r1): m.rod(g(t,.0),g(t,hh),.014,kr,5)
                m.rod(g(r0,hh),g(r1,hh),.018,kr,6); m.rod(g(r0,hh*.5),g(r1,hh*.5),.011,kr,5)
        turn=dict(k='r',c=r3(W(o0,y0,0)),a=[0,0,1],v=[[0,round((90+math.degrees(a))*side,2)],*[[round(part-.03+(.86-part+.03)*u,4),round((90+math.degrees(a))*side*(1-(3*u*u-2*u**3)),2)] for u in np.linspace(0,1,9)],[1,0]])
        slide=dict(k='t',c=[0,0,0],a=[round(float(x),4) for x in W(*d,0)-W(0,0,0)],v=[[0,round(-meet,3)],[.72,round(-meet,3)],*[[round(.72+.28*u,4),round(-meet*(1-(3*u*u-2*u**3)),3)] for u in np.linspace(.125,1,8)]])
        slide['a']=[round(float(side*d[0]),4),round(float(d[1]),4),0]
        back=dict(k='t',c=[0,0,0],a=[side,0,0],v=[[0,-q.get('back',.24)],[round(part-.03,4),-q.get('back',.24)],[.66,0],[1,0]]) # folded away they stand a little further in, clear of the shut door
        for nm,m,S in((' steps',up,[back,turn]),(' steps low',lo,[back,turn,slide])): L_.append(dict(name=X['d']['name']+nm,ch=X['p']['ch'],door=X['d']['name'],arm=2,lin=1,steps=S)); s.add('move',m,len(L_)-1)
        print(s.t,'steps at',X['d']['name'],'out to %.2f m from the middle, %.2f m from the sill, %d treads of %.3f m, %d triangles'%((o0+d[0]*full),(o0+d[0]*full)-o0,n_,rise,(len(up.P)+len(lo.P))//3))
    def way_carry(s,X): # stays flat, carried round by an arm on the front edge of the doorway: a little up and in, out, forward, and to rest ahead of the doorway
        sp,side=X['sp'],X['side']; hh=sp.get('armh',.26); span=[X['ya']-hh/2,X['ya'],X['ya']+hh/2,X['ya']+hh*.95]; qn=X['P'][np.argsort(X['P'][:,1])]; qn=qn[abs(qn[:,2]-X['zc'])<X['w']*.8]; X['xm']=float(s.panel(X,span*2,[X['zc']]*4+[X['zc']-.08]*4).min()); X['xi']=X['xm']-max(.1,sp.get('thick',.1))-.02; F=max(sp.get('fwd',0),X['w']+sp.get('beyond',.03)); D=sp.get('turn',160); lift=sp.get('lift',.05); pull=sp.get('pull',.02); g=sp['gap']; a0=(X['xi'],-X['zc']); fr=sp.get('unlatch',.16)
        ze=X['zc']-F; ys=np.linspace(X['lo'][1]+.1,X['hi'][1]-.25,5); W2=X['w']/2
        tap=lambda z:np.nanmean((s.skin(side,ys,np.full(5,z+W2),X['lim'])-s.skin(side,ys,np.full(5,z-W2),X['lim'])))
        ta,tb=[math.degrees(math.atan2(v,X['w'])) for v in(np.nanmean(s.edge(X,W2,ys)-s.edge(X,-W2,ys)),tap(ze))]; yw=-sp.get('follow',0)*(tb-ta) if sp.get('follow') and not math.isnan(tb) else 0 # the front of the door turns in towards the nose (negative)
        s_=ease((US-fr)/(1-fr)); e=soft((US-fr*.75)/(1-fr*.75)); e=np.clip(.35*e+.65*ease((US-fr*.75)/(1-fr*.75)),0,1); un=ease(US/fr)
        def make(Oe):
            c=math.hypot(Oe,F); be=math.degrees(math.atan2(F,Oe)); r=c/(2*math.sin(math.radians(D/2))); A0=be-90-D/2; al=A0+D*e; R=np.radians(al); R0=math.radians(A0); piv=(a0[0]-r*math.cos(R0),a0[1]-r*math.sin(R0)); o=r*(np.cos(R)-math.cos(R0)); f=r*(np.sin(R)-math.sin(R0)); 
            s.path(X,o-pull*un*(1-ease((US-fr)/.12)),f,lift*un*(1-sp.get('settle',0)*ease((US-.85)/.15)),yw*ease((US-.3)/.7),(X['xo'],-X['zc'])); return r,al,piv
        a,b=-.8,1.4 # the end position with the wanted gap
        for _ in range(22):
            m=(a+b)/2; make(m); 
            if s.clear(X,1)<g: a=m
            else: b=m
        while True:
            if sp.get('out') is not None:
                b=sp['out']; make(b)
                while s.clear(X,1)<sp.get('least',.06) and b<1.6: b+=.02; make(b)
            r,al,piv=make(b)
            ks=s.skin(side,span,[min(-piv[1],X['lo'][2]-.04)]*4,X['lim']); X['deep']=float(np.nan_to_num(ks,nan=X['xo']).min())-piv[0]
            if X['deep']>=sp.get('inside',.09) or D<96: break
            if a0[0]>X['xi']-sp.get('bracket',.22): a0=(a0[0]-.01,a0[1])
            else: D-=2
        X['Oe']=b; X['turn']=D; X['peak']=max(b_ for b_ in (r*(np.cos(np.radians(al))-math.cos(math.radians(al[0]))))); X['r']=r; X['piv']=piv
        # the arm in the open position: from the pivot round the edge of the doorway, then forward to the middle of the door
        ed=-X['lo'][2]; ks=float(np.nan_to_num(s.skin(side,[X['ya']],[X['lo'][2]-.05],X['lim'])[0],nan=X['xo'])); E=(ks-piv[0],ed-piv[1]); end=np.array([math.cos(math.radians(al[-1])),math.sin(math.radians(al[-1]))])*r; back=min(E[1]-.07,-.05)
        C=[(0,0),(E[0]*.35,back*.8),(E[0]*.8,back*1.15),(E[0]+.06,back*.7),(E[0]+.11,back*.1+.02),(end*.55+np.array([E[0]+.11,0])*.45),tuple(end)]; C=s.smooth(C,2); C.append(np.array([X['xm']-X['sp'].get('thick',.1)-.005-a0[0]+end[0],end[1]])); n=len(C); q=np.linspace(0,1,n); A=math.radians(al[0]-al[-1]); Rr=np.array([[math.cos(A),-math.sin(A)],[math.sin(A),math.cos(A)]]); C=[Rr@np.array(c) for c in C]
        m=Mesh(); y=X['ya']; k=s.col(sp.get('armcol',[196,199,203])); m.bar(C,[.07]*n,y-hh/2*(1-.45*q),y+hh/2*(1-.45*q),side,k)
        if sp.get('guide',1): g_=[c+np.array([0,0]) for c in C]; m.bar(g_,[.025]*n,np.full(n,y+hh*.9),np.full(n,y+hh*.9+.03),side,k)
        s.arm(X,piv,r,al,m)
    def edge(s,X,dz,ys): # the outside of the door itself near its front or rear edge
        q=X['P']; z=X['zc']+dz*.9; return np.array([np.median(np.sort((q[:,0]*X['side'])[np.argsort(abs(q[:,1]-y)*1+abs(q[:,2]-z)*1)[:6]])[-3:]) for y in ys])
    def smooth(s,C,n):
        C=[np.array(c,float) for c in C]
        for _ in range(n): C=[C[0]]+[x for i in range(len(C)-1) for x in((.75*C[i]+.25*C[i+1],.25*C[i]+.75*C[i+1]))][0:]+[C[-1]]; C=C[:1]+C[2:-2]+C[-1:] if len(C)>4 else C
        k=max(1,len(C)//9); return C[::k]+([C[-1]] if (len(C)-1)%k else [])
    def frame(s,X): # the plane of the doorway itself: outward, towards the nose, up along the leaning side
        P=X['P']; lo,hi,w,h=X['lo'],X['hi'],X['w'],X['h']; me=lambda m:P[m].mean(0); mid=abs(P[:,1]-(lo[1]+hi[1])/2)<h*.36
        up=me(P[:,1]>hi[1]-h*.12)-me(P[:,1]<lo[1]+h*.12); up[2]=0; up/=np.linalg.norm(up); fw=me(mid&(P[:,2]<lo[2]+w*.12))-me(mid&(P[:,2]>hi[2]-w*.12)); fw-=up*fw.dot(up); fw/=np.linalg.norm(fw); o=np.cross(up,fw); o*=np.sign(o[0]*X['side']); return o,fw,up
    def way_cock(s,X): # 737 and 757: a little in, front edge further in, rear edge out through the doorway first, then right round on two bent arms; the lining ends up outside
        sp,side=X['sp'],X['side']; o,fw,up=s.frame(X); k=X['w']/sp.get('panel',.92); c=np.array([side*X['xo'],X['ya'],X['zc']]); Q=np.array(sp['table'],float); piv=np.array(sp['pivot'])*k; at=np.array(sp['fix'])*k
        spin=lambda a,t:np.array([a[0]*math.cos(t)-a[1]*math.sin(t),a[1]*math.cos(t)+a[0]*math.sin(t)]); al=[]; 
        for q in Q: v=np.array(q[1:3])*k+spin(at,math.radians(q[3]))-piv; al.append(math.degrees(math.atan2(v[1],v[0])))
        al=pchip(Q[:,0],np.degrees(np.unwrap(np.radians(al))),US); tu=pchip(Q[:,0],Q[:,3],US); r_=float(np.linalg.norm(at-piv)); sg=np.sign(np.dot(np.cross(o,fw),up)); C=[]
        for a,t in zip(al,tu): C.append(piv+r_*np.array([math.cos(math.radians(a)),math.sin(math.radians(a))])-spin(at,math.radians(t)))
        C=np.array(C)-C[0]; v=lambda a,e:moves.thin([[u,float(x)] for u,x in zip(US,a)],e); ax=[round(float(x),4) for x in up]; T=lambda d,x:dict(k='t',c=[0,0,0],a=[round(float(y),4) for y in d],v=v(x,2e-3))
        X['p']['steps']=[T(o,C[:,0]),T(fw,C[:,1]),T(up,sp.get('rise',.02)*ease(US)),dict(k='r',c=r3(c),a=ax,v=v(sg*tu,.15))]; X['p']['lin']=1; X.update(r=r_,peak=C[:,0].max(),turn=180,deep=-piv[0],piv=piv+[0,-X['lo'][2]-X['w']/2])
        # arms, drawn open: out of the doorway, round its edge and the near edge of the door, onto the lining
        e=np.array([math.cos(math.radians(al[-1])),math.sin(math.radians(al[-1]))])*r_; ed=X['w']/2-piv[1]; near=C[-1][1]-X['w']/2-piv[1]; b=min(ed,near)-.055; top=e[0]+.05; sk=-piv[0]
        L=s.smooth([(0,0),(.0,b*.75),(sk*.6,b),(sk+.1,b),(top*.8,b),(top+.02,b*.7),(top+.03,(b+e[1])/2),tuple(e+[.02,0])],2); da=math.radians(al[0]-al[-1]); L=[spin(q,da) for q in L]; col=s.col(sp.get('armcol',[196,199,203])); m=Mesh()
        for hgt in sp.get('arms',[.3,.72]): y0=X['lo'][1]+hgt*X['h']; d=.055; m.bar(L,[.045]*len(L),[y0-d]*len(L),[y0+d]*len(L),1,col)
        # bar() works in (o,f) with y up: carry the points over into the frame of the doorway
        org=c+o*piv[0]+fw*piv[1]; m.P=[org+o*p[0]-fw*p[2]+up*(p[1]-X['ya'])/up[1] for p in m.P]; m.N=[o*n[0]-fw*n[2]+up*n[1] for n in m.N]
        if side*0+np.dot(np.cross(o,up),-fw)<0: # keep the triangles facing outwards
            for i in range(0,len(m.P),3): m.P[i+1],m.P[i+2]=m.P[i+2],m.P[i+1]
        q=dict(name=X['d']['name']+' arms',ch=X['p']['ch'],door=X['d']['name'],arm=1,lin=1,steps=[dict(k='r',c=r3(org),a=ax,v=v(sg*(al-al[0]),.15))]); s.L['moves'].append(q); s.add('move',m,len(s.L['moves'])-1)
    def way_ceiling(s,X): # 767: in and a little up, then up along the inside of the wall into the ceiling
        sp,side=X['sp'],X['side']; P=X['P']; q=P[:,:2]; A=np.c_[2*q,np.ones(len(q))]; q2=(q**2).sum(1); A[:,0]=0; y=np.linalg.lstsq(np.c_[2*q[:,1],np.ones(len(q))],q2,rcond=None)[0]; cy=float(y[0]) # the wall as a circle round the middle of the cabin
        fr=sp.get('unlatch',.2); t=ease((US-fr*.6)/(1-fr*.6)); t=.35*soft((US-fr*.6)/(1-fr*.6))+.65*t; un=ease(US/fr); v=lambda a,e:moves.thin([[u,float(x)] for u,x in zip(US,a)],e)
        X['p']['steps']=[dict(k='r',c=r3([0,cy,X['zc']]),a=[0,0,1],v=v(side*(sp['tip']*t),.15)),dict(k='t',c=[0,0,0],a=[-side,0,0],v=v(sp.get('in',.12)*un,2e-3)),dict(k='t',c=[0,0,0],a=[0,1,0],v=v(sp.get('lift',.08)*un*(1-t),2e-3))]; X['p']['lin']=1
    def way_keep(s,X): pass
    def way_table(s,X): # panel poses from a table: [u, out, forward, up, turn] of the point `at` on the door; arm from `piv`
        sp=X['sp']; side=X['side']; Q=np.array(sp['table'],float); from_=lambda j:pchip(Q[:,0],Q[:,j],US); att=(X['xi'] if sp.get('at','in')=='in' else X['xo'],-X['zc']+sp.get('atf',0)); s.path(X,from_(1),from_(2),from_(3),from_(4),att)
    def way_hinge(s,X): # a cargo door on a hinge along its top edge (or `edge`: bottom), outward or inward
        sp,side=X['sp'],X['side']; P=X['P']; top=P[P[:,1]>X['hi'][1]-.04] if sp.get('edge','top')=='top' else P[P[:,1]<X['lo'][1]+.04]; c=[side*np.median(top[:,0]*side)-side*sp.get('in',0),float(np.median(top[:,1]))+sp.get('up',0),0]; a=sp['angle']*(1 if sp.get('edge','top')=='top' else -1); e=soft(US)*.3+ease(US)*.7
        fr=sp.get('unlatch',0); un=ease(US/fr) if fr else 0*US; e=e if not fr else np.where(US<fr,0,.3*soft((US-fr)/(1-fr))+.7*ease((US-fr)/(1-fr))); S=[]
        zz=P[:,2]; T=X['P'][P[:,1]>X['hi'][1]-.1]; n=T[np.argsort(T[:,2])]; ax=n[-1]-n[0]; ax=ax/np.linalg.norm(ax) if len(n)>1 and ax[2]>.3 else np.array([0,0,1.]); ax=ax if sp.get('tilt',1) else np.array([0,0,1.])
        if sp.get('push'): S.append(dict(k='t',c=[0,0,0],a=[-side,0,0],v=moves.thin([[u,float(sp['push']*x)] for u,x in zip(US,un)],2e-3)))
        S.append(dict(k='r',c=r3([c[0],c[1],X['c'][2]]),a=[round(float(x),4) for x in ax],v=moves.thin([[u,float(a*side*x)] for u,x in zip(US,e)],.15))); X['p']['steps']=S; X['p']['lin']=1
        if sp.get('struts'): s.struts(X)
    def struts(s,X): # two rams, from the sides of the doorway to the inside of the door
        sp,side=X['sp'],X['side']; lo,hi=X['lo'],X['hi']; k1,k2=s.col([196,199,203]),s.col([112,116,112]); f=sp['struts']; St=X['p']['steps']
        for j,z in enumerate((lo[2]+.12,hi[2]-.12)[:1 if f.get("one") else 2]):
            y0=lo[1]+f['frame']*X['h']; y1=lo[1]+f['door']*X['h']; q=X['P']; at=lambda y:float(s.panel(X,[y],[z])[0]); A=np.array([side*(at(y0)-f.get('deep',.35)),y0,z]); B=np.array([side*(at(y1)-.15),y1,z]); Q=[(lambda M:M[:3,:3]@B+M[:3,3])(moves.mat(St,u)) for u in US]
            ang=lambda v:math.degrees(math.atan2(v[1],v[0])); an=np.unwrap(np.radians([ang(q_-A) for q_ in Q])); an=np.degrees(an); L=[np.linalg.norm(q_-A) for q_ in Q]; l0=min(L); d0=(B-A)/np.linalg.norm(B-A)
            for nm,a,b,rad,c in(('ram%d'%(j+1),A,A+d0*l0*.86,.045,k2),('rod%d'%(j+1),B,B-d0*l0*.9,.028,k1)):
                m=Mesh(); m.rod(a,b,rad,c); S=[dict(k='r',c=r3(A),a=[0,0,1],v=moves.thin([[u,float(x-an[0])] for u,x in zip(US,an)],.2))]
                if nm[0:3]=='rod': S.append(dict(k='t',c=[0,0,0],a=[round(float(x),4) for x in d0],v=moves.thin([[u,float(l-L[0])] for u,l in zip(US,L)],2e-3)))
                s.L['moves'].append(dict(name=X['d']['name']+' '+nm,ch=X['p']['ch'],door=X['d']['name'],arm=1,lin=1,steps=S)); s.add('move',m,len(s.L['moves'])-1)
    def run(s):
        s.stance(); R=[s.door(i) for i in range(len(s.L['doors']))]; s.L['finished']=1
        for q in s.sp.get('keep') or []: print(s.t,'kept close up as it is',s.keep(q))
        for q in s.sp.get('thin') or []: print(s.t,'thin sheets',thinsheets.part(s.G['body'],s.L['H'],**q))
        for n,g in s.G.items(): s.L['tris'][n]=len(g['I'])//3; [g[k].astype(t).tofile(f'{s.d}/{n}.{k}') for k,t in TY.items()]
        json.dump(s.L,open(s.d+'/layout.json','w')); 
        for X in R:
            w=[(round(float(u),2),s.clear(X,u)) for u in US[::2]]; print(s.t,X['d']['name'],X['sp']['way'],'%.1fs'%X['p']['secs'],'end gap %.2f'%w[-1][1],'nearest while moving %.2f at %.2f'%min((c,u) for u,c in w[4:]), 'turn %d arm %.2f peak %.2f pivot %.2f in, %.2f ahead of the edge'%(X['turn'],X['r'],X['peak'],X['deep'],X['piv'][1]+X['lo'][2]) if 'r' in X else '')
def pchip(x,y,q): # smooth curve through the table without overshoot
    x,y=np.asarray(x,float),np.asarray(y,float); h=np.diff(x); d=np.diff(y)/h; m=np.zeros(len(x))
    for i in range(1,len(x)-1): m[i]=0 if d[i-1]*d[i]<=0 else (h[i-1]+h[i])*3/((2*h[i]+h[i-1])/d[i-1]+(h[i]+2*h[i-1])/d[i])
    k=np.clip(np.searchsorted(x,q,'right')-1,0,len(x)-2); t=(q-x[k])/h[k]; return (2*t**3-3*t**2+1)*y[k]+(t**3-2*t**2+t)*h[k]*m[k]+(-2*t**3+3*t**2)*y[k+1]+(t**3-t**2)*h[k]*m[k+1]
if __name__=='__main__':
    for t in sys.argv[1:]: Job(t).run()
