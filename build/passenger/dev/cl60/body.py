# body.py: the round body of the Challenger 650 as one smooth function. Nothing to run; prep.py, paint.py and lamps.py use it.
# Axes: x metres behind the nose tip, y metres above the ground, z metres to the left. ph: 0 at the widest place, 90 degrees at the crown, -90 at the keel.
# Read off photographs of the real aircraft (side view 47 px/m) and the weight and balance manual's stations; widths of the nose from the CRJ700 model, which has the same nose.
import numpy as np
from scipy.interpolate import PchipInterpolator as Pc
R=1.345; YM=2.24; LEN=19.215
def table(s): a=np.array([[float(q) for q in p.split(':')] for p in s.split()]); return a[:,0],a[:,1]
def curve(s): # smooth in the root of the distance from the nose, so that the nose is round
    x,y=table(s); f=Pc(np.sqrt(x),y); return lambda q:f(np.sqrt(np.clip(q,0,LEN)))
top=curve('0:1.590 .012:1.635 .04:1.677 .08:1.72 .16:1.79 .25:1.86 .5:2.025 .76:2.18 1.01:2.325 1.27:2.45 1.52:2.565 1.69:2.665 1.86:2.78 2.03:2.89 2.2:2.99 2.37:3.09 2.54:3.185 2.71:3.268 2.88:3.338 3.05:3.40 3.22:3.45 3.39:3.492 3.56:3.525 3.8:3.558 4.1:3.578 4.5:3.585 8:3.585 10.5:3.583 11.5:3.560 12.5:3.505 13.24:3.445 14:3.365 15:3.245 16:3.12 17:3.005 17.6:2.965 18.15:2.925 18.4:2.898 18.66:2.850 18.85:2.792 19.0:2.728 19.1:2.672 19.16:2.622 19.195:2.580 19.215:2.525')
bot=curve('0:1.590 .012:1.545 .04:1.503 .08:1.47 .16:1.425 .25:1.38 .5:1.283 .76:1.203 1.01:1.138 1.27:1.075 1.52:1.030 1.78:.990 2.1:.962 2.37:.945 2.6:.930 2.9:.912 3.3:.899 3.8:.895 6:.895 11.2:.895 11.7:.900 12.1:.912 12.6:.935 13:.965 13.5:1.025 14:1.105 14.5:1.188 15:1.268 15.5:1.368 16:1.475 16.4:1.565 16.8:1.670 17.5:1.880 18:2.030 18.5:2.163 18.76:2.238 19.0:2.332 19.1:2.388 19.16:2.434 19.195:2.474 19.215:2.525')
half=curve('0:0 .012:.050 .04:.098 .08:.143 .16:.206 .25:.268 .35:.330 .5:.415 .75:.553 1:.683 1.25:.790 1.5:.888 1.75:.968 2:1.040 2.25:1.108 2.5:1.170 2.75:1.225 3:1.270 3.25:1.303 3.5:1.325 4:1.343 4.5:1.345 10.5:1.345 11.5:1.335 12.3:1.300 13:1.240 14:1.115 15:.965 16:.795 17:.602 17.6:.492 18.2:.380 18.6:.302 18.85:.246 19.0:.201 19.1:.153 19.16:.106 19.195:.058 19.215:0')
# ---- the fairing under the wing: the distance from the middle at every height
# In front (x to XE) it is a thin shell: two small shoes in front of the wing's roots, that leave the round belly in a line from the ridge at the side round to the middle at x 5.82. At XE it ends in a crisp edge, and the flat underside of the wing runs through under the body as one shallow V (n8, a 650 seen from below; b4, a 605). Behind the wheels it is a tapering box again.
XE=6.82; XW=9.45; ZV=.78 # that edge; where the V ends in front of the wheels; the V is a little steeper inside of ZV
fa=Pc(*table('4.9:.50 5.0:.60 5.1:.715 5.22:.838 5.35:.925 5.5:.985 5.7:1.022 5.95:1.052 6.2:1.092 6.5:1.150 6.82:1.290 6.93:1.370 7.05:1.440 7.3:1.453 7.6:1.452 9:1.445 9.9:1.425 10.3:1.39 10.7:1.29 11.1:1.155 11.6:1.01 12.1:.865 12.6:.73 13.1:.50 13.8:.30')) # its widest place
fb=Pc(*table('4.9:1.14 5.0:1.12 5.2:1.075 5.35:1.02 5.54:.982 5.7:.952 5.82:.899 6.0:.884 6.17:.866 6.4:.826 6.6:.800 6.82:.778 7.05:.763 7.3:.754 7.6:.753 8.0:.770 8.45:.795 8.9:.820 9.2:.834 9.45:.828 9.7:.795 10:.770 10.95:.765 11.3:.800 11.7:.838 12.1:.872 12.6:.932 13.1:1.0 13.8:1.12')) # its lowest place, in the middle (pp, s6 from the side)
FL=Pc(*table('4.9:1.0 5.22:1.20 5.35:1.28 5.5:1.345 5.87:1.46 6.2:1.54 6.5:1.60 6.75:1.635 6.95:1.70 7.2:1.79 7.6:1.86 8.2:1.88 9.4:1.86 10.2:1.75 10.7:1.64 10.9:1.565 11.18:1.475 11.57:1.36 12.1:1.246 12.64:1.184')) # the height where the fairing leaves the round body: in front of the wing a ridge, above the wing nothing to see: it grows out of the body in one soft hollow; behind it a line again (b4)
fn=Pc(*table('4.9:1.4 5.35:1.6 5.7:1.62 6.0:1.5 6.3:1.45 6.6:1.5 6.82:1.7 9.4:2.6 9.9:3.0 13.8:3.0')) # fn: how square the lower corner is
fv=Pc(*table('6.8:.43 7.2:.52 7.5:.60 8.4:.72 9.7:.74')) # how much of the way up to the wing the V has done at ZV
yo=Pc(*table('6.7:1.13 6.82:1.105 7.03:1.065 7.2:1.030 7.5:.985 8:.957 8.5:.942 9:.936 9.6:.936')) # the underside of the wing where it comes out of the body
soft=lambda x:float(np.interp(x,[6.70,7.0,10.5,11.0],[0,1,1,0])) # above the wing: no edge
def _r(x,th,y1,z1): # one outline, given from the middle below up to YK, and on from there -> its distance from the middle of the body in the directions th
    a,yf=float(fa(x)),float(FL(x)); YK=float(y1[-1]); t,b0,w0=float(top(x)),float(bot(x)),float(half(x)); ym,h0=(t+b0)/2,(t-b0)/2; at=lambda y:w0*np.sqrt(np.maximum(0,1-((y-ym)/h0)**2)); zb=float(at(yf)); up1=yf-YK; p=1.7 if a>zb else 1.05; c=(a-zb)/up1**p # so round that it meets the body just at that height
    y2=np.r_[np.linspace(YK,yf+.12,60)[1:],np.linspace(yf+.12,2.9,24)[1:]]; up=np.maximum(0,y2-YK); w=np.clip((x-10.6)/.8,0,1); w=w*w*(3-2*w); m1=max(0,a-zb)/(up1*up1/(up1+.05)); z2=a-c*up**p*(1-w)-((1-w)*m1+w*max(.25,m1))*up*up/(up+.05)*w # behind the wing its side is flat and meets the body in a line
    z2=np.where(y2>yf,np.minimum(z2,at(y2)-.6*(y2-yf)),z2); q=soft(x)
    if q>0: u=np.clip((y2-YK)/up1,0,1); sb=float(at(yf+.01)-at(yf-.01))/.02; zs=a*(2*u**3-3*u*u+1)+zb*(3*u*u-2*u**3)+sb*up1*(u**3-u*u); zs=np.where(y2>yf,np.minimum(zs,at(y2))-.03*np.clip((y2-yf)/.1,0,1),zs); z2=z2*(1-q)+zs*q # (above that height always inside the round body, or its side would stand straight up to the windows)
        # one soft hollow from the wing's root up into the body
    y=np.r_[y1,y2]; z=np.r_[z1,np.maximum(.05,z2)]; t_=np.unwrap(np.arctan2(y-ym,z)); r=np.hypot(y-ym,z); k=np.where(np.diff(t_)<=0)[0]; m=k[0]+1 if len(k) else len(t_); return np.interp(th,t_[:m],r[:m],left=r[0],right=0) # only as far as it still goes up around the middle
