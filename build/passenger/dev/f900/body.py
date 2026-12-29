# body.py: the round body of the Falcon 900 as one smooth function: nose, seven flat panes set into it, tube, belly, the tail that closes to the round nozzle of the middle engine. Nose, panes and tube are those of the Falcon 2000, a little higher above the ground.
# Two things that the kit doesn't have: (1) the lines of the dossier, read off photos to a centimetre, run through a stiff spline, so that no dent of a centimetre shows in the light; (2) Panes: where a pane is, the skin is exactly its flat plane; round it a thin plate that bends as little as it can leads over to the round body (class Panes comes from the Falcon 2000's body.py).
import sys, os; HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(HERE + '/../..'); sys.path[:0] = [ROOT + '/kit']
import math, numpy as np
from scipy.interpolate import UnivariateSpline
from core import *; from loft import *; import dossier as DO
D = DO.Dossier(HERE + '/measures.json')
R = lambda path, *c: D.rows(path, *c)

def stiff(P, near=.005, root=True, exact=()):
    """A line through measured points that bends as little as it can while it stays `near` metres from them. root: the points stand closer together at the nose, where the line is round. exact: places (x) that it has to meet"""
    P = A(P); x, y = P[:, 0], P[:, 1]; f = (lambda v: np.sqrt(np.maximum(v, 0))) if root else (lambda v: v); w = np.full(len(x), 1 / near)
    for i, v in enumerate(x):
        if min((abs(v - e) for e in exact), default=1) < 1e-6: w[i] *= 12
    s = UnivariateSpline(f(x), y, w=w, k=4, s=len(x)); a, b = x[0], x[-1]; return lambda q: s(f(np.clip(q, a, b)))

