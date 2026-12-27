import json; L=json.load(open('/work/w4/full/a388/layout.json')); W,H=2048,1024
S=[(s['pos'][2],s['pos'][3]) for s in L['isl']]
for f in (1,1.087,1.18,1.28,1.4,1.5):
    R=[(w,h) if w>2000 else (max(4,int(w*f)),max(4,int(h*f))) for w,h in S]; R.sort(key=lambda r:-r[1]); sky=[0]*W; top=0; why=None
    for i,(w,h) in enumerate(R):
        ww,hh=w+6,h+6; best=None
        for x in range(0,W-ww+1,4):
            y=max(sky[x:x+ww])
            if best is None or y<best[0]: best=(y,x)
        y,x=best
        if y+hh>H-20: why=(i,w,h,y); break
        for q in range(x,x+ww): sky[q]=y+hh
        top=max(top,y+hh)
    print(f,top,why,R[:6])
