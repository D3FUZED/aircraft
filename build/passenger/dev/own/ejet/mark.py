# a word that stands on both sides of a background aircraft's sheet, put together from the two: where a window or door crosses it on one side, the other side counts
import numpy as np
def both(a,b,bg,fg):
    B,F=np.array(bg,'f4'),np.array(fg,'f4'); d=F-B; q=[]
    for v in(a,b): v=v.astype('f4'); t=(((v-B)@d)/(d@d)).clip(0,1); q.append((t,np.sqrt(((v-B-t[...,None]*d)**2).sum(-1))))
    (ta,ra),(tb,rb)=q; wa,wb=1/(1+ra)**4,1/(1+rb)**4; t=((ta*wa+tb*wb)/(wa+wb)); t=np.where((np.abs(ta-tb)>.35)&(ra<8)&(rb<8),np.maximum(ta,tb),t)
    big=t>.8; near=np.zeros(t.shape,bool)
    for dy in(-1,0,1):
        for dx in(-1,0,1): near|=np.roll(big,(dy,dx),(0,1))
    t=np.where(near,t,0) # what is left of windows and door lines: pale and with no letter beside it
    return B+t[...,None]*d
