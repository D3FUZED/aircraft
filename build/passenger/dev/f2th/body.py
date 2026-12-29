# body.py: the round body of the Falcon 2000 as one smooth function: nose, seven flat panes set into it, tube, belly, tail cone. The Falcon 900 has the same nose and tube (its own numbers go in through D).
# Two things that the kit doesn't have: (1) the lines of the dossier, read off photos to a centimetre, run through a stiff spline, so that no dent of a centimetre shows in the light; (2) Panes: where a pane is, the skin is exactly its flat plane, and round it the skin melts into the round body.
import sys, os; HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(HERE + '/../..'); sys.path[:0] = [ROOT + '/kit']
import math, numpy as np
from scipy.interpolate import UnivariateSpline, CubicSpline
from core import *; from loft import *; import dossier as DO
D = DO.Dossier(HERE + '/measures.json')
R = lambda path, *c: D.rows(path, *c); HP = math.pi / 2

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
        k = s.P[n]; L = dense(corners(k['uv'], r, 3), step); return A([k['c'] + k['u'] * a + k['v'] * b for a, b in L])

class Body(Loft):
    panes = None
    def r(s, x, t): x, t = np.broadcast_arrays(A(x), A(t)); r = s.own(x, t); return r if s.fairing is None else r + s.fairing.add(x, t, r)
    def round(s, x, t): return Loft.own(s, x, t)
    def own(s, x, t):
        r = Loft.own(s, x, t)
        if s.panes is None: return r
        P = s.panes; x, t, zc = np.broadcast_arrays(A(x), A(t), s.centre(x)); m = (x > P.x0) & (x < P.x1) & (np.sin(t) > math.sin(P.t0))
        if m.any(): r = np.array(r, float); r[m] = P.melt(r[m], x[m], t[m], zc[m], s)
        return r

PANE = {}
LOWER = {('middle left', 'top back'): 3.082, ('rear left', 'top back'): 3.074} # their upper edges once more, off both sides of an LX
for q in D.raw('cockpit_windows.panes')['rows']: PANE.setdefault(q[0].split(' ')[0] if q[0][0] != 'c' else 'centre', []).append([*q[2:4], LOWER.get((q[0], q[1]), q[4])])

