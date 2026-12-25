import sys; sys.path.insert(0,'/work/w4')
from acn import parse
import numpy as np
F='/work/originals/legoboyvdlp/a320-family/Models/Fuselage/res/'
for f in ('A320-216.ac','CFM56.ac','CFMLEAP1A.ac'):
    O,_=parse(F+f)
    for o in O:
        V=np.array([(v[0],-v[2],v[1]) for v in o['V']]); n=np.abs(V[:,1])<=2.6
        for lo,hi in ((-9.56,-8.33),(2.3,3.0)):
            q=V[n&(V[:,0]>lo)&(V[:,0]<hi)]
            if len(q): print(f[:5],o['name'],(lo,hi),len(q),'x',sorted(set(q[:,0].round(3)))[:12],'y',q[:,1].min().round(2),q[:,1].max().round(2),'z',q[:,2].min().round(2),q[:,2].max().round(2),'| whole x',V[:,0].min().round(2),V[:,0].max().round(2),'y',V[:,1].min().round(2),V[:,1].max().round(2))
