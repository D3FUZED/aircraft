# a part per engine that the GEnx model lacks: a ring that closes the slit between air intake and fan casing (the dark wall behind the fan is a 'well' in mk.py). own work, writes dev/b78/ducts.ac
import math
D='/work/w4/dev/b78/'
m=lambda n,c:f'MATERIAL "{n}" rgb {c[0]/255:.3f} {c[1]/255:.3f} {c[2]/255:.3f}  amb 0.8 0.8 0.8  emis 0 0 0  spec 0.2 0.2 0.2  shi 10  trans 0'
def obj(name,mat,v,f): return f'OBJECT poly\nname "{name}"\ncrease 40.0\nnumvert {len(v)}\n'+'\n'.join('%.4f %.4f %.4f'%p for p in v)+f'\nnumsurf {len(f)}\n'+'\n'.join(f'SURF 0x30\nmat {mat}\nrefs {len(q)}\n'+'\n'.join(f'{k} 0 0' for k in q) for q in f)+'\nkids 0'
at=lambda z,x,r,i,n:(x,-1.12702+r*math.sin(2*math.pi*i/n),z+r*math.cos(2*math.pi*i/n))
def ring(name,mat,z,x0,r0,x1,r1,n): return obj(name,mat,[at(z,x,r,i,n) for x,r in((x0,r0),(x1,r1)) for i in range(n)],[[i,(i+1)%n,n+(i+1)%n,n+i] for i in range(n)])
def disc(name,mat,z,x,r,n): return obj(name,mat,[(x,-1.12702,z)]+[at(z,x,r,i,n) for i in range(n)],[[0,1+i,1+(i+1)%n] for i in range(n)])
o=[]
for s,z in(('lh',9.41336),('rh',-9.41336)): o+=[ring(s+'slit',0,z,-7.88,1.52,-7.63,1.37,20)]
open(D+'ducts.ac','w').write('\n'.join(['AC3Db',m('slit',(150,150,152)),m('wall',(40,42,45)),'OBJECT world','name "ducts"',f'kids {len(o)}']+o)+'\n')
