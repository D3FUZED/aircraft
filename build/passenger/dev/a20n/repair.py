# repair.py: two pictures for the A320neo, 4096 x 4096, beside this file. Run it before paint.sh a20n EasyJet TAP.
# EasyJet.png: wing tips in orange, as on their A320neos (the sheet is of an older A320). The engine covers get theirs from "cowl" in cfg/a20n.json.
# TAP.png: the left side of the fin drawn again. In the original it is the right side in mirror writing, but on the aircraft green is in front on the left and at the back on the right.
import sys,os; D=os.path.dirname(os.path.abspath(__file__)); W=os.path.dirname(os.path.dirname(D)); sys.path[:0]=[W,W+'/dev/a32x']
import numpy as np, subprocess; from PIL import Image,ImageDraw,ImageFont
import mkbody; from lay import *; Image.MAX_IMAGE_PIXELS=None
LV=SRC.split('a320-family/')[0]+'a320-family-liveries/Liveries/'; _,F=mkbody.scan(SRC+'A320-216.ac'); Q=2 # drawn twice as large, so that edges are smooth
load=lambda p:np.asarray(Image.open(LV+p).convert('RGB')).astype('f4')
def of(test,grow): # the places of some faces in the picture
    m=Image.new('L',(S,S)); d=ImageDraw.Draw(m)
    for f in F:
        if test(f): u=[(r[1]*S,(1-r[2])*S) for r in f['r']]; d.polygon(u,fill=255); d.line(u+[u[0]],fill=255,width=grow)
    return (np.asarray(m)>0)[...,None]
a=load('CFM/4k/EZY-fuselage.png'); lum=a.mean(2,keepdims=True)/255; m=of(lambda f:f['o']=='Sharklet' and np.mean([q[2] for q in f['p']])>.62,7)
Image.fromarray(np.where(m,np.array((245,100,0),'f4')*lum.clip(.55,1),a).round().clip(0,255).astype('u1')).save(D+'/EasyJet.png',compress_level=3)
# ---- the fin of TAP. All places below are in a view of 830 x 750 points of that part of the picture: nose to the left, tip up.
a=load('CFM-NEO/4k/TAP-fuselage.png'); X0,Y0,K=3100,1740,1.2; w,h=996,900
P=lambda *p:[((x*K)*Q,(y*K)*Q) for x,y in p]
RED,DARK,GREEN,DEEP,PALE=(199,22,28),(154,14,20),(158,180,38),(70,165,28),(214,214,214)
im=Image.new('RGB',(w*Q,h*Q),RED); d=ImageDraw.Draw(im)
d.polygon(P((-20,0),(415,0),(410,377),(403,760),(-20,760)),fill=GREEN)
d.polygon(P((166,612),(374,612),(399,718),(400,760),(100,760),(144,696)),fill=PALE)      # the white of the lower part
d.polygon(P((-20,560),(150,560),(158,612),(132,696),(100,760),(-20,760)),fill=DEEP)      # the dark green corner in front of it
Y,X=np.mgrid[:h*Q,:w*Q]; x,y=X/K/Q,Y/K/Q; b=np.asarray(im).astype('f4')
left=np.interp(y,[0,377,718],[415,410,403]); wide=np.interp(y,[250,718],[45,150]); t=np.clip((x-left)/wide,0,1); t=(t*t*(3-2*t))[...,None]; band=(x>=left)[...,None]
b=np.where(band,np.array(DARK,'f4')*(1-t)+np.array(RED,'f4')*t,b); im=Image.fromarray(b.round().astype('u1')); d=ImageDraw.Draw(im)
back=lambda y:783-(y-163)*.2527 # the rear edge of the fin
r=16; d.polygon(P((580,317),(back(317)-r,317),(back(322)-5,322),(back(333),333),(back(412)+3,412),(580,412)),fill=PALE); d.polygon(P((580,571),(860,571),(860,760),(580,760)),fill=PALE)
def word(t,f): # turned to read upwards
    n=subprocess.run(['fc-match','-f','%{file}\n%{index}',f],capture_output=True,text=True).stdout.split('\n'); ft=ImageFont.truetype(n[0],400,index=int(n[1])&0xffff)
    try: ft.set_variation_by_name(f.split('=')[1])
    except Exception: pass
    q=ft.getbbox('H'); i=Image.new('L',(int(ft.getlength(t))+20,q[3]-q[1]+20)); ImageDraw.Draw(i).text((0,10-q[1]),t,font=ft,fill=255); return np.asarray(i)
g=np.concatenate([word('AIR','Inter:style=Bold'),np.zeros((word('H','Inter:style=Bold').shape[0],90),'u1'),word('PORTUGAL','Inter:style=Regular')],1)
xs=np.nonzero(g.max(0)>20)[0]; g=Image.fromarray(g[:,xs[0]:xs[-1]+1]); long,cap=round(392*K*Q),round(46*K*Q); g=g.resize((long,cap),Image.LANCZOS).rotate(90,expand=True)
im.paste(Image.new('RGB',g.size,(232,232,232)),(round(492*K*Q),round(316*K*Q)),g)
new=np.asarray(im.resize((w,h),Image.LANCZOS)).astype('f4'); s=(slice(Y0,Y0+h),slice(X0,X0+w))
fin=lambda f:min(q[2] for q in f['p'])>1.2 and max(abs(q[1]) for q in f['p'])<.6 and min(q[0] for q in f['p'])>9 and min(1-r[2] for r in f['r'])*S>1880 and min(r[1] for r in f['r'])*S>3100 and max(1-r[2] for r in f['r'])*S<2640
m=of(fin,9)[s]; o=Image.new('L',(w,h)); ImageDraw.Draw(o).polygon([(x*K,y*K) for x,y in ((573,157),(790,157),(back(730)+4,730),(20,730),(20,692),(120,660),(200,600),(224,581))],fill=255); m&=(np.asarray(o)>0)[...,None] # only this side: others lie close by
e=np.arange(h)[:,None]/K; c=np.arange(w)[None]/K; m|=((c>back(e)-40)&(c<back(e)+4)&(e>161)&(e<728))[...,None] # the strip along the rear edge
a[s]=np.where(m,new,a[s]); Image.fromarray(a.round().clip(0,255).astype('u1')).save(D+'/TAP.png',compress_level=3)
if len(sys.argv)>1: Image.fromarray(a[s].round().clip(0,255).astype('u1')).save(sys.argv[1])
