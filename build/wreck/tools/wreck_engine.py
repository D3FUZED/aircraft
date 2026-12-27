# Engine (CFM56 size), landing gear. Engine axis along z, inlet towards -z, origin at the fan's middle.
from wreck_fuse import *
NAC = (1650, 612, 390, 260)
nuv = lambda t, a: np.c_[(NAC[0] + 3 + (NAC[2] - 6) * np.clip(t, 0, 1)) / 2048, (NAC[1] + 2 + (NAC[3] - 4) * (np.asarray(a) % 1.0001)) / 1024]
oval = lambda P: np.stack([P[..., 0] * 1.04, np.where(P[..., 1] < -.55, -.55 + (P[..., 1] + .55) * .72, P[..., 1]), P[..., 2]], -1) # the 737's flat-bottomed inlet
COWL = np.array([(-1.25, .98), (-1.10, 1.04), (-.8, 1.075), (-.3, 1.09), (.3, 1.075), (.9, 1.02), (1.5, .93), (1.95, .86)])

def shell(p, z0, z1, a0, a1, rng, tear=0, n=None, lod=1, inner=(.62, .60, .52), dent=.02, seed=0, dr=0): # piece of the outer cowl, in flat map (z, angle)
    R0 = 1.05; o = np.array([(z0, a0 * R0), (z1, a0 * R0), (z1, a1 * R0), (z0, a1 * R0)]); o = ragged(o, .08, tear, rng) if tear else o; G = np.array([(z, a) for z in np.arange(z0, z1, .22) for a in np.arange(a0 * R0, a1 * R0, .17)]); v, f = cut(o, [], G, .2); a = v[:, 1] / R0; r = np.interp(v[:, 0], COWL[:, 0], COWL[:, 1]) + dr
    P = oval(np.stack([r * np.sin(a), r * np.cos(a), v[:, 0]], -1)); N = np.stack([np.sin(a), np.cos(a), 0 * a], -1); P += N * (dent * noise(np.c_[v, v[:, :1] * 0], .5, seed))[:, None]; p.add(P, f, 'comp', uv=nuv((v[:, 0] + 1.55) / 3.5, a / (2 * PI)), m=np.c_[v[:, 0], v[:, 1]], lod=lod, smooth=50, S=.0)
    P2 = P - N * .035; p.add(P2, f[:, ::-1], 'comp', inner, m=np.c_[v[:, 0], v[:, 1]], lod=1, smooth=50); return p

def fan(rng, broken=.3): # 24 wide blades, spinner with a white comma, stator vanes behind
    p = Part(); ph = np.linspace(0, 2 * PI, 25)[:-1]
    for i, a in enumerate(ph):
        cutr = rng.uniform(.42, .72) if rng.random() < broken else .775; r = np.linspace(.21, cutr, 6); tw = np.linspace(.35, 1.02, 6); ch = np.linspace(.17, .27, 6) * (1 if cutr > .77 else 1); bendz = (rng.uniform(-.10, .12) if rng.random() < broken * 1.4 else 0) * ((r - .21) / .56) ** 2; rag = np.zeros((6, 3)); 
        if cutr < .77: rag[-1] = rng.uniform(-.05, .05, 3)
        P = []
        for k in range(6):
            for j, c in enumerate((-.5, 0, .5)): x = np.sin(tw[k]) * c * ch[k] * 1.0 + (.018 if j == 1 else 0); z = np.cos(tw[k]) * c * ch[k] + bendz[k]; rr = r[k] + rag[k, j]; P.append((rr * np.sin(a) + x * np.cos(a), rr * np.cos(a) - x * np.sin(a), z))
        p.add(P, grid(6, 3), 'steel', np.array((.60, .61, .63)) * rng.uniform(.88, 1.1), lod=1 if i % 1 == 0 else 0, smooth=60)
    lathe(p, [(-.46, .004), (-.42, .05), (-.30, .125), (-.12, .205), (.12, .23)], 20, mat='comp', col=(.055, .055, .06), lod=2); t = np.linspace(0, 4.2, 22); r = .035 + .034 * t; z = np.interp(r, [.004, .05, .125, .205, .23], [-.46, -.42, -.30, -.12, .12]) - .006; w = .012 + .006 * np.sin(t / 4.2 * PI); ta = 1.2 + t
    p.add(np.stack([np.c_[(r - w) * np.sin(ta), (r - w) * np.cos(ta), z - .004], np.c_[(r + w) * np.sin(ta), (r + w) * np.cos(ta), z + .010]], 1).reshape(-1, 3), grid(22, 2), 'comp', (.85, .85, .85), lod=0, smooth=80)
    for a in np.linspace(0, 2 * PI, 31)[:-1]: p.add([(r * np.sin(a) + x * np.cos(a), r * np.cos(a) - x * np.sin(a), z) for r in (.42, .80) for x, z in ((.0, .32), (.05, .55))], [[0, 1, 3], [0, 3, 2]], 'alu', (.45, .45, .46), lod=0)
    lathe(p, [(.30, .24), (.30, .80)], 24, mat='dark', col=(.03, .03, .03), lod=2); return p

