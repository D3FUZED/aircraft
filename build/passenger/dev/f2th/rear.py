# rear.py: engines and their pylons, tail, for shape.py
from lifting import *; from engine import *; from skin import *; from small import *; import small as sm
P_ = D.rows('engines.pod', 'x', 'radius', 'y', 'z')
def pods(): # the cover: circles whose middle line bends in and down; the rows go through stiff lines so that no dent of a millimetre shows in its gloss
    x = [r[0] for r in P_]; k = {n: stiff([(r[0], r[i]) for r in P_], .0025, root=n == 'r', exact=(13.145, 13.279, 14.3)) for n, i in (('r', 1), ('y', 2), ('z', 3))}; X_ = sorted({*x, 13.15, 13.18, 13.24, 13.36, 16.75, 16.89}); L = pod([(q, *(2 * [float(k['r'](q)) if q > 13.2 else float(np.interp(q, x, [r[1] for r in P_]))] if q < 16.87 else [.3045] * 2), float(k['y'](min(q, 16.86))) - (.001 if q > 16.87 else 0), float(k['z'](min(q, 16.86)))) for q in X_], round0=True)
    sag = PchipInterpolator([10, 13.16, 13.5, 14.1, 14.6, 20], [0, 0, .030, .030, 0, 0]); L.bottom = lambda x, f=L.bottom: f(x) - sag(x); return L # its belly hangs 3 cm lower between x 13.3 and 14.3 (N34PC from both sides)
POD = pods()
# the nozzle's edge is not one flat ring: above and below, at the ends of the two reverser doors, it reaches x 16.89, at the sides only 16.66 (two photos agree within 1 cm; the dossier has the flat ring)
EXIT, SIDE, BEND = 16.89, 16.66, 15.9
def mouth(T): a = np.abs(np.degrees(np.arcsin(np.clip(np.sin(T), -1, 1)))); k = np.clip((a - 33) / 57, 0, 1) ** 1.35; low = np.where(np.cos(T) > 0, SIDE, SIDE + .06); return low + (EXIT - low) * k # x of the edge in the direction T; the inner side, where the pylon ends, a little less deep
YEND = 1.246 # where the rear end of the pylon stops, beside the edge of the nozzle
class Pylon(Surface):
    """A beam from the body to the cover, 0.33 m thick. Its front edge leaves the body at x 13.0, runs back and reaches the cover only behind the bright ring, at x 13.47; its rear edge is sharp and straight and stands square to the body at x 16.97, from the body to the edge of the nozzle, where the beam ends in a face of its own"""
    up_, low_ = [PchipInterpolator(*zip(*t)) for t in (((0, .001), (.004, .016), (.013, .027), (.040, .040), (.10, .056), (.25, .083), (.60, .122), (1.2, .160), (9, .162)), ((0, .001), (.004, .017), (.013, .030), (.040, .052), (.10, .086), (.25, .132), (.60, .157), (1.2, .165), (9, .165)))] # metres above and below the middle, over the metres behind the front edge: the edge has a radius of 3 to 4 cm
    def P(s, q, c, top):
        r, n = s.rib(q); L = np.linalg.norm(r[3:6] - r[:3]); c = A(c); b = np.clip((1 - c) / .27, 0, 1); t = (s.up_ if top > 0 else s.low_)(c * L) * np.sin(b * math.pi / 2) ** .9 + .001; return r[:3] + (r[3:6] - r[:3]) * c[..., None] + n * (top * t)[..., None]
    def leaves(s, pod, c, top, sink=.012): # where it goes into the cover; behind the edge of the nozzle there is nothing to go into, there it ends at YEND
        def f(q): p = s.P(q, c, top); x = p[0]; return 1. if x < pod.x0 + .004 else math.hypot(p[1] - float(pod.y(x)), p[2] - float(pod.centre(x))) - float(pod.r(min(x, pod.x1), math.atan2(p[2] - float(pod.centre(x)), p[1] - float(pod.y(x))))) + (sink if x < 16.2 else .006)
        end = s.at(c, YEND)
        if s.P(end, c, top)[0] > 16.725: return end
        a, va = 0., f(0.)
        for b in np.linspace(0, s.s[-1], 60)[1:]:
            vb = f(b)
            if va > 0 >= vb: return s._between(lambda v: -f(v), a, b)
            a, va = b, vb
        return s.s[-1]
