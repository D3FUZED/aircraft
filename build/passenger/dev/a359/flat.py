# flat.py <file.ac> <paint> <main picture name> <R|L|B> <from> <to> <y0> <y1> <px/m> <out> <nose x> <ground y> [skip regex]: side picture with the full-size paint, metres from nose / above ground
import sys,re; sys.path.insert(0,'/work/w4')
import numpy as np
from PIL import Image,ImageDraw
from acn import parse
f,paint,main,sd,z0,z1,y0,y1,s,out,nose,gr=sys.argv[1:13]; z0,z1,y0,y1,s,nose,gr=map(float,(z0,z1,y0,y1,s,nose,gr)); skip=re.compile(sys.argv[13] if len(sys.argv)>13 else '$^')
T=np.asarray(Image.open(paint).convert('RGB')); H,W=T.shape[:2]; w,h=int((z1-z0)*s),int((y1-y0)*s); Z=np.full((h,w),-1e9); I=np.full((h,w,3),(150,170,190),'u1')
for o in parse(f)[0]:
    if not o['tex'].endswith(main) or skip.search(o['name']): continue
    for fl,mt,S in o['S']:
        if fl&15 or len(S)<3: continue
        for k in range(1,len(S)-1):
            t=(S[0],S[k],S[k+1]); p=np.array([o['V'][q[0]] for q in t]); u=np.array([(q[1],q[2]) for q in t])
            q=p[:,2]*(-1 if sd=='R' else 1) if sd!='B' else -p[:,1]; Y=p[:,1]-gr if sd!='B' else -p[:,2]
            px=(p[:,0]-nose-z0)*s; py=(y1-Y)*s
            if px.max()<0 or px.min()>w or py.max()<0 or py.min()>h: continue
            i0,i1=max(0,int(px.min())),min(w-1,int(px.max())+1); j0,j1=max(0,int(py.min())),min(h-1,int(py.max())+1)
            if i1<i0 or j1<j0: continue
            A,B=np.meshgrid(np.arange(i0,i1+1),np.arange(j0,j1+1)); d=(py[1]-py[2])*(px[0]-px[2])+(px[2]-px[1])*(py[0]-py[2])
            if abs(d)<1e-6: continue
            a=((py[1]-py[2])*(A-px[2])+(px[2]-px[1])*(B-py[2]))/d; b=((py[2]-py[0])*(A-px[2])+(px[0]-px[2])*(B-py[2]))/d; c=1-a-b; m=(a>=-.01)&(b>=-.01)&(c>=-.01); zz=a*q[0]+b*q[1]+c*q[2]; m&=zz>Z[j0:j1+1,i0:i1+1]
            uu=a*u[0,0]+b*u[1,0]+c*u[2,0]; vv=a*u[0,1]+b*u[1,1]+c*u[2,1]; col=T[((1-vv)*H-.5).round().clip(0,H-1).astype(int),(uu*W-.5).round().clip(0,W-1).astype(int)]
            Z[j0:j1+1,i0:i1+1][m]=zz[m]; I[j0:j1+1,i0:i1+1][m]=col[m]
im=Image.fromarray(I); d=ImageDraw.Draw(im); st=.5 if s<150 else .25
for v in np.arange(np.ceil(z0/st)*st,z1,st): x=(v-z0)*s; d.line([(x,0),(x,h)],fill=(255,120,190)); d.text((x+2,2),f'{v:g}',fill=(200,0,120))
for v in np.arange(np.ceil(y0/st)*st,y1,st): y=(y1-v)*s; d.line([(0,y),(w,y)],fill=(120,190,255)); d.text((2,y+1),f'{v:g}',fill=(0,60,200))
im.save(out); print(out,im.size)
