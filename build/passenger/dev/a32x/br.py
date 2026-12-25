import sys; from PIL import Image; import runpy,numpy as np; sys.path[:0]=['dev/a32x','.']
g=runpy.run_path('dev/a32x/mkpaint.py',run_name='m'); R=[]
for l,sl in (('IAE/4k/THY',0),('CFM/4k/AAL',0),('IAE/4k/JBU',0),('CFM/4k/EZY',.13),('CFM/4k/DAL',0),('CFM/4k/ACA',0)):
    I=g['rgb'](g['LV']+l+'-fuselage.png'); C,d=g['bridge'](I,sl); C=np.concatenate([g['fill'](C,g['OLD'][:1780]&~d),I[1780:]])
    R.append(C[260:500,560:2060]); R.append(C[1270:1510,560:2060])
Image.fromarray(np.concatenate(R).clip(0,255).astype('u1')).save('dev/a32x/v.png')
