# game.py: the entries of this aircraft for the game's engines.json and wings.json, out of shape.json, in model axes (z = metres behind the nose minus half the length). The same file in dev/b74f and dev/b48f.
import json,os,numpy as np; H=os.path.dirname(os.path.abspath(__file__)); T=os.path.basename(H); F=T=='b48f'; S=json.load(open(H+'/shape.json')); mid=S['len']/2
ip=lambda t,y:float(np.interp(y,t[0],t[1]))+(0 if t[0][0]<=y<=t[0][-1] else (y-t[0][0])*(t[1][1]-t[1][0])/(t[0][1]-t[0][0]) if y<t[0][0] else (y-t[0][-1])*(t[1][-1]-t[1][-2])/(t[0][-1]-t[0][-2]))
at=lambda y,c:round(ip(S['le'],y)+(ip(S['te'],y)-ip(S['le'],y))*c-mid,2)
(y1,c1,f1),(y2,c2,f2)=S['eng']; R=max(q[1] for q in S['cowl']); fx=f1-mid
fan=dict(at=[[y1,round(c1+R,3)],[y2,round(c2+R,3),round(f2-f1,2)]])
if F: fan.update(r=1.33,hub=.36,tip=round(fx+.45,2),face=round(fx+1.05,2),cut=[round(fx+.42,2),round(fx+1.30,2)],blades=18,rpm=2700,look='black'); rev=dict(kind='sleeve',**{'from':round(fx+3.0,2)},by=.75,core=1.2)
else: fan.update(r=1.18,hub=.33,tip=round(fx+.52,2),face=round(fx+.95,2),cut=[round(fx+.49,2),round(fx+1.20,2)],blades=38,rpm=3280,look='steel'); rev=dict(kind='sleeve',**{'from':round(fx+2.62,2)},by=.6,core=1.07)
json.dump({T:dict(fan=fan,reverse=rev)},open(H+'/engines.json','w'))
P=S['flaps']; fl=[]; sp=[]
for (a,b,r0,r1),(d0,d1),t in zip(P['flap'],P['flapdeep'],(34,34)): fl.append(dict(x=[a,b],top=[at(a,r0),at(b,r1)],under=[round(at(a,r0)-d0,2),round(at(b,r1)-d1,2)],turn=t)) # under the inner end is the slot of the wing leg
for (a,b,n),t in zip(P['spoiler'],(45,45)): sp.append(dict(x=[a,b],front=[at(a,.63),at(b,.63)],n=n,turn=t))
sl=[dict(x=[a,b],deep=[d0,d1],turn=26) for (a,b),(d0,d1) in zip(P['slat'],((1.05,.85),(.8,.65),(.6,.4)))]
json.dump({T:dict(flaps=fl,slats=sl,spoilers=sp)},open(H+'/wings.json','w'))
print(open(H+'/engines.json').read()); print(open(H+'/wings.json').read())
