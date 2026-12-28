# lamps of the A220. usage: place.py <lights.json to add them to>
import sys,os,json; H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H); sys.path.insert(0,os.path.join(H,'..','..','..'))
import shutil
from shape import *
import re
src=open(os.path.join(H,'..','..','..','lights','place.py')).read(); a=src.index('def unit(v)'); b=src.index('T={}\n'); exec(src[a:b].replace('HAL="warm"; SH={}','HAL="warm"; SH={}')) if 0 else None
r3=lambda v:[round(float(x),3)+0. for x in v]; exec(src[a:b]); T={}
for t,zb in (('bcs1',0.),('bcs3',-1.867)):
    g=Rig(t); s=g.s; lc='cool'; root=s.lead(s.R+.35); print(t,'R',round(s.R,2),'crown',round(s.crown,2),'span',round(s.span,2),'root',root.round(2),'z',round(s.z0,2),round(s.z1,2))
    top=root[2]-.25+0.; bot=root[2]+1.6 # the two red ones: above and under the front of the wing
    g.beacons([0,s.roof(top),top],[0,s.belly(bot),bot],'red')
    ys=np.arange(4.3,5.5,.02); nv=s.lead(16.27,ys); st=s.lead(16.10,ys); tr=s.trail(s.span-.35); print(' glass in the tip',nv.round(2),'trail',tr.round(2)) # the model has the glass of both at 16.27 m
    g.tips(nv,st,src='model',aft=tr); tt=s.tailtip(); g.tail(tt,nav=0)
    yl=1.87+(.08 if t=='bcs3' else 0); g.both('landing',s.lead(1.42,[yl]),FWD,24,lc,'model'); g.both('turnoff',s.lead(1.30,[yl]),unit([.55,-.12,-.83]),36,lc,'model') # behind the glass in the front of the fairing under the wing
    nose(g,'landing',[-.15,.15],1.62,FWD,24,lc); nose(g,'taxi',[-.15,.15],1.32,TAX,34,lc)
    g.scan(1.5,1.0,c=lc); g.logo(2.6,.4,c=lc); T[t]=g.done('a320neo'); print({k:v for k,v in g.dist.items()})
    for l in T[t]['lamps']: print('  ',l['k'],l['p'],l['c'])
J=json.load(open(sys.argv[1])); J['types'].update(T); json.dump(J,open(sys.argv[1],'w'),separators=(',',':'))
