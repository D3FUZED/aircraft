import sys; sys.argv=['x','300']; exec(open('/work/w4/dev/b77w/sheet.py').read())
import time
for n,b in (('AirFrance',0),('White',1)):
    t=time.time(); im,ok=base(b); im=spread(im,ok); Image.fromarray(im.clip(0,255).astype('u1')).save(HD+'raw_'+n+'.png'); print(n,time.time()-t,ok.mean())
Image.fromarray((ok*255).astype('u1')).save(HD+'ok.png')
