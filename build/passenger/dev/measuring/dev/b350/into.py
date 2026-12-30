# into.py <page folder> <game folder>: puts the King Air 350 into a game folder: the shape with its notice, the white picture, and its entries in meta.json, lights.json, engines.json, wings.json and windows.json. Run it after every all.sh; it can be run again.
import json, sys, os, shutil
page, game = sys.argv[1:3]; A = game + '/assets/aircraft/'; T = 'b350'; HERE = os.path.dirname(os.path.abspath(__file__)) + '/'; E = json.load(open(HERE + 'game.json'))
NOTICE = "Beechcraft King Air 350, for the game Mind the Wings. A changed version of a free model by the FlightGear community. Made from: sourceforge.net/p/flightgear/fgaddon, trunk/Aircraft/Beechcraft-King-Air, as it was on 29 December 2026, GPL-2.0: Models/kingair.ac. By Emmanuel Baranger. Changed on 29 December 2026 by the makers of the game: only the outlines of the body come from that model, corrected after the maker's drawings and photos that were only looked at; the skin, the wings with their upright tips, engines, propellers, tail, doors, steps, cabin and gear were built new after the real aircraft, all pictures were painted new, and the whole was turned into glTF in three levels of detail. This file and the pictures beside it are free software: you may pass them on and change them under the GNU General Public License, version 2, https://www.gnu.org/licenses/old-licenses/gpl-2.0.html. They come WITHOUT ANY WARRANTY, without even the implied warranty of merchantability or fitness for a particular purpose. Names of makers and airlines belong to their owners, who have nothing to do with this game."
one = lambda o: json.dumps(o, ensure_ascii=False, separators=(',', ':'))
def write(name, J): s = open(A + name).read(); open(A + name, 'w').write(one(J) + s[len(s.rstrip()):])
os.makedirs(A + T, exist_ok=True); d = json.load(open(f'{page}/{T}/model.json')); d.pop('notice', None); open(f'{A}{T}/model.json', 'w').write(one({'notice': NOTICE, **d})); shutil.copy(f'{page}/{T}/Default.webp', f'{A}{T}/Default.webp')
M = json.load(open(A + 'meta.json')); P = json.load(open(page + '/meta.json'))[T]; M[T] = {**P, 'paint': M.get(T, {}).get('paint', ['Default'])}; write('meta.json', M)
L = json.load(open(A + 'lights.json')); L['types'][T] = json.load(open(page + '/lights.json'))['types'][T]; assert L['types'][T]['lamps'], 'run lamps.py first'; write('lights.json', L)
if 'windows' in E: W = json.load(open(A + 'windows.json')); W[T] = E['windows']; write('windows.json', W) # which windows are lit at night
for f in ('engines', 'wings'): # these two are written by hand, one line for each type
    s = open(A + f + '.json').read(); end = s[len(s.rstrip()):]; s = s.rstrip(); J = json.loads(s); new = '"%s":%s' % (T, one(E[f]))
    if T in J: s = '\n'.join(new + (',' if l.rstrip().endswith(',') else '') if l.startswith('"%s":' % T) else l for l in s.split('\n'))
    else: s = s[:-1].rstrip() + ',\n' + new + '\n}'
    assert json.loads(s)[T] == E[f]; open(A + f + '.json', 'w').write(s + end)
print('in the game:', {k: v for k, v in M[T].items() if k in ('len', 'span', 'height', 'kb', 'tri')})
