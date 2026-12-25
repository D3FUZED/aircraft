p='/work/w4/dev/b77w/sheet.py'; s=open(p).read()
def cut(a,b,t):
    global s
    i=s.index(a); j=s.index(b,i); s=s[:i]+t+s[j:]
cut("def spread(","def pos()",'''def spread(im,ok,n=0): # fill what has no paint from its surroundings: averages of ever larger squares
    c,w=im.astype('f4').copy(),ok.astype('f4'); c[~ok]=0; L=[]
    while max(w.shape)>2:
        L.append((c,w)); h_,w_=w.shape; c=np.pad(c,((0,h_&1),(0,w_&1),(0,0)),mode='edge'); q=np.pad(w,((0,h_&1),(0,w_&1))); S=lambda a:a[::2,::2]+a[1::2,::2]+a[::2,1::2]+a[1::2,1::2]; t=S(q); c=S(c*q[...,None])/np.maximum(t,1e-6)[...,None]; w=np.minimum(t,1)
    for a,q in L[::-1]:
        u=np.asarray([np.asarray(Image.fromarray(c[...,k]).resize((q.shape[1]+(q.shape[1]&1),q.shape[0]+(q.shape[0]&1)),Image.BILINEAR)) for k in range(3)]).transpose(1,2,0)[:q.shape[0],:q.shape[1]]; c=a*q[...,None]+u*(1-q)[...,None]
    return c
def rows_fill(im,ok): # along the rows, between the nearest good texels; also gives the width of the gap and the step across it
    n=im.shape[1]; i=np.arange(n)[None]; L=np.maximum.accumulate(np.where(ok,i,-1),1); Q=np.minimum.accumulate(np.where(ok,i,n)[:,::-1],1)[:,::-1]; out=im.copy(); y,x=np.nonzero(~ok); l,q=L[y,x],Q[y,x]; nl,nq=l<0,q>=n
    l2=np.where(nl,q,l); q2=np.where(nq,l,q); g=~(nl&nq); y,x,l2,q2=y[g],x[g],l2[g],q2[g]; t=np.where(q2>l2,(x-l2)/np.maximum(q2-l2,1),0)[:,None]; out[y,x]=im[y,l2]*(1-t)+im[y,q2]*t
    gap=np.full(ok.shape,9e9); gap[y,x]=np.where(q2>l2,q2-l2,9e8); st=np.zeros(ok.shape); st[y,x]=np.abs(im[y,l2]-im[y,q2]).max(1); return out,gap,st
def fill2(im,ok,across=None): # across the narrower direction, unless the colours differ there and agree in the other one
    h,gh,sh=rows_fill(im,ok); v_,gv,sv=rows_fill(im.transpose(1,0,2),ok.T); v_=v_.transpose(1,0,2); gv=gv.T; sv=sv.T
    u=np.where((sv>40)!=(sh>40),sv>40,gh<=gv)
    if across is not None: u|=across
    o=np.where(u[...,None],h,v_); o[ok]=im[ok]; return o
''')
s=s[:s.index("def where(P,K)")]+'''def where(P,K): # side, metres from the nose in the source, height from the axis
    Y=np.mgrid[0:SH,0:SW][0]; return np.where(Y<ROW,-1,1)*(K==1),P[...,0]-X0,P[...,2]
def tidy(im,ok,P,K): # door frames become skin again, the outflow valves get a plain cover, the brown tail end gets the colour of the skin, door windows become dark
    ok=ok.copy(); win=[]; sd,S,Z=where(P,K); body=sd!=0; im=spread(im,ok); ok[:]=True; lo,hi=im.min(2),im.max(2); grey=(hi-lo<14)&(hi<247)&(lo>110); dark=hi<90
    for a,b in DR:
        for side in (-1,1):
            q=[p for p in PAN if p[4]==side and a-X0-.5<p[0]<b-X0+.5]; c,h,z0,z1=q[0][:4] if q else ((a+b)/2-X0,.55,-.46,1.62); win.append((c+.375,.665,side))
            ring=(sd==side)&(abs(S-c)<h+.34)&(Z>z0-.34)&(Z<z1+.34)&~((abs(S-c)<h-.05)&(Z>z0+.05)&(Z<z1-.05)); near=ring&(abs(S-c)<h+.05)&(Z>z0-.05)&(Z<z1+.05); ok&=~(dil(ring&grey,2)&ring|near)
    for s0,s1,z0,z1 in VAL:
        q=body&(S>s0-.4)&(S<s1+.4)&(Z>z1-.7)&(Z<z0+.5); ok&=~(q&(dil(dark&q,3)|((S>s0)&(S<s1)&(Z>z1)&(Z<z0))))
    im=fill2(im,ok); e=body&(S>69.6*TS)&(S<TAIL)&(K==1); h,_,_=rows_fill(im,~e); im[e]=h[e]
    I=Image.fromarray(im.clip(0,255).astype('u1')); d=ImageDraw.Draw(I)
    for s0,s1,z0,z1 in VAL:
        for side in (-1,1):
            y,x=np.nonzero((sd==side)&(S>s0+.06)&(S<s1-.06)&(Z>z1+.05)&(Z<z0-.05))
            if len(y): d.rectangle([x.min(),y.min(),x.max(),y.max()],outline=(150,152,155),width=2)
    return np.asarray(I).astype('f4'),win
TAIL,TS=(72.4,1) if v=='300' else (62.3,62.93/73.06)
'''+s[s.index("def windows(im,win,P,K)"):]
cut("    dm=(np.abs(d-230)","    I=Image.fromarray(b.clip",'''    dm=(np.abs(d-230).max(2)>7)&strip; m=dil(dm,1); core=dm&band&(d.mean(2)<150); flat=np.zeros((H,W),bool); xx=(np.arange(W)+.5)/W
    for v0,u0,sg in ((vL,uL,1),(vR,uR,-1)):
        zz=z(v0)[:,0]; r=np.nonzero((zz>.10)&(zz<1.05))[0]; r0,r1=r[0],r[-1]+1; c=core[r0:r1].any(0); sx=(xx-u0)/k_*sg+LN; door=np.min([abs(sx-q) for q in ACT[1][1:-1]],0)<.75; x=0
        while x<W: # which windows of the plain aircraft does this airline have?
            if not c[x] or door[x]: x+=1; continue
            e=x
            while e<W and c[e]: e+=1
            q=core[r0:r1,x:e]
            if np.median(np.abs(a-d).max(2)[r0:r1,x:e][q])>=60: m[r0:r1,max(0,x-1):e+1]=False
            else: flat[r0:r1,max(0,x-1):e+1]=True
            x=e
        if name=='KLM': # corner marks under the doors
            for q in ACT[1][1:-1]: t=(np.abs(sx+.15-q)<1.45)[None]&(z(v0)>-1.75)&(z(v0)<-.70); m|=t; flat|=t
    b=fill2(a,~m,flat)
''')
s=s.replace("a,_=tidy(a,ok,P,K,LET)","a,_=tidy(a,ok,P,K)").replace("LET=201\n","")
s=s.replace("if not os.path.exists(ck) or os.path.getmtime(ck)<max(os.path.getmtime(HD+v+'.pkl'),os.path.getmtime(HD+'sheet.py'))","raw=HD+'raw%s.npz'%v\n    if not os.path.exists(raw) or os.path.getmtime(raw)<os.path.getmtime(HD+v+'.pkl'):\n        P,K=positions(); w,ok=base(1); a,oa=base(0); np.savez(raw,P=P,K=K,w=w.clip(0,255).astype('u1'),ok=ok,a=a.clip(0,255).astype('u1'),oa=oa,pan=np.array(PAN)); print('raw',round(time.time()-t0),'s')\n    if not os.path.exists(ck) or os.path.getmtime(ck)<max(os.path.getmtime(raw),os.path.getmtime(HD+'sheet.py'))")
i=s.index("        P,K=positions(); w,ok=base(1); w,win=tidy"); j=s.index("np.savez(ck",i)
s=s[:i]+"        Z=np.load(raw); P,K,ok,oa=Z['P'],Z['K'],Z['ok'],Z['oa']; PAN+=[tuple(q) for q in Z['pan']]; w,win=tidy(Z['w'].astype('f4'),ok,P,K); w=deblue(w,(P,K)); a,_=tidy(Z['a'].astype('f4'),oa,P,K); "+s[j:]
open(p,'w').write(s)
