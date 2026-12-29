# skin.py: the skin of the body as one clean net with real edges: doors, windows, wells, joints and changes of colour are lines in it, and what they enclose becomes a part of its own, glass, rubber or a hole.
import math, numpy as np
from core import *
HP = math.pi / 2

class Cut:
    """Something in the skin. L: its outline as (x, direction) from Loft.zy, yu or yo. part: the object that gets the piece (None: a hole; 'skin': it stays skin and only has the edge). look: 'white' (painted), 'glass', 'metal', 'rubber' or a plain colour. Outlines at the crown or the keel that reach over the middle are given as their left half, open at the middle"""
    def __init__(s, name, L, part='skin', look='white', sides=(1, -1)): s.name, s.L, s.part, s.look, s.sides = name, [(float(x), float(t)) for x, t in L], part, look, sides
class Flat: # the skin of one half laid flat, so that distances in it are nearly those on the aircraft: u along the body, v round it, 0 half way between keel and crown
    NT = 181
    def __init__(s, B):
        s.B = B; x = s.x = np.linspace(B.x0, B.x1, 600); s.u = np.r_[0, np.cumsum(np.hypot(np.diff(x), np.hypot(np.diff(B.half(x)), np.diff((B.top(x) - B.bottom(x)) / 2))))]; g = s.g = np.linspace(-HP, HP, s.NT); P = B.P(np.clip(x, B.x0 + 1e-4, B.x1 - 1e-4)[:, None], g[None]); d = np.linalg.norm(np.diff(P, axis=1), axis=2) + 1e-9
        s.w = np.maximum(.03, d.sum(1) / math.pi); a = np.concatenate([np.zeros((600, 1)), np.cumsum(d, 1)], 1); s.f = a / a[:, -1:]; q = np.linspace(0, 1, s.NT); s.t = np.array([np.interp(q, r, g) for r in s.f]) # w: metres round it for one radian on average; f: the share of the way from keel to crown; t: the other way round
    def _at(s, T, x, k): # between the rows and columns of a table; k: 0 to 1 over its columns
        i = np.clip((A(x) - s.x[0]) / (s.x[1] - s.x[0]), 0, 598.9999); j = np.clip(A(k) * (s.NT - 1), 0, s.NT - 1.0001); a, b = i.astype(int), j.astype(int); u, v = i - a, j - b; return (T[a, b] * (1 - v) + T[a, b + 1] * v) * (1 - u) + (T[a + 1, b] * (1 - v) + T[a + 1, b + 1] * v) * u
    def share(s, x, t): return s._at(s.f, x, (A(t) + HP) / math.pi)
    def turn(s, x, f): return s._at(s.t, x, f) # the direction at the share f of the way
    def to(s, L): L = A(L); x, t = L[..., 0], L[..., 1]; return np.stack([np.interp(x, s.x, s.u), (s.share(x, t) - .5) * math.pi * np.interp(x, s.x, s.w)], -1)
    def back(s, Q): Q = A(Q); x = np.interp(Q[..., 0], s.u, s.x); f = Q[..., 1] / np.interp(x, s.x, s.w) / math.pi + .5; return np.stack([x, np.where(f > 1 - 8e-4, HP, np.where(f < 8e-4, -HP, s.turn(x, f)))], -1) # close to the middle is on the middle
    def grow(s, L, d): # the same outline, d metres wider (for a seal, a frame); points on the middle line stay on it
        o = s.back(grow(s.to(L), d)); e = [i for i, (x, t) in enumerate(L) if abs(abs(t) - HP) < 1e-6]
        for i in e: o[i, 1] = L[i][1]
        return [tuple(p) for p in o]
    def dense(s, L, step, closed=True): return [tuple(p) for p in s.back(A(dense([tuple(p) for p in s.to(L)], step, closed)))]
