# makes the E-jet paint sheets of this folder: Air Canada and Delta (E175), Lufthansa, LOT and Finnair (E190). usage: paint.py [aca dal dlh fnn lot lot2] (lot2: the LOT sheet that keep.py lengthens for the E195-E2)
# sources: own drawing (draw.py) and FlightGear's background aircraft, fgdata AI/Aircraft/E70/Textures/{AirCanada,Delta}, E90/Textures/{Lufthansa,LOT,Finnair} (Ian(Yves) Tolosa, GPL v2)
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from draw import *
from finnair import NAME,HOLES,SIGN
def sheet(f): return Image.open(FG+f).convert('RGB')
PALE=(230,230,230)
def aca():
    s=Sheet('e175').bare(); G=sheet('E70/Textures/AirCanada/ERJ175-tex.png'); blk=(18,18,20); red=(222,32,40); q=FGM['e175']['s']
    base=s.img.copy(); s.img[s.fin|s.ok&(s.y<1.73)]=blk; base[~s.fin]=s.img[~s.fin]; g=s.cockpit(); s.put(s.ok&~s.fin&(g<.12),blk)
    s.engines(); s.tips(blk); s.tailplate(10.9,13.75,3.93,.27,(178,184,188))
    for sd in 'LR':
        l=sd=='L'; c=(918,855) if l else (106,131.5)
        s.art(sd,G,(874,812,962,898) if l else (62,88,150,175),[(0,0,0),(228,36,44),PALE],[None,red,None],(c,s.finpt(sd,*c)),1.03,s.side(sd)&s.fin) # maple leaf in its ring
        s.art(sd,G,(228,908,446,928) if l else (578,184,797,204),[PALE,(0,0,0)],[None,blk],((230,928),(-8.62,3.84)) if l else ((794,204),(8.62,3.84)))
        s.art(sd,G,(228,951,348,980) if l else (676,227,796,256),[PALE,(0,0,0),(228,36,44)],[None,blk,red],((230,966),(-8.62,2.835)) if l else ((794,242),(8.62,2.835)),.93)
        s.flag2(sd,G,(644,911,668,923) if l else (354,187,378,199),(3.95,3.86) if l else (-4.55,3.86)) 
        s.text(sd,'C-FRQN',.24,4.72 if l else -6.2,3.89,blk,'free','Bold',track=.06); s.text(sd,'EMBRAER 175',.14,6.25 if l else -6.25,2.72,blk,'inter','BoldItalic',align='r' if l else 'l')
        s.text(sd,'393',.30,13.8 if l else -13.8,9.2,(235,235,235),'inter','Bold',align='c',where=s.side(sd)&s.fin)
    s.standing(base); s.details(); return s.save('e175_AirCanada.png')
def widget(s,w,red,dark,blue): # Delta's folded triangle: straight lines, their places (z,y in metres) measured on the background aircraft's fin
    L=lambda p,q:(lambda z:p[1]+(z-p[0])*(q[1]-p[1])/(q[0]-p[0])); up,lo,fr,dv,ld=L((14.58,7.765),(13.02,6.855)),L((14.493,7.153),(13.488,6.49)),L((10.905,7.017),(12.11,4.636)),L((11.304,7.808),(12.933,6.83)),L((14.389,5.894),(13.523,6.464))
    at=lambda p,q,y:p[0]+(y-p[1])*(q[0]-p[0])/(q[1]-p[1]); a,b=((12.899,6.592),(12.682,4.466)),((13.436,6.337),(13.15,4.466)); K=(12.945,up(12.945)); M=(13.452,lo(13.452))
    s.poly([(at((10.905,7.017),(12.11,4.636),8.46),8.46),(17,8.51),(17,4),(at((10.905,7.017),(12.11,4.636),4),4)],dark,w); s.poly([(9,dv(9)),K,(17,up(17)),(17,8.51),(9,8.40)],red,w); s.poly([M,(17,lo(17)),(17,ld(17))],red,w)
    s.poly([K,(17,up(17)),(17,lo(17)),M,(at(*b,4),4),(at(*a,4),4)],blue,w); s.poly([(9,8.40),(17,8.51),(17,12),(9,12)],blue,w); f=(10.905,7.017),(12.11,4.636); s.poly([(at(*f,12),12),(at(*f,4),4),(0,4),(0,12)],blue,w)
