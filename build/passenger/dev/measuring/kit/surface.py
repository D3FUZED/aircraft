# surface.py: wings, tails, fins, winglets, pylons and blades: aerofoil sections (ribs) along a line that may bend in any direction.
import math, numpy as np
from core import *
from skin import looks, RAMPS, ramp, put

def foil(c, camber=.0, back=.004, kind='wing', thick=.12):
    """Half the thickness and the middle line of a section at the shares c of the chord, for a thickness of 1 and a chord of 1. kind: 'wing' (thickest at 38 %, as on jets), 'round' (thickest at 30 %, fuller nose: propeller aircraft, short winglets), 'flat' (a plate with a round front and a thin back: pylons, dorsal fins)"""
    if callable(kind): u, d = kind(c); return (u - d) / 2, (u + d) / 2 * thick # a section of the type's own: a function that gives the upper and the lower line as shares of the thickness
    c = A(c); m = {'wing': .38, 'round': .30, 'flat': .42}[kind]; n = {'wing': .5, 'round': .5, 'flat': .55}[kind]; f = np.clip(c / m, 0, 1); t = .5 * np.where(c < m, (f ** n) * (1 + (1 - f) * n) ** 1., 0) ; g = np.clip((c - m) / (1 - m), 0, 1)
    t = np.where(c >= m, .5 * (1 - g ** 1.75), t); return np.maximum(t, 0) + back * c / 2, camber * 4 * c * (1 - c)

