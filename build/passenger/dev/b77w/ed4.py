B='/work/w4/dev/b77w/'
p=B+'prep.py'; s=open(p).read()
def R(a,b):
    global s
    assert s.count(a)==1,(s.count(a),a[:70]); s=s.replace(a,b)
R("emit('skin',skin+fills,uvbody,'body')","emit('skin',skin+fills,uvbody,'body',tex='skin.png')")
R("emit(n,A,uvbody,'body',xf=xf);","emit(n,A,uvbody,'body',xf=xf,tex='skin.png');")
R("('light',.72,.72,.70)]","('light',.72,.72,.70),('bay',.29,.29,.295)]")
R("    o=by[src] if isinstance(src,str) else None; F=[]\n","    o=by[src] if isinstance(src,str) else None; F=[]; D=[]\n")
R("        F.append((0x30 if two","        if not col and o['tex'].endswith('AFR6.png') and all(.513<=p[3]<=.561 and .558<=p[4]<=.601 for p in P): D.append((0x30,CI['bay'],[xf(p)+(0,0) for p in P])); continue\n        F.append((0x30 if two")
R("F=F,par=par)); return F","F=F,par=par)); D and out.append(dict(name=name+'.bay',tex='',F=D,par=par)); return F")
open(p,'w').write(s)
p=B+'sheet.py'; s=open(p).read()
R("def fill2(im,ok,across=None):","def fill2(im,ok,across=None,down=None):"); R("    if across is not None: u|=across\n","    if across is not None: u|=across\n    if down is not None: u&=~down\n")
R("ok=ok.copy(); win=[]; sd,S,Z=where(P,K)","ok=ok.copy(); win=[]; ac=np.zeros_like(ok); dn=ac.copy(); sd,S,Z=where(P,K)")
R("&(Z>z0-.05)&(Z<z1+.05); ok&=","&(Z>z0-.05)&(Z<z1+.05); ac|=ring&(Z>z0+.05)&(Z<z1-.05); dn|=ring&(abs(S-c)<h-.05); ok&=")
R("im=fill2(im,ok); e=body","im=fill2(im,ok,ac,dn); e=body")
R("def windows(im,win,P,K):","PANE=by['glassehublot']; PANE=[(float((lo[0]+hi[0])/2-X0),float((lo[2]+hi[2])/2),-1 if lo[1]+hi[1]<0 else 1,float(hi[0]-lo[0]),float(hi[2]-lo[2])) for lo,hi,_,_ in (box(PANE,c) for c in groups(PANE))]\ndef windows(im,win,P,K):")
R("    return I\nVAL=","""    a=np.asarray(I).astype('f4'); D=np.full(K.shape,9.,'f4') # cabin windows, where the source has its panes
    for s,z,sd,l,h in PANE:
        if not(.15<l<.4 and .2<h<.6): continue
        x=int((float(warp(s+X0))-X0)*PX+6); y0=0 if sd<0 else ROW; w=(slice(y0+60,y0+ROW-60),slice(x-16,x+17)); q=np.hypot(np.maximum(abs(S[w]-s)-(l/2-.087),0),np.maximum(abs(Z[w]-z)-(h/2-.087),0))-.075; D[w]=np.where((side[w]==sd),np.minimum(D[w],q),D[w])
    t=(.5-D/.03).clip(0,1)[...,None]; t2=(.5-(D-.03)/.03).clip(0,1)[...,None]*.55; a=a*(1-t2)+np.array([150,154,160])*t2; a=a*(1-t)+np.array([36,42,50])*t; return Image.fromarray(a.clip(0,255).astype('u1'))
VAL=""")
open(p,'w').write(s)
import json
p=B+'../../cfg/b77w.json'; c=json.load(open(p)); c['main']=['skin.png','body.png']; c['textures']={'skin.png':None,**c['textures']}; c['low']={'skin.png':34}; del c['panesFrom']; c['drop']='^cabinpane$'; json.dump(c,open(p,'w'),indent=1)
