# anims.py <file.xml> [property regex]: the movements in an animation file: kind, property, objects, curve
import sys,re,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import moves
p=sys.argv[1]; p=p if p.startswith('/') or p.startswith('xml/') else '/work/originals/'+p; rx=re.compile(sys.argv[2] if len(sys.argv)>2 else '.')
for a in moves.read(p):
    if a['k']=='group': 
        if len(sys.argv)<3: print('group',a['name'],a['names'][:8])
        continue
    if rx.search(a['prop']): print({'r':'rotate','t':'move  '}[a['k']],a['prop'][-46:],a['names'][:8],('+%d more'%(len(a['names'])-8) if len(a['names'])>8 else ''),'curve',a['ent'] or ('x%g+%g'%(a['factor'],a['offset']),a['lo'],a['hi']),'axis',a['axobj'] or [round(x,3) for x in a['axis']],'centre',[round(x,2) for x in a['cen']])
