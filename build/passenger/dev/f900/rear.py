# rear.py: the two side engines with their pylons, the middle engine's mouth and nozzle, tailplane, the crossing of fin and tailplane, for shape.py. The pipe of the middle engine and the fin are in tail.py.
from body import *; from surface import *; from engine import *; from skin import *; from small import *; from small import _axes as small_axes; import tail as TA
P_ = D.rows('engines.pod', 'x', 'radius', 'y', 'z')
def pods(): # the cover: circles whose middle line bends in and down; the rows go through stiff lines so that no dent of a millimetre shows in its gloss
    x = [r[0] for r in P_]; k = {n: stiff([(r[0], r[i]) for r in P_], .003, root=n == 'r', exact=(13.03, 13.13, 14.1, 16.15)) for n, i in (('r', 1), ('y', 2), ('z', 3))}; X_ = sorted({*x, 13.035, 13.065, 13.11, 13.26, 15.1, 15.9, 16.0}); return pod([(q, *(2 * [float(k['r'](q)) if q > 13.13 else float(np.interp(q, x, [r[1] for r in P_]))]), float(k['y'](q)), float(k['z'](q))) for q in X_], round0=True)
POD = pods(); GAP = TA.GAP; BEAK, STERN, BLUNT = 12.935, 16.73, .13; LIPS = 48 # sides of the three bright rings and of the nozzles
class Pylon(Surface):
    """A level plate from the body into the cover. Its front runs almost straight out from the body, level with the bright ring, with a small round nose. Behind, its flat underside goes on to a sharp edge that runs from the nozzle to the body, 0.2 m below the middle of the exhaust hole on the right, and the upper side comes down to that edge in a hollow. How thick it is follows from the place along the body, not from the share of the chord"""
    H = staticmethod(curve('12.935:.072 13.02:.092 13.15:.116 13.35:.138 13.8:.146 14.2:.148 15.4:.146 16.0:.142 16.1:.134 16.25:.104 16.4:.074 16.55:.045 16.73:.010'))
    SKIN = ((12.9, 13.5, 14, 14.5, 15, 15.5, 16, 16.5), (1.145, 1.129, 1.102, 1.058, .998, .926, .851, .780)) # how far out the body is at its height
    def P(s, q, c, top):
        r, n = s.rib(q); c = A(c); L = np.linalg.norm(r[3:6] - r[:3]); p = r[:3] + (r[3:6] - r[:3]) * c[..., None]; p[..., 2] -= .09 * np.clip((p[..., 0] - 15.75) / .98, 0, 1) ** 1.5; h = s.H(np.clip(p[..., 0] - (r[0] - BEAK) * np.clip(1 - c * L / .9, 0, 1), BEAK, STERN)); f = lambda d, w: np.sqrt(np.clip(1 - (1 - np.clip(d / w, 0, 1)) ** 2, 0, 1)); g = np.clip((np.interp(p[..., 0], s.SKIN[0], s.SKIN[1]) + .085 - r[1]) / .125, 0, 1) ** 2 * .03 * np.clip((15.9 - p[..., 0]) / .7, 0, 1) * np.clip((p[..., 0] - 13.1) / .5, 0, 1); t = (h + g) * (.06 + .94 * f(c * L, BLUNT)) * f((1 - c) * L, .03); back = np.clip((1 - c) * L / 1.15, 0, 1) ** 1.45 if top > 0 else 1.; t = t * back - (1 - back) * (t - .006 * f((1 - c) * L, .03)); return p + n * (top * t)[..., None] # g: near the body it grows into it
    def leaves(s, pod, c, top, sink=.012): # nothing to go into in front of the lip
        def f(q): p = s.P(q, c, top); x = min(p[0], pod.x1); return 1. if x < pod.x0 + .004 else math.hypot(p[1] - float(pod.y(x)), p[2] - float(pod.centre(x))) - float(pod.half(x)) + sink * min(1, (pod.x1 - x) / .05) # behind the nozzle it runs along the nozzle's rim, not into it
        a, va = 0., f(0.)
        for b in np.linspace(0, s.s[-1], 60)[1:]:
            vb = f(b)
            if va > 0 >= vb: return s._between(lambda v: -f(v), a, b)
            a, va = b, vb
        return s.s[-1]
PYL = Pylon([(x0, y, 2.871, x1, y, 2.838, .05) for y, x0, x1 in ((.55, 12.88, 16.94), (.75, 12.90, 16.735), (.98, 12.93, 16.53), (1.05, 12.948, 16.47), (1.105, 12.963, 16.42), (1.145, 12.973, 16.39), (1.185, 12.983, 16.35), (1.23, 12.993, 16.31), (1.30, 13.010, 16.22), (1.345, 13.03, 16.17), (1.37, 13.055, 16.14), (1.42, 13.13, 16.09), (1.62, 13.25, 16.00))], kind='flat')

