# side and front line pictures of gear parts, FlightGear metres
import sys; sys.path.insert(0,'/work/w4')
from acn import parse; from PIL import Image,ImageDraw; import numpy as np
o=parse('/work/originals/lincolnworks-flightgear/a380-omega/Models/a380.ac')[0]
def pic(names,ax,ay,r,s,out):
    x0,x1,y0,y1=r; im=Image.new('RGB',(int((x1-x0)*s),int((y1-y0)*s)),'white'); d=ImageDraw.Draw(im); pal=['red','blue','green','black','orange','purple','brown','gray','magenta','teal']
    for i,n in enumerate(names):
        for q in o:
            if q['name']!=n: continue
            f=lambda k:(lambda v:((v[ax]-x0)*s,(y1-v[ay])*s))((q['V'][k][0],-q['V'][k][2],q['V'][k][1]))
            for _,_,S in q['S']: d.line([f(p[0]) for p in S]+[f(S[0][0])],fill=pal[i%10])
        d.text((5,5+12*i),n,fill=pal[i%10])
    for v in np.arange(np.ceil(x0*2)/2,x1,.5): d.line([((v-x0)*s,0),((v-x0)*s,5)],fill='black'); d.text(((v-x0)*s,6),'%g'%v,fill='black')
    for v in np.arange(np.ceil(y0*2)/2,y1,.5): d.line([(im.width-6,(y1-v)*s),(im.width,(y1-v)*s)],fill='black'); d.text((im.width-26,(y1-v)*s-6),'%g'%v,fill='black')
    im.save(out); return im
B=['L2Gear','L2GearBaseRod','L2GearCompressor','L2GearCompressor1','L2GearCompressor2','LeftWheel2Mid','gear_cover_r_l1','gear_cover_r_l2','gear_cover_r_l3']
W=['RGear','LeftGearBaseRod','LeftGearCompressor','LeftGearCompressor1','LeftGearCompressor2','leftgear.hyd1','door1B','door2B','gearbayL','gear_cover_m_l']
N=['NGear','NGearStrut','NoseWheel','nosegrdoor_fl','nosegrdoor_rl']
a=pic(B,0,2,(41,47.5,-.5,4),130,'/dev/null.png') if 0 else None
I=[pic(B,0,2,(41,47,-.5,3.5),120,'shots/a388_p1.png'),pic(W,0,2,(38,42,-1,5),120,'shots/a388_p2.png'),pic(W,1,2,(-7.2,-1.2,-1,5),120,'shots/a388_p3.png'),pic(N,0,2,(8.8,13.6,-.6,3.6),120,'shots/a388_p4.png'),pic(B,1,2,(-4.5,-1,-.5,3.5),120,'shots/a388_p5.png')]
R=Image.new('RGB',(I[0].width+I[1].width+I[4].width,max(I[0].height,I[1].height)+max(I[2].height,I[3].height)),'white'); R.paste(I[0],(0,0)); R.paste(I[4],(I[0].width,0)); R.paste(I[1],(I[0].width+I[4].width,0)); y=max(I[0].height,I[1].height); R.paste(I[2],(0,y)); R.paste(I[3],(I[2].width+20,y)); R.save('shots/a388_p.png'); print(R.size)
