# usage: ejet_lite.py <in.ac> <out.ac>: far too heavy parts (engine covers, tyres, legs) get fewer triangles, so that body and doors can keep all of theirs
import sys,re,os,json,subprocess,numpy as np
H='/work/w4/'; src,out=sys.argv[1:3]; T=H+'dev/lite_'+os.path.basename(out)[:-3]; os.makedirs(T,exist_ok=True)
WANT=[(r'^e2\.nacelle',1100),(r'^e2\.fan',900),(r'^e2\.engine',330),(r'^e2\.flapac',170),(r'^e2\.wing\.(l\.[12]|003)$',420),(r'^e2\.pylon',160),(r'^nacelle',1000),(r'^reverser',350),(r'^gear\.n$',1300),(r'^tire',800),(r'^gear\.[lr]$|^gear\.[lr]\.001$',650),(r'^fan\.',700),(r'^flap\.[lr]\.00[013]$',420),(r'^flap\.l\.005$',300),(r'^wing\.00[158]$',420),(r'^winglet',220)]
L=open(src,encoding='latin-1').read().split('\n'); i=0; jobs=[]
while i<len(L):
    if L[i].startswith('OBJECT'): name=''
    m=re.match(r'name "(.*)"',L[i].strip()); 
    if m: name=m[1]
    if L[i].startswith('numvert'):
        a=i; n=int(L[i].split()[1]); V=np.array([[float(x) for x in l.split()[:3]] for l in L[i+1:i+1+n]]); i+=1+n
        while not L[i].startswith('numsurf'): i+=1
        mid=L[a+1+n:i]; ns=int(L[i].split()[1]); i+=1; F=[]
        for _ in range(ns):
            fl=L[i]; i+=1; mt=None
            if L[i].startswith('mat'): mt=L[i]; i+=1
            k=int(L[i].split()[1]); F.append((fl,mt,[(int(x),float(y),float(z)) for x,y,z in (l.split()[:3] for l in L[i+1:i+1+k])])); i+=1+k
        w=next((w for r,w in WANT if re.search(r,name)),None); nt=sum(len(f[2])-2 for f in F)
        if w and nt>w*1.25: jobs.append((a,i,name,w,V,mid,F))
        continue
    i+=1
lst=[]
for j,(a,b,name,w,V,mid,F) in enumerate(jobs):
    key={}; P=[]; U=[]; I=[]
    for fl,mt,s in F:
        for k in range(1,len(s)-1):
            t=[]
            for q in (s[0],s[k],s[k+1]):
                kk=(tuple(np.round(V[q[0]],4)),round(q[1],4),round(q[2],4))
                if kk not in key: key[kk]=len(P); P.append(V[q[0]]); U.append(q[1:])
                t.append(key[kk])
            if len(set(t))==3: I+=t
    np.array(P,'<f4').tofile(f'{T}/{j}.P'); np.array(U,'<f4').tofile(f'{T}/{j}.U'); np.array(I,'<u4').tofile(f'{T}/{j}.I'); lst.append(dict(f=str(j),n=w,err=.03,name=name)); jobs[j]+=(P,U)
json.dump(lst,open(T+'/list.json','w')); print(subprocess.run(['node',H+'dev/ejet_simp.mjs',T],cwd=H,capture_output=True,text=True).stdout)
for j,(a,b,name,w,V,mid,F,P,U) in reversed(list(enumerate(jobs))):
    J=np.fromfile(f'{T}/{j}.J','<u4').reshape(-1,3); used,inv=np.unique(J,return_inverse=True); inv=inv.reshape(-1,3); fl,mt=F[0][0],F[0][1]
    R=['numvert %d'%len(used)]+['%.5f %.5f %.5f'%tuple(P[v]) for v in used]+mid+['numsurf %d'%len(J)]
    for t,o in zip(inv,J): R+=[fl]+([mt] if mt else [])+['refs 3']+['%d %.5f %.5f'%(x,*U[y]) for x,y in zip(t,o)]
    L[a:b]=R
open(out,'w',encoding='latin-1').write('\n'.join(L))
