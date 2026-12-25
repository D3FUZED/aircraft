# quick shaded views of .ac objects: look.py out.png "R|L|T|B|F" name-regex(skip) x0 x1 y0 y1 pxperm files...
import sys,re; W4='/work/w4'; sys.path.insert(0,W4)
import numpy as np; from PIL import Image,ImageDraw; from acn import parse
out,vw,skip=sys.argv[1:4]; a0,a1,b0,b1,s=map(float,sys.argv[4:9]); fs=sys.argv[9:]
w,h=int((a1-a0)*s),int((b1-b0)*s); Z=np.full((h,w),-1e9); I=np.full((h,w,3),(150,170,190),'u1'); pal={}
for f in fs:
    for o in parse(f)[0]:
        if re.search(skip,o['name']): continue
        V=np.array([(v[0],-v[2],v[1]) for v in o['V']]); c=pal.setdefault(o['name'],np.random.RandomState(abs(hash(o['name']))%1000 if 0 else sum(map(ord,o['name']))).randint(110,255,3))
        for fl,mt,q in o['S']:
            for k in range(1,len(q)-1):
                p=V[[q[0][0],q[k][0],q[k+1][0]]]; n=np.cross(p[1]-p[0],p[2]-p[0]); l=np.linalg.norm(n)
                if l<1e-10: continue
                n/=l
                X,Y,D,nd={'R':(p[:,0],p[:,2],p[:,1],n[1]),'L':(-p[:,0],p[:,2],-p[:,1],-n[1]),'T':(p[:,0],p[:,1],p[:,2],n[2]),'B':(p[:,0],-p[:,1],-p[:,2],-n[2]),'F':(p[:,1],p[:,2],-p[:,0],-n[0])}[vw]
                px=(X-a0)*s; py=(b1-Y)*s
                i0,i1=max(0,int(px.min())),min(w-1,int(px.max())+1); j0,j1=max(0,int(py.min())),min(h-1,int(py.max())+1)
                if i1<i0 or j1<j0: continue
                A,B=np.meshgrid(np.arange(i0,i1+1),np.arange(j0,j1+1)); d=(py[1]-py[2])*(px[0]-px[2])+(px[2]-px[1])*(py[0]-py[2])
                if abs(d)<1e-9: continue
                a=((py[1]-py[2])*(A-px[2])+(px[2]-px[1])*(B-py[2]))/d; b=((py[2]-py[0])*(A-px[2])+(px[0]-px[2])*(B-py[2]))/d; e=1-a-b; m=(a>=-.01)&(b>=-.01)&(e>=-.01); z=a*D[0]+b*D[1]+e*D[2]; m&=z>Z[j0:j1+1,i0:i1+1]
                sh=.35+.65*abs(nd) if nd>0 else .25; Z[j0:j1+1,i0:i1+1][m]=z[m]; I[j0:j1+1,i0:i1+1][m]=(c*sh).astype('u1')
im=Image.fromarray(I); d=ImageDraw.Draw(im); st=.5
for v in np.arange(np.ceil(a0/st)*st,a1,st): x=(v-a0)*s; d.line([(x,0),(x,h)],fill=(255,0,160) if abs(v)<.01 else (200,140,190)); d.text((x+2,2),f'{v if vw!="L" else -v:g}',fill=(200,0,120))
for v in np.arange(np.ceil(b0/st)*st,b1,st): y=(b1-v)*s; d.line([(0,y),(w,y)],fill=(120,150,215)); d.text((2,y+1),f'{v:g}',fill=(0,60,200))
im.save(out); print(im.size,pal.keys())
