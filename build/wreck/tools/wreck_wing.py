# Wings, tailplane, fin: hollow boxes with spars, ribs and stringers, torn across; flaps, slats, spoilers, fairings.
from wreck_fuse import *
CH = 4.2 # width of the flat map across the chord
q2c = lambda q: (1 - np.cos(np.clip(q, 0, 1) * PI)) / 2
c2q = lambda c: np.arccos(1 - 2 * np.clip(c, 0, 1)) / PI
ATLAS = {'wa': (0, 612, 1200), 'wb': (0, 744, 1200), 'fin': (1212, 612, 420), 'stab': (1212, 744, 420)}

class Foil:
    def __init__(s, h, n, side=1, ax=0, atlas=('wa', 'wb'), bend=None):
        s.X, s.le, s.te, s.a, s.b = [h[n + k] for k in ('_x', '_le', '_te', '_a', '_b')]; s.side, s.ax, s.atlas, s.bend = side, ax, atlas, bend
        w = h['wx'] if 'wx' in h else s.X; s.x0, s.x1 = s.X[0], s.X[-1]
    def ends(s, x): return np.interp(x, s.X, s.le), np.interp(x, s.X, s.te)
    def face(s, x, c, f): # height of a face; f = +1 first (top, right side of the fin), -1 second
        i = np.interp(x, s.X, np.arange(len(s.X))); j = c2q(c) * 40; return map_coordinates(s.a if f > 0 else s.b, [np.ravel(i), np.ravel(j)], order=1, mode='nearest').reshape(np.shape(i))
    def __call__(s, x, c, f, out=0, along=0): # f may be -1..1: between the faces
        x, c, f = np.broadcast_arrays(np.asarray(x, float), np.asarray(c, float), np.asarray(f, float)); l, t = s.ends(x); a, b = s.face(x, c, 1), s.face(x, c, -1); k = np.sqrt(np.clip(np.minimum(c / .03, (1 - c) / .02), 0, 1)); m = (a + b) / 2; a, b = m + (a - m) * k, m + (b - m) * k; y = (a + b) / 2 + (a - b) / 2 * f + out; X = (x + along) * s.side; z = l + (t - l) * c
        xo = np.maximum(x - s.x1, 0); P = np.stack([X, y, z + xo * .5], -1) if s.ax == 0 else np.stack([y, X, z + xo * .6], -1); return P if s.bend is None else s.bend(P)
    def uv(s, x, c, f): x0, y0, w = ATLAS[s.atlas[0 if f > 0 else 1]]; return np.c_[(x0 + 2 + (w - 4) * np.clip((np.asarray(x) - s.x0) / (s.x1 - s.x0), 0, 1)) / 2048, (y0 + (.06 + .88 * np.asarray(c)) * 128) / 1024]