def scoop(o, p, n, length, width, height, flow=X, mat='white', mouth='deep'): # a small intake that opens forwards: a black mouth under a hood that runs out behind
    n, f, w = small_axes(n, flow); p = A(p); a, b = p - f * length / 2 - n * .004, p + f * length / 2 - n * .004; u, v = [a + w * width / 2 * k + n * (height + .004) for k in (-.86, .86)]; c, d = [a + w * width / 2 * k for k in (-1, 1)]; e, g = [b + w * width / 2 * k for k in (-.7, .7)]
    o.quad([c, d, v, u], None, mouth, out=-f); o.quad([u, v, g, e], None, mat, out=n); o.tri([c, u, e], None, mat, out=-w); o.tri([d, v, g], None, mat, out=w)
def soot(d): return (float(np.clip(d, .004, .296)), .02) # the inside of a nozzle: pale at its edge, black a hand and a half deeper. The strip is in art.py
def gloom(o, x0): # the duct gets darker towards the fan, without steps: black from 0.4 m on. The strip is in art.py
    o.T = [(P, N, m, pl, Q) if m != 'duct' else (P, N, 'deep', pl, Q) if P[:, 0].min() - x0 > .40 else (P, N, 'white', '~gloom', np.stack([np.clip(P[:, 0] - x0, .004, .416), np.full(3, .02)], 1)) for P, N, m, pl, Q in o.T]
def nozzle(part, L, n, sd): # the rear edge of a cover: pale metal inside, that fades to black a hand and a half deep
    x = L.x1; at = lambda d, f: (x - d, float(L.y(x - d)), float(L.centre(x - d)), (float(L.half(x)) - .010) * f, (float(L.half(x)) - .010) * f); o = part('nozzle' + n, 50); T = np.radians(np.linspace(-90, 270, LIPS + 1)); R = [at(0, 1), at(.30, .955)]; P = Q = pipe(o, R, LIPS, 'cream', sd); o.T = [(p, q, 'white', '~soot', A([soot(x - v) for v in p[:, 0]])) for p, q, *_ in o.T]; a, b = side(L.P(np.full(LIPS + 1, x), T), sd), side(P[0], sd); c = side(A(at(.30, 0)[:3]), sd); w = part('disc' + n)
    for i in range(LIPS): o.quad([a[i], a[i + 1], b[i + 1], b[i]], None, 'steel', out=X); w.tri([c, side(Q[-1][i], sd), side(Q[-1][i + 1], sd)], None, 'deep', out=X)
def engines(M, B): # both side engines with pylons, and the mouth of the middle one; returns them for engines.json
    part = M.part; E = {}
    for sd in (1, -1):
        n = 'LR'[sd < 0]; e = E[sd] = Engine(part, POD, n, sd, n=LIPS)
        e.cover(13.13, must=(13.48, 14.6), tol=.005).lip(13.13, .10, .377, look='mirror', rows=2, inside=(40, 90))
        e.duct([(13.24, .377), (13.43, .387), (13.86, .387)], fan=(13.63, .386, .135), cone=[(0, .003), (.012, .045), (.05, .088), (.115, .121), (.19, .135)], cut=(.12, .16), blades=22, rpm=10500); gloom(part('duct' + n), POD.x0)
        nozzle(part, POD, n, sd)
        pylon(part, PYL, B, POD, sd=sd, cols=(0, .0015, .006, .014, .024, .038, .09, .30, .52, .68, .78, .87, .955, 1.))
        q_ = [[PYL.P(PYL.leaves(POD, c, t), c, t) for t in (1, -1)] for c in (.955, 1.)] # behind the nozzle's rim the pylon's end stands free: a wall closes it
        for a, b in zip(q_, q_[1:]): part('pylons', 40).quad([side(p, sd) for p in (a[0], b[0], b[1], a[1])], None, 'white', out=side(X * .4 + Y, sd))
        for ya, yb, h, d, look in ((1.19, 1.295, .030, .004, 'deep'),): # the small air intake in the nose of the pylon: a black slot without a frame, on the front face only
            F_ = [[(lambda p, u: (p[0] + BLUNT * (1 - math.sqrt(1 - u * u)) - d, p[1], p[2] + .009 + v))(PYL.P(PYL.at(.0, y), 0., 1), max(0., abs(v + .009) / float(PYL.H(BEAK + .02)) - .06) / .94) for v in (-h, 0, h)] for y in np.linspace(ya, yb, 4)]
            for a, b in zip(F_, F_[1:]):
                for k in (0, 1): part('small', 30).quad([side(p, sd) for p in (a[k], a[k + 1], b[k + 1], b[k])], None, look, out=side([-1, .6, 0], sd))
        blade(part('small', 30), side([14.32, 1.745, float(POD.P(14.32, -HP)[2])], sd), -Z, .10, .06, .75, .35, .012); q = lambda x, y: side([x, y, float(POD.P(x, -HP + (y - float(POD.y(x))) / float(POD.half(x)))[2]) - .004], sd); part('small', 30).quad([q(13.91, 1.75), q(14.04, 1.75), q(14.04, 1.82), q(13.91, 1.82)], None, 'deep', out=-Z) # a small white fin under the cover and ahead of it the flat black mouth of a drain
    I = Loft('12.67:4.66 12.71:4.715 12.77:4.738 13.1:4.772', '12.67:3.83 12.71:3.785 12.77:3.77 13.1:3.80', '12.67:.415 12.71:.463 12.77:.484 13.1:.49', round0=True); m = E[0] = Engine(part, I, 'M', 1, LIPS); m.lip(12.77, .10, .387, look='mirror', rows=2, inside=(40, 90)).duct([(12.86, 0, 4.243, .384, .386), (13.07, 0, 4.240, .374, .376), (13.9, 0, 4.32, .335, .345)]); gloom(part('ductM'), I.x0) # it stays 2 cm inside the pipe's skin, which is narrow on both sides below: the game shows a duct from behind too
    return E

