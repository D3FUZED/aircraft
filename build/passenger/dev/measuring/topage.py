# topage.py <type> "<name>" [paint ...]: tells the test page ../p4 about a new type, so that views.sh, one.sh and shot.js can show it
import sys,json,re
t,n,*l=sys.argv[1:]; l=l or ['Default']; p='../p4/app.js'; s=open(p).read()
if f' {t}: ' not in s.split('\n')[6]:
    s=s.replace("const NAMES = {",f"const NAMES = {{ {t}: '{n}', ",1).replace("const LIV = {",f"const LIV = {{ {t}: {json.dumps(l)}, ",1)
else: s=re.sub(r"(const LIV = \{.*?\b%s: )\[[^\]]*\]"%t,lambda m:m[1]+json.dumps(l),s,count=1)
open(p,'w').write(s); L=json.load(open('../p4/lights.json'))
if t not in L['types']: L['types'][t]=dict(flash='atr',fin=[0,0,0,10000],lamps=[]); json.dump(L,open('../p4/lights.json','w'),separators=(',',':'))
