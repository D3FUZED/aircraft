# extra.py: tools that the kit doesn't have yet: cut_surface, a cut in the skin of a wing (a wheel well, a gear door) with a soft bulge round it, and patch, a low bump on a body
import math, numpy as np
from core import *; from skin import looks
def cut_surface(part, S, name, place, sd, cuts, bump=None, reach=None, step=(.17, .085), top=-1):
    """Takes the triangles of a wing that lie round the cuts out of its skin and puts a finer net there, with every outline as an edge. Call it after S.build.
    cuts: [(name, outline as (x, y), object that gets the piece: None a hole, 'skin' only an edge)], the first one that covers a place has it. bump(x, y): metres that the skin swells outwards there. reach: (x0, x1, y0, y1) of the new net at least. Returns {name: outline as points}"""
    o = part(name); L = [A(c[1]) for c in cuts]; q = np.concatenate(L); x0, y0 = q.min(0); x1, y1 = q.max(0); x0, x1, y0, y1 = (x0, x1, y0, y1) if not reach else (min(x0, reach[0]), max(x1, reach[1]), min(y0, reach[2]), max(y1, reach[3])); new, old, at = [], [], {}
    k = lambda p: (round(float(p[0]), 6), round(float(p[1]), 6))
    for t in o.T:
        p = side(t[0], sd)[:, :2]; (new if t[3] == place and (p.max(0) > [x0, y0]).all() and (p.min(0) < [x1, y1]).all() else old).append(t)
    E = {}
    for t in new:
        p = side(t[0], sd); i = [k(v) for v in p]
        for a, v, n, u in zip(i, p, t[1], t[4]): at[a] = (v, side(n, sd), u)
        for a, b in zip(i, i[1:] + i[:1]): E[frozenset((a, b))] = E.get(frozenset((a, b)), 0) + 1
    edge = [tuple(e) for e, n in E.items() if n == 1 and len(e) == 2]; tris = [side(t[0], sd)[:, :2] for t in new]; within = lambda p: any(inside(p, t) for t in tris); b = bump or (lambda x, y: 0.)
    z = lambda x, y: S.z(x, y, top) + top * b(x, y); h = 4e-3
    def place_(p):
        if k(p) in at: return at[k(p)]
        x, y = p; v = A([x, y, z(x, y)]); n = unit([-(z(x + h, y) - z(x - h, y)) / 2 / h * top, -(z(x, y + h) - z(x, y - h)) / 2 / h * top, top]); r, c = S.place(x, y); return v, n, (r * sd * top, -x)
    seg = [(A(a), A(c)) for a, c in edge] + [(a, c) for l in L for a, c in zip(l, np.roll(l, -1, 0))]
    def near(p): return min(np.linalg.norm(a + (c - a) * np.clip((p - a) @ (c - a) / max((c - a) @ (c - a), 1e-12), 0, 1) - p) for a, c in seg)
    pts = [(x, y) for i, x in enumerate(np.arange(x0 - .5, x1 + .5, step[0])) for y in np.arange(y0 - .4, y1 + .4, step[1]) + (i % 2) * step[1] / 2 for p in [A([x, y])] if near(p) > .035 and within(p)]
    V, T, src = cdt(pts, [list(e) for e in edge] + [[tuple(p) for p in l] + [tuple(l[0])] for l in L]); Q = [place_(p) for p in V]; o.T = old
    for t in T:
        m = np.mean([V[i] for i in t], 0)
        if not within(m): continue
        c = next((c for c, l in zip(cuts, L) if inside(m, l)), None)
        if c and c[2] is None: continue
        P, N, U = [Q[i][0] for i in t], [Q[i][1] for i in t], [Q[i][2] for i in t]; part(name if not c or c[2] == 'skin' else c[2], 40).tri(side(P, sd), side(N, sd), 'white', place, U, side(np.sum(N, 0), sd))
    return {c[0]: side([place_(p)[0] for p in l], sd) for c, l in zip(cuts, L)}
def patch(o, B, S, G, H, sd, place='body', close=None):
    """A low bump on a body: G rows of places (x, y) seen from above, H their heights over the skin. It takes the picture of the skin below it"""
    G, H = A(G), A(H); T = np.array([[B.over(x, y) for x, y in r] for r in G]); P = np.array([[B.P(x, t) + B.N(x, t) * h for (x, y), t, h in zip(r, q, k)] for r, q, k in zip(G, T, H)]); c = P.mean((0, 1)) - [0, 0, .5]; pl = place + 'LR'[sd < 0]
    uv = lambda i, j: S.uv(sd, G[i, j, 0], T[i, j]); grid(o, side(P, sd), side(c, sd), 'white', pl, lambda p, n, i, j: uv(i, j)); return side(P, sd), uv
def star(o, at, x0, x1, r0, r1, lobes=12): # a mixer: a pipe that opens into a star. Two sheets, seen from both sides
    T = np.linspace(0, 2 * math.pi, 2 * lobes + 1); G = []
    for x, a, b in ((x0, r0, r0), (x1, r0 * .92, r1)): c = A(at(x)); G.append([c + [0, math.cos(t) * r, math.sin(t) * r] for j, t in enumerate(T) for r in [b if j % 2 else a]])
    c = A([at(x0), at(x1)]); lk, pl, uv = looks('metal'); grid(o, G, c, lk, pl, uv, close=True, exact=True); grid(o, G, c, 'dark', close=True, hollow=True, exact=False)
