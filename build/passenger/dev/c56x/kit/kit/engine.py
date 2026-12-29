# engine.py: engines: covers, lips, ducts, nozzles, cones, mixers, pylons, and an intake whose duct bends (the third engine of a Falcon).
import math, numpy as np
from core import *
from loft import Loft
from skin import looks, RAMPS, ramp

def pod(rows, power=2., round0=True): # the outside of an engine's cover from a dossier's table: (x, half width, half height, y of the middle, z of the middle)
    R = A(rows); return Loft(R[:, [0]].tolist() and list(zip(R[:, 0], R[:, 4] + R[:, 2])), list(zip(R[:, 0], R[:, 4] - R[:, 2])), list(zip(R[:, 0], R[:, 1])), widest=list(zip(R[:, 0], R[:, 4])), y=list(zip(R[:, 0], R[:, 3])), up=power, low=power, round0=round0)
def hoop(c, hw, hh, tan, T): # an oval ring round a point of a line, across its direction
    d = unit(tan); v = unit(Z - d * (Z @ d)) if abs(d[2]) < .95 else unit(-X * np.sign(d[2])); w = unit(Y - d * (Y @ d) - v * (Y @ v)); return A(c) + np.outer(np.cos(T) * hw, w) + np.outer(np.sin(T) * hh, v)
def pipe(o, path, n=24, mat='duct', sd=1, hollow=True, breaks=(), mats=None, first=None):
    """A pipe along a line that may bend: path = [(x, y, z, half width, half height), ...]. hollow: seen from inside; first: a ring of points that it has to begin with"""
    R = A(path); C = R[:, :3]; T = np.radians(np.linspace(-180, 180, n + 1)); G = [hoop(c, r[3], r[4], C[min(i + 1, len(C) - 1)] - C[max(0, i - 1)], T) for i, (c, r) in enumerate(zip(C, R))]; G[0] = G[0] if first is None else first; lk, pl, uv = looks(mat); grid(o, side(np.array(G), sd), side(C, sd), lk, pl, uv, close=True, hollow=hollow, exact=mat in RAMPS, breaks=breaks, mats=mats); return np.array(G)