# ---- the end of the body: two half shells round the nozzle of the middle engine. Their rear edge is a wave: it reaches farther back at the sides than above and below
SHELL = 18.70; EDGE = lambda t: 19.435 + .055 * np.cos(2 * t); SLIT = math.radians(1.75) # half the black slit above and below, where the two shells meet: 2.5 cm wide
def tail_end(M, B, S):
    n = 20; T = np.radians(np.linspace(-90, 90, n + 1)); T1 = T.copy(); T1[0] += SLIT; T1[-1] -= SLIT; o = M.part('tailend', 50); w = M.part('tailpipe', 50); c = A([19.4, 0, 2.90]); KS = (0, .3, .62, .88, 1); f = lambda rim, s, back: A([[p[0] - back, *(c[1:] + (p[1:] - c[1:]) * s)] for p in rim])
    for sd in (1, -1):
        q = np.array([[(SHELL + (e - SHELL) * k, t) for t, e in zip(T1, EDGE(T))] for k in KS]); P, N = B.P(q[..., 0], q[..., 1]), B.N(np.minimum(q[..., 0], 19.47), q[..., 1]); mid = B.mid(q[..., 0].mean(1)); pl = 'body' + 'LR'[sd < 0]
        grid(o, side(P, sd), side(mid, sd), 'white', pl, lambda p, d, i, j, sd=sd: S.uv(sd, float(q[i, j, 0]), float(q[i, j, 1])), N=side(N, sd))
        hem = [B.P(np.full(len(T), x), T) for x in (SHELL - .06, SHELL)]; hem[0] = c * [0, 1, 1] + hem[0] * [1, 0, 0] + (hem[0] - c) * [0, .985, .985] # a hem that reaches in under the skin: in the lighter shapes the two rings no longer have the same corners
        for j in range(n): h_ = [side(p, sd) for p in (hem[0][j], hem[0][j + 1], hem[1][j + 1], hem[1][j])]; o.quad(h_, None, 'white', pl, [S.uv(sd, SHELL + .02, float(T[j + k])) for k in (0, 1, 1, 0)], out=np.mean(h_, 0) - side(c, sd) * [0, 1, 1] - X * np.mean(h_, 0)[0])
        rim = P[-1]; full = B.P(EDGE(T), T); R = [rim, f(rim, .965, 0), f(full, .965, 0), f(full, .925, .30)] # a thin bright edge, pale metal inside that fades to black
        for a, b, mat in zip(R[:1] + R[2:], R[1:2] + R[3:], ('steel', 'soot')):
            for j in range(n):
                q = [side(p, sd) for p in (a[j], a[j + 1], b[j + 1], b[j])]; m = (a[j] + b[j + 1]) / 2
                if mat == 'steel': w.quad(q, None, mat, out=side(X, sd)); continue
                for t in ((0, 1, 2), (0, 2, 3)): w.tri([q[i] for i in t], None, 'white', '~soot', [soot((0, 0, .30, .30)[i]) for i in t], out=side([0, *(c - m)[1:]], sd))
        w.fan([side(p, sd) for p in R[-1]], 'deep', X)
        for j, up in ((0, -1), (-1, 1)): # the slit: two black walls that meet a hand's breadth inside
            L = P[:, j]; I = A([[p[0], 0, 2.90 + (B.P(p[0], up * HP)[2] - 2.90) * .955] for p in L]); w.fan([side(L[0], sd), I[0], L[0] * [1, 0, 1]], 'deep', X)
            for a, b, a1, b1 in zip(L, L[1:], I, I[1:]): w.quad([side(a, sd), side(b, sd), b1, a1], None, 'deep', out=side([0, -1, up], sd))