class Skin:
    """Skin(B).cut(...).line(...).build(part). n: triangles from crown to keel on each side; tol: how far a chord may leave the round skin where the body is thickest; less where it is thin, because a nose or a tail cone shows its corners sooner"""
    def __init__(s, B, n=16, tol=.005, step=.9, x0=None, x1=None, fold=True): s.fold, s.B, s.F, s.n, s.step, s.cuts, s.lines, s.must = fold, B, Flat(B), n, step, [], [], []; s.least = lambda x: 6; s.crisp = None; s.x0, s.x1 = B.x0 if x0 is None else x0, B.x1 if x1 is None else x1; s.tol = lambda x: tol * max(.3, float(np.interp(x, s.F.x, s.F.w) / s.F.w.max()) ** .7)
    def cut(s, *a, seal=0, frame=0, frame_look='metal', step=.18, **k):
        """seal: a rubber ring so many metres wide round it, as a piece of its own; frame: a ring of metal (or another look) round that"""
        c = Cut(*a, **k); c.L = s.F.dense(c.L, step); s.cuts.append(c); L = c.L
        if seal: L = s.F.grow(L, seal); s.cuts.append(Cut(c.name + '_seal', L, 'skin', 'rubber', c.sides))
        if frame: s.cuts.append(Cut(c.name + '_frame', s.F.grow(L, frame), 'skin', frame_look, c.sides))
        return s
    def line(s, L, sides=(1, -1), step=.25): s.lines.append((s.F.dense(L, step, False), sides)); return s # an edge without anything in it: the border of a colour, the fold beside a fairing
    def root(s, S, name='root', hole=True, inset=.02, sides=(1, -1), n=13): # where a wing, a pylon or a ventral fin (a Surface) comes out of the skin: a real edge there, and no skin behind it. Call it for each of them, before build
        c = np.linspace(0, 1, n) ** 1.4 * .95; P = []
        for top in (1, -1):
            for k in (c if top > 0 else c[:0:-1]):
                q = S.meets(s.B, k, top, 0.)
                if q is None: print(name, ': the surface does not start inside the body'); return s
                p = S.P(q, k, top); z = float(s.B.centre(p[0])); P.append((p[0], math.atan2(p[2] - z, p[1])))
        return s.cut(name, s.F.grow(P, -inset) if inset else P, None if hole else 'skin', sides=sides, step=.15)
    def ring(s, x, look=None, x2=None): # an edge right round; with look and x2 the whole band between the two has that look
        s.must += [x] + ([x2] if x2 else []); s.lines.append(([(x, t) for t in np.linspace(-HP, HP, s.n + 1)], (1, -1)))
        if look: s.cuts.append(Cut('ring', [(x, t) for t in np.linspace(-HP, HP, s.n + 1)] + [(x2, t) for t in np.linspace(HP, -HP, s.n + 1)], 'skin', look))
        return s
    def _fold(s): # rows of corners along the edge of the fairing, so that the net follows the fold
        f = s.B.fairing; L = f.x1 - f.x0; xs = f.x0 + .02 + (L - .04) * (1 - np.cos(np.linspace(0, math.pi, max(16, int(L / .22))))) / 2; E = [(x, f.section(x, s.B)[0][-1]) for x in xs]; row = lambda L: len(L) > 2 and s.lines.append((s.F.dense(L, .45, False), (1, -1)))
        for k in (-1, 0, 1, 2.1):
            L = []
            for x, a in E:
                p = s.F.to((x, a)); q = s.F.back((p[0], p[1] + k * .55 * float(f.melt(x))))
                if q[1] > -HP + .05: L.append((x, float(q[1])))
            row(L)
        for i in range(len(f.corners)): # and along the places where its section turns, as far as they lie apart from that edge and from the keel
            row([(x, t) for x, a in E[2:-2] for t in [float(f.corner(x, s.B)[i])] if t > -HP + .12 and (a - t) * float(np.interp(x, s.F.x, s.F.w)) > .8 * float(f.melt(x))])
    def build(s, parts, name='fuselageskin', place='body', uv=None):
        """Makes the skin and all pieces in it. place + 'L' or 'R' are the places in the picture. Returns {cut name: {side: outline as points}}"""
        if s.B.fairing is not None and s.fold: s._fold()
        B, F = s.B, s.F; xs = B.stations(s.tol, s.step, s.must, s.x0, s.x1); low = {}; tip0, tip1 = B.half(s.x0 + 1e-6) < .02, B.half(s.x1 - 1e-6) < .02; out = {}
        if B.fairing is not None: # the upper half needs only the rings of the plain body
            f = B.fairing; B.fairing = None; x0_ = B.stations(s.tol, s.step, s.must, s.x0, s.x1); B.fairing = f; low = {x: float(f.section(x, B)[0][-1]) + .22 for x in xs if f.x0 < x < f.x1 and min(abs(x - q) for q in x0_) > .06}; xs = sorted({*x0_, *low})
        if tip0: xs = [xs[0] + min(.004, .3 * (xs[1] - xs[0]))] + xs[1:]
        if tip1: xs = xs[:-1] + [xs[-1] - min(.004, .3 * (xs[-1] - xs[-2]))]
        for sd in (1, -1):
            C = [c for c in s.cuts if sd in c.sides]; loops = [q for c in C for q in s.open(c.L)] + [L for L, k in s.lines if sd in k]; E = np.array([(*a, *b) for L in loops for q in [F.to(L)] for a, b in zip(q, q[1:])]).reshape(-1, 4)
            def near(p): a, b = E[:, :2], E[:, 2:]; d = b - a; t = np.clip(((p - a) * d).sum(1) / np.maximum(1e-12, (d * d).sum(1)), 0, 1); return np.linalg.norm(a + d * t[:, None] - p, axis=1).min() if len(E) else 9
            pts = []
            for i, x in enumerate(xs):
                w = float(np.interp(x, F.x, F.w)); g = float(F.w.max()); n = max(s.least(x), int(round(s.n * min(1, (w / g) ** .5)))); gap = w * math.pi / n
                for t in F.turn(np.full(n - 1, x), np.linspace(0, 1, n + 1)[1:-1]):
                    if x in low and t > low[x]: continue
                    q = F.to((x, t))
                    if near(q) > max(.01, min(.075, .36 * gap)): pts.append(tuple(q))
            ends = sorted({t for t in (-HP, HP)}); edges = []
            for t in ends:
                X_ = sorted({*[x for x in xs if t < 0 or x not in low], *[round(x, 6) for L in loops for x, a in L if abs(a - t) < 1e-6 and xs[0] < x < xs[-1]]}); edges.append([tuple(F.to((x, t))) for x in X_])
            n0 = 8; edges += [[tuple(F.to((x, t))) for t in np.linspace(-HP, HP, n0 + 1 if tip else s.n + 1)] for x, tip in ((xs[0], tip0), (xs[-1], tip1))]
            V, T, src = cdt(pts, [[tuple(p) for p in F.to(L)] for L in loops] + edges); Q = F.back(V); T = [t for t in T if (len(t) == 3) and not (np.abs(np.abs(Q[list(t), 1]) - HP) < 1e-6).all()]; P, N = side(B.P(Q[:, 0], Q[:, 1]), sd), side(B.N(Q[:, 0], Q[:, 1]), sd); LU = [F.to(c.L) for c in C]; Vx = A(V); pl = place + 'LR'[sd < 0]; uv_ = uv or s.uv; mid = Vx[np.array(T, int)].mean(1); own = np.full(len(T), -1)
            for k in range(len(C) - 1, -1, -1): own[inside(mid, LU[k])] = k # the first cut that holds a triangle has it
            lip = B.fairing is not None and s.crisp # crisp: up to this x the front end of the fairing is a real step in the skin. The faces above and below it get their own directions there, or a light triangle stands on the lip
            if lip:
                f = B.fairing; up, un = np.zeros(len(Q), bool), np.zeros(len(Q), bool); N0, N1 = N.copy(), N.copy()
                for i in np.nonzero((Q[:, 0] > f.x0) & (Q[:, 0] < s.crisp))[0]: x, t = Q[i]; e = float(f.section(x, B)[0][-1]); d = F.to((x, t))[1] - F.to((x, e))[1]; up[i] = d > 1.9 * .55 * float(f.melt(x)); un[i] = d < .006; N1[i] = side(B.N(A([x]), A([min(t, e - .03)])), sd)[0]
                B.fairing = None; q_ = side(B.P(Q[:, 0], Q[:, 1]), sd); up &= np.linalg.norm(P - q_, axis=1) < .006; un &= ~up; N0[up] = side(B.N(Q[up, 0], Q[up, 1]), sd); B.fairing = f; out_ = (Q[:, 0] >= s.crisp) | (Q[:, 0] <= f.x0)
            for t, k in zip(T, own):
                c = C[k] if k >= 0 else None
                if c and c.part is None: continue
                n_ = N if not lip or out_[list(t)].all() else N0 if (up | out_)[list(t)].all() else N1 if (un | out_)[list(t)].all() else N
                o = parts(name if not c or c.part == 'skin' else c.part.replace('*', 'LR'[sd < 0]), 40); look = c.look if c else 'white'; i = list(t); put(o, P[i], n_[i], look, pl, [uv_(sd, *Q[j]) for j in i])
            for x, e, tip in ((xs[0], s.x0, tip0), (xs[-1], s.x1, tip1)): # both ends come together in one point, or are closed by a flat lid
                g = np.linspace(-HP, HP, (n0 if tip else s.n) + 1); R = side(B.P(np.full(len(g), x), g), sd); nr = side(B.N(np.full(len(g), x), g), sd); d = X * (-1 if e == s.x0 else 1); c = A([e, 0, (R[0, 2] + R[-1, 2]) / 2 if tip else float(B.centre(e))])
                for a, b in zip(range(len(g) - 1), range(1, len(g))): put(parts(name, 40), [c, R[a], R[b]], [d, nr[a], nr[b]] if tip else [d] * 3, 'white', pl, [uv_(sd, e, 0), uv_(sd, x, g[a]), uv_(sd, x, g[b])], out=d)
            for c in C: q = A(c.L); out.setdefault(c.name, {})[sd] = side(B.P(q[:, 0], q[:, 1]), sd)
        s.outlines = out; return out
    @staticmethod
    def open(L): # the edges of an outline without those along the crown or the keel, which has its own
        o = [[L[0]]]
        for a, b in zip(L, L[1:] + L[:1]):
            if abs(abs(a[1]) - HP) < 1e-6 and abs(a[1] - b[1]) < 1e-6: o.append([b])
            else: o[-1].append(b)
        return [q for q in o if len(q) > 1]
    def uv(s, sd, x, t): return (x * sd, (float(s.F.share(x, t)) - .5) * math.pi * s.W) # metres in the picture: along the body, and round it: 0 half way between keel and crown; the same height at the nose as in the middle, so more pixels where the body is thin
    @property
    def W(s): return float(s.F.w.max())
    def far(s, M, root, leave=lambda p, mat: False, name='fuselageskin', place='body'):
        """For the shape that is drawn far away: xml/<type>_far.json, with the place in the body's own picture for every corner of the windows, seals, lamps and plates in the skin. fardoors.mjs gives them that place in the last shape, where it has no triangles left for windows: they are paint there, so paint the same things in the white picture too. Call it after M.write. leave(middle, colour): pieces that keep their own colour, such as the panes of the cockpit"""
        import json; F, off = {}, 0.
        for P, N, mat, pl, Q in M.part[name].T:
            sd = 1 if P[:, 1].mean() >= 0 else -1; t = np.arctan2(P[:, 2] - s.B.centre(P[:, 0]), np.maximum(P[:, 1] * sd, 1e-9)); u = [s.uv(sd, float(x), float(a)) for x, a in zip(P[:, 0], t)]
            if pl and pl[0] != '~': off = max(off, float(np.abs(A(u) - Q)[np.abs(t) < 1.5].max(initial=0))); continue
            if leave(P.mean(0), mat if not pl else pl): continue
            for p, q in zip(P, M.pixel(place + 'LR'[sd < 0], A(u))): F[tuple(round(float(c), 4) for c in p)] = [round(float(q[0]) / 2048, 6), round(float(q[1]) / 1024, 6)]
        json.dump([[*k, *v] for k, v in F.items()], open(f'{root}/xml/{M.type}_far.json', 'w')); print('places for the farthest shape', len(F), 'largest difference on the skin %.4f m' % off)

