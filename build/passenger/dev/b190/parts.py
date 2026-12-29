# parts.py: between make2.sh and fin.sh. Ropes of the stairs and struts of the cargo door move in their own way, but they belong to their door: they leave the list of doors and follow it
import json,os; H=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))+'/'; p=H+'full/b190/layout.json'; L=json.load(open(p)); X={'L1ropeA':'L1','L1ropeB':'L1','C1strutA':'C1','C1strutB':'C1'}
L['doors']=[d for d in L['doors'] if d['name'] not in X]
for m in L['moves']:
    if m['name'] in X: d=X[m['name']]; m.update(name=m['name'].replace('rope',' rope ').replace('strut',' strut '),door=d,lin=1,arm=1)
json.dump(L,open(p,'w')); print([d['name'] for d in L['doors']],[(m['name'],m['ch'],m.get('door')) for m in L['moves'] if m['ch']!='G'])
