# parts.py: between make2.sh and fin.sh. The front leaf of the passenger door and the ladder move in their own way, but they belong to the passenger door: they leave the list of doors and follow it
import json; p='/work/w4/full/l410/layout.json'; L=json.load(open(p)); X=('L1leaf','L1ladder')
L['doors']=[d for d in L['doors'] if d['name'] not in X]
for m in L['moves']:
    if m['name'] in X: m.update(name={'L1leaf':'L1 leaf','L1ladder':'L1 ladder'}[m['name']],door='L1',lin=1,**({'arm':1} if 'ladder' in m['name'] else {})) # an arm is not drawn from further away: right for the ladder, but without the leaf there was a hole
json.dump(L,open(p,'w')); print([d['name'] for d in L['doors']],[(m['name'],m['ch'],m.get('door')) for m in L['moves']][:5])