def fair(x,th): # radius of the fairing about the middle of the body, for one place x and many directions th
    if x<5.0 or x>13.8: return np.zeros_like(th)
    a,b,yf=float(fa(x)),float(fb(x)),float(FL(x)); YK=min(float(np.interp(x,[6.5,7.0,7.5,8.2],[1.30,1.36,1.36,1.30])),yf-.10); w=np.interp(x,[6.36,XE,9.30,9.95],[0,1,1,0]); o=0 # w is straight up to the edge at XE, so that the edge is crisp
    if w<1: y1=np.linspace(b,YK,60); n=float(fn(x)); o=_r(x,th,y1,a*(1-((YK-y1)/(YK-b))**n)**(1/n))
    if w>0: # the V: from the middle out to the wing, and a round corner up the side
        e=float(yo(x)); v=b+(e-b)*float(fv(x)); rc=.10 if x<7.05 else .05; z0=np.r_[np.linspace(0,ZV,16),np.linspace(ZV,a-rc,12)[1:]]; y0=np.where(z0<ZV,b+(v-b)*z0/ZV,v+(e-v)*(z0-ZV)/(a-rc-ZV)); g=np.linspace(0,np.pi/2,12)[1:]; hy=min(.2,YK-.02-e)
        z1=np.r_[z0,a-rc+rc*np.sin(g)]; y1=np.r_[y0,e+hy*(1-np.cos(g))]; k=np.r_[True,np.diff(y1)>1e-6]; z1,y1=np.r_[z1[k],a],np.r_[y1[k],YK]; o=o*(1-w)+w*_r(x,th,y1,z1)
    return o
