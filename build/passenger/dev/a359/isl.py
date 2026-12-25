import json,sys
L=json.load(open('/work/w4/full/%s/layout.json'%sys.argv[1])); r=sorted(L['isl'],key=lambda s:-s['pos'][2]*s['pos'][3]); T=sum(s['pos'][2]*s['pos'][3] for s in r); print('fill %.2f'%(T/L['W']/L['H']))
for s in r[:34]: print(s['tex'],'px',s['pos'],'box',[round(float(x),3) for x in s['box']],'cen %.2f up %.2f'%(s['cen'],s['up']),s.get('kind'),round(s['pos'][2]*s['pos'][3]/T*100,1))