# ---- the lines of the body. Where a comment says so, a number of the dossier was moved, because it bends the skin by a centimetre that no photo shows
S_ = D.rows('body.stations', 'x', 'z_top', 'z_bottom_body_only', 'half_width', 'z_widest') + [(19.345, 3.070, 2.678, .196, 2.874)] # the last one: where the bare metal cone begins (N34PC, right: 0.145 m of bare metal)
def line(k, swap, near, x1=19.345, **q): return stiff([(r[0], swap.get(r[0], r[k])) for r in S_ if swap.get(r[0], 1) is not None and r[0] <= x1], near, **q)
TUBE = {x: 1.248 for x in (4.5, 5, 5.5, 6, 7, 8, 9, 10, 11)} # the maker says 2.50 m round; the photos gave 1.243 to 1.266
TOP = line(1, {}, .0035); DEEP = lambda x: .020 * np.exp(-((A(x) - 1.25) / .42) ** 2) # the underside of the nose lies 2 cm lower than in the dossier between x 0.8 and 1.7 (N34PC, F-HLXS)
LOW = lambda x, f=line(2, {6: 1.128, 7: 1.120, 8: 1.114, 9: 1.112, 10: 1.111, 11: 1.112, 12: 1.122, 12.5: 1.134, 13: 1.162}, .0035): f(x) - DEEP(x)
# behind the wing: half width and the height of the widest place, measured with two pairs of photos (N34PC with OY-GFS from behind left, N34PC with F-HLXS from the right; 4 cm). The dossier had the body up to 24 cm too wide there, because no photo from the side shows it: it is pinched in where the engines stand
REAR = [(12.0, 1.206, 2.345), (12.94, 1.052, 2.31), (13.7, .935, 2.27), (14.48, .806, 2.23), (15.14, .735, 2.24), (16.0, .682, 2.39), (16.91, .598, 2.53), (17.67, .472, 2.61), (18.2, .372, 2.71), (18.53, .325, 2.765), (19.345, .196, 2.874)]
mix = lambda k, swap, near: stiff([(r[0], swap.get(r[0], r[k])) for r in S_ if r[0] < 11.6] + [(r[0], r[1 if k == 3 else 2]) for r in REAR], near)
HALF = mix(3, {**TUBE, 3.3: 1.150, 3.5: 1.163, 3.75: 1.184}, .0055); WIDE = mix(4, {}, .008)
SQUARE = '0:2 11.5:2 13:2.25 14.2:2.6 15.14:2.9 15.8:2.7 16.8:2.25 17.67:2.05 19.345:2' # how full the lower half of the body itself is: steep sides behind the wing
CROWN = '0:2 12.5:2 14.5:2.2 16:2.2 17.6:2 19.345:2'
# the belly: (x, keel, half width, power, height of its widest place). Keel: from the side, off the photos. Half width: up to x 9 by line of sight from D-BOOK seen from the front and by the lamps in it (x 6.8 to 7.6); from x 12 on by the same two pairs of photos as REAR: its walls stay full and steep down to z 1.45 behind the wing; between them a smooth line
BELLY = [(8.0, .940, 1.296, 5.0, 1.47), (8.5, .922, 1.288, 4.8, 1.47), (9.1, .910, 1.272, 4.2, 1.47), (9.8, .898, 1.260, 3.6, 1.47), (10.5, .894, 1.262, 3.4, 1.47), (11.1, .938, 1.278, 3.4, 1.47), (11.7, 1.012, 1.298, 3.4, 1.47), (12.2, 1.066, 1.303, 3.3, 1.49), (12.7, 1.108, 1.275, 3.15, 1.55), (12.94, 1.133, 1.247, 3.05, 1.61), (13.3, 1.172, 1.170, 2.9, 1.69), (13.8, 1.243, 1.025, 2.7, 1.80), (14.48, 1.350, .845, 2.55, 1.94), (14.9, 1.420, .765, 2.65, 2.03), (15.2, 1.475, .72, 2.8, 2.12), (15.5, 1.55, .66, 2.8, 2.2)]
class Belly(Fairing):
    """The fairing under the wing. Its section is what a skin would be that is drawn tight round the tube and a flat box below it: the walls go down from the tube almost upright, round a corner of 0.25 m, into a flat bottom, and nothing stands out above the wing. Its front begins at one ring (x 5.62), as on the photo of the LXS: from there it grows out of the tube in a straight line, so that a fold runs like a collar round the belly, strongest at the height of the lamps, none on the widest line and none on the keel"""
    X0, L = 5.62, 2.50; e = None
    def __init__(s, rows): R = A(rows); s.x0, s.x1 = s.X0, R[-1, 0]; q = lambda k, n: stiff(R[:, [0, k]], n, root=False); s.low, s.half, s.power, s.wide = q(1, .003), q(2, .006), q(3, .06), q(4, .008); s.high = lambda x: x * 0 + 2.1; s.soft = lambda x: x * 0 + .001; s._c, s._k, s.f = {}, {}, {}; s.corners = [8, 26, 45, 64, 81]
    def grow(s, x): u = (np.asarray(x, float) - s.X0) / s.L; return np.where(u < .7, np.maximum(u, 0), np.where(u < 1.3, 1 - (1.3 - np.minimum(u, 1.3)) ** 2 / 1.2, 1)) # how much of the box shows: from the fold on in a straight line, then rounded off
    def section(s, q, body): # (direction from the middle line, distance) of the finished skin
        from scipy.spatial import ConvexHull
        q = round(float(q), 5)
        if q not in s._c:
            zc = float(body.centre(q)); g = np.linspace(-HP, HP, 721); rb = body.own(np.full(721, q), g); T = np.stack([rb * np.cos(g), rb * np.sin(g)], 1); zw = float(s.wide(q)) - zc; lo, w, p = [float(f(q)) for f in (s.low, s.half, s.power)]; k = float(s.grow(q)); bottom = -float(rb[0])
            if q < 8.9: keel = float(np.interp(q, KEEL[0], KEEL[1])) - zc; lo = zc + (bottom - max(0, bottom - keel) / k if k > .02 else bottom) # on the keel it comes out of the tube later than at the sides
            u = np.linspace(0, HP, 181); y = w * np.sin(u) ** (2 / p); z = zw - (zw - (lo - zc)) * np.cos(u) ** (2 / p); H = np.r_[T, np.stack([y, z], 1)]; H = np.r_[H, H * [-1, 1]]; h = H[ConvexHull(H).vertices]; h = h[h[:, 0] > -1e-9]; a = np.arctan2(h[:, 1], h[:, 0]); i = np.argsort(a); h, a = h[i], a[i]
            d = np.stack([np.cos(g), np.sin(g)], 1); j = np.clip(np.searchsorted(a, g, 'right'), 1, len(a) - 1); A_, B_ = h[j - 1], h[j]; e = B_ - A_; den = d[:, 0] * e[:, 1] - d[:, 1] * e[:, 0]; r = np.where(np.abs(den) > 1e-9, (A_[:, 0] * e[:, 1] - A_[:, 1] * e[:, 0]) / np.where(np.abs(den) > 1e-9, den, 1), rb); r = np.maximum(r, rb); r[0], r[-1] = max(rb[0], zc - lo), rb[-1]; off = (r - rb) * k; up = np.nonzero(r - rb > .0015)[0]; end = g[min(up[-1] + 1, 720)] if len(up) else -HP + .02
            s.f[q] = CubicSpline(g, off); m = g <= end + 1e-9; s._c[q] = (g[m], (rb + off)[m]); n = np.gradient(np.stack([r * np.cos(g), r * np.sin(g)], 1), axis=0); turn = np.degrees(np.arctan2(n[:, 1], np.maximum(n[:, 0], 1e-9))); turn = np.maximum.accumulate(turn); s._k[q] = np.interp(s.corners, turn, g)
        return s._c[q]
    def add(s, x, t, own): # what it adds to the body's own distance from the middle line
        o = np.zeros(x.shape); m = (x > s.x0) & (x < s.x1); t = np.where(np.cos(t) < 0, math.pi - t, t); t = (t + math.pi) % (2 * math.pi) - math.pi
        for q in np.unique(np.round(x[m], 5)): s.section(q, s.body); u = m & (np.abs(x - q) < 6e-6); o[u] = np.maximum(s.f[round(float(q), 5)](t[u]), 0) * min(1, (s.x1 - q) / .35)
        return o
