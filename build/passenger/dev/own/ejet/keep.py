# the drawn sheets of E-jet-family-YV that we keep: copies in which the metal parts that came from photos (front ring of the engine covers, end of the tail cone) are our own drawing; then the E195-E2 sheets from the E190 ones (dev/e295_paint.py)
# sources: E-jet-family-YV Models/blank175.png, blank190.png, Liveries/E175/{UnitedExpress,LOT1}.png, Liveries/E190/{KLC,HOP,HEL,KZR}.png (GPL); LOT of the E195-E2: our own e190 drawing (paint.py)
import sys,os,subprocess; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from draw import *
K={'e175_Default':'blank175','e175_United':'Liveries/E175/UnitedExpress','e175_LOT':'Liveries/E175/LOT1','e190_Default':'blank190','e190_KLM':'Liveries/E190/KLC','e190_AirFranceHop':'Liveries/E190/HOP','e190_Helvetic':'Liveries/E190/HEL','e190_AirAstana':'Liveries/E190/KZR'}
for n,f in K.items():
    I=Image.open(EJ+f+'.png').convert('RGBA'); a=np.asarray(I).astype('f4').copy(); k=a.shape[1]/2048; lips(a[...,:3],k); a[int(24*k):int(350*k),int(903*k):int(1065*k),3]=255
    if n.startswith('e175'): # tail cone end: plain metal with the round opening
        Y,X=np.mgrid[0:a.shape[0],0:a.shape[1]]; X=(X+.5)/k; Y=(Y+.5)/k
        for m,y0,x0 in ((X<34.5)&(Y>390)&(Y<446),397,20),((X>2016.5)&(Y>778)&(Y<842),785,2028): m&=a[...,3]>0; g=metal(((Y[m]-y0)/46).clip(0,1))*.35+120; g[np.hypot(X[m]-x0,Y[m]-y0-18)<3.4]=24; a[m,:3]=g
    Image.fromarray(a.round().clip(0,255).astype('u1')).convert('RGB').save(OUT+n+'.png'); print(OUT+n+'.png',flush=True)
P=W+'dev/e295_paint.py'; os.makedirs(OUT+'e2',exist_ok=True)
for n,s,t,x in(('Default','e190_Default','blank190',[]),('KLM','e190_KLM','KLC',[]),('Helvetic','e190_Helvetic','HEL',['-3.1','4.9']),('LOT','e2/LOT_190','LOT_190',['.3,1.1'])): # KLC and HEL: names by which e295_paint.py knows where to write the type and registration
    q=OUT+f'e2/{t}.png'
    if s!='e2/LOT_190': Image.open(OUT+s+'.png').save(q)
    subprocess.run([sys.executable,'-I',P,q,OUT+f'e295_{n}.png',*x],check=True); print(OUT+f'e295_{n}.png',flush=True)
