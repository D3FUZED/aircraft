# source coordinates (FlightGear: x back, y right, z up) -> page coordinates (x right, y up, z back), per type
import sys,os,json,re,io,contextlib
import numpy as np
H5=os.path.dirname(os.path.abspath(__file__)); W=os.path.join(os.path.dirname(H5),'work'); sys.path.insert(0,os.path.join(os.path.dirname(H5),'w4')); sys.path.insert(0,W)
from acn import parse
FG='/work/originals/flightgear/fgdata/AI/Aircraft/'
CFG=json.load(open(W+'/types.json'))
TRAFFIC=dict(b739='739/Models/73J.ac 739/Lights/739',a320='A320/Models/A320.ac A320/Lights/A320',a321='A321/Models/A321.ac A321/Lights/A321',e175='E70/Models/ERJ175.ac E70/Lights/E75',e190='E90/Models/E90.ac E90/Lights/E90',b763='767/Models/763.ac 767/Lights/763',b788='787/Models/788.ac 787/Lights/788',b789='787/Models/789.ac 787/Lights/789',a332='A332/Models/A332.ac A332/Lights/332',a333='A333/Models/A333.ac A333/Lights/333',a359='A350/Models/359.ac A350/Lights/359',b77w='777/Models/77W.ac 777/Lights/77W',a388='A380/Models/388.ac A380/Lights/388',at76='AT7/Models/AT7.ac AT7/Lights/AT7')
FULL=['b737','b738','b38m','b39m','a20n','a21n','b78x']
REAL=dict(b737=12.5,b738=12.5,b38m=12.3,b39m=12.3,a20n=11.76,a21n=11.76,b78x=17.02)
def ac(p):
    with contextlib.redirect_stdout(io.StringIO()): return parse(p)[0]
def full(t):
    C=CFG['types'][t]; g=lambda k:re.compile(C.get(k) or CFG['default'].get(k,'$^')); DROP,GEAR=g('drop'),g('gear')
    def cutx(x,z):
        if 'cut' not in C: return x
        a,b=C['cut']; return x+float(np.interp(0,a,b)) if abs(z)>2.6 and x<12 else float(np.interp(x,a,b))
    sx=C.get('scaleLength',1); X=[];Y=[];G=[]
    for b in C['bodies']:
        off=b.get('offset',[0,0,0]); keep=re.compile(b.get('only','.')); bs=re.compile(b.get('skip','$^')); lp=b.get('leap')
        for o in ac(CFG['root']+b['file']):
            n=o['name']
            if bs.search(n) or lp or DROP.search(n) or not keep.search(n) or re.search(C.get('skip','$^'),n): continue
            tx=o['tex'].split('/')[-1]
            if tx and tx not in CFG['texColours'] and tx not in C['textures'] and not re.search(C.get('asglass','$^'),n): continue
            ids=sorted({x[0] for f,m,s in o['S'] if not f&15 and len(s)>2 for x in s}); v=[o['V'][i] for i in ids]
            if not v: continue
            gear=GEAR.search(n) and not any(re.search(d['parts'],n) for d in C.get('doors',{}).values())
            X+=[cutx(p[0]+off[0],p[2]+off[2])*sx for p in v]; (G if gear else Y).extend(p[1]+off[1] for p in v)
    mid=(min(X)+max(X))/2; y0=min(G or Y); d=max(0,min(.6,max(Y)-y0-REAL[t]))
    return (lambda p: np.array([p[1],p[2]-y0-d,cutx(p[0],p[1])*sx-mid])), dict(mid=mid,ground=y0,settle=d,length=max(X)-min(X))
def traffic(t):
    a,l=TRAFFIC[t].split(); V=np.array([v for o in ac(FG+a) for v in o['V']]); mid=(V[:,0].min()+V[:,0].max())/2; y0=V[:,1].min()
    x=open(FG+l+'-NavLights.xml',encoding='latin-1').read(); L={}
    for m in re.finditer(r'<name>([\w-]+)</name>\s*<path>[^<]*</path>\s*<offsets>(.*?)</offsets>',x,re.S):
        L[m[1]]=[float(re.search(r'<%s-m>\s*([-\d.]+)'%k,m[2])[1]) for k in 'xyz']
    return (lambda p: np.array([p[1],p[2]-y0,p[0]-mid])), dict(mid=mid,ground=y0,length=np.ptp(V[:,0])),L
def mesh(t,old=False):
    r={}; D=H5+('/mesh_old/' if old else '/mesh/')
    if os.path.exists(f'{D}{t}.move.P'): # new models: one mesh of moving parts, put in its parked pose
        import moves; MV=json.load(open(D+'moves.json'))[t]; P=np.fromfile(f'{D}{t}.move.P','f4').reshape(-1,3).astype(float); I=np.fromfile(f'{D}{t}.move.I','u4').reshape(-1,3).astype(int); T=np.fromfile(f'{D}{t}.move.T','u1')
        for i,p in enumerate(MV): M=moves.mat(p['steps'],0); q=T==i; P[q]=P[q]@M[:3,:3].T+M[:3,3]
        G=np.array([p['ch']=='G' for p in MV]); g=G[T[I[:,0]]]; r['gear']=(P,I[g]); r['door']=(P,I[~g]); r['body']=(np.fromfile(f'{D}{t}.body.P','f4').reshape(-1,3).astype(float),np.fromfile(f'{D}{t}.body.I','u4').reshape(-1,3).astype(int)); return r
    for k in ('body','gear','door','prop'):
        f=f'{D}{t}.{k}'
        if os.path.exists(f+'.P'): r[k]=(np.fromfile(f+'.P','f4').reshape(-1,3).astype(float),np.fromfile(f+'.I','u4').reshape(-1,3).astype(int))
    return r