def dal():
    s=Sheet('e175').bare(); G=sheet('E70/Textures/Delta/ERJ175-tex.png'); blue=(13,57,104); B=(13,57,104)
    base=s.img.copy(); s.img[s.fin|s.ok&(s.y<1.93-1.04*(s.z/15.6)**2)]=blue; s.engines(blue); s.tips(blue); s.tailplate(10.9,13.75,3.93,.27,(178,184,188))
    for sd in 'LR':
        l=sd=='L'; widget(s,s.side(sd)&s.fin,(218,28,50),(150,26,48),blue)
        s.art(sd,G,(228,912,340,930) if l else (681,188,796,205),[PALE,B,(224,28,52),(152,27,49)],[None,blue,(218,28,50),(150,26,48)],((231,929),(-8.58,3.83)) if l else ((794,205),(8.55,3.83)))
        s.art(sd,G,(302,942,394,954),[PALE,B],[None,blue],((305,953),(-6.1,3.02)) if l else ((391,953),(9.55,3.02)))
        s.flag(sd,'US',4.35 if l else -4.35,3.88,.25,'l' if l else 'r'); s.text(sd,'N602CZ',.235,4.98 if l else -6.33,3.89,blue,'free','Bold',track=.03); s.text(sd,'EMBRAER 175',.15,7.75 if l else -9.6,3.72,blue,'inter','BoldItalic')
        s.text(sd,'602',.28,13.75 if l else -13.75,9.2,(235,235,235),'inter','Bold',align='c',where=s.side(sd)&s.fin)
    s.standing(base); s.details(); return s.save('e175_Delta.png')
def bird(): # Lufthansa's crane, drawn with straight and smooth lines; corners measured on the background aircraft's fin (unit: a pixel there, from (62,100))
    o=lambda *p:[(x-62,y-100) for x,y in p]
    body=[o((65,109),(70,108.25),(77,107.9),(83,107.85),(87.9,107.9)),o((87.9,107.9),(88.7,109.7),(90.1,111.7),(92,113.5),(94.5,114.65),(97.5,115.05),(100.5,114.75),(103.4,113.7),(106.9,111.8),(113.9,107.9)),o((113.9,107.9),(115.5,107.2),(118.9,106.7)),o((118.9,106.7),(118.4,107.75)),o((118.4,107.75),(113,109.9),(108,112.6),(104,115.1),(100,117.9),(96,120.6),(92,122.9),(88,125),(84,126.75),(80,128.1),(76.4,129.2)),o((76.4,129.2),(74,127.2)),o((74,127.2),(78,126.6),(82,125.2),(86,123.1),(88.7,121.1),(90.1,119.7)),o((90.1,119.7),(89.3,118.9),(87.4,118.25),(84.5,117.8),(80,117.5),(76,117.7),(72.3,118.2)),o((72.3,118.2),(65,109))]
    bill=[o((98.8,113.4),(104.5,110.35),(109,108.05),(112.2,106.4)),o((112.2,106.4),(113.8,106.4)),o((113.8,106.4),(113.9,109.1)),o((113.9,109.1),(106.9,111)),o((106.9,111),(101.5,113.5),(99.6,113.9))]
    f1=[o((60,111),(66.3,110.45),(73,109.75),(81,109.35)),o((81,109.35),(81,110.8)),o((81,110.8),(74,110.95),(67.1,111.55),(60,112.3))]; f2=[o((60,113.6),(68.2,113),(75,112.35),(81.9,112.1)),o((81.9,112.1),(81.9,113.05)),o((81.9,113.05),(75,113.25),(68.9,113.8),(60,114.8))]; f3=[o((60,115.6),(69.8,115.05),(77,114.9),(84,114.95)),o((84,114.95),(84,115.85)),o((84,115.85),(77,115.8),(70.9,116.1),(60,116.8))]
    return mark([body,bill],[f1,f2,f3],62,34)
