# air.py <name> <columns> <w> <h> <view ...>: pictures of the PC-12 in the game folder ../game, as the game draws it. A view is a JSON piece: {"eye":[x,y,z],"at":[x,y,z],"fov":25,"item":{"flaps":1},"gear":0,"lod":0}; x right, y up, z back. The game needs drafts/live (tools of the flaps) with shoot.mjs
import sys,json,os,subprocess
H=(__import__('os').path.abspath(__file__).rsplit('/',4)[0]+'/'); n,c,w,h,*V=sys.argv[1:]; L=[]
for i,v in enumerate(V): v=json.loads(v); L.append({'id':'pc12','w':int(w),'h':int(h),'grid':False,'out':H+'w4/shots/%s_%d.jpg'%(n,i),**v})
json.dump(L,open(H+'w4/shots/_%s.json'%n,'w')); r=subprocess.run(['node','drafts/live/shoot.mjs',H+'w4/shots/_%s.json'%n],cwd=H+'game',env={**os.environ,'PW':H+'w4/package.json'},capture_output=True,text=True); print((r.stdout+r.stderr)[-1500:])
subprocess.run([sys.executable,'-I',H+'w4/dev/pc12/grid.py',H+'w4/shots/%s.png'%n,c]+[q['out'] for q in L])
