# setcfg.py [folder with a332.json and a333.json]: points 'textures' in the settings of both A330 types at our own pictures in this folder; nothing else is changed, so airline sheets and the cockpit pictures stay as they are. Without a folder: the real settings in cfg/.
import json,os,sys; D=os.path.realpath(os.path.dirname(os.path.abspath(__file__))); W=os.path.realpath(D+'/../../..'); F=sys.argv[1] if len(sys.argv)>1 else W+'/cfg'
OWN={'wings_main.png':'wing.png','wings_tail.png':'tail.png','landing-gears.png':'gear.png','pw_extra.png':'flaptrack.png','ge_extra.png':'engine.png','ge_fan.png':'fan_ge.png','rr_fan.png':'fan_rr.png','pw_fan.png':None,'pw_inside.png':None} # None: no part of either type uses it
for t in('a332','a333'):
    f=f'{F}/{t}.json'; c=json.load(open(f)); c['textures'].update({k:v and f'{D}/{v}' for k,v in OWN.items()}); json.dump(c,open(f,'w'),indent=1)
    left=[v for l in [c['textures'],*c['liveries'].values(),*[q.get('tex',{}) for q in c['liveries'].values()]] for v in l.values() if isinstance(v,str) and '/dev/own/' not in v]; print(t,'pictures that are not our own:',left or 'none')
