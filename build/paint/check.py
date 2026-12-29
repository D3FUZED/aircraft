# check.py <out.jpg> <Name> [--types a,b] [photo ...]: up to four photos on top, and under them every type that wears the paint, left and right, a private aircraft from all around. This is the sheet to judge a paint by.
import sys,os,geom,small; from PIL import Image,ImageDraw; from side import view,around; from kit import spec_of
a=sys.argv[1:]; ty=None
if '--types' in a: i=a.index('--types'); ty=a[i+1].split(','); del a[i:i+2]
out,n,ph=a[0],a[1],a[2:][:4]; rows=[]; W=1800
if ph:
    w=W//max(2,len(ph)); r=Image.new('RGB',(W,int(w*.62)))
    for i,f in enumerate(ph): q=Image.open(f).convert('RGB'); q.thumbnail((w-6,int(w*.62)-4)); r.paste(q,(i*w,0))
    rows.append(r)
for t in ty or spec_of(n)['on']:
    M=geom.META[t]; f=f'{geom.B}/out/{t}/{n}.webp'; im=Image.open(f if os.path.exists(f) else f'{geom.A}/{geom.sheet(t)}/{n}.webp').convert('RGB'); v=[view(t,im,s,895,M['nose']-.5,M['tail']+.5,-.2,M['height']+.4) for s in ('left','right')]; r=Image.new('RGB',(W,v[0].height+6),(255,255,255)); r.paste(v[0],(0,0)); r.paste(v[1],(905,0)); ImageDraw.Draw(r).text((5,5),f'{n} {t}',(0,0,0)); rows.append(r)
    if t in small.PARTS: r=around(t,im,W); rows.append(r.crop((0,v[0].height,W,r.height))) # one often looks down on a small aircraft: its front, rear, top and underside too
o=Image.new('RGB',(W,sum(r.height for r in rows))); y=0
for r in rows: o.paste(r,(0,y)); y+=r.height
o.save(out,quality=88)