def wing(p, w, x0, x1, rng, t0=None, t1=None, col=(1, 1, 1), ribs=.62, dent=.03, seed=0, far=True, E=None, spars=(.16, .62), holes=()): # skins and bones between two spanwise places; t0/t1 = the end is torn
    Tw = {}; TT = [t for t in (x0 if t0 else None, x1 if t1 else None) if t is not None]
    def sag(x, v, f): # dents of the skin, which ribs and spars follow
        x, v = np.broadcast_arrays(np.asarray(x, float), np.asarray(v, float)); nr = sum(np.exp(-((x - t) / .9) ** 2) for t in TT) if TT else 0 * x; return dent * (.25 + 2.5 * nr) * noise(np.stack([x, v], -1), .9, seed + (f > 0)) * np.sin(np.clip(v / CH, 0, 1) * PI) ** .5
    for f in (1, -1):
        ends = []
        for tx, sg in ((x0 if t0 else None, -1), (x1 if t1 else None, 1)):
            ends.append(None if tx is None else Tear(tx, sg, 0, CH, 1, rng, 9, lambda v: .15 * np.sin(v * 2 + f), lambda v: .8 if .3 < v < CH - .3 else .2, loop=False))
        Tw[f] = ends
        def put(x, v, out=0):
            x, v, out = np.broadcast_arrays(np.asarray(x, float), np.asarray(v, float), np.asarray(out, float)); xb, al, dn, tilt = x, 0 * x, 0 * x, 0 * x
            for T in ends:
                if T: b = T.bend(x, v); m = np.abs(x - T.uc) < 2.2; xb = np.where(m, b[0], xb); al = np.where(m, b[1], al); dn = np.where(m, b[2], dn); tilt = np.where(m, b[3], tilt)
            c = q2c(v / CH); return w(xb, c, f, out=f * (dn + sag(x, v, f) - out * np.cos(tilt)), along=al)
        for lo in ((0, 1) if far else (0,)):
            a = ends[0].outline() if ends[0] else np.array([(x0, 0), (x0, CH)]); b = ends[1].outline() if ends[1] else np.array([(x1, 0), (x1, CH)]); d = .5 if lo else .16
            G = np.array([(x, v) for x in np.arange(x0 - 1, x1 + 1, .8 if lo else .31) for v in np.linspace(0, CH, 9 if lo else 19)] + ([] if lo else [(x, v) for T in ends if T for x in np.arange(T.uc - 1.7, T.uc + 1, .15) for v in np.linspace(0, CH, 27)])); ed = np.array([(x, v) for x in np.arange(x0 + .1, x1, .4) for v in (0, CH)]); hol = [h for ff, h in holes if ff == f] if not lo else []
            V, F = cut(np.r_[a, b[::-1]], hol, G, d); c = q2c(V[:, 1] / CH); P = put(V[:, 0], V[:, 1]); l, t = w.ends(np.clip(V[:, 0], w.x0, w.x1)); flip = (f > 0) == (w.side * (1 if w.ax == 0 else -1) > 0)
            p.add(P, F[:, ::-1] if flip else F, 'paint', col, uv=w.uv(V[:, 0], c, f), m=np.c_[V[:, 0], (t - l) * c + 40 * 0], hole=E is not None, lod=3 if lo else 1, smooth=55)
        for T in ends: # stringers under the skin
            if not T: continue
            for c in np.arange(spars[0] + .04, spars[1], .055):
                v = c2q(c) * CH; e = T.end([v])[0]; over = max(0, rng.normal(.08, .2)); u = np.arange(-1.7, e + over, .12); x = T.uc + T.sgn * u; free = np.maximum(u - e, 0); kick = rng.normal(0, .8); P = np.stack([put(x, v + a, out=o + free ** 1.5 * kick) for a, o in ((-.018, .032), (0, .060), (.018, .032))], 1); p.add(P.reshape(-1, 3), grid(len(x), 3), 'primer', PRIMER, lod=0, smooth=25)
    for i, tx in ((0, x0 if t0 else None), (1, x1 if t1 else None)):
        if tx is None: continue
        sg = (-1, 1)[i]; near = sg * -1
        for c, sp in ((spars[0], 0), (spars[1], 1)): # spar webs with flanges
            L = rng.uniform(-.1, .55); x = np.linspace(tx + near * 2.4, tx + sg * L, 14); e = np.maximum(0, sg * (x - tx) + .4); tw = rng.normal(0, .35); rows = [w(x, c + tw * .1 * e ** 2, f, along=0, out=0 if abs(f) < .9 else np.sign(f) * (sag(x, c2q(c) * CH, f) - .012)) + np.stack([0 * x, tw * .3 * e ** 2, 0 * x], -1) for f in (.96, .5, 0, -.5, -.96)]; p.add(np.stack(rows, 1).reshape(-1, 3), grid(len(x), 5), 'primer', np.array(PRIMER) * .95, lod=1, smooth=30)
        for k in range(4): # ribs
            x = tx + near * (.12 + k * ribs) + rng.normal(0, .04); c = np.linspace(.03, spars[1] + .12, 13); lean = rng.normal(0, .12) if k == 0 else 0; P = np.stack([w(np.full(13, x) + lean * f, c, f * .97, out=0 if abs(f) < .9 else f * (sag(np.full(13, x), c2q(c) * CH, f) - .012)) for f in (1, .4, -.4, -1)], 1); p.add(P.reshape(-1, 3), grid(13, 4), 'primer', np.array(PRIMER) * rng.uniform(.85, 1), lod=0 if k else 1, smooth=30)
        for _ in range(7): # pipes and wires at the break
            c = rng.uniform(.03, .72); a = w(np.array([tx + near * .8, tx + near * .3]), c, rng.uniform(-.6, .6)); d = np.array([sg * w.side, 0, 0.]) if w.ax == 0 else np.array([0, sg, 0.]); o = [a[0], a[1]]; v = d * rng.uniform(.5, 1.2) + rng.normal(0, .2, 3)
            for _ in range(rng.integers(4, 10)): v = v * .84 + rng.normal(0, .05, 3) - [0, .17, 0]; o.append(o[-1] + v * .13)
            tube(p, o, rng.choice([.005, .009, .02]), 5, caps=False, mat='dark', col=[(.85, .83, .77), (.6, .6, .6), (.7, .35, .1)][rng.integers(3)], lod=0)
    return Tw

def section(w, x, chord, t=.13, n=9): # closed little airfoil, leading edge at (0, 0): (z, y)
    c = (1 - np.cos(np.linspace(0, PI, n))) / 2; h = t * 2.6 * (np.sqrt(c) * .55 - .30 * c - .25 * c ** 3); return np.r_[np.c_[c, h], np.c_[c, -h * .45][::-1][1:-1]] * chord
