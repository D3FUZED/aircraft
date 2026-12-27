import json; S='/work/w4/'; P='lincolnworks-flightgear/a380-omega/Models/'
slide=dict(out=.42,fwd=1.42); cuts={}
def pax(n,side,z,y): cuts[n]=dict(side=side,z=z,y=y,kind='slide',r=.2,line=0,move=slide,**({'ch':'L' if side<0 else 'R'}))
pax('L1',-1,[5.86,7.04],[5.19,7.40]); pax('L2',-1,[15.91,17.09],[5.19,7.42]); pax('L4',-1,[44.32,45.49],[5.19,7.42]); pax('L5',-1,[53.18,54.36],[5.19,7.42]); pax('U1',-1,[20.45,21.65],[8.25,10.32]); pax('U3',-1,[48.78,49.97],[8.25,10.32])
pax('R1',1,[5.73,6.90],[5.07,7.22]); pax('R2',1,[15.78,16.96],[5.07,7.27]); pax('R4',1,[44.16,45.36],[5.07,7.27]); pax('R5',1,[53.03,54.24],[5.07,7.27]); pax('U1R',1,[20.32,21.53],[8.09,10.14]); pax('U3R',1,[48.64,49.84],[8.09,10.14])
cargo=lambda a:dict(axis='z',angle=a,pivot='top')
cuts['C1']=dict(side=1,z=[10.17,13.25],y=[2.72,4.92],kind='cargo',r=.12,line=0,move=cargo(118)); cuts['C2']=dict(side=1,z=[46.87,49.65],y=[2.75,4.92],kind='cargo',r=.12,line=0,move=cargo(118)); cuts['C3']=dict(side=1,z=[50.54,51.64],y=[3.14,3.75],kind='cargo',r=.1,line=0,move=cargo(-88))
OW=S+'dev/own/a380/'; L=lambda f:dict(paint=OW+'livery_'+f+'.png')
C=dict(need=1,showUp='(?i)door|cover',rows=.42,halfwidth=3.9,bodies=[dict(file=S+'xml/a388.ac',xml=['xml/a388.xml'])],main=['F-WWDD.png','livery_fin.png'],drop='^(static_disc|shadow)',
 textures={'F-WWDD.png':None,'livery_fin.png':None,**{f'wing_{k}.png':OW+'wing.png' for k in 'abcdefg'},**{t:OW+t for t in('tail.png','landing-gears.png','extra.png','rr_fan.png')}},low={'landing-gears.png':34,'livery_fin.png':20,'extra.png':26,'tail.png':14,**{f'wing_{k}.png':14 for k in 'abcdefg'}},asglass='^windscreen$',
 cuts=cuts,cutfrom='^(fuselage_|bodyfairing)$',real=[72.72,79.75],realHeight=24.09,
 liveries={n:L(n) for n in ('Default','Emirates','BritishAirways','Singapore','Lufthansa','AirFrance','Qantas','Etihad')})
json.dump(C,open(S+'cfg/a388.json','w'),indent=1)
