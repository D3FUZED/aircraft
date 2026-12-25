import sys,numpy as np; from PIL import Image
a,b=[np.asarray(Image.open(x).convert('RGB')).astype(int) for x in sys.argv[1:3]]; d=np.abs(a-b).max(2); g=lambda a:((a[:,:,1]>a[:,:,0]+6)&(a[:,:,1]>a[:,:,2]+6)).mean().round(4); print(sys.argv[1].split('/')[-1],a.shape,b.shape,'mean',d.mean().round(2),'>12',(d>12).mean().round(4),'green',g(a),g(b))
