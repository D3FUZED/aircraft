# cfg/b739.json (737-900ER) and cfg/b39m.json (737 MAX 9) from the 737-900 body with the 737-800's wings, engines, tail and gear
import json,sys,os; D=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,D)
from b737_cfg import ng,common,Y
from b738_cfg import drop
A='omega13a/737-next-generation/Models/'; L9=A+'Liveries-900/'; NOSE=-1.518
def base(c,real,skip=''):
    c['bodies']=ng('xml/b739_body.ac','xml/b739_inside.ac',1.042,1.042,-1.508,skip); common(c,1.518); c['bodies'].append(dict(file=Y+'737-800.ac',only='^windows\\.ext$',offset=[NOSE,0,0]))
    c['main']=['737-900.png','737-800.png']; c['textures']={'737-900.png':None,**{k:v for k,v in c['textures'].items() if k not in('737-700.png','737-900.png')}}; c['real']=real; c['realHeight']=12.5
    for k in ('panes','skip','even'): c.pop(k,None)
def LEAP(o): o['engine'].update(dst='^(EngineLEAP[LR]|Reverser[LR]DoorLEAP)$',a=[-6.05,-2.43]); [b['leap'].update(pk=.56) for b in o['bodies'] if 'leap' in b] # pylon stays below the 737's own pylon fairing; the rear half of the cover is painted too
OW=D+'/own/b737/'; BL=OW+'b739_Default.png'
if __name__=='__main__':
    c=json.load(open('cfg/b737.json')); base(c,[42.11,35.79]); c['liveries']=dict(Default=dict(paint=BL),AlaskaAirlines=dict(paint=OW+'b739_AlaskaAirlines.png'),Delta=dict(paint=L9+'DAL.png'),UnitedAirlines=dict(paint=OW+'b739_UnitedAirlines.png'))
    json.dump(c,open('cfg/b739.json','w'),indent=1)
    o=json.load(open('dev/b39m_old.json')); leap=[b for b in o['bodies'] if 'leap' in b]; base(o,[42.16,35.92],'ductinner|engcore|engnose|fan$|fan_1|lreverserib|tailpipe'); o['bodies']+=leap; LEAP(o)
    o['liveries']=dict(Default=dict(paint=BL,cowls='Default'),AlaskaAirlines=dict(paint=OW+'b39m_AlaskaAirlines.png',cowls='AlaskaAirlines'),UnitedAirlines=dict(paint=OW+'b39m_UnitedAirlines.png',cowls='UnitedAirlines'))
    o['drop']=drop(True); json.dump(o,open('cfg/b39m.json','w'),indent=1)