def core(rng, full=True): # compressor and turbine cases with pipes, harness, gearbox
    p = Part(); st = [(.30, .43), (.45, .47), (.62, .40), (.95, .36), (.98, .40), (1.02, .36), (1.25, .37), (1.28, .43), (1.36, .43), (1.40, .39), (1.62, .41), (1.66, .47), (1.95, .50), (2.00, .53), (2.05, .53), (2.10, .46)]
    lathe(p, st, 22, mat='steel', col=(.46, .44, .41), lod=1, smooth=28); lathe(p, [(2.05, .46), (2.45, .44), (2.72, .40), (2.72, .385), (2.40, .42), (2.05, .43)], 22, mat='steel', col=(.42, .39, .36), lod=1, smooth=30); lathe(p, [(2.0, .40), (2.45, .36), (2.85, .23), (3.12, .05), (3.14, .004)], 18, mat='steel', col=(.44, .40, .36), lod=1)
    for z in (.45, .98, 1.28, 1.66, 2.0): lathe(p, [(z - .012, .46 if z != .98 else .41), (z - .012, .555 if z == 2 else .505 if z in (.45, 1.66) else .465), (z + .012, .555 if z == 2 else .505 if z in (.45, 1.66) else .465), (z + .012, .46 if z != .98 else .41)], 24, mat='steel', col=(.52, .50, .47), lod=0, smooth=20)
    box(p, (.0, -.52, .78), (.62, .20, .42), mat='alu', col=(.50, .51, .50), lod=1); 
    for x, z, r, l in ((-.22, .52, .10, .26), (.22, .55, .085, .22), (.0, .50, .07, .2), (-.24, 1.05, .09, .25), (.2, 1.05, .11, .28)): lathe(p, [(-l / 2, .002), (-l / 2, r), (l / 2, r), (l / 2, .002)], 10, t=(x, -.55, z), mat='alu', col=(.42, .43, .42), lod=0, smooth=30)
    r_ = lambda z: np.interp(z, [q[0] for q in st], [q[1] for q in st])
    for i in range(20): # pipes hug the case
        a = rng.uniform(0, 2 * PI); z = np.linspace(rng.uniform(.4, .9), rng.uniform(1.2, 1.95), 10); aa = a + np.cumsum(rng.normal(0, .13, 10)); r = r_(z) + rng.uniform(.045, .085); tube(p, np.c_[r * np.sin(aa), r * np.cos(aa), z], rng.choice([.010, .014, .02, .032]), 5, mat='steel', col=[(.62, .60, .56), (.50, .47, .42), (.20, .20, .21), (.70, .69, .66)][rng.integers(4)], lod=0)
    for i in range(5): z = rng.uniform(.6, 1.9); a = np.linspace(0, rng.uniform(2, 5), 14) + rng.uniform(0, 6); r = r_(np.full(14, z)) + .07; tube(p, np.c_[r * np.sin(a), r * np.cos(a), np.full(14, z)], rng.choice([.012, .025]), 5, mat='steel', col=(.55, .53, .49), lod=0)
    return p

def inlet(p, rng, crush=0, ang=2 * PI, mud=.0): # bare metal lip, barrel; crush pushes the lower half in
    f = lambda P: oval(P) + np.stack([0 * P[..., 0], crush * .85 * np.clip(-P[..., 1] - .15, 0, 1) ** 1.2 * (1 + .25 * noise(P, .3, 4)), crush * .35 * np.clip(-P[..., 1], 0, 1) * (P[..., 2] < -.7) * (1 + .5 * noise(P, .25, 5))], -1)
    lathe(p, [(-1.25, .985), (-1.42, .955), (-1.53, .905), (-1.55, .865), (-1.50, .825), (-1.36, .795)], 40, squash=f, mat='alu', col=(.70, .71, .72), lod=1, smooth=70); lathe(p, [(-1.36, .795), (-1.05, .775), (-.6, .785), (-.15, .795), (.35, .80)], 32, squash=f, mat='comp', col=(.44, .45, .46), lod=1, smooth=60)
    lathe(p, [(z, r) for z, r in COWL[:4]], 40, squash=f, mat='comp', uvf=lambda t, a: nuv(.085 + t * .24, a), lod=1, smooth=60); return p

