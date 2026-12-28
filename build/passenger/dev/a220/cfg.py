# usage: cfg.py   -> cfg/bcs1.json, cfg/bcs3.json. Doors after Airbus's planning paper: from the nose, and up from the ground of the level model (5.74 m below the .ac file's middle)
import json
H='/work/w4/'
for t,D in (('bcs1',0.),('bcs3',3.734)):
    pax=lambda side,z,y1,w=.95:dict(side=side,z=[round(z,3),round(z+w,3)],y=[3.10,y1],kind='slide',r=.16,move=dict(out=.45,fwd=1.05))
    car=lambda z,y:dict(side=1,z=[round(z,3),round(z+1.28,3)],y=y,kind='cargo',r=.12,move=dict(axis='z',angle=150,pivot='top'))
    C=dict(bodies=[dict(file='xml/%s.ac'%t,xml=['xml/%s.xml'%t])],main=['a220.png'],textures={'a220.png':None},
     cuts=dict(L1=pax(-1,4.85,5.05,.97),R1=pax(1,4.34,4.79,.98),L2=pax(-1,25.73+D,4.98),R2=pax(1,25.73+D,4.80),C1=car(6.50,[1.81,2.95]),C2=car(21.13+D,[1.79,2.93])),cutfrom='^fuselageskin$',
     real=[34.98 if t=='bcs1' else 38.7,35.08],panesFrom='^CabinPane$',drop='^$',asglass='^screen$',keep='^(screen|screenframe|fuselageskin)$',rows=.6,showUp='(?i)door|(wheel|gear)[LR]',fine='^(fuselageskin|Circle|mainbay|wings)$',
     liveries=dict(Default=dict(paint=H+'dev/a220/%s_Default.png'%t)))
    json.dump(C,open(H+'cfg/%s.json'%t,'w'),indent=1)
