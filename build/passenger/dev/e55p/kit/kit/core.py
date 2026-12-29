# core.py: numbers to smooth curves, and parts made of triangles with exact directions. Everything else in the kit stands on this.
# Axes everywhere in the kit, the same as in the dossiers: x metres behind the nose tip, y metres to the left of the middle, z metres above the ground.
import math, numpy as np
import bpy # before mathutils, or mathutils isn't found
from mathutils import Vector
from mathutils.geometry import delaunay_2d_cdt
from scipy.interpolate import PchipInterpolator

A = lambda v: np.asarray(v, float)
unit = lambda a: A(a) / np.maximum(1e-12, np.linalg.norm(A(a), axis=-1, keepdims=True))
X, Y, Z = A([1, 0, 0]), A([0, 1, 0]), A([0, 0, 1])
FLIP = A([1, -1, 1]) # to the right side
side = lambda P, s: A(P) * [1, s, 1] # s: 1 left, -1 right

def table(t):
    """'0:1.2 .5:1.4' or [(0,1.2),(.5,1.4)] -> two arrays"""
    if isinstance(t, str): t = [[float(q) for q in p.split(':')] for p in t.split()]
    t = A([p[:2] for p in t]); return t[:, 0], t[:, 1]
def curve(t, round0=False, round1=False):
    """A smooth line through given points that never swings past them. round0, round1: the shape is round at that end (a nose, the end of a pod), so the line starts upright there"""
    if callable(t): return t
    if np.isscalar(t) and not isinstance(t, str): return lambda q: np.full(np.shape(q), float(t))
    x, y = table(t); a, b = x[0], x[-1]
    if len(x) == 1: return lambda q: np.full(np.shape(q), y[0])
    def w(q):
        k = np.clip((A(q) - a) / (b - a), 0, 1)
        return np.arccos(1 - 2 * k) if round0 and round1 else np.sqrt(k) if round0 else -np.sqrt(1 - k) if round1 else k
    f = PchipInterpolator(w(x), y); return lambda q: f(w(q))
def straight(t): x, y = table(t); return lambda q: np.interp(q, x, y)

# ---- parts
class Part:
    """One object of the model. tri() takes three corners, their directions (or None: worked out from the faces, with an edge where they turn more than `crease` degrees), and either a plain colour (`mat`) or a place in the picture: the name of the place and three pairs of metres in it"""
    def __init__(s, name, crease=35): s.name, s.crease, s.T = name, crease, []
    def tri(s, P, N=None, mat='white', place=None, Q=None, out=None):
        P = A(P); n = np.cross(P[1] - P[0], P[2] - P[0]); l = np.linalg.norm(n)
        if l < 2e-8: return
        ref = A(N).sum(0) if N is not None else out
        if ref is not None and flat_sign(n, ref) < 0: P = P[[0, 2, 1]]; N = None if N is None else A(N)[[0, 2, 1]]; Q = None if Q is None else A(Q)[[0, 2, 1]]
        s.T.append((P, None if N is None else unit(N), mat, place, None if Q is None else A(Q)))
    def quad(s, P, N=None, mat='white', place=None, Q=None, out=None):
        P = A(P); k = ((0, 1, 2), (0, 2, 3)) if np.linalg.norm(P[0] - P[2]) <= np.linalg.norm(P[1] - P[3]) else ((0, 1, 3), (1, 2, 3)) # the shorter diagonal
        for i in k: i = list(i); s.tri(P[i], None if N is None else A(N)[i], mat, place, None if Q is None else A(Q)[i], out)
    def fan(s, P, mat='white', out=None, place=None, Q=None, N=None): # a flat outline without hollows
        P = A(P)
        for i in range(1, len(P) - 1): k = [0, i, i + 1]; s.tri(P[k], None if N is None else A(N)[k], mat, place, None if Q is None else A(Q)[k], out)
    def poly(s, P, mat='white', out=None, place=None, uv=None): # any flat outline, also a hollow one
        P = A(P); o = A(out); u = unit(np.cross(o, X if abs(unit(o)[0]) < .9 else Z)); w = np.cross(unit(o), u); L = [(float(p @ u), float(p @ w)) for p in P]
        V, T, src = cdt([], [L + L[:1]]); at = {tuple(np.round(q, 6)): p for q, p in zip(L, P)}
        for t in T:
            c = np.mean([V[i] for i in t], 0)
            if inside(c, L): q = [at[tuple(np.round(V[i], 6))] for i in t]; s.tri(q, None, mat, place, uv and [uv(p) for p in q], o)
    def points(s): return np.concatenate([t[0] for t in s.T]) if s.T else np.zeros((0, 3))