PYL = Pylon([(x0, y, z, 16.97, y, z1, .33 / (16.97 - x0)) for y, x0, z, z1 in ((.40, 11.95, 2.838, 2.735), (.80, 12.50, 2.838, 2.745), (.965, 12.985, 2.838, 2.765), (1.13, 13.47, 2.838, 2.785), (1.25, 13.72, 2.838, 2.80), (1.62, 14.10, 2.838, 2.81))], kind='flat')
BLACKHOLE = [(.085, .16), (.16, .16), (.16, .085)] # a corner of the drawing `plug` that is only black. 22 pixels wide: what is smaller than 8 gets the colour of its neighbours when the picture is put together, here white
class Jet(Engine):
    def _lean(s, P):
        P = A(P).copy(); x = P[..., 0]; x0 = s.L.x0
        if x.min() < x0 + .5: k = np.clip(1 - (x - x0) / .5, 0, 1) ** 1.5; P[..., 0] = x - .022 * k * np.clip((float(s.L.centre(x0)) - P[..., 2]) / .5, 0, 1) # the lower half of the lip stands 2 cm further forward
        if x.max() <= BEND: return P
        T = np.arctan2(P[..., 2] - s.L.centre(np.clip(x, s.L.x0, s.L.x1)), P[..., 1] - s.L.y(np.clip(x, s.L.x0, s.L.x1))); q = np.where(x > BEND, BEND + (x - BEND) * (mouth(T) - BEND) / (EXIT - BEND), x); return s.L.P(q, T)
    def mouth_(s): # its edge, 1.2 cm wide; inside all black, and deep in it a round flat plug with rings. Black walls that one sees at a flat angle shine in the sun, so they take the light as if they looked straight out
        L, T = s.L, s.T; x = mouth(T); O = L.P(x, T); mid = lambda x: np.stack([x, L.y(x), L.centre(x)], -1); I = O + unit(mid(x) - O) * .015; e = 15.10; c = A([e, float(L.y(e)), float(L.centre(e))]); o = s.parts('nozzle' + s.name, 50); n_ = unit(mid(x) - I) * .52 + X * .854; S_ = lambda P: side(P, s.sd)
        for i in range(s.n): o.quad(S_([O[i], O[i + 1], I[i + 1], I[i]]), None, 'dull', out=X); o.tri(S_([c, I[i], I[i + 1]]), S_([unit(n_[i] + n_[i + 1]), n_[i], n_[i + 1]]), 'white', 'plug', BLACKHOLE, X)
        p = s.parts('cone' + s.name); at = A([16.20, float(L.y(16.2)), float(L.centre(16.2))]); t = np.linspace(0, 2 * math.pi, 15); PL = [(.16, 0., 1.), (.115, .070, .80), (-.20, .1235, .30)]; ring = lambda j, k: at + A([PL[j][0], math.cos(t[k]) * PL[j][1], math.sin(t[k]) * PL[j][1]]); look_ = lambda j, k: S_(A([PL[j][2], math.cos(t[k]) * math.sqrt(1 - PL[j][2] ** 2), math.sin(t[k]) * math.sqrt(1 - PL[j][2] ** 2)])); uv_ = lambda j, k: (math.cos(t[k]) * PL[j][1], math.sin(t[k]) * PL[j][1]) # the plug: a blunt cone, not a flat plate
        for i in range(14):
            p.tri(S_([ring(0, i), ring(1, i), ring(1, i + 1)]), [look_(0, i), look_(1, i), look_(1, i + 1)], 'white', 'plug', [uv_(0, i), uv_(1, i), uv_(1, i + 1)], X); p.quad(S_([ring(1, i), ring(1, i + 1), ring(2, i + 1), ring(2, i)]), [look_(1, i), look_(1, i + 1), look_(2, i + 1), look_(2, i)], 'white', 'plug', [uv_(1, i), uv_(1, i + 1), uv_(2, i + 1), uv_(2, i)], S_(A([.5, math.cos(t[i]), math.sin(t[i])])))
        return s

