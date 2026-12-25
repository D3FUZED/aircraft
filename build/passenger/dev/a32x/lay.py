# shared numbers for the longer body. Source metres: x back, 0 = middle of the A320 model.
import numpy as np
K0,U0=.02628,.4993                                   # A320 picture: u = U0 + K0*x on the four body strips
CUT=[[-40,-9.5,-8.75,2.60,2.66,40],[-44.27,-13.77,-8.75,2.60,5.33,42.67]] # two plugs: 4.27 m in front of the wing, 2.67 m behind it, both where the tube is straight and has no points in between
K1=K0*37.6/44.54; MID=(-23.07+21.47)/2               # A321 picture: u = U0 + K1*(x'-MID), x' = place on the long body
cut=lambda x:np.interp(x,CUT[0],CUT[1])
uncut=lambda x:np.interp(x,CUT[1],CUT[0])
g=lambda u:U0+K1*(cut((np.asarray(u)-U0)/K0)-MID)    # old u -> new u
S=4096
SRC='/work/originals/legoboyvdlp/a320-family/Models/Fuselage/res/'