def engine_loose(rng): # torn off: fan open to the sky, inlet gone, one fan cowl hanging open, core with its pipes, pylon stub
    p = Part(); p.join(fan(rng, .35)); p.join(core(rng)); lathe(p, [(-.34, .80), (-.34, .84), (-.28, .87), (-.26, .84), (.18, .85), (.20, .89), (.26, .89), (.28, .85), (.62, .83), (.62, .79), (-.34, .79)], 34, mat='alu', col=(.52, .53, .52), lod=1, smooth=30); lathe(p, [(-.34, .79), (.35, .80)], 30, mat='comp', col=(.30, .30, .31), lod=1)
    a = np.linspace(-2.2, 1.4, 14); P = []
    for t in a: r = .84 + rng.uniform(0, .03); l = rng.uniform(.05, .45); P += [(r * np.sin(t), r * np.cos(t), -.32), (r * np.sin(t) * 1.02, r * np.cos(t) * 1.02, -.34 - l * .6), (r * np.sin(t) * (1.02 + rng.normal(0, .10)), r * np.cos(t) * (1.02 + rng.normal(0, .1)), -.34 - l)]
    p.add(P, grid(14, 3), 'comp', (.66, .66, .62), lod=1, smooth=20) # rag of the inlet barrel
    q = shell(Part(), -.25, .95, .15, 2.55, rng, .03, dent=.05, seed=3); piv = np.array([.12, 1.02, 0]); q.warp(lambda P: (P - piv) @ rot('z', .85).T + piv); p.join(q)
    q = shell(Part(), .85, 1.85, -2.5, -.3, rng, .06, dent=.08, seed=5); p.join(q); lathe(p, [(.55, .52), (.9, .50), (1.3, .52), (1.6, .56)], 18, a0=2.2, a1=4.6, mat='comp', col=(.55, .52, .42), lod=1, smooth=40)
    box(p, (0, .62, 1.35), (.24, .42, 1.1), mat='primer', col=(.55, .58, .44), lod=1); box(p, (.02, .90, 1.25), (.20, .22, .7), R=rot('x', .2), mat='steel', col=(.5, .5, .5), lod=1)
    for i in range(9): x0 = np.array([rng.uniform(-.2, .2), .9, rng.uniform(.9, 1.7)]); o = [x0]; v = rng.normal(0, .5, 3) + [0, .8, .2]
    for i in range(10):
        o = [np.array([rng.uniform(-.15, .15), .8, rng.uniform(.9, 1.7)])]; v = np.array([rng.normal(0, .5), 1.1, rng.normal(0, .5)])
        for _ in range(8): v = v * .85 + rng.normal(0, .05, 3) - [0, .22, 0]; o.append(o[-1] + v * .1)
        tube(p, o, rng.choice([.006, .010, .016]), 4, caps=False, mat='dark', col=[(.85, .83, .77), (.55, .53, .5), (.7, .35, .1)][rng.integers(3)], lod=0)
    for b in p.b: b['S'] = np.maximum(b['S'], .30 * (noise(b['P'], .7, 11) > .1)[:, None])
    return p

