import json,sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from b738_cfg import wells,drop
Y='yv3399/737-800yv/Models/'; SK='^([lr]hww|[lr]hgdmid|lhmgdouter(\\.001)?|rhgdouter)$'; IMG=('HorzStab.png','newwings.png','Fairing.png','fans-spiral.png','mainwheel.png','gear.png')
g=lambda f,x,**k:dict(file=f,xml=[f'xml/b738_{x}.xml'],**k)
def ng(body,inside,fin,stab,nose,skip=''): S=SK+('|'+skip if skip else ''); return [dict(file=body),g(Y+'LWing.ac','l',skip=S),g(Y+'RWing.ac','r',skip=S),dict(file=Y+'VertStab.ac',offset=[fin,0,0]),dict(file=Y+'HorzStab.ac',offset=[stab,0,0]),dict(file=Y+'winglet2.ac'),g(Y+'nosegear.ac','n',offset=[nose,0,0]),dict(file=inside),dict(file='xml/b738_bay.ac',xml=['xml/b738_l.xml','xml/b738_r.xml'])]
def common(c,dz):
    c.pop('scaleLength',None); c.pop('cut',None); c['bind']=[['^own/up$','G',[[0,0],[1,1]]]]; c['showUp']='(?i)door|gd|^Tires$|^Bearing$|axle$'; c['wells']=wells(dz)
    for k in IMG: c['textures'][k]=Y+k
    for d,k in (('L1','LF'),('R1','RF'),('L2','LR'),('R2','RR')): c['doors'][d]['parts']=f'^(door|inside){k}$'
if __name__=='__main__':
    c=json.load(open('cfg/b737.json')); c['bodies']=ng('xml/b737_body.ac','xml/b737_inside.ac',-2.808,-3.008,3.018); common(c,-3.018); c['drop']=drop()
    c['bodies'].append(dict(file=Y+'737-800.ac',only='^windows\\.ext$',offset=[3.018,0,0])) # cockpit glass: the 737-700 has only the frames
    json.dump(c,open('cfg/b737.json','w'),indent=1)
