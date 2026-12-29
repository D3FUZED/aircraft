# usage: full.py   -> full/pc24: dev/full2.py as it is, but every part keeps its own place in the picture (places.py), because that picture was laid out for this aircraft
import os,sys
W4=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); f=W4+'/dev/full2.py'; s=open(f).read()
def put(a,b):
    global s
    assert s.count(a)==1,(s.count(a),a); s=s.replace(a,b)
put("k=1.0; pos=pack(k)\n","""def pack(k): # whole pixels round each part, and its box moved to them
    p={}
    for i,s in enumerate(isl): b=s['box']; x0,x1=max(0,int(math.floor(b[0]*W-.01))),int(math.ceil(b[2]*W+.01)); y0,y1=max(0,int(math.floor((1-b[3])*H-.01))),int(math.ceil((1-b[1])*H+.01)); assert x0>=0 and x1<=W and y0>=0 and y1<=H-16,('outside the picture',i,b,s['f'][0][6]); s['box']=[x0/W,1-y1/H,x1/W,1-y0/H]; p[i]=(x0,y0,x1-x0,y1-y0)
    return p
k=1.0; pos=pack(k)
""")
# The way in and the pipe are narrow: hardly any of the 56 looks from outside gets to their walls, and a hole there shows the sky
put("front=f[4].startswith('door') or","front=bool(re.match('(duct|disc|pipe).$',f[7])) or f[4].startswith('door') or")
put("print('kept',","from collections import Counter; k_={i for i,_ in keepf}; print('left out',dict(Counter(f[7] for i,f in enumerate(faces) if ok[i] and i not in k_))); print('kept',")
# The directions of the smooth forms (xml/pc24_normals.npz) are used for every face. The shared step takes them only where it cuts doors, and lets Blender work them out for the rest: that makes an edge wherever two faces meet at more than 38 degrees, as on the nose
put("NOR={} # face -> normals","NOR=dict(FN) # face -> normals")
sys.argv=[f,'pc24',W4+'/full/pc24']; os.chdir(W4); exec(compile(s,f,'exec'),{'__name__':'__main__','__file__':f})
