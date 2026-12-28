# usage: uzb.py <tools/paint/airlines/UzbekistanAirways.json>: the L-410's part of the description. Places read off a photo of UK41002, in metres of the model
import json,sys; p=sys.argv[1]; J=json.load(open(p)); f=lambda z:round((z+7.2)/14.39,4)
up=[(-3.56,1.0),(-3.42,.66),(-3.18,.47),(-2.77,.40),(-1.57,.345),(-.1,.36),(1.13,.37),(2.3,.335),(3.7,.29),(6.17,.23)]; dn=[(-6.75,-1.8),(-6.33,-1.41),(-5.79,-.94),(-5.35,-.73),(-4.81,-.635),(-3.6,-.62),(-2.47,-.64),(-.1,-.67),(1.13,-.67),(2.3,-.61),(3.7,-.50),(5.0,-.37),(6.3,-.23),(6.9,-.17)]
v=lambda m:round(m/.858 if m>0 else m/1.252,3); RED,BLUE,GREEN,NAVY='#d8362f','#1482c6','#2f9f38','#14284b'
L=lambda P,d:[[f(z),v(m+d)] for z,m in P]; flag=lambda a,b:[[.70,a],[1.06,a],[1.06,b],[.70,b]]
T={'fin':BLUE,'tip':BLUE,'engine':'#fdfdfd','panes':True,
 'shapes':[{'above':L(up,-.028),'color':RED},{'above':L(up,.028),'color':BLUE},{'below':L(dn,.025),'color':RED},{'below':L(dn,-.025),'color':GREEN},
  *[{'on':'fin','poly':flag(a,b),'smooth':False,'color':c} for a,b,c in((.853,.955,'#d8362f'),(.853,.879,'#1c9637'),(.884,.924,'#fdfdfd'),(.929,.955,'#1b2f6b'))]],
 'emblems':[{'logo':'game:UZB','recolor':{'#f8da55':'#fcbc26','#ed3237':'#df3b33'},'at':[.43,.57],'h':.35,'flip':True}],
 'titles':[{'text':'UZBEKISTAN','font':'arimo','weight':700,'slant':.1,'color':NAVY,'x':f(-3.33),'v':-.735,'h':.54}],
 'enginesigns':[],'engineshapes':[{'poly':[[1.9,1.4],[1.5,.6],[1.45,.2],[1.9,.02],[2.35,-.12],[2.6,-.45],[2.9,-.62],[4.0,-.45],[5.4,-.2],[5.4,1.4]],'color':'#22304a'}],
 'tipsigns':[{'logo':'game:UZB','recolor':{'#f8da55':'#fcbc26','#ed3237':'#df3b33'},'side':'left','face':'out','dx':-.42,'at':.52,'h':.5}]}
if 'l410' not in J['on']: J['on'].append('l410')
def one(o,n=0):
    s=json.dumps(o,ensure_ascii=False); pad='  '*(n+1)
    if len(s)<200 or n>3: return s
    if isinstance(o,dict): return '{\n'+',\n'.join(f'{pad}{json.dumps(k)}: {one(v,n+1)}' for k,v in o.items())+'\n'+'  '*n+'}'
    return '[\n'+',\n'.join(pad+one(v,n+1) for v in o)+'\n'+'  '*n+']'
J['types']={**J.get('types',{}),'l410':T}; open(p,'w').write(one(J)+'\n')
