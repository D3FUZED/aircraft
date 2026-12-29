# lamps.py: ../venv/bin/python -I dev/b190/lamps.py [lights.json ...] (from w4, after all.sh). Puts the lamps of the 1900D into ../p4/lights.json, or into the files named after it. Their places come from prep.py (places.json), just outside the skin
import sys,os,json; D=os.path.dirname(os.path.abspath(__file__))+'/'; P=json.load(open(D+'places.json')); A=P['at']
def lamp(k,p,d,a,c,src='model',**x): return dict(k=k,p=[round(float(v),3)+0. for v in p],d=d,a=a,c=c,src=src,**x)
both=lambda k,p,d,a,c,src='model': [lamp(k,[s*abs(p[0]),p[1],p[2]],[s*d[0],d[1],d[2]],a,c if isinstance(c,str) else c[s<0],src) for s in(1,-1)]
LAMPS=[lamp('beacon',A['beaconT'],[0,1,0],98,'red'),lamp('beacon',A['beaconB'],[0,-1,0],98,'red'), # on the tailplane and under the belly
 *both('nav',A['nav'],[.769,0,-.639],62,('green','red')),*both('strobe',A['strobe'],[.751,0,-.661],112,'white'),lamp('nav',A['tail'],[0,0,1],70,'white'), # wing tips, end of the pod on the tail
 *both('landing',A['landing'],[0,-.08,-.997],24,'warm'),lamp('taxi',A['taxi'],[0,-.129,-.992],34,'warm',gear=1), # front edge beside the engines, plate of the front wheel
 *both('wing',A['ice'],[.62,0,.785],45,'warm','placed')] # on the engine housing, at the front edge of the wing
LIGHTS=dict(flash='atr',fin=[0,0,0,10000],lamps=LAMPS)
if __name__=='__main__':
    for f in sys.argv[1:] or [D+'../../../p4/lights.json']: b=json.load(open(f)); b['types']['b190']=LIGHTS; json.dump(b,open(f,'w'),separators=(',',':'),ensure_ascii=False); print('lamps',len(LAMPS),f)
