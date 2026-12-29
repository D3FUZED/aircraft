# usage: far.py mask | uv.   Panes, windows, door rubber and panels are pieces of their own with more pixels (lines.regions). Seen from afar they would be lost when the shape is simplified, so there the skin takes its plain place in the body's picture again, where the same things are painted too.
# mask, after full.py: those places of the body's picture are in use, bake.py has to leave them as they are. uv, after finish.py: full/pc24/body.V and move.V, the places of all points for the two coarser levels; build6.py makes the build use them. The rubber of the front door is on the door, so the door needs it too
import os,sys,json,numpy as np
from PIL import Image,ImageDraw
from scipy.spatial import cKDTree
HERE=os.path.dirname(os.path.abspath(__file__)); W4=os.path.dirname(os.path.dirname(HERE)); D=W4+'/full/pc24/'; q=np.load(W4+'/xml/pc24_far.npz')['q'] # place (x back, y up, z left, before it was turned level), place in the picture here, and in the body's own
if sys.argv[1]=='mask':
    im=Image.open(D+'mask.png'); dr=ImageDraw.Draw(im); w,h=im.size
    for t in q[:,5:].reshape(-1,3,2): p=[(u*w,(1-v)*h) for u,v in t]; dr.polygon(p,fill=255,outline=255)
    sys.path[:0]=[HERE]; import places as T
    for u,v,a,b in [(u-2,v-2,a+4,b+4) for u,v,a,b in T.CELL.values()]+[T.BIT[k] for k in('louvre','grille','grille2','rear','pipe','tread','holes','squares')]: dr.rectangle((u,v,u+a,v+b),fill=255) # and small places that are even or go on to their edges: bake.py takes a pixel off all round, which is a lot there
    im.save(D+'mask.png')
else:
    sys.path[:0]=[W4,HERE]; import lines as L,math
    J=json.load(open(D+'layout.json')); c,s=math.cos(-L.DOWN),math.sin(-L.DOWN); X=np.stack([-q[:,2],q[:,0]*s+q[:,1]*c-J['ground'],q[:,0]*c-q[:,1]*s-J['mid']],1)
    k=10.; t=cKDTree(np.concatenate([X,q[:,3:5]*k],1))
    for n in('body','move'): P=np.fromfile(D+n+'.P','<f4').reshape(-1,3); U=np.fromfile(D+n+'.U','<f4').reshape(-1,2); d,i=t.query(np.concatenate([P,U*k],1)); ok=d<.012; V=U.copy(); V[ok]=q[i[ok],5:]; V.astype('<f4').tofile(D+n+'.V'); print('points of cut out pieces in',n,int(ok.sum()),'of',len(set(map(tuple,np.round(np.concatenate([X,q[:,3:5]],1),4)))))
