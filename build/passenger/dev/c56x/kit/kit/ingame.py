# ingame.py: from the kit's metres to the game's: lamps, and the rows for engines.json, wings.json and windows.json. The game's axes: x to the right, y up, z to the back, 0 in the middle of the model's length, wheels on 0.
import json, math, numpy as np
from core import *
r3 = lambda v: round(float(v), 3) + 0.

class Page:
    def __init__(s, M, skip='gear|wheel'):
        import re; P = np.concatenate([p.points() for p in M.part.values() if p.T]); s.lo, s.hi = P.min(0), P.max(0); s.mid, s.ground = (s.lo[0] + s.hi[0]) / 2 + M.info.get('shift', 0), s.lo[2]; s.T = s.to(np.array([t[0] for n, p in M.part.items() if not re.match(skip, n) for t in p.T])); s.L = []
        s.len, s.span, s.height = s.hi[0] - s.lo[0], np.ptp(P[:, 1]), s.hi[2] - s.lo[2]
    def to(s, P): P = A(P); return np.stack([-P[..., 1], P[..., 2] - s.ground, P[..., 0] - s.mid], -1)
    def outside(s, p, d, far=.6): # the first skin that a ray from outside meets, 2.5 cm in front of it
        o = p + d * far + unit(np.cross(d, [.3, .5, .81])) * 1.3e-3; a, b, c = s.T[:, 0], s.T[:, 1], s.T[:, 2]; e, f = b - a, c - a; r = -d; q = np.cross(r, f); t = (e * q).sum(1); ok = np.abs(t) > 1e-12; t1 = np.where(ok, t, 1); k = o - a; u = np.where(ok, (k * q).sum(1) / t1, -1); w = np.cross(k, e); v = np.where(ok, (w * r).sum(1) / t1, -1); l = np.where(ok, (f * w).sum(1) / t1, -1); h = (u >= 0) & (v >= 0) & (u + v <= 1) & (l > 0) & (l < far + .4)
        return (o - d * (l[h].min() - .025), True) if h.any() else (p, False)
    def lamp(s, kind, p, d, wide, colour, pair=False, skin=True, **more):
        """kind: nav, strobe, beacon, landing, taxi, turnoff, wing, logo. p: its place in metres of the kit (give the left one of a pair), d: where it shines (x to the back, y to the left, z up). wide: degrees. pair: the same on the other side; colour: one, or (right, left): nav lamps are ('green', 'red'). skin=False: it hangs free (on a leg: gear=1). aft=1: a strobe at the tail"""
        d = unit(A([-d[1], d[2], d[0]])); q, hit = s.outside(s.to(p), d) if skin else (s.to(p), True); print('%-8s %s %s' % (kind, np.round(q, 2), '' if hit else 'FOUND NO SKIN'))
        for sd in ((-1, 1) if pair else (0,)): # the left one is given
            m = A([1, 1, 1]) if sd == 0 or sd < 0 else A([-1, 1, 1]); c = colour if isinstance(colour, str) else colour[0 if (q * m)[0] > 0 else 1]; s.L.append(dict(k=kind, p=[r3(v) for v in q * m], d=[r3(v) for v in d * m], a=wide, c=c, src='placed', **more))
    def lamps(s, file, T, fin_foot, flash='ejet', skip=None): # into lights.json. fin_foot: height where the fin begins (the logo lamps light it above that)
        g = [l for l in s.L if l['k'] == 'logo']; q = max(g, key=lambda l: l['p'][0])['p'] if g else [0, 0, 0]; down = bool(g) and g[0]['d'][1] < 0; J = json.load(open(file)); J['types'][T] = dict(flash=flash, fin=[round(q[0], 2), round(-q[1] if down else q[1], 2), round(q[2], 2), round(fin_foot, 2) if g else 1e4], lamps=s.L, skip=skip or {'takeoff': ['taxi'], 'landing': ['taxi']}); json.dump(J, open(file, 'w'), separators=(',', ':'), ensure_ascii=False)
    def flaps(s, S, y0, y1, top, under, turn, back=None, arm=None): # a flap from y0 to y1 of the wing S; top, under: shares of the chord where its front edge is on both sides; keep y0 and y1 7 cm away from the cover of a flap track
        x = lambda k, y, t: r3(S.P(S.at(k, y), k, t)[0] - s.mid); return dict(x=[r3(y0), r3(y1)], top=[x(top, y0, 1), x(top, y1, 1)], under=[x(under, y0, -1), x(under, y1, -1)], turn=turn, **({'back': back} if back else {}), **({'arm': arm} if arm else {}))
    def spoilers(s, S, y0, y1, front, n, turn=50): return dict(x=[r3(y0), r3(y1)], front=[r3(S.P(S.at(front, y), front, 1)[0] - s.mid) for y in (y0, y1)], n=n, turn=turn)
    def windows(s, left, right, z, half_height, half_width): # the row for windows.json: x of the windows on each side, height of their middle
        return dict(y=r3(z - s.ground), k=0, h=r3(half_height), w=r3(half_width), z=[[r3(x - s.mid) for x in right], [r3(x - s.mid) for x in left]])
    def spot(s, p): q = s.to(p); return dict(ahead=r3(-q[2]), left=r3(-q[0]), up=r3(q[1])) # for facts.json
def row(file, T, value): # one type's line in engines.json, wings.json or windows.json, which are written by hand, one line for each type
    s = open(file).read().rstrip(); J = json.loads(s); new = '"%s":%s' % (T, json.dumps(value, ensure_ascii=False, separators=(',', ':')))
    if T in J: s = '\n'.join(new + (',' if l.rstrip().endswith(',') else '') if l.startswith('"%s":' % T) else l for l in s.split('\n'))
    else: s = s[:-1].rstrip() + ',\n' + new + '\n}'
    json.loads(s); open(file, 'w').write(s + '\n')
