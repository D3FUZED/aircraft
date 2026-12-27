# Alaska's waves on the engines and winglets of the 737-800 background aircraft (fgdata AI/Aircraft/738/Textures/AlaskaAirlines, GPL v2): the edges between the colours, column by column, made smooth -> cache/alaska_small.json (edge heights in sheet pixels at sheet columns)
import sys,os,json; H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H)
import numpy as np
from PIL import Image
C=np.array([(230,230,230),(177,215,138),(70,168,198),(15,123,182),(0,65,106),(160,170,180)],float) # from top to bottom
try: a=np.asarray(Image.open('/work/originals/flightgear/fgdata/AI/Aircraft/738/Textures/AlaskaAirlines/738-tex.png').convert('RGB')).astype(float)
except FileNotFoundError: a=None # only Alaska needs it: the other airlines can be drawn without that sheet
def edges(x,y0,y1):
    c=a[y0:y1,x]; d=np.abs(c[:,None]-C[None]).max(2); r=np.where(d.min(1)<9,d.argmin(1),-1); runs=[]
    for i,v in enumerate(r):
        if v<0: continue
        if runs and runs[-1][0]==v and runs[-1][2]==i-1: runs[-1][2]=i
        else: runs.append([v,i,i])
    b=[np.nan]*5
    for p,q in zip(runs[:-1],runs[1:]):
        if q[0]<=p[0] or q[1]-p[2]>4: continue
        m=c[p[2]+1:q[1]]; e=C[p[0]]-C[q[0]]; t=((m-C[q[0]])@e/(e@e)).clip(0,1).sum() if len(m) else 0
        for k in range(p[0],q[0]): b[k]=y0+p[2]+1+t
    return b
def grab(x0,x1,y0,y1): return np.array([edges(x,y0,y1) for x in range(x0,x1)])
def fits(X,B,kinks,deg): # per edge: smooth pieces between the kinks; beyond the ends the first and last piece go on straight
    R=[]
    for k in range(5):
        y=B[:,k]; r=[]; e=[a for a in kinks[k]]
        for (lo,hi),n in zip(zip(e[:-1],e[1:]),deg[k]):
            m=(X>=lo)&(X<=hi)&~np.isnan(y); q=(X[m]-lo)/(hi-lo); v=y[m]; ok=np.ones(len(v),bool)
            for _ in range(8): c=np.polyfit(q[ok],v[ok],n); d=np.abs(np.polyval(c,q)-v); ok=d<max(.3,3*np.median(d))
            print('  edge',k,lo,hi,'rest',round(float(d[ok].max()),2),int(ok.sum()),'of',len(ok)); r.append([lo,hi,[float(z) for z in c]])
        for a_,b_ in zip(r[:-1],r[1:]): u,v=np.polyval(a_[2],1),np.polyval(b_[2],0); w=(u+v)/2; a_[2][-2]+=w-u; b_[2][-1]+=w-v; b_[2][-2]-=w-v # the pieces meet
        R.append(r)
    return R
def val(R,x): # height of every edge at sheet columns x
    out=[]
    for r in R:
        y=np.zeros(np.shape(x))
        for j,(lo,hi,c) in enumerate(r):
            m=(x>=lo if j else np.ones(np.shape(x),bool))&(x<hi if j<len(r)-1 else np.ones(np.shape(x),bool)); q=(x[m]-lo)/(hi-lo); w=q.clip(0,1); y[m]=np.polyval(c,w)+(q-w)*np.polyval(np.polyder(c),w)
        out.append(y)
    return out
def paint(R,x,y,px): # colours at sheet places, edges px wide
    b=val(R,x); col=np.zeros(np.shape(x)+(3,))+C[0]
    for k in range(5):
        g=1e-3; d=((val([R[k]],x+g)[0]-val([R[k]],x-g)[0])/(2*g)).clip(-3,3); s=(y-b[k])/np.sqrt(1+d*d); g=(s/px+.5).clip(0,1)[...,None]; col=col*(1-g)+C[k+1]*g
    return col
def load(): return json.load(open(H+'/cache/alaska_small.json'))
if __name__=='__main__':
    X=np.arange(821,1013); B=grab(821,1013,632,740); E=fits(X,B,[(864,1013),(887,977,1013),(957,977,1013),(967,1013),(823,1013)],[(4,),(3,2),(2,2),(3,),(5,)])
    X=np.arange(446,508); B=grab(446,508,70,151); B[:,4]=np.nan; B[X<449,:]=np.nan; W=fits(X,np.where(np.isnan(B),np.nan,B),[(449,505),(449,464.5,505),(446,464.5,490),(449,484)],[(3,),(2,2),(2,2),(3,)]) if 0 else fits(X,np.c_[B[:,:4],np.full(len(X),400.)],[(449,505),(449,464.5,505),(449,464.5,490),(449,484),(446,508)],[(3,),(2,2),(2,2),(3,),(0,)])
    json.dump(dict(eng=E,wl=W),open(H+'/cache/alaska_small.json','w'))
    x,y=np.meshgrid(np.arange(819,1014,.2),np.arange(632,746,.2)); a_=paint(E,x,y,.3); x,y=np.meshgrid(np.arange(424,535,.2),np.arange(20,152,.2)); b_=paint(W,x,y,.3); h=max(len(a_),len(b_)); Image.fromarray(np.concatenate([np.pad(q,((0,h-len(q)),(0,0),(0,0))) for q in(a_,b_)],1).astype('u1')).save(H+'/cache/alaska_small.png')
