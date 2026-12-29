# wingroot.py: part of prep.py. The skin that carries the wing over the body, made new: the source has a slab with an edge there, the real one is one sweep (laid over photos from above, from the front and from the rear).
# Rows run across the body, at x of the .ac file; the first ones are a hood that grows out of the crown and round the root of the wing's front edge, then the wing's own upper side goes on over the body, and behind it a wide hollow runs out.
import numpy as np,math
from scipy.interpolate import PchipInterpolator as Pch
def sst(a,b,x): t=min(1,max(0,(x-a)/(b-a))); return t*t*(3-2*t)
RIBT=[(1.011,1.548),(1.317,1.591),(1.458,1.597),(1.599,1.596),(1.928,1.562),(2.27,1.495),(2.425,1.456),(2.62,1.402),(3.258,1.231)] # the wing's own section where its root is, z 1.186: above
RIBB=[(.69,1.33),(.741,1.291),(.838,1.249),(.994,1.205),(1.295,1.158),(1.576,1.132),(1.907,1.144),(2.254,1.175),(2.412,1.196),(2.611,1.216),(2.936,1.244),(3.258,1.231)] # and below
ZT=[0,.27,.54,.82,1.02,1.186]
def below(x): return float(np.interp(x,*zip(*RIBB)))
def above(x): return float(np.interp(x,*zip(*RIBT)))
class Root:
    def __init__(s,body): # body(x): middle, half height, half width of the round body
        s.b=lambda x:tuple(float(q) for q in body(x))
        s.front={ # (z,y) from the crown outward: six on top, three round the nose, two below it, four in the hollow and down to the body
         -.70:None,
         -.30:[(0,1.372),(.24,1.362),(.48,1.316),(.69,1.232),(.84,1.133),(.94,1.045),(1.01,.968),(1.06,.905),(1.10,.848),(1.125,.806),(1.145,.770),(1.16,.738),(1.172,.709),(1.182,.683),(1.195,.645)],
         .10:[(0,1.440),(.26,1.430),(.52,1.391),(.75,1.322),(.92,1.240),(1.02,1.170),(1.075,1.108),(1.102,1.052),(1.113,1.005),(1.112,.96),(1.106,.92),(1.100,.885),(1.098,.852),(1.105,.815),(1.128,.75)],
         .45:[(0,1.505),(.27,1.500),(.54,1.480),(.80,1.437),(1.00,1.382),(1.13,1.330),(1.195,1.283),(1.222,1.238),(1.218,1.19),(1.185,1.13),(1.140,1.07),(1.100,1.01),(1.075,.95),(1.070,.88),(1.10,.785)],
         .685:[(0,1.545),(.27,1.543),(.54,1.535),(.82,1.515),(1.05,1.485),(1.22,1.450),(1.345,1.42),(1.402,1.385),(1.42,1.345),(1.395,1.305),(1.32,1.262),(1.205,1.19),(1.105,1.075),(1.062,.93),(1.10,.785)],
         .851:[(0,1.562),(.27,1.561),(.54,1.556),(.82,1.544),(1.02,1.528),(1.186,1.507),(1.30,1.489),(1.37,1.45),(1.39,1.36)]+s.under(.851)}
        c,h,w=s.b(-.70); s.front[-.70]=[(z*1.0,c+h*math.sqrt(1-(z/w)**2)-.004) for z,_ in s.front[-.30]]
        xs=sorted(s.front); F=np.array([s.front[x] for x in xs]); s.fz=[Pch(xs,F[:,j,0]) for j in range(15)]; s.fy=[Pch(xs,F[:,j,1]) for j in range(15)]
    # the cross-section behind the wing: an oval that is squarer and higher than the body where the wing ends, and becomes the body further back
    T=Pch([1.0,1.317,1.6,1.928,2.27,2.425,2.62,3.258,3.5,3.8,4.15,4.5,4.88],[1.46,1.50,1.53,1.550,1.543,1.540,1.537,1.515,1.482,1.435,1.385,1.350,1.332]); P=Pch([1.0,3.258,3.5,3.8,4.15,4.5,4.88],[2.6,2.5,2.38,2.24,2.12,2.03,2.0])
    def r(s,x,f): # how far out the skin is in that direction, 1 = on the body
        c,h,w=s.b(x); T,p=float(s.T(x)),float(s.P(x)); C,S=abs(math.cos(f)),max(1e-9,math.sin(f)); q=(C**p+(S*h/(T-c))**p)**(-1/p); t=min(1,max(0,(S-.42)/.38)); return 1+(q-1)*t*t*(3-2*t)
    def at(s,x,f,k=None): c,h,w=s.b(x); q=s.r(x,f) if k is None else k; return w*q*math.cos(f),c+h*q*math.sin(f)
    def over(s,x,z): # height of the skin above the middle of the wing
        W=above(x); c,h,w=s.b(x); T,p=float(s.T(x)),float(s.P(x)); R=c+(T-c)*max(0,1-(z/w)**p)**(1/p); k=.10; d=max(k-abs(W-R),0)/k; return max(W,R)+k*d*d/4
    LOW=[math.radians(q) for q in(51,45,39.5,34,29,24)]
    def under(s,x): # the hollow between the lower side of the wing and the flank, six points
        zs=1.36+(1.0-1.36)*sst(1.9,3.258,x); c,h,w=s.b(x); ze=1.10; ye=c+h*math.sqrt(1-(ze/w)**2)-.004; a,b,d=(zs,below(x)+.004),(.88,below(x)-.01),(ze,ye)
        B=[tuple((1-t)**2*np.array(a)+2*t*(1-t)*np.array(b)+t*t*np.array(d)) for t in(0,.2,.4,.6,.8,1)]; E=[s.at(x,f) for f in s.LOW[:-1]]+[s.at(x,s.LOW[-1],.9965)]; k=sst(1.7,3.258,x)
        return [(a[0]*(1-k)+b[0]*k,a[1]*(1-k)+b[1]*k) for a,b in zip(B,E)]
    FX=[-.70,-.48,-.27,-.06,.12,.28,.42,.54,.64,.71,.851]; MX=[.851,1.011,1.317,1.458,1.599,1.928,2.27,2.425,2.62,2.94,3.258]; RX=[3.258,3.5,3.8,4.1,4.4,4.65,4.88]
    def rows(s): # three pieces: the hood in front, the top and the hollow beside the wing, the rear; every row a list of (x,y,z)
        A=[[(x,float(fy(x)),float(fz(x))) for fz,fy in zip(s.fz,s.fy)] for x in s.FX]
        top=[]
        for x in s.MX: top.append([(x,(float(s.fy[j](x)) if x<.9 else above(x) if j==5 else s.over(x,z) if x>1.1 else (1.573,1.573,1.570,1.562,1.554)[j]) if j!=4 or x<3.2 else above(x),z) for j,z in enumerate(ZT)])
        und=[[(x,y,z) for z,y in s.under(x)] for x in s.MX]; ang=[]
        c,h,w=s.b(3.258)
        for z in ZT[:4]: y=s.over(3.258,z); ang.append(math.atan2((y-c)/h,z/w))
        rear=[]
        for x in s.RX:
            q=[s.at(x,f) for f in ang+s.LOW[:-1]]+[s.at(x,s.LOW[-1],.9965)]
            if x>4.87: q=[s.at(x,f,.9965) for f in ang+s.LOW]
            rear.append([(x,y,z) for z,y in q])
        rear[0][:4]=top[-1][:4]
        return A,top,und,rear
