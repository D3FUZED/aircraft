# Singapore Airlines paint for xml/a359.ac, taken from FlightGear's background A350 (fgdata AI/Aircraft/A350/Textures/Singapore, GPL-2.0) by position on the body.
import sys,json,struct,math; W0='/work/w4/'; sys.path[:0]=[W0,W0+'dev/a359/']
import numpy as np,bpy; from PIL import Image; from mathutils.bvhtree import BVHTree; from mathutils import Vector; from mathutils.interpolate import poly_3d_calc; from acn import parse; from crisp import crisp
im=np.array(Image.open('/work/originals/flightgear/fgdata/AI/Aircraft/A350/Textures/Singapore/359-tex.png').convert('RGB')).astype(int)
WH,NV,GO,OR=(230,230,230),(2,31,94),(173,139,75),(233,138,39)
mode=lambda r:np.array(max(set(map(tuple,r.tolist())),key=list(map(tuple,r.tolist())).count))
def clean(y0,flip): # one side of the body, 100 rows; flip: nose at the right
    s=im[y0:y0+100].copy(); 
    if not flip: s=s[:,::-1].copy() # now: nose right on both
    # stripe rows
    ref=s[:,300]; band=[r for r in range(100) if (np.abs(ref[r]-NV).sum()<60)]; t0=band[0]; print('stripe rows',band[0],band[-1])
    gold=next(r for r in range(band[-1],100) if np.abs(ref[r]-GO).sum()<30)
    for r in range(t0-1,gold+1):
        m=mode(s[r,100:700]); s[r,33:880]=m # windows, doors and text off the stripes
    # slanted front end of the stripes is drawn again from its own rows
    s0=im[y0:y0+100]; s0=s0 if flip else s0[:,::-1]
    for r in range(t0-1,gold+8): s[r,880:900]=s0[r,880:900]
    g=lambda p:(p.max(-1)-p.min(-1)<16)&(p.max(-1)<219) # thin grey lines (door and hatch outlines) and black lettering on the gold
    for c0,c1 in ((212,234),(431,453),(716,738)): # outlines of doors 4, 3 and 2: drawn again later, by position
        if c0>700:
            q=s[9:t0-1,c0-1:c1+2]; gy=(q[...,0]>q[...,2]-15)&(q.max(-1)<226); lm=q.mean(-1); q[gy&(lm>=92)]=WH; q[gy&(lm<92)]=NV
        else: s[5:t0-1,c0:c1+1]=WH
        for r in range(gold,60): s[r,c0:(c0+c1)//2]=s[r,c0-1]; s[r,(c0+c1)//2:c1+1]=s[r,c1+2]
    s[gold+7:52,840:900]=WH
    xx=np.arange(36,880); gb=np.array([next(r for r in range(gold+2,99) if s[r,c].min()>200) for c in xx]).astype(float); ok=np.ones(len(xx),bool)
    for _ in range(5): cf=np.polyfit(xx[ok],gb[ok],5); ok=np.abs(gb-np.polyval(cf,xx))<1.1
    for x,e in zip(xx,np.polyval(cf,xx)-.5): r=int(e); t=e-r; s[gold:r,x]=GO; s[r,x]=(np.array(GO)*t+np.array(WH)*(1-t)).round(); s[r+1:r+5,x]=WH # the gold field again, down to its smooth lower edge
    s[43:52,838:896]=WH; s[42,838:896]=(s[42,838:896]+np.array(WH))//2
    m=g(s); m[:t0-1,:560]=False; m[:,905:]=False; m[:t0-1,680:760]&=(s[:t0-1,680:760].min(-1)>120); m[60:,740:800]=False
    dk=(s.max(-1)<110)&(np.abs(s-np.array(NV)).sum(-1)>70); dk[:gold]=False; dk[:]=False; m[:,880:905]=False
    for y,x in zip(*np.nonzero(m)):
        for d in range(1,40):
            q=[s[y,x+e] for e in(d,-d) if 0<=x+e<1024 and not m[y,x+e]]
            if q: s[y,x]=q[0]; break
    # cockpit windows off
    s[0:45,940:]=np.where((s[0:45,940:].max(-1)<215)[...,None],WH,s[0:45,940:]); s[:28,20:45]=np.where((np.arange(28)<t0)[:,None,None],WH,s[:28,20:45])
    return s if flip else s[:,::-1]
im[205:305]=clean(205,True); im[905:1005]=clean(905,False)
K=5; PAL=[WH,NV,GO,OR,(237,41,57),(200,200,200)]; big=np.asarray(Image.fromarray(im.astype('u1')).resize((1024*K,1024*K),Image.BICUBIC)).astype('f4').copy()
for y0,y1,x0,x1 in ((0,110,0,1024),(205,305,0,1024),(765,905,650,1024),(905,1005,0,1024)): big[y0*K:y1*K,x0*K:x1*K]=crisp(im[y0:y1,x0:x1],K,PAL[:5])
from PIL import ImageDraw,ImageFont; bi=Image.fromarray(big.astype('u1')); dr=ImageDraw.Draw(bi); F=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',int(6.4*K))
for x,y in ((265.5,205+45.6),(1023-265.5,905+45.6)): dr.text((x*K,y*K),'9V-SMA',font=F,fill=(10,10,12),anchor='mm') # registration, drawn again
big=np.asarray(bi).astype('f4'); bi.save(W0+'dev/a359/sia_big.png')
def glb(p):
    d=open(p,'rb').read(); n=struct.unpack('<I',d[12:16])[0]; J=json.loads(d[20:20+n]); B=d[28+n:]
    def acc(i): a=J['accessors'][i]; v=J['bufferViews'][a['bufferView']]; k={'SCALAR':1,'VEC2':2,'VEC3':3}[a['type']]; t={5126:'<f4',5123:'<u2',5125:'<u4'}[a['componentType']]; return np.frombuffer(B,t,a['count']*k,v.get('byteOffset',0)+a.get('byteOffset',0)).reshape(-1,k)
    P=[];U=[]
    for nd in J['nodes']:
        if nd.get('name')!='body': continue
        for pr in J['meshes'][nd['mesh']]['primitives']:
            if 'baseColorTexture' not in J['materials'][pr['material']]['pbrMetallicRoughness']: continue
            I=acc(pr['indices']).reshape(-1,3).astype(int); P.append(acc(pr['attributes']['POSITION'])[I]); U.append(acc(pr['attributes']['TEXCOORD_0'])[I])
    return np.concatenate(P).astype('f4'),np.concatenate(U).astype('f4')
SP,SU=glb(W0+'glb/fgai/a359.glb'); nose,gr=-32.53,-3.83; dz=nose-SP[:,:,2].min(); print('source',SP.reshape(-1,3).min(0),SP.reshape(-1,3).max(0),len(SP))
# source page metres -> .ac axes
SA=np.stack([SP[...,2]+dz,SP[...,1]+gr,-SP[...,0]],-1); wide=np.abs(SA[:,:,2]).max(1)
def tree(sel): i=np.nonzero(sel)[0]; return i,BVHTree.FromPolygons([tuple(map(float,v)) for v in SA[i].reshape(-1,3)],[(k*3,k*3+1,k*3+2) for k in range(len(i))])
nr=np.cross(SA[:,1]-SA[:,0],SA[:,2]-SA[:,0]); nr/=np.linalg.norm(nr,axis=1)[:,None]+1e-9
fin=(wide<.8)&(SA[:,:,1].max(1)>5.2); body=(wide<3.2)&~fin; tip=wide>28; T={'body':tree(body),'fin':tree(fin),'tip':tree(tip)}; print({k:len(v[0]) for k,v in T.items()})
S=2048; base=np.array(Image.open('/work/originals/imfrustrated45/a350-family/Models/a350xwb.png').convert('RGB')).astype('f4'); out=base.copy(); done=np.zeros((S,S),bool)
import re
for o in parse(W0+'xml/a359.ac')[0]:
    if not o['tex'].endswith('a350xwb.png'): continue
    n=o['name']; k='body' if re.match(r'Fuselage|Door_|lgdoor|Cube.018|(left|right)\.main\.door\.3',n) else 'fin' if n.startswith('rudder') else 'tip' if n.startswith('winglet') else None
    if not k: continue
    idx,bv=T[k]
    for fl,mt,s in o['S']:
        for a in range(1,len(s)-1):
            t=(s[0],s[a],s[a+1]); p=np.array([o['V'][q[0]] for q in t]); u=np.array([(q[1],q[2]) for q in t]); q=np.stack([u[:,0]*S-.5,(1-u[:,1])*S-.5],1); lo=np.floor(q.min(0)-1).astype(int).clip(0,S-1); hi=np.ceil(q.max(0)+1).astype(int).clip(0,S-1); X,Y=np.meshgrid(np.arange(lo[0],hi[0]+1),np.arange(lo[1],hi[1]+1)); d=(q[1,1]-q[2,1])*(q[0,0]-q[2,0])+(q[2,0]-q[1,0])*(q[0,1]-q[2,1])
            if abs(d)<1e-6: continue
            A=((q[1,1]-q[2,1])*(X-q[2,0])+(q[2,0]-q[1,0])*(Y-q[2,1]))/d; B=((q[2,1]-q[0,1])*(X-q[2,0])+(q[0,0]-q[2,0])*(Y-q[2,1]))/d; C=1-A-B; e=1.6/max(1,math.sqrt(abs(d))); m=(A>=-e)&(B>=-e)&(C>=-e)&~done[Y,X]
            if not m.any(): continue
            nn=np.cross(p[1]-p[0],p[2]-p[0]); nn/=np.linalg.norm(nn)+1e-9; in_=(A>=0)&(B>=0)&(C>=0)
            for y,x,a_,b_,c_ in zip(Y[m],X[m],A[m],B[m],C[m]):
                v=p[0]*a_+p[1]*b_+p[2]*c_; O=Vector(v.tolist()); N=Vector(nn.tolist()); h=bv.ray_cast(O+N*.8,-N,1.8)
                if h[0] is None or h[1].dot(N)<.3:
                    # the side faces the same way, otherwise the paint of the other side comes through on the fin
                    h=bv.find_nearest(O+N*.25)
                if h[0] is None: continue
                tr=SA[idx[h[2]]]; w=poly_3d_calc([Vector(z.tolist()) for z in tr],h[0]); us=SU[idx[h[2]]]; U=sum(w[j]*us[j] for j in range(3)); fx,fy=min(1024*K-1.01,max(0,U[0]*1024*K-.5)),min(1024*K-1.01,max(0,U[1]*1024*K-.5)); i,j=int(fx),int(fy); fx-=i; fy-=j
                out[y,x]=(big[j,i]*(1-fx)+big[j,i+1]*fx)*(1-fy)+(big[j+1,i]*(1-fx)+big[j+1,i+1]*fx)*fy; done[y,x]=in_[y-lo[1],x-lo[0]]
                if k=='body':
                    for x0,x1 in ((-14.43,-13.09),(4.68,6.01),(19.34,20.67)):
                        if x0-.2<v[0]<x1+.2 and 1.<v[1]<3.5:
                            sd=math.hypot(max(abs(v[0]-(x0+x1)/2)-.67+.16,0),max(abs(v[1]-2.22)-1.05+.16,0))-.16; al=min(1,max(0,(.035-abs(sd))/.02))*.55; lum=out[y,x].mean(); out[y,x]=out[y,x]*(1-al)+al*np.array((120,124,130) if lum>90 else (150,156,168))
Image.fromarray(out.clip(0,255).astype('u1')).save(W0+'xml/a359_singapore.png'); print('written',done.sum())
