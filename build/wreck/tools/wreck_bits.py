# Loose things: seats and about forty kinds of debris, each with the ways it can lie on the ground.
from wreck_cabin import *
from wreck_wing import *
from wreck_engine import *
from scipy.spatial import ConvexHull
BLUE = (.215, .265, .355); SHELL = (.40, .42, .45)

def pillow(p, c, s, R=None, e=.35, n=(7, 5), **k): # soft box
    a, b = np.meshgrid(np.linspace(-PI, PI, n[0] * 2 - 1), np.linspace(-PI / 2, PI / 2, n[1]), indexing='ij'); q = lambda v: np.sign(v) * np.abs(v) ** e; P = np.stack([q(np.cos(b)) * q(np.cos(a)), q(np.sin(b)), q(np.cos(b)) * q(np.sin(a))], -1).reshape(-1, 3) * np.asarray(s) / 2; P = P if R is None else P @ R.T
    p.add(P + c, grid(n[0] * 2 - 1, n[1], flip=True), **{'smooth': 50, **k}); return p
def seat(n=3, rng=None, bent=0, missing=False): # a row of n seats facing -z, feet at y = 0, middle at x = 0
    p = Part(); W = .485; L = n * W
    for i in range(n):
        x = (i - (n - 1) / 2) * W; rec = .16 + (rng.uniform(-.3, .25) if bent else 0); R = rot('x', rec) # recline
        if not (missing and i == n - 1): pillow(p, (x, .425, -.02), (W - .035, .13, .46), rot('x', .06), mat='fabric', col=BLUE, lod=1)
        B = np.array([x, .42, .20]); up = lambda y, z=0: B + R @ np.array([0, y, z]); pillow(p, up(.33), (W - .04, .60, .10), R, mat='fabric', col=BLUE, lod=1); pillow(p, up(.70, -.01), (W - .10, .20, .085), R, mat='fabric', col=(.60, .62, .63), lod=1); box(p, up(.36, .060), (W - .06, .66, .03), R=R, mat='lining', col=SHELL, lod=0); box(p, up(.30, .085), (W - .10, .26, .018), R=R, mat='lining', col=(.50, .52, .54), lod=0); box(p, up(.10, .085), (W - .14, .16, .025), R=R, mat='fabric', col=(.12, .14, .18), lod=0)
    for i in range(n + 1): x = (i - n / 2) * W; box(p, (x, .60, .02), (.045, .045, .40), mat='dark', col=(.12, .125, .13), lod=1); box(p, (x, .50, .16), (.03, .20, .06), mat='comp', col=SHELL, lod=0)
    for z in (-.18, .14): tube(p, [(-L / 2, .33, z), (L / 2, .33, z)], .022, 6, mat='alu', col=(.62, .63, .64), lod=0)
    for x in (-L * .30, L * .30): tube(p, [(x, .33, -.20), (x, .10, -.24), (x, .015, -.26)], .02, 5, mat='alu', col=(.6, .61, .62), lod=0); tube(p, [(x, .33, .15), (x, .015, .30)], .02, 5, mat='alu', col=(.6, .61, .62), lod=0); box(p, (x, .015, .02), (.05, .03, .62), mat='alu', col=(.55, .56, .57), lod=1)
    if bent: s = int(rng.integers(999)); p.warp(lambda P: P + (np.stack([noise(P, .7, s + i) for i in range(3)], -1)) * bent * np.clip(P[:, 1:2] * 1.5, 0, 1))
    return p
def seat_bare(n=3): # what fire leaves: thin metal
    p = Part(); W = .485; L = n * W; c = (.30, .295, .28)
    for z in (-.18, .14): tube(p, [(-L / 2, .33, z), (0, .31, z), (L / 2, .33, z)], .02, 5, mat='steel', col=c, lod=1)
    for i in range(n + 1): x = (i - n / 2) * W; tube(p, [(x, .33, -.2), (x, .36, .2), (x + .02, .80, .28), (x + .03, 1.08, .36)], .016, 4, mat='steel', col=c, lod=1)
    for i in range(n): x = (i - n / 2) * W; tube(p, [(x + .02, .80, .28), (x + W, .76, .29)], .01, 4, mat='steel', col=c, lod=0); tube(p, [(x + .03, 1.06, .36), (x + W + .02, 1.04, .37)], .012, 4, mat='steel', col=c, lod=0); box(p, (x + W / 2, .35, 0), (W - .05, .006, .36), mat='steel', col=(.24, .235, .22), lod=0)
    for x in (-L * .30, L * .30): tube(p, [(x, .33, -.20), (x, .015, -.26)], .02, 4, mat='steel', col=c, lod=0); tube(p, [(x, .33, .15), (x, .015, .30)], .02, 4, mat='steel', col=c, lod=0)
    for b in p.b: b['E'][:] = .68
    return p

