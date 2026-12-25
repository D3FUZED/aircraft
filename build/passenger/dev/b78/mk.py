# writes cfg/b789.json, cfg/b788.json, cfg/b78x.json
import json
W='/work/w4/'; D=W+'dev/b78/'
I='iskenderwang/787-family/Models/'; M='/work/originals/'
G=3.7604 # ground under the parked aircraft in the model's own height
# painted door frames (outer edge), measured in the 8k pictures by dev/b78/rings.py: metres from the nose
Z={'9':[(5.564,6.946),(17.816,19.198),(35.030,36.412),(49.118,50.499)],'8':[(5.572,6.954),(14.570,15.952),(31.784,33.166),(43.341,44.723)],'10':[(5.570,6.952),(20.836,22.218),(38.050,39.432),(54.668,56.050)]}
DROP=json.load(open(W+'cfg/_common.json'))['default']['drop'].replace('|enginecore','')+'|^eng[12]fan1$' # the core of the engines stays: one can look into them from behind
NOSE={'9':-28.98182,'8':-25.73576,'10':-32.00201} # nose tip in the model's own metres
def cfg(n,length,liv,**extra):
    i=.02; cuts={}
    for k,(a,b) in enumerate(Z[n]):
        for s,sd in(('L',-1),('R',1)): cuts[f'{s}{k+1}']=dict(side=sd,z=[round(a+i,3),round(b-i,3)],y=[round(1.071+i+G,3),round(3.126-i+G,3)],kind='slide',r=.13,line=0,move=dict(out=.42,fwd=1.5))
    cuts={k:cuts[k] for k in ('L1','L2','L3','L4','R1','R2','R3','R4')}
    cg=lambda p,a:dict(parts=p,kind='cargo',move=dict(axis='z',angle=a,pivot='top'))
    main=list(dict.fromkeys([f'787-{n}.png','787-10.png']))
    c=dict(drop=DROP,bodies=[dict(file=D+f'787-{n}.ac',xml=[I+'animation-common.xml',I+f'787-{n}-GEnx.xml']),dict(file=I+'GEnx.ac'),dict(file=D+'ducts.ac')],main=main,
      textures={**{m:None for m in main},'GEnx.png':I+'GEnx.png','wings.png':I+'wings.png','landing-gears.png':D+'landing-gears.png'},
      doors=dict(C1=cg('^fwdcargodoor',118),C2=cg('^aftcargodoor',118),C3=cg('^bulkcargodoor',-88)),cuts=cuts,cutfrom='^fuselage$',
      bind=[[r'gear/gear\[[12]\]/compression-norm','G',[[0,.333],[.07,0],[1,0]]],[r'gear/gear\[0\]/compression-norm','G',[[0,.0128],[.07,0],[1,0]]]],
      wells=[dict(x=[round(a-1.36,3),round(a+1.36,3)],z=[round(-6.83-NOSE[n],3),round(-6.81-NOSE[n],3)],y=[2.633-1.36,2.633+1.36],c=[40,42,45]) for a in(-9.4133,9.4133)],real=[length,60.12],realHeight=17.02,rows=.95,low={'wings.png':7,'GEnx.png':15,'landing-gears.png':18},liveries=liv); c.update(extra); return c
own=lambda t,n,**k:dict(paint=D+f'{t}_{n}.png',**k)
EP=lambda n:{'GEnx.png':D+f'GEnx_{n}.png'} # engine pictures by dev/b78/cowl.py
KE={'GEnx.png':I+'Liveries-engines/KLM.png'}
T={'b789':cfg('9',62.81,{'Default':dict(paint=I+'787-9.png'),'JAL':own('b789','JAL'),'KLM':dict(paint=I+'Liveries-9/GEnx/KLM.png',tex=KE),'BritishAirways':own('b789','BritishAirways',tex=EP('BA')),'UnitedAirlines':own('b789','UnitedAirlines',tex=EP('United')),'AirCanada':own('b789','AirCanada',tex=EP('AC')),'AmericanAirlines':own('b789','American',tex=EP('American'))}),
 'b788':cfg('8',56.72,{'Default':dict(paint=I+'787-8.png'),'UzbekistanAirways':own('b788','UzbekistanAirways',tex=EP('Uzbek')),'LOT':own('b788','LOT'),'JAL':own('b788','JAL'),'UnitedAirlines':own('b788','UnitedAirlines',tex=EP('United'))}),
 'b78x':cfg('10',68.28,{'Default':dict(paint=I+'787-10.png'),'KLM':dict(paint=M+'iskenderwang/787-family/Models/Liveries-10/GEnx/KLM.png',tex=KE),'UnitedAirlines':dict(paint=M+'naviat-dev/fg-liveries/787/Liveries-10/GEnx/UAL-2019.png',tex=EP('United'))})}
for k,c in T.items(): json.dump(c,open(W+f'cfg/{k}.json','w'),indent=1)
