# usage: into.py <page folder> <game folder>: puts the L-410 into the game's folder: shape with its notice, white picture, and its entries in meta.json, lights.json, engines.json and wings.json. Run it after every all.sh
import json,sys,os,shutil
page,game=sys.argv[1:3]; A=game+'/assets/aircraft/'; T='l410'
NOTICE="Let L-410 UVP-E20, for the game Mind the Wings. A changed version of a free model by the FlightGear community. Made from: sourceforge.net/p/flightgear/fgaddon, trunk/Aircraft/Let-L410, revision 22033, GPL-2.0: Models/l410.ac, l410.xml, texture.png and Propeller/propeller.ac. By Jiri and Jiri Javurek and Emmanuel Baranger (shape), Skydive (pictures). Changed on 28 December 2026 by the makers of the game: brought to the span of the real aircraft, tanks added at the wing tips, turned into glTF in three levels of detail, windows closed and painted, doors and gear made to move, airline removed from the paint, paint laid out again. This file and the pictures beside it are free software: you may pass them on and change them under the GNU General Public License, version 2, https://www.gnu.org/licenses/old-licenses/gpl-2.0.html. They come WITHOUT ANY WARRANTY, without even the implied warranty of merchantability or fitness for a particular purpose. Airline names and logos belong to their owners, who have nothing to do with this game."
def lamp(k,p,d,a,c,src='model',**x): return dict(k=k,p=p,d=d,a=a,c=c,src=src,**x)
both=lambda k,p,d,a,c,src='model': [lamp(k,[s*p[0],p[1],p[2]],[s*d[0],d[1],d[2]],a,c if isinstance(c,str) else c[s<0],src) for s in(1,-1)]
LAMPS=[lamp('beacon',[0,5.83,6.62],[0,1,0],98,'red','placed'),lamp('beacon',[0,.60,-2.6],[0,-1,0],98,'red','placed'),
 *both('nav',[9.985,3.26,-1.55],[.769,0,-.639],62,('green','red'),'placed'),*both('strobe',[9.985,3.26,-1.35],[.751,0,-.661],112,'white','placed'),lamp('nav',[0,2.47,6.09],[0,0,1],70,'white'),
 *both('landing',[.34,1.06,-6.98],[0,-.08,-.997],26,'warm'),*both('taxi',[.14,1.05,-7.14],[0,-.129,-.992],34,'warm')]
ENG={'prop':{'at':[[2.328,2.587]],'r':1.15,'hub':.24,'z':-3.605,'cut':[-3.7,-3.55],'blades':5,'rpm':1950,'chord':[.13,.19,.21,.19,.12]}}
WING=json.load(open(os.path.dirname(os.path.abspath(__file__))+'/wings.json'))
one=lambda o: json.dumps(o,ensure_ascii=False,separators=(',',':'))
os.makedirs(A+T,exist_ok=True); d=json.load(open(f'{page}/{T}/model.json')); d.pop('notice',None); open(f'{A}{T}/model.json','w').write(one({'notice':NOTICE,**d})); shutil.copy(f'{page}/{T}/Default.webp',f'{A}{T}/Default.webp')
M=json.load(open(A+'meta.json')); pm=json.load(open(page+'/meta.json')); M[T]={**pm[T],'paint':M.get(T,{}).get('paint',['Default'])}; open(A+'meta.json','w').write(one(M))
L=json.load(open(A+'lights.json')); L['types'][T]=dict(flash='atr',fin=[0,0,0,10000],lamps=LAMPS); open(A+'lights.json','w').write(one(L))
for f,v in(('engines',ENG),('wings',WING)): # these two are written by hand, one line for each type
    p=A+f+'.json'; s=open(p).read().rstrip(); J=json.loads(s); new='"%s":%s'%(T,one(v))
    if T in J: s='\n'.join(new+(',' if l.rstrip().endswith(',') else '') if l.startswith('"%s":'%T) else l for l in s.split('\n'))
    else: assert s.endswith('}'); s=s[:-1].rstrip()+',\n'+new+'\n}'
    json.loads(s); open(p,'w').write(s+'\n')
print('in the game:',{k:v for k,v in M[T].items() if k in('len','span','height','kb','tri')})