def panel(fu, z0, z1, t0, t1, rng, tear=.05, curl=0, crease=.0, win=False, ribs=True, uvs=True, seed=0, lod=1, col=(1, 1, 1)): # skin torn out of the hull with what was riveted to it; centred on itself
    p = Part(); o = np.array([(z0, t0 * RA), (z1, t0 * RA), (z1, t1 * RA), (z0, t1 * RA)]); o = ragged(o, .07, tear, rng); c = np.array([(z0 + z1) / 2, (t0 + t1) / 2 * RA]); hs = []
    if win:
        for z, t in fu.win[1 if t0 > 0 else -1]:
            h = rrect(z, t * RA, .235, .34, .085)
            if inside(o, h).all(): hs.append(h)
    G = np.array([(z, a) for z in np.arange(z0, z1, .15) for a in np.arange(t0 * RA, t1 * RA, .13)]); v, f = cut(o, hs, G, .15); w, h = z1 - z0, (t1 - t0) * RA; ang = rng.uniform(0, PI); ax = np.array([np.cos(ang), np.sin(ang)]); off = rng.uniform(-.2, .2) * min(w, h)
    def shape(z, a, n=0): # bend about a line, then crumple
        P = fu.h(z, np.asarray(a) / RA, n); mid = fu.h(c[0], c[1] / RA, 0); th = c[1] / RA; P = (P - mid) @ rot('z', th).T; q = np.stack([z, a], -1) - c; s = q @ ax - off
        if curl: r = .30; d = np.maximum(s, 0); fi = np.minimum(d / r, abs(curl)); rest = np.maximum(d - r * abs(curl), 0); al = r * np.sin(fi) + rest * np.cos(fi) - d; up = (r * (1 - np.cos(fi)) + rest * np.sin(fi)) * np.sign(curl); P = P + np.stack([al * ax[1], up, al * ax[0]], -1)
        k = np.stack([z, a, 0 * z], -1); return P + np.stack([0 * z, crease * (noise(k, .55, seed) + .5 * np.abs(noise(k, .28, seed + 1))), 0 * z], -1)
    p.add(shape(v[:, 0], v[:, 1]), f, 'paint', col, uv=fu.uv(v[:, 0], v[:, 1] / RA) if uvs else None, m=fu.met(v[:, 0], v[:, 1]), lod=lod, smooth=45)
    if ribs:
        for k in range(int((z0 - fu.f0) / PITCH), int((z1 - fu.f0) / PITCH) + 1):
            z = fu.f0 + k * PITCH
            if not z0 + .05 < z < z1 - .02: continue
            a = np.linspace(t0 * RA - rng.uniform(-.1, .25), t1 * RA + rng.uniform(-.1, .25), max(4, int(h / .2))); zz = np.full(len(a), z); P = np.stack([shape(zz + dz, a, dn) for dz, dn in ((.028, .008), (0, .008), (0, .09), (.03, .09))], 1); p.add(P.reshape(-1, 3), grid(len(a), 4), 'primer', np.array(PRIMER) * rng.uniform(.9, 1.05), lod=1, smooth=25)
        for j in range(int(np.ceil(t0 * RA / SG)), int(t1 * RA / SG) + 1):
            z = np.arange(z0 - rng.uniform(-.1, .4), z1 + rng.uniform(-.1, .4), .16); P = np.stack([shape(z, np.full(len(z), j * SG + da), dn) for da, dn in ((-.02, .003), (-.011, .028), (.011, .028), (.02, .003))], 1); p.add(P.reshape(-1, 3), grid(len(z), 4), 'primer', PRIMER, lod=0, smooth=25)
    return p
