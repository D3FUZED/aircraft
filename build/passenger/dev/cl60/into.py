# usage: into.py <page folder> <game folder>: puts the Challenger 650 into the game's folder: shape with its notice, white picture, and its entries in meta.json, lights.json, engines.json, wings.json and windows.json. Run it after every all.sh; it can be run again
import json,sys,os,shutil
page,game=sys.argv[1:3]; A=game+'/assets/aircraft/'; T='cl60'; HERE=os.path.dirname(os.path.abspath(__file__))+'/'; MID=10.426 # the middle of the aircraft, metres behind the nose
NOTICE="Bombardier Challenger 650, for the game Mind the Wings. A changed version of free models by the FlightGear community. Made from: gitlab.com/flightgear/fgdata, AI/Aircraft/Bombardier-Challenger/Models/chal604.ac, GPL-2.0, by Chuck Dome and Innis Cunningham (the first proportions), and sourceforge.net/p/flightgear/fgaddon, trunk/Aircraft/CRJ700-family, revision 22033, Models/CRJ700.ac under the Creative Commons Attribution 4.0 licence, https://creativecommons.org/licenses/by/4.0/ (the widths of the nose), by Ryan Miller (Skyop), Henning S. (D-JSB) and Daniel M., with contributions by Zbyszek, SP-LEC, 07-BUT, Roland Haeder, Robert Maheu and Thomas Ito-Haigh. Changed on 28 December 2026 by the makers of the game: body, wings, tail, engines, landing gear, doors and stairs built new to the measures of the real aircraft, turned into glTF in three levels of detail, doors and gear made to move, all pictures drawn new. This file and the pictures beside it are free software: you may pass them on and change them under the GNU General Public License, version 2, https://www.gnu.org/licenses/old-licenses/gpl-2.0.html. They come WITHOUT ANY WARRANTY, without even the implied warranty of merchantability or fitness for a particular purpose. Airline names and logos belong to their owners, who have nothing to do with this game."
z=lambda x: round(x-MID,3)
ENGY=json.load(open(HERE+'shape.json'))['engine']['y']
ENG={'fan':{'at':[[2.21,round(ENGY,3)]],'r':.55,'hub':.135,'tip':z(11.69),'face':z(11.875),'cut':[z(11.63),z(12.08)],'blades':28,'rpm':7400,'look':'black','cone':.155},'reverse':{'kind':'sleeve','from':z(12.44),'to':z(13.21),'by':.25,'core':.5305,'green':1}}
WING={'flaps':[{'x':[1.47,3.88],'top':[z(10.62),z(10.65)],'under':[z(10.40),z(10.50)],'turn':45,'arm':.25,'vane':.18},{'x':[3.96,7.55],'top':[z(10.65),z(12.02)],'under':[z(10.50),z(11.93)],'turn':45,'arm':.25,'vane':.18}],
    'spoilers':[{'x':[1.95,3.75],'front':[z(10.15),z(10.20)],'n':1,'turn':45},{'x':[4.15,5.35],'front':[z(10.36),z(10.82)],'n':1,'turn':45}],'below':2.1} # above the flaps are the engines, see game.patch
WX=json.load(open(HERE+'shape.json'))['windows']; WIN={'y':2.65,'k':0,'h':.205,'w':.128,'z':[[round(x-MID,2) for x in WX],[round(x-MID,2) for x in WX[1:]]]} # right side, left side: in front on the left is the door
one=lambda o: json.dumps(o,ensure_ascii=False,separators=(',',':'))
os.makedirs(A+T,exist_ok=True); d=json.load(open(f'{page}/{T}/model.json')); d.pop('notice',None); open(f'{A}{T}/model.json','w').write(one({'notice':NOTICE,**d})); shutil.copy(f'{page}/{T}/Default.webp',f'{A}{T}/Default.webp')
M=json.load(open(A+'meta.json')); pm=json.load(open(page+'/meta.json'));
for q in pm[T]['moves']: # the rails of the steps open and shut with the door
    if q['name']=='L1rail': q.update(name='L1 rail',door='L1')
if 'L1rail' in json.dumps(pm[T].get('doors')): pm[T]['doors']=[d for d in pm[T]['doors'] if d.get('name')!='L1rail'] if isinstance(pm[T]['doors'],list) else {k:v for k,v in pm[T]['doors'].items() if k!='L1rail'}
M[T]={**pm[T],'paint':M.get(T,{}).get('paint',['Default'])}; open(A+'meta.json','w').write(one(M))
L=json.load(open(A+'lights.json')); L['types'][T]=json.load(open(page+'/lights.json'))['types'][T]; open(A+'lights.json','w').write(one(L))
def row(f,v): # these are written by hand, one line for each type
    p=A+f+'.json'; old=open(p).read(); s=old.rstrip(); J=json.loads(s); new='"%s":%s'%(T,one(v))
    if T in J: s='\n'.join(new+(',' if l.rstrip().endswith(',') else '') if l.startswith('"%s":'%T) else l for l in s.split('\n'))
    elif '\n' in s: assert s.endswith('}'); s=s[:-1].rstrip()+',\n'+new+'\n}'
    if json.loads(s).get(T)!=json.loads(one(v)): J[T]=v; s=one(J) # a file in one single line
    open(p,'w').write(s+old[len(old.rstrip()):])
row('engines',ENG); row('wings',WING); row('windows',WIN)
print('in the game:',{k:v for k,v in M[T].items() if k in('len','span','height','kb','tri')})