def plank(p, base, sec_, n, **k): # sweep a closed section along stations base(i) -> matrix, origin
    P = []; m = len(sec_(0))
    for i in range(n): q = sec_(i); R, o = base(i); P.append(np.c_[np.zeros(m), q[:, 1], q[:, 0]] @ R.T + o)
    P = np.array(P); i, j = np.meshgrid(np.arange(n - 1), np.arange(m), indexing='ij'); a = (i * m + j).ravel(); b = (i * m + (j + 1) % m).ravel(); F = np.r_[np.c_[a, b, b + m], np.c_[a, b + m, a + m], [[0, k, k + 1] for k in range(1, m - 1)], [[(n - 1) * m, (n - 1) * m + k + 1, (n - 1) * m + k] for k in range(1, m - 1)]]
    s = np.arange(n)[:, None] * .4 + np.zeros((1, m)); c = np.r_[0, np.cumsum(np.linalg.norm(np.diff(sec_(0), axis=0), axis=1))]; p.add(P.reshape(-1, 3), F, m=np.c_[s.ravel(), np.tile(c, n)], **{'smooth': 45, **k}); return p
def flap(w, x0, x1, ang=.60, drop=.10, back=.0, chord=.24, rng=None, n=6): # a flap run out behind and below the wing
    p = Part(); xs = np.linspace(x0, x1, n); l, t = w.ends(xs); c = (t - l) * chord; o = w(xs, .80, -1) + np.stack([0 * xs, 0 * xs - drop, 0 * xs + back], -1); wob = np.zeros(n) if rng is None else rng.normal(0, .05, n)
    plank(p, lambda i: (rot('x', ang + wob[i]), o[i]), lambda i: section(w, xs[i], c[i]), n, mat='paint', col=(.80, .82, .83), lod=2); return p
def slat(w, x0, x1, fwd=.22, down=.10, tilt=.30, n=5): # curved leading edge shell pushed forward
    p = Part(); xs = np.linspace(x0, x1, n); cs = [(.10, 1), (.05, 1), (.02, 1), (0, 0), (.02, -1), (.045, -1)]; rows = []
    for c, f in cs: rows.append(w(xs, np.full(n, c), np.full(n, f)))
    P = np.stack(rows, 1); o = P[:, 3:4]; P = (P - o) @ rot('x', tilt).T + o + [0, -down, -fwd]; m = len(cs); inner = P + [0, 0, .02]; F = grid(n, m, flip=w.side < 0); s = np.arange(n)[:, None] * .5 + np.zeros((1, m)); mm = np.c_[s.ravel(), np.tile(np.arange(m) * .08, n)]
    p.add(P.reshape(-1, 3), F, 'alu', (.72, .73, .74), m=mm, lod=2, smooth=60); p.add((P[:, [0, 5]]).reshape(-1, 3), grid(n, 2), 'primer', PRIMER, lod=1); return p
def spoiler(w, x0, x1, up=.8, c0=.625, c1=.77): # panel hinged at its front edge, with the dark bay beneath
    p = Part(); xs = np.linspace(x0 + .02, x1 - .02, 3); A = w(xs, c0, 1, out=.012); B = w(xs, c1, 1, out=.012); C_ = (B - A) @ rot('x', -up).T; s = np.array([1, .99, .99]); q = np.stack([A, A + C_, A + C_ + [0, -.018, 0], A + [0, -.035, 0]], 1); F = grid(3, 4, flip=w.side > 0); p.add(q.reshape(-1, 3), F, 'comp', (.68, .70, .71), lod=2, smooth=20); e = [[0, 1, 2], [0, 2, 3], [8, 10, 9], [8, 11, 10]]; p.add(q.reshape(-1, 3), e, 'comp', (.66, .60, .45), lod=1)
    p.add(np.stack([w(xs, c0 + .005, 1, out=.004), w(xs, c1 - .005, 1, out=.004)], 1).reshape(-1, 3), grid(3, 2, flip=w.side < 0), 'primer', np.array(PRIMER) * .45, lod=1); x = xs[1:2]; a, b = w(x, .68, 1)[0], (A + C_ * .45)[1]; tube(p, [a, b], .02, 5, mat='steel', col=(.6, .6, .6), lod=0); return p
def canoe(L=2.3, r=.17, crush=0, seed=0): # flap track fairing, origin at its middle top
    p = Part(); t = np.linspace(0, 1, 11); prof = np.c_[t * L - L / 2, r * np.sin(np.clip(t, .004, .996) * PI) ** .62 * (1 - .25 * t)]; f = lambda P: np.stack([P[..., 0] * .85, np.minimum(P[..., 1] * 1.7, .02) - .02 + crush * noise(P, .4, seed), P[..., 2]], -1)
    lathe(p, prof, 12, squash=f, mat='comp', col=(.80, .81, .81), lod=1); return p
