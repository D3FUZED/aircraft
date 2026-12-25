# ATR 72: own copy of the body file from dogsaysmoo/atr-72-500 (GPL v2, 3d model by Ryan Miller) with two repairs, both worked out for the freighter version first:
# the nose leg is longer (its wheel hung 0.11 m above the ground), and plates fill the gap between fin and rudder, where one could see the sky. Writes xml/at76.ac
import re
W4=__import__('os').path.dirname(__import__('os').path.dirname(__import__('os').path.abspath(__file__)))+'/'; S='/work/originals/dogsaysmoo/atr-72-500/Models/ATR-72-500'; NOSE=.112
L=open(S+'.ac',encoding='latin-1').read().split('\n'); i=0; name=''; m=0
while i<len(L):
    if L[i].startswith('OBJECT'): name=''
    elif L[i].startswith('name '): name=L[i].split(None,1)[1].strip().strip('"')
    elif L[i].startswith('numvert '):
        n=int(L[i].split()[1])
        if re.match(r'GearN(Strut|Bearing|Tires)',name):
            for k in range(i+1,i+1+n):
                q=L[k].split()
                if name!='GearNStrutHi' or float(q[1])<-3.2: q[1]='%.5f'%(float(q[1])-NOSE); L[k]=' '.join(q); m+=1
        i+=n
    i+=1
G=[]; V=[]
for pts,w in(([(11.215,-.74),(12.335,2.47)],(.11,0)),([(12.36,2.499),(12.58,2.499)],(0,.06)),([(12.60,2.52),(12.735,2.79)],(.08,0)),([(12.75,2.82),(13.13,3.58)],(.07,0))):
    for s in(1,-1):
        (a,b),(c,d)=pts; q=[(a-w[0],b-w[1]),(c-w[0],d-w[1]),(c+w[0],d+w[1]),(a+w[0],b+w[1])]; area=sum(q[i][0]*q[(i+1)%4][1]-q[(i+1)%4][0]*q[i][1] for i in range(4)); q=q[::-1] if (area>0)!=(s>0) else q; n=len(V); V+=[(x,y,s*(.05 if b<2.8 else .035)) for x,y in q]
        uv=(lambda x,y:(.03649613*x+.50048873,.03649614*y+.59922128) if s>0 else (-.03649613*x+.50056364,.03649614*y+.8570338)); G+=['SURF 0x10','mat 0','refs 4']+['%d %.6f %.6f'%(n+i,*uv(*q[i])) for i in range(4)]
i=next(i for i,l in enumerate(L) if l.startswith('OBJECT world')); k=next(j for j in range(i,len(L)) if L[j].startswith('kids ')); L[k]='kids %d'%(int(L[k].split()[1])+1)
L[k+1:k+1]=['OBJECT poly','name "GapFill"','texture "EXK.png"','numvert %d'%len(V)]+['%.5f %.5f %.5f'%v for v in V]+['numsurf %d'%(len(G)//7)]+G+['kids 0']
open(W4+'xml/at76.ac','w',encoding='latin-1').write('\n'.join(L)); print('leg points moved',m,'gap plates',len(G)//7)