SIDES = 32 # corners round a pod
FAN = (13.73, 2.935) # x and height of the fan: on the axis of the lip, 0.585 m behind it (two photos: 4 cm and 1.5 cm)
def engines(M, B): # both engines with pylons; returns them for engines.json
    part = M.part; E = {}; xf, zf = FAN; yf = float(POD.y(xf))
    for sd in (1, -1):
        n = 'LR'[sd < 0]; e = E[sd] = Jet(part, POD, n, sd, n=SIDES)
        e.cover(13.279, tol=.016, must=(15.88, 16.60)).lip(13.279, .10, .412, look='mirror', rows=3, turns=(36, 90))
        e.duct([(xf + .01, yf, zf, .404, .404), (13.95, float(POD.y(13.95)), zf - .004, .40, .40)], fan=(xf, .402, .1375), cone=[(0, .003), (.02, .056), (.19, .1375)], cut=(.12, .16), blades=21, rpm=10600, look='dark')
        for q in ('fan', 'spinner'): part(q + n).T = [(P, N, 'dull', 'fan', A(P)[:, 1:] * [sd, 1] - [yf, zf]) for P, N, *_ in part(q + n).T] # blades and screws are drawn; the game puts its own turning ones there
        e.mouth_(); o = part('nozzlelugs' + n, 30)
        for a in (38, 100, 151, -13): q = math.radians(a); c = POD.P(float(mouth(q)) - .012, q); r = A([0, math.cos(q), math.sin(q)]); box(o, side(c, sd), .018, .008, .015, 'dark', [X, side(r, sd), side(np.cross(X, r), sd)], skip='-y' if sd > 0 else '-y') # small black fittings on the edge, at the ends of the doors of the reverser
        cols = (0, .0012, .0034, .010, .026, .065, .16, .50, .76, .922, 1.); G = pylon(part, PYL, B, POD, sd=sd, cols=cols)[-1]; k = len(cols); o = part('pylons') # G: its outer end, over the top to the front edge and back below
        T_, U_ = G[:k][::-1], G[k - 1:]; q1 = PYL.at(.9, YEND)
        for j in range(k - 1):
            if min(T_[j][0], T_[j + 1][0]) > 16.6: P = [T_[j], T_[j + 1], U_[j + 1], U_[j]]; o.quad(P, None, 'white', f'pylon{n}t', [(q1 * sd, -p[0]) for p in P], side([0, 1, 0], sd))
        sm.wick(part('small'), side((16.95, YEND - .01, float(PYL.P(q1, 1., 1)[2])), sd), length=.10) # one small wick at its rear corner
        z = float(POD.P(14.43, POD.under(14.43, .18))[2]); blade(part('small'), side([14.43, 1.90, z], sd), -Z, .11, .115, .7, .75, .012) # drain
    o = part('small'); tube(o, [(16.66, 1.735, 2.580), (16.775, 1.735, 2.578)], .0105, 'chrome', 5); tube(o, [(16.665, 1.625, 2.508), (16.735, 1.625, 2.501)], .0095, 'chrome', 5); lathe(o, [(-.012, .032), (.020, .029), (.034, .003)], (16.645, 1.612, 2.522), -Z, 7, 'dark') # two drain pipes and a small black shoe under the left nozzle (seen on an LX)
    return E

def drop(o, p, n, length, width, height, mat='white', mouth=None, front=.30, rows=(0, .05, .16, .32, .55, .80, 1.), flow=X, back=None, turn=(0, 30, 60, 90, 120, 150, 180)): # half a drop on a skin: feet, scoops, stubs. mouth: its front end is cut off and shows this colour; back: the same for its rear end, with the share of the length where it is cut
    n = unit(n); f = unit(A(flow) - n * (A(flow) @ n)); w = np.cross(n, f); k = A([q for q in rows if q <= (back[0] if back else 1)]); h = np.where(k < front, np.sqrt(np.clip(1 - (1 - k / front) ** 2, 0, 1)) if not mouth else 1., (1 - (np.clip(k - front, 0, 1) / (1 - front)) ** 1.7)); h = np.maximum(h, .03); a = np.radians(turn); p = A(p) - f * length * .5 - n * .006
    G = np.array([[p + f * length * q + w * math.cos(t) * width / 2 * v ** .8 + n * (math.sin(t) * height * v + .002) for t in a] for q, v in zip(k, h)]); grid(o, G, np.array([p + f * length * q - n * .02 for q in k]), mat)
    if mouth: o.fan(G[0], mouth, -f)
    if back: o.fan(G[-1], back[1], f)

