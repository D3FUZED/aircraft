# metal leading edges: the source paints a reflected sky, horizon and ground into them; here plain light metal, blue taken out of the rest
from PIL import Image; import numpy as np, json
B='/work/w4/'; S='/work/originals/franck-vmd/boeing-777-flightgear/777-VMD/Models/Liveries-300ER/'
for n,(x0,x1,y0,y1) in {'AFR2.png':(.5,1,0,.205),'AFR6.png':(0,1,.455,.55)}.items():
    a=np.asarray(Image.open(S+n).convert('RGB').resize((2048,2048),Image.LANCZOS)).astype('f4'); h,w=a.shape[:2]; l=a.mean(2,keepdims=True); blue=(a[...,2]>a[...,0]+12)[...,None]; o=np.where(blue,l+(a-l)*.2,a)
    b=np.zeros((h,w,1),bool); b[int(y0*h):int(y1*h),int(x0*w):int(x1*w)]=True; b&=((l<243)|np.roll(l<200,20,0)|np.roll(l<200,-20,0)); o=np.where(b,(196+(l-150)*.22)*np.array([.985,.995,1.01]),o); Image.fromarray(o.clip(0,255).astype('u1')).save(B+'dev/b77w/tex/'+n)
p=B+'cfg/b77w.json'; c=json.load(open(p))
for n in ('AFR2.png','AFR6.png'): c['textures'][n]=B+'dev/b77w/tex/'+n
json.dump(c,open(p,'w'),indent=1)
q=B+'dev/b77w/prep.py'; s=open(q).read(); a="    elif 1.3<s<3.4 and c[2]>.3"
if 'tailplane root' not in s: s=s.replace(a,"    elif len(l)>30 and .9<abs(c[1])<1.6 and .5<c[2]<1.9: fills+=[(t,None) for t in fill(l)]; print('  tailplane root closed',s)\n"+a); open(q,'w').write(s)
