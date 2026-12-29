# sheet.py: the places in the source pictures. Nothing to run; prep.py (places on the model) and paint.py (paint) use it.
# cl60.png holds the body, unrolled, seen from outside on both sides (nose left on the left side, nose right on the right side), and both sides of the fin.
# cl60n.png the engine covers, unrolled the same way; cl60w.png wings, winglets, tailplane, pylons; cl60m.png polished metal by the direction of the skin; cl60g.png the wheels; cl60d.png the lining of the intake.
import numpy as np
K=200; W,H=4096,2560; RB=1.345; LEN=19.2; HP=np.pi/2
def _uv(px,row,w=W,h=H): return (px/w,1-row/h)
ROW={1:10,-1:870}
def bodypx(s,x,ph): return (20+(x if s>0 else LEN-x)*K, ROW[s]+(HP-ph)*RB*K)
def body(s,x,ph): return _uv(*bodypx(s,x,ph))
def finpx(s,x,y): return (20+(x-14)*K if s>0 else 1320+(20.4-x)*K, 1735+(6.45-y)*K)
def fin(s,x,y): return _uv(*finpx(s,x,y))
NW,NH=1024,1024; NK=200; NR=.70
def nacpx(s,x,a): # a: from the outer side (0), up positive, radians -pi..pi
    return ((20 if s>0 else 532)+(x-10.95 if s>0 else 13.35-x)*NK, 512-a*NR*NK)
def nac(s,x,a): return _uv(*nacpx(s,x,a),NW,NH)
WW,WH=2400,2560; WK=120
def wingpx(s,top,x,z): # z always positive
    ox=(0 if (s>0)==top else 1200); oy=0 if top else 800; z=min(max(z,.9),9.95); return (ox+15+((9.95-z) if ox==0 else (z-.9))*WK, oy+15+(x-6.4)*110)
def wing(s,top,x,z): return _uv(*wingpx(s,top,x,z),WW,WH)
def tailpx(s,top,x,z): ox=(0 if (s>0)==top else 420)+(0 if top else 860); return (ox+15+((3.2-z) if (s>0)==top else z)*WK,1620+(x-17.7)*WK)
def tail(s,top,x,z): return _uv(*tailpx(s,top,x,z),WW,WH)
def letpx(s,inner,x,y): ox=(0 if (s>0)!=inner else 300)+(600 if inner else 0); return (ox+10+((x-11.7) if (s>0)!=inner else (13.4-x))*150,2040+(3.05-y)*150)
def winglet(s,inner,x,y): return _uv(*letpx(s,inner,x,y),WW,WH)
def pylpx(s,top,x,z): return (15+(x-10.8)*110+(0 if top else 600),2300+(z-.4)*100*(1 if top else 1)+(0 if s>0 else 0) ) if s>0 else (1215+(x-10.8)*110+(0 if top else 600),2300+(z-.4)*100)
def pyl(s,top,x,z): return _uv(*pylpx(s,top,x,z),WW,WH)
MW,MH=64,256
def metal(p,n): return (.5+.004*float(n[2]),.04+.92*(.5+.5*float(np.clip(n[1],-1,1))))
GW,GH=512,256
def hub(nose,a,b): return ((128+(256 if nose else 0)+a*118)/GW,(128+b*118)/GH) # a, b from -1 to 1 across the wheel's disc
DW,DH=64,72
def lin(u,v): return ((1+u*(DW-2))/DW,1-(1+v*(DH-2))/DH) # the lining of the intake: an eighth of its round, repeated; v from the lip to the cream ring