class Panes:
    """Flat windows in a round skin. outlines: {name: [corners (x, y, z)]}, the left half and the one across the middle. The plane of each is the best one through its corners. Inside a pane and `rim` metres round it the skin is that plane; from there to the borders of the sheet x0..x1, t0..crown the skin goes over into the round body like a thin plate that bends as little as it can (its bending energy is as small as it can be), so there is no dent and no fold anywhere"""
    def __init__(s, outlines, x0=1.30, x1=3.95, t0=-.22, rim=.020, step=.0125, tense=.30):
        s.tense = tense; s.x0, s.x1, s.t0, s.rim, s.step, s.P, s.sheet = x0, x1, t0, rim, step, {}, None
        for n, C in outlines.items():
            C = A(C); c = C.mean(0); q = C - c; no = np.linalg.svd(q)[2][2]
            if abs(c[1]) < .02: no = unit(no * [1, 0, 1]) # the middle one: square to the middle plane
            no = no if no @ (c - [c[0] + 1.2, 0, 2.2]) > 0 else -no; u = unit(np.cross(no, Z)); v = np.cross(no, u); uv = np.stack([q @ u, q @ v], 1); a = (uv[:, 0] * np.roll(uv[:, 1], -1) - uv[:, 1] * np.roll(uv[:, 0], -1)).sum(); uv = uv if a > 0 else uv[::-1]
            e = np.roll(uv, -1, 0) - uv; m = unit(np.stack([e[:, 1], -e[:, 0]], 1)); s.P[n] = dict(c=c, n=no, u=u, v=v, uv=uv, m=m, off=np.abs(q @ no).max())
    def far(s, p, k): # how far a place is outside the outline of pane k, seen square to it; 0 inside and on its rim
        q = p - k['c']; g = np.stack([q @ k['u'], q @ k['v']], -1); d = np.stack([(g - a) @ m for a, m in zip(k['uv'], k['m'])], -1) - s.rim; return np.sqrt((np.maximum(d, 0) ** 2).sum(-1))
    def flat(s, r, x, t, zc): # which places lie in a pane, and the distance of its plane from the middle line there
        c, q = np.abs(np.cos(t)), np.sin(t); hit = np.zeros(r.shape, bool); o = r.copy()
        for k in s.P.values():
            den = c * k['n'][1] + q * k['n'][2]; f = (k['n'] @ k['c'] - k['n'][0] * x - k['n'][2] * zc) / np.where(np.abs(den) < .05, .05, den); p = np.stack([x, f * c, zc + f * q], -1); i = (den > .05) & (np.abs(f - r) < .12) & (s.far(p, k) <= 0) & ~hit; o[i] = f[i]; hit |= i
        return hit, o
    def lay(s, body): # the thin plate, once
        from scipy.sparse import diags, eye, kron; from scipy.sparse.linalg import spsolve
        nx = int(round((s.x1 - s.x0) / s.step)) + 1; nt = int(round((math.pi / 2 - s.t0) * .95 / s.step)) + 1; x = np.linspace(s.x0, s.x1, nx); t = np.linspace(s.t0, math.pi / 2, nt); X_, T_ = np.meshgrid(x, t, indexing='ij'); r = body.round(X_, T_); zc = np.broadcast_to(body.centre(X_), r.shape); hit, o = s.flat(r, X_, T_, zc); d = np.where(hit, o - r, 0)
        D2 = lambda n, h: diags([np.ones(n - 1), -2 * np.ones(n), np.ones(n - 1)], [-1, 0, 1]).tolil(); a = D2(nx, 0); b = D2(nt, 0); b[nt - 1, nt - 2] = 2 # the crown mirrors; its line outside of the middle pane is measured and stays
        h = (math.pi / 2 - s.t0) * .95 / (nt - 1); L = (kron(a / s.step ** 2, eye(nt)) + kron(eye(nx), b / h ** 2)).tocsr(); fix = hit.copy(); fix[:2] = fix[-2:] = True; fix[:, :2] = True; fix[:, -1] |= np.abs(x - 2.08) > .33; fix = fix.ravel(); K = (L.T @ L + s.tense ** -2 * -L).tocsr(); v = d.ravel().copy(); v[~fix] = spsolve(K[~fix][:, ~fix].tocsc(), -K[~fix][:, fix] @ v[fix]); from scipy.interpolate import RectBivariateSpline; s.sheet = RectBivariateSpline(x, t, v.reshape(nx, nt), kx=3, ky=3, s=0)
    def melt(s, r, x, t, zc, body): # r: the round body's distance from the middle line
        if s.sheet is None: s.lay(body)
        t = np.where(np.cos(t) < 0, math.pi - t, t); hit, o = s.flat(r, x, t, zc); return np.where(hit, o, r + s.sheet.ev(x, t))
    def on(s, n, r=.03, step=.05): # the outline of a pane with round corners, as places on its plane
        k = s.P[n]; L = dense(corners(k['uv'], r, 4), step); return A([k['c'] + k['u'] * a + k['v'] * b for a, b in L])

class Body(Loft):
    panes = None
    def round(s, x, t): return Loft.own(s, x, t)
    def own(s, x, t):
        r = Loft.own(s, x, t)
        if s.panes is None: return r
        P = s.panes; x, t, zc = np.broadcast_arrays(A(x), A(t), s.centre(x)); m = (x > P.x0) & (x < P.x1) & (np.sin(t) > math.sin(P.t0))
        if m.any(): r = np.array(r, float); r[m] = P.melt(r[m], x[m], t[m], zc[m], s)
        return r

