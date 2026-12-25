import sys; sys.path.insert(0,'/work/w4')
import numpy as np; from acn import parse
W=[('a350xwb.png',(0.918,0.001,0.998,0.081)),('landinggear.png',(0.078,0.357,0.181,0.46)),('wings.png',(0,0,0.03,0.982)),('landinggear.png',(0.895,0.399,0.935,0.527)),('wings.png',(0.254,0.677,0.269,0.694)),('a350xwb.png',(.852,.004,.88,.021))]
for o in parse(sys.argv[1])[0]:
    for t,b in W:
        if not o['tex'].endswith(t): continue
        n=0; m=[]
        for fl,mt,s in o['S']:
            if fl&15 or len(s)<3: continue
            u=np.array([(q[1],q[2]) for q in s]); 
            if u[:,0].min()>=b[0]-.002 and u[:,0].max()<=b[2]+.002 and u[:,1].min()>=b[1]-.002 and u[:,1].max()<=b[3]+.002:
                p=np.array([o['V'][q[0]] for q in s]); n+=1; e1,e2=p[1]-p[0],p[2]-p[0]; a,c=u[1]-u[0],u[2]-u[0]; d=a[0]*c[1]-a[1]*c[0]; m.append((np.linalg.norm(np.cross(e1,e2))/2,abs(d)/2))
        if n: m=np.array(m); print(t,b,o['name'],n,'area m2 %.2f uv area %.5f'%tuple(m.sum(0)),'degenerate',int((m[:,1]<1e-9).sum()))
