# b73_wells.py: the wheel bay boxes of all 737s ended 2 to 4 cm outside the skin (at 1.82 m from the middle line; the skin is at 1.78 m) and showed as a rectangle above the rear edge of the wing.
# They now end at 1.72 m. Changes the settings (cfg) and, so that the paints keep their places, the finished arrays in full/<type>/orig in the same way.
import json,sys,os,numpy as np; H=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); OLD,NEW=1.82,1.72
for t in ('b737','b738','b739','b38m','b39m'):
    f=f'{H}/cfg/{t}.json'; C=json.load(open(f)); n=0
    for w in C['wells']:
        for i in (0,1):
            if abs(abs(w['x'][i])-OLD)<1e-6: w['x'][i]=NEW*(1 if w['x'][i]>0 else -1); n+=1
    json.dump(C,open(f,'w'),indent=1); d=f'{H}/full/{t}/orig/'; P=np.fromfile(d+'body.P','<f4').reshape(-1,3); T=np.fromfile(d+'body.T','u1'); U=np.fromfile(d+'body.U','<f4').reshape(-1,2)
    q=(T==0)&(np.abs(np.abs(P[:,0])-OLD)<2e-4)&(P[:,1]>1.65)&(P[:,1]<2.45); uv=np.unique(U[q].round(3),axis=0); P[q,0]=np.sign(P[q,0])*NEW; P.tofile(d+'body.P'); print(t,'settings',n,'points',int(q.sum()),'colour places',uv.tolist())
