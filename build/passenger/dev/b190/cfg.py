# cfg.py: ../venv/bin/python -I dev/b190/cfg.py -> cfg/b190.json and the way its doors move in doorspec.json
import json,os; H=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))+'/'
D=lambda n,kind,ch:dict(parts='^%s$'%n if n[-1] in 'AB' else '^door%s(plain)?$'%n,kind=kind,ch=ch,xml=['^door/%s$'%n,1],room=0)
P=H+'dev/b190/pic/'
c=dict(bodies=[dict(file='xml/b190.ac',xml=['xml/b190.xml'])],main=['b190.png'],textures={'b190.png':None,**{p:P+p for p in('b190f.png','b190w.png','b190e.png','b190t.png','b190g.png')}},
    low={'b190f.png':66,'b190w.png':50,'b190e.png':96,'b190t.png':50,'b190g.png':230},
    doors={'L1':D('L1','stairs','L'),'C1':D('C1','cargo','C'),'L1ropeA':D('L1ropeA','stairs','L'),'L1ropeB':D('L1ropeB','stairs','L'),'C1strutA':D('C1strutA','cargo','C'),'C1strutB':D('C1strutB','cargo','C')},
    real=[17.63,17.67],drop='^$',asglass='^$',keep='^(body|cockpitglass|fin|wing[LR]|nacelle[LR])$',gear='(?i)gear|wheel',showUp='^(MainWheels|MainGearDoor|NoseGearDoor)',fine='^(body|cockpitglass|wells|jambs|nacelle|fin|wing|tail|stabilons|pod|intakelip|engfront|scoops|inlets|cooler|lampglass|exhaust|beacons|lenses|podring)',lock='^(cockpitside|cockpitglass|screenframe|screenrubber)$',finest='^(nacelle|wing[LR]$)',metal='$^',glass='$^',dark='$^',room='^cabinroom$',rows=.80,halfwidth=.75,crease=34,normals='xml/b190_normals.npz',
    liveries=dict(Default=dict(paint=P+'b190.png')))
json.dump(c,open(H+'cfg/b190.json','w'),indent=1)
S=json.load(open(H+'doorspec.json')); S['types']['b190']={'all':{'stairs':{'way':'keep','secs':6},'cargo':{'way':'keep','secs':5}},'doors':{'L1':{'secs':6,'way':'keep'},'C1':{'secs':5,'way':'keep'}}}
json.dump(S,open(H+'doorspec.json','w'),indent=1)
