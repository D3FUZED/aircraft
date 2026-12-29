# parts.py: between make2.sh and fin.sh. The struts of the two doors move in their own way, but they belong to the doors: they leave the list of doors and follow them
import json; p=(__import__('os').path.abspath(__file__).rsplit('/',4)[0]+'/w4/full/pc12/layout.json'); L=json.load(open(p))
L['doors']=[d for d in L['doors'] if 'strut' not in d['name']]
for m in L['moves']:
    if 'strut' in m['name'] and 'door' not in m: d=m['name'][:2]; m.update(name=d+' '+m['name'][2:],door=d,lin=1,arm=1)
json.dump(L,open(p,'w')); print([d['name'] for d in L['doors']],[(m['name'],m['ch'],m.get('door')) for m in L['moves']][:6])