def mesh(add,skin,R): # add(object, triangle) takes the triangles; skin(x,z): height of the body's skin where it is not covered. Both sides of the aircraft
    A,top,und,rear=R.rows(); g='fairing'
    def patch(g,rows,skip=lambda i,j:False):
        for i in range(len(rows)-1):
            for j in range(len(rows[0])-1):
                if skip(i,j): continue
                a,b,c,d=(np.array(q) for q in(rows[i][j],rows[i][j+1],rows[i+1][j+1],rows[i+1][j])) # outward: across, then back
                for t in(((a,b,c),(a,c,d)) if np.linalg.norm(a-c)<=np.linalg.norm(b-d) else ((a,b,d),(b,c,d))): tri(g,t)
    def tri(g,t):
        t=np.array(t); 
        if np.linalg.norm(np.cross(t[1]-t[0],t[2]-t[0]))<1e-7: return
        m=t*[1,1,-1]; add(g,t); add(g,m[::-1])
    patch(g,A); patch(g,top); patch(g,und); patch(g,rear); tri(g,(top[0][5],A[-1][6],top[1][5])); tri(g,(top[-1][3],top[-1][4],rear[0][4])) # where the hood dips into the wing, and the wing's rear edge comes out of the body
    xs=[2.0,2.27,2.62,2.94,3.258]; L=[[(x,below(x)+(0 if z>1.1 else .0),z) for z in(.90,1.02,1.186)] for x in xs]; L[-1]=[(3.258,1.231,z) for z in(.90,1.02,1.186)]
    for i in range(4): # the wing's lower side, a little further in, where the hollow below it is narrower
        for j in range(2): a,b,c,d=L[i][j],L[i][j+1],L[i+1][j+1],L[i+1][j]; tri(g,(a,c,b)); tri(g,(a,d,c))
    # ---- the fairing ahead of the fin: a sharp point behind the wing, a narrow ridge, and a soft hollow on both sides down to the body
    ridge=Pch([2.50,2.8,3.2,3.6,4.0,4.35,4.65,5.0,5.64,7.0,9.75],[1.532,1.541,1.545,1.540,1.527,1.545,1.592,1.648,1.750,1.968,2.408])
    def on(x,z):
        if x<3.2: return R.over(x,z)
        if x>=4.80: return skin(x,z)
        Q=[R.at(x,f) for f in np.linspace(math.pi/2,.75,40)]; return float(np.interp(z,[q[0] for q in Q],[q[1] for q in Q]))
    fin=lambda x:float(np.interp(x,[9.2,9.5,10.0,10.6,11.2,11.8],[.165,.243,.300,.287,.257,.205])) # half as wide as the fin near its foot
    rows=[]; feet=[]; rims=[]
    for x in(2.52,2.9,3.35,3.85,4.35,4.85,5.35,5.95,6.7,7.5,8.35,9.15,9.75,10.2,10.8,11.3,11.72):
        base=on(x,0); yr=float(ridge(x)) if x<9.8 else 9; h=yr-base; wr=float(np.interp(x,[2.52,4.0,9.15,9.75],[.010,.040,.048,.02])); wf=min(.177,wr+.30*max(h,0)); size=float(np.interp(x,[2.5,7.5,8.4,9.2,10.2,11.0,11.72],[.28,.28,.24,.20,.16,.12,.05]))
        hb=min(size,.72*max(h,.004)); rb=min(size,1.3*max(h,0)+.03)
        if x<9.8:
            y1=yr-.5*wr; t=(y1-base-hb)/max(1e-6,y1-base); z0=wr+(wf-wr)*t; ZR=[(x,yr,0),(x,yr-.10*wr,.55*wr),(x,y1,wr)] if h>.02 else [(x,yr,0),(x,yr-.002,.55*wr),(x,yr-.004,wr)]
        if x>9.3: wf=fin(x)+.004; z0=fin(x)-.006
        z2=wf+rb; y2=on(x,z2); sl=(y2-on(x,z2-.02))/.02; P0,P1,P2=np.array([base+hb if x<9.3 else on(x,wf)+hb,z0]),np.array([min(y2-sl*rb*.9,base+hb*.9 if h>.05 else 9),wf+rb*.1]),np.array([y2-.003,z2]); B=[tuple([x,*((1-t)**2*P0+2*t*(1-t)*P1+t*t*P2)]) for t in(0,.34,.68,1)]
        if h<.03 and x<3: B=[(x,yr-.004-(yr-.004-P2[0])*t,wr+(wf+rb-wr)*t) for t in(.1,.4,.7,1)]
        feet.append(B); e=.03; n=np.array([-(on(x+e,z2)-on(x-e,z2))/(2*e),1,-sl]); rims.append((B[-1],n))
        if x<9.8: rows.append(ZR+B[:1])
    patch('fin',rows); patch('fin',feet)
    def body(p): # which way the round body faces at that place
        x,y,z=p; c,h,w=R.b(x); f=math.atan2((y-c)/h,z/w); P=lambda x,f:np.array([x,R.b(x)[0]+R.b(x)[1]*math.sin(f),R.b(x)[2]*math.cos(f)]); return np.cross(P(x+.02,f)-P(x-.02,f),P(x,f+.02)-P(x,f-.02))
    rims+=[(p,body(p)) for q in(A[0],[r[-1] for r in A],[r[-1] for r in und],rear[-1],[r[-1] for r in rear]) for p in q]
    rims+=[(r[-1],np.array([above(r[-1][0]-.05)-above(r[-1][0]+.05),.1,0])) for r in top[1:]]
    return ridge,[(np.array(p,float),n/np.linalg.norm(n)) for p,n in rims]
if __name__=='__main__':
    import sys; sys.path.insert(0,'/work/dev/dh8a')
    from sheet import Sheet
    R=Root(Sheet().body.at); A,t,u,r=R.rows()
    for n,g in zip(('front','top','under','rear'),(A,t,u,r)):
        print(n)
        for q in g: print('%6.3f'%q[0][0],' '.join('(%.2f,%.3f)'%(p[2],p[1]) for p in q))
