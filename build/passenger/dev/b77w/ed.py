p='/work/w4/dev/b77w/sheet.py'; s=open(p).read()
def R(a,b,n=1):
    global s
    assert s.count(a)>=1,a[:70]; s=s.replace(a,b)
# panels remember their box
R("DOORPIC='AFR4.png'\n","PAN=[] # door panels: middle in metres from the nose (source), half width, bottom, top, side\n")
R("            sd=-1 if lo[1]+hi[1]<0 else 1\n","            sd=-1 if lo[1]+hi[1]<0 else 1; PAN.append(((lo[0]+hi[0])/2-X0,(hi[0]-lo[0])/2,lo[2],hi[2],sd))\n")
a=s.index("DR={'300'"); b=s.index("def windows(im,win)")
s=s[:a]+'''DR={'300':[(-24.38,-22.87),(-13.79,-12.30),(1.87,3.13),(16.02,17.28),(29.01,30.48)],'200':J.get('doors') or []}[v]
def where(P,K): # side, metres from the nose in the source, height from the axis
    Y=np.mgrid[0:SH,0:SW][0]; return np.where(Y<ROW,-1,1)*(K==1),P[...,0]-X0,P[...,2]
def rows_fill(im,ok): # along the rows, between the nearest good texels
    n=im.shape[1]; i=np.arange(n)[None]; L=np.maximum.accumulate(np.where(ok,i,-1),1); Q=np.minimum.accumulate(np.where(ok,i,n)[:,::-1],1)[:,::-1]; out=im.copy(); y,x=np.nonzero(~ok); l,q=L[y,x],Q[y,x]; nl,nq=l<0,q>=n
    l2=np.where(nl,q,l); q2=np.where(nq,l,q); g=~(nl&nq); y,x,l2,q2=y[g],x[g],l2[g],q2[g]; t=np.where(q2>l2,(x-l2)/np.maximum(q2-l2,1),0)[:,None]; out[y,x]=im[y,l2]*(1-t)+im[y,q2]*t; return out,ok.any(1)[:,None]|ok
def tidy(im,ok,P,K,letters=0): # door frames become skin again, the outflow valves get a plain cover, the brown tail end gets the colour of the skin, door windows become dark
    ok=ok.copy(); win=[]; sd,S,Z=where(P,K); kept=[]
    for a,b in DR:
        for side in (-1,1):
            q=[p for p in PAN if p[4]==side and a-X0-.5<p[0]<b-X0+.5]
            c,h,z0,z1=q[0][:4] if q else ((a+b)/2-X0,.55,-.46,1.62)
            ring=(sd==side)&(abs(S-c)<h+.36)&(Z>z0-.36)&(Z<z1+.36); keep=(sd==side)&(abs(S-c)<h-.05)&(Z>z0+.05)&(Z<z1-.05); kept.append(keep); ok[ring]=False; win.append((c+.375,.665,side))
            if letters and 12<c<19: # the airline's name runs over the frame: its strokes go on downwards to the foot of the letters
                y,x=np.nonzero(ring); top=np.full(SW,-1); 
                for xx in np.unique(x): top[xx]=y[x==xx].min()
                foot=letters+(0 if side<0 else ROW); m=y<=foot; im[y[m],x[m]]=im[top[x[m]]-2,x[m]]; ok[y[m],x[m]]=True
    for s0,s1,z0,z1 in VAL: ok[(sd!=0)&(S>s0)&(S<s1)&(Z>z1)&(Z<z0)]=False
    src=im.copy(); im=spread(im,ok,120)
    for k in kept: im[k]=src[k]
    br=(sd!=0)&(S>69)&(S<TAIL)&(im[...,0]>im[...,2]+8); e=dil(br,2); g,_=rows_fill(im,~e); im[e]=g[e]
    I=Image.fromarray(im.clip(0,255).astype('u1')); d=ImageDraw.Draw(I)
    for s0,s1,z0,z1 in VAL:
        for side in (-1,1):
            y,x=np.nonzero((sd==side)&(S>s0+.06)&(S<s1-.06)&(Z>z1+.05)&(Z<z0-.05))
            if len(y): d.rectangle([x.min(),y.min(),x.max(),y.max()],outline=(150,152,155),width=2)
    return np.asarray(I).astype('f4'),win
TAIL=72.6 if v=='300' else 62.4
'''+s[b:]
# windows by position
R("    for s,z,sd in win: x0,y0,x1,y1=rect(s-.115,s+.115,z+.235,z-.235,sd); d","    side,S,Z=where(P,K)\n    for s,z,sd in win:\n        y,x=np.nonzero((side==sd)&(abs(S-s)<.115)&(abs(Z-z)<.235)); x0,y0,x1,y1=x.min(),y.min(),x.max(),y.max(); d")
R("def windows(im,win):","def windows(im,win,P,K):"); R("windows(im,win).save","windows(im,win,P,K).save")
R("VAL={'300':[(7.05,7.75,-1.93,-2.56),(60.72,61.28,-1.12,-1.60)]","VAL={'300':[(7.03,7.77,-1.86,-2.62),(60.69,61.29,-1.10,-1.59)]")
a=s.index("REG={'300'"); b=s.index("def deblue"); s=s[:a]+"REG={'300':(55.5,60.6),'200':(45,50.6)}[v]\n"+s[b:]
R("    for q in boxes: x0,y0,x1,y1=q; m[y0:y1,x0:x1]=n[y0:y1,x0:x1]\n","    side,S,Z=where(*boxes); S=np.interp(S,WARP[0],WARP[1]); m=n&(side!=0)&(((S>1)&(S<9.6)&(Z<.3))|((S>REG[0])&(S<REG[1])&(Z>.3)&(Z<2.95)))\n")
R("w,ok=base(1); w,win=tidy(w,ok); w=deblue(w,[rect(1.0,9.5,.3,-2.95,s) for s in(-1,1)]+[rect(*REG,1.9,.6,s) for s in(-1,1)])","P,K=positions(); w,ok=base(1); w,win=tidy(w,ok,P,K); w=deblue(w,(P,K))")
R("a,ok=base(0); a,_=tidy(a,ok); P,K=positions(); ","PAN.clear(); a,ok=base(0); a,_=tidy(a,ok,P,K,LET); ")
R("TAIL=72.6","LET=201\nTAIL=72.6")
# background livery: own windows only, filled up and down; frames filled along the better direction
a=s.index("    m=dil((np.abs(d-230)"); b=s.index("    I=Image.fromarray(b.clip"); s=s[:a]+'''    dm=(np.abs(d-230).max(2)>7)&strip; m=dil(dm&~band,1); lum=d.mean(2); core=dm&band&(lum<150)
    for v0 in (vL,vR): # which windows of the plain aircraft does this airline have?
        zz=z(v0)[:,0]; r=np.nonzero((zz>.10)&(zz<1.05))[0]; r0,r1=r[0],r[-1]+1; c=core[r0:r1].any(0); x=0
        while x<W:
            if not c[x]: x+=1; continue
            e=x
            while e<W and c[e]: e+=1
            q=core[r0:r1,x:e]
            if np.median(np.abs(a-d).max(2)[r0:r1,x:e][q])<60: m[r0:r1,max(0,x-1):e+1]|=dil(dm,1)[r0:r1,max(0,x-1):e+1]
            x=e
    if name=='KLM':
        for sx in ACT[1][1:-1]: # corner marks under the doors
            for v0,u0,sg in ((vL,uL,1),(vR,uR,-1)):
                xx=np.arange(W); q=np.abs((((xx+.5)/W)-u0)/k_*sg+LN-sx)<1.35; m|=(q[None]&(z(v0)>-1.75)&(z(v0)<-.86))
    ok=~m; h,_=rows_fill(a,ok); t,_=rows_fill(a.transpose(1,0,2),ok.T); t=t.transpose(1,0,2)
    up_,_=rows_fill(np.where(ok[...,None],np.arange(H)[:,None,None]*np.ones((1,W,3)),0).transpose(1,0,2),ok.T) # (only used to keep the shapes alike)
    i=np.arange(H)[:,None]; A=np.maximum.accumulate(np.where(ok,i,0),0); B=np.minimum.accumulate(np.where(ok,i,H-1)[::-1],0)[::-1]; X=np.arange(W)[None].repeat(H,0); far=np.abs(a[A,X]-a[B,X]).max(2)>40
    b=np.where((far&~dil(band,2))[...,None],h,t); b[ok]=a[ok]
'''+s[b:]
R("    up_,_=rows_fill(np.where(ok[...,None],np.arange(H)[:,None,None]*np.ones((1,W,3)),0).transpose(1,0,2),ok.T) # (only used to keep the shapes alike)\n","")
R("l=y<0; Y=np.nonzero(m);","l=y<0; Y=np.nonzero(m); za=np.clip(za,2.66,np.interp(s,CR[0],CR[1])) if kd==1 else za;")
R("ACT={'300'","CR=([0,1.2,4.2,8,LN*2-16,LN*2-1.5],[6.2,6.6,8.2,8.62,8.62,7.55]) # top of the background aircraft\nACT={'300'")
open(p,'w').write(s)
