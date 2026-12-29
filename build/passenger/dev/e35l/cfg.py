# cfg.py -> cfg/e35l.json and the entry in doorspec.json
import json,os; H=os.path.dirname(os.path.abspath(__file__))+'/../../'; H=os.path.normpath(H)+'/'
D=lambda n,kind,ch,**k:dict(parts='^door%s'%n,kind=kind,ch=ch,xml=['^door/%s$'%n,1],**k)
SMALL=dict(f=[230,196],wo=[84,84],wi=[84,84],wn=[60,60],l=[28,28],d=[36,36]) # pictures of one detail each, and how many pixels it gets
c=dict(bodies=[dict(file='xml/e35l.ac',xml=['xml/e35l.xml'])],main=['e35l.png'],textures={'e35l.png':None,'e35lw.png':H+'xml/e35lw.png','e35lm.png':H+'xml/e35lm.png',**{'e35l%s.png'%k:H+'xml/e35l%s.png'%k for k in SMALL}},turned=.02,low={'e35lw.png':34},fixed={'e35lm.png':[24,160],**{'e35l%s.png'%k:v for k,v in SMALL.items()}},rooms=dict(cabin=[70,66,62],back=[40,39,38],floor=[52,52,54]),colours=[[176,196,92],[124,58,47]],normals='xml/e35l_n.npz',doors=dict(L1=D('L1','stairs','L',deep=1.2),C1=D('C1','cargo','C',deep=1.15)),
    real=[26.33,21.17],drop='^CabinPane$',asglass='^screen$',keep='^(screen|screenframe|screenrubber|fuselageskin)$',gear='(?i)gear|wheel',rows=.8,showUp='(?i)geardoor|^wheel[LR]',fine='.',holes=1,always='^(geardoor|nozzle|disc|duct|hold|lamplens|tiplamps|slots)',paneSide=[.95,1.5],halfwidth=1.5,liveries=dict(Default=dict(paint=H+'dev/e35l/e35l_Default.png')))
json.dump(c,open(H+'cfg/e35l.json','w'),indent=1)
S=json.load(open(H+'doorspec.json')); keep={'way':'keep'}
S['types']['e35l']={'all':{'stairs':{'way':'keep','secs':7},'cargo':{'way':'keep','secs':5}},'doors':{'L1':{'secs':7,'way':'keep'},'C1':{'secs':5,'way':'keep'}}}
json.dump(S,open(H+'doorspec.json','w'),indent=1)
