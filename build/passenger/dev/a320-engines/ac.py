import sys
# lists the objects of an .ac file: name, texture, corners, surfaces, box
def load(f):
    L=open(f,errors='replace').read().split('\n'); i=0; objs=[]
    stack=[]; cur=None
    def parse(i, off):
        o={'name':'','tex':None,'loc':[0,0,0],'v':[],'s':[],'mats':0}
        while i<len(L):
            t=L[i].split()
            if not t: i+=1; continue
            k=t[0]
            if k=='name': o['name']=L[i][5:].strip().strip('"')
            elif k=='texture': o['tex']=t[1]
            elif k=='loc': o['loc']=[float(x) for x in t[1:4]]
            elif k=='data': i+=2; continue
            elif k=='numvert':
                n=int(t[1]); 
                for q in range(n): o['v'].append([float(x) for x in L[i+1+q].split()[:3]])
                i+=n
            elif k=='numsurf':
                n=int(t[1]); i+=1
                for q in range(n):
                    fl=L[i].split()[1]; i+=1
                    mat=0
                    if L[i].startswith('mat'): mat=int(L[i].split()[1]); i+=1
                    m=int(L[i].split()[1]); i+=1
                    refs=[]
                    for w in range(m):
                        a=L[i].split(); refs.append((int(a[0]),float(a[1]),float(a[2]))); i+=1
                    o['s'].append((fl,mat,refs))
                continue
            elif k=='kids':
                n=int(t[1]); i+=1
                base=[off[c]+o['loc'][c] for c in range(3)]
                o['base']=base; objs.append(o)
                for q in range(n):
                    i=parse(i+1,base)
                return i
            i+=1
        return i
    while i<len(L) and not L[i].startswith('OBJECT'): i+=1
    mats=[l for l in L[:i] if l.startswith('MATERIAL')]
    parse(i+1,[0,0,0])
    return mats,objs
if __name__=='__main__':
    mats,objs=load(sys.argv[1])
    print(len(mats),'materials')
    for o in objs:
        if not o['v']: continue
        P=[[p[c]+o['base'][c] for c in range(3)] for p in o['v']]
        b=[(round(min(p[c] for p in P),2),round(max(p[c] for p in P),2)) for c in range(3)]
        print(f"{o['name'][:34]:34} {str(o['tex'])[:26]:26} v{len(P):6} s{len(o['s']):6} {b}")
