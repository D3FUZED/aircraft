# makes xml/a359.xml from the gear animations of Models/A350-900.xml: same movements, but in the coordinates (x - 32.62) and object names of the .ac file
import re,sys
S=open('/work/originals/imfrustrated45/a350-family/Models/A350-900.xml',encoding='latin-1').read(); S=re.sub(r'<!--.*?-->','',S[S.index('<!-- LANDING GEARS -->'):S.index('<!-- Contrails -->')],flags=re.S)
AC=set(re.findall(r'^name "(.*?)"',open('/work/originals/imfrustrated45/a350-family/Models/A350-900.ac',encoding='latin-1').read(),re.M))
DX=32.62
def nm(n):
    for c in ([n[:-2]+'.003'] if n.startswith('lgdoor') and n.endswith('.2') else [n+'.001',n] ): 
        if c in AC: return c
    raise SystemExit('no object '+n)
PARK={'main':1.07,'nose':.61}; FLY={'main':.55,'nose':.30} # how far the lower leg is pushed in: standing, hanging
def shift(names,g,k): return '<animation><type>translate</type>'+''.join(f'<object-name>{nm(n)}</object-name>' for n in names)+f'<property>gear/gear[{g}]/position-norm</property><interpolation><entry><ind>0</ind><dep>{FLY[k]}</dep></entry><entry><ind>0.93</ind><dep>{FLY[k]}</dep></entry><entry><ind>1</ind><dep>{PARK[k]}</dep></entry></interpolation><axis><x>0</x><y>0</y><z>1</z></axis></animation>'
def tilt(names,g,y): return '<animation><type>rotate</type>'+''.join(f'<object-name>{nm(n)}</object-name>' for n in names)+f'<property>gear/gear[{g}]/position-norm</property><interpolation><entry><ind>0.45</ind><dep>0</dep></entry><entry><ind>0.6</ind><dep>-13</dep></entry><entry><ind>0.9</ind><dep>-13</dep></entry><entry><ind>0.96</ind><dep>0</dep></entry></interpolation><center><x-m>{33.4821-DX:.4f}</x-m><y-m>{y}</y-m><z-m>-4.1557</z-m></center><axis><x>0</x><y>1</y><z>0</z></axis></animation>'
out=[]
for a in re.findall(r'<animation>(.*?)</animation>',S,re.S):
    if 'position-norm' not in a or 'rudder' in a: continue
    a=re.sub(r'<(x\d?-m)>\s*([-\d.]+)\s*</',lambda m:f'<{m[1]}>{float(m[2])-DX:.4f}</',a); names=re.findall(r'<object-name>(.*?)</object-name>',a); a=re.sub(r'<object-name>(.*?)</object-name>',lambda m:f'<object-name>{nm(m[1])}</object-name>',a)
    if 'lgdoor' in names[0] and '.2' not in names[0]: a=a.replace('<ind>0.3<','<ind>0.14<').replace('<ind>0.7<','<ind>0.86<')
    out.append('<animation>'+re.sub(r'\s*\n\s*','\n ',a.strip()).join(['\n ','\n'])+'</animation>')
    if names[0]=='tyres': out.append(shift(['tyres','front.strut.low','front.strut.high.2'],0,'nose'))
    for s,g,y in (('right',2,5.3914),('left',1,-5.3914)):
        if names[0]==s+'.main.door': low=[f'tyres.{s}.back',f'tyres.{s}.front',s+'.strut.low']; out.append(shift(low+[s+'.strut.low.2'],g,'main')); out.append(tilt(low,g,y))
open(sys.argv[1],'w').write('<?xml version="1.0"?>\n<!-- Gear movements of the FlightGear A350-900 (imfrustrated45/a350-family, Models/A350-900.xml, GPL-2.0), moved to the coordinates of the .ac file; oleo travel and bogie tilt added. Made by dev/a359/genxml.py -->\n<PropertyList>\n'+'\n'.join(out)+'\n</PropertyList>\n'); print(len(out))
# doors: out of the frame, then forward along the skin (the nose gets narrower in front of doors 1, the body wider in front of doors 4)
D=''
for s,g in (('L',-1),('R',1)):
    for k,sl in ((1,-.2),(2,0),(3,0),(4,.1)):
        o=f'<object-name>Door_{s}{k}</object-name><property>doors/{s}{k}</property>'
        D+=f'<animation><type>translate</type>{o}<interpolation><entry><ind>0</ind><dep>0</dep></entry><entry><ind>.45</ind><dep>.42</dep></entry></interpolation><axis><x>0</x><y>{g}</y><z>0</z></axis></animation>\n<animation><type>translate</type>{o}<interpolation><entry><ind>.3</ind><dep>0</dep></entry><entry><ind>1</ind><dep>1.48</dep></entry></interpolation><axis><x>-1</x><y>{g*sl}</y><z>0</z></axis></animation>\n'
t=open(sys.argv[1]).read().replace('</PropertyList>',D+'</PropertyList>'); open(sys.argv[1],'w').write(t)
