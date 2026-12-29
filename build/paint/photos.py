# photos.py <folder> list <category...>            the photos in a category of Wikimedia Commons. A registration has its own: "RA-76502 (aircraft)"
# photos.py <folder> page <address> [address...]   the photo on a file page of Wikimedia Commons (https://commons.wikimedia.org/wiki/File:...)
# Only to look at while painting, never copied into the game. One page every 7 seconds for all painters together. When Commons refuses, it stops at once: try again an hour later, with fewer pages.
# Not Flickr: its robots.txt closes it to every program that it doesn't name, and its picture server turns machines in the cloud away.
import sys,os,re,time,fcntl,html,urllib.parse,subprocess
UA='paint-kit/1.0'; H=os.path.dirname(os.path.abspath(__file__))+'/work'; SITE='https://commons.wikimedia.org/wiki/'
def get(u,out=None):
    os.makedirs(H+'/cache',exist_ok=True)
    with open(H+'/cache/wait','a') as f:
        fcntl.flock(f,fcntl.LOCK_EX); time.sleep(7); r=subprocess.run(['curl','-sSL','--max-time','40','-A',UA,*(['-o',out,'-w','%{http_code}'] if out else ['-w','\n%{http_code}']),u],capture_output=True)
    b,_,c=(b'',b'',r.stdout) if out else r.stdout.rpartition(b'\n')
    if c in (b'403',b'429'):
        if out and os.path.exists(out): os.remove(out)
        raise SystemExit(f'Commons refuses ({c.decode()}). Stopped, nothing more is asked: {u[:120]}')
    if out: return c.decode()
    if c!=b'200': print('answer',c.decode(),u[:120]); return ''
    return b.decode('utf8','replace')
if len(sys.argv)<4 or sys.argv[2] not in ('list','page'): raise SystemExit(open(__file__).read().split('import')[0])
d,how=sys.argv[1:3]
if how=='list':
    for c in sys.argv[3:]:
        t=get(SITE+'Category:'+urllib.parse.quote(c.replace(' ','_')))
        for f in dict.fromkeys(re.findall(r'href="/wiki/(File:[^"]+)"',t)): print(SITE+html.unescape(f))
    raise SystemExit
os.makedirs(d,exist_ok=True); k=max([int(f.split('.')[0])+1 for f in os.listdir(d) if f[0].isdigit()] or [0])
for u in sys.argv[3:]:
    if not u.startswith(SITE+'File:'): print('only file pages of Commons:',u); continue
    t=get(u); m=re.search(r'<meta property="og:image" content="([^"]+)"',t); n=re.search(r'<title>([^<]+)</title>',t); title=html.unescape(n[1]) if n else u
    if not m: print('no picture on',title); continue
    while os.path.exists(f'{d}/{k}.jpg'): k+=1 # somebody else may be filling the same folder
    fn=f'{d}/{k}.jpg'; c=get(html.unescape(m[1]),fn)
    if c=='200' and os.path.getsize(fn)>5000: print(fn,title)
    else: print('no',c,title); os.path.exists(fn) and os.remove(fn)
