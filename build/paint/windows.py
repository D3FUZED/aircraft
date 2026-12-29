# windows.py <type> <height> [height of the upper deck] [put]: finds every cabin window in the white picture of a type, so that they glow at night (src/client/view/cabin.ts).
# winrow.py finds the height. Prints the entry for assets/aircraft/windows.json, and with `put` writes it there.
import sys,json,numpy as np
from PIL import Image
import geom
def row(t,y): # [right side, left side], each: height, half the height, half the width, places along the body
    g=geom.build(t); dark=np.asarray(Image.open(f'{geom.A}/{geom.sheet(t)}/Default.webp').convert('RGB')).astype('f4').min(2)[g['ys']//geom.SS,g['xs']//geom.SS]; dark=np.clip((200-dark)/160,0,1); out=[]
    for s in (1,-1):
        P=g['P']; m=(g['cls']==geom.BODY)&(np.abs(g['N'][:,0])>.5)&(np.sign(P[:,0])==s)&(np.abs(P[:,1]-y)<.5); p,d=P[m],dark[m]; st=np.arange(geom.META[t]['nose'],geom.META[t]['tail'],.02)
        h=np.histogram(p[:,2],st,weights=d)[0]/np.maximum(1,np.histogram(p[:,2],st)[0]); on=np.r_[0,(h>.12).astype(int),0]; e=np.flatnonzero(np.diff(on)); W=[]
        for a,b in zip(st[e[::2]],st[e[1::2]]):
            q=(p[:,2]>=a)&(p[:,2]<b); w=d[q]; c=(p[q,1]*w).sum()/w.sum(); W.append([(a+b)/2,b-a,c,np.sqrt(((p[q,1]-c)**2*w).sum()/w.sum()*3)])
        W=np.array(W); f=W[np.abs(W[:,1]-np.median(W[:,1]))<.05]; c,hh,wd=np.median(f[:,2]),np.median(f[:,3]),np.median(f[:,1]) # the usual window
        W=W[(np.abs(W[:,2]-c)<hh)&(W[:,3]<hh*1.2)&(W[:,3]>hh*.5)&(W[:,1]<wd*1.6)]; z=[] # those of doors sit elsewhere or are taller, and a blind that is half down makes one shorter
        for w in W:
            if not z or w[0]-z[-1]>wd*1.3: z.append(float(w[0]))
        out.append((c,hh,wd/2,[round(v,2) for v in z]))
    return out
if __name__=='__main__':
    t=sys.argv[1]; put='put' in sys.argv; r=[row(t,float(y)) for y in sys.argv[2:] if y!='put']; n=lambda v,k=3:round(float(v),k)
    e={'y':n(r[0][0][0]),'k':(geom.WIN.get(t) or {}).get('k',geom.SLOPE.get(t,0)),'h':n(r[0][0][1],2),'w':n(r[0][0][2],2),'z':[s[3] for s in r[0]]}; left=[n(a[1][0]-a[0][0]) for a in r]
    if len(r)>1: e['up']={'y':n(r[1][0][0]),'z':[s[3] for s in r[1]],'left':n(np.mean(left))}
    else: e['y']=n((r[0][0][0]+r[0][1][0])/2)
    if (old:=(geom.WIN.get(t) or {}).get('round')): e['round']=old # how round they are is measured by hand: 2 for an ellipse, 3.5 for most when it isn't there
    print(t,json.dumps(e)); print([[len(s[3]) for s in a] for a in r],'windows; the left side is higher by',left)
    if put: f=geom.A+'/windows.json'; W=json.load(open(f)); W[t]=e; open(f,'w').write(json.dumps(dict(sorted(W.items())),separators=(',',':')))