_E={}
def edge(x): # the direction from the middle of the body in which fairing and round body meet
    if x not in _E:
        t,b,w=float(top(x)),float(bot(x)),float(half(x)); h=(t-b)/2; th=np.radians(np.linspace(-80,10,3601)); k=np.where(fair(x,th)>1/np.sqrt((np.cos(th)/w)**2+(np.sin(th)/h)**2))[0]; _E[x]=float(th[k[-1]]) if len(k) else None
    return _E[x]
def S(x,ph): # x: one number; ph: array in radians, -90..90 degrees; gives y and z (left side)
    ph=np.asarray(ph,float); t,b,w=float(top(x)),float(bot(x)),float(half(x)); yc,h=(t+b)/2,(t-b)/2; z,y=w*np.cos(ph),h*np.sin(ph); r=np.hypot(z,y)
    if r.max()<1e-6: return np.full_like(ph,yc),np.zeros_like(ph)
    th=np.arctan2(y,z); f=fair(x,th); k0=float(np.interp(x,[6.7,7.0,10.5,10.9],[.006,.03,.03,.006])); c=edge(x) if k0<.03 else None; k=np.maximum(.006,k0+(.03-k0)*np.clip((c-.12-th)/.2,0,1)) if c is not None else .03 # sharp only at the ridge, softer under the belly
    d=np.maximum(k-np.abs(r-f),0); q=np.maximum(r,f)+np.where(f>0,d*d/(4*k),0); return yc+q*np.sin(th),q*np.cos(th)
def P(x,ph): # points for arrays of x and ph
    x,ph=np.broadcast_arrays(np.asarray(x,float),np.asarray(ph,float)); o=np.zeros(x.shape+(3,)); 
    for q in np.unique(x): m=x==q; y,z=S(q,ph[m]); o[m]=np.stack([np.full(len(y),q),y,z],-1)
    return o
def N(x,ph): # outward directions, from differences
    x=np.asarray(x,float); ph=np.asarray(ph,float); e=2e-3; xa,xb=np.clip(x-e,1e-5,LEN-1e-5),np.clip(x+e,1e-5,LEN-1e-5); du=P(xb,ph)-P(xa,ph); q=np.clip(ph,-np.pi/2+1e-9,np.pi/2-1e-9); dv=P(x,q+1e-3)-P(x,q-1e-3); n=np.cross(dv,du); l=np.linalg.norm(n,axis=-1,keepdims=True); n=n/np.maximum(l,1e-12); s=np.sign((n*np.stack([0*x,P(x,ph)[...,1]-(top(x)+bot(x))/2,P(x,ph)[...,2]],-1)).sum(-1,keepdims=True)); return n*np.where(s==0,1,s)
def phi(x,y): # the direction in which the skin has height y, at place x
    x,y=np.broadcast_arrays(np.asarray(x,float),np.asarray(y,float)); o=np.zeros(x.shape); g=np.radians(np.linspace(-90,90,721))
    for i in np.ndindex(x.shape): v=S(float(x[i]),g)[0]; o[i]=np.interp(y[i],v,g)
    return o
def crease(x): # the same as one of the directions ph that S and P take; None where there is no fairing
    x=float(x); a=edge(x); return None if a is None else float(np.arctan2(np.sin(a)/((top(x)-bot(x))/2),np.cos(a)/half(x)))
LAMP=((.19,1.452),(.445,1.338)); LW=[(0,.002),(.10,.024),(.27,.043),(.5,.050),(.73,.043),(.90,.024),(1,.002)] # the glass over the nose lamps: its axis (x, height) and half its width along the way
def lampoval(t,h): # x and direction of a place at part t of the axis and h metres to its side, measured along the skin
    (xa,ya),(xb,yb)=LAMP; pa,pb=float(phi(xa,ya)),float(phi(xb,yb)); x=xa+(xb-xa)*t; p=pa+(pb-pa)*t; r=lambda x:float(half(x)); d=np.array([xb-xa,(pb-pa)*r((xa+xb)/2)]); d/=np.hypot(*d); x2=x-d[1]*h; return x2,max(p+d[0]*h/r(x),-np.pi/2+.02/r(x))
