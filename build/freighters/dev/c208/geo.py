# layout shared by prep.py and paint.py.  x = FlightGear metres (back), already stretched to the real length; y right, z up
import numpy as np
SX=12.68/12.604                     # source is 12.60 m long, the real 208B 12.68 m
W,H,S=4096,3072,300                 # picture of hull, fin and pod
X0=-6.60
RH=dict(R=(10,8),L=(10,640)); VT=1.52           # hull sides: left column, top row; v of the top row
FI=dict(R=(10,1276),L=(1160,1276)); FX,FZ=2.62,3.22   # fin
PO=dict(R=(10,2040),L=(10,2400)); PX,PZ=-4.16,-.06  # pod
WW,WH,WS=1024,1024,120              # wings, tailplane and struts (left and right share)
WT,WB=(10,10),(10,380); WY,WX=.40,-2.75     # wing top and bottom: across = |y|, down = x
TT,TB=(10,705),(420,705); TY,TX_=.05,4.50     # tailplane
SR=(10,920); SY,SX_=.60,-2.10               # strut
def lift(y,z,zc,h,k=.12): # roof and belly get a little height in the side view, so that no face is a line in the picture
    f=np.clip((z-zc)/h*1.25,-1,1); return z+(.9-np.minimum(np.abs(y),.9))*k*f
def nosefan(x,y): return x-.25*(.88-np.minimum(np.abs(y),.88))*np.clip((-5.3-x)/.4,0,1)
def hull(x,y,z,r):
    a,b=RH['R' if r else 'L']; return (a+(nosefan(x,y)-X0)*S)/W,1-(b+(VT-lift(y,z,.5,.85))*S)/H
def fin(x,y,z,r):
    a,b=FI['R' if r else 'L']; return (a+(x-FX)*S)/W,1-(b+(FZ-z-.3*np.abs(y))*S)/H
def pod(x,y,z,r):
    a,b=PO['R' if r else 'L']; return (a+(x-PX-.08*(.7-np.abs(y))*np.sign(-.7-x))*S)/W,1-(b+(PZ-lift(y,z,-.45,.4,.16))*S)/H
def wing(x,y,z,top):
    a,b=WT if top else WB; return (a+(np.abs(y)+.25*z-WY)*WS)/WW,1-(b+(x+.2*z*(1 if top else -1)-WX)*WS)/WH
def tail(x,y,z,top):
    a,b=TT if top else TB; return (a+(np.abs(y)+.25*(z-.7)-TY)*WS)/WW,1-(b+(x+.2*(z-.75)*(1 if top else -1)-TX_)*WS)/WH
def strut(x,y,z): 
    a,b=SR; return (a+(np.abs(y)-SY)*WS)/WW,1-(b+(x+.1*z-SX_)*WS)/WH
