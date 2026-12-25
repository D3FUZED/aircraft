# usage: e295_paint.py <livery.png of the E190> <out.png>: the E190 picture for the longer E195-E2 body: plain columns are put in before and behind the wing, right side, left side and loose parts (engine covers) get a third of the height each
import sys,numpy as np
from PIL import Image
I=Image.open(sys.argv[1]).convert('RGB'); 
if I.width>2048: I=I.resize((2048,1024),Image.LANCZOS)
# names of the longer type: [box in the 2048 px picture, text, colour, font]
from PIL import ImageDraw,ImageFont
TX={'KLC':[((303,419,379,430),'EMBRAER 195-E2',(0,60,125),'Bold'),((1628,833,1704,843),'EMBRAER 195-E2',(0,60,125),'Bold'),((544,404,604,417),'PH-NXA',(255,255,255),'Bold'),((1402,817,1461,831),'PH-NXA',(255,255,255),'Bold')],'HEL':[((470,403,540,418),'HB-AZI',(20,20,22),'Medium'),((1465,818,1534,832),'HB-AZI',(20,20,22),'Medium')]}
import os
for (x0,y0,x1,y1),t,c,f in TX.get(os.path.basename(sys.argv[1])[:-4],[]):
    b=np.asarray(I).copy(); r=b[y0-3:y1+3,x0-4:x1+4]; e=np.concatenate([r[0],r[-1]]); r[:]=np.linspace(r[0].astype(float),r[-1].astype(float),len(r)).round(); I=Image.fromarray(b)
    Q=8; h=y1-y0; fo=ImageFont.truetype('/usr/share/fonts/opentype/inter/Inter-%s.otf'%f,int(h*Q*1.18)); l,tp,rr,bt=fo.getbbox(t); m=Image.new('L',(rr-l,bt-tp)); ImageDraw.Draw(m).text((-l,-tp),t,font=fo,fill=255); w=int((x1-x0)*(1.18 if 'E2' in t else 1)); m=m.resize((w,h),Image.LANCZOS); xx=x0 if x0<1000 and 'E2' not in t else x1-w if 'E2' in t and x0<1000 else x0; I.paste(c,(xx,y0),m)
a=np.asarray(I).astype('f4'); H,W=a.shape[:2]; W2,OF=1.14,.06; PAS,PB=[float(q) for q in sys.argv[3].split(',')] if len(sys.argv)>3 else [-3.9],float(sys.argv[4]) if len(sys.argv)>4 else 4.9; DA,DB=2.75,2.92; N=int(round(W*W2)); out=np.zeros((3*H,N,3),'f4')
xn=lambda x:np.where(x<PA-DA,x+DA,np.where(x<PA,PA,np.where(x<=PB,x,np.where(x<PB+DB,PB,x-DB))))
u=(np.arange(N)+.5)/N*W2-OF
for tile,s,c in ((0,-1,.793),(1,1,.186)):
    PA=PAS[min(tile,len(PAS)-1)] # right,left
    x=(u-c)/(s*.0246)-12.96; x0=xn(x); uo=c+s*.0246*(x0+12.96); px=(uo*W-.5).clip(0,W-1.01); i=px.astype(int); f=(px-i)[None,:,None]; t=a[:,i]*(1-f)+a[:,i+1]*f
    for P in (PA,PB): # plain columns: the middle value of half a metre around the place where the body grows
        m=x0==P; q=((c+s*.0246*(np.linspace(P-.3,P+.3,25)+12.96))*W).astype(int).clip(0,W-1); t[:,m]=np.median(a[:,q],1)[:,None]
    out[tile*H:(tile+1)*H]=t
out[2*H:,:W]=a
Image.fromarray(out.round().clip(0,255).astype('u1')).save(sys.argv[2])
