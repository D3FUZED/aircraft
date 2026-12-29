# usage: into.py <page folder> <game folder>: puts the Beech 1900D into the game's folder: shape with its notice, white picture, and its entries in meta.json, lights.json, engines.json and wings.json. Run it after every all.sh; it can be run again
import json,sys,os,shutil; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from lamps import LIGHTS,P
page,game=sys.argv[1:3]; A=game+'/assets/aircraft/'; T='b190'
NOTICE="Beechcraft 1900D, for the game Mind the Wings. A changed version of a free model by the FlightGear community. Made from: sourceforge.net/p/flightgear/fgaddon, trunk/Aircraft/b1900d, revision 22033, GPL-2.0: Models/b1900d.ac. By Syd Adams (shape), with contributions to the aircraft by Jean-Yves Lefort, Jasin Colegrove, Heiko and Thorsten, and by torstendreyer, jmturner, lbrenta, sammyskycrafts, IAHM-COL, sydadams, ThorstenBr, umm4mm4gumm4, Gijsrooy and t3r, as they are named in the history of its files. Changed on 28 December 2026 by the makers of the game: only the round of the cockpit roof with the windscreen comes from that model, ironed smooth; the nose, the body, the wings, engines, tail, doors, cabin and gear were built new after the real aircraft, all pictures were painted new, the airline is gone, and the whole was turned into glTF in three levels of detail. This file and the pictures beside it are free software: you may pass them on and change them under the GNU General Public License, version 2, https://www.gnu.org/licenses/old-licenses/gpl-2.0.html. They come WITHOUT ANY WARRANTY, without even the implied warranty of merchantability or fitness for a particular purpose. Airline names and logos belong to their owners, who have nothing to do with this game."
x,y,z=P['at']['prop']
ENG={'prop':{'at':[[x,y]],'r':1.397,'hub':.19,'z':round(z,2),'cut':[round(z-.02,2),round(z+.02,2)],'blades':4,'rpm':1700,'chord':[.14,.165,.214,.25,.259,.253,.224,.208,.25],'marks':1,'feet':{'r':.20,'lean':.19,'wide':.12}}} # four Hartzell blades, 2.79 m across, full power at 1,700 turns a minute. The last quarter closes in half an oval (rotor.ts), so the last widths are those before that. marks and feet need game.diff in the game, without it they are left out
back=lambda v,h=-.80: round(v*.99976-h*-.02173-P['mid'],3) # from the place along the level body to the page
WING={'flaps':[dict(x=[1.18,2.26],top=[back(1.012),back(1.001)],under=[back(.896),back(.881)],turn=35,arm=.15),dict(x=[2.97,4.95],top=[back(.951),back(.726)],under=[back(.841),back(.616)],turn=35,arm=.15)]} # no slats and no spoilers on this type
one=lambda o: json.dumps(o,ensure_ascii=False,separators=(',',':'))
def row(f,v): # these two are written by hand, one line for each type
    p=A+f+'.json'; s=open(p).read().rstrip(); J=json.loads(s); new='"%s":%s'%(T,one(v))
    if T in J: s='\n'.join(new+(',' if l.rstrip().endswith(',') else '') if l.startswith('"%s":'%T) else l for l in s.split('\n'))
    else: assert s.endswith('}'); s=s[:-1].rstrip()+',\n'+new+'\n}'
    assert json.loads(s)[T]; open(p,'w').write(s+'\n')
if __name__=='__main__':
    os.makedirs(A+T,exist_ok=True); d=json.load(open(f'{page}/{T}/model.json')); d.pop('notice',None); open(f'{A}{T}/model.json','w').write(one({'notice':NOTICE,**d})); shutil.copy(f'{page}/{T}/Default.webp',f'{A}{T}/Default.webp')
    M=json.load(open(A+'meta.json')); pm=json.load(open(page+'/meta.json')); M[T]={**pm[T],'paint':M.get(T,{}).get('paint',['Default'])}; open(A+'meta.json','w').write(one(M))
    L=json.load(open(A+'lights.json')); L['types'][T]=LIGHTS; open(A+'lights.json','w').write(one(L)); row('engines',ENG); row('wings',WING)
    print('in the game:',{k:v for k,v in M[T].items() if k in('len','span','height','kb','tri')},one(WING))
