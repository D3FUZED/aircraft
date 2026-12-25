# points the liveries (and wing.png) of cfg/e175|e190|e295.json at the pictures of this folder, as far as they exist; run after paint.py, keep.py, fgclean.py, wing.py
import json,os
O=os.path.dirname(os.path.abspath(__file__))+'/'; W=O+'../../../'
for t in('e175','e190','e295'):
    p=os.path.normpath(f'{W}cfg/{t}.json'); J=json.load(open(p)); n=[]
    for k,l in J['liveries'].items():
        f=O+f'{t}_{k}.png'
        if l.get('traffic'): f=O+f'{t}_Default.png' # only the parts that the background aircraft doesn't cover
        g=O+f'fg_{k}.png' # sheet of the background aircraft without its front doors (fgclean.py): the steps that took them out are no longer needed
        if l.get('traffic') and os.path.exists(g) and l['picture']!=g: l['picture']=g; l['clean']['doors']=[b for b in l['clean']['doors'] if not(b[0]<9)]; n.append(k)
        if k=='AlaskaAirlines' and l['clean']['cockpit'][2]!=3.2: l['clean']['cockpit'][2]=3.2; n.append(k) # the cockpit windows of that aircraft end at 3.4 m; lower down it cut the tip of the A
        if os.path.exists(f) and l['paint']!=f: l['paint']=f; n.append(k)
    f=O+'wing.png'
    if os.path.exists(f) and J['textures']['wing.png']!=f: J['textures']['wing.png']=f; n.append('wing.png')
    if n: json.dump(J,open(p,'w'),indent=1); print(t,'changed:',*n)
