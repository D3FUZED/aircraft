# usage: into.py <page folder> <game folder>: puts the CRJ900 and the CRJ1000 into the game's folder: shapes with their notice, white pictures, and their entries in meta.json, lights.json, engines.json and wings.json. Run it after every all.sh
import json,sys,os,shutil
page,game=sys.argv[1:3]; A=game+'/assets/aircraft/'; NAMES=dict(crj9='CRJ900',crjx='CRJ1000')
NOTICE="Bombardier %s, for the game Mind the Wings. A changed version of a free model by the FlightGear community. Made from: sourceforge.net/p/flightgear/fgaddon, trunk/Aircraft/CRJ700-family, revision 22033: Models/%s.ac, %s-Blank.png, CRJ700-engine.ac, CRJ700-maingear.ac and CRJ700-nosegear.ac under the Creative Commons Attribution 4.0 licence, https://creativecommons.org/licenses/by/4.0/, and %s.xml under GPL-2.0. By Ryan Miller (Skyop), Henning S. (D-JSB) and Daniel M., with contributions by Zbyszek, SP-LEC, 07-BUT, Roland Haeder, Robert Maheu and Thomas Ito-Haigh. Changed on 28 December 2026 by the makers of the game: brought to the span and the stance of the real aircraft, turned into glTF in three levels of detail, windows closed and painted, doors and gear made to move, paint laid out again. This file and the pictures beside it are free software: you may pass them on and change them under the GNU General Public License, version 2, https://www.gnu.org/licenses/old-licenses/gpl-2.0.html. They come WITHOUT ANY WARRANTY, without even the implied warranty of merchantability or fitness for a particular purpose. Airline names and logos belong to their owners, who have nothing to do with this game."
eng=lambda z:{'fan':{'at':[[2.275,3.635]],'r':.665,'hub':.18,'tip':round(z-.2,2),'face':round(z-.02,2),'cut':[round(z-.3,2),round(z+.22,2)],'blades':28,'rpm':7400,'look':'titanium'},'reverse':{'kind':'sleeve','from':round(z+.78,2),'to':round(z+1.56,2),'by':.42}}
ENG=dict(crj9=eng(8.26),crjx=eng(9.61))
WING=dict(crj9=dict(flaps=[dict(x=[1.45,4.84],top=[1.89,2.09],under=[1.56,1.74],turn=45),dict(x=[4.84,8.41],top=[2.12,3.3],under=[1.86,3.0],turn=45)],slats=[dict(x=[2.02,11.43],deep=[.62,.33],turn=25)],
    spoilers=[dict(x=[1.87,4.65],front=[1.61,1.76],n=2,turn=45),dict(x=[5.32,7.07],front=[2.01,2.64],n=2,turn=50)]),crjx=dict(like='crj9',z=.15,slats=[dict(x=[2.02,12.28],deep=[.62,.33],turn=25)]))
one=lambda o: json.dumps(o,ensure_ascii=False,separators=(',',':'))
M=json.load(open(A+'meta.json')); pm=json.load(open(page+'/meta.json')); L=json.load(open(A+'lights.json')); pl=json.load(open(page+'/lights.json'))
def row(f,T,v): # engines.json and wings.json are written by hand, one line for each type
    p=A+f+'.json'; s=open(p).read().rstrip(); J=json.loads(s); new='"%s":%s'%(T,one(v))
    if T in J: s='\n'.join(new+(',' if l.rstrip().endswith(',') else '') if l.startswith('"%s":'%T) else l for l in s.split('\n'))
    else: assert s.endswith('}'); s=s[:-1].rstrip()+',\n'+new+'\n}'
    json.loads(s); open(p,'w').write(s+'\n')
for T,n in NAMES.items():
    os.makedirs(A+T,exist_ok=True); d=json.load(open(f'{page}/{T}/model.json')); d.pop('notice',None); open(f'{A}{T}/model.json','w').write(one({'notice':NOTICE%(n,n,n,n),**d})); shutil.copy(f'{page}/{T}/Default.webp',f'{A}{T}/Default.webp')
    M[T]={**pm[T],'paint':M.get(T,{}).get('paint',['Default'])}; L['types'][T]=pl['types'][T]; row('engines',T,ENG[T]); row('wings',T,WING[T]); print('in the game:',T,{k:v for k,v in M[T].items() if k in('len','span','height','kb','tri')})
open(A+'meta.json','w').write(one(M)); open(A+'lights.json','w').write(one(L))