# ---- tailplane. It stands as on a parked aircraft: trimmed six degrees nose down, the elevator level with it. The numbers are those of the edges in photos from both sides, from ahead and from behind
_t = lambda y, *q: float(np.interp(y, *zip(*q)))
def _rib(y, th): return _t(y, (0, 16.20), (.2, 16.335), (.4, 16.43), (1.28, 17.09), (2.3, 17.90), (3.3, 18.69), (3.62, 18.943), (3.72, 19.025), (3.77, 19.09), (3.79, 19.16)), y, 4.57 - .0625 * (y - .16), min(20.212, 18.65 + .438 * (y - .16)), y, 4.84 - .1025 * (y - .16), th
TAIL = Surface([_rib(y, th) for y, th in ((0, .09), (.2, .09), (.4, .09), (1.28, .09), (2.3, .09), (3.3, .088), (3.62, .084), (3.72, .075), (3.77, .062), (3.79, .045))])
ELEVATOR = ((17.94, .15), (19.02, 2.3)) # the elevator's front edge, seen from above; it ends at y 2.3
# behind the fin's back edge a round white cone comes out of the crossing, half a metre long, with the clear glass of the rear lamp in its tip
BULLET = Loft('17.6:4.86 17.9:4.895 18.3:4.905 18.65:4.898 18.9:4.868 19.1:4.832 19.24:4.803', '17.6:4.74 17.9:4.675 18.3:4.628 18.65:4.622 18.9:4.658 19.1:4.704 19.24:4.737', '17.6:.05 17.9:.108 18.3:.136 18.65:.134 18.9:.104 19.1:.064 19.24:.033')
def tail(M, B, T):
    part = M.part # the edges of the plate in which the tailplane moves are lines in paint.py: plates of their own cast slivers of light
    for sd in (1, -1):
        n = 'LR'[sd < 0]; TAIL.build(part, 'tailplane', (f'tail{n}t', f'tail{n}b'), sd, edge='0:.055 3.3:.045 3.9:.04', edge_to=(TAIL.at(0, .22), 99), cols=(0, .012, .05, .25, .55, 1), q0=TAIL.at(.5, .08), tip='round')
        BULLET.shell(part('tailroot'), 'troot' + n, lambda p, d, i, j, sd=sd: (p[0] * sd, p[2]), n=10, tol=.004, sweep=(-90, 90) if sd > 0 else (90, 270), ends=False)
        o = part('small', 30); z = 6.86; X_ = 18.44 - .28 * np.cos(np.linspace(0, math.pi, 10)); y0 = [T.top.y(x, z) - .01 if T.top else float(foil((x - TA.le_(z)) / (TA.te_(z) - TA.le_(z)))[0] * 2 * TA.th_(z)) - .01 for x in X_]; y1 = [a + .001 + .165 * max(0, 1 - abs((x - 18.44) / .28) ** 2.2) ** .5 for a, x in zip(y0, X_)] # level aerials near the top of the fin: flat lenses, 15 cm out, 4 cm thick
        G = A([[(x, a, z + .021), (x, a + (b - a) * .72, z + .017), (x, b, z), (x, a + (b - a) * .72, z - .017), (x, a, z - .021)] for x, a, b in zip(X_, y0, y1)]); grid(o, side(G, sd), side(A([[x, a, z] for x, a in zip(X_, y0)]), sd), 'white', exact=True)
        dome(o, *[side(v, sd) for v in TAIL.on(17.95, 1.64, 1)[:2]], .026, .024, 'white', 10) # a small round light-coloured stud on each half
    if T.top: # the light rod in the gap over the rudder, that stands out behind it
        a = part('small', 30); h = .006; L = [(x, T.top.y(x, GAP) + (.002 if x < 18.95 else .008)) for x in (18.90, 18.99, 19.12, 19.24, 19.33)] + [(19.412, .030), (19.445, .008), (19.53, .005)]
        for sd in (1, -1):
            for p, q in zip(L, L[1:]): a.quad([(p[0], p[1] * sd, GAP - h), (q[0], q[1] * sd, GAP - h), (q[0], q[1] * sd, GAP + h), (p[0], p[1] * sd, GAP + h)], None, 'enamel', out=side(Y, sd))
        for k in (1, -1): a.quad([(L[-2][0], L[-2][1], GAP + h * k), (L[-2][0], -L[-2][1], GAP + h * k), (L[-1][0], -L[-1][1], GAP + h * k), (L[-1][0], L[-1][1], GAP + h * k)], None, 'enamel', out=Z * k)
    lathe(part('rearlamp', 40), [(-.004, .032), (.012, .030), (.028, .021), (.036, .003)], (BULLET.x1, 0, (4.803 + 4.737) / 2), X, 12, 'lens', exact=True)
