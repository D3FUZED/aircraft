import json,subprocess,sys,os; from PIL import Image
H='/work/w4/'; out=[]; n=0; W,h=900,560
for t,l,ln in (('b77w','BritishAirways',73.9),('b772','BritishAirways',63.7)):
    fz=-34+ln/2
    for i,(p,q) in enumerate([((-13,1.6,-6),(-3,2.3,0)),((13,1.6,5),(3,2.3,0)),((-3.2,.7,6),(-1.2,2.2,0)),((0,.7,-9),(0,2.4,-1))]):
        out.append(dict(view='stand',set=[] if i else [['#type',t],['#paint',l],['#phase','parked']],open=0,gear=0,pos=[p[0],p[1],p[2]+fz],tgt=[q[0],q[1],q[2]+fz],out=f'shots/be{n}.png')); n+=1
json.dump(dict(w=W,h=h,bare=1,shots=out),open(H+'shots/be.json','w')); print(subprocess.run(['node','shot.js','shots/be.json'],cwd=H,capture_output=True,text=True).stderr[-300:])
M=Image.new('RGB',(W*4,h*2)); [M.paste(Image.open(f'{H}shots/be{i}.png').convert('RGB'),((i%4)*W,(i//4)*h)) for i in range(n)]; M.save(H+'shots/be%s.png'%(sys.argv[1] if len(sys.argv)>1 else ''))
