# lamps of the Cessna 208B -> p4/lights.json (only the entry c208). Positions of the source: fgdata Cessna208-ai.xml (nav, strobe, beacon, landing); tail light placed by hand
import json,os; P='/work/p4/lights.json'
SX=12.68/12.604; mid=(6.343-6.328)/2; pg=lambda x,y,z:[round(y,3),round(z+1.38,3),round(x*SX-mid,3)]; L=[]
L.append(dict(k='beacon',p=pg(5.596,0,3.24),d=[0.,1.,0.],a=98,c='red',src='model'))
for s,c in((1,'green'),(-1,'red')): L.append(dict(k='nav',p=pg(-1.36,s*7.935,1.505),d=[s*.769,0.,-.639],a=62,c=c,src='model'))
for s in(1,-1): L.append(dict(k='strobe',p=pg(-1.325,s*7.94,1.505),d=[s*.751,0.,-.661],a=112,c='white',src='model'))
L.append(dict(k='nav',p=pg(6.25,0,.70),d=[0.,0.,1.],a=70,c='white',src='placed'))
for k,y in(('landing',4.80),('taxi',4.609)):
    for s in(1,-1): L.append(dict(k=k,p=pg(-2.06,s*y,1.31),d=[0.,-.13,-.992],a=26 if k=='landing' else 34,c='warm',src='model'))
j=json.load(open(P)); n=len(j['types']); j['types']['c208']=dict(flash='atr',fin=[0.,0.,0.,10000.],lamps=L); open(P+'.c208','w').write(json.dumps(j)); os.replace(P+'.c208',P); print(n,len(j['types']),json.dumps(j['types']['c208'])[:300])
