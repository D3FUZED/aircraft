# pose.py: moves the parts of xml/pc24.ac as xml/pc24.xml says, for look.py and measure.py. usage: pose(list of (name, places...), door 0..1, gear 0..1)
import os,sys,numpy as np
W4=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0,W4)
import moves
def mats(door=0.,gear=1.,xml=W4+'/xml/pc24.xml'):
    M={}
    for a in moves.read(xml):
        if a['k']=='group': continue
        u=door if a['prop'].startswith('door/') else gear; v=moves.value(a,u); A=np.eye(4); c=np.array(a['cen'],float); x=np.array(a['axis'],float)
        if a['k']=='r': R=moves.rot(x,v); A[:3,:3]=R; A[:3,3]=c-R@c
        else: A[:3,3]=x/np.linalg.norm(x)*v
        for n in a['names']: M[n]=M.get(n,np.eye(4))@A
    return M
F=np.array([[1,0,0],[0,0,-1],[0,1,0.]]) # of the .ac file (x back, y up, z left) to FlightGear (x back, y right, z up)
def pose(T,door=0.,gear=1.):
    M=mats(door,gear); out=[]
    for t in T:
        m=M.get(t[0])
        if m is not None: q=t[1]@F.T; q=q@m[:3,:3].T+m[:3,3]; t=(t[0],q@F,*t[2:7],None if len(t)<8 or t[7] is None else t[7]@F.T@m[:3,:3].T@F)
        out.append(t)
    return out
