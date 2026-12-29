# look.py -> shots/rjs.json: the front door and its steps, from closed to open. Then: NODE_PATH=... node shot.js shots/rjs.json
import json; S0=dict(view='stand',set=[['#type','rj85'],['#paint','Default'],['#phase','parked']],gear=0)
z=-9.96-34+28.57/2; V=[(o,[-7.5,2.6,z-3.2],[-1.6,2.2,z]) for o in(0,.45,.6,.75,.9,1)]+[(1,[-4.5,3.6,z+2.2],[-2.2,1.2,z]),(1,[-9,1.2,z],[-1.6,2,z]),(.55,[-5.5,2.8,z+1.],[-1.6,2.4,z])]
json.dump(dict(w=640,h=430,bare=1,shots=[dict(S0,open=o,pos=p,tgt=t,out='shots/rjs_%d.png'%i) for i,(o,p,t) in enumerate(V)]),open('shots/rjs.json','w'))
