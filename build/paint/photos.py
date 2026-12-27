# photos.py <folder> tag <how many> <tag...>       a Flickr tag page: the airline in one word (centrumair), with the type (klmembraer190) or a registration (uk32130)
# photos.py <folder> page <address> [address...]   the photo on a page that web search found: a Flickr photo page (www.flickr.com/photos/<who>/<number>) or a Commons file page
# Only to look at while painting, never copied into the game. Flickr's robots.txt closes its search page to programs, so don't fetch that one: use tags, or the web search tool. One page every 3 seconds for all painters together.
import sys,os,re,time,fcntl,html,urllib.parse,subprocess
UA='paint-kit/1.0'; H=os.path.dirname(os.path.abspath(__file__))+'/work'
def get(u,out=None):
    with open(H+'/cache/wait','a') as f:
        fcntl.flock(f,fcntl.LOCK_EX); time.sleep(.7 if out else 3); r=subprocess.run(['curl','-sSL','--max-time','40','-A',UA,*(['-o',out,'-w','%{http_code}'] if out else ['-w','\n%{http_code}']),u],capture_output=True)
    if out: return r.stdout.decode()
    b,_,c=r.stdout.rpartition(b'\n')
    if c!=b'200': print('answer',c.decode(),u[:90],'(nothing taken from it)'); return ''
    return b.decode('utf8','replace')
d,how=sys.argv[1:3]; os.makedirs(d,exist_ok=True); k=max([int(f.split('.')[0])+1 for f in os.listdir(d) if f[0].isdigit()] or [0]); got=[]
if how=='page':
    for u in sys.argv[3:]:
        if not re.match(r'https://(www\.flickr\.com/photos/|commons\.wikimedia\.org/wiki/File:)',u) or '/photos/tags/' in u: print('only Flickr photo pages and Commons file pages:',u); continue
        t=get(u); m=re.search(r'<meta property="og:image" content="([^"]+)"',t); n=re.search(r'<title>([^<]+)</title>',t); got.append((html.unescape(n[1]) if n else u,html.unescape(m[1]) if m else None))
elif how=='tag':
    n=int(sys.argv[3])
    for tag in sys.argv[4:]:
        t=get(f'https://www.flickr.com/photos/tags/{urllib.parse.quote(tag)}/'); seen=[]
        if not t: continue
        for m in re.finditer(r'live\.staticflickr\.com\\?/(?:\d+\\?/)?(\d+)\\?/(\d+)_([0-9a-f]+)(?:_[a-z])?\.jpg',t):
            b=f'{m[1]}/{m[2]}_{m[3]}'
            if b not in seen: seen.append(b)
        have=open(d+'/seen.txt').read() if os.path.exists(d+'/seen.txt') else ''; new=[b for b in seen if b not in have]; print(tag,len(seen),'photos on the page,',len(new),'new'); got+=[(f'{tag} {b}','https://live.staticflickr.com/'+b+'_b.jpg') for b in new[:n]]; open(d+'/seen.txt','a').write('\n'.join(new[:n])+'\n')
else: raise SystemExit(open(__file__).read().split('import')[0])
for title,u in got:
    if not u: print('no picture on',title); continue
    while os.path.exists(f'{d}/{k}.jpg'): k+=1 # somebody else may be filling the same folder
    fn=f'{d}/{k}.jpg'; c=get(u,fn)
    if c!='200' and u.endswith('_b.jpg'): c=get(u.replace('_b.jpg','.jpg'),fn)
    if c=='200' and os.path.getsize(fn)>5000: print(fn,title)
    else: print('no',c,title); os.path.exists(fn) and os.remove(fn)