PANE = {}
for q in D.raw('cockpit_windows.panes')['rows']: PANE.setdefault(q[0].split(' ')[0] if q[0][0] != 'c' else 'centre', []).append(q[2:5])
def settle(near=.016, step=.003, body=.020):
    """The corners of the panes were read off photos, their depth to about two centimetres. Beside a post two panes have to meet, or the post would be a step: the planes move by what that takes, and every corner goes to its new plane along the line from the middle of the body"""
    from scipy.optimize import least_squares
    B0 = body_(False); N = ['centre', 'front', 'middle', 'rear']; C = {n: A(PANE[n]) for n in N}; c = {n: C[n].mean(0) for n in N}; first = {}
    for n in N: q = np.linalg.svd(C[n] - c[n])[2][2]; q = unit(q * [1, 0, 1]) if n == 'centre' else q; first[n] = q if q @ (c[n] - [c[n][0] + 1.2, 0, 2.2]) > 0 else -q
    def planes(v):
        o, i = {}, 0
        for n in N: g = v[i:i + (2 if n == 'centre' else 3)] * .1; i += len(g); m = first[n] + ([g[0], 0, 0] if n == 'centre' else [g[0], g[1], 0]); m = unit(m); o[n] = (m, m @ c[n] + g[-1])
        return o
    ray = lambda p: (A([p[0], 0, float(B0.centre(p[0]))]), unit(A([0, p[1], p[2] - float(B0.centre(p[0]))])))
    def hit(p, m, d): o, u = ray(p); return (d - m @ o) / (m @ u), float(Loft.own(B0, p[0], math.atan2(u[2], u[1])))
    post = [(a, b, (p + q) / 2) for a, b in zip(N, N[1:]) for p, q in _pairs(C[a], C[b])]
    def cost(v):
        P = planes(v); e = [(P[n][0] @ p - P[n][1]) / near for n in N for p in C[n]]; e += [(hit(p, *P[a])[0] - hit(p, *P[b])[0]) / step for a, b, p in post]; e += [np.subtract(*hit(p, *P[n])) / body for n in N for p in [*C[n], c[n]]]; return e
    P = planes(least_squares(cost, np.zeros(11)).x); out = {}
    for n in N: out[n] = [tuple(ray(p)[0] + ray(p)[1] * hit(p, *P[n])[0]) for p in C[n]]
    return out
def _pairs(a, b): # the corners of two neighbours that lie at the same post: the upper and the lower pair
    o = []
    for f in (max, min):
        z = lambda C: sorted(C, key=lambda p: -p[2] if f is max else p[2])[:2]; o.append(min(((p, q) for p in z(a) for q in z(b)), key=lambda t: np.linalg.norm(t[0] - t[1])))
    return o

