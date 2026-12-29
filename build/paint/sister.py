# sister.py <type>: gives a shape that sister.mjs made its place in the pictures of the other one, such as the A319 in those of the A320. Once after sister.mjs, and after the white picture has changed.
# It does the white picture, the one for nicknames, and those that came with the model. The pictures that have a description get theirs from kit.py, whenever the other one is painted.
import json,os,sys,glob,numpy as np
from PIL import Image
from scipy.ndimage import binary_dilation,distance_transform_edt
H=os.path.dirname(os.path.abspath(__file__)); A=os.path.abspath(H+'/../../assets/aircraft'); ALL={k:v for k,v in json.load(open(H+'/sisters.json')).items() if k!='about'}
def of(t): return [k for k,v in ALL.items() if v['of']==t] # who shares the pictures of this one
def rows(S,s): return np.arange(s['v'][0]-3,min(int(s['v'][1])+4,S['size'][1])).astype(int) # a little more than the strip itself, so that nothing else shines in at its edge
def places(S,s): # for every column of the new place of a strip: metres along the shorter body
    k,o=s.get('k',S['k']),s.get('own',S['own']); x=np.arange(max(0,round(k*S['room'][0]+o)),min(S['size'][0],round(k*S['room'][1]+o))); return x,(x+.5-o)/k
def take(row,S,s,z): # what a row of a picture shows at these metres of the longer body
    x=(s.get('k',S['k'])*z+s.get('u',S['u'])-.5).clip(0,S['size'][0]-1.001); i=x.astype(int); f=(x-i)[:,None]; return row[i]*(1-f)+row[i+1]*f
def back(S,z): L=np.array(S['line'],float); return np.interp(z,L[:,1],L[:,0]) # the place on the longer body that a place on the shorter one was made of
def whole(S,z): # the same for the row of windows, where whole windows are left out: they have to keep their form and their distance
    out=z.copy()
    for end,add in reversed(S['windows']): out=np.where(z<end,z+add,out)
    return out
def letters(S,z,until): # and for paint: whatever ends before `until` keeps its size and its distance to the front door, and what lies behind `rear` that to the rear door. What is between them is drawn together
    a,b,r=S['nose at'],S['tail at'],S['rear']; return np.interp(z,[-40+a,until+a,r+b,40+b],[-40,until,r,40])
def details(im,S): # the white picture: windows, doors and lines
    new=im.copy()
    for s in S['strips']:
        x,z=places(S,s); a,b=s.get('under',(0,-9))
        for y in rows(S,s): new[y+s['down'],x]=take(im[y],S,s,back(S,z) if a-3*(a==s['v'][0])<=y<=b+3*(b==s['v'][1]) else whole(S,z))
    return new
def fill(im,hole): # what is hidden under windows and lines: as smooth as a skin that is stretched over them
    near=distance_transform_edt(hole,return_distances=False,return_indices=True); q=im[near[0],near[1]].copy(); ys,xs=np.nonzero(hole)
    for _ in range(300):
        p=np.pad(q,((1,1),(1,1),(0,0)),'edge'); q[ys,xs]=((p[:-2,1:-1]+p[2:,1:-1]+p[1:-1,:-2]+p[1:-1,2:])/4)[ys,xs]
    return q
def paint(im,base,S,until,wipe=()): # a picture that came with the model. Where the windows of both bodies fall on each other, it stays as it is; elsewhere its colours are taken without windows and lines and get ours
    white=np.percentile(base.min(2)[600:760],80); f=(base/white).clip(.02,1.02); new=im.copy()
    for s in S['strips']:
        x,z=places(S,s); r=rows(S,s); at=letters(S,z,until); line=binary_dilation(f[r].min(2)<.95,iterations=2); clean=fill(im[r],line)
        was=np.stack([take(f[y],S,s,at) for y in r]); now=np.stack([f[y+s['down'],x] for y in r]); off=np.abs(was-now).max(2)>.25
        col=binary_dilation(off.sum(0)>5,iterations=6)
        for i,y in enumerate(r): new[y+s['down'],x]=np.where(col[:,None],take(clean[i],S,s,at)*now[i],take(im[y],S,s,at)).clip(0,255)
    for x0,y0,x1,y1 in wipe: new[y0:y1,x0:x1]=np.median(new[y0-2:y1+2,[x0-2,x1+1]].reshape(-1,3),0)*f[y0:y1,x0:x1]/f[y0-2:y1+2,[x0-2,x1+1]].max() # words that name the other aircraft
    return new
def join(im,own,t): # im: the finished picture of the other one, own: what kit.py painted on the shape t. Its part of the body goes into im, and in front of the front door and behind the rear one im goes on as it is there
    S=ALL[t]; im=np.asarray(im).astype('f4'); own=np.asarray(own).astype('f4'); new=im.copy()
    for s in S['strips']:
        x,z=places(S,s); mid=((z>S['from'][0])&(z<S['from'][1]))[:,None]; far=np.where(z<0,z-S['nose at'],z-S['tail at'])
        for y in rows(S,s): new[y+s['down'],x]=np.where(mid,own[y+s['down'],x],take(im[y],S,s,far))
    return Image.fromarray(new.round().clip(0,255).astype('u1'))
def load(f): return np.asarray(Image.open(f).convert('RGB')).astype('f4')
if __name__=='__main__':
    t=sys.argv[1]; S=ALL[t]; o=S['of']; save=lambda a,f,**k:(Image.fromarray(a.round().clip(0,255).astype('u1')).save(f,**k),print(os.path.relpath(f,A),os.path.getsize(f)//1024,'KB',flush=True))
    f=f'{A}/{o}/Default.webp'; base=details(load(f),S); save(base,f,quality=92,method=5)
    for n,until in S['letters'].items(): f=f'{A}/{o}/{n}.webp'; save(paint(load(f),base,S,until,S.get('wipe',{}).get(n,())),f,quality=90,method=5)
    left=[n for n in json.load(open(A+'/meta.json'))[o]['paint'] if n not in S['letters'] and n!='Default' and not (os.path.exists(f'{H}/airlines/{n}.json') and o in json.load(open(f'{H}/airlines/{n}.json'))['on'])]
    print('Next: node dump.mjs ../../assets/aircraft work/geo, and kit.py for every airline that has',o,'in its description, and Own.','Say in sisters.json where the letters of these end: '+', '.join(left) if left else '')
