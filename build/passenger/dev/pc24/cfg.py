# usage: cfg.py   -> cfg/pc24.json and this type's doors in doorspec.json
import json,os
W4=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))+'/'
D=lambda n,kind,ch,**k:dict(parts='^door%s'%n,kind=kind,ch=ch,xml=['^door/%s$'%n,1],**k)
c=dict(bodies=[dict(file='xml/pc24.ac',xml=['xml/pc24.xml'])],main=['pc24.png'],textures={'pc24.png':None},doors=dict(L1=D('L1','stairs','L',deep=1.15,room=0),C1=D('C1','cargo','C',deep=1.25,room=0)),real=[16.8,17.0],drop='^$',
    keep='^$',room='^cabin$',gear='(?i)gear|wheel|stay',showUp='(?i)geardoor|^wheel',fine='^(fuselageskin|rootfairing|fin|mainbay|nosebay|wings|hstab|pylon|intake|strake|pods|duct.|disc.|lip.|pipe.|nacelle.|gear[LRF]|gear[LRF](link|slide|brace|up|down)|stay[LR]|keel)$',normals='xml/pc24_normals.npz',halfwidth=1.0,paneSide=[.6,1.2],liveries=dict(Default=dict(paint=W4+'dev/pc24/pc24_Default.png')))
json.dump(c,open(W4+'cfg/pc24.json','w'),indent=1)
S=json.load(open(W4+'doorspec.json')); S['types']['pc24']={'all':{'stairs':{'way':'keep','secs':7},'cargo':{'way':'keep','secs':5}},'doors':{'L1':{'secs':7,'way':'keep'},'C1':{'secs':5,'way':'keep'}}}; json.dump(S,open(W4+'doorspec.json','w'),indent=1)
