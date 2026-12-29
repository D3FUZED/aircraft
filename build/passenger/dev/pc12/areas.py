# areas.py: how the triangles of the nearest level are spread along the aircraft (after dump.mjs)
import numpy as np,sys
H=__import__('os').path.abspath(__file__).rsplit('/',3)[0]+'/'
q=np.fromfile(H+'shots/mesh/'+(sys.argv[1] if len(sys.argv)>1 else 'body0')+'.f32','f4').reshape(-1,3,6); P=q[:,:,:3]; c=P.mean(1); u=q[:,0,4]; sw=(u<.016)|(u>.984); print('triangles',len(P),'of one colour',int(sw.sum()))
for n,m in (('wing',abs(c[:,0])>1.05),('nose',(abs(c[:,0])<=1.05)&(c[:,2]<-3)),('middle',(abs(c[:,0])<=1.05)&(c[:,2]>=-3)&(c[:,2]<2)),('back',(abs(c[:,0])<=1.05)&(c[:,2]>=2))): print(n,int(m.sum()),'plain',int((m&sw).sum()))