def board(w, h, rng, mat='lining', col=CREAM, back=(.47, .40, .30), t=.012, tear=.05, crease=.01, seed=0, holes=(), top=None): # sandwich panel with a paper honeycomb edge
    p = Part(); o = ragged(np.array([(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2)]), .07, tear, rng); G = np.array([(x, y) for x in np.arange(-w / 2, w / 2, .2) for y in np.arange(-h / 2, h / 2, .2)]); v, f = cut(o, holes, G, .15); y = crease * noise(np.c_[v, 0 * v[:, :1]], .5, seed); P = np.c_[v[:, 0], y, v[:, 1]]; p.add(P + [0, t / 2, 0], f[:, ::-1], top or mat, col, m=v, lod=1); p.add(P - [0, t / 2, 0], f, mat, back, m=v, lod=1)
    n = len(o); i = np.arange(n); j = (i + 1) % n; yo = crease * noise(np.c_[o, 0 * o[:, :1]], .5, seed); E = np.r_[np.c_[o[:, 0], yo + t / 2, o[:, 1]], np.c_[o[:, 0], yo - t / 2, o[:, 1]]]; p.add(E, np.r_[np.c_[i, j, j + n], np.c_[i, j + n, i + n]], 'wool', back, lod=0, smooth=20); return p
def cloth(q, mat, col, s=1): p = Part(); p.add(q['P'] * s, q['F'], mat, col, m=q['m'], smooth=70, lod=1); return p

def rests(P, k=3, up=False): # stable ways to lie: hull facets under the centre of gravity
    h = ConvexHull(P); c = P.mean(0); n = h.equations[:, :3]; A = np.zeros(len(n)); T = P[h.simplices]; ar = np.linalg.norm(np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]), axis=1) / 2; out = []; done = np.zeros(len(n), bool)
    for i in np.argsort(-ar):
        if done[i] or (up and n[i, 1] > -.8): continue
        g = n @ n[i] > .996; done |= g; V = np.unique(h.simplices[g].ravel()); N = unit((n[g] * ar[g, None]).sum(0)); u = unit(np.cross(N, [.3, .9, .2])); w = np.cross(N, u); q = np.c_[(P[V] - c) @ u, (P[V] - c) @ w]
        try: H = ConvexHull(q); d = -H.equations[:, 2].max()  # how far inside the footprint the centre is
        except Exception: continue
        if d < 0: continue
        height = max(.02, -(h.equations[g, 3].mean() + c @ N)); out.append((d / height * ar[g].sum(), N))
    out.sort(key=lambda x: -x[0]); r = []
    for s, N in out[:k] or [(1, np.array([0, -1., 0]))]: # turn N to point down
        v = np.cross(N, [0, -1, 0]); w = 1 + N @ np.array([0, -1, 0]); q = np.array([1, 0, 0, 0.]) if w < 1e-6 else np.r_[v, w]; q /= np.linalg.norm(q); r.append([round(float(x), 5) for x in q])
    V = P[np.unique(h.simplices)]; d = np.array([[np.cos(a) * np.sqrt(1 - z * z), z, np.sin(a) * np.sqrt(1 - z * z)] for z in (-1, -.8, -.4, 0, .4, .8, 1) for a in np.arange(0, 2 * PI, PI / 5)]); ii = np.unique((V @ d.T).argmax(0)); return r, [[round(float(x), 3) for x in v] for v in V[ii]]