HINGE = lambda y: 17.88 + (y - .24) * .6196 # x of the elevator's hinge line: it runs from (17.88, y 0.24) through (19.02, y 2.08); the elevator ends at y 2.35, where a cut runs straight back to the rear edge (one photo from above, one from below)
def elevator(o, sd, s): # the gap round the elevator: a dark strip of 7 mm that lies 3 mm on the tailplane, above (s 1) or below
    def on(x, y): # on the flat faces between the two last rows of corners
        a, b = .56, 1.
        for _ in range(30): k = (a + b) / 2; q = TAIL.at(k, y); u, v = TAIL.P(q, .56, s), TAIL.P(q, 1., s); p = u + (v - u) * (k - .56) / .44; a, b = (k, b) if p[0] < x else (a, k)
        return p, unit(np.cross(v - u, Y) * s * (1 if np.cross(v - u, Y)[2] > 0 else -1))
    for L in ([(HINGE(y), y) for y in (.195, .42, 2., 2.35)], [(HINGE(2.35) - .003, 2.35), (19.70, 2.35)]):
        G = [on(*v) for v in L]
        for (p, n), (e, m) in zip(G, G[1:]): w = unit(np.cross(n, e - p)) * .0035; o.quad(side(A([p + w + n * .003, p - w + n * .003, e - w + m * .003, e + w + m * .003]), sd), None, 'dark', out=side(n, sd))
