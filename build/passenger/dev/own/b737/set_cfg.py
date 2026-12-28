# Names our own paint sheets in cfg/b738, b739, b38m and b39m.json (only the "paint" of Default, AlaskaAirlines, UnitedAirlines and KLM; nothing else in the files changes).
import json,os; H=os.path.dirname(os.path.abspath(__file__)); W=os.path.dirname(os.path.dirname(os.path.dirname(H)))
P={'b737':dict(Default='b737_Default',KLM='b737_KLM',UnitedAirlines='b737_UnitedAirlines'),'b738':dict(Default='b738_Default',AlaskaAirlines='b738_AlaskaAirlines',UnitedAirlines='b738_UnitedAirlines',KLM='b738_KLM'),'b739':dict(Default='b739_Default',AlaskaAirlines='b739_AlaskaAirlines',UnitedAirlines='b739_UnitedAirlines'),'b38m':dict(Default='b738_Default',AlaskaAirlines='b38m_AlaskaAirlines',UnitedAirlines='b38m_UnitedAirlines'),'b39m':dict(Default='b739_Default',AlaskaAirlines='b39m_AlaskaAirlines',UnitedAirlines='b39m_UnitedAirlines')}
for t,q in P.items():
    f=f'{W}/cfg/{t}.json'; s=open(f).read(); c=json.loads(s); d=json.loads(s)
    for n,p in q.items(): old=c['liveries'].get(n,{}).get('paint'); d['liveries'].setdefault(n,{}); new=f'{H}/{p}.png'; assert os.path.exists(new); d['liveries'][n]['paint']=new; print(t,n,old,'->',new)
    ind=len(s.split('\n')[1])-len(s.split('\n')[1].lstrip()); o=json.dumps(d,indent=ind); o=o+('\n' if s.endswith('\n') else '')
    assert json.dumps(c,indent=ind)==s.rstrip('\n'),'another way of writing: '+f
    if o!=s: open(f,'w').write(o)
