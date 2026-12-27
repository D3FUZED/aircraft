# setcfg.py: points cfg/a388.json ('liveries' and 'textures' only) at our own pictures in this folder.
import json,os; D=os.path.dirname(os.path.abspath(__file__)); f=D+'/../../../cfg/a388.json'; C=json.load(open(f))
for n in C['liveries']: C['liveries'][n]=dict(paint=f'{D}/livery_{n}.png')
for t in C['textures']: C['textures'][t]=None if t in C['main'] else D+'/'+('wing.png' if t.startswith('wing_') else t)
json.dump(C,open(f,'w'),indent=1); print(C['liveries'],C['textures'])