def dlh():
    s=Sheet('e190').bare(); G=sheet('E90/Textures/Lufthansa/E90-tex.png'); H=sheet('E90/Textures/LOT/E90-tex.png'); navy=(5,22,77); wt=(246,247,248); B=bird(); C={'L':(931.4,849.6),'R':(92.4,114.5)}
    s.poly([(11.89+.829*6,12),(11.89-.829*6,0),(19,0),(19,12)],navy,s.ok); s.img[s.fin&(s.y>6.05)]=navy; s.engines(); s.tips(); s.tailplate(12.9,16.7,3.92,.29,(178,184,188))
    for sd in 'LR':
        l=sd=='L'; c=C[sd]
        def crane(at,k,col,m): s.stamp(sd,B,8,(30.4,14.5),at,k,col,m); s.ring(at,29.9*k/27.2,1.25*k/27.2 if k>1 else .022,col,m)
        crane(s.finpt(sd,*c),1.12,wt,s.side(sd)&s.fin)
        crane((-14.0 if l else 14.15,2.74),.27,navy,s.side(sd)) # small one near the front door
        xm,_=s.tipmid(sd,3.62); crane((xm,3.62),.155,navy,s.tips_&(s.left if l else ~s.left))
        s.text(sd,'Lufthansa',.61,-10.9 if l else 10.88,3.83,navy,'free','Bold',align='l' if l else 'r')
        s.text(sd,'Operated by',.125,-10.86 if l else 10.84,3.10,navy,'free','Bold',align='l' if l else 'r'); s.text(sd,'Lufthansa CityLine',.15,-10.86 if l else 10.84,2.86,navy,'free','Bold',align='l' if l else 'r')
        s.raw(sd,H,(116.4,909.5,138.5,932.5) if l else (884.2,173.5,906.6,197.5),((126.3,920.6),(-13.62,3.58)) if l else ((895.4,185.6),(13.85,3.58)))
        s.text(sd,'D-AECH',.25,6.55 if l else -8.12,2.90,navy,'free','Bold',track=.04); s.flag(sd,'DE',8.2 if l else -8.76,2.90,.25)
        s.text(sd,'Embraer 190',.13,10.55 if l else -10.55,3.3,(236,238,242),'inter','Medium',align='l' if l else 'r')
    s.details(); return s.save('e190_Lufthansa.png')
def lotword(): # LOT's word, drawn: straight edges and round O; corners measured on the background aircraft's engine cover (unit: a pixel there, from (78,619))
    o=lambda *p:[(x-78,y-619) for x,y in p]; C=(107.67,631.96); lc=[(96.6,635.9),(96.0,634.4),(95.67,632.9),(95.66,631.4),(95.86,629.9),(96.3,628.3),(97.05,626.6),(98.2,625),(99.8,623.55),(101.7,622.4),(103.8,621.7),(106.12,621.45)]; rc=[(2*C[0]-x,2*C[1]-y) for x,y in lc]
    a=[o((85.87,621.45),(93.55,621.45)),o((93.55,621.45),(89.42,635.9)),o((89.42,635.9),lc[0]),o(*lc),o(lc[-1],(142.68,621.45)),o((142.68,621.45),(140.8,628.01)),o((140.8,628.01),(133.6,628.01)),o((133.6,628.01),(129.47,642.47)),o((129.47,642.47),(121.78,642.47)),o((121.78,642.47),(125.9,628.01)),o((125.9,628.01),rc[0]),o(*rc),o(rc[-1],(79.87,642.47)),o((79.87,642.47),(85.87,621.45))]
    return mark([a],[[o(*[(C[0]+4.38*np.cos(t),C[1]+4.38*np.sin(t)) for t in np.linspace(0,2*np.pi,49)])]],67,26)