# ---- the lines of the body. Where a comment says so, a number of the dossier was moved, because it bends the skin by a centimetre that no photo shows
HP_ = math.pi / 2; S_ = D.rows('body.stations', 'x', 'z_top', 'z_bottom_body_only', 'half_width', 'z_widest')
def line(k, swap, near, x1=19.2, more=(), **q): return stiff([(r[0], swap.get(r[0], r[k])) for r in S_ if swap.get(r[0], 1) is not None and r[0] <= x1] + list(more), near, **q)
TUBE = {x: 1.249 for x in (4.5, 5, 5.5, 6, 7, 8, 9, 10, 11, 12)} # the maker says 2.50 m round; the photos gave 1.226 to 1.277
TOP = line(1, {12: 3.655, 12.5: 3.65, 13: 3.64, 13.5: 3.63, 14: 3.62}, .0035, more=[(19.5, 3.222)]) # behind x 12.7 it lies under the pipe of the middle engine
LOW = line(2, {4.5: 1.150, 5: 1.148, 5.5: 1.148, 6: 1.147, 7: 1.147, 8: 1.148, 9: 1.148, 10: 1.147, 11: 1.146, 12: 1.147, 12.5: 1.158, 13: 1.184}, .0035, more=[(19.5, 2.576)])
HALF = line(3, {**TUBE, 12.5: 1.246, 13: 1.236, 13.5: 1.214, 3.3: 1.150, 3.5: 1.163, 3.75: 1.184, 4: 1.215}, .0045, more=[(19.5, .303)]); WIDE = line(4, {4.5: 2.395, 13: 2.395, 13.5: 2.425, 17: 2.945, 17.5: 2.97, 18: 2.968, 18.35: 2.956, 18.7: 2.936, 19: 2.915, 19.2: 2.905}, .006, more=[(19.5, 2.90)]) # the end is a circle round the nozzle's middle
# the belly: (x, keel, half width at the height ZW, power of its lower corners). The keel is that of photos from the side; the width that of a photo from right ahead (1.22 under the wing, 2.5 m in all above it) and of one from below
BELLY = [(5.8, 1.225, .45, 2.), (6.15, 1.150, .55, 2.), (6.5, 1.097, .675, 1.9), (6.8, 1.076, .813, 1.9), (7.1, 1.060, .944, 2.0), (7.4, 1.045, 1.055, 2.15), (7.7, 1.028, 1.135, 2.35), (8.0, 1.010, 1.185, 2.6), (8.3, .990, 1.210, 2.85), (8.7, .961, 1.222, 3.05), (9.1, .942, 1.226, 3.15), (9.6, .932, 1.227, 3.2), (10.1, .922, 1.227, 3.2), (10.6, .905, 1.227, 3.2), (11.1, .903, 1.227, 3.2), (11.6, .970, 1.226, 3.15), (12.1, 1.052, 1.224, 3.1), (12.6, 1.108, 1.205, 3.0), (13.1, 1.152, 1.110, 2.85), (13.6, 1.207, .945, 2.75), (14.1, 1.280, .795, 2.65), (14.6, 1.360, .690, 2.6), (15.1, 1.454, .595, 2.5), (15.6, 1.567, .490, 2.4), (16.1, 1.695, .37, 2.2), (16.6, 1.84, .26, 2.)]
class Belly:
    """The fairing under the wing. What stands below the body is half a superellipse; its sides go up to the round body as straight tangents, as if a foil were stretched round both. So there is no upper edge, no bulge and no hollow. Worked out once on a fine grid of directions and made a little smooth along the body, where the keel comes out of the round tube"""
    ZW = 1.50
    def __init__(s, rows): R = A(rows); q = lambda k, n: stiff(R[:, [0, k]], n, root=False); s.x0, s.x1 = R[0, 0], R[-1, 0]; s.keel, s.half, s.power = q(1, .005), q(2, .006), q(3, .06); s.sheet = None; s._c = {}
    def fit(s, body, dx=.03, soft=.10):
        from scipy.spatial import ConvexHull; from scipy.ndimage import gaussian_filter1d; from scipy.interpolate import RectBivariateSpline
        x = np.arange(s.x0 - .3, s.x1 + .3 + 1e-9, dx); t = np.radians(np.linspace(-90, 60, 301)); g = np.radians(np.linspace(-90, 90, 361)); d = np.zeros((len(x), len(t)))
        for i, v in enumerate(x):
            q = float(np.clip(v, s.x0, s.x1)); zc = float(body.centre(v)); r = body.own(np.full(361, v), g); T = np.stack([r * np.cos(g), r * np.sin(g)], 1); a = np.linspace(0, HP_, 61); w, p, zw = float(s.half(q)), float(s.power(q)), max(s.ZW, float(s.keel(q)) + .24); L = np.stack([w * np.sin(a) ** (2 / p), zw - (zw - float(s.keel(q))) * np.cos(a) ** (2 / p) - zc], 1); C = np.concatenate([T, L]); C = np.concatenate([C, C * [-1, 1]]); H = C[ConvexHull(C).vertices]
            A_, B_ = H, np.roll(H, -1, 0); e = B_ - A_; c, n = np.cos(t)[:, None], np.sin(t)[:, None]; den = c * e[:, 1] - n * e[:, 0]; den = np.where(np.abs(den) < 1e-12, 1e-12, den); f = (A_[:, 0] * e[:, 1] - A_[:, 1] * e[:, 0]) / den; u = (A_[:, 0] * n[:] - A_[:, 1] * c) / den; ok = (f > 0) & (u >= -1e-9) & (u <= 1 + 1e-9); d[i] = np.where(ok, f, 0).max(1) - body.own(np.full(len(t), v), t)
        d = np.maximum(d, 0); w = np.clip((np.degrees(t) + 84) / 30, 0, 1); w = w * w * (3 - 2 * w); e = np.clip((x - 9.0) / .8, 0, 1)[:, None]; long_ = gaussian_filter1d(d, .34 / dx, axis=0, mode='nearest') * (1 - e) + gaussian_filter1d(d, .16 / dx, axis=0, mode='nearest') * e; d = gaussian_filter1d(d, soft / dx, axis=0, mode='nearest') * (1 - w) + long_ * w; # the sides begin over a longer way than the keel, or the light shows where
        d = gaussian_filter1d(d, 2.5, axis=1, mode='mirror'); d[(x < s.x0 + .02) | (x > s.x1 - .02)] = 0; s.sheet = RectBivariateSpline(x, t, d, kx=3, ky=3, s=0)
    def r(s, x, t, body):
        o = np.zeros(x.shape); t = np.where(np.cos(t) < 0, math.pi - t, t); t = (t + math.pi) % (2 * math.pi) - math.pi; m = (x > s.x0) & (x < s.x1) & (t < math.radians(60))
        if m.any(): e = np.clip(np.minimum(x[m] - s.x0, s.x1 - x[m]) / .25, 0, 1); o[m] = body.own(x[m], t[m]) + np.maximum(s.sheet.ev(x[m], t[m]), 0) * e * e * (3 - 2 * e)
        return o
    def melt(s, x): return 0 * A(x)
    def section(s, x, body): # directions and distances up to where it stands 3 mm proud of the body, and where its section turns, for the net
        x = round(float(x), 5)
        if x not in s._c: t = np.linspace(-math.pi / 2, .6, 160); q = np.full(160, x); w = body.own(q, t); d = np.maximum(s.r(q, t, body), w); i = np.nonzero(d - w > .003)[0]; n = i[-1] + 1 if len(i) else 2; p = np.stack([d * np.cos(t), d * np.sin(t)], 1)[:n + 1]; a = np.unwrap(np.arctan2(*np.diff(p, axis=0).T[::-1])); c = np.r_[0, np.cumsum(np.abs(np.diff(a)))] if len(a) > 1 else A([0, 0]); s._c[x] = (t[:n], d[:n], [t[min(n - 1, int(np.searchsorted(c, f * c[-1])) + 1)] for f in (.25, .5, .75)])
        return s._c[x]
    def corner(s, x, body): return s.section(x, body)[2]