def nose_doors(p): # the nose gear took what was left of its two doors along: one leaf torn off in front and buckled, a scrap of the other. Origin as in the gear: (0, 1, -15.4)
    r = np.random.default_rng(91); p.b = [b for b in p.b if np.ptp(b['P'][:, 2]) < 1.6]; PX = lambda u, v, x0, y0: np.c_[(x0 + 3 + u * 324) / 2048, (y0 + 3 + v * 104) / 1024] # the painted map: tools/wreck_tex.py
    for sd, z0, z1, h, bend, a0 in ((1, -.98, .15, .44, .62, .16), (-1, -.30, .13, .31, .5, -.5)): # side, front, rear, height, buckle, how far it has swung out
        o = ragged(np.array([(z0, 0), (z1, 0), (z1, h), (z0 + (.17 if sd > 0 else .05), h)]), .05, .022, r, keep=lambda q: np.clip((z0 + .30 - q[:, 0]) * 6, .04 if sd > 0 else .5, 1)); G = np.array([(z, a) for z in np.arange(z0, z1, .06) for a in np.arange(0, h, .055)]); v, f = cut(o, [], G, .05); piv = z0 + (z1 - z0) * .42
        def sh(z, a, n=0): # along, down from the hinge, depth inwards -> metres
            z, a = np.asarray(z, float), np.asarray(a, float); d = np.maximum(piv - z - (a - h / 2) * .35, 0); k = np.minimum(d / .22, 1); x = .05 * (a / .44) ** 2 * -1 + bend * d * k * .9 + .010 * noise(np.stack([z, a, 0 * z], -1), .19, 5) + .035 * np.maximum(0, a / h - .8) * np.sin(z * 9) - n; zz = z + d * k * .16
            P = np.stack([x, -a, zz], -1) @ rot('z', a0 * sd).T; return P * [sd, 1, 1] + [sd * .43, .47, 0]
        tx = lambda q: np.clip((q[:, 0] + 1.6) / 1.76, 0, 1); fl = f if sd > 0 else f[:, ::-1]; p.add(sh(v[:, 0], v[:, 1]), fl[:, ::-1], 'paint', (1, 1, 1), uv=PX(tx(v), v[:, 1] / .44, 0, 890), m=np.c_[v[:, 0] * .9 + 2, v[:, 1] + .13], lod=1, smooth=50)
        p.add(sh(v[:, 0], v[:, 1], .026), fl, 'comp', (1, 1, 1), uv=PX(tx(v), v[:, 1] / .44, 334, 890), m=v, lod=1, smooth=50); n = len(o); i = np.arange(n); j = (i + 1) % n; e = np.r_[np.c_[i, j, j + n], np.c_[i, j + n, i + n]]; p.add(np.r_[sh(o[:, 0], o[:, 1]), sh(o[:, 0], o[:, 1], .026)], e if sd > 0 else e[:, ::-1], 'alu', (.60, .60, .57), lod=1, smooth=20)
        for z in np.arange(z1 - .09, z0 + .1, -.235): a = np.linspace(.05, h - .05, 6); P = np.stack([sh(np.full(6, z + dz), a, dn) for dz, dn in ((-.034, .025), (-.024, .052), (.024, .052), (.034, .025))], 1); p.add(P.reshape(-1, 3), grid(6, 4), 'comp', (.74, .75, .73), lod=1, smooth=25) # pressed stiffeners inside
        q = np.linspace(z0 + .25, z1 - .01, 9); tube(p, sh(q, np.full(9, h - .004), .013), .014, 5, mat='rubber', col=(.07, .07, .07), lod=0); tube(p, sh(np.full(5, z1 + .004), np.linspace(.01, h, 5), .013), .014, 5, mat='rubber', col=(.07, .07, .07), lod=0) # seal
        for z in ((-.52, -.02) if sd > 0 else (-.02,)): # goose-neck hinge arms with their lugs, torn out of the well
            A = sh([z], [.07], .05)[0]; B = sh([z], [.21], .05)[0]; T = [B, (A + B) / 2 + [-sd * .02, 0, 0], A + [-sd * .015, 0, 0], A + [-sd * .02, .10, 0], A + [sd * .035, .20, .01], A + [sd * .10, .235, .02]]; tube(p, T, [.014, .020, .022, .021, .020, .018], 6, mat='steel', col=(.70, .71, .70), lod=1); lathe(p, [(-.022, .014), (-.022, .038), (.022, .038), (.022, .014)], 12, t=T[-1], mat='steel', col=(.52, .52, .51), lod=1)
            box(p, sh([z], [.14], .036)[0], (.02, .22, .10), mat='comp', col=(.70, .71, .69), lod=0); [lathe(p, [(-.006, .001), (-.006, .009), (.006, .009), (.006, .001)], 6, R=rot('y', PI / 2), t=sh([z + dz], [a], .052)[0], mat='steel', col=(.4, .4, .4), lod=0) for dz in (-.034, .034) for a in (.06, .13, .20)]
        A = sh([z1 - .30], [h * .55], .04)[0]; tube(p, [A, A * [.55, 1, 1] + [0, .05, .02], [sd * .075, .24, .02]], .013, 6, mat='steel', col=(.66, .67, .66), lod=1); lathe(p, [(-.02, .004), (-.02, .026), (.02, .026), (.02, .004)], 8, t=A, mat='steel', col=(.5, .5, .5), lod=0) # the rod that pulled it shut
    return p