RAMPS = ('metal', 'dull', 'glass', 'rubber') # looks whose colour follows from the direction of the skin, as what they mirror: see paint_kit.py
def put(o, P, N, look, place, Q, out=None): # a painted triangle, or one with another look
    if look == 'white': o.tri(P, N, 'white', place, Q, out)
    elif look in RAMPS: o.tri(P, N, look, '~' + look, [ramp(n) for n in A(N)], out)
    else: o.tri(P, N, look, None, None, out)
def ramp(n): n = unit(n); return (abs(math.atan2(n[1], -n[0])) / math.pi, float(np.clip(n[2], -1, 1)))
def looks(look): # for grid(): (colour, place, uv)
    return (look, '~' + look, lambda p, n, i, j: ramp(n)) if look in RAMPS else (look, None, None)

# ---- doors
def lining(parts, src, name, thick=.06, mat='lining', edge='rim', bulge=None):
    """The inside of a door: the piece that was cut out of the skin once more, `thick` metres farther in, and the edge all round. src: name of the object with the outer sheet"""
    F = [t[0] for t in parts[src].T]; o = parts(name, 40); n = {}; k = lambda p: tuple(np.round(p, 5))
    for f in F:
        m = -np.cross(f[1] - f[0], f[2] - f[0])
        for p in f: n[k(p)] = n.get(k(p), 0) + m
    ins = {p: A(p) - unit(v) * thick for p, v in n.items()}; E = {}
    for f in F:
        q = [k(p) for p in f]; o.tri([ins[c] for c in q], None, mat, out=-np.sum([unit(n[c]) for c in q], 0))
        for a, b in zip(q, q[1:] + q[:1]):
            if (b, a) in E: E.pop((b, a))
            else: E[(a, b)] = 1
    c = np.mean([p for f in F for p in f], 0); m = unit(sum(n.values()))
    for a, b in E: d = (A(a) + b) / 2 - c; o.quad([a, b, ins[b], ins[a]], None, edge, out=d - m * (d @ m))
    return ins
def jamb(parts, outline, name, depth=.08, mat='rim', inward=None, lean=.010): # the edge of the opening in the skin, so that one doesn't see how thin it is. It leans into the opening by `lean`, or it lies in one place with the wall of the room behind the door (dev/full2.py) and the two flicker
    o = parts(name, 40); L = A(outline); c = L.mean(0); m = unit(inward if inward is not None else A([c[0], 0, c[2]]) - c); e = [unit(np.cross(b - a, m)) for a, b in zip(L, np.roll(L, -1, 0))]; e = [v * np.sign(v @ (c - a)) for v, a in zip(e, L)]; I = [a + m * depth + unit(e[i - 1] + e[i]) * lean for i, a in enumerate(L)]
    for a, b, p, q in zip(L, np.roll(L, -1, 0), I, [*I[1:], I[0]]): d = c - (a + b) / 2; o.quad([a, b, q, p], None, mat, out=d - m * (d @ m))