def folds(S): # rows of corners of the net along the fairing: where its section turns
    f = S.B.fairing; X_ = np.linspace(f.x0 + .45, f.x1 - .6, 28)
    for i in range(3):
        L = [(x, float(f.corner(x, S.B)[i])) for x in X_]; L = [q for q in L if q[1] > -math.pi / 2 + .16]
        if len(L) > 2: S.line(L, step=.45)
def body_(panes=True, belly=True, x1=19.5):
    f = Belly(BELLY) if belly else None
    B = Body(TOP, LOW, HALF, widest=WIDE, x0=0., x1=x1, round0=True, fairing=f, centre=[(0, 1.78), (1, 1.883), (2, 2.09), (3, 2.24), (4, 2.38), (5, 2.38), (6.7, 2.20), (7.7, 2.05), (13.0, 2.05), (14.1, 2.12), (15.3, 2.42), (16, 2.68), (17, 2.80), (18, 2.88), (19.5, 2.90)])
    if f: f.fit(B)
    B.panes = Panes(PANE) if panes else None; return B
PANE_SEEN = PANE; PANE = settle(); body = body_
if __name__ == '__main__':
    for n in PANE: print(n, [round(float(np.linalg.norm(A(p) - q)) * 1000) for p, q in zip(PANE[n], PANE_SEEN[n])], 'mm moved')
    print({n: (np.round(k['n'], 3), round(float(k['off']) * 1000, 1)) for n, k in Panes(PANE).P.items()})
    for r in S_: print('%6.2f' % r[0], ' '.join('%6.3f %+5.0f' % (float(f(r[0])), (float(f(r[0])) - v) * 1000) for f, v in zip((TOP, LOW, HALF, WIDE), r[1:])))
    B = body()
    for x in np.arange(6.1, 15.4, .4): f = B.fairing; print('%.2f' % x, 'keel %.3f, wanted %.3f, body alone %.3f' % (B.z_low(x), float(f.keel(x)), B.bottom(x)), 'half width at %.2f: %.3f, wanted %.3f' % (f.ZW, B.on(x, f.ZW)[0][1], f.half(x)))
