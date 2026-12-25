from PIL import Image,ImageDraw
W='/work/w4/dev/b76f/'
L=('UPS','FedEx','DHL','AmazonAir','ATI','Default')
S=Image.new('RGB',(1940,6*260)); d=ImageDraw.Draw(S); T=Image.new('RGB',(1940,6*330)); e=ImageDraw.Draw(T)
for i,a in enumerate(L):
    m=Image.open(W+f'paint/{a}.png')
    S.paste(m.crop((0,3620,1650,4040)).resize((967,246),Image.LANCZOS),(0,i*260)); S.paste(m.crop((2330,680,4096,1080)).resize((967,219),Image.LANCZOS),(972,i*260)); d.text((480,i*260+3),a,fill=(255,0,0))
    T.paste(m.crop((2500,3300,4096,4040)).resize((690,320),Image.LANCZOS),(0,i*330)); T.paste(m.crop((0,330,1600,1080)).resize((690,323),Image.LANCZOS),(700,i*330)); T.paste(m.crop((3000,2400,3960,2800)).resize((540,225),Image.LANCZOS),(1395,i*330)); e.text((480,i*330+3),a,fill=(255,0,0))
S.save(W+'look/pal2.png'); T.save(W+'look/pal3.png')