def mound(): # earth and turf pushed up in front of something that slides over grass: a ridge along z, 7 m long, steep towards -x where the hull lies against it
    p = Part(); r = np.random.default_rng(92); z = np.linspace(-3.6, 3.6, 49); u = np.linspace(-1, 1, 19); Z, U = np.meshgrid(z, u, indexing='ij'); X = U * .95 + .16 * np.sin(Z * 1.3) + .12 * noise(np.stack([Z, 0 * Z, 0 * Z], -1), 1.1, 3); q = np.stack([X, Z, 0 * X], -1); H = .56 * (1 - (Z / 3.6) ** 4) * np.clip(1 - np.abs(U + .15) ** 1.5, 0, 1) * (.75 + .45 * noise(q, 1.2, 4)); H = H + (.13 * noise(q, .34, 5) + .07 * noise(q, .15, 6)) * np.clip((1 - np.abs(U)) * 3, 0, 1); H = np.where((np.abs(U) > .99) | (np.abs(Z) > 3.55), -.10, H - .02)
    g = noise(q, .5, 7) + .8 * U; col = np.where((g > .55)[..., None], np.array([.325, .34, .262]), np.array([.335, .288, .245])) * (.85 + .30 * noise(q, .2, 8))[..., None]; p.add(np.stack([X, H, Z], -1).reshape(-1, 3), grid(49, 19), 'wool', col.reshape(-1, 3), m=np.c_[X.ravel(), Z.ravel()], lod=2, smooth=70)
    for i in range(46): # turf and clods, some with the grass up, some upside down
        s = r.uniform(.05, .17) * (1.5 if i % 7 == 0 else 1); a, b = r.uniform(-3.4, 3.4), np.clip(r.normal(.25, .55), -.8, 1.5); k = np.interp(b, [-.95, -.15, .95], [.15, .5, .0]); y = max(0, k * (1 - (a / 3.6) ** 4)) + s * .25; t = Part(); lathe(t, [(-1, .02), (-.75, .75), (0, 1), (.5, .85), (.62, .02)], 7, R=rot('x', -PI / 2), mat='wool', col=(.315, .272, .235), lod=0, smooth=50); lathe(t, [(.52, .86), (.70, .70), (.76, .02)], 7, R=rot('x', -PI / 2), mat='wool', col=(.325, .345, .255), lod=0, smooth=50)
        for o in t.b: o['m'] = o['m'] * s * 1.6 # the grain keeps its size
        R = euler(r.uniform(0, 6), r.normal(0, .7), r.normal(0, .7) + (PI if i % 5 == 0 else 0)); p.join(t.warp(lambda P: ((P * [1, .55, 1]) * (1 + .3 * noise(P, .8, i)[:, None]) * s) @ R.T + [b, y, a]))
    return p

