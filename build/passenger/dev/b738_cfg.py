# adds the gear movement, door insides and wheel bays to cfg/b738.json, b38m.json, b39m.json
import json
SK='^([lr]hww|[lr]hgdmid|lhmgdouter(\\.001)?|rhgdouter)$'
def drop(leap=False): # the shared list's 'doorrh' also takes away geardoorrh, the lower door of the right main leg; the LEAP needs its core cover
    s=json.load(open('cfg/_common.json'))['default']['drop']
    for a,b in [('|doorrh|','|(?<!gear)doorrh|')]+([('|\\.inner$|','|^(?!Engine).*\\.inner$|')] if leap else []): assert s.count(a)==1,a; s=s.replace(a,b)
    return s
def bodies(c,t,inside,gear):
    c['bodies']=[b for b in c['bodies'] if not b['file'].startswith('xml/')]
    for b in c['bodies']:
        for f,x in (('LWing.ac','l'),('RWing.ac','r'),('nosegear.ac','n')):
            if b['file'].endswith('/'+f): b['xml']=[f'xml/{gear}_{x}.xml']
        if 'Wing.ac' in b['file']: old=[q for q in b.get('skip','').split('||') if q and q!=SK]; b['skip']='||'.join(old+[SK]) if old else SK; b['skip']=b['skip'].replace('||','|')
        if not b.get('offset',[1])[0] and not any(b.get('offset',[0])): b.pop('offset',None)
    c['bodies']+=[{'file':f'xml/{inside}_inside.ac'},{'file':'xml/b738_bay.ac','xml':[f'xml/{gear}_l.xml',f'xml/{gear}_r.xml']}]
    c['bind']=[['^own/up$','G',[[0,0],[1,1]]]]; c['showUp']='(?i)door|gd|^Tires$|^Bearing$|axle$'
    for d,k in (('L1','LF'),('R1','RF'),('L2','LR'),('R2','RR')): c['doors'][d]['parts']=f'^(door|inside){k}$'
WELL=((.30,1.62,19.35,20.9,1.40,2.5),(1.62,1.72,19.65,20.5,1.70,2.4),(1.72,2.4,19.65,20.4,1.83,2.0),(2.4,3.0,19.65,20.4,1.93,2.05))
def wells(dz,dy=0): return [dict(x=[a,b] if s>0 else [-b,-a],z=[round(z0+dz,3),round(z1+dz,3)],y=[round(y0+dy,3),round(y1+dy,3)],c=[52,54,57]) for s in (1,-1) for a,b,z0,z1,y0,y1 in WELL]
if __name__=='__main__':
    import os
    for t in ('b738',):
        p=f'cfg/{t}.json'; c=json.load(open(p)); bodies(c,t,'b738',t)
        c['wells']=wells(0); c['drop']=drop(); c['liveries']['UnitedAirlines']['paint']=os.path.dirname(os.path.abspath(__file__))+'/own/b737/b738_UnitedAirlines.png'
        json.dump(c,open(p,'w'),indent=1)
