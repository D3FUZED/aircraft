# TUI: the red letters and the smile, taken from the sheet TUI-blue.png of the 737-800YV (GPL v2), without the panel lines that cross them -> cache/tui_<title|smile>.npy (0..1, 8 times as large)
# Only these two are taken from that sheet. Its colours are "TUI (fictional)", so says its own list: the real ones are drawn in paint.py, tui().
import os,numpy as np
from PIL import Image,ImageFilter
H=os.path.dirname(os.path.abspath(__file__)); SRC=os.environ.get('YV',os.path.join(H,'../../../../src/yv3399/737-800yv/Models/Liveries-800/TUI-blue.png')); K=8
BOX=dict(title=(466,258,728,380),smile=(1770,1794,1958,1945)) # both read from left to right here
def mask(b):
    g=Image.open(SRC).convert('RGB').crop(b).split()[1]; g=g.resize((g.width*K,g.height*K),Image.BICUBIC).filter(ImageFilter.GaussianBlur(K*.45)); a=1/(1+np.exp((np.asarray(g).astype('f4')-95)/6)); return a
def keep(a): # only the large pieces: no window, no part number
    from collections import deque
    s=a[::K,::K]>.5; L=np.zeros(s.shape,int); n=0; sizes=[0]
    for y,x in zip(*np.nonzero(s)):
        if L[y,x]: continue
        n+=1; q=deque([(y,x)]); L[y,x]=n; c=0
        while q:
            v,u=q.popleft(); c+=1
            for dv,du in((1,0),(-1,0),(0,1),(0,-1)):
                i,j=v+dv,u+du
                if 0<=i<s.shape[0] and 0<=j<s.shape[1] and s[i,j] and not L[i,j]: L[i,j]=n; q.append((i,j))
        sizes.append(c)
    big=np.isin(L,[i for i,c in enumerate(sizes) if c>150]); big=np.asarray(Image.fromarray((big*255).astype('u1')).filter(ImageFilter.MaxFilter(5)).resize((a.shape[1],a.shape[0]),0))>0; return a*big
if __name__=='__main__':
    for n,b in BOX.items():
        a=keep(mask(b)); r=np.nonzero(a.max(1)>.5)[0]; c=np.nonzero(a.max(0)>.5)[0]; a=np.pad(a[r[0]:r[-1]+1,c[0]:c[-1]+1],16); np.save(f'{H}/cache/tui_{n}.npy',a.astype('f4')); Image.fromarray((a*255).astype('u1')).save(f'{H}/cache/tui_{n}.png'); print(n,a.shape)
