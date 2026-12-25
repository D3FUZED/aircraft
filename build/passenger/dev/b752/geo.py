# shared by prep.py and paint.py: places and picture layout of the 757.  X = metres from the nose tip (real aircraft), Z = FlightGear height, ground at -3.44
import numpy as np
K=1.0225; X=lambda x:(np.asarray(x,float)+.44)*K              # the FlightGear body is 2.2 % short: Boeing gives the doors at 5.05, 13.99, 38.23 m and 47.32 m overall
S=86.; W,H=4096,2048
HULL=(0.,-1.15); HR,HL=2,384                                    # hull strips: rows where the top of the right and the left strip starts; heights -1.15..3.25
ZT=3.25; FX0,FZ0,FZ1=34.6,2.2,10.12; FR,FL=(8,780),(1060,780)   # fin panels
COWL=(2110,780); CS=3.9; CO=(122,645)                           # engine covers: corner in our picture, scale, corner in FlightGear's 1024 px layout
WL=(2110,1480); NDR,NDL=(2400,1480),(2700,1480); FLAT=(3000,1480) # winglet, nose gear doors with the number, plain cowl colour
uv=lambda px,py:(np.asarray(px)/W,1-np.asarray(py)/H)
def hull(x,z,right): return uv(8+x*S,(HR if right else HL)+(ZT-z)*S)
def fin(x,z,right): o=FR if right else FL; return uv(o[0]+(x-FX0)*S,o[1]+(FZ1-z)*S)
def cowl(u,v): return uv(COWL[0]+(u*1024-CO[0])*CS,COWL[1]+((1-v)*1024-CO[1])*CS)
def winglet(x,z): return uv(WL[0]+(x-27.4)*S,WL[1]+(4.35-z)*S)
def ndoor(t,h,right): o=NDR if right else NDL; return uv(o[0]+4+t*272,o[1]+4+(1-h)*92)   # t 0 = front, h 1 = top
