# cfg.py -> cfg/dh8a.json and the doors' entry in doorspec.json
import json; H='/work/'; P=H+'dev/dh8a/Default.png'
D=lambda n,kind,ch,**k:dict(parts='^door%s'%n,kind=kind,ch=ch,xml=['^door/%s$'%n,1],**k)
c=dict(bodies=[dict(file='xml/dh8a.ac',xml=['xml/dh8a.xml'])],main=['dh8a.png'],textures={'dh8a.png':None,'dh8a_wing.png':P,'dh8a_eng.png':P,'dh8a_small.png':H+'dev/dh8a/small.png'},low={'dh8a_wing.png':34,'dh8a_eng.png':96,'dh8a_small.png':260},
    doors=dict(L1=D('L1','stairs','L',deep=1.3),C1=D('C1','cargo','C',deep=1.35)),real=[22.25,25.89],drop='^$',keep='^(screen.*|panes|fuselageskin|radome|seal|teeth|turret.*|cables|slar.*|vidar.*|belly|scanner|tailbits|domes|satcom.*|roofbits|probes|fittings|tailplanebits|fairing|wipers|finrods|arms|wicks|tip.*|wingtip|landlamps|finlamp|taillamp|lip.|stack.|spinner.)(pic)?$',
    gear='(?i)gear|wheel',rows=.8,showUp='(?i)geardoor',fine='^(?!gear|wheel|door)',matt='^(wings|hstab|fin)boot$',droop=[.10,-.36],normals=H+'dev/dh8a/soft.npz',paneSide=[.95,1.45],halfwidth=1.5,
    liveries=dict(Default=dict(paint=P)))
json.dump(c,open(H+'cfg/dh8a.json','w'),indent=1)
S=json.load(open(H+'doorspec.json')); S['types']['dh8a']={'all':{'stairs':{'way':'keep','secs':7},'cargo':{'way':'keep','secs':6}},'doors':{'L1':{'secs':7,'way':'keep'},'C1':{'secs':6,'way':'keep'}}}; json.dump(S,open(H+'doorspec.json','w'),indent=1)
