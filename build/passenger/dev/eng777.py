import json,subprocess,sys; from PIL import Image
H='/work/w4/'; out=[]; n=0; fz=-34+73.9/2; W,h=900,560
for t,l in (('b77w','BritishAirways'),('b772','BritishAirways')):
    e=-6.5 if t=='b77w' else -6
    for i,(p,q) in enumerate([((-19,2.6,e-9),(-9.7,2.7,e+.5)),((19,2.6,e-9),(9.7,2.7,e+.5)),((-20,3,e+5),(-9.7,2.7,e+.5)),((-3,1.2,e+12),(-1.5,2.2,2))]):
        out.append(dict(view='stand',set=[] if i else [['#type',t],['#paint',l],['#phase','parked']],open=0,gear=0,pos=[p[0],p[1],p[2]+fz],tgt=[q[0],q[1],q[2]+fz],out=f'shots/en{n}.png')); n+=1
json.dump(dict(w=W,h=h,bare=1,shots=out),open(H+'shots/en.json','w')); print(subprocess.run(['node','shot.js','shots/en.json'],cwd=H,capture_output=True,text=True).stderr[-300:])
M=Image.new('RGB',(W*4//2*2,h*2)); M=Image.new('RGB',(W*4,h*2)); [M.paste(Image.open(f'{H}shots/en{i}.png').convert('RGB'),((i%4)*W,(i//4)*h)) for i in range(n)]; M.save(H+'shots/en.png')
