# togame.py: what the into.py of our own jets do in the same way: the shape with its notice and its stamp, the white picture, and the entries in meta.json, lights.json, engines.json, wings.json and windows.json of a game folder. It can be run again: what is there already is replaced.
import base64, json, os, shutil, struct
FREE = 'This file and the pictures beside it are free software: you may pass them on and change them under the GNU General Public License, version 2, https://www.gnu.org/licenses/old-licenses/gpl-2.0.html. They come WITHOUT ANY WARRANTY, without even the implied warranty of merchantability or fitness for a particular purpose.'
STAMP = 'The makers of the game Mind the Wings, GPL-2.0. Drawn new, see the notice.'
one = lambda o: json.dumps(o, ensure_ascii=False, separators=(',', ':'))
def stamp(glb): # the line about the authors inside the shape
    b = base64.b64decode(glb); n = struct.unpack('<I', b[12:16])[0]; j = json.loads(b[20:20 + n]); j['asset']['copyright'] = STAMP; t = one(j).encode(); t += b' ' * (-len(t) % 4); rest = b[20 + n:]
    return base64.b64encode(b[:8] + struct.pack('<I', 20 + len(t) + len(rest)) + struct.pack('<I', len(t)) + b[16:20] + t + rest).decode()
def write(file, change): # a list in one piece
    s = open(file).read(); J = json.loads(s); change(J); open(file, 'w').write(one(J) + s[len(s.rstrip()):])
def row(file, T, v, gap=''): # a list written by hand, one line for each type
    s = open(file).read(); end = s[len(s.rstrip()):]; s = s.rstrip(); new = f'"{T}":{gap}{one(v)}'
    if T in json.loads(s) and not any(l.startswith(f'"{T}":') for l in s.split('\n')): return write(file, lambda J: J.update({T: v})) # in one piece, as in the public files
    if T in json.loads(s): s = '\n'.join(new + (',' if l.rstrip().endswith(',') else '') if l.startswith(f'"{T}":') else l for l in s.split('\n'))
    else: s = s[:-1].rstrip() + ',\n' + new + '\n}'
    assert json.loads(s)[T] == json.loads(one(v)), file + ' has no line of its own for ' + T; open(file, 'w').write(s + end)
def put(page, game, T, notice, rows, meta=lambda m: m): # rows: the file that lamps.py wrote; meta: what this type changes in its entry in meta.json
    A = game + '/assets/aircraft/'; E = json.load(open(rows)); lamps = json.load(open(page + '/lights.json'))['types'][T]; assert lamps['lamps'], 'run lamps.py first'
    d = json.load(open(f'{page}/{T}/model.json')); d.pop('notice', None); d['glb'] = stamp(d['glb']); os.makedirs(A + T, exist_ok=True)
    open(f'{A}{T}/model.json', 'w').write(one({'notice': notice, **d})); shutil.copy(f'{page}/{T}/Default.webp', f'{A}{T}/Default.webp')
    m = meta(json.load(open(page + '/meta.json'))[T]); write(A + 'meta.json', lambda J: J.update({T: {**m, 'paint': J.get(T, {}).get('paint', ['Default'])}})); write(A + 'lights.json', lambda J: J['types'].update({T: lamps})); write(A + 'windows.json', lambda J: J.update({T: E['windows']}))
    row(A + 'engines.json', T, E['engines'], ' '); row(A + 'wings.json', T, E['wings']); print('in the game:', T, {k: v for k, v in m.items() if k in ('len', 'span', 'height', 'kb', 'tri')})
