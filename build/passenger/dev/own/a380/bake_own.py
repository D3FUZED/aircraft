# bake_own.py [livery ...]: bakes liv/a388 with the shared bake.py, but with our own flat colours for the small parts without a picture (gear rods, wing edges, fan blades ...). The shape's layout.json holds colours measured from pictures we no longer use, so a copy of the layout with our colours goes to layout/ here; the original stays as it is.
import json,os,sys,subprocess,shutil; D=os.path.dirname(os.path.abspath(__file__)); H=os.path.normpath(D+'/../../..'); L=json.load(open(H+'/full/a388/layout.json')); C=L['swatches']
def s(c,*k):
    for i in k: C[i]=list(c)
s((172,176,180),1,3,5,*range(15,27),*range(28,45)) # gear legs, rods and links: painted light grey
s((58,60,63),2,*range(7,15)); s((44,46,48),0); s((34,35,37),4) # lines, inside of the gear bays
s((33,33,35),6); s((44,45,48),27) # tyre tread, inside of the engine
s((208,211,215),*range(45,52),52,53,54,56,57,58); s((204,206,209),55); s((196,200,204),59,60,61,62,63,66,69); s((176,180,184),65,67,68,73,74,75,76,77,78) # wing edges, flap track covers
s((112,115,119),64); s((78,81,86),79); s((104,107,111),80) # fan casing, blades, intake wall
s((206,209,212),82,83,84,85,86,87); s((70,72,75),81); s((240,242,244),72); s((30,35,42),70); s((232,233,234),71) # pylons, elevator edges, cockpit glass, small lamps and aerials
# 88 to 94: door frames, arms and rooms, colours of our own door builder (full.py, finish.py)
o=D+'/layout'; os.makedirs(o,exist_ok=True); json.dump(L,open(o+'/layout.json','w'))
for f in('mask.png','tri.npz'): shutil.copy2(f'{H}/full/a388/{f}',o)
sys.exit(subprocess.call([sys.executable,'-I',H+'/bake.py','a388',o,H+'/liv/a388',*sys.argv[1:]]))