def flat_sign(n, ref): return float(-(n @ A(ref))) # these axes are left-handed (x back, y left, z up): a face that turns against the clock seen from outside has its cross product inside
class Parts(dict): # part('wings') makes it the first time
    def __call__(s, name, crease=35):
        if name not in s: s[name] = Part(name, crease)
        return s[name]

def sheared(h, Q, way=1): # a place in the picture that leans. h: ('b', [(a, metres), ...]): so much is added to the second measure (or ('a', [(b, metres), ...]): to the first); way -1: back again
    Q = np.array(Q, float)
    if h: i = 'ab'.index(h[0]); T = A(sorted(map(tuple, h[1]))); Q[..., i] += way * np.interp(Q[..., 1 - i], T[:, 0], T[:, 1])
    return Q
# ---- sheets, round parts, boxes
def slopes(G, ax, close): # differences along a sheet: parabolas through three neighbours, also at the ends
    T = np.moveaxis(G, ax, 0); Q = np.zeros_like(T); n = len(T)
    if close: Q[1:-1] = T[2:] - T[:-2]; Q[0] = Q[-1] = T[1] - T[-2]
    elif n > 2:
        h = np.maximum(np.linalg.norm(np.diff(T, axis=0), axis=-1).mean(-1), 1e-7)
        for k in range(1, n - 1): a, b = h[k - 1], h[k]; Q[k] = (T[k + 1] - T[k]) / b * a / (a + b) + (T[k] - T[k - 1]) / a * b / (a + b)
        Q[0] = 2 * (T[1] - T[0]) / h[0] - Q[1]; Q[-1] = 2 * (T[-1] - T[-2]) / h[-1] - Q[-2]
    else: Q[:] = T[1] - T[0]
    return np.moveaxis(Q, 0, ax)
def directions(G, centre=None, close=False, breaks=(), hollow=False):
    """The directions of a sheet of points G[i][j]. centre: a point, one for each row or one for each point, inside the shape. breaks: rows with a real edge. Returns a list of (first row, last row, directions)"""
    G = A(G); out = []; cut = sorted({0, *breaks, len(G) - 1})
    for a, b in zip(cut, cut[1:]):
        g = G[a:b + 1]; n = np.cross(slopes(g, 1, close), slopes(g, 0, False)); l = np.linalg.norm(n, axis=-1)
        for i, j in np.argwhere(l < 1e-10): # where the sheet comes together in a point: as its neighbours
            for q in range(1, len(g)):
                w = [k for k in (i - q, i + q) if 0 <= k < len(g) and l[k, j] > 1e-10]
                if w: n[i, j] = n[w[0], j]; break
        n = unit(n)
        if centre is not None:
            c = A(centre); c = c[a:b + 1, None] if c.ndim == 2 else c[a:b + 1] if c.ndim == 3 else c; d = g - c
            if (n * d).sum() < 0: n = -n
        out.append((a, b, -n if hollow else n))
    return out
def grid(o, G, centre=None, mat='white', place=None, uv=None, close=False, breaks=(), hollow=False, exact=True, skip=None, mats=None, N=None):
    """A sheet through rows of points. place and uv(p, n, i, j) -> metres in the picture; mats(i, j) -> (part or None, colour, place, uv) for a cell of its own kind; hollow: it is seen from inside; exact=False: directions from the faces"""
    G = A(G); parts = [(0, len(G) - 1, A(N))] if N is not None else directions(G, centre, close, breaks, hollow)
    for a, b, n in parts:
        for i in range(a, b):
            for j in range(G.shape[1] - 1):
                if skip and skip(i, j): continue
                t, m, pl, f = o, mat, place, uv
                if mats and mats(i, j) is not None: q = mats(i, j); t, m, pl, f = q[0] or o, q[1], q[2], q[3]
                k = ((i, j), (i, j + 1), (i + 1, j + 1), (i + 1, j)); P = [G[c] for c in k]; D = [n[c[0] - a, c[1]] for c in k]
                t.quad(P, D if exact or pl else None, m, pl, [f(p, d, *c) for p, d, c in zip(P, D, k)] if pl and f else None, sum(D))