KEEL = (5.6, 6.0, 6.3, 6.6, 7.2, 7.8, 8.4, 9.1), (1.139, 1.1275, 1.099, 1.069, 1.005, .955, .925, .912)
def body(panes=True, belly=True):
    f = Belly(BELLY) if belly else None
    B = Body(TOP, LOW, HALF, widest=WIDE, up=CROWN, low=SQUARE, x0=0., x1=19.345, round0=True, fairing=f, centre=[(0, 1.76), (1, 1.863), (2, 2.07), (3, 2.22), (4, 2.36), (5, 2.36), (6.2, 2.10), (7.2, 1.93), (12.5, 1.93), (13.6, 2.03), (14.8, 2.20), (16, 2.42), (17.5, 2.62), (18.35, 2.74), (19.345, 2.874)])
    if f: f.body = B
    B.panes = Panes(PANE) if panes else None; return B
def folds(S): # rows of corners of the net along the fairing: the fold at its front, the places where its section turns, and where its wall leaves the tube
    f = S.B.fairing; X_ = np.r_[5.70, 6.0, 6.45, 6.95, 7.5, 8.1, np.linspace(8.8, 12.6, 8), np.linspace(13.1, f.x1 - .12, 7)]; S.quiet = lambda x, t: f.x0 - .15 < x < f.x1 - .3 and t < float(f.section(max(x, f.x0 + .1), S.B)[0][-1]) - .02
    for i in range(len(f.corners)):
        L = [(x, float(f.corner(x, S.B)[i])) for x in X_]; L = [q for q in L if q[1] > -math.pi / 2 + .10]
        if len(L) > 2: S.line(L, step=.6)
    for x in (f.x0 - .02, f.x0 + .03): S.line([(x, t) for t in np.linspace(-1.30, -.12, 9)], step=.3)
SEEN = {12.05: ((1.46, 1.30), (1.62, 1.28), (1.98, 1.23), (2.35, 1.20)), 12.94: ((1.55, 1.25), (1.80, 1.23), (1.98, 1.17), (2.21, 1.07)), 14.48: ((1.51, .67), (1.68, .80), (1.96, .84), (2.14, .80)), 15.14: ((1.66, .62), (1.86, .70), (2.0, .73), (2.2, .73)), 17.67: ((2.06, .19), (2.31, .41), (2.59, .47), (2.95, .42)), 18.2: ((2.6, .34), (2.9, .34)), 18.53: ((2.67, .32), (2.98, .28)), 16.91: ((2.73, .64),)} # half widths read off the photos: (height, half width)
if __name__ == '__main__':
    B = body()
    for x, L in SEEN.items(): print('%.2f' % x, 'crown %.3f keel %.3f' % (B.z_top(x), B.z_low(x)), ', '.join('z %.2f photo %.2f model %.3f' % (z, w, float(B.P(x, B.at(x, z))[1])) for z, w in L))
    for x in np.r_[np.arange(8, 16.1, .5)]: print('%.2f' % x, 'keel %.3f, half width at 1.25 1.4 1.6 1.8 2.0 2.3 2.6 2.9 3.2:' % B.z_low(x), [round(float(B.P(x, B.at(x, z))[1]), 3) for z in (1.25, 1.4, 1.6, 1.8, 2.0, 2.3, 2.6, 2.9, 3.2) if z > B.z_low(x) + .01])
