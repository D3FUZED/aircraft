# tube.py: longer chrome tubes in the three landing gear legs, so that the leg can stretch when the aircraft leaves the ground (xml/a320.xml moves tube and wheels 0.30 m out first).
# Reads the original A320-216.ac and mkbody's A321-body.ac, writes A320-body.ac and A321-body.ac (the top ring of each tube goes 0.6 m further up inside the leg)
import os,re,sys; import numpy as np
D=os.path.dirname(os.path.abspath(__file__)); SRC='/work/originals/legoboyvdlp/a320-family/Models/Fuselage/res/'
AX={'MLGSlidingTubeAxleL':(-.11407,.82557,.01594),'MLGSlidingTubeAxleR':(-.11407,.82556,-.01594),'NLGSlidingTubeAxle':(.143,.93663,0)} # up along the tube, in .ac axes (x back, y up, z left)
for a,b in ((SRC+'A320-216.ac','A320-body.ac'),(D+'/A321-body0.ac','A321-body.ac')):
    L=open(a,encoding='latin-1').read().split('\n')

    for n,u in AX.items():
        i=next(i for i,l in enumerate(L) if l==f'name "{n}"'); j=next(k for k in range(i,i+20) if L[k].startswith('numvert'))+1; m=int(L[j-1].split()[1]); V=[list(map(float,q.split()[:3])) for q in L[j:j+m]]; t=max(v[1] for v in V); u=np.array(u)/np.linalg.norm(u); c=0
        for k,v in enumerate(V):
            if v[1]>t-.08: L[j+k]=' '.join(f'{x:.6f}' for x in np.array(v)+u*.6); c+=1
        assert c==12,(n,c)
    open(D+'/'+b,'w',encoding='latin-1').write('\n'.join(L)+('' if b=='A321-body.ac' else '')); open(D+'/'+b.replace('.ac','.tubes'),'w').write('done'); print(b,'written')
