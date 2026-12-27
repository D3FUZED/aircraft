# makes xml/a388.xml: gear movements of the FlightGear A380-omega (Models/A380.xml), checked and tidied.
# kept from the source: hinge lines, angles and timing of the nose gear, wing gear and all gear doors. Own: oleo travel (parked height), torque links that follow it,
# body gear that swings back and up (the source only lifts it straight up), door timing of the body gear.
import math,sys
A=[]
def anim(k,names,g,ent,axis=None,cen=None,line=None):
    o=''.join(f'<object-name>{n}</object-name>' for n in names); e=''.join(f'<entry><ind>{a}</ind><dep>{b:g}</dep></entry>' for a,b in ent)
    if line: ax='<axis>'+''.join(f'<{q}{i+1}-m>{line[i][j]}</{q}{i+1}-m>' for i in(0,1) for j,q in enumerate('xyz'))+'</axis>'; c=''
    else: ax='<axis>'+''.join(f'<{q}>{v}</{q}>' for q,v in zip('xyz',axis))+'</axis>'; c='' if cen is None else '<center>'+''.join(f'<{q}-m>{v:.4f}</{q}-m>' for q,v in zip('xyz',cen))+'</center>'
    A.append(f'<animation>\n <type>{k}</type>\n {o}\n <property>gear/gear[{g}]/position-norm</property>\n <interpolation>{e}</interpolation>\n {c}{ax}\n</animation>')
rot=lambda *a,**k:anim('rotate',*a,**k); mov=lambda *a,**k:anim('translate',*a,**k); Y=(0,1,0); Z=(0,0,1)
TOUCH=.93 # from here to 1 the wheels carry the weight
# nose gear: forwards
for s,g in (('l',-1),('r',1)):
    rot([f'nosegrdoor_f{s}'],0,[(0,0),(.25,110*g),(.75,110*g),(1,0)],line=((10.0835,.7332*g,2.9678),(11.4415,.7333*g,2.7260)))
    rot([f'nosegrdoor_r{s}'],0,[(0,0),(.15,0),(.55,65*g),(1,70*g)],line=((11.4415,.7333*g,2.7260),(12.9565,.7334*g,2.5648)))
rot(['NGear','NGearStrut','NoseWheel'],0,[(0,105),(.25,105),(.75,0),(1,0)],axis=Y,cen=(12.64,0,2.96))
UP=dict(n=float(sys.argv[2]),w=float(sys.argv[3]),b=float(sys.argv[4]))
mov(['NGearStrut','NoseWheel'],0,[(0,0),(TOUCH,0),(1,UP['n'])],axis=Z)
def links(p,k,q,up): # torque links: upper hinge p, knee k, lower hinge q (x,z); lower hinge goes up. -> turn of the upper link round p, turn of the lower link round its lower hinge
    a,b=math.dist(p,k),math.dist(k,q); q2=(q[0],q[1]+up); d=math.dist(p,q2); al=math.atan2(q2[1]-p[1],q2[0]-p[0]); ca=(a*a+d*d-b*b)/(2*a*d); best=None
    for s in(1,-1):
        t=al+s*math.acos(max(-1,min(1,ca))); k2=(p[0]+a*math.cos(t),p[1]+a*math.sin(t))
        if best is None or k2[0]<best[0]: best=k2
    an=lambda o,v:math.atan2(v[1]-o[1],v[0]-o[0]); w=lambda r:(math.degrees(r)+180)%360-180
    return w(-(an(p,best)-an(p,k))),w(-(an(q2,best)-an(q,k))) # round +y the turn from x (back) to z (up) is negative