def tail(M, B):
    part = M.part
    for sd in (1, -1):
        n = 'LR'[sd < 0]; TAIL.build(part, 'tailplane', (f'tail{n}t', f'tail{n}b'), sd, edge='0:.075 3.3:.055 3.9:.05', edge_to=(TAIL.at(0, .22), 99), cols=(0, .012, .05, .22, .56, 1), q0=TAIL.at(.5, .10), tip='flat', step=9)
        for s in (1, -1): elevator(part('elevatorgap', 40), sd, s)
    FIN.build(part, 'fin', ('finL', 'finR'), 1, cols=(0, .008, .03, .10, .28, .62, 1), tip='flat')
    for sd in (1, -1): roots(part('tailroot', 42), sd)
    if CAP == 'fat':
        xs = A([17.7122, 17.728, 17.775, 17.87, 18.03, 18.19, 18.36, 18.90, 19.30, 19.56]); G = A([cap(x) for x in xs]); c = np.array([(x, 0, 6.93) for x in xs]); c = np.repeat(c[:, None], G.shape[1], 1); c[:, :, 0] = G[:, :, 0]; c[:, -3:, 2] = G[:, -3:, 2]
        for sd, h in ((1, 'L'), (-1, 'R')): grid(part('fincap', 60), side(G, sd), side(c, sd), 'white', 'fincap' + h, lambda p, d, i, j, f=sd: (p[0] * f, p[2]))
        e = G[-1]; [part('fincap').quad([side(e[i], -1), e[i], e[i + 1], side(e[i + 1], -1)], None, 'white', 'fincapL', [(q[0], q[2]) for q in (e[i], e[i], e[i + 1], e[i + 1])], X) for i in range(len(e) - 1)]; part('fincap').quad([side(G[0][i], v) for i, v in ((2, 1), (2, -1), (6, -1), (6, 1))], None, 'white', 'fincapL', [(q[0], q[2]) for q in (G[0][2], G[0][2], G[0][6], G[0][6])], -X)
        for sd in (1, -1): # two small dark fittings on the fin's front edge under it
            for z in (6.590, 6.500): p, m = FIN.on(float(FIN.P(FIN.at(0, z, 2), 0, 1)[0]) + .035, z, sd, 2); box(part('small'), p, .015, .006, .008, 'dark', skip='-y' if sd > 0 else '+y')
    x = 19.185; lathe(part('rearlamp'), [(0, .034), (.030, .029), (.05, .003)], (x, 0, 4.267), X, 8, 'lens', exact=True)
    # the air intake in the foot of the fin: a bright ring that stands on the roof, dark inside, and behind it a collar that is the fin's own skin: a few millimetres outside it, it runs into it all along one smooth seam
    o = part('finmouth', 50); at = A([14.77, 0, 3.606]); lk, pl, uv = looks('metal'); lathe(o, [(.078, .0855), (.012, .085), (0, .078), (.012, .070)], at, X, 12, lk, exact=True, place=pl, uv=uv); lathe(o, [(.012, .070), (.07, .062)], at, X, 12, 'dark', hollow=True); disc(o, at + X * .068, .064, -X, 'dark', 12)
    xs = (14.847, 14.93, 15.06, 15.24, 15.46); share = (0, .18, .52, .88, 1.); off = (0, .004, .005, .003, -.006); zs = lambda x: [B.z_top(x) - .02, 3.545, 3.600, 3.640, 3.670, 3.688, 3.704]; ring = lambda z: max(.030, math.sqrt(max(0, .0855 ** 2 - (z - 3.606) ** 2))) if z < 3.606 else math.sqrt(max(0, .0855 ** 2 - (z - 3.606) ** 2)); fin = lambda x, z: float(FIN.on(max(x, float(FE(max(z, 3.70))) + .002), max(z, 2.97), 1, 2)[0][1]); G = []
    for x, k, d in zip(xs, share, off): G.append([(x, (ring(z) if j < 6 else 0) * (1 - k) + (fin(x, z) + d) * k if k else (ring(z) if j < 5 else ring(3.688) * .5 if j == 5 else 0.), z if k or j < 6 else 3.6915) for j, z in enumerate(zs(x))])
    G = A(G); G[1:, -1, 1] = [max(.004, fin(x, 3.704) - .008) for x in xs[1:]]; mid = np.array([(x, 0, 3.60) for x in xs])
    N_ = directions(G, np.repeat((mid * [1, 0, 1])[:, None], 7, 1) * [1, 1, 0] + G * [0, 0, 1])[0][2]; N_ = np.array([[unit(N_[i, j] * (1 - k) ** 2 + FIN.on(max(x, float(FE(max(z, 3.70))) + .02), max(z, 2.97), 1, 2)[1] * (1 - (1 - k) ** 2)) for j, z in enumerate(zs(x))] for i, (x, k) in enumerate(zip(xs, share))]) # to the rear it takes the light like the fin
    for sd, n in ((1, 'L'), (-1, 'R')): grid(o, side(G, sd), mid, 'white', 'fin' + n, lambda p, d, i, j, f=sd: (FIN.at(.1, max(p[2], 2.97), 2) * f, -p[0]), N=side(N_, sd))
    o.fan([*G[0], *side(G[0], -1)[::-1]], 'pale', -X)
    # level aerial plates near the top of the fin, swept, each on a flat foot like a drop
    for sd in (1, -1):
        w = float(FIN.on(18.45, 6.405, 1, 2)[0][1]); L = [(18.31, w - .02), (18.60, w - .02), (18.67, .212), (18.44, .212)]; o = part('small'); slab(o, [(x, y * sd, 6.415) for x, y in L], .016, Z, 'white'); p, m = FIN.on(18.46, 6.407, sd, 2); drop(o, p, m, .34, .055, .020, rows=(0, .14, .42, 1.), turn=(0, 45, 90, 135, 180))
    # the bare metal end of the tail, 0.145 m long: the exhaust of the auxiliary power unit: a thin wall, black inside right to its edge
    x0, x1, r1 = B.x1, 19.490, .132; T = np.linspace(-math.pi, math.pi, 25); C = lambda x, r, T=T: np.array([(x, r * math.cos(t), 2.892 + r * math.sin(t)) for t in T]); G = np.array([B.P(np.full(25, x0), T), C(x1, r1)]); o = part('tailcone', 60); mid = A([(x0, 0, 2.874), (x1, 0, 2.892)]); grid(o, G, mid, 'metal', 'cone', lambda p, n, i, j: (float(T[j]) / math.pi * .5, i * .16), close=True) # polished, with its rows of rivets: drawn
    a, b = C(x1, r1), C(x1, r1 - .006); m = A([x1, 0, 2.892]); n_ = np.array([unit((m - v) * [0, 1, 1]) * .52 + X * .854 for v in b])
    for i in range(len(T) - 1): o.quad([a[i], a[i + 1], b[i + 1], b[i]], None, 'steel', out=X); o.tri([(18.95, 0, 2.888), b[i], b[i + 1]], [unit(n_[i] + n_[i + 1]), n_[i], n_[i + 1]], 'white', 'plug', BLACKHOLE, X)
    # a small scoop on the left of the tail cone, its dark mouth to the front
    p, m = B.on(17.86, 3.07); lathe(o2 := part('small'), [(0, .036), (.05, .037), (.19, .006)], p + m * .024, X, 8, 'white'); disc(o2, p + m * .024 + X * .003, .035, -X, 'dark', 8)
