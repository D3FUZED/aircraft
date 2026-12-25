# writes cfg/a320.json, cfg/a321.json, cfg/a21n.json (run after a change here; then mkxml.py)
import json,os,sys; W=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
F='legoboyvdlp/a320-family/Models/Fuselage/res/'; L='legoboyvdlp/a320-family-liveries/Liveries/'; AI='flightgear/fgdata/AI/Aircraft/'
com=json.load(open(W+'/cfg/_common.json'))['default']['drop']; a20=json.load(open(W+'/cfg/a20n.json'))
sys.path.insert(0,W+'/dev/a32x'); from lay import CUT; DEV=W+'/dev/a32x/'; LJ=json.load(open(DEV+'liveries.json'))
def typ(tid,eng,real,**k):
    e={'CFM56':('CFM56.ac','engine-CFM56.png',L+'CFM/2k/CFM56-white.png'),'LEAP':('CFMLEAP1A.ac','engine-leap1a.png',L+'CFM-NEO/2k/CFM-LEAP-white.png')}[eng]
    return dict(rows=.5,bodies=[dict(file=DEV+('A320-body.ac' if tid=='a320' else 'A321-body.ac'),xml=['xml/a320.xml']),dict(file=F+e[0] if tid=='a320' else DEV+{'CFM56':'A321-CFM56.ac','LEAP':'A321-LEAP.ac'}[eng])],main=['Fuse-Main.png'],textures={'Fuse-Main.png':None,e[1]:e[2],'LandingGears.png':F+'LandingGears.png'},doors=a20['doors'],real=real,asglass='^Windsheild',realHeight=11.76,**{'drop':com,**k})
com=com.replace('|\\.inner$','|^(?!Engine|Reverser).*\\.inner$'); assert '(?!Engine|Reverser)' in com; fence=com.replace('WingtipFence','^Sharklet'); assert fence!=com
P=lambda f:dict(paint=L+f)
def tr(m,a,paint=L+'PW-NEO/4k/KZR-fuselage.png',**k): d=m.upper(); return dict(paint=paint,traffic=m,picture=AI+f'{d}/Textures/{a}/{d}-tex.png',**k)
E=lambda f:{'engine-CFM56.png':f if f.startswith('/') else L+'CFM/2k/'+f+'-engine.png'}
a321=typ('a321','CFM56',[44.51,35.8],cut=CUT)
def livs(tid,eng):
    r={}
    for n,l in LJ[tid].items():
        r[n]=dict(paint=f'{DEV}paint/{tid}/{n}.png'); e=l.get('engine')
        if e: r[n]['tex']=E(f'{DEV}paint/engine/{n}.png' if isinstance(e,list) else e)
        if 'cowl' in l: r[n]['cowl']=l['cowl']
    return r
a321['liveries']=livs('a321','CFM56'); json.dump(a321,open(W+'/cfg/a321.json','w'),indent=1)
a320=typ('a320','CFM56',[37.57,34.1]); a320['drop']=fence; a320['liveries']=livs('a320','CFM56'); json.dump(a320,open(W+'/cfg/a320.json','w'),indent=1)
a21n=typ('a21n','LEAP',[44.51,35.8],cut=CUT); a21n['liveries']=livs('a21n','LEAP'); json.dump(a21n,open(W+'/cfg/a21n.json','w'),indent=1)
