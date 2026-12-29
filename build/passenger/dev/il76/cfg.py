# cfg.py -> cfg/il76.json and its lines in doorspec.json
# The doors in the tail are T1 (the ramp) to T5. The crew doors are L1 and R1. Movements: prep.py
import json; H='/work/w4/'
DOORS={'L1':('^crewdoorL$','swing'),'R1':('^crewdoorR$','swing'),'T1':('^(ramp|rampfloor)$','cargo'),'T2':('^hatchL1$','cargo'),'T3':('^hatchR1$','cargo'),'T4':('^hatchL2$','cargo'),'T5':('^hatchR2$','cargo')}
DOORS|={'X%s%s'%(e,i):('^bucket%s%s$'%(e,i),'swing') for e in('RI','RO','LI','LO') for i in '12'} # reverse thrust: into.py turns these into what the game knows it by
c=dict(bodies=[dict(file='xml/il76.ac',xml=['xml/il76.xml'])],main=['il76.png'],textures={'il76.png':None},scaleLength=1.0033,
    doors={d:dict(parts=p,kind=k,xml=['^door-%s$'%d,1],**({'room':0} if d[0]=='T' else {})) for d,(p,k) in DOORS.items()},
    real=[46.594,50.504],drop='^$',room='^holdroom$',asglass='^screen$',keep='^(screen|screenframe|fuselageskin|disc.*)$',gear='(?i)gear|wheel',rows=.6,showUp='(?i)geardoor',fine='^(fuselageskin|fin|mainbay|nosebay|wings|sponson|nozzle)$',halfwidth=2.42,liveries=dict(Default=dict(paint=H+'dev/il76/Default.png')))
json.dump(c,open(H+'cfg/il76.json','w'),indent=1)
p=H+'doorspec.json'; S=json.load(open(p)); S['types']['il76']={'all':{'swing':{'way':'keep','secs':5,'has_pack':1},'cargo':{'way':'keep','secs':24}},'doors':{'T1':{'secs':24,'kind_axis':'n'},**{'T%d'%i:{'secs':24,'kind_axis':'n','thick':.05} for i in(2,3,4,5)}}}; json.dump(S,open(p,'w'),indent=1)
