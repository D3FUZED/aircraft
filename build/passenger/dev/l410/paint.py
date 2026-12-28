# usage: paint.py  -> dev/l410/Default.png: a plain white L-410. The soft shading comes from the source's own picture (texture.png, GPL 2), without its airline: whatever has a colour or a letter is filled from beside it.
import sys,numpy as np
from PIL import Image,ImageFilter
def gaussian_filter(a,s): # through Fourier, with the edge repeated
    k=min(int(s*4)+2,a.shape[0]-1); q=np.pad(a.astype('f4'),k,mode='edge'); n=q.shape; e=lambda m:np.exp(-2*(np.pi*s*np.fft.fftfreq(m))**2); return np.fft.irfft2(np.fft.rfft2(q)*e(n[0])[:,None]*np.exp(-2*(np.pi*s*np.fft.rfftfreq(n[1]))**2)[None],n)[k:-k,k:-k].astype('f4')
def binary_dilation(m,iterations=1): return np.asarray(Image.fromarray((m*255).astype('u1')).filter(ImageFilter.MaxFilter(2*iterations+1)))>0
H='/work/w4/'
a=np.asarray(Image.open('/work/originals/flightgear/fgaddon/Aircraft/Let-L410/Models/texture.png').convert('RGB')).astype('f4'); W=a.shape[0]; Y,X=np.mgrid[0:W,0:W]; S=W/1000
box=lambda x0,y0,x1,y1:(X>=x0*S)&(X<x1*S)&(Y>=y0*S)&(Y<y1*S) # in thousandths of the picture
g=a.mean(2); sat=a.max(2)-a.min(2); eng=box(0,441,276,608); g[eng]=a[...,0][eng]*.985
M=(sat>14)&~eng; M|=eng&(a[...,1]>95); paintable=~box(0,868,750,1000)&~box(780,855,1000,1000)&~box(0,18,98,154)&~box(858,310,1000,450)&~box(155,178,236,225)
dark=(g<95)&~eng&~box(530,560,1000,900) # letters, and the plates beside the propellers; the black rubber on wings and tail is drawn again below
M|=binary_dilation((g<150)&box(612,240,650,272),iterations=2)|binary_dilation((g<150)&box(735,220,790,236),iterations=2)|binary_dilation((g<150)&box(605,68,640,78),iterations=2)|binary_dilation((g<205)&box(598,5,864,38)&((sat>8)|(g<70)),iterations=2)
M|=binary_dilation((g<120)&box(440,655,535,685),iterations=3)|binary_dilation((sat>8)&~eng,iterations=3)
xl,yl=((X+.5)/W-.58845)/.05536,((1-(Y+.5)/W)-.75712)/.05536; xr,yr=((X+.5)/W-.40784)/-.05536,((1-(Y+.5)/W)-.60748)/.05536; L=box(190,150,1000,300); R=box(0,300,820,440); L&=~box(0,0,1000,0)
def win(xs,yc,x,y,m,b): return np.any([m&(abs(x-c)<.165+b)&(abs(y-yc)<.185+b) for c in xs],0)
WL=(-3.04,-2.58,-2.11,-1.57,-1.06,-.47,.66); WR=(-3.04,-2.58,-2.11,-1.57,-1.06,-.49,-.02,.47,.94)
M|=win(WL,.215,xl,yl,L,.11)|win(WR,.215,xr,yr,R,.11)
plate=(g<60)&(box(355,140,402,250)|box(590,330,612,402)); M|=binary_dilation(plate,iterations=3)
boot=(g<100)&(box(790,25,905,160)|box(90,175,205,305)|box(0,635,590,665)|box(0,752,592,780)|box(650,600,985,650)|box(650,728,985,775)); boot&=sat<14; boot=np.asarray(Image.fromarray((boot*255).astype('u1')).filter(ImageFilter.MinFilter(13)).filter(ImageFilter.MaxFilter(13)))>0; boot=gaussian_filter(boot.astype('f4'),2.2)>.5; M|=binary_dilation(boot,iterations=5)|binary_dilation((g<100)&(box(790,25,905,160)|box(90,175,205,305)),iterations=4)
M|=binary_dilation((gaussian_filter(g,9)-g>9)&box(612,8,864,37),iterations=2)|binary_dilation((gaussian_filter(g,9)-g>9)&box(612,240,650,272),iterations=2); M&=paintable; v=g.copy(); done=~M; out=np.where(done,v,0)
for s in(3,6,12,24,48,96): # from beside it, the nearest first
    w=gaussian_filter(done.astype('f4'),s); f=gaussian_filter(np.where(done,v,0),s)/np.maximum(w,1e-6); q=~done&(w>.12); v[q]=f[q]; 
    if s==96: v[~done&~q]=212
    done|=q
v=np.where(M,gaussian_filter(v,2),v); p=paintable; v[p]=247*np.clip(v[p]/212,0,1.02)**.62; o=np.repeat(v[...,None],3,2)
o[~p]=a[~p]
def mix(m,c,k): k=np.where(m,np.clip(k,0,1),0)[...,None]; o[:]=o*(1-k)+np.array(c,'f4')*k
mix(p,(52,53,56),gaussian_filter(boot.astype('f4'),.8)); mix(p,(50,52,56),gaussian_filter(plate.astype('f4'),.8))
def ring(x,y,x0,x1,y0,y1,r): dx=abs(x-(x0+x1)/2)-(x1-x0)/2+r; dy=abs(y-(y0+y1)/2)-(y1-y0)/2+r; return np.hypot(np.maximum(dx,0),np.maximum(dy,0))-r+np.minimum(np.maximum(dx,dy),0)
def line(m,d,w=.009,k=.55,c=(104,108,114)): mix(m,c,np.clip((w-abs(d))/.008+.5,0,1)*k)
line(L,ring(xl,yl,-1.33,-.79,-.32,.52,.10)); line(R,ring(xr,yr,-1.33,-.79,-.32,.52,.10)) # the exits over the wing
line(L,ring(xl,yl,.20,1.13,-.79,.70,.12),.010,.7); line(L&(yl>-.79)&(yl<.70)&(xl<.2),ring(xl,yl,-.11,1.13,-.79,.70,.12),.010,.7); line(R,ring(xr,yr,-4.42,-3.66,-.79,.23,.12),.010,.7) # passenger door, crew door
for x,y,m in((xl,yl,L),(xr,yr,R)):
    t=(x+6.19)/.82; line(m,ring(x,y-.045*(t-.5),-6.19,-5.37,-.28,.10,.04),.009,.6)
    for q in(-4.5,2.35,3.34): line(m&(y>-1.1)&(y<.92),x-q,.006,.16)
line(L|R,np.where(L,yl,yr)*0+9)
Image.fromarray(o.round().clip(0,255).astype('u1')).save(H+'dev/l410/Default.png'); print('painted',M.mean().round(3))
