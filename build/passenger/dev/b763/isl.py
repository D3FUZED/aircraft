import json
L=json.load(open('full/b763/layout.json')); 
for s in sorted(L['isl'],key=lambda s:-s['pos'][2]*s['pos'][3]): print(s['tex'],s['pos'],s['kind'],'cen %.2f up %.2f'%(s['cen'],s['up']),[round(x,2) for x in s['box']])
