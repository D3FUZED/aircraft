# tail.py: what makes the Falcon 900 itself: the pipe of the middle engine that stands on the roof, runs back and turns into the lower fin, and the fin above it, as one smooth skin; with the fat cap or the plain top.
# Front part (up to X1): sections across the aircraft: a circle, the neck of the slim keel under it, and a soft fillet into the roof. Rear part: for each place seen from the side (x, z) half the thickness there: the larger of pipe and fin, melted into each other.
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from body import *; from surface import *
from skin import HP

FRONT, WALL, X1, ZT = 12.77, 12.772, 15.5, 5.0 # rear edge of the bright ring, front edge of the wall, where the two ways of drawing it meet, and the height where the upper fin begins
top_ = curve('12.67:4.66 12.71:4.715 12.77:4.738 13.1:4.772 13.4:4.786 14.0:4.768 14.6:4.733 15.1:4.712 15.5:4.700 16.0:4.70 17:4.66 18.7:4.55'); half_ = curve('12.67:.415 12.71:.463 12.77:.484 13.1:.462 13.4:.440 14.0:.392 14.6:.350 15.1:.314 15.5:.286')
le_ = curve([(4.3, 14.6), (4.62, 15.3), (4.70, 15.6), (4.768, 15.815), (4.93, 16.0), (5.105, 16.168), (5.404, 16.446), (5.972, 16.997), (6.549, 17.553), (6.988, 17.975), (7.3, 18.275)]); te_ = straight([(3.3, 18.262), (3.5, 18.32), (4.18, 18.5), (4.605, 18.623), (4.879, 18.766), (6.004, 19.117), (7.029, 19.422), (7.398, 19.545)]); th_ = curve([(4.3, .128), (5.0, .112), (5.14, .108), (6.01, .085), (6.79, .057), (7.05, .050), (7.4, .046)])
KEEL = curve('12.772:.057 12.86:.074 13.0:.110 13.15:.150 13.3:.193 13.6:.271 13.9:.340 14.1:.382 14.3:.415 15.5:.48'); NOSE = .030 # half the width of the keel under the pipe: 0.11 m at its round front edge, 0.39 m where it swallows the pipe; its front edge stands 3 cm ahead of the back of the bright ring
neck_ = lambda x: min(float(KEEL(x)), float(half_(x)) * .9995)
g_ = lambda x: .045 + .175 * min(1, max(0, (x - WALL) / 1.3)) ** .8 # how far its fillet reaches out on the roof
sharp_ = straight([(0, .286), (.16, .252), (.32, .225), (.5, .197), (.7, .150), (.85, .083), (1, .003)]) # half the thickness of the lower fin from X1 to its back edge
back_ = lambda z: .058 * min(1., max(0., (z - 4.0) / .55)) # half the width of its back face: 0.12 m under the tailplane, nothing from z 4 down: there it is a sharp edge
foot_ = lambda k, z: float(sharp_(k)) + back_(z) * min(1., max(0., (k - .5) / .5)) ** 2

hem_ = lambda k: .03 + .19 * (1 - k ** 4) # the fillet at the foot of the lower fin: a good hand wide all along, and only at the sharp back edge it runs out

