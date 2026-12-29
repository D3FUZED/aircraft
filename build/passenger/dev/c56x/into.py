# into.py <page folder> <game folder> [c56x|c56p ...]: puts the Citation XLS (c56x) and the XLS+ (c56p) into a game folder: the shape with its notice, the white picture, and their entries in meta.json, lights.json, engines.json, wings.json and windows.json. Run it after every all.sh; it can be run again.
import sys, os; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE + '/../own-jets'); from togame import FREE, put
page, game, *which = sys.argv[1:]; SHELLS = ('T1', 'T2', 'T3', 'T4')
NOTICE = f'Cessna Citation %s, for the game Mind the Wings. Drawn new by the makers of the game on 28 and 29 December 2026: body, wings, tail, engines, landing gear, doors and stairs were built by scripts from measures of the real aircraft, taken from the papers of its maker and from photos that were only looked at. No part of any other model or photo is in it. {FREE} Names of airlines and makers belong to their owners, who have nothing to do with this game.'
OPEN = ((0, 10 / 32), (11 / 32, 21 / 32), (22 / 32, 1)) # the three parts of the number that moves all reversers of a type, as in src/client/view/engines/cut.ts of the game: all engines, all but the inner right one, all but the inner left one
def reversers(moves): # the doors T1 and T2 of the right engine, T3 and T4 of the left one move with the reverse thrust and not as doors of the cabin
    for q in moves:
        if q['name'] not in SHELLS or q.get('door') == 'reverse': continue
        out = 1 if q['name'] in ('T1', 'T2') else 2; q.pop('secs', None); q.update(door='reverse', ch='X', lin=1); [s.update(v=[p for k, (a, b) in enumerate(OPEN) for p in ([round(a, 5), 0], [round(b, 5), 0 if k == out else s['v'][-1][1]])]) for s in q['steps']]
    return moves
def meta(m, T):
    m['moves'] = reversers(m['moves']); m['doors'] = [q for q in m['doors'] if (q.get('name') if isinstance(q, dict) else q) not in SHELLS]
    return {k: v for q, w in m.items() for k, v in ({q: w, 'beyond': .2} if q == 'nose' and T == 'c56p' else {q: w}).items()} # the nose of the XLS+ is so many metres longer, on the same wheels
for T in which or ('c56x', 'c56p'):
    if os.path.exists(f'{page}/{T}/model.json'): put(page, game, T, NOTICE % ('XLS' if T == 'c56x' else 'XLS+'), f'{HERE}/../{T}/game.json', lambda m: meta(m, T))
    else: print('not made yet:', T)
