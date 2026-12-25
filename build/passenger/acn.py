import sys,re
def parse(path): # AC3D: list of (name, texture, texrep, verts, surfaces, crease) with world offsets
    L=open(path,encoding='latin-1').read().split('\n'); i=[1]; out=[]; mats=[]
    while L[i[0]].startswith('MATERIAL'):
        m=re.findall(r'(rgb|trans)\s+([-\d.e ]+)',L[i[0]]); d=dict((k,[float(x) for x in v.split()]) for k,v in m); mats.append((d['rgb'],d.get('trans',[0])[0])); i[0]+=1
    def obj(off,rot,anc=()):
        typ=L[i[0]].split()[1]; i[0]+=1; name=tex='';loc=[0,0,0];R=None;V=[];S=[];rep=(1,1);toff=(0,0);crease=45
        while True:
            l=L[i[0]]; k=l.split(None,1); i[0]+=1
            if not k: continue
            c=k[0]
            if c=='name': name=k[1].strip().strip('"')
            elif c=='texture': tex=k[1].strip().split('"')[1] if '"' in k[1] else k[1].strip()
            elif c=='texrep': rep=tuple(map(float,k[1].split()))
            elif c=='texoff': toff=tuple(map(float,k[1].split()))
            elif c=='crease': crease=float(k[1])
            elif c=='loc': loc=list(map(float,k[1].split()))
            elif c=='rot': R=list(map(float,k[1].split()))
            elif c=='data': i[0]+=1
            elif c=='numvert':
                n=int(k[1]); V=[tuple(map(float,x.split()[:3])) for x in L[i[0]:i[0]+n]]; i[0]+=n
            elif c=='numsurf':
                for _ in range(int(k[1])):
                    fl=int(L[i[0]].split()[1],16); i[0]+=1; mt=0
                    if L[i[0]].startswith('mat'): mt=int(L[i[0]].split()[1]); i[0]+=1
                    n=int(L[i[0]].split()[1]); i[0]+=1; S.append((fl,mt,[(int(a[0]),float(a[1]),float(a[2])) for a in (x.split() for x in L[i[0]:i[0]+n])])); i[0]+=n
            elif c=='kids':
                o=[off[j]+loc[j] for j in range(3)]
                if R: print('ROT in',name,R)
                if S: out.append(dict(name=name,path=list(anc)+[name],tex=tex,rep=rep,toff=toff,crease=crease,V=[(v[0]+o[0],v[1]+o[1],v[2]+o[2]) for v in V],S=S))
                for _ in range(int(k[1])): obj(o,None,tuple(anc)+(name,))
                return
    obj([0,0,0],None); return out,mats
if __name__=='__main__':
    for f in sys.argv[1:]:
        o,m=parse(f); print('##',f.split('/')[-1],len(o),'objects'); 
        for x in o:
            t=sum(len(s[2])-2 for s in x['S'] if s[0]&15==0); xs=list(zip(*x['V'])); print(f"{x['name']}|{x['tex'].split('/')[-1]}|{t}|{min(xs[0]):.1f}..{max(xs[0]):.1f}|{min(xs[1]):.1f}..{max(xs[1]):.1f}|{min(xs[2]):.1f}..{max(xs[2]):.1f}",end='; ')
        print()
