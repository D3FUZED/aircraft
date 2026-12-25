# writes cfg/c208.json: doors, hold and cockpit that follow the skin, liveries
import sys,json; W4='/work/w4'; sys.path[:0]=[W4,W4+'/dev/c208']
import bpy,numpy as np; from mathutils.bvhtree import BVHTree; from acn import parse; from doors import *
V=[];F=[]
for o in parse(W4+'/xml/c208.ac')[0]:
    if o['name'] in('Hull','Glass'): b=len(V); V+=[(v[0],-v[2],v[1]) for v in o['V']]; F+=[[b+q[0] for q in s] for _,_,s in o['S']]
bv=BVHTree.FromPolygons(V,F)
def half(x,z): 
    r=[bv.ray_cast((x+.001,s*3,z),(0,-s,0),2.95)[0] for s in(-1,1)]; r=[abs(q[1]) for q in r if q]; return min(r) if r else None
def roof(x,y): q=bv.ray_cast((x+.001,y,1.6),(0,0,-1),2)[0]; return q[2]
def section(x,fl,sh,wall=.055): # floor edge, two wall points, shoulder, ceiling edge
    if -2.4<x<-.2: h=lambda z:min(half(x,min(z,.9)),.87) # under the wing root the skin is open
    else: h=lambda z:half(x,z)
    rf=roof(x,.3) if not -2.35<x<-.25 else 1.29; sh=min(sh,rf-.10); L=[(h(fl)-wall,fl),(h(.15)-wall,.15),(h(.85)-wall,.85),((h(sh+.02) if not -2.4<x<-.2 else .72)-wall-.015,sh),(.30,rf-.05)]
    return dict(z=round(x-NOSE,3),p=[[round(a,3),round(b-GR,3)] for a,b in L])
hold=[section(x,SILL,1.06) for x in(-2.25,-.6,-.07,.56,1.19,1.7,2.1)]; pit=[section(x,.055,1.065) for x in(-3.55,-3.235,-2.478,-2.33)]
for q in hold+pit: print(round(q['z']+NOSE,2),q['p'])
g=lambda a,b,c,d,e,f,col:[a,b,round(c-GR,3),round(d-GR,3),round(e-NOSE,3),round(f-NOSE,3),col]; seat,frame,panel=[58,62,72],[88,90,94],[40,42,46]; B=[]
for s in(-.40,.40): B+=[g(s-.23,s+.23,.27,.39,-3.02,-2.56,seat),g(s-.22,s+.22,.39,.93,-2.60,-2.49,seat),g(s-.17,s+.17,.03,.27,-2.95,-2.62,frame)]
B+=[g(-.78,.78,.34,.72,-3.54,-3.47,panel),g(-.12,.12,.06,.34,-3.54,-3.2,panel)]
P=W4+'/dev/c208/paint/'; mv=dict(M1=dict(hinge='top',angle=100),C1=dict(hinge='front',angle=168,gap=.012),L1=dict(hinge='front',angle=80,gap=.01),R1=dict(hinge='front',angle=80,gap=.01),C2=dict(hinge='bottom',angle=152,gap=.01),C3=dict(hinge='bottom',angle=152,gap=.01))
kd=dict(M1='main',C1='cargo',L1='swing',R1='swing',C2='pod',C3='pod'); cuts={}
for d,(s,q) in D.items():
    a=np.array(poly(q)); cuts[d]=dict(only='^Pod$' if kd[d]=='pod' else '^Hull$',side=s,z=[float(a[:,0].min()),float(a[:,0].max())],y=[float(a[:,1].min()),float(a[:,1].max())],poly=poly(q),kind=kd[d],r=.05,line=0,thick=.028 if kd[d]=='pod' else .045,move=mv[d],ch='C' if d[0] in'MC' else d[0],**({'depth':1.3} if kd[d]=='pod' else {}))
for d,s_ in(('L1',-1),('R1',1)): # the window seen from inside
    q=[(x+.0007,z) for x,z in WINDOW]; cuts[d]['pane']=[[round(s_*(half(x,z)-.045-.012),4),round(z-GR,4),round(x-NOSE,4)] for x,z in q]
cuts['M1']['axisy']=round(.35-GR,3)
C=dict(bodies=[dict(file='xml/c208.ac')],main=['c208-side.png'],textures={'c208-side.png':None,'c208-wing.png':P+'wing.png','c208-tyre.png':P+'tyre.png'},drop='^$',gear='^$',glass='^Glass$',metal='^$',dark='^$',doors={},cuts=cuts,cutfrom='^(Hull|Pod)$',normals='xml/c208_normals.npz',real=[12.68,15.87],rows=.86,metres={'c208-side.png':[4096/300,3072/300],'c208-wing.png':[1024/120]*2},
  rooms=[dict(doors=['M1','C1'],st=hold,tracks=[-.38,.38]),dict(doors=['L1','R1'],st=pit,wall=[176,176,170],floor=[70,72,76],boxes=B)],keepAll=1,keep='^(Propeller|Lamps)$',low={'c208-wing.png':80,'c208-tyre.png':150},crease=40,liveries={n:dict(paint=P+n+'.png') for n in('FedEx','Default')})
json.dump(C,open(W4+'/cfg/c208.json','w'),indent=1)
