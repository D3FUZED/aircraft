# check.py <type>: numbers that show mistakes in the moving parts
import sys,os,json,numpy as np; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import moves
t=sys.argv[1]; d=f'full/{t}/'; L=json.load(open(d+'layout.json')); g=lambda n,k,ty,s:np.fromfile(d+n+'.'+k,ty).reshape(-1,s) if s>1 else np.fromfile(d+n+'.'+k,ty)
B=g('body','P','<f4',3); P=g('move','P','<f4',3); T=g('move','T','u1',1); nose=B[:,2].min(); print(t,'length %.2f span %.2f'%(np.ptp(B[:,2]),2*np.abs(B[:,0]).max()),'lowest body point %.2f'%B[:,1].min(),'px/m see full/%s.log'%t)
bad=0; low=[]
for i,p in enumerate(L['moves']):
    q=P[T==i]
    if not len(q): print('EMPTY part',p['name']); continue
    at=lambda u:(q@moves.mat(p['steps'],u)[:3,:3].T+moves.mat(p['steps'],u)[:3,3]); a,b=at(0),at(1); h=at(.5); f=lambda v:'x %5.2f..%5.2f y %5.2f..%5.2f z %5.2f..%5.2f'%(v[:,0].min(),v[:,0].max(),v[:,1].min(),v[:,1].max(),v[:,2].min()-nose,v[:,2].max()-nose); m=abs(b-a).max(); w=''
    if p['ch']=='G':
        if p.get('hide'):
            near=B[(np.abs(B[:,2]-(b[:,2].min()+b[:,2].max())/2)<2)]; bl=near[:,1].min() if len(near) else 0
            if b[:,1].min()<bl-.15: w='  << STICKS OUT %.2f m below the body when up'%(bl-b[:,1].min())
            if not p['steps']: w='  << has NO movement'
            elif m<.5: w='  << hardly moves'
            low.append(a[:,1].min())
        elif b[:,1].min()<a[:,1].min()-.1: w='  << gear door hangs lower when the gear is up than when parked'
        elif m<=.05 and abs(h-a).max()<.05: w='  << gear door never moves'
    else:
        if m<.4: w='  << door hardly moves'
        if b[:,1].min()<.3: w='  << open door touches the ground'
    bad+=bool(w); print(f"{p['ch']} {p['name'][:22]:22} parked {f(a)} | open or up {f(b)}{w}")
if low: print('wheels: lowest gear points when parked',sorted(round(float(x),2) for x in low)[:6])
print('problems:',bad)
