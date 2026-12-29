# move.py: writes the files, and the movements of doors and gear. Part of prep.py, not to run by itself.
an=[]
def one(kind,names,prop,ent,cen,ax): # cen and ax in x back, y up, z left -> FlightGear's x back, y right, z up
    c=(cen[0],-cen[2],cen[1]); a=(ax[0],-ax[2],ax[1]); an.append('<animation><type>%s</type>'%kind+''.join('<object-name>%s</object-name>'%n for n in names)+'<property>%s</property><interpolation>'%prop+''.join('<entry><ind>%g</ind><dep>%g</dep></entry>'%e for e in ent)+'</interpolation><center><x-m>%.4f</x-m><y-m>%.4f</y-m><z-m>%.4f</z-m></center><axis><x>%.5f</x><y>%.5f</y><z>%.5f</z></axis></animation>'%(*c,*a))
rot=lambda *a:one('rotate',*a); mov=lambda *a:one('translate',*a); GP=lambda i:'gear/gear[%d]/position-norm'%i; names=lambda r:[n for n in OUT if __import__('re').match(r,n)]
X_=(1,0,0); Z_=(0,0,1)
rot(names('doorL1'),'door/L1',[(0,0),(1,TURN)],(4.705,HY,HZ),X_)
rot(names('railL1'),'door/rail',[(0,0),(1,TURN)],(4.705,HY,HZ),X_); rz,ry=INFO['rail']; rot(names('railL1'),'door/rail',[(0,34),(.45,34),(1,0)],(4.705,ry,rz),X_)
rot(names('doorC1'),'door/C1',[(0,0),(.18,0),(1,-46)],(11.7,2.24,0),X_); mov(names('doorC1'),'door/C1',[(0,0),(.18,-.15),(1,-.15)],(0,0,0),Z_) # in, and up along the inside of the wall
PV=(9.75,1.2795,1.4165); PH=INFO['plate_hinge']
for s,n,i in((1,'L',1),(-1,'R',2)):
    leg=names('(gear|wheel)%s'%n); t=lambda k:[(0,90*s),(.12,90*s),(.88,0),(1,0)]
    fixed=[q for q in leg if 'brace' not in q]; rot(fixed,GP(i),t(0),(PV[0],PV[1],s*PV[2]),X_)
    mov([q for q in fixed if 'arm' in q or q.startswith('wheel')],GP(i),[(0,-.152),(.6,-.152),(1,0)],(0,0,0),X_)
    # the stay keeps pointing at its joint in the body while the leg swings
    b=names('gear%sbrace'%n); rot(b,GP(i),t(0),(PV[0],PV[1],s*PV[2]),X_); E=[]; a0=math.atan2(BR1[1]-BR0[1],BR1[2]-BR0[2])
    for u in np.linspace(0,1,13):
        g=float(np.interp(u,[0,.12,.88,1],[90,90,0,0])); a=D2(-g); dz,dy=BR0[2]-PV[2],BR0[1]-PV[1]; q=(PV[2]+dz*math.cos(a)-dy*math.sin(a),PV[1]+dz*math.sin(a)+dy*math.cos(a)); w=math.atan2(BR1[1]-q[1],BR1[2]-q[0]); d=math.degrees((w-a)-a0); d=(d+180)%360-180; E.append((round(float(u),3),round(-d*s,2)))
    rot(b,GP(i),E,(BR0[0],BR0[1],s*BR0[2]),X_)
    rot(names('geardoor%s'%n),GP(i),[(0,0),(.12,0),(.75,-126*s),(1,-126*s)],(9.8,PH[0],s*PH[1]),X_)
rot(names('(gear|wheel)F'),GP(0),[(0,-104),(.15,-104),(.85,0),(1,0)],(2.055,1.24,0),Z_)
for s,n in((1,'L'),(-1,'R')):
    a,b=[np.array([x,belly(x,.318),s*.318]) for x in(NOSE[0]+.08,1.42)]; d=unit(b-a); rot(names('geardoorF%s'%n),GP(0),[(0,0),(.14,92*s),(.86,92*s),(1,0)],tuple(a),tuple(d))
rot(names('geardoorFC'),GP(0),[(0,0),(.12,0),(.8,100),(1,100)],(NOSE[2],belly(NOSE[2],0)+.01,0),Z_)
def write():
    W4=H+'../../xml/'; mt=list(MATS); f=open(W4+'cl60.ac','w'); f.write('AC3Db\n')
    for n in mt: f.write('MATERIAL "%s" rgb %.3f %.3f %.3f  amb 1 1 1  emis 0 0 0  spec 0.2 0.2 0.2  shi 10  trans 0\n'%(n,*MATS[n]))
    L=[o for o in OUT.values() if o.F]; f.write('OBJECT world\nkids %d\n'%len(L))
    for o in L:
        f.write('OBJECT poly\nname "%s"\n'%o.n+('texture "%s"\n'%o.tex if o.tex else '')+'crease %.1f\nnumvert %d\n'%(o.cr,len(o.V))); f.writelines('%.5f %.5f %.5f\n'%v for v in o.V); f.write('numsurf %d\n'%len(o.F))
        for m,two,r in o.F: f.write('SURF 0x%x\nmat %d\nrefs %d\n'%(0x30 if two else 0x10,mt.index(m),len(r))); f.writelines('%d %.6f %.6f\n'%q for q in r)
        f.write('kids 0\n')
    f.close(); open(W4+'cl60.xml','w').write('<?xml version="1.0"?>\n<PropertyList>\n'+'\n'.join(an)+'\n</PropertyList>\n')
    P_=np.array(NP); N_=np.array(NN); np.savez_compressed(W4+'cl60_n.npz',p=np.stack([P_[:,0],-P_[:,2],P_[:,1]],1),n=np.stack([N_[:,0],-N_[:,2],N_[:,1]],1))
    V=np.concatenate([o.V for o in L if o.n!='CabinPane']); print('objects',len(L),'triangles',sum(len(o.F) for o in L),'size (length, height, width)',np.ptp(V,0).round(3),'lowest',V[:,1].min().round(3)); print({o.n:len(o.F) for o in L})
    json.dump(INFO,open(H+'shape.json','w'),default=lambda v:v.tolist() if hasattr(v,'tolist') else str(v))
write()
