# apart.py <type> ...: the picture's part of apart.mjs: where corners were given a place of their own, the white picture (Default.webp) gets its colour there. Run it again when a picture was brought over anew.
import sys; from PIL import Image,ImageDraw
A=__file__.rsplit('/',1)[0]+'/../../assets/aircraft'
FILL={'e35l':[((1430,892,1700,1000),'#f5f8f7'),((480,1008,496,1024),'#9c8468'),((496,1008,512,1024),'#1c1a19')],'b190':[((224,1008,240,1024),'#f5f5f4')],'pc12':[((360,517,380,533),'#e8e9ea')],'pc24':[((172,244,257,402),'#a1a3a7'),((204,314,224,330),'#f5f5f5')]} # the right winglet and the pipe at the tail; the pink end of the pod on the fin; the aerials on the fin; the frame of a door, with the aerials in it
SOFT={'dh8a':[(8,828,155,908),(424,828,572,908),(840,828,985,908),(1250,828,1396,908)]} # latches on the covers of the engines, much too dark
for t in sys.argv[1:]:
    f=f'{A}/{t}/Default.webp'; im=Image.open(f).convert('RGB')
    for (x0,y0,x1,y1),c in FILL.get(t,[]): ImageDraw.Draw(im).rectangle((x0,y0,x1-1,y1-1),fill=c)
    for b in SOFT.get(t,[]): im.paste(im.crop(b).point([round(245-(245-v)*min(1,max(.35,.35+(v-150)/65*.65))) if v<245 else v for v in range(256)]*3),b)
    im.save(f,quality=95,method=6); print(t,'mended')
