# cfg.py -> cfg/crj9.json, cfg/crjx.json
import json; H='/work/w4/'
D=lambda n,kind,ch,**k:dict(parts='^door%s'%n,kind=kind,ch=ch,xml=['^door/%s$'%n,1],**k)
for t,L,B in(('crj9',36.24,24.85),('crjx',39.13,26.17)):
    c=dict(bodies=[dict(file='xml/%s.ac'%t,xml=['xml/%s.xml'%t])],main=[t+'.png'],textures={t+'.png':None},doors=dict(L1=D('L1','stairs','L',deep=1.2),R1=D('R1','slide','R',deep=.9),C1=D('C1','cargo','C',deep=.75),C2=D('C2','cargo','C',deep=1.3),C3=D('C3','cargo','C',deep=.75)),
        real=[L,B],panesFrom='^CabinPane$',drop='^$',asglass='^screen$',keep='^(screen|screenframe|fuselageskin)$',gear='(?i)gear|wheel',rows=.8,showUp='(?i)geardoor',fine='^(fuselageskin|fairing|mainbay|nosebay|wings)$',paneSide=[.95,1.5],halfwidth=1.5,liveries=dict(Default=dict(paint=H+'dev/crj/%s_Default.png'%t)))
    json.dump(c,open(H+'cfg/%s.json'%t,'w'),indent=1)
S=json.load(open(H+'doorspec.json')); keep={'way':'keep'}
for t in('crj9','crjx'): S['types'][t]={'all':{'stairs':{'way':'keep','secs':7},'cargo':{'way':'keep','secs':5}},'doors':{'L1':{'secs':7,'way':'keep'},'R1':{'secs':5,'pack':0},**{n:{'secs':5,'way':'keep'} for n in('C1','C2','C3')}}}
json.dump(S,open(H+'doorspec.json','w'),indent=1)