def tyre(parts, name, at, r, w, rim, n=24, out=1, holes=8, deep=.35, cap=.26, ridge=0., slot=None, bolts=0, hub='hub', face=None, round_=0):
    """A wheel like the kit's, with fewer triangles: eight rows for the tyre, the full dish only outside (out: 1 left, -1 right, 0 both sides as on a nose gear). ridge: metres that a lip stands out on both shoulders to throw the spray aside. slot: half the length and the width of a long oval hole; bolts: how many small ones in the plate; hub, face: colour of the dish, and of its bright outer ring. round_: so many sides for the edge of the rim, half as many for the rest of the dish"""
    o = parts(name, 40); at = A(at); k, h = r - rim, w / 2; P = [(h * .74, rim), (h, rim + k * .46)] + ([(h + ridge, rim + k * .80), (h * .86, rim + k * .86)] if ridge else [(h * .86, rim + k * .84)]) + [(h * .50, r)]; prof = [(-y, q) for y, q in P] + P[::-1]; T = np.linspace(0, 2 * math.pi, n + 1); ring = lambda y, q, T: [at + [q * math.cos(a), y, q * math.sin(a)] for a in T]
    grid(o, [ring(y, q, T) for y, q in prof], np.array([at + [0, y * .5, 0] for y, q in prof])[:, None] + np.array([[rim * .9 * math.cos(a), 0, rim * .9 * math.sin(a)] for a in T])[None], 'tyre', close=True); u = parts(name + 'hub', 32); d = h * .72; T = T[::2]
    for sd in (1, -1):
        full = out in (0, sd)
        if full and round_: # the wall of the dish with many sides, its flat bottom that joins them to half as many, and the cap
            q0, q1, b_ = d * .985, d * (1 - deep), rim * cap * 1.5; F = np.linspace(0, 2 * math.pi, round_ + 1); C_ = F[::2]; s_ = at - [0, sd * h, 0]; grid(u, np.array([ring(sd * q0, rim * 1.02, F), ring(sd * q1, rim * .92, F)]), s_, face or hub, close=True, hollow=True, exact=False); a_, i_ = ring(sd * q1, rim * .92, F), ring(sd * q1, b_, C_); N_ = [Y * sd] * 3
            for j in range(round_ // 2): [u.tri(t, N_, hub, out=Y * sd) for t in ((a_[2 * j], a_[2 * j + 1], i_[j]), (a_[2 * j + 1], i_[j + 1], i_[j]), (a_[2 * j + 1], a_[2 * j + 2], i_[j + 1]))]
            grid(u, np.array([i_, ring(sd * d * 1.02, rim * cap, C_)]), s_, hub, close=True, exact=False); u.fan(ring(sd * d * 1.02, rim * cap, C_)[:-1], hub, Y * sd)
        p = [(d * .985, rim * 1.02), (d * (1 - deep), rim * .92), (d * (1 - deep), rim * cap * 1.5), (d * 1.02, rim * cap), (d * 1.02, .004)] if full else [(d * .90, rim * 1.02), (d * .75, .004)]; full and round_ or grid(u, np.array([ring(sd * y, q, T) for y, q in p]), at - [0, sd * h, 0], hub, close=True, exact=False, mats=lambda i, j: (None, face, None, None) if face and full and i == 0 else None)
        for i in range(holes if full else 0): a = 2 * math.pi * (i + .5) / holes; q = rim * (.92 + cap * 1.5) / 2; c = at + [q * math.cos(a), sd * (d * (1 - deep) + .002), q * math.sin(a)]; e, f = A([math.cos(a), 0, math.sin(a)]), A([-math.sin(a), 0, math.cos(a)]); disc(u, c, rim * .125, [0, sd, 0], 'dark', 6) if not slot else u.fan([c + e * i * slot[0] + f * j * slot[1] for i, j in ((-1, .35), (-.55, .85), (.55, 1), (1, .5), (1, -.5), (.55, -1), (-.55, -.85), (-1, -.35))], 'dark', Y * sd)
        for i in range(bolts if full else 0): a = 2 * math.pi * (i + .5) / bolts; q = rim * .62; u.fan([at + [q * math.cos(a) + .007 * x, sd * (d * (1 - deep) + .003), q * math.sin(a) + .007 * z] for x, z in ((-1, 0), (0, 1), (1, 0), (0, -1))], 'gunmetal', Y * sd)
def wicks_(o, S, places, sd=1, axis=1, length=.12, drop=lambda a: 0.): # static wicks, six triangles each. drop: how far the rear edge hangs down there
    for a in places:
        p = side(S.P(S.at(1, a, axis), 1, 1) - [0, 0, drop(a)], sd); b = side(unit([1, 0, -.12 if axis == 1 else 0]), sd); tube(o, [p - b * .02, p + b * length], [.0065, .0035], 'hose', 3, caps=False)
