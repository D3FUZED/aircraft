# usage: into.py <page folder> <game folder>: puts the DHC-8-100 into the game's folder: shape with its notice, white picture, and its entries in meta.json, lights.json, engines.json and wings.json. Run it after every all.sh and lamps.py
import json,sys,os,shutil
page,game=sys.argv[1:3]; A=game+'/assets/aircraft/'; T='dh8a'
NOTICE="De Havilland Canada DHC-8-100, for the game Mind the Wings. A changed version of a free model by the FlightGear community. Made from: sourceforge.net/p/flightgear/fgaddon, trunk/Aircraft/DHC-8, GPL-2.0: Models/DH8B.ac and DH8B.xml. By MaverickAlex, Florian K, Bea Wolf (D-ECHO) and Joshua Davidson (Octal450), with thanks in their own list to Thalass (C-THAL), Sven Seipp (D-SVEN), Jonathan Redpath (legoboyvdlp), rjrm, Andreas Spiekermann, icalder, Syd Adams, Patten and the CitationX team. Changed on 28 December 2026 by the makers of the game: brought to the height and the stance of the real aircraft, a new middle of the body with doors cut to size, new wheels, spinners, engine intakes and exhausts, glass, and rubber on the leading edges, the radars, cameras and aerials of two patrol aircraft added, turned into glTF in three levels of detail, doors and gear made to move, the picture drawn anew. This file and the pictures beside it are free software: you may pass them on and change them under the GNU General Public License, version 2, https://www.gnu.org/licenses/old-licenses/gpl-2.0.html. They come WITHOUT ANY WARRANTY, without even the implied warranty of merchantability or fitness for a particular purpose. Airline names and logos belong to their owners, who have nothing to do with this game."
WING=json.load(open(os.path.dirname(os.path.abspath(__file__))+'/wings.json')); MID=-json.load(open(page+'/meta.json'))[T]['nose'] # how far the middle of the aircraft is behind its nose: wings.json has its places behind the nose, the game wants them behind the middle
for k in('top','under','front'):
    for w in WING['flaps']+WING['spoilers']:
        if k in w: w[k]=[round(v-MID,3) for v in w[k]]
ENG={'prop':{'at':[[3.955,2.91]],'r':1.98,'hub':.28,'z':round(6.28-MID,3),'cut':[round(6.22-MID,3),round(6.34-MID,3)],'blades':4,'rpm':1200,'chord':[.20,.30,.36,.33,.22],'tips':1}} # Hamilton Standard 14SF-7: four blades, 3.96 m, 1,200 turns a minute, with the clock seen from behind. On these two the blades are black with yellow tips. Their middle stands 6.28 behind the nose (measured on photos)
one=lambda o: json.dumps(o,ensure_ascii=False,separators=(',',':'))
os.makedirs(A+T,exist_ok=True); d=json.load(open(f'{page}/{T}/model.json')); d.pop('notice',None); open(f'{A}{T}/model.json','w').write(one({'notice':NOTICE,**d})); shutil.copy(f'{page}/{T}/Default.webp',f'{A}{T}/Default.webp')
M=json.load(open(A+'meta.json')); pm=json.load(open(page+'/meta.json')); M[T]={**pm[T],'paint':M.get(T,{}).get('paint',['Default'])}; open(A+'meta.json','w').write(one(M))
L=json.load(open(A+'lights.json')); L['types'][T]=json.load(open(page+'/lights.json'))['types'][T]; open(A+'lights.json','w').write(one(L))
for f,v in(('engines',ENG),('wings',WING)): # these two are written by hand, one line for each type
    p=A+f+'.json'; s=open(p).read().rstrip(); J=json.loads(s); new='"%s":%s'%(T,one(v))
    if T in J: s='\n'.join(new+(',' if l.rstrip().endswith(',') else '') if l.startswith('"%s":'%T) else l for l in s.split('\n'))
    else: assert s.endswith('}'); s=s[:-1].rstrip()+',\n'+new+'\n}'
    json.loads(s); open(p,'w').write(s+'\n')
print('in the game:',{k:v for k,v in M[T].items() if k in('len','span','height','kb','tri')})