def frame(ax, up=None): # two directions across an axis
    ax = unit(ax); up = A(up) if up is not None else (Z if abs(ax[2]) < .9 else X); u = unit(up - ax * (up @ ax)); return ax, u, np.cross(ax, u)
def lathe(o, prof, at, axis=X, n=24, mat='white', up=None, sweep=(0, 360), hollow=False, exact=False, place=None, uv=None, mats=None, breaks=()):
    """A round part: prof = [(along the axis, radius), ...]"""
    ax, u, w = frame(axis, up); at = A(at); T = np.radians(np.linspace(*sweep, n + 1)); G = [[at + ax * p[0] + (u * math.cos(t) + w * math.sin(t)) * p[1] for t in T] for p in prof]
    k = max(range(len(prof)), key=lambda i: prof[i][1]); c = np.array([at + ax * p[0] for p in prof]); m = (np.array([p[0] for p in prof]).min() + np.array([p[0] for p in prof]).max()) / 2
    grid(o, G, at + ax * m if prof[0][1] < 1e-3 or prof[-1][1] < 1e-3 or np.ptp([p[0] for p in prof]) < 1e-6 else c, mat, place, uv, sweep[1] - sweep[0] == 360, breaks, hollow, exact, mats=mats); return np.array(G)
def disc(o, at, r, axis, mat='dark', n=16, up=None, r0=0): # round and flat, seen from where the axis points
    ax, u, w = frame(axis, up); at = A(at); T = np.linspace(0, 2 * math.pi, n + 1); R = [at + r * (u * math.cos(t) + w * math.sin(t)) for t in T]
    if r0: I = [at + r0 * (u * math.cos(t) + w * math.sin(t)) for t in T]; [o.quad([I[i], I[i + 1], R[i + 1], R[i]], None, mat, out=ax) for i in range(n)]
    else: [o.tri([at, R[i], R[i + 1]], None, mat, out=ax) for i in range(n)]
def tube(o, path, r, mat='steel', n=8, caps=True):
    """A bar or pipe along points. r: one radius, or one for each point"""
    P = A(path); r = np.broadcast_to(A(r), len(P)); T = [unit(P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]) for i in range(len(P))]; _, u, _ = frame(T[0]); G = []
    for p, t, q in zip(P, T, r): u = unit(u - t * (u @ t)); w = np.cross(t, u); G.append([p + q * (u * math.cos(a) + w * math.sin(a)) for a in np.linspace(0, 2 * math.pi, n + 1)])
    grid(o, G, P, mat, close=True, exact=False)
    if caps: o.fan(G[0][:-1], mat, -T[0]); o.fan(G[-1][:-1], mat, T[-1])
def box(o, c, sx, sy, sz, mat='white', turn=None, skip=''): # middle and half sizes; turn: 3 directions; skip: sides to leave out, such as '-z'
    c = A(c); R = np.eye(3) if turn is None else unit(turn); V = [R[0] * sx, R[1] * sy, R[2] * sz]
    for k, name in enumerate('xyz'):
        for s in (1, -1):
            if ('-' if s < 0 else '+') + name in skip: continue
            a, b = V[(k + 1) % 3], V[(k + 2) % 3]; q = c + V[k] * s; o.quad([q - a - b, q + a - b, q + a + b, q - a + b], None, mat, out=V[k] * s)
def slab(o, L, thick, out, mat='white', edge=None, back=None): # a flat outline with thickness, from the outline towards -out
    L = A(L); d = unit(out) * thick; c = L.mean(0); o.poly(L, mat, out); o.poly(L - d, back or mat, -A(out))
    for a, b in zip(L, np.roll(L, -1, 0)): o.quad([a, b, b - d, a - d], None, edge or mat, out=(a + b) / 2 - c - unit(out) * (((a + b) / 2 - c) @ unit(out)))

