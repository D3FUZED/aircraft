# Lays the drawn joints, door lines and solid parts (base.py) over any paint. Own code, no picture is opened.
import numpy as np
def over(p,J,D,C,A): # p paint 0..255; joints darken light paint and stay visible on dark paint; door lines turn light on dark paint
    p=np.asarray(p,'f4'); lum=(p@np.array([.3,.59,.11],'f4'))[...,None]; k=((lum-70)/70).clip(0,1); J=np.asarray(J,'f4')[...,None]; D=np.asarray(D,'f4')[...,None]; A=np.asarray(A,'f4')[...,None]
    j=p*.50*k+(p*.62+34)*(1-k); a=p*(1-J)+j*J; d=(p*.32+22)*k+(p*.45+108)*(1-k); a=a*(1-D)+d*D; return (a*(1-A)+np.asarray(C,'f4')*A).round().clip(0,255).astype('u1')
