# cfg/b38m.json from its older form (dev/b38m_old.json): gear movement, door insides, wheel bays, complete LEAP engine, white paint without the text "737-800"
import json,sys,os; D=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,D)
from b738_cfg import bodies,wells,drop
from b739_cfg import LEAP
c=json.load(open(D+'/b38m_old.json')); bodies(c,'b38m','b738','b738'); c['wells']=wells(0); c['realHeight']=12.5; LEAP(c)
for b in c['bodies']:
    if 'skip' in b: b['skip']=b['skip'].replace('|fwdpylon','')
c['drop']=drop(True); c['liveries']['Default']['paint']=D+'/own/b737/b738_Default.png'
for n,f in (('UnitedAirlines','own/b737/b38m_UnitedAirlines'),('Tuifly','b38m_tui'),('Turkish','b38m_thy'),('Westjet','b38m_wja'),('AlaskaAirlines','own/b737/b38m_AlaskaAirlines')): c['liveries'][n]['paint']=D+'/'+f+'.png'
json.dump(c,open('cfg/b38m.json','w'),indent=1)
