# farglass.py: the farthest shape has no panes any more, its skin runs over the windows. bake.py knows nothing of that place in the picture and leaves a smear there. Here it is painted dark, like the glass. Run after paint.sh, for every paint
import glob,numpy as np
from PIL import Image,ImageDraw
H='/work/'; F=H+'full/dh8a/body.'; P=np.fromfile(F+'P','<f4').reshape(-1,3); U=np.fromfile(F+'U','<f4').reshape(-1,2); U[:,1]=1-U[:,1] # v runs from below
MID=-P[:,2].min(); W=[(6.515,2.05,.37,.46,s) for s in(1,-1)]+[(S,2.13,.26,.36,s) for S in(8.12,8.90,10.39,11.52) for s in(1,-1)]+[(5.28,2.13,.26,.36,1)] # as in prep.py; the last one is in the door on the right
Q=[]
for S,h,w,t,s in W:
    k=(abs(P[:,2]+MID-S)<w/2+.02)&(abs(P[:,1]-h)<t/2+.02)&(P[:,0]*s>.8)&(U[:,0]<.79); q=np.unique(U[k].round(5),axis=0); q=q[(q[:,1]>.24)&(q[:,1]<.73)]; q=q[abs(q-np.median(q,0)).max(1)<.025]; assert len(q)>7,(S,s,len(q)); c=(q.min(0)+q.max(0))/2; q=c+(q-c)*.93; Q.append(q[np.argsort(np.arctan2(*(q-c).T[::-1]))])
for p in glob.glob(H+'liv/dh8a/*.png'):
    im=Image.open(p).convert('RGB'); X,Y=im.size; big=Image.new('L',(X*4,Y*4),0); d=ImageDraw.Draw(big)
    for q in Q: d.polygon([(u*X*4,v*Y*4) for u,v in q],fill=255)
    im.paste((52,54,56),(0,0,X,Y),big.resize((X,Y),Image.BOX)); im.save(p.replace('.png','.webp'),quality=86,method=5); print('windows for the farthest shape',len(Q),p.split('/')[-1])
