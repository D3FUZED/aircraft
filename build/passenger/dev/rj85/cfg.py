# cfg.py -> cfg/rj85.json and its lines in doorspec.json. z: metres behind the nose, y: metres above the ground.
# Sizes: passenger doors 1.83 x 0.85 and service doors 1.47 x 0.85 (EASA type certificate A.182), sills 1.88. Holds: a large door in front, 1.35 x 1.09 with its sill at 0.78, and a small one behind, 0.91 x 1.04 at 0.90, both on the right.
# Where the hold doors sit along the body is an estimate: no paper of the maker's is public.
import json; H='/work/w4/'
L1,L2=4.322,21.67; D=dict(L1=(-1,L1,.85,1.88,1.83),R1=(1,L1,.85,1.88,1.473),L2=(-1,L2,.85,1.88,1.83),R2=(1,L2,.85,1.88,1.473),C1=(1,7.85,1.35,.78,1.09),C2=(1,18.05,.91,.90,1.04))
if __name__=='__main__':
    c=dict(bodies=[dict(file='xml/rj85.ac',xml=['xml/rj85.xml'])],main=['rj85.png'],textures={'rj85.png':None},
        cuts={n:dict(side=s,z=[round(z-w/2,3),round(z+w/2,3)],y=[y,round(y+h,3)],kind='cargo' if n[0]=='C' else 'slide',r=.10 if n[0]=='C' else .14,move=dict(axis='z',angle=150,pivot='top') if n[0]=='C' else {'out':.42,'fwd':.95}) for n,(s,z,w,y,h) in D.items()},cutfrom='^fuselageskin$',
        real=[28.57,26.34],panesFrom='^CabinPane$',drop='^$',asglass='^screen$',keep='^(screen|fuselageskin)$',gear='(?i)gear|wheel',rows=.6,showUp='(?i)geardoor',fine='^(fuselageskin|fin|mainbay|nosebay|wings)$',halfwidth=1.78,paneSide=[1.2,2.0],liveries=dict(Default=dict(paint=H+'dev/rj85/Default.png')))
    json.dump(c,open(H+'cfg/rj85.json','w'),indent=1)
    p=H+'doorspec.json'; S=json.load(open(p)); S['types']['rj85']={'all':{'slide':{'secs':6},'cargo':{'secs':12,'angle':142}},'doors':{'L1':{'secs':14,'steps':{'n':7,'slope':47}}}}; json.dump(S,open(p,'w'),indent=1)