def engine_wing(rng): # still under the wing: inlet lip pushed in below, right cowl torn open
    p = Part(); p.join(fan(rng, .5)); p.join(core(rng)); inlet(p, rng, .62); shell(p, -.3, 1.95, -2.9, .12, rng, 0, dent=.05, seed=2); q = shell(Part(), -.3, .85, .16, 2.75, rng, .035, dent=.07, seed=6); piv = np.array([.16, 1.06, 0]); q.warp(lambda P: (P - piv) @ rot('z', .62).T + piv + [.03, .04, .06]); p.join(q); shell(p, .9, 1.95, .16, 3.35, rng, .07, dent=.06, seed=8)
    lathe(p, [(1.95, .86), (1.90, .82), (1.2, .74), (.6, .80)], 30, squash=oval, mat='comp', col=(.36, .36, .35), lod=1); lathe(p, [(-.3, .80), (.6, .82)], 30, mat='alu', col=(.52, .53, .52), lod=1)
    for x, y, z, s in [(rng.uniform(-.5, .5), -.62 + rng.uniform(0, .12), rng.uniform(-1.3, -.5), rng.uniform(.10, .24)) for _ in range(9)]: # earth and grass scooped up
        q = Part(); lathe(q, [(-1, .01), (-.6, .8), (.1, 1), (.7, .6), (1, .01)], 7, mat='wool', col=(.24, .19, .13) if rng.random() < .7 else (.25, .30, .14), lod=0, smooth=60); q.warp(lambda P: P * [s, s * .6, s] * (1 + .35 * noise(P, .8, int(rng.integers(99)))[:, None]) + [x, y, z]); p.join(q)
    return p

def wheel(p, c, R, hw, bead): # aircraft tyre with its grooves, and the dished hub with cooling holes; axis along x
    k = lambda r: bead + (r - .285) / .286 * (R - bead); x = lambda z: z / .2035 * hw; M = np.array([[0, 0, 1.], [1, 0, 0], [0, 1, 0]])
    h = [(.15, .285), (.186, .33), (.2035, .40), (.200, .475), (.178, .525), (.145, .553), (.105, .565), (.099, .553), (.085, .553), (.079, .567), (.034, .571), (.028, .559), (.014, .559), (.008, .571)]
    lathe(p, [(-x(z), k(r)) for z, r in h] + [(x(z), k(r)) for z, r in h[::-1]], 40, R=M, t=c, mat='rubber', col=(.085, .085, .088), lod=2, smooth=35)
    for s in (-1, 1):
        q = [(.150, .285), (.156, .272), (.140, .262), (.085, .240), (.062, .205), (.062, .135), (.072, .115), (.118, .105), (.122, .06), (.112, .0)]; pr = [(s * x(z), r / .285 * bead) for z, r in q]; lathe(p, pr if s < 0 else pr[::-1], 28, R=M, t=c, mat='comp', col=(.47, .48, .49), lod=1, smooth=35)
        for a in np.arange(9) * 2 * PI / 9: # holes
            o = np.array([s * (x(.0625) + .003), .17 / .285 * bead * np.cos(a), .17 / .285 * bead * np.sin(a)]) + c; b = np.linspace(0, 2 * PI, 9)[:-1] * -s; rr = .025 / .285 * bead; p.add(np.c_[np.full(8, o[0]), o[1] + rr * np.cos(b), o[2] + rr * np.sin(b)], [[0, i, i + 1] for i in range(1, 7)], 'dark', (.02, .02, .02), lod=0)

class Gear: # the 737's own legs, wheel by wheel
    def __init__(s, work):
        s.d = json.load(open(work + '/b738.json')); g = s.d['gear0']; s.P, s.I = np.array(g['pos']).reshape(-1, 3), np.array(g['idx'], int).reshape(-1, 3); key = np.unique(np.round(s.P, 3), axis=0, return_inverse=True)[1].ravel(); a = key[s.I]; from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
        e = np.r_[a[:, :2], a[:, 1:]]; n = key.max() + 1; s.fl = connected_components(coo_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), shape=(n, n)), directed=False)[1][a[:, 0]]; s.box = [(s.P[s.I[s.fl == i].ravel()].min(0), s.P[s.I[s.fl == i].ravel()].max(0)) for i in range(s.fl.max() + 1)]
    def take(s, lo, hi, wheels=True, org=(0, 0, 0)):
        p = Part()
        for i, (a, b) in enumerate(s.box):
            if not (np.all(a > np.array(lo)) and np.all(b < np.array(hi))): continue
            f = s.I[s.fl == i]; u, k = np.unique(f, return_inverse=True); sz = b - a; big = min(sz[1], sz[2]); tyre = abs(sz[1] - sz[2]) < .06 and big > .7; hub = abs(sz[1] - sz[2]) < .06 and .3 < big < .7
            if (tyre or hub) and not wheels: continue
            if hub: continue
            if tyre: wheel(p, (a + b) / 2 - org, sz[1] / 2, sz[0] / 2, .285 if sz[1] > 1 else .222); continue
            p.add(s.P[u] - org, k.reshape(-1, 3), 'steel', (.62, .63, .64), lod=2, smooth=45)
        return p
