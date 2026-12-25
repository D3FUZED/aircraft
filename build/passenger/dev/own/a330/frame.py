# Skin round the cockpit windows and the window glass: small plain pictures of our own (the 3D shape gives the outline of posts and panes). Opens no source picture.  usage: frame.py  -> <type>_frame.png, <type>_<airline>_frame.png, glass.png
import os,numpy as np; H=os.path.dirname(os.path.abspath(__file__))
from PIL import Image
N=256; g=np.linspace(0,1,N)[:,None,None]; Image.fromarray((np.array([46,60,72])*(1-g)+np.array([26,36,45])*g+np.zeros((N,N,3))).round().astype('u1')).save(H+'/glass.png')
for n,c in {'a332_frame':(249,249,250),'a333_frame':(249,249,250),'a332_KLM_frame':(0,180,240),'a333_KLM_frame':(0,180,240),'a333_KoreanAir_frame':(150,215,235)}.items(): Image.new('RGB',(N,N),c).save(f'{H}/{n}.png')