XL = float(le_(ZT))
class Tail:
    def __init__(s, B): s.B = B; s.top = None
    def roof(s, x, y): return s.B.z_top(x, max(y, 1e-4)) if y > 1e-3 else s.B.z_top(x)
    def section(s, x, n=61): # half a section from the crown down to the roof: points (y, z), and the shares where the circle and the neck end
        w = float(half_(x)); zc = float(top_(x)) - w; k = neck_(x); y0 = k + (.06 + .24 * min(1, (x - WALL) / .5)) * (w - k); f = -math.acos(min(1, y0 / w)); c = [(w * math.cos(a), zc + w * math.sin(a)) for a in np.linspace(HP, f, n)]; g = g_(x); y2 = k + g; z2 = s.roof(x, y2); e = .02; sl = (s.roof(x, y2 + e) - z2) / e; zk = z2 - sl * g; P0 = A(c[-1]); hn = min(g, .55 * (P0[1] - zk)); N_ = A([k, zk + hn]); P1 = A([k, P0[1] - (P0[0] - k) / max(1e-3, abs(math.sin(f))) * math.cos(f)]) if f < -1e-3 else A([k, (P0[1] + N_[1]) / 2]); P1[1] = max(P1[1], N_[1] + .1 * (P0[1] - N_[1]))
        q = lambda a, b, c_, m: [tuple((1 - t) ** 2 * a + 2 * t * (1 - t) * b + t * t * c_) for t in np.linspace(0, 1, m)]
        return c, q(P0, P1, N_, 21), q(N_, A([k, zk]), A([y2, z2]), 21)
    def P(s, x, a, b): # b: 0 on the circle, 1 on the neck, 2 on the fillet; a: the share of the way along that piece
        L = A(s.section(x)[b]); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(L, axis=0), axis=1))]; a = a * d[-1] if d[-1] > 1e-9 else 0.; return A([x, np.interp(a, d, L[:, 0]) if d[-1] > 1e-9 else L[0, 0], np.interp(a, d, L[:, 1]) if d[-1] > 1e-9 else L[0, 1]])
    def N(s, x, a, b):
        e = .012; x0, x1 = max(WALL, x - e), x + e; h = .02; t = s.P(x, min(1, a + h), b) - s.P(x, max(0, a - h), b); u = s.P(x1, a, b) - s.P(x0, a, b); n = np.cross(t, u); n = unit(n) if np.linalg.norm(n) > 1e-10 else X * -1; w = A([0, .3, .1]) if b else s.P(x, a, 0) - [x, 0, float(top_(x)) - float(half_(x))]; return n if n @ w > 0 else -n
    def pipe_(s, x, z): # half the thickness of pipe and lower fin at (x, z)
        k = min(1., max(0., (x - X1) / (float(te_(z)) - X1))); w = foot_(k, z); g = hem_(k)
        y2 = w + g; z2 = s.roof(x, y2); e = .02; sl = (s.roof(x, y2 + e) - z2) / e; zk = z2 - sl * g; hn = g
        if z >= zk + hn: return w
        T = np.linspace(0, 1, 21); return float(np.interp(-z, -((1 - T) ** 2 * (zk + hn) + 2 * T * (1 - T) * zk + T * T * z2), (1 - T) ** 2 * w + 2 * T * (1 - T) * w + T * T * y2))
    def q(s, x, z): # half the thickness, squared: it goes on below 0 outside the shape, so two shapes melt into each other there as well and the front edge of the fin gets its soft foot by itself
        u = min(1., max(0., (x - X1) / (float(te_(z)) - X1))); w = foot_(u, z); h = min(1., max(0., (u - .55) / .45)); zt = float(top_(x)) + .24 * h * h * (3 - 2 * h); zc = float(top_(X1)) - .286; p = w * w * (1 - ((z - zc) / (zt - zc)) ** 2) if z > zc else s.pipe_(x, z) ** 2
        a = float(le_(z)) if z > 5.105 else 16.168 + (z - 5.105) * .93; b = float(te_(z)); c = (x - a) / (b - a); t = 2 * float(th_(z)); f = (float(foil(min(1, c))[0]) * t) ** 2 if c > 0 else 1.48 * c * t * t; k = min(1, max(0, (x - X1) / .3)); v = min(1, max(0, (z - zc + .25) / .3)) * min(1, (1 - u) / .25); k = min(.046, 1.2 * w * w) * k * k * (3 - 2 * k) * v + 1e-6 # no fillet at the back edge and on the flat sides below, or the edge would be blunt
        return max(p, f) + max(0, k - abs(p - f)) ** 2 / 4 / k
    def y(s, x, z): return math.sqrt(max(0, s.q(x, z)))
    def edge(s, x): # the height of the upper edge seen from the side
        a, b = float(top_(x)) - .15, 5.4
        for _ in range(26): m = (a + b) / 2; a, b = (m, b) if s.q(x, m) > 0 else (a, m)
        return a
    def low(s, x): # where the fillet reaches the roof: (y, z)
        k = max(0., min(1., (x - X1) / (float(te_(s.B.z_top(min(x, 18.3)))) - X1))); w = foot_(k, 3.5); g = hem_(k); y = max(w + g, s.y(x, s.roof(x, w + g) + .004)); return y, s.roof(x, y) # where fin and pipe melt together the skin is wider than each of them

