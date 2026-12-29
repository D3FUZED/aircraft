# close.py: thin pieces that lie on the skin and are only drawn from close by: frame of the cockpit, cabin windows, glass over the nose lamps. Part of prep.py, not to run by itself.
# The picture has the same things painted a little smaller underneath; build.mjs leaves these pieces out of the two lighter shapes. All names begin with "near".
def on(s,x,p,off): return B.P(np.array([x]),np.array([p]))[0]*[1,1,s]+B.N(np.array([x]),np.array([p]))[0]*[1,1,s]*off # a place on the skin and a little above it
def rows_on(o,s,R,mat,off,mats=None): # a strip between rows of points (x, height)
    G=[[on(s,x,float(phi(x,y)),off) for x,y in r] for r in R]
    for i in range(len(G)-1):
        for j in range(len(G[0])-1): q=[G[i][j],G[i][j+1],G[i+1][j+1],G[i+1][j]]; o.quad(q,mats(i,j) if mats else mat,(q[0]+q[2])/2*[0,1,1]-[0,B.YM,0])
def frame(s): # polished metal all round the cockpit's windows
    o=ob('nearframe','cl60m.png',40); x1,ya,x2,yb=FR; low=[(1.583,HP)]+[(round(float(x),4),float(phi(x,2.598+.0045*(x-1.6)))) for x in(1.60,1.64,1.71,1.80,1.92,2.06,2.25,2.5,2.8,3.12)]+[(x1,float(phi(x1,ya)))]
    back=[(x1+(x2-x1)*k,float(phi(x1+(x2-x1)*k,ya+(yb-ya)*k))) for k in(.25,.5,.75)]; hi=[(x2,float(phi(x2,yb)))]+[(round(float(x),4),float(phi(x,3.112))) for x in(3.22,3.0,2.82,2.68,2.57,2.49,2.44)]+[(2.415,HP)]
    out=low+back+hi; L=out+[(x,HP) for x in(2.28,2.1,1.92,1.75,1.66)]; w=lambda x,p:(x*1.0,p*max(.05,float(B.half(x)))); holes=[LOOP[s]['pane1'],LOOP[s]['pane2']]; hole={(round(float(a),6),round(float(b),6)) for h in holes for a,b in h}; hy=lambda v:float(np.clip((B.P(np.array([v[0]]),np.array([v[1]]))[0][1]-2.86)/.22,-1,1)); bend=lambda v:(-.22 if v in hole else .16)*hy(v)-(.06 if v in hole else 0) # the metal is a little round from edge to edge, so that it mirrors the bright horizon and the sky side by side, like the lip of the intake
    V,T=cdt([],[L+L[:1]]+[h+h[:1] for h in holes],w); LU=[w(*q) for q in L]; HU=[[w(*q) for q in h] for h in holes]
    for t in T:
        c=np.mean([w(*V[i]) for i in t],0)
        if not inpoly(*c,LU) or any(inpoly(*c,h) for h in HU): continue
        p=[on(s,*V[i],.003) for i in t]; n=[B.N(np.array([V[i][0]]),np.array([V[i][1]]))[0]*[1,1,s] for i in t]
        if np.cross(p[1]-p[0],p[2]-p[0])@sum(n)<0: p,n=p[::-1],n[::-1]
        o.tri(p,[Q.metal(a,b+[0,bend(V[i]),0]) for a,b,i in zip(p,n,t)],'chrome',n)
    g=ob('nearstrip','',40); rows_on(g,s,[[(3.318-.001*k,y),(3.372,y)] for k,y in enumerate((2.70,2.80,2.91,3.02))],'strip',.004) # the pale edge behind the side pane
WB=INFO['blinds']=dict(l=[2,5],r=[1,4,6]) # windows with the blind shut (a3); the others are open
def windows(s): # with their light rim .255 x .39, round corners of .07
    o=ob('nearpanes','',40); w,h,r=.1275,.195,.070; d=.017; cr=[(math.cos(t),math.sin(t)) for t in np.radians(np.linspace(0,90,5))]
    def oval(x,q,n=1): return [(x+sx*(w-r)+(r-q)*a*sx,2.65+sy*(h-r)+(r-q)*b*sy) for sx,sy,L in((1,1,cr),(-1,1,cr[::-1]),(-1,-1,cr),(1,-1,cr[::-1])) for a,b in L[::n]]
    for n,x in enumerate(WX[1 if s>0 else 0:]):
        mt='blind' if n in WB['l' if s>0 else 'r'] else 'pane'; q=oval(x,d-.003,2); up=sorted({round(p[1],5) for p in q}); rows=[sorted([p for p in q if abs(p[1]-y)<1e-4]) for y in up]; n_=len(rows)//2; rows=rows[:n_]+[[(p[0],y) for p in rows[n_]] for y in(2.605,2.695)]+rows[n_:]; rows_on(o,s,[[g[0],g[-1]] for g in rows],mt,.0045) # the pane; its corners lie under the rim
        a,b=oval(x,0),oval(x,d); rows_on(o,s,[a+a[:1],b+b[:1]],'panerim',.005)
def noselamp(s): # an oval glass, flush with the skin: a dark rim, and nearly all of it filled by the reflector of the lamp, brightest at its rear end (n8, a4, pp)
    o=ob('nearlamps','',50)
    for k_,off,mt in((1,.004,'dark'),(.82,.0055,'reflector')):
        G=[[on(s,*B.lampoval(.5+(t-.5)*k_,h*u*k_),off) for u in(-1,0,1)] for t,h in B.LW]
        for a,b in zip(G,G[1:]): [o.quad([a[k],a[k+1],b[k+1],b[k]],mt,(a[k]+b[k])/2*[0,1,1]-[0,B.YM,0]) for k in range(2)]
    for t,r,mt,off in((.66,.034,'lit',.0068),(.70,.017,'lamp',.008)):
        m=on(s,*B.lampoval(t,0),off); e=[on(s,*B.lampoval(t+r*math.cos(a)/.279,r*math.sin(a)),off) for a in np.linspace(0,2*math.pi,11)]
        for a,b in zip(e,e[1:]): o.tri([m,a,b] if np.cross(a-m,b-m)@(m-np.array([m[0]+.2,B.YM-.3,0]))>0 else [m,b,a],None,mt)
WX=[5.045,5.815,6.575,7.325,8.095,8.865,9.640,10.365]
for s in(1,-1): frame(s); windows(s); noselamp(s)
