# proposal for the lamp list: e190 fitted to the new model, e295 made from it -> dev/lights_ejet.json (data for lights.json "types"), and a test copy dev/page/lights.json
import json,copy
J=json.load(open('../p4/lights.json')); a=copy.deepcopy(J['types']['e190']); low=lambda l:l['k'] in('beacon','nav','strobe','logo')
for l in a['lamps']:
    if low(l): l['p'][1]=round(l['p'][1]-.29,3)
    if l['k']=='beacon': l['p'][1]=round(l['p'][1]-(.0 if l['p'][1]<3 else -.0),3)
a['fin'][1]=round(a['fin'][1]-.29,3)
b=copy.deepcopy(a); sy=(17.56-1.33)/(14.1-1.33)
for l in b['lamps']:
    x,y,z=l['p']; s=1 if x>0 else -1
    if abs(x)>10: # wing tip of the E2: raked, lower and further out
        x,y,z=(s*(17.45 if l['k']=='nav' and z<2.5 else 17.5),4.48,{True:2.35,False:3.25}[z<2.5]); 
    else:
        y+=.34; z+=-2.75 if z<-7 else 2.92 if z>6 else 0; z-=.085
    l['p']=[round(x,3),round(y,3),round(z,3)]
b['fin'][1]=round(b['fin'][1]+.34,3); b['fin'][2]=round(b['fin'][2]+2.84,3)
json.dump({'e190':a,'e295':b},open('dev/lights_ejet.json','w'),indent=1); J['types'].update(e190=a,e295=b)
import os
p='dev/page/lights.json'
if os.path.islink(p): os.unlink(p)
json.dump(J,open(p,'w'))
