# close pictures: shots.py <livery> <name> then lines "open-json camx camy camz tx ty tz" on stdin; metres: x right, y up, z from the nose tip
import sys,json,subprocess; W4='/work/w4'
liv,name=sys.argv[1:3]; m=json.load(open(W4+'/../p4/meta.json'))['c208']; fz=-34+m['len']/2-m['len']/2; S=[];O=[];Z=[]
for i,l in enumerate(x for x in sys.stdin.read().splitlines() if x.strip()):
    o,rest=l.split('|'); n=[float(v) for v in rest.split()]; Z.append(n[6:]); f=f'shots/c208_{name}{i}.png'; O.append(f)
    S.append(dict(view='stand',set=[] if i else [['#type','c208'],['#paint',liv],['#phase','parked']],open=json.loads(o or '{}'),gear=0,pos=[n[0],n[1],n[2]+fz],tgt=[n[3],n[4],n[5]+fz],out=f))
json.dump(dict(w=900,h=600,dpr=3,bare=1,shots=S),open(W4+f'/shots/c208_{name}.json','w'))
r=subprocess.run(['node','shot.js',f'shots/c208_{name}.json'],cwd=W4,capture_output=True,text=True); print('\n'.join(l for l in (r.stdout+r.stderr).splitlines() if 'GL Driver' not in l and not l.startswith('shots/'))[:1500])
from PIL import Image
for f,z in zip(O,Z): # optional crop: middle x, middle y (0..1), zoom
    im=Image.open(W4+'/'+f).convert('RGB'); w,h=im.size; z=z or [.5,.5,1]; a,b=w/z[2],h/z[2]; x0,y0=min(max(0,z[0]*w-a/2),w-a),min(max(0,z[1]*h-b/2),h-b); im.crop((int(x0),int(y0),int(x0+a),int(y0+b))).resize((900,600),Image.LANCZOS).save(W4+'/'+f)
subprocess.run(['../venv/bin/python','-I','sheet.py',f'shots/c208_{name}.png','2',*O],cwd=W4)