class Engine:
    """Engine(parts, L, name, sd): L is the outside of the cover (see pod). Then .cover(...), .lip(...), .duct(...), .nozzle(...), .cone(...); .facts() is its row for engines.json"""
    def __init__(s, parts, L, name='E', sd=1, n=28, lean=0., lean_to=.8, inside=None): s.parts, s.L, s.name, s.sd, s.n, s.tan, s.lt, s.inside = parts, L, name, sd, n, math.tan(math.radians(lean)), lean_to, inside; s.T = np.radians(np.linspace(-180, 180, n + 1)); s.f = {}
    def _lean(s, P): P = A(P).copy(); k = np.clip(1 - (P[..., 0] - s.L.x0) / s.lt, 0, 1); zc = float(s.L.centre(s.L.x0)); P[..., 0] += s.tan * (P[..., 2] - zc) * k; return P # the mouth leans: its upper edge stands farther back (or, below 0, farther forward)
    def _hide(s, G): # cells deep inside another body (the lower half of the middle engine's intake)
        if s.inside is None: return None
        B = s.inside; r = np.hypot(G[..., 1], G[..., 2] - B.centre(G[..., 0])); d = B.r(G[..., 0], np.arctan2(G[..., 2] - B.centre(G[..., 0]), G[..., 1])) - r > .03; return lambda i, j: d[i, j] and d[i, j + 1] and d[i + 1, j] and d[i + 1, j + 1]
    def cover(s, x0, x1=None, place='eng', tol=.0035, must=(), bands=(), name='nacelle', n=None):
        """The painted cover from x0 (the lip's rear edge) to x1. n: its sides, where they are half as many as those of the lip; its first row then has the lip's corners, so that the bright edge is round and closed. place + L or R + o (outer half) or i (inner half) are its places in the picture; it is parted at the crown and the keel. bands: [(from, to, look)] rings of another look, such as a hot rear end"""
        L = s.L; x1 = L.x1 if x1 is None else x1; xs = L.stations(tol, .7, [*must, *[b for q in bands for b in q[:2]]], x0, x1); o = s.parts(name + s.name, 40); s.xs = xs
        n = n or s.n
        for h, (a, b) in (('o', (-90, 90)), ('i', (90, 270))):
            T = np.radians(np.linspace(a, b, n // 2 + 1)); P = s._lean(L.P(A(xs)[:, None], T[None])); N = L.N(np.clip(A(xs), L.x0 + 1e-3, L.x1 - 1e-3)[:, None], T[None]); R = float(np.max(L.half(A(xs)))); pl = f'{place}{"LR"[s.sd < 0]}{h}'; f = s.sd * (1 if h == 'o' else -1)
            uv = lambda p, n, i, j, T=T, f=f, h=h: (p[0] * f, (T[j] if h == 'o' else math.pi - T[j]) * R)
            def mats(i, j):
                for u, v, lk in bands:
                    if u - 1e-6 <= xs[i] and xs[i + 1] <= v + 1e-6: return None, *looks(lk)
            if n == s.n: grid(o, side(P, s.sd), side(L.mid(A(xs)), s.sd), 'white', pl, uv, N=side(N, s.sd), mats=mats, skip=s._hide(P)); continue
            grid(o, side(P[1:], s.sd), side(L.mid(A(xs[1:])), s.sd), 'white', pl, lambda p, n_, i, j: uv(p, n_, i, j), N=side(N[1:], s.sd)); F = np.radians(np.linspace(a, b, n + 1)); f0 = s._lean(L.P(np.full(n + 1, xs[0]), F)); n0 = L.N(np.full(n + 1, xs[0]), F); v0 = [(q[0] * f, (t if h == 'o' else math.pi - t) * R) for q, t in zip(f0, F)]; v1 = [uv(q, 0, 1, j) for j, q in enumerate(P[1])]
            for j in range(n // 2): i = 2 * j; [o.tri(side(A([q[0] for q in t]), s.sd), side(A([q[1] for q in t]), s.sd), 'white', pl, [q[2] for q in t], side(n0[i + 1], s.sd)) for c0, c1, c2, e0, e1 in [[*[(f0[q], n0[q], v0[q]) for q in (i, i + 1, i + 2)], *[(P[1][q], N[1][q], v1[q]) for q in (j, j + 1)]]] for t in ((c0, c1, e0), (c1, e1, e0), (c1, c2, e1))]
        return s
    def lip(s, back, deep=.10, throat=None, look='metal', name='lip', rows=5, turns=(28, 55, 78, 90), more=0.):
        """The bright lip: outside from its rear edge `back` to the front, round the edge and `deep` metres into the duct, where it is `throat` = (half width, half height) or one radius. turns: its rows round the edge, in degrees; more: metres that it runs on straight into the duct, so that the duct can begin hidden behind it"""
        L = s.L; x0 = L.x0; th = throat if isinstance(throat, (tuple, list)) else (throat,) * 2; xs = x0 + (back - x0) * np.linspace(1, 0, rows + 1) ** 1.9; xs[-1] = x0; G = [L.P(np.full(s.n + 1, x), s.T) for x in xs]; h, v, zc, yc = float(L.half(x0)), float(L.top(x0) - L.widest(x0)), float(L.widest(x0)), float(L.y(x0))
        for a in turns: q = math.sin(math.radians(a)); x = x0 + deep * (1 - math.cos(math.radians(a))) + (more if a == 90 else 0); y, z = float(L.y(x)), float(L.centre(x)); G.append(np.stack([np.full(s.n + 1, x), y + np.cos(s.T) * (h - (h - th[0]) * q), z + np.sin(s.T) * (v - (v - th[1]) * q)], 1))
        G = s._lean(G); s.mouth = G[-1]; m = (x0 + max(deep, back - x0) * .4); lk, pl, uv = looks(look); T_ = s.T; c = np.array([[(g[j][0] * 0 + x0 + min(deep, back - x0) * .55, yc + math.cos(T_[j]) * (h + th[0]) / 2, zc + math.sin(T_[j]) * (v + th[1]) / 2) for j in range(s.n + 1)] for g in G]) # inside the lip itself
        o, g, skip = s.parts(name + s.name, 50), side(G, s.sd), s._hide(G); D = directions(g, side(c, s.sd), True)[0][2]; D[rows] = -X; rise = np.abs(np.sin(s.T))
        for i in range(len(g) - 1):
            for j in range(s.n): # each cell is parted along the lines of the reflection, and the foremost row looks straight ahead, so that the dark horizon runs along its corners. Otherwise it gets teeth
                if skip and skip(i, j): continue
                k = ((i, j), (i, j + 1), (i + 1, j + 1), (i + 1, j))
                for t in ((0, 1, 2), (0, 2, 3)) if (rise[j + 1] > rise[j]) == (i < rows) else ((0, 1, 3), (1, 2, 3)): o.tri(A([g[k[q]] for q in t]), A([D[k[q]] for q in t]), lk, pl, [uv(g[k[q]], D[k[q]], *k[q]) for q in t] if uv else None, sum(D[q] for q in k))
        s.throat = (x0 + deep, float(L.y(x0 + deep)), float(L.centre(x0 + deep)), *th); return s
    def duct(s, rows, fan=None, name='duct', mat='duct', blades=0, cone=None, look='titanium', rpm=9000, cut=(.12, .16), way=1, n=None, own=False, bolts=0):
        """The duct in one piece from the lip to behind the fan. rows: (x, radius) on the cover's own middle line, or (x, y, z, half width, half height) for one that bends. fan: (x, radius, hub's radius): the game puts a turning fan there and takes away everything between cut[0] before it and cut[1] behind it; the dark end of the duct lies behind that"""
        n = n or s.n; T = np.radians(np.linspace(-180, 180, n + 1)) # own: it begins with a ring of its own, a little wider than the lip and hidden behind it, so that no simpler shape can open a slit between the two
        L = s.L; R = [(x, float(L.y(x)), float(L.centre(x)), r, r) for x, r in rows] if len(rows[0]) == 2 else [tuple(r) for r in rows]; R = R if own else [s.throat, *[r for r in R if r[0] > s.throat[0] + .005]]; o = s.parts(name + s.name, 50); pipe(o, R, n, mat, s.sd, first=s._lean(hoop(R[0][:3], R[0][3], R[0][4], X, T)) if own else s.mouth)
        e, d = A(R[-1]), A(R[-1][:3]) - R[-2][:3]; q = hoop(e[:3], e[3], e[4], d, T[::2]); w = s.parts('disc' + s.name, 50); o2 = side(q, s.sd); c = side(e[:3], s.sd)
        for i in range(n // 2): w.tri([c, o2[i], o2[i + 1]], None, 'dark', out=side(-unit(d), s.sd))
        if fan:
            x, r, hub = fan; y, z = [float(np.interp(x, [k[0] for k in R], [k[i] for k in R])) for i in (1, 2)]; a = np.array([x, y * s.sd, z]); f = s.parts('fan' + s.name, 40); disc(f, a, r * .99, -X, 'dull', 24); g = s.parts('spinner' + s.name, 40); C = cone or [(0, .003), (.02, hub * .28), (.09, hub * .68), (.17, hub * .93), (.22, hub)]; k = C[-1][0]; lathe(g, [(p - k, q) for p, q in C], a, X, 14, 'satin', exact=True) if bolts else (lambda lk, pl, uv: lathe(g, [(p - k, q) for p, q in C], a, X, 14, lk, exact=True, place=pl, uv=uv))(*looks('dull'))
            for i in range(bolts): t = 2 * math.pi * (i + .5) / bolts; q = C[-1][1] * .80; e_, h_ = A([0, math.cos(t), math.sin(t)]), A([0, -math.sin(t), math.cos(t)]); b_ = a + e_ * q + X * (float(np.interp(q, [v for _, v in C], [v for v, _ in C])) - k - .004); g.fan([b_ + e_ * .008 * u + h_ * .008 * v + X * .004 * u for u, v in ((-1, 0), (0, 1), (1, 0), (0, -1))], 'chrome', -X) # small bolts in a ring near its edge; the game draws a cone of its own there without them
            s.f['fan'] = dict(x=x, y=y, z=z, r=r, hub=hub, tip=x - k, cut=(x - cut[0], x + cut[1]), blades=blades or 22, rpm=rpm, look=look, way=way)
            if R[-1][0] < x + cut[1] + .02: print('engine', s.name, ': the duct ends inside the cut for the fan: let it go on to', round(x + cut[1] + .05, 2))
        return s
    def nozzle(s, deep=.45, wall=.012, r1=None, mat='dull', name='nozzle', end=True): # the rear edge of the cover, its inside and a dark end
        L = s.L; x = L.x1; h, v = float(L.half(x)), float(L.top(x) - L.widest(x)); a = (x, float(L.y(x)), float(L.widest(x))); k = r1 or .94; q = lambda d, f: (x - d, float(L.y(x - d)), float(L.centre(x - d)), (h - wall) * f, (v - wall) * f); o = s.parts(name + s.name, 50); R = [q(0, 1), q(deep * .4, .985), q(deep, k)]; P = pipe(o, R, s.n, mat, s.sd); T = s.T; A0, A1 = side(L.P(np.full(s.n + 1, x), T), s.sd), side(P[0], s.sd); lk, pl, uv = looks('dull')
        for i in range(s.n): o.quad([A0[i], A0[i + 1], A1[i + 1], A1[i]], None, 'steel', out=X)
        if end: c = side(R[-1][:3], s.sd); [s.parts('disc' + s.name).tri([c, side(P[-1][i], s.sd), side(P[-1][i + 1], s.sd)], None, 'dark', out=X) for i in range(s.n)]
        s.exit = (x, a[1], a[2], h, v); return s
    def core(s, x0, x1, r0, r1, wall=.01, deep=.3, look='dull', name='core', middle=None): # the pipe of the hot gas inside the nozzle: outside, edge, inside and a dark end
        o = s.parts(name + s.name, 50); f = middle or (lambda x: (float(s.L.y(min(x, s.L.x1))), float(s.L.centre(min(x, s.L.x1))))); p = lambda x, r: (x, *f(x), r, r); pipe(o, [p(x0, r0), p((x0 + x1) / 2, (r0 + r1) / 2 + .004), p(x1, r1)], s.n, look, s.sd, False); I = pipe(o, [p(x1, r1 - wall), p(x1 - deep, (r1 - wall) * .96)], s.n, look, s.sd); O = hoop(p(x1, r1)[:3], r1, r1, X, s.T)
        for i in range(s.n): o.quad(side([O[i], O[i + 1], I[0][i + 1], I[0][i]], s.sd), None, 'steel', out=X)
        c = side(p(x1 - deep, 0)[:3], s.sd); [s.parts('disc' + s.name).tri([c, side(I[1][i], s.sd), side(I[1][i + 1], s.sd)], None, 'dark', out=X) for i in range(s.n)]; return s
    def cone(s, x0, x1, r, name='cone', look='dull'): f = lambda x: (float(s.L.y(min(x, s.L.x1))), float(s.L.centre(min(x, s.L.x1)))); o = s.parts(name + s.name, 50); k = np.array([0, .3, .6, .85, 1.]); w = r * np.cos(k * math.pi / 2) ** .8; w[-1] = .004; pipe(o, [(x0 + (x1 - x0) * q, *f(x0 + (x1 - x0) * q), a, a) for q, a in zip(k, w)], 16, look, s.sd, False); return s
    def mixer(s, x0, x1, r0, r1, lobes=12, deep=.32, look='dull', name='mixer'):
        """A star that mixes the hot and the cold gas (Legacy, Phenom, Citation): from a circle at x0 to `lobes` folds at x1, `deep` as a share of the radius"""
        o = s.parts(name + s.name, 50); n = lobes * 4; T = np.linspace(0, 2 * math.pi, n + 1); G = [[(x, float(s.L.y(min(x, s.L.x1))) + math.cos(t) * r, float(s.L.centre(min(x, s.L.x1))) + math.sin(t) * r) for t in T for r in [(r0 + (r1 - r0) * k) * (1 + deep * k * math.cos(lobes * t))]] for k in (0, .5, 1) for x in [x0 + (x1 - x0) * k]]; lk, pl, uv = looks(look); c = s.L.mid(A([g[0][0] for g in G])); c = side(np.stack([[g[0][0], float(s.L.y(min(g[0][0], s.L.x1))), float(s.L.centre(min(g[0][0], s.L.x1)))] for g in G]), s.sd); grid(o, side(G, s.sd), c, lk, pl, uv, close=True); grid(o, side(G, s.sd), c, 'dark', close=True, hollow=True, exact=False); return s
def pylon(parts, S, body, pod_, name='pylons', sd=1, place='pylon', cols=(0, .012, .05, .14, .3, .5, .7, .86, 1.), edge=None, **k): # S: a Surface from inside the body to inside the engine: both ends follow the two skins
    return S.build(parts, name, (place + 'LR'[sd < 0] + 't', place + 'LR'[sd < 0] + 'b'), sd, cols, edge, body=body, end=pod_, tip=None, **k)
def facts(engines, mid, reverse=None, left=None):
    """The row for engines.json from the engines of the right side (or the middle one), inner first. mid: x of the middle of the aircraft (half its length). reverse: {'kind':'sleeve','from':x,'to':x,'by':m} or {'kind':'doors','from':x,'to':x,'angles':[[a,b],..],'turn':deg} with x behind the nose"""
    F = [e.f['fan'] for e in engines]; f = F[0]; r3 = lambda v: round(float(v), 3); d = dict(fan=dict(at=[[r3(q['y'] * (1 if len(F) else 1)), r3(q['z'])] + ([r3(q['x'] - f['x'])] if abs(q['x'] - f['x']) > .02 else []) for q in F], r=r3(f['r']), hub=r3(f['hub']), tip=r3(f['tip'] - mid), face=r3(f['x'] - mid), cut=[r3(c - mid) for c in f['cut']], blades=f['blades'], rpm=f['rpm'], look=f['look'], **({'way': f['way']} if f['way'] != 1 else {})))
    if reverse: q = dict(reverse); q['from'] = r3(q['from'] - mid); q.update({'to': r3(q['to'] - mid)} if 'to' in q else {}); d['reverse'] = q
    return d
