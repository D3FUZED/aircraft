# usage: into.py <page folder> <game folder>: puts the Il-76 into the game's folder: the shape with its notice, the white picture, and its entries in meta.json, lights.json, engines.json and wings.json. Run it after every all.sh
import json,sys,os,shutil
page,game=sys.argv[1:3]; A=game+'/assets/aircraft/'; T='il76'
NOTICE="Ilyushin Il-76TD, for the game Mind the Wings. A changed version of a free model by the FlightGear community. Made from: sourceforge.net/p/flightgear/fgaddon, trunk/Aircraft/IL-76, revision 22033: Models/il76.ac, il76.xml and texture.png, all under GPL-2.0. By Emmanuel Baranger. Changed on 28 December 2026 by the makers of the game: made 0.3 percent longer, the hold, its floor and the floor of the ramp built anew, wheels turned anew, doors that open, painted anew, turned into glTF in three levels of detail."
# The buckets behind each engine swing out to the left and right, as in the source. The blades, the vanes in front of them and the width of the fan are in the handbook of the D-30KU and D-30KP (Lozitsky and others, 1988). The turns a minute are an estimate.
ENG={'fan':{'at':[[6.398,4.208],[10.754,3.951,2.057]],'r':.724,'hub':.255,'tip':-11.5,'face':-10.76,'cut':[-10.7,-10.5],'blades':31,'rpm':4800,'look':'steel','spinner':'fixed'},'reverse':{'kind':'buckets','from':-5.6}}
# Four airbrakes and four spoilers on each side, flaps in two parts, a slat over the whole length
WING=dict(flaps=[dict(x=[2.42,11.42],top=[-.72,.64],under=[-1.25,.42],turn=43),dict(x=[11.46,18.3],top=[.66,2.98],under=[.44,2.8],turn=41)],slats=[dict(x=[3.45,24.4],deep=[.86,.3],turn=22)],spoilers=[dict(x=[4.08,11.42],front=[-1.46,-.13],n=4,turn=40),dict(x=[11.46,18.35],front=[-.12,2.5],n=4,turn=20)],over=4.4)
# The buckets come as parts of the shape. All reverse thrust of an aircraft is one number: the places in it are those of `PLACES` in src/client/view/engines/cut.ts
PLACES=[(0,10/32),(11/32,21/32),(22/32,1)]
def buckets(m):
    e=['RI','RO','LI','LO'].index(m['name'][1:3]); out=[]
    for st in m['steps']:
        v=[]
        for k,(a,b) in enumerate(PLACES):
            dead=(k==1 and e==0) or (k==2 and e==2); v+=[[round(a+(b-a)*u,5),0 if dead else w] for u,w in st['v']]
        out.append({**st,'v':v})
    return {'name':'reverse '+m['name'][1:],'door':'reverse','ch':'X','lin':1,'steps':out}
one=lambda o: json.dumps(o,ensure_ascii=False,separators=(',',':'))
M=json.load(open(A+'meta.json')); pm=json.load(open(page+'/meta.json')); L=json.load(open(A+'lights.json')); pl=json.load(open(page+'/lights.json'))
def row(f,T,v): # engines.json and wings.json are written by hand, one line for each type
    p=A+f+'.json'; s=open(p).read().rstrip(); J=json.loads(s); new='"%s":%s'%(T,one(v))
    if T in J: s='\n'.join(new+(',' if l.rstrip().endswith(',') else '') if l.startswith('"%s":'%T) else l for l in s.split('\n'))
    else: assert s.endswith('}'); s=s[:-1].rstrip()+',\n'+new+'\n}'
    json.loads(s); open(p,'w').write(s+'\n')
os.makedirs(A+T,exist_ok=True); d=json.load(open(f'{page}/{T}/model.json')); d.pop('notice',None); open(f'{A}{T}/model.json','w').write(one({'notice':NOTICE,**d})); shutil.copy(f'{page}/{T}/Default.webp',f'{A}{T}/Default.webp')
pm[T]['doors']=[d for d in pm[T]['doors'] if d['name'][0]!='X']; pm[T]['moves']=[buckets(m) if m['name'][0]=='X' else m for m in pm[T]['moves']]; M[T]={**pm[T],'paint':M.get(T,{}).get('paint',['Default'])}; L['types'][T]=pl['types'][T]; row('engines',T,ENG); row('wings',T,WING); print('in the game:',T,{k:v for k,v in M[T].items() if k in('len','span','height','kb','tri')})
open(A+'meta.json','w').write(one(M)); open(A+'lights.json','w').write(one(L))
