# copies of the three bodies in which the inner sides of the gear doors (all corners on one dot of the picture) get a small patch, because bake.py cannot take a colour from a patch without size
import re
for n in ('9','8','10'):
    s=open(f'/work/originals/iskenderwang/787-family/Models/787-{n}.ac',encoding='latin-1').read(); k=[0]
    def f(m):
        u,v=float(m[2]),float(m[3])
        if abs(v-.0369)<.0004 and (abs(u-.8555)<.0006 or abs(u-.9009)<.0006): k[0]+=1; i=int(m[1]); return f'{m[1]} {u+((i%2)-.5)*.0008:.6f} {v+((i%3)-1)*.002:.6f}'
        return m[0]
    s=re.sub(r'^(\d+) (\S+) (\S+)$',f,s,flags=re.M); open(f'/work/w4/dev/b78/787-{n}.ac','w',encoding='latin-1').write(s); print(n,k)
