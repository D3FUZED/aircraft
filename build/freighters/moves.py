# FlightGear <animation> blocks -> moving parts. A part is a list of steps; the first step is the outermost one.
# step: {'k':'r'|'t','c':[centre],'a':[axis],'v':[[input,value],...]}  input = 0 (parked: gear down, door closed) .. 1 (gear up, door open). Degrees or metres.
import re,math
import numpy as np
num=lambda s:float(s.strip())
def tag(a,t):
    m=re.search(r'<%s(?:\s[^>]*)?>(.*?)</%s>'%(t,t),a,re.S); return m[1].strip() if m else None
def read(path):
    s=re.sub(r'<!--.*?-->','',open(path,encoding='latin-1').read(),flags=re.S); R=[]
    for a in re.findall(r'<animation(?:\s[^>]*)?>(.*?)</animation>',s,re.S):
        k=tag(a,'type'); nm=re.match(r'\s*<name>(.*?)</name>',a) or re.search(r'<name>(.*?)</name>',a)
        if nm and '<object-name>' in a: R.append(dict(k='group',name=nm[1].strip(),names=[n.strip() for n in re.findall(r'<object-name>(.*?)</object-name>',re.sub(r'<axis>.*?</axis>','',a,flags=re.S))],prop=''))
        if k not in('rotate','translate'): continue
        ax=tag(a,'axis') or ''; body=re.sub(r'<(axis|center|condition)(?:\s[^>]*)?>.*?</\1>','',a,flags=re.S)
        names=re.findall(r'<object-name>(.*?)</object-name>',body,re.S); prop=tag(body,'property') or ''
        ent=[(num(tag(e,'ind')),num(tag(e,'dep'))) for e in re.findall(r'<entry>(.*?)</entry>',tag(body,'interpolation') or '',re.S)]
        g=lambda t,d=None: num(tag(body,t)) if tag(body,t) else d
        P=[tag(ax,f'{q}{i}-m') for i in(1,2) for q in 'xyz']; c=tag(a,'center'); cen=None; axis=None; axobj=None
        if all(P): p=[num(x) for x in P]; axis=[p[3]-p[0],p[4]-p[1],p[5]-p[2]]; cen=[(p[0]+p[3])/2,(p[1]+p[4])/2,(p[2]+p[5])/2]
        elif tag(ax,'object-name'): axobj=tag(ax,'object-name')
        else: axis=[num(tag(ax,q) or '0') for q in 'xyz']
        if c: cen=[num(tag(c,q+'-m') or '0') for q in 'xyz']
        R.append(dict(k='r' if k=='rotate' else 't',names=[n.strip() for n in names],prop=prop,ent=sorted(ent),factor=g('factor',1.),offset=g('offset-deg',g('offset-m',0.)),lo=g('min-deg',g('min-m')),hi=g('max-deg',g('max-m')),start=g('starting-position-deg',g('starting-position-m',0.)),axis=axis,cen=cen or [0,0,0],axobj=axobj,file=path.split('/')[-1]))
    return R
def value(a,x):
    if a['ent']: v=float(np.interp(x,[e[0] for e in a['ent']],[e[1] for e in a['ent']]))
    else:
        v=x*a['factor']+a['offset']
        if a['lo'] is not None: v=max(v,a['lo'])
        if a['hi'] is not None: v=min(v,a['hi'])
    return v
def curve(pts,u): return float(np.interp(u,[p[0] for p in pts],[p[1] for p in pts]))
def rot(axis,deg):
    a=np.array(axis,float); a/=max(1e-12,np.linalg.norm(a)); t=math.radians(deg); c,s=math.cos(t),math.sin(t); x,y,z=a
    return np.array([[c+x*x*(1-c),x*y*(1-c)-z*s,x*z*(1-c)+y*s],[y*x*(1-c)+z*s,c+y*y*(1-c),y*z*(1-c)-x*s],[z*x*(1-c)-y*s,z*y*(1-c)+x*s,c+z*z*(1-c)]])
def mat(steps,u):
    M=np.eye(4)
    for s in steps:
        v=curve(s['v'],u); A=np.eye(4); c=np.array(s['c'],float); a=np.array(s['a'],float)
        if s['k']=='r': R=rot(a,v); A[:3,:3]=R; A[:3,3]=c-R@c
        else: A[:3,3]=a/max(1e-12,np.linalg.norm(a))*v
        M=M@A
    return M
def thin(v,tol): # keep only the corners of a curve
    out=[v[0]]; i=0
    while i<len(v)-1:
        j=i+1
        for k in range(i+2,len(v)):
            if all(abs(v[m][1]-(v[i][1]+(v[k][1]-v[i][1])*(v[m][0]-v[i][0])/(v[k][0]-v[i][0])))<tol for m in range(i+1,k)): j=k
            else: break
        out.append(v[j]); i=j
    return [[round(a,4),round(b,4)] for a,b in out]
def bound(anims,obj,binds,objs,where): # the steps that act on one object. where(point in FlightGear metres) -> page metres
    S=[]; seen=[]; path=list(dict.fromkeys(obj['path'])); grew=True
    while grew: # named groups hold objects; what moves the group moves the object, outside its own movement
        grew=False
        for a in anims:
            if a['k']=='group' and a['name'] not in path and set(a['names'])&set(path): path.insert(0,a['name']); grew=True
    for name in path:
        for a in anims:
            if a['k']=='group' or name not in a['names']: continue
            b=next((b for b in binds if re.search(b[0],a['prop'])),None)
            if not b: seen.append(a['prop']); continue
            U=np.unique(np.concatenate([np.linspace(0,1,81)]+[[p[0] for p in b[2]]])); base=value(a,b[3]) if len(b)>3 else 0.
            v=[[float(u),value(a,curve(b[2],u))-base] for u in U]
            if max(abs(x[1]) for x in v)<1e-4: continue
            ax,cen=a['axis'],a['cen']
            if a['axobj']:
                o=next((o for o in objs if o['name']==a['axobj']),None)
                if not o: print('no axis object',a['axobj']); continue
                p,q=[np.array(o['V'][i]) for i in (0,1)]; f=lambda w:np.array([w[0],-w[2],w[1]]); ax=f(q)-f(p); cen=(f(q)+f(p))/2
            S.append((b[1],dict(k=a['k'],c=[round(float(x),4) for x in where(cen)],a=[round(float(x),5) for x in (ax[1],ax[2],ax[0])],v=thin(v,.05 if a['k']=='r' else .002))))
    return S,seen
