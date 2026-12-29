# usage: into.py <page folder> <game folder>: puts the PC-24 into the game's folder: shape with its notice, white picture, and its entries in meta.json, lights.json, engines.json, wings.json and windows.json. Run it after every all.sh, facts.py and lamps.py. It can be run again
import json,sys,os,shutil
page,game=sys.argv[1:3]; A=game+'/assets/aircraft/'; T='pc24'; HERE=os.path.dirname(os.path.abspath(__file__)); E=json.load(open(HERE+'/entries.json'))
NOTICE="Pilatus PC-24, for the game Mind the Wings. A changed version of a free model by the FlightGear community. Made from: sourceforge.net/p/flightgear/fgaddon, trunk/Aircraft/Pilatus-PC-24, revision 22033, GPL-2.0: Models/pc24.ac and pc24.xml. By Emmanuel Baranger (shape and flight model) and Paolo Amoroso (cabin). Changed on 28 and 29 December 2026 by the makers of the game: every form measured on that model and drawn again as a smooth one, brought to the measures of the real aircraft, turned into glTF in three levels of detail, cabin and cockpit left out, windows painted, doors with steps, rails and gear made new so that they move, a new white picture. This file and the pictures beside it are free software: you may pass them on and change them under the GNU General Public License, version 2, https://www.gnu.org/licenses/old-licenses/gpl-2.0.html. They come WITHOUT ANY WARRANTY, without even the implied warranty of merchantability or fitness for a particular purpose. Airline names and logos belong to their owners, who have nothing to do with this game."
one=lambda o: json.dumps(o,ensure_ascii=False,separators=(',',':'))
os.makedirs(A+T,exist_ok=True); d=json.load(open(f'{page}/{T}/model.json')); d.pop('notice',None); open(f'{A}{T}/model.json','w').write(one({'notice':NOTICE,**d})); shutil.copy(f'{page}/{T}/Default.webp',f'{A}{T}/Default.webp')
M=json.load(open(A+'meta.json')); pm=json.load(open(page+'/meta.json')); M[T]={**pm[T],'paint':M.get(T,{}).get('paint',['Default'])}; open(A+'meta.json','w').write(one(M))
L=json.load(open(A+'lights.json')); L['types'][T]=json.load(open(page+'/lights.json'))['types'][T]; open(A+'lights.json','w').write(one(L))
if 'windows' in E: W=json.load(open(A+'windows.json')); W[T]=E['windows']; open(A+'windows.json','w').write(one(dict(sorted(W.items())))) # which windows are lit at night
for f in('engines','wings'): # these two are written by hand, one line for each type
    p=A+f+'.json'; s=open(p).read().rstrip(); J=json.loads(s); new='"%s":%s'%(T,one(E[f]))
    if T in J: s='\n'.join(new+(',' if l.rstrip().endswith(',') else '') if l.startswith('"%s":'%T) else l for l in s.split('\n'))
    else: assert s.endswith('}'); s=s[:-1].rstrip()+',\n'+new+'\n}'
    json.loads(s); open(p,'w').write(s+'\n')
print('in the game:',{k:v for k,v in M[T].items() if k in('len','span','height','kb','tri')})