def zipper(o, A_, B_, mat='white', place=None): # triangles between two rows with different numbers of points; a row: (points, directions, places in the picture)
    d = lambda P: (lambda q: q / max(q[-1], 1e-9))(np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]); a, b = d(A_[0]), d(B_[0]); i = j = 0
    while i < len(a) - 1 or j < len(b) - 1:
        if j == len(b) - 1 or (i < len(a) - 1 and a[i + 1] + a[i] <= b[j + 1] + b[j]): k = [(A_, i), (A_, i + 1), (B_, j)]; i += 1
        else: k = [(A_, i), (B_, j + 1), (B_, j)]; j += 1
        N = [r[1][m] for r, m in k]; o.tri([r[0][m] for r, m in k], N, mat, place, [r[2][m] for r, m in k])

XS = (WALL, 12.83, 12.93, 13.06, 13.22, 13.42, 13.66, 13.90, 14.10, 14.32, 14.62, 14.90, 15.18, X1); NC, NN, NF = 8, 3, 3 # the sections of the front part, and into how many pieces the circle, the wall and the fillet of each are cut
def build(part, B, name='sduct', places=('sductL', 'sductR'), n=40):
    """The skin of pipe, wall and lower fin, one net without breaks. n: sides of the bright ring in front of it. Returns the line where it stands on the roof as (x, y), left half, for Skin.cut, and the row of points on which the upper fin stands"""
    T = Tail(B); z0 = float(top_(X1)) - .286; rows = []; xl = float(le_(ZT)); foot = []
    def row(P, N): # with its place in the picture: along the body, and round the pipe from the height of its widest place
        P = A(P); i = int(np.argmax(P[:, 1])); i = i if P[0, 0] < 13.3 else int(np.argmin(np.abs(P[:, 2] - z0))); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; zz = P[i, 2]; return P, A(N), np.stack([P[:, 0], zz + d[i] - d], 1)
    q = [(k / NC, 0) for k in range(NC + 1)] + [(k / NN, 1) for k in range(1, NN + 1)] + [(k / NF, 2) for k in range(1, NF + 1)]
    for x in XS: P = [T.P(x, *k) for k in q]; rows.append(row(P, [T.N(x, *k) for k in q])); foot.append((x, P[-1][1]))
    nose = [(rows[0][0][NC:], rows[0][1][NC:], rows[0][2][NC:])] # the round front edge of the keel: its first section turned round an upright line, with the fillet all round it; its upper end is hidden in the bright ring
    for f in np.radians((30, 60, 90)):
        P = [A([WALL - (NOSE + p[1] - neck_(WALL)) * math.sin(f), p[1] * math.cos(f), p[2]]) for p in rows[0][0][NC:]]; P[0] = P[0] + A([0, 0, .035 * math.sin(f)]); P[-1][2] = T.roof(P[-1][0], P[-1][1]) - .002; nose.append((A(P), A([(n[0] * math.cos(f) - n[1] * math.sin(f), n[1] * math.cos(f) + n[0] * math.sin(f), n[2]) for n in rows[0][1][NC:]]), rows[0][2][NC:] * [0, 1] + A(P) * [[1, 0, 0]] @ A([[1, 0], [0, 0], [0, 0]]))); foot.insert(0, (P[-1][0], max(0., P[-1][1]) if f < 1.5 else 0.))
    w, zc = float(half_(FRONT)), float(top_(FRONT)) - float(half_(FRONT)); a = np.linspace(HP, -HP, n // 2 + 1); e = rows[0][0][NC]; f = math.atan2(e[2] - zc, e[1]); up_ = [v for v in a if v > f + .03] + [f]; ring = row([(FRONT, w * math.cos(v), zc + w * math.sin(v)) for v in up_], [(0, math.cos(v), math.sin(v)) for v in up_])
    P = rows[-1][0]; V = (P[:, 2] - P[-1, 2]) / (P[0, 2] - P[-1, 2]); C = (0, .02, .055, .12, .22, .36, .5, .64, .78, .9, 1.)
    def g(x, z): # half the thickness and the direction there
        y = T.y(x, z); e = .012; dx = (T.y(x + e, z) - T.y(x - e, z)) / 2 / e; dz = (T.y(x, z + e) - T.y(x, z - e)) / 2 / e; return y, unit([-dx, 1, -dz])
    def line(xf): # one row: xf(z) its place along the body
        x0 = xf(3.5); y2, zl = T.low(x0); x0 = xf(zl); y2, zl = T.low(x0); zt = ZT if xf(ZT) >= 16.06 else T.edge(xf(ZT)); pts, nn = [], []
        for v in V:
            z = zl + (zt - zl) * v; x = xf(z)
            if v > 1 - 1e-9 and xf(ZT) < 16.07: y = 0.; f_ = (T.edge(x + .03) - T.edge(x - .03)) / .06 if x < xl - .03 else .5 / float(le_(ZT + .5) - le_(ZT)); d = unit([-f_, .12 if xf(ZT) > xl - 1e-6 else 0, 1])
            elif v < 1e-9: y = y2; d = side(B.N(x, B.over(x, y2)), 1)
            else: y, d = g(x, z)
            pts.append((x, y, z)); nn.append(d)
        return row(pts, nn)
    for x in (15.64, 15.78, 15.90, 15.99): rows.append(line(lambda z, x=x: x)); foot.append((x, rows[-1][0][-1, 1]))
    rowsB = [line(lambda z, c=c: xl + (float(te_(z)) - xl) * c) for c in C]; rowsB[-1] = (rowsB[-1][0], rowsB[-1][1], rowsB[-1][2]); rows += rowsB; foot += [(float(r[0][-1, 0]), float(r[0][-1, 1])) for r in rowsB]
    o = part(name, 60)
    for sd, pl in zip((1, -1), places):
        R = [(side(p, sd), side(d, sd), u * [sd, 1]) for p, d, u in rows]; zipper(o, (side(ring[0], sd), side(ring[1], sd), ring[2] * [sd, 1]), [r[:NC + 1] for r in R[0]], 'white', pl)
        K = [(side(p, sd), side(d, sd), u * [sd, 1]) for p, d, u in nose[::-1]]
        for a, b in [*zip(R, R[1:]), *zip(K, K[1:])]:
            for i in range(len(a[0]) - 1): # every square is cut along its shorter diagonal
                k = [(a, i), (a, i + 1), (b, i + 1), (b, i)]; k = k if np.linalg.norm(a[0][i] - b[0][i + 1]) <= np.linalg.norm(a[0][i + 1] - b[0][i]) else k[1:] + k[:1]
                for t in ((0, 1, 2), (0, 2, 3)): o.tri([k[j][0][0][k[j][1]] for j in t], [k[j][0][1][k[j][1]] for j in t], 'white', pl, [k[j][0][2][k[j][1]] for j in t])
        e = R[-1]; k = e[0] * [1, 0, 1]
        for i in range(len(k) - 1): o.quad([e[0][i], e[0][i + 1], k[i + 1], k[i]], [X] * 4, 'white', pl, [e[2][i], e[2][i + 1], e[2][i + 1] + [.0, 0], e[2][i] + [.0, 0]], X)
    T.base = [r[1][0] for r in rowsB]; T.baseP = [r[0][0] for r in rowsB]; return foot, [r[0][0] for r in rowsB], T

GAP = 7.10 # the dark gap over the rudder, with the light rod in it
CAP_JOINT = 19.29 # upright, at 85 % of its length
CAP_END = float(te_(7.3)); CAP_TOP = '17.72:7.366 17.73:7.399 17.75:7.424 17.79:7.453 17.85:7.481 17.95:7.511 18.1:7.537 18.26:7.553 18.5:7.558 18.85:7.549 19.52:7.500'; CAP_LOW = '17.72:7.366 17.73:7.333 17.75:7.309 17.79:7.280 17.85:7.252 17.95:7.222 18.1:7.198 18.2:7.190 18.5:7.180 18.9:7.180 19.52:7.185'; CAP_HALF = '17.72:0 17.73:.028 17.75:.048 17.79:.073 17.85:.096 17.95:.121 18.1:.144 18.2:.153 18.4:.160 18.65:.152 19.0:.110 19.3:.050 19.42:.024 19.52:.006' # lengths along the middle of the cap; its end leans back in line with the rudder
class Top:
    """The top of the fin and the fat cap on it as one field: about how far a place lies outside both, with a hollow of 7 cm where they meet, that runs out towards the sharp rear end. The skin is worked out of it, so there is no lower edge and no joint between the two"""
    def __init__(s, melt=.085): s.L = Loft(CAP_TOP, CAP_LOW, CAP_HALF, round0=True, up=2.05, low=1.55); s.k = melt; s.xt = CAP_END; s.zn, s.xn = s.neck()
    def d(s, x, y, z):
        x, y, z = np.broadcast_arrays(A(x), np.abs(A(y)), A(z)); a, b = le_(z), te_(z); c = (x - a) / (b - a); f = foil_(np.clip(c, 0, 1)) * 2 * th_(z); p = np.where(c > 0, y - f, np.hypot((a - x) * .72, y)); p = np.maximum(np.maximum(p, z - 7.36), x - b) # the fin ends inside the cap
        x = x - s.lean(x) * (b - s.xt); q = np.clip(x, 17.7205, 19.519); w = np.maximum(s.L.half(q), 1e-3); m = s.L.widest(q); u, v = np.maximum(s.L.top(q) - m, 1e-3), np.maximum(m - s.L.bottom(q), 1e-3); h = np.where(z > m, u, v); n = np.where(z > m, 2.05, 1.55); i, j = y / w, np.abs(z - m) / h; g = np.maximum((i ** n + j ** n) ** (1 / n), 1e-6); e = (g - 1) / np.maximum(np.hypot((i / g) ** (n - 1) / w, (j / g) ** (n - 1) / h), 1e-6) + np.abs(x - q)
        k = s.k * (.08 + .92 * np.clip((19.45 - x) / .9, 0, 1)); r = np.maximum(k - np.abs(p - e), 0); return np.minimum(p, e) - r * r / (4 * k)
    def lean(s, x): return np.clip((np.asarray(x) - 18.6) / (s.xt - 18.6), 0, 1) ** 1.2 # how much a place leans back with the rudder
    def out(s, x, z, c, q): # from (x(z), 0, z) towards (c, q) to the skin; x may depend on the height, for the leaning back edge
        lo, hi = 0., .5; f = lambda r: float(s.d(x(z + q * r), c * r, z + q * r))
        for r in np.linspace(.004, .5, 90):
            if f(r) > 0: hi = r; break
            lo = r
        for _ in range(24): m = (lo + hi) / 2; lo, hi = (m, hi) if f(m) <= 0 else (lo, m)
        return (lo + hi) / 2
    def y(s, x, z): return s.out(lambda _: x, z, 1., 0.) if float(s.d(x, 0, z)) < 0 else 0.
    def front(s, z): # the front edge at this height
        a, b = 17.6, 18.9
        for x in np.arange(17.6, 18.9, .01):
            if float(s.d(x, 0, z)) < 0: b = x; a = x - .01; break
        for _ in range(24): m = (a + b) / 2; a, b = (m, b) if float(s.d(m, 0, z)) > 0 else (a, m)
        return b
    def neck(s): Z_ = np.linspace(7.02, 7.30, 57); F = [s.front(z) for z in Z_]; i = int(np.argmax(F)); return float(Z_[i]), F[i] # where the front edge lies farthest back, under the nose of the cap
    def N(s, x, y, z): e = .002; g = A([s.d(x + e, y, z) - s.d(x - e, y, z), s.d(x, y + e, z) - s.d(x, y - e, z), s.d(x, y, z + e) - s.d(x, y, z - e)]); return unit(g)
foil_ = lambda c: foil(c)[0]

def fin(part, T, cap=True, cols=(0, .02, .055, .12, .22, .36, .5, .64, .78, .9, 1.)):
    """The upper fin from ZT up, with the plain top or going over into the cap. Its lowest row is the uppermost row of the piece below, with the same directions. Returns the Surface for finding places on it"""
    Zs = [5.0, 5.25, 5.7, 6.3, 6.988]; f = lambda z, x, t: (x, 0, z, float(te_(z)), 0, z, 2 * t / (float(te_(z)) - x)); R = [f(z, float(le_(z)), float(th_(z))) for z in Zs]; H = Top() if cap else None
    if not cap: R += [f(z, x, t) for x, z, t in ((17.995, 7.028, .0500), (18.09, 7.14, .0495), (18.208, 7.278, .047), (18.289, 7.348, .042), (18.385, 7.384, .037), (18.514, 7.408, .031), (18.75, 7.424, .017))]
    R = A(R); F = Surface(R, up=Y); o = part('fin', 60); C = A(cols); G = np.array([[(r[0] + (r[3] - r[0]) * c, float(foil(c)[0]) * r[6] * (r[3] - r[0]), r[2]) for c in C] for r in R]); N = np.zeros_like(G); S_ = np.r_[0, np.cumsum(np.hypot(np.diff((R[:, 0] + R[:, 3]) / 2), np.diff(R[:, 2])))]
    G[0] = T.baseP # the same corners as the piece below, or light shines through
    ex = lambda k, z: np.interp(z, R[:, 2], R[:, k])
    for i, r in enumerate(R):
        for j, c in enumerate(C):
            e = .01; y = lambda x, z: (lambda a, b, t: float(foil(np.clip((x - a) / (b - a), 0, 1))[0]) * t * (b - a))(ex(0, z), ex(3, z), ex(6, z)); x, z = G[i, j, 0], r[2]
            if j == 0: d = R[min(i + 1, len(R) - 1)] - R[max(i - 1, 0)]; n = [-d[2], .12, d[0]]
            else: x = min(x, r[3] - e); z0, z1 = max(R[0, 2], z - e), min(R[-1, 2], z + e); n = [-(y(x + e, z) - y(x - e, z)) / 2 / e, 1, -(y(x, z1) - y(x, z0)) / (z1 - z0) if z < 7.3 else .5 + (z - 7.3) * 12]
            N[i, j] = unit(n) if i else T.base[j]
    q = lambda z: float(np.interp(z, R[:, 2], S_)) if z <= R[-1, 2] else float(S_[-1] + (z - R[-1, 2]) * (S_[4] - S_[3]) / (Zs[4] - Zs[3])); rows = [(G[i], N[i], q(r[2])) for i, r in enumerate(R)]
    if cap: # the last rows under the cap, where the hollow begins, and the cap itself: rays from its middle line
        C2 = A((0, .03, .10, .22, .37, .53, .68, .81, .91, 1.)); lean = lambda x: float(H.lean(x)); at = lambda x: (lambda z: x + lean(x) * (float(te_(z)) - H.xt)); rows.pop()
        def low(z, C): # a level row: front edge, sides, back edge
            a, b = H.front(z), float(te_(z)); xs = a + (b - a) * C; P = [(x, H.y(x, z) if j else 0., z) for j, x in enumerate(xs)]; e = .02; fr = unit([-2 * e, .06, H.front(z + e) - H.front(z - e)]) if z < H.zn - e else unit([-1, .06, 0]); return A(P), A([fr] + [H.N(min(x, b - .012), max(y, .008), z) for x, y, _ in P[1:]]), q(z)
        rows += [low(6.93, C2), low(7.04, C2), low((7.04 + H.zn) / 2 + .01, C2), low(H.zn, C2)]; zn = H.zn; base = rows[-1][0]
        xs = [*(17.72 + (H.xn - 17.72) * A([.004, .03, .085, .18, .34, .56, .77, .91, .975]))]; st = []; m = 12
        for x in xs + list(range(len(C2))): # a section from the crown down to the keel of the nose, or down to the last row
            nose = not isinstance(x, int); 
            if nose: f_ = at(x); t1 = -HP
            else:
                p = base[x]; k = p[0]
                for _ in range(8): k = p[0] - lean(k) * (float(te_(zn)) - H.xt)
                f_ = at(k); zw = float(H.L.widest(min(k, 19.518))); t1 = math.atan2(zn - zw, p[1]) if p[1] > 1e-6 else -HP
            z = float(H.L.widest(min(x if nose else k, 19.518))); L = []
            for j, t in enumerate([*np.linspace(HP, 0, m // 2 + 1), *np.linspace(0, t1, m // 2 + 1)[1:]]): # one row runs along the widest line, where the underside begins with a soft crease
                if not nose and j == m: P_ = tuple(p)
                else: r = H.out(f_, z, abs(math.cos(t)) if abs(math.cos(t)) > 1e-9 else 0., math.sin(t)); zz = z + r * math.sin(t); P_ = (f_(zz), r * math.cos(t) if 0 < j and not (nose and j == m) else 0., zz)
                n = H.N(min(P_[0], float(te_(P_[2])) - .012), max(P_[1], .6 * float(H.L.half(min(P_[0], 19.518))) * min(1., max(0., (P_[0] - 18.95) / .35))), P_[2]) if j < m or nose else rows[-1][1][x]; L.append((P_, n if j or not nose else n, (P_[0], 7.33 + t * .24)))
            st.append(L)
        H.stations = st; c = part('fin', 60)
    for sd, pl, pc in zip((1, -1), ('finL', 'finR'), ('capL', 'capR')):
        uv = [A([(v * sd, -p[0]) for p in g]) for g, _, v in rows]
        for i in range(len(rows) - 1): zipper(o, *[(side(rows[k][0], sd), side(rows[k][1], sd), uv[k]) for k in (i, i + 1)], 'white', pl)
        for i in range(len(rows) - 1):
            if max(rows[a][0][-1][1] for a in (i, i + 1)) < .001: continue # it runs out sharp: nothing to close
            P = [side(rows[a][0][-1], sd) for a in (i, i + 1)]; k = [uv[i][-1], uv[i + 1][-1]]; o.quad([P[0], P[1], P[1] * [1, 0, 1], P[0] * [1, 0, 1]], [X] * 4, 'white', pl, k + k[::-1], X)
        if not cap: o.fan(side(G[-1], sd), 'white', Z, pl, uv[-1], [Z] * len(C)); continue
        e = st[0]; t = (17.7198, 0, float(H.L.widest(17.7205))) # the very tip
        for i in range(m): o.tri([side(A(q), sd) for q in (t, e[i][0], e[i + 1][0])], [-X, side(e[i][1], sd), side(e[i + 1][1], sd)], 'white', pc, [(17.7198 * sd, 7.33), *[(q[2][0] * sd, q[2][1]) for q in (e[i], e[i + 1])]], out=-X)
        for a, b in zip(st, st[1:]):
            for i in range(m):
                k = [a[i], a[i + 1], b[i + 1], b[i]]
                for t in ((0, 1, 2), (0, 2, 3)): o.tri([side(A(k[j][0]), sd) for j in t], [side(k[j][1], sd) for j in t], 'white', pc, [(k[j][2][0] * sd, k[j][2][1]) for j in t])
        e = st[-1]; o.fan([side(A(p), sd) for p, _, _ in e] + [side(A(e[-1][0]), sd) * [1, 0, 1]], 'white', X, pc, [(u[0] * sd, u[1]) for _, _, u in e] + [(e[-1][2][0] * sd, e[-1][2][1])], [X] * (m + 2))
    F.top = H; T.top = H; F.q = q; return F # q: height -> metres in the picture, also above the last rib
