import sys,os; sys.path.insert(0,os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from acn import parse
import numpy as np
from collections import Counter
Y='/work/originals/yv3399/737-800yv/Models/'
for f in ('LWing.ac','RWing.ac','nosegear.ac','737-800.ac'):
    o_,m=parse(Y+f)
    for o in o_:
        if not o['tex'] and o['S']: print(f,o['name'],[(tuple(round(v*255) for v in m[k][0]),n) for k,n in Counter(s[1] for s in o['S']).items()],'two-sided' if o['S'][0][0]&0x20 else '')
from PIL import Image
im=np.asarray(Image.open(Y+'newwings.png').convert('RGB')).reshape(-1,3); print(Counter(map(tuple,(im//4*4))).most_common(4))
