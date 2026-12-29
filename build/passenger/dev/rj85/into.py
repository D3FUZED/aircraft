# usage: into.py <page folder> <game folder>: puts the RJ85 into the game's folder: the shape with its notice, the white picture, and its entries in meta.json, lights.json, engines.json and wings.json. Run it after every all.sh
import json,sys,os,shutil
page,game=sys.argv[1:3]; A=game+'/assets/aircraft/'; T='rj85'
NOTICE="Avro RJ85, for the game Mind the Wings. A changed version of a free model by the FlightGear community. Made from: sourceforge.net/p/flightgear/fgaddon, trunk/Aircraft/BAe-146, revision 22033: Models/bae146.ac, bae146.xml and texture.png, all under GPL-2.0. By Emmanuel Baranger, and G. “N-Scot” Brown for the paint in that picture. Changed on 28 December 2026 by the makers of the game: the short BAe 146-100 made as long as the RJ85, the wheels put where those of the RJ85 are and turned anew, closed doors and windows, doors and holds cut anew, turned into glTF in three levels of detail, doors and gear made to move, paint laid out again. This file and the pictures beside it are free software: you may pass them on and change them under the GNU General Public License, version 2, https://www.gnu.org/licenses/old-licenses/gpl-2.0.html. They come WITHOUT ANY WARRANTY, without even the implied warranty of merchantability or fitness for a particular purpose. Airline names and logos belong to their owners, who have nothing to do with this game."
# No reverse thrust and no slats: the real one has neither. It slows down with the panels on its wings and with the brake at its tail.
ENG={'fan':{'at':[[4.092,2.296],[6.689,2.12,.737]],'r':.54,'hub':.17,'tip':-5.16,'face':-4.95,'cut':[-5.05,-4.75],'blades':40,'rpm':7600,'look':'titanium'}}
back=lambda x:-.45+(x-1.8)*.0962 # the rear edge of the wing
WING=dict(flaps=[dict(x=[1.85,5.9],top=[-.74,-.33],under=[-1.33,-.78],turn=33),dict(x=[5.9,9.96],top=[-.33,.06],under=[-.78,-.24],turn=33)],spoilers=[dict(x=[1.9,7.57],front=[-1.09,-.49],n=3,turn=50),dict(x=[7.64,9.23],front=[-.45,-.3],n=1,turn=40)],over=2.9)
one=lambda o: json.dumps(o,ensure_ascii=False,separators=(',',':'))
M=json.load(open(A+'meta.json')); pm=json.load(open(page+'/meta.json')); L=json.load(open(A+'lights.json')); pl=json.load(open(page+'/lights.json'))
def row(f,T,v): # engines.json and wings.json are written by hand, one line for each type
    p=A+f+'.json'; s=open(p).read().rstrip(); J=json.loads(s); new='"%s":%s'%(T,one(v))
    if T in J: s='\n'.join(new+(',' if l.rstrip().endswith(',') else '') if l.startswith('"%s":'%T) else l for l in s.split('\n'))
    else: assert s.endswith('}'); s=s[:-1].rstrip()+',\n'+new+'\n}'
    json.loads(s); open(p,'w').write(s+'\n')
os.makedirs(A+T,exist_ok=True); d=json.load(open(f'{page}/{T}/model.json')); d.pop('notice',None); open(f'{A}{T}/model.json','w').write(one({'notice':NOTICE,**d})); shutil.copy(f'{page}/{T}/Default.webp',f'{A}{T}/Default.webp')
M[T]={**pm[T],'paint':M.get(T,{}).get('paint',['Default'])}; L['types'][T]=pl['types'][T]; row('engines',T,ENG); row('wings',T,WING); print('in the game:',T,{k:v for k,v in M[T].items() if k in('len','span','height','kb','tri')})
open(A+'meta.json','w').write(one(M)); open(A+'lights.json','w').write(one(L))