for s,g,W,L,n in (('Left',-1,'Left','R',1),('Right',1,'Right','L',2)): # wing gear: inwards (the source calls the left leg RGear)
    leg=[L+'Gear']; low=[f'{s}GearBaseRod',f'{s}GearCompressor',f'{s}WheelBack',f'{s}WheelFront']; bog=[low[0],low[2],low[3]]; l1,l2=f'{s}GearCompressor1',f'{s}GearCompressor2'; hyd=s.lower()+'gear.hyd1'
    rot(leg+low+[l1,l2,hyd],n,[(0,85),(.2,85),(.8,0),(1,0)],axis=(-g,0,0),cen=(0,5.67*g,3.54))
    rot([hyd],n,[(0,130),(.2,130),(.8,0),(1,0)],axis=(g,0,0),cen=(0,5.44*g,1.776))
    mov(low+[l1],n,[(0,0),(TOUCH,0),(1,UP['w'])],axis=Z)
    u,v=links((40.0894,1.3524),(39.6971,.7769),(40.34,0.0),UP['w']); rot([l2],n,[(0,0),(TOUCH,0),(1,u)],axis=Y,cen=(40.0894,0,1.3524)); rot([l1],n,[(0,0),(TOUCH,0),(1,v)],axis=Y,cen=(40.34,0,0)); print('wing gear links',u,v)
    rot(bog,n,[(0,0),(.4,0),(.7,-20),(.9,-20),(.97,0)],axis=Y,cen=(40.3448,0,-.0855))
    rot([f'gear_cover_m_{s[0].lower()}'],n,[(0,0),(.14,-100*g),(.84,-100*g),(1,0)],line=((30.56118,1.353*g,1.70332),(34.0454,1.59935*g,1.71084)))
    d1,d2=('door1B','door2B') if g<0 else ('door4B','door3B')
    rot([d1],n,[(0,0),(.15,5*g),(.75,65*g),(1,65*g)],line=((39.7995,6.903*g,3.3725),(41.135,6.903*g,3.4849)))
    mov([d2],n,[(0,0),(.15,0),(.55,1.2),(1,1.2)],axis=(.6,g,.6))
    rot([d2],n,[(0,0),(.15,0),(.75,75*g),(1,75*g)],line=((39.2204,5.7926*g,3.0484),(40.8589,5.7926*g,3.1768)))
AFT,LIFT=30,1.85
for s,g,n in (('L',-1,3),('R',1,4)): # body gear: back and up into the belly, the bogie stays level
    k='Left' if g<0 else 'Right'; l1=s+'2GearCompressor1'; l2='L2GearCompressor2' if g<0 else 'R2Compressor2'; bog=[s+'2GearBaseRod']+[f'{k}Wheel2{q}' for q in('Front','Mid','Back')]; low=bog+[s+'2GearCompressor']
    mov([s+'2Gear']+low+[l1,l2],n,[(0,LIFT),(.2,LIFT),(.8,0),(1,0)],axis=Z)
    rot([s+'2Gear']+low+[l1,l2],n,[(0,-AFT),(.2,-AFT),(.8,0),(1,0)],axis=Y,cen=(43.45,0,2.6))
    mov(low+[l1],n,[(0,0),(TOUCH,0),(1,UP['b'])],axis=Z)
    u,v=links((43.2,1.47),(42.69,1.17),(43.45,.52),UP['b']); rot([l2],n,[(0,0),(TOUCH,0),(1,u)],axis=Y,cen=(43.2,0,1.47)); rot([l1],n,[(0,0),(TOUCH,0),(1,v)],axis=Y,cen=(43.45,0,.52)); print('body gear links',u,v)
    rot(bog,n,[(0,AFT),(.2,AFT),(.8,12),(.9,12),(.97,0)],axis=Y,cen=(43.4995,0,.4713))
    c='gear_cover_r_'+s.lower()
    rot([c+'1',c+'2'],n,[(0,0),(.14,135*g),(.86,135*g),(1,0)],line=((43.77821,3.7539*g,1.75529),(46.62151,3.7539*g,1.94238)))
    rot([c+'2'],n,[(0,0),(.14,-135*g),(1,-135*g)],line=((41.92514,3.1*g,1.67006),(44.64007,3.1*g,1.74802)))
    rot([c+'3'],n,[(0,0),(.14,-100*g),(.86,-100*g),(1,0)],line=((41.78315,1.48795*g,1.57698),(46.62645,1.48795*g,1.73737)))
open(sys.argv[1],'w').write('<?xml version="1.0"?>\n<!-- Gear movements for the A380-800. Hinges, angles and most timing from lincolnworks-flightgear/a380-omega Models/A380.xml (GPL-2.0, N. Muraleedharan and others); oleo travel, torque links, bogie tilt and the backward swing of the body gear added. Made by dev/a388/genxml.py -->\n<PropertyList>\n'+'\n'.join(A)+'\n</PropertyList>\n'); print(len(A),'movements')