def all_bits(fu, foils, cl, work):
    r = np.random.default_rng(77); B = {}; Q = lambda n: dict(P=cl[n + '_P'], F=cl[n + '_F'], m=cl[n + '_m']); F = 1.45
    B['seat3'] = seat(3); B['seat3bent'] = seat(3, r, .16, True); B['seat1'] = seat(1, r, .05); B['seatBare'] = seat_bare()
    B['skinA'] = panel(fu, 5, 6.3, -1.0, -.45, r, .06, .9, .05, seed=1); B['skinB'] = panel(fu, 7.0, 9.1, -1.65, -.95, r, .07, 0, .07, True, seed=2); B['skinC'] = panel(fu, -8, -7.45, .4, .66, r, .05, 1.7, .03, ribs=False, seed=3); B['skinD'] = panel(fu, -7, -5.1, .5, .69, r, .05, 1.3, .05, ribs=False, seed=4); B['skinE'] = panel(fu, 8, 9.2, .3, .9, r, .09, -1.9, .13, ribs=False, seed=5); B['skinF'] = panel(fu, 2.5, 3.0, .4, .75, r, .06, -.7, .04, seed=6); B['hullPart'] = panel(fu, -8.4, -5.9, .95, 2.0, r, .09, .5, .09, True, seed=7)
    p = Part(); a = np.linspace(0, .85, 10); P = np.stack([np.c_[(1.88 - dn) * np.sin(a) + .10 * np.sin(a * 6), (1.88 - dn) * np.cos(a), dz + .12 * np.sin(a * 4)] for dz, dn in ((.03, 0), (0, 0), (0, .095), (.03, .095))], 1); p.add(P.reshape(-1, 3), grid(10, 4), 'primer', PRIMER, lod=1, smooth=25); B['frame'] = p
    p = Part(); z = np.linspace(0, 1.8, 12); ribbon(p, np.c_[.12 * np.sin(z * 2.4), .10 * z ** 2 * .4, z], [(-.028, 0), (-.013, .03), (.013, .03), (.028, 0)], normal=np.tile([0, 1, 0], (12, 1)), mat='primer', col=PRIMER, lod=1); B['stringer'] = p
    p = board(1.15, 1.0, r, col=CARPET, back=(.62, .55, .38), t=.022, tear=.09, top='fabric'); box(p, (-.1, -.08, .1), (1.5, .13, .008), mat='primer', col=PRIMER, lod=1); box(p, (-.1, -.145, .1), (1.5, .008, .05), mat='primer', col=PRIMER, lod=1); box(p, (.3, .02, 0), (.04, .025, 1.5), mat='alu', col=(.7, .7, .7), lod=1); B['floor'] = p
    p = board(1.05, 1.35, r, crease=.03, tear=.04, holes=[rrect(-.26, .25, .25, .35, .09), rrect(.25, .25, .25, .35, .09)]); B['wall'] = p; B['ceiling'] = board(1.5, .85, r, col=(.90, .90, .87), crease=.05, tear=.05, seed=3); B['shard'] = board(.42, .30, r, tear=.08, seed=4); B['shard2'] = board(.70, .22, r, tear=.06, col=(.80, .80, .77), seed=5)
    p = overhead_bin(r, True); p.move(t=(-1.15, -4.42, 0)); B['bin'] = p; p = board(.9, .32, r, col=(.60, .61, .62), tear=.02, t=.05); [lathe(p, [(0, .001), (0, .035), (.02, .03)], 9, R=rot('x', PI / 2), t=(x, .03, 0), mat='glass', col=(.05, .05, .06), lod=0) for x in (-.3, -.15, 0)]; [tube(p, [(x, -.02, 0), (x + r.uniform(-.1, .1), -.03, .25), (x + r.uniform(-.2, .2), -.03, .5)], .005, 3, mat='rubber', col=(.8, .8, .78), lod=0) or pillow(p, (x + .05, -.02, .56), (.07, .06, .09), mat='rubber', col=(.86, .66, .06), n=(4, 4), lod=0) for x in (-.25, .05, .3)]; B['masks'] = p
    R = foils['R']; mid = lambda q: q.move(t=-(q.bounds()[0] + q.bounds()[1]) / 2)
    B['flap'] = mid(flap(R, 6.2, 9.4, .1, rng=r)); q = flap(R, 2.3, 3.7, .1, chord=.2, rng=r); s_ = 7; q.warp(lambda P: P + [0, 1, 0] * (.18 * noise(P * [1, 0, 1], .8, s_))[:, None]); B['flap2'] = mid(q); B['slat'] = mid(slat(R, 6.4, 8.9)); B['spoiler'] = mid(spoiler(R, 7, 8.2, .02)); B['canoe'] = canoe(2.2, .17, .05, 3)
    p = Part(); G = np.array([(x, y) for x in np.arange(0, 1.9, .2) for y in np.arange(0, 1, .2)]); o = ragged(np.array([(0, 0), (1.9, .1), (1.75, .95), (.1, .9)]), .1, .02, r); v, f = cut(o, [], G, .2); y = lambda v: .12 * np.sin(v[:, 1] * 2.2) + .05 * noise(np.c_[v, v[:, :1] * 0], .6, 3); p.add(np.c_[v[:, 0], y(v), v[:, 1]], f[:, ::-1], 'comp', (.88, .885, .885), m=v, lod=1); [ribbon(p, np.c_[np.full(6, x), y(np.c_[np.full(6, x), np.linspace(.1, .85, 6)]) - .01, np.linspace(.1, .85, 6)], [(-.01, 0), (-.01, -.06), (.02, -.06)], normal=np.tile([0, 1, 0], (6, 1)), mat='primer', col=PRIMER, lod=0) for x in (.3, .8, 1.3, 1.7)]; tube(p, [(.8, -.05, .5), (1.0, -.35, .6), (1.1, -.42, .9)], .025, 6, mat='steel', col=(.65, .65, .66), lod=1); B['gearDoor'] = mid(p)
    B['cowl'] = mid(shell(Part(), -.3, .95, .2, 2.6, r, .03, dent=.09, seed=9)); B['reverser'] = mid(shell(Part(), .9, 1.95, .2, 2.2, r, .07, dent=.10, seed=12)); q = Part(); inlet(q, r, .15); 
    q.warp(lambda P: P); q2 = Part()
    for b in q.b: # half of the bare lip
        c = b['P'][b['F']].mean(1); k = np.arctan2(c[:, 0], c[:, 1]); b['F'] = b['F'][(k > -.6 + .12 * noise(c, .25, 2)) & (k < 1.9 + .12 * noise(c, .25, 3))]
    B['lip'] = mid(q); p = Part(); lathe(p, [(-.46, .004), (-.42, .05), (-.30, .125), (-.12, .205), (.12, .23), (.12, .20), (-.1, .18)], 18, mat='comp', col=(.055, .055, .06), lod=1); t = np.linspace(0, 4.2, 20); rr = .035 + .034 * t; zz = np.interp(rr, [.004, .05, .125, .205, .23], [-.46, -.42, -.30, -.12, .12]) - .006; p.add(np.stack([np.c_[(rr - .015) * np.sin(t), (rr - .015) * np.cos(t), zz - .004], np.c_[(rr + .015) * np.sin(t), (rr + .015) * np.cos(t), zz + .01]], 1).reshape(-1, 3), grid(20, 2), 'comp', (.85, .85, .85), lod=1, smooth=80); B['spinner'] = p
    p = Part(); k = np.linspace(0, .56, 7); tw = np.linspace(.35, 1.05, 7); P = [(k[i], np.sin(tw[i]) * c * (.17 + .1 * k[i] / .56) + (.02 if j == 1 else 0) + .10 * (k[i] / .56) ** 3, np.cos(tw[i]) * c * (.17 + .1 * k[i] / .56)) for i in range(7) for j, c in enumerate((-.5, 0, .5))]; p.add(P, grid(7, 3), 'steel', (.62, .63, .65), lod=1, smooth=60); box(p, (-.05, 0, 0), (.09, .05, .14), mat='steel', col=(.5, .5, .5), lod=0); B['blade'] = p
    g = Gear(work); w = g.take((3.1, -1, -1), (3.6, 1.2, 1), org=(3.34, .57, .39)); B['wheel'] = w; B['nosewheel'] = g.take((.12, .1, -16), (.4, 1.0, -15), org=(.25, .59, -15.4))
    p = Part(); a = np.linspace(0, 2.0, 13); P = np.stack([np.c_[np.full(13, x) + .05 * np.sin(a * 3), (.55 + dr) * np.cos(a), (.55 + dr) * np.sin(a)] for x, dr in ((-.19, -.07), (-.15, 0), (.15, 0), (.19, -.07))], 1); p.add(P.reshape(-1, 3), grid(13, 4), 'rubber', (.085, .085, .088), lod=1, smooth=40); [tube(p, [(x, .5 * np.cos(2) * .9, .5 * np.sin(2)), (x + .02, .3 * np.cos(2.3), .5 * np.sin(2.2))], .006, 3, mat='steel', col=(.4, .4, .4), lod=0) for x in np.linspace(-.15, .15, 6)]; B['tyre'] = p
    p = Part(); box(p, (0, .53, 0), (.30, .86, .80), mat='alu', col=(.66, .67, .69), lod=1); box(p, (0, .985, 0), (.32, .05, .84), mat='comp', col=(.42, .44, .47), lod=1); [box(p, (0, y, .408), (.27, .012, .012), mat='dark', col=(.2, .2, .2), lod=0) for y in (.28, .46, .64, .82)]; box(p, (0, .53, .412), (.27, .78, .012), mat='alu', col=(.60, .62, .64), lod=1); box(p, (0, .90, .43), (.16, .025, .03), mat='dark', col=(.6, .08, .06), lod=0); [lathe(p, [(-.015, .001), (-.015, .05), (.015, .05), (.015, .001)], 9, R=rot('y', PI / 2), t=(x, .05, z), mat='rubber', col=(.1, .1, .1), lod=0) for x in (-.11, .11) for z in (-.3, .3)]; p.warp(lambda P: P + .02 * np.stack([noise(P, .4, 4 + i) for i in range(3)], -1)); B['trolley'] = p.move(t=(0, -.5, 0))
    for i in range(4): B[f'quilt{i}'] = cloth(Q(f'fall{i}'), 'foil', [(.76, .76, .72), (.80, .75, .60), (.70, .71, .70), (.82, .80, .70)][i])
    p = Part(); t = np.linspace(0, 1.25, 9); tube(p, np.c_[.05 * np.sin(t * 3), .04 * np.cos(t * 4), t], .075 * (1 - .45 * np.abs(noise(np.c_[t, t * 0, t * 0], .35, 3))), 9, caps=False, mat='foil', col=(.72, .72, .70), lod=1); B['duct'] = p; p = Part(); t = np.linspace(0, 5, 46); tube(p, np.c_[.28 * np.sin(t) + .1 * t, .03 + .02 * np.sin(t * 3), .22 * np.cos(t * 1.1)], .034 + .006 * (np.arange(46) % 2), 7, caps=False, mat='foil', col=(.62, .62, .60), lod=1); B['hose'] = p
    p = Part(); lathe(p, [(-.36, .003), (-.35, .06), (-.31, .085), (.22, .085), (.29, .05), (.31, .025), (.36, .025), (.36, .003)], 14, mat='comp', col=(.12, .36, .17), lod=1); lathe(p, [(.30, .032), (.40, .032), (.40, .003)], 8, mat='steel', col=(.62, .55, .3), lod=0); lathe(p, [(.10, .0865), (.16, .0865)], 14, mat='comp', col=(.82, .82, .80), lod=0); B['oxygen'] = p
    p = Part(); cc = [(.86, .84, .78), (.80, .42, .10), (.18, .28, .55), (.8, .78, .7), (.25, .25, .25)]
    for i in range(9): t = np.linspace(0, 1, 16); a = r.uniform(0, 6) + t * r.uniform(1, 5); q = np.c_[np.cos(a) * (.15 + .4 * t) + r.normal(0, .06), .015 + .05 * np.abs(np.sin(t * 9 + i)) + .012 * i * (1 - t), np.sin(a) * (.12 + .3 * t) + r.normal(0, .06)]; tube(p, q, r.choice([.006, .009, .014]), 4, caps=False, mat='dark', col=cc[i % 5], lod=1 if i < 4 else 0)
    B['wires'] = p; p = Part(); o = rrect(0, 0, .33, .44, .11, 4); q = rrect(0, 0, .22, .32, .08, 4); n = len(o); i = np.arange(n); j = (i + 1) % n; p.add(np.r_[np.c_[o[:, 0], 0 * i, o[:, 1]], np.c_[q[:, 0], 0 * i + .035, q[:, 1]], np.c_[o[:, 0], 0 * i - .015, o[:, 1]]], np.r_[np.c_[i, j + n, j], np.c_[i, i + n, j + n], np.c_[i, j, j + 2 * n], np.c_[i, j + 2 * n, i + 2 * n]], 'alu', (.66, .67, .66), lod=1, smooth=25); p.add(np.c_[q[:, 0], 0 * i + .02, q[:, 1]], [[0, k + 1, k] for k in range(1, n - 1)], 'glass', (.10, .12, .13), lod=1); B['window'] = p
    p = Part(); q = Q('fall1'); p.add(q['P'] * [1.5, 1.4, 1.3], q['F'], 'comp', (.70, .69, .62), m=q['m'], smooth=70, lod=1); tt = np.linspace(0, 3.6, 16); tube(p, np.c_[.55 * np.cos(tt) + .2, .12 + .05 * np.sin(tt * 3), .5 * np.sin(tt) - .1], .115 * (1 - .5 * np.abs(noise(np.c_[tt, 0 * tt, 0 * tt], .8, 5))), 9, mat='comp', col=(.74, .73, .66), lod=1); pillow(p, (-.25, .13, .1), (.5, .26, .75), mat='comp', col=(.36, .37, .36), lod=1); lathe(p, [(-.25, .002), (-.24, .06), (.2, .06), (.25, .002)], 10, t=(-.2, .30, .1), mat='steel', col=(.55, .56, .56), lod=0); B['slide'] = p
    for i in range(2): B[f'vest{i}'] = cloth(Q(f'vest{i}'), 'fabric', (.88, .70, .05), .85)
    p = Part(); tube(p, [(0, 0, 0), (0, .02, .55)], .045, 8, mat='steel', col=(.68, .69, .70), lod=1); tube(p, [(0, .02, .5), (.01, .02, 1.0)], .022, 7, mat='alu', col=(.78, .78, .78), lod=1); tube(p, [(.04, .04, .1), (.12, .10, -.1), (.10, .05, -.35), (.2, .02, -.5)], .010, 4, mat='dark', col=(.12, .12, .12), lod=0); box(p, (0, .02, 1.02), (.07, .05, .07), mat='steel', col=(.5, .5, .5), lod=0); B['actuator'] = p
    for k in ('skinA', 'skinB', 'skinD', 'skinE', 'hullPart', 'wall', 'ceiling', 'flap', 'cowl'): 
        for b in B[k].b: b['E'] = np.clip(.62 + .45 * noise(b['P'], .8, 21), .1, .92)[:, None]
    for k in B:
        if k in ('seat3', 'seat3bent', 'seat1'): 
            for b in B[k].b: b['E'] = np.clip(.62 + .2 * (b['P'][:, 1:2] - .5), .3, .8)
        else:
            for b in B[k].b: b['E'] = np.maximum(b['E'], .45)
    return B
