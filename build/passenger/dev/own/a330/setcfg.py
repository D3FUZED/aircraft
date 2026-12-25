# Points the settings of a332 and a333 to our own sheets (only the keys 'liveries' and 'textures').  usage: setcfg.py
import json,os; H=os.path.dirname(os.path.abspath(__file__)); W=H+'/../../..'; H=os.path.realpath(H)
for t in('a332','a333'):
    f=f'{W}/cfg/{t}.json'; c=json.load(open(f)); n=0
    for l,v in c['liveries'].items():
        p=f'{H}/{t}_{l}.png'
        if l=='Default': p=f'{H}/{t}_base.png'
        if os.path.exists(p): v['paint']=p; n+=1
        q=f'{H}/{t}_{l}_frame.png'
        if os.path.exists(q): v['tex']={'windshield_pane.png':q}
    for k,p in(('windshield_pane.png',f'{H}/{t}_frame.png'),('windshield.png',f'{H}/glass.png')):
        if os.path.exists(p): c['textures'][k]=p
    json.dump(c,open(f,'w'),indent=1); print(t,n,'paints',{k:v for k,v in c['textures'].items() if v and v.startswith('/')})