def lot(name='e190_LOT.png',plain=0):
    s=Sheet('e190',.036 if plain else .024).bare(); T=lotword(); G=sheet('E90/Textures/LOT/E90-tex.png'); bl=(20,45,112); wt=(246,247,248); W3=(255,255,255); B1=(26,50,110); B2=(15,43,114); C={'R':(82.3,94.4)}; q=FGM['e190']['s']
    base=s.img.copy(); s.img[s.fin]=bl; s.engines(); s.tips(bl); s.tailplate(12.9,16.7,3.92,.29,(178,184,188)); G2=G.transpose(Image.FLIP_LEFT_RIGHT)
    for sd in 'LR':
        l=sd=='L'; w=s.side(sd); K=sheet_ring(G,sd); c=K; b=(c[0]-45,c[1]-45,c[0]+45,c[1]+45)
        def crane(at,k,m): s.art(sd,G,b,[B2,W3],[None,wt],(c,at),k,m,disc=42,grey=11); s.ring(at,41.6*k/q,2.8*k/q,wt,m)
        xm,_=s.tipmid(sd,3.62); fp=s.finpt(sd,*c); crane((fp[0]+(.08 if l else -.08),fp[1]-.03),.91,w&s.fin); crane((xm,3.62),.112,s.tips_&(s.left if l else ~s.left))
        z=10.75 if plain else 10.45; s.poly([(z,4.275),(z,4.255),(16.9,4.00),(16.9,4.20)],(222,20,30),w&~s.fin)
        X=1.087; x1=-11.62 if l else 11.85; c=(4.6 if l else 64.6,23.6)
        s.stamp(sd,T,8,c,(x1/X,2.17),2.216,bl,w,0,(s.sx/X,s.y)) # large title
        ex,ey,em=s.onengine(sd); s.stamp(sd,T,8,(34.5,13),(.55 if l else -.55,.02),.38,bl,em,0,(ex,ey))
        x2=-5.65 if l else .80; o=dict(pal=[W3,(5,30,105),(190,190,190)],out=[None,bl,None])
        s.art(sd,G,(347,902,414,917),at=((349.5,915.5),(x2,3.93)),**o); s.art(sd,G,(601,167.6,682,181.8),at=((602.4,180.4),(x2+(416.2-349.5)/q,3.93)),**o)
        s.raw(sd,G,(116.4,909.5,138.5,932.5) if l else (884.2,173.5,906.6,197.5),((126.3,920.6),(-13.62,3.58)) if l else ((895.4,185.6),(13.85,3.58)))
        if not plain: s.text(sd,'SP-LMA',.26,8.86 if l else -8.86,2.98,(18,18,20),'free','Bold',align='r' if l else 'l',track=.04); s.flag(sd,'PL',7.12 if l else -7.12,2.99,.24,'r' if l else 'l')
        s.text(sd,'EMBRAER 195-E2' if plain else 'EMBRAER 190',.16,10.5 if l else -10.5,3.46,(18,18,20),'inter','BoldItalic',align='l' if l else 'r')
    s.standing(base); s.details(not plain); return s.save(name) # the longer body has its windows elsewhere: bake.py paints them
def fnn():
    s=Sheet('e190').bare(); bl=(11,21,96); T=mark(NAME,HOLES,394,48); Z=mark(SIGN,[],220,60); s.engines(); s.tips(); s.tailplate(12.9,16.7,3.92,.29,(178,184,188))
    for sd in 'LR':
        l=sd=='L'; w=s.side(sd); s.stamp(sd,T,8,(4.2 if l else 383.6,41.7),(-11.6 if l else 11.68,2.87),1.,bl,w,0); c=(909.3,823.7) if l else (114,89); s.stamp(sd,Z,8,(74,23),s.finpt(sd,*c),1.,bl,w&s.fin)
        x=4.35 if l else -6.55; f=s.flag(sd,'FI',x,3.86,.2)+.12; f+=s.text(sd,'OH-LKF',.2,x+f,3.86,bl,'free','Bold',track=.04)+.12; s.flag(sd,'EU',x+f,3.86,.2); s.text(sd,'EMBRAER 190',.15,x,2.98,bl,'inter','BoldItalic')
        q=(-11.72 if l else 11.72,2.62); d=np.hypot(s.sx-q[0],s.y-q[1]); m=w&~s.fin&(d<.18); sh=(1-np.hypot(s.sx-q[0]+.05,s.y-q[1]-.05)/.24).clip(0,1)[...,None]; s.put(m,np.array((30,30,120),'f4')*(1-sh)+np.array((130,140,215),'f4')*sh,(.5+(.15-d)/s.mpp).clip(0,1)) # round mark of the alliance
    s.details(); return s.save('e190_Finnair.png')
def sheet_ring(G,sd): return (82.3,94.4) if sd=='R' else (940.4,829.6)
if __name__=='__main__':
    J=dict(aca=aca,dal=dal,dlh=dlh,fnn=fnn,lot=lot,lot2=lambda:lot('e2/LOT_190.png',1)); os.makedirs(OUT+'e2',exist_ok=True)
    for n in sys.argv[1:] or J: J[n]()
