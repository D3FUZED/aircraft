# names.py [type ...]: where the game writes a nickname on the aircraft in our own paint (airlines/Own.json), and how large. Without a type: on all of its types.
# Writes assets/aircraft/names.json, which assets/aircraft/names.js reads. Checks that there is skin everywhere under a name, and that nobody's window lies there.
import sys,json,numpy as np
import geom,kit,sister
FILE=geom.A+'/names.json'; OWN=json.load(open(geom.H+'/airlines/Own.json')); PLACE=OWN['name'] # x: where it begins, v: how far its middle is above the row of windows, h: how high its capitals are, w: how long it may be. All in metres of an A320
def place(t):
    p={**PLACE,**PLACE.get('types',{}).get(t,{})}; a=kit.Aircraft(t); F=a.F; k=a.k; slope=(geom.WIN.get(t) or {}).get('k',geom.SLOPE.get(t,0)); r=lambda v:round(float(v),4)
    at={'z':r(a.x(p['x'])),'y':r(F['win']),'k':r(slope),'mid':r(a.yc),'r':r(F['R']),'v':r(p['v']*k),'h':r(p['h']*k),'w':r(p['w']*k)}
    H=F['fintop']-F['crown']; at['side']={'nose':r(F['nose']),'len':r(F['L']),'y':r(F['win']),'belly':r(F['belly']),'crown':r(F['crown']),'root':r(F['finroot']),'top':r(F['fintop']),'lean':r((np.polyval(F['le'],F['fintop'])-F['finroot'])/H),'k':r(k),'slope':r(slope),'r':r(F['R']),'tight':r(min(1,(F['finroot']-at['z']-at['w'])/(8.6*k)))} # what assets/aircraft/own.js draws on: the front of the fin, how far it leans back for each metre of its height, and how much of the 8.6 m of an A320 that the bands need is free between the name and the fin
    d=a.P[:,2]-at['z']; up=a.arc-at['v']; hi=at['h']; round_=abs(np.hypot(a.P[:,0],a.P[:,1]-slope*a.P[:,2]-a.yc)/F['R']-1)<.2; room=(a.cls==geom.BODY)&round_&(d>0)&(d<at['w'])&(up>-hi*.78)&(up<hi*.8); bad=[]
    for side,n in ((-1,'left'),(1,'right')):
        m=room&(a.side==side); g=np.zeros((int(at['w']/.1),int(hi*1.58/.1)),bool); i=(d[m]/.1).astype(int).clip(0,g.shape[0]-1); j=((up[m]+hi*.78)/.1).astype(int).clip(0,g.shape[1]-1); g[i,j]=True; bad+=[f'{n} {round(100*(1-g.mean()))}% without skin'] if g.mean()<.995 else []
    return at,bad
if __name__=='__main__':
    try: old=json.load(open(FILE))['types']
    except FileNotFoundError: old={}
    types=sys.argv[1:] or [x for t in OWN['on'] for x in (t,*sister.of(t))]; new={} if not sys.argv[1:] else old
    for t in types: new[t],bad=place(t); print(t,new[t],*bad,flush=True)
    for t in [*new]: new.update({x:new[t] for x,m in geom.META.items() if m.get('sheet')==t and x not in sister.of(t) and 'Own' in m['paint']}) # an A330neo has its name where the A330 has it
    open(FILE,'w').write('{ "types": {\n'+',\n'.join(f'{json.dumps(t)}: {json.dumps(new[t])}' for t in sorted(new))+'\n} }\n')
