# fix.py <game folder> <type ...>: what the builders' into.py leave to the game. Run by install.sh after them, every time.
# 1. `below` in wings.json: the game finds out itself which engines hang behind the wing (view/wings/file.ts), so nothing about that stays in the file.
# 2. The cabin windows that glow at night, for whoever brings no entry of its own for windows.json: measured on the finished picture (windows.ts).
import json,subprocess,sys,os
import numpy as np
from PIL import Image
GAME,TYPES=sys.argv[1],sys.argv[2:]; HERE=os.path.dirname(os.path.abspath(__file__)); A=GAME+'/assets/aircraft/'
ROW={'e35l':2.75,'pc12':2.2,'b190':2.25,'dh8a':2.13,'cl60':2.65,'pc24':2.29} # about how high the row is
def one(d): return json.dumps(d,separators=(',',':'),ensure_ascii=False)
lines=open(A+'wings.json').read().split('\n'); out=[]
for l in lines:
    for t in TYPES:
        if l.lstrip().startswith(f'"{t}"') and '"below"' in l:
            k,v=l.split(':',1); end=',' if v.rstrip().endswith(',') else ''; d=json.loads(v.rstrip().rstrip(',')); d.pop('below',None); l=k+':'+one(d)+end
    out.append(l)
open(A+'wings.json','w').write('\n'.join(out)); json.load(open(A+'wings.json'))
for t in TYPES:
    if 'windows.json' in open(f'{HERE}/../{t}/into.py').read(): continue
    grey=f'{HERE}/{t}.grey'; im=Image.open(f'{A}{t}/Default.webp').convert('RGB'); assert im.size==(2048,1024),im.size; np.asarray(im).max(2).tofile(grey)
    r=subprocess.run(['node',HERE+'/windows.ts',GAME,t,grey,str(ROW[t])],capture_output=True,text=True)
    if r.returncode: r=subprocess.run(['node',HERE+'/windows-light.ts',GAME,t,grey,str(ROW[t])],capture_output=True,text=True) # brighter glass
    if r.returncode: sys.exit(f'{t}: no windows found\n{r.stderr}')
    e=json.loads(r.stdout.strip().split('\n')[-1]); W=json.load(open(A+'windows.json')); W[t]=e; open(A+'windows.json','w').write(one(dict(sorted(W.items())))); print(t,'windows',[len(s) for s in e['z']],'at',e['y'],'k',e['k'])
# 3. Says which entries the game doesn't know. Then the shape needs a change of the game's code too, which its builder made.
import re
def keys(d): return set().union(*[{k}|keys(v) for k,v in d.items()]) if isinstance(d,dict) else set().union(set(),*[keys(v) for v in d]) if isinstance(d,list) else set()
for f in ('engines','wings'):
    have=json.load(open(f'{A}{f}.json')); code=open(f'{GAME}/src/client/view/{f}/file.ts').read()
    for t in TYPES:
        new=sorted(k for k in keys(have.get(t,{})) if not re.search(r'\b%s\??:'%re.escape(k),code))
        if new: print(f'{t}: the game does not know {", ".join(new)} in {f}.json yet: merge what its builder changed in src/client/view/{f}')
# 4. What the pictures don't tell: how round a window is (2 = an ellipse, measured on the finished picture), the window in the PC-12's cargo door, whose two skins hide it
# from windows.ts, and how high the fin stands on the fuselage, for lamps under a high tailplane (`fin[4]` in lights.json). src/client/view/night.test.ts measures them.
ROUND={'pc12':2.4,'b190':2,'pc24':3.4,'cl60':3.2,'e35l':3.1}; FOOT={'pc12':2.7,'e35l':3.9}
W=json.load(open(A+'windows.json')); raw=open(A+'lights.json').read()
for t in TYPES:
    if t in ROUND and t in W: e=W[t]; W[t]={'y':e['y'],'round':ROUND[t],**{k:v for k,v in e.items() if k not in('y','round')}}
    if t=='pc12' and all(abs(z-.34)>.2 for z in W[t]['z'][1]): W[t]['z'][1].append(.34)
    if t=='b190': W[t]['z']=[[z for z in s if z>-5] for s in W[t]['z']] # the one before the door is a cockpit window
    if t in FOOT:
        m=re.search(r'"%s":\{[^{}]*?"fin":\[([^\]]*)\]'%t,raw)
        if m and m.group(1).count(',')==3: raw=raw[:m.end(1)]+f',{FOOT[t]}'+raw[m.end(1):]
open(A+'windows.json','w').write(one(W)); json.loads(raw); open(A+'lights.json','w').write(raw)
