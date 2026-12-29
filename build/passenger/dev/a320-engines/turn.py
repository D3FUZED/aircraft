# Turns the parts of the new engines right side out: everything but the pylon was wound the other way round.
import json,sys
f=sys.argv[1]; s=open(f).read(); d=json.loads(s)
for levels in d.values():
    for L in levels:
        use={}
        for k,l in L['of'].items():
            for i in l: use.setdefault(i,set()).add(k=='pylon')
        both=[i for i,u in use.items() if len(u)>1]; print('shared with the pylon',len(both))
        new={}
        for i in both:
            new[i]=len(L['p'])//3; L['p']+=L['p'][i*3:i*3+3]; L['n']+=L['n'][i*3:i*3+3]
        for k,l in L['of'].items():
            if k=='pylon': continue
            l=[new.get(i,i) for i in l]
            for t in range(0,len(l),3): l[t+1],l[t+2]=l[t+2],l[t+1]
            L['of'][k]=l
        done={i for k,l in L['of'].items() if k!='pylon' for i in l}
        for i in done: L['n'][i*3:i*3+3]=[-v for v in L['n'][i*3:i*3+3]]
json.dump(d,open(f,'w'),separators=(',',':')); print(len(s),len(open(f).read()))
