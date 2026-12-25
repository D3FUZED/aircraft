# notice.py <folder with <type>/model.json> ...: writes who made each aircraft, when it was changed and under which licence as the first field of every model.json, from credits.json. Run it after every build.
import json,sys,os,re; H=os.path.dirname(os.path.abspath(__file__)); C=json.load(open(H+'/credits.json')); BY={t:(k,s) for k,s in C['sources'].items() for t in s['types']}
EXTRA={'bmax':['b738','b739','a320fam'],'b739':['b738'],'b75f':['b757'],'b76f':[],'at7f':['atr'],'c208':['atr']}
def text(t):
    k,s=BY[t]; q=lambda x:x.replace('`',''); src=[s]+[C['sources'][x] for x in EXTRA.get(k,[])]; P=[]; cp=[x['copyright'] for x in src if 'copyright' in x]
    for x in src: # every model it was made from, with its own authors
        fr=[f for f in x['from'] if ' above' not in f]; au=x['authors']
        if au.startswith('The authors of'): au=re.sub(r'^The authors of the [^.]*?(?: and (?=[A-Z][a-z]+ [A-Z])|\. |$)','',au) # those are named with their own model
        if fr or au: P.append((x['label']+': ' if len(src)>1 else '')+q('; '.join(fr))+(('. ' if fr else '')+'By '+au if au else ''))
    return f"{C['names'][t]}, for the game Mind the Wings. A changed version of free models by the FlightGear community. "+''.join(c+'. ' for c in cp)+f"Made from: {'. '.join(P)}. (fgdata is gitlab.com/flightgear/fgdata at ce3e2488fc2bbf32314c49a7f763f2543cd1f35c.) Changed on {C['date']} by the makers of the game: turned into glTF in three levels of detail, doors and gear made to move, paint laid out again. This file and the pictures beside it are free software: you may pass them on and change them under the GNU General Public License, version 2, https://www.gnu.org/licenses/old-licenses/gpl-2.0.html. They come WITHOUT ANY WARRANTY, without even the implied warranty of merchantability or fitness for a particular purpose. Airline names and logos belong to their owners, who have nothing to do with this game."
if __name__=='__main__':
    n=0
    for r in sys.argv[1:]:
        for t in sorted(os.listdir(r)):
            p=f'{r}/{t}/model.json'
            if t not in BY or not os.path.exists(p): continue
            d=json.load(open(p)); d.pop('notice',None); o=json.dumps({'notice':text(t),**d},ensure_ascii=False,separators=(',',':'))
            if open(p).read()!=o: open(p,'w').write(o); n+=1
    print('notices written',n)
