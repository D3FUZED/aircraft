import sys; sys.path.insert(0,'/work/w4/dev/b77w')
from lib import *
for t in ('77W','77L'):
    O,_=parse(f'/work/originals/flightgear/fgdata/AI/Aircraft/777/Models/{t}.ac'); o=O[0]; G=groups(o,True); print(t,len(G))
    for c in G[:40]:
        a,b,u,w=box(o,c); P=np.array([o['V'][q[0]] for s in c for q in s[2]]); U=np.array([q[1:] for s in c for q in s[2]]); A=np.c_[P[:,0],P[:,1],np.ones(len(P))]; f,_,_,_=np.linalg.lstsq(A,U,rcond=None); r=np.abs(A@f-U).max(0)*1024
        if len(c)>8: print('%4d  x %6.2f %6.2f  y %6.2f %6.2f  z %5.2f %5.2f  uv %.3f-%.3f  %.3f-%.3f  u=%.5fx%+.5fz%+.4f v=%.5fx%+.5fz%+.4f err px %.1f %.1f'%(len(c),a[0],b[0],a[1],b[1],a[2],b[2],u[0],w[0],u[1],w[1],*f[:,0],*f[:,1],*r))