# ---- flat work: outlines and triangles between them
def cdt(pts, lines):
    """Triangles between points and lines (a line is closed when its first point comes back). Lines may cross: that makes a new point. Returns the points, the triangles, and for each point the number of the given one or -1"""
    V = []; at = {}
    def vid(p):
        k = (round(float(p[0]), 6), round(float(p[1]), 6))
        if k not in at: at[k] = len(V); V.append(k)
        return at[k]
    E = [(a, b) for L in lines for i in [[vid(p) for p in L]] for a, b in zip(i, i[1:]) if a != b]; [vid(p) for p in pts]
    r = delaunay_2d_cdt([Vector(p) for p in V], list(dict.fromkeys(E)), [], 0, 1e-6, True); return [tuple(p) for p in r[0]], [tuple(t) for t in r[2]], [s[0] if s else -1 for s in r[3]]
def inside(p, L):
    """Is p (a point or an array of them) in the outline L?"""
    p = A(p); L = A(L); x, y = p[..., 0], p[..., 1]; c = np.zeros(x.shape, bool)
    for (x0, y0), (x1, y1) in zip(L, np.roll(L, -1, 0)):
        m = (y0 > y) != (y1 > y)
        if y0 != y1: c ^= m & (x < (x1 - x0) * (y - y0) / (y1 - y0) + x0)
    return c
def arc(cx, cy, r, a0, a1, n, ry=None): return [(cx + r * math.cos(a), cy + (ry or r) * math.sin(a)) for a in np.radians(np.linspace(a0, a1, n))]
def rounded(x0, x1, z0, z1, r, n=4):
    """A rectangle with round corners, from the lower front corner round. r: one radius or four (lower front, lower back, upper back, upper front)"""
    r = r if isinstance(r, (tuple, list)) else (r,) * 4; L = []
    for (cx, cz, a, sx, sz), q in zip(((x0, z0, 180, 1, 1), (x1, z0, 270, -1, 1), (x1, z1, 0, -1, -1), (x0, z1, 90, 1, -1)), r): L += arc(cx + sx * q, cz + sz * q, q, a, a + 90, n) if q > 1e-4 else [(cx, cz)]
    return dedupe(L)
def corners(L, r, n=4):
    """An outline of straight lines with its corners made round. r: one radius or one for each corner"""
    L = A(L); r = np.broadcast_to(A(r), len(L)); o = []
    for i, p in enumerate(L):
        a, b = unit(L[i - 1] - p), unit(L[(i + 1) % len(L)] - p); h = math.acos(float(np.clip(a @ b, -1, 1))) / 2; t = min(r[i] / max(math.tan(h), 1e-6), .45 * np.linalg.norm(L[i - 1] - p), .45 * np.linalg.norm(L[(i + 1) % len(L)] - p))
        if t < 1e-4: o.append(tuple(p)); continue
        P0, P2 = p + a * t, p + b * t; q = t * math.tan(h); c = p + unit(a + b) * math.hypot(t, q); d0, d2 = P0 - c, P2 - c; w = math.atan2(d0[0] * d2[1] - d0[1] * d2[0], d0 @ d2)
        for k in np.linspace(0, 1, n): s, m = math.sin(w * k), math.cos(w * k); o.append((c[0] + d0[0] * m - d0[1] * s, c[1] + d0[0] * s + d0[1] * m))
    return dedupe(o)
def dedupe(L): L = [tuple(map(float, p)) for p in L]; return [p for i, p in enumerate(L) if np.linalg.norm(A(p) - L[i - 1]) > 1e-5]
def dense(L, step, closed=True): # more points on long edges
    o = []; L = [tuple(map(float, p)) for p in L]
    for a, b in zip(L, L[1:] + (L[:1] if closed else [])): k = max(1, int(math.ceil(np.linalg.norm(A(b) - a) / step))); o += [tuple(A(a) + (A(b) - a) * i / k) for i in range(k)]
    return o + ([] if closed else [L[-1]])
def grow(L, d): # an outline wider by d on all sides (d below 0: narrower)
    L = A(L); a = (np.roll(L[:, 0], -1) * L[:, 1] - L[:, 0] * np.roll(L[:, 1], -1)).sum(); e = unit(np.roll(L, -1, 0) - L); n = np.stack([e[:, 1], -e[:, 0]], 1) * (1 if a < 0 else -1); m = n + np.roll(n, 1, 0); m = m / np.maximum(.35, (m * m).sum(1) / 2)[:, None]; return [tuple(p) for p in L + m * d]