class Surface:
    """rows: ribs from the root to the tip, each (front x, y, z, back x, y, z, thickness as a share of the chord[, camber]). Between them the edges are straight. bends: {number of a rib: metres}: that corner is made round over so many metres on both sides (a winglet that bends up softly: give the rib where wing and winglet would meet if both were straight). soft: True lets one smooth curve run through all ribs instead (many ribs from a dossier).
    up: the direction of the side that is called 'top' at the root: Z for wings, Y for a fin (its left side)"""
    def __init__(s, rows, bends=None, soft=False, up=Z, kind='wing', step=None):
        R = [A([*r[:7], r[7] if len(r) > 7 else 0.]) for r in rows]; s.kind, s.up = kind, A(up); s.given = R; M = [(r[:3] + r[3:6]) / 2 for r in R]
        if soft and len(R) > 2: d = np.r_[0, np.cumsum([np.linalg.norm(b - a) for a, b in zip(M, M[1:])])]; f = PchipInterpolator(d, R); q = np.unique(np.r_[d, np.linspace(0, d[-1], 3 * len(R))]); L = list(f(q))
        else:
            L = [R[0]]
            for i in range(1, len(R) - 1):
                b = (bends or {}).get(i)
                if not b: L.append(R[i]); continue
                d0, d1 = np.linalg.norm(M[i] - M[i - 1]), np.linalg.norm(M[i + 1] - M[i]); P0, P2 = R[i] + (R[i - 1] - R[i]) * min(.98, b / d0), R[i] + (R[i + 1] - R[i]) * min(.98, b / d1); n = 7
                L += [(1 - k) ** 2 * P0 + 2 * k * (1 - k) * R[i] + k * k * P2 for k in np.linspace(0, 1, n)]
            L.append(R[-1])
        s.R = A(L); m = (s.R[:, :3] + s.R[:, 3:6]) / 2; s.s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(m, axis=0), axis=1))]
        s.n = s._across(s.R)
    def _across(s, R): # the direction of the thickness in every rib: across the chord and across the line of the ribs
        m = (R[:, :3] + R[:, 3:6]) / 2; T = np.gradient(m, axis=0) if len(R) > 2 else np.repeat((m[1] - m[0])[None], 2, 0); c = unit(R[:, 3:6] - R[:, :3]); n = unit(np.cross(c, T)); ref = s.up
        for i in range(len(n)): n[i] *= 1 if n[i] @ ref >= 0 else -1; ref = n[i]
        return n
    def rib(s, q): r = np.array([np.interp(q, s.s, s.R[:, k]) for k in range(8)]); n = unit([np.interp(q, s.s, s.n[:, k]) for k in range(3)]); return r, n
    def P(s, q, c, top): # q: metres along the ribs, c: share of the chord, top: 1 upper side, -1 lower side
        r, n = s.rib(q); L = np.linalg.norm(r[3:6] - r[:3]); t, m = foil(c, r[7], kind=s.kind, thick=r[6]); return r[:3] + (r[3:6] - r[:3]) * np.asarray(c)[..., None] + n * ((top * t * r[6] + m) * L)[..., None] if np.ndim(c) else r[:3] + (r[3:6] - r[:3]) * c + n * (top * t * r[6] + m) * L
    def nose(s, w): return .10, .42 # the two columns of corners within a front edge of its own colour that is w metres wide, as shares of w
    def at(s, k, a, axis=1): # the metres along the ribs where the line at share k of the chord has y = a (axis 2: z = a)
        v = s.R[:, axis] * (1 - k) + s.R[:, 3 + axis] * k; o = np.argsort(v); return float(np.interp(a, v[o], s.s[o]))
    def place(s, x, a, axis=1): # (x, y) in the plan (or x, z on a fin) -> (metres along the ribs, share of the chord)
        k = .5
        for _ in range(12): q = s.at(k, a, axis); r, _n = s.rib(q); k = float(np.clip((x - r[0]) / (r[3] - r[0]), 0, 1))
        return s.at(k, a, axis), k
    def on(s, x, a, top=1, axis=1, off=0.): # the place on the skin over (x, y), and its direction
        q, k = s.place(x, a, axis); e = 1e-3; p = s.P(q, k, top); d = np.cross(s.P(q, min(1, k + e), top) - s.P(q, max(0, k - e), top), s.P(min(s.s[-1], q + .02), k, top) - s.P(max(0, q - .02), k, top)); d = unit(d); d = d if d @ s.rib(q)[1] * top > 0 else -d; return p + d * off, d
    def z(s, x, y, top=1): return float(s.on(x, y, top)[0][2])
    def meets(s, body, c, top, sink=.015): # where the line at share c of the chord comes out of a round body: metres along the ribs
        f = lambda q: (lambda p, x: math.hypot(p[1] - float(body.y(x)), p[2] - float(body.centre(x))) - float(body.r(x, math.atan2(p[2] - float(body.centre(x)), p[1] - float(body.y(x))))))(*(lambda p: (p, float(np.clip(p[0], body.x0 + 1e-3, body.x1 - 1e-3))))(s.P(q, c, top))) + sink
        a, va = 0., f(0.); first = va
        for b in np.linspace(0, s.s[-1] * .7, 26)[1:]:
            vb = f(b)
            if va <= 0 < vb: return s._between(f, a, b)
            a, va = b, vb
        if first > 0 and not s.said: s.said = 1; print('the wing or fin that begins at x %.2f y %.2f z %.2f: at %.2f of its chord the %s side starts outside the body. Let it begin deeper inside; a wing that sits this low needs a fairing' % (*s.R[0, :3], c, 'upper' if top > 0 else 'lower'))
        return 0. if first > 0 else None
    said = 0
    @staticmethod
    def _between(f, a, b): # f changes its sign between a and b
        for _ in range(17): m = (a + b) / 2; a, b = (m, b) if f(m) <= 0 else (a, m)
        return (a + b) / 2
    def build(s, parts, name, places=('wing', 'wing'), sd=1, cols=(.0, .012, .05, .14, .3, .5, .7, .86, 1.), edge=None, edge_look='metal', edge_to=None, step=None, q0=0., q1=None, body=None, end=None, tip='round', root=False, uv=None, look='white', exact_edge=None, must=(), skip=None, first=None, begin=None, edge_cut=False):
        """cols: the columns along the chord (a share of it). edge: width of the front edge in metres or a table over the metres along the ribs: real geometry of its own colour (`edge_look`: 'metal', 'rubber'); edge_to: (from, to) metres along the ribs where it is; body: a Loft: the root follows its skin, a clean line without anything inside; end: a second Loft at the other end (a pylon); tip: 'round', 'flat' or None (open); root: close that end; places: names in the picture for the upper and the lower side (a fin: left and right)
        uv(p, top, q): metres in the picture; the usual is (metres along the ribs, -x) with the right side the other way round"""
        q1 = s.s[-1] if q1 is None else q1; o = parts(name, 40); cols = sorted({0., 1., *cols}); ew = curve(edge) if edge is not None else None; rows = s.rows(q0, q1, step, [*must, *(edge_to or [])]); T = 1. if tip != 'round' else None
        uv = uv or (lambda p, top, q: (q * sd * top, -p[0])); LQ = []
        def columns(q): # with the border of the front edge as a column of its own, the same number in each rib. At a short tip it stays before the next column: the net folded over there and left a hole
            if ew is None: return cols
            r, _ = s.rib(q); a, b = s.nose(float(ew(q))); k = [c for c in cols if c > .16]; w = min(float(ew(q)) / np.linalg.norm(r[3:6] - r[:3]), .7 * k[0]); return [0., w * a, w * b, w, w + (k[0] - w) * .35, *k] if len(cols) > 4 else [0., w * .35, w, *k]
        s.columns = columns; kn = len(columns(0)); start = {}; stop = {}
        for top in (1, -1):
            for j in range(kn):
                c = columns(q0)[j]
                if body is not None: a = s.meets(body, c, top); start[top, j] = q0 if a is None else max(a, q0)
                if end is not None: stop[top, j] = s.leaves(end, c, top)
        def pts(q, i, last): # one rib round: back edge, over the top to the front edge, under it to the back edge; also where in the picture
            o_ = []; C = columns(q); idx = [(1, j) for j in range(kn - 1, -1, -1)] + [(-1, j) for j in range(1, kn)]
            for top, j in idx:
                qq = q
                if begin is not None and not i: qq = start[top, j]
                if body is not None: a = start[top, j]; qq = max(q, a) if i else a; qq = min(max(qq, a + (rows[1] - rows[0]) * 0), q1)
                if end is not None: b = stop[top, j]; qq = min(qq, b) if not last else b
                o_.append((s.P(qq, C[j], top), qq, top, j))
            return o_
        if begin is not None: start = {(t, j): begin(columns(q0)[j], t) for t in (1, -1) for j in range(kn)} # begin(share of the chord, side): the metres along the ribs where that line starts: a first rib that isn't straight
        if body is not None: a = max(start.values()); rows = [min(start.values())] + [q for q in rows if q > a + .04]
        if end is not None: b = min(stop.values()); rows = [q for q in rows if q < b - .04] + [max(stop.values())]
        G = [pts(q, i, i == len(rows) - 1) for i, q in enumerate(rows)]
        if tip == 'round' and end is None: # the last ribs grow smaller and thinner in a quarter of an ellipse as long as the tip is thick
            r, n = s.rib(q1); L = np.linalg.norm(r[3:6] - r[:3]); th = r[6] * L / 2; e = unit(np.cross(n, r[3:6] - r[:3])); d = s.P(q1, .5, 1) - s.P(max(0, q1 - .05), .5, 1); e = e if e @ d > 0 else -e; mid = s.P(q1, .5, 1) / 2 + s.P(q1, .5, -1) / 2; base = G[-1]; C = columns(q1); ml = [s.P(q1, c, 1) / 2 + s.P(q1, c, -1) / 2 for c in C]
            for a in (40, 70, 90): f, g = math.cos(math.radians(a)), math.sin(math.radians(a)); G.append([(ml[j] + (p - ml[j]) * f + e * th * g * 1.1 + (mid - ml[j]) * (1 - f) * .06, q, top, j) for p, q, top, j in base])
        Pg = side(np.array([[c[0] for c in g] for g in G]), sd); mids = np.array([(g[0][0] + g[len(g) // 2][0]) / 2 for g in G]) * [1, sd, 1]; NN = directions(Pg, mids)[0][2]
        Qs = [[c[1] for c in g] for g in G]; w = 2 * kn - 1; eq = edge_to or (-1, 1e9)
        if first is not None: NN[0] = first(Pg[0]) # the directions of the first rib as the skin beside it has them: no seam in the light
        for i in range(len(G) - 1):
            for j in range(w - 1):
                t0, j0, t1, j1 = *G[i][j][2:], *G[i][j + 1][2:]; top = 1 if j < kn - 1 else -1; k = [(i, j), (i, j + 1), (i + 1, j + 1), (i + 1, j)]; P = [Pg[c] for c in k]; N = [NN[c] for c in k]
                if skip and skip(i, min(j0, j1), top): continue # (rib, column, side): cells that somebody else makes
                strip = ew is not None and max(j0, j1) <= (3 if len(cols) > 4 else 2) and eq[0] - 1e-6 <= (Qs[i][j] + Qs[i + 1][j]) / 2 <= eq[1] + 1e-6; lk = edge_look if strip else look
                if edge_cut and strip and i == 0 and max(j0, j1) == 3: # the bare metal ends blunt, with its corner cut off, instead of in an upright line
                    m = [0, 1, 2, 3] if j0 == 3 else [1, 0, 3, 2]; P, N, k_ = [P[c] for c in m], [N[c] for c in m], [k[c] for c in m]; w_ = [1, 2, 3]; o.tri([P[c] for c in w_], [N[c] for c in w_], lk, '~' + lk, [ramp(N[c]) for c in w_]); w_ = [0, 1, 3]; o.tri([P[c] for c in w_], [N[c] for c in w_], 'white', places[0 if top > 0 else 1], [uv(side(P[c], sd), top, Qs[k_[c][0]][k_[c][1]]) for c in w_]); continue
                if lk in RAMPS: o.quad(P, N, lk, '~' + lk, [ramp(n) for n in N], sum(N))
                elif lk != 'white': o.quad(P, N, lk, out=sum(N))
                else: o.quad(P, N, 'white', places[0 if top > 0 else 1], [uv(side(p, sd), top, Qs[c[0]][c[1]]) for p, c in zip(P, k)], sum(N))
        for on_, g, d in ((root, 0, -1), (tip == 'flat', -1, 1)):
            if on_: P = [*Pg[g][:-1]]; v = side(unit(s.P(s.s[-1], .4, 1) - s.P(0, .4, 1)) * d, sd); o.fan(P, look if look != 'white' else 'pale', v)
        s.net = Pg; return Pg
    def rows(s, q0, q1, step, must): # every rib that is given, more where it bends, and none too far apart
        o = [q0, q1, *[q for q in must if q0 < q < q1], *[q for q in s.s if q0 + 1e-6 < q < q1 - 1e-6]]; o = sorted({round(float(q), 5) for q in o}); st = step or max(1.2, (q1 - q0) / 9); r = []
        for a, b in zip(o, o[1:]): n = max(1, int(math.ceil((b - a) / st - 1e-6))); r += [a + (b - a) * i / n for i in range(n)]
        r = r + [q1]; return [q for i, q in enumerate(r) if i in (0, len(r) - 1) or q - r[i - 1] > .012]
    def leaves(s, pod, c, top, sink=.015): # where the line at share c goes into a round body (the engine's cover)
        f = lambda q: (lambda p, x: math.hypot(p[1] - float(pod.y(x)), p[2] - float(pod.centre(x))) - float(pod.r(x, math.atan2(p[2] - float(pod.centre(x)), p[1] - float(pod.y(x))))))(*(lambda p: (p, float(np.clip(p[0], pod.x0 + 1e-3, pod.x1 - 1e-3))))(s.P(q, c, top))) + sink
        a, va = s.s[-1], f(s.s[-1])
        for b in np.linspace(s.s[-1], s.s[-1] * .2, 30)[1:]:
            vb = f(b)
            if va <= 0 < vb: return s._between(f, a, b)
            a, va = b, vb
        return s.s[-1]

def ribs(points, thick, camber=0., axis=1):
    """Ribs from a dossier's plan. points: (y, front x, front z, back x, back z) for a wing or tailplane; axis=2: (z, front x, front y, back x, back y) for a fin. thick: a number or a table over the first column"""
    t = curve(thick); m = curve(camber); return [((p[1], p[0], p[2], p[3], p[0], p[4]) if axis == 1 else (p[1], p[2], p[0], p[3], p[4], p[0])) + (float(t(p[0])), float(m(p[0]))) for p in points]
def track(parts, wing, y, x0, x1, width, depth, name, sd=1, place=None, slant=0., deepest=.42, look='white', n=10):
    """The cover of a flap track under a wing: a long drop from x0 to x1 (the end stays before the flap's back edge), `depth` metres under the skin. slant: metres that its end stands farther out than its front. Returns the Loft"""
    from loft import Loft
    xs = np.linspace(x0, x1, 9); yy = lambda x: y + slant * (x - x0) / (x1 - x0); r, _ = wing.rib(wing.at(.9, y)); back = r[3]; low = np.array([wing.z(min(x, back - .02), yy(x), -1) for x in xs]); k = (xs - x0) / (x1 - x0); f = np.where(k < deepest, np.sqrt(np.clip(1 - (1 - k / deepest) ** 2, 0, 1)), np.clip(1 - ((k - deepest) / (1 - deepest)) ** 2, 0, 1) ** .8)
    top = low + .012 * np.where(xs < back - .02, 1, 0); L = Loft(list(zip(xs, top + 1e-3)), list(zip(xs, low - depth * f - 1e-3)), list(zip(xs, width / 2 * np.maximum(f, .02) ** .8)), y=[(x, float(yy(x))) for x in xs], up=3., low=2.2); o = parts(name, 40); pl = place or 'track' + 'LR'[sd < 0]
    q = sorted({x0, *(x0 + (x1 - x0) * np.array([.05, .16, .32, .5, .7, .88, 1.]))}); T = np.radians(np.linspace(-180, 180, n + 1)); P = L.P(A(q)[:, None], T[None]); N = L.N(np.clip(A(q), x0 + .01, x1 - .01)[:, None], T[None]); lk, plc, uv = looks(look); grid(o, side(P, sd), side(L.mid(A(q)) + [0, 0, .02], sd), lk, pl if look == 'white' else plc, (lambda p, d, i, j: (p[0] * sd, float(T[j]) * width / 2.4)) if look == 'white' else uv, close=True, N=side(N, sd)); return L
def dorsal(parts, fin, body, line, width, name='dorsal', places=('dorsalL', 'dorsalR'), n=5, look='white'):
    """The long low fin in front of the fin's foot: a ridge along the crown. line: (x, height of its edge above the ground); width: half its foot's width as a table over x; it melts into the body like a fillet"""
    h, w = curve(line), curve(width); x = table(line)[0]; xs = np.linspace(x[0], x[-1], max(6, int((x[-1] - x[0]) / .25))); o = parts(name, 40); u = np.linspace(0, 1, n + 1)
    for sd, pl in zip((1, -1), places):
        G = np.array([[(q, yy, max(body.z_top(q, min(yy, float(body.half(q)) * .9)) - .01, float(h(q)) - (float(h(q)) - body.z_top(q) + .012) * (1 - (1 - (yy / max(float(w(q)), 1e-3))) ** 1.9) if yy > 0 else float(h(q)))) for yy in float(w(q)) * u ** 1.3] for q in xs]); c = np.array([(q, 0, body.z_top(q) - .5) for q in xs])
        lk, plc, uv = looks(look); grid(o, side(G, sd), c, lk, pl if look == 'white' else plc, (lambda p, d, i, j, sd=sd: (p[0] * sd, p[2])) if look == 'white' else uv)
