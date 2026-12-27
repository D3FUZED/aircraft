# What's inside the fuselage: floor, beams, hold, side walls, ceiling, bins, wiring, ducts, galleys, flight deck, doors.
from wreck_fuse import *

SIDE = np.array([(1.66, 2.66), (1.715, 2.80), (1.745, 3.10), (1.74, 3.45), (1.70, 3.78), (1.61, 4.08), (1.575, 4.12)]) # lining, floor to bin
ROOF = np.array([(.70, 4.62), (.60, 4.70), (.36, 4.755), (0, 4.775), (-.36, 4.755), (-.60, 4.70), (-.70, 4.62)])
BIN = np.array([(1.575, 4.12), (.99, 4.13), (.88, 4.17), (.80, 4.28), (.745, 4.45), (.725, 4.62), (.80, 4.68), (1.02, 4.62), (1.30, 4.40), (1.50, 4.19)])

def profile(q, n): # resample a polyline evenly
    d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]; t = np.linspace(0, d[-1], n); return np.c_[np.interp(t, d, q[:, 0]), np.interp(t, d, q[:, 1])], d[-1]

class Cabin:
    def __init__(s, sec, rng): s.sec, s.fu, s.rng, s.p, s.n0 = sec, sec.fu, rng, sec.p, len(sec.p.b)
    def close(s, gap=.115): # nothing from inside may poke through the skin
        h = s.fu.h
        for b in s.p.b[s.n0:]:
            P = b['P']; t = h.theta(P[:, 0], P[:, 1], P[:, 2]); c = np.interp(P[:, 2], h.Z, h.cy); r = np.hypot(P[:, 0], P[:, 1] - c); d = s.sec.past(P[:, 2], t); near = np.exp(-((9 - np.minimum(d, 9)) / 8) ** 2); m = h.rad(P[:, 2], t) - gap - .05 * (d < 1.2); k = np.where((d > .03) & (P[:, 2] > -18.5), np.minimum(1, m / np.maximum(r, 1e-6)), 1); b['P'] = np.c_[P[:, 0] * k, c + (P[:, 1] - c) * k, P[:, 2]]
        return s
    def fit(s, x, y, z): return np.stack([x * s.fu.kx(z), np.where(y > FL, FL + (y - FL) * s.fu.top(z), y), z], -1) # follow the hull where it narrows
    def limits(s, back, spread): # ragged end lines for a sheet: z as a function of the running length
        r = []
        for T, z in ((s.sec.t0, s.sec.z0), (s.sec.t1, s.sec.z1)): r.append(None if T is None else (T.uc - T.sgn * back, T.sgn, spread))
        return r
    def sheet(s, q, z0, z1, mat, col, back=.6, spread=.4, d=.25, holes=(), lod=0, E=0, uvz=1, curl=.25, flip=False): # sheet along z with cross-section q, torn at the broken ends
        q, L = profile(np.asarray(q, float), 40); rng = s.rng; lim = s.limits(back, spread); lo, hi = z0, z1; m = max(3, int(L / .13)); v = np.linspace(0, L, m)
        def edge(k, z):
            if lim[k] is None: return np.full(m, z), False
            c, sg, sp = lim[k]; 
            if (sg < 0 and c < z0 - .01) or (sg > 0 and c > z1 + .01): return np.full(m, z), False
            e = np.zeros(m); lev = 0
            for i in range(m):
                if rng.random() < .3: lev = rng.uniform(-sp, sp * .7)
                e[i] = lev + rng.normal(0, .02)
            return c + sg * e, True
        a, ta = edge(0, z0); b, tb = edge(1, z1); poly = np.r_[np.c_[a, v], np.c_[b, v][::-1]]; zg = np.arange(min(a.min(), b.min()), max(a.max(), b.max()), d); vg = np.linspace(0, L, max(3, int(round(L / min(d, .16))) + 1)); G = np.array([(x, y) for x in zg for y in vg])
        V, F = cut(poly, holes, G, min(d, .2)); t = V[:, 1] / L * 39; x, y = np.interp(t, np.arange(40), q[:, 0]), np.interp(t, np.arange(40), q[:, 1]); P = s.fit(x, y, V[:, 0]); e = np.full(len(V), 9.)
        for on, ln, sg in ((ta, a, -1), (tb, b, 1)):
            if on: e = np.minimum(e, sg * (np.interp(V[:, 1], v, ln) - V[:, 0]))
        w = np.clip(1 - e / .5, 0, 1) ** 2; P += (noise(np.c_[V, V[:, :1] * 0], .5, s.sec.seed + 5)[:, None] * w[:, None]) * curl * np.stack([-np.sign(x) * .8, -.6 + 0 * x, 0 * x], -1)
        s.p.add(P, F[:, ::-1] if flip else F, mat, col, m=np.c_[V[:, 0] - s.fu.f0, V[:, 1]], lod=lod, smooth=45, hole=E > 0, uv=None); return s
    def floor(s, z0, z1, hold=(None, None)):
        p, rng, fu, sec = s.p, s.rng, s.fu, s.sec; w = lambda z: 1.70 * fu.kx(z)
        q = [(-1.70, FL), (1.70, FL)]; s.sheet(q, z0, z1, 'fabric', CARPET, .15, .5, .3, lod=1, curl=.5); s.sheet([(-1.70, FL - .03), (1.70, FL - .03)], z0, z1, 'lining', (.62, .55, .38), .05, .5, .4, lod=0, curl=.5, flip=True)
        for k in range(int((z0 - fu.f0) / PITCH), int((z1 - fu.f0) / PITCH) + 1): # beams across, one per frame
            z = fu.f0 + k * PITCH
            if not z0 < z < z1: continue
            d = min([abs(z - T.uc) for T in sec.ends] + [9])
            if d > 3 and k % 3: continue
            W = float(fu.h.rad(np.array([z]), np.array([1.85]))[0]) - .12; n = 7; x = np.linspace(-W, W, n); dy = -max(0, .7 - d) * rng.uniform(-.1, .35) * np.abs(x / W) if d < .7 else 0 * x
            for a, b, h, t in ((0, 0, .14, .006), (.0, .0, .012, .05), (-.128, 0, .012, .05)):
                P = np.stack([np.stack([x, FL - .05 + a + dy + yy, 0 * x + z + zz], -1) for yy, zz in ((0, -t / 2), (0, t / 2), (-h, t / 2), (-h, -t / 2), (0, -t / 2))], 1); p.add(P.reshape(-1, 3), grid(n, 5), 'primer', np.array(PRIMER) * .95, lod=0, smooth=20)
            for sx in (-1, 1): tube(p, [(sx * 1.15, FL - .18, z), (sx * 1.2, float(fu.h(z, sx * 2.45, .12)[1]), z)], .018, 4, mat='primer', col=PRIMER, lod=0) # props
        for x in (-1.42, -.50, .50, 1.42): # seat rails stick out past the floor
            a, b = z0, z1
            if sec.t0 is not None: a = sec.t0.uc - .15 - rng.uniform(-.3, .8)
            if sec.t1 is not None: b = sec.t1.uc + .15 + rng.uniform(-.3, .8)
            zz = np.linspace(a, b, max(6, int((b - a) / .4))); y = np.full(len(zz), FL + .012)
            for T in sec.ends: e = np.maximum(0, T.sgn * (zz - T.uc) + .3); y = y + e ** 2 * rng.uniform(-.7, .5)
            ribbon(p, np.c_[x * fu.kx(zz), y, zz], [(-.022, -.03), (-.022, .006), (.022, .006), (.022, -.03)], normal=np.tile([0, 1, 0], (len(zz), 1)), mat='alu', col=(.72, .72, .70), lod=0)
        for a, b in [hold] if hold[0] is not None else []: # the baggage hold below
            H = [(-1.50, 2.44), (-1.28, 1.86), (-.72, 1.50), (.72, 1.50), (1.28, 1.86), (1.50, 2.44)]; s.sheet(H, a, b, 'lining', (.74, .74, .70), .5, .4, .35, lod=0, curl=.4); s.sheet([(1.5, 2.43), (-1.5, 2.43)], a, b, 'lining', (.78, .78, .74), .7, .4, .5, lod=0, curl=.4)
        return s
    def walls(s, z0, z1, bins=True, bare=()): # side walls with window openings, ceiling, bins
        p, rng, fu, sec = s.p, s.rng, s.fu, s.sec; L = profile(SIDE, 40)[1]
        for sd in (-1, 1):
            hol = [rrect(z, .97, .27, .38, .09) for z, t in fu.win[sd] if z0 + .3 < z < z1 - .3 and not -3.2 < z < -1.8 and min([abs(z - T.uc) for T in sec.ends] + [9]) > .9]
            q = SIDE * [sd, 1]; s.sheet(q, z0, z1, 'lining', CREAM, .75, .55, .30, holes=hol, lod=0, E=1, flip=sd < 0)
        s.sheet(ROOF, z0, z1, 'lining', (.90, .90, .87), .65, .6, .3, lod=0, E=1, flip=True)
        for sd in (-1, 1): s.sheet(np.array([(1.50, 4.105), (1.02, 4.11)]) * [sd, 1], z0, z1, 'lining', (.60, .61, .62), .8, .3, .4, lod=0, E=1, flip=sd > 0) # reading light strip
        if not bins: return s
        n = int((z1 - z0) / (2 * PITCH)); L2 = 2 * PITCH
        for sd in (-1, 1):
            for i in range(n):
                z = z0 + (i + .5) * L2 + ((z1 - z0) - n * L2) / 2; d = min([(T.uc - z) * T.sgn for T in sec.ends] + [9])
                if d < .35: continue
                b = overhead_bin(rng, open_=rng.random() < (.5 if d < 2.2 else .12)); R = np.eye(3); t = np.array([0, 0, z]); c = np.array([1.15, 4.42, 0])
                if d < 1.6 and rng.random() < .75: R = euler(rng.uniform(-.25, .25), rng.uniform(.12, .42) * np.sign(rng.random() - .5), rng.uniform(-.2, .75)); t = np.array([-rng.uniform(.0, .25), -rng.uniform(.1, .5), z])
                elif rng.random() < .25: R = euler(0, 0, rng.uniform(.02, .16)); t = t + [-.02, -.04, 0]
                b.warp(lambda P: (P - c) @ R.T + c + t); b.warp(lambda P: s.fit(P[:, 0] * sd, P[:, 1], P[:, 2]))
                if sd < 0:
                    for q in b.b: q['F'] = q['F'][:, ::-1]
                p.join(b, lod=0)
        return s
    def tangle(s, T, k=26): # wires, ducts, pipes and hanging masks at a broken end
        p, rng, fu, sec = s.p, s.rng, s.fu, s.sec; cols = [(.86, .84, .78)] * 5 + [(.80, .42, .10), (.18, .28, .55), (.75, .65, .15), (.25, .25, .25)]
        def drop(P, d, g, n=12): # a cable: leaves in direction d, then gravity takes it
            o = [np.array(P, float)]; v = np.array(d, float)
            for i in range(n): v = v * .86 + np.array([rng.normal(0, .05), -g, rng.normal(0, .05)]); o.append(o[-1] + v * .13)
            return np.array(o)
        for i in range(k):
            th = rng.choice([rng.uniform(-1.1, 1.1), rng.uniform(1.75, 2.5) * rng.choice([-1, 1])]); up = abs(th) < 1.4; n0 = rng.uniform(.11, .22); u = -rng.uniform(.05, .8); z = T.uc + T.sgn * u; P = sec.H(z, th, n0); L = rng.integers(5, 15)
            pa = np.r_[[P - [0, 0, T.sgn * .9]], drop(P, [0, rng.uniform(-.3, .3), T.sgn * rng.uniform(.5, 1.2)], rng.uniform(.10, .3) if up else .22, L)]; pa[:, 1] = np.maximum(pa[:, 1], .9); r = rng.choice([.004, .006, .010, .018], p=[.35, .3, .22, .13]); col = cols[rng.integers(len(cols))]
            tube(p, pa, r, 4 if r < .015 else 6, caps=False, mat='dark', col=col, lod=0 if r < .009 else 1)
            if r > .015: # a bundle ends in a brush of single wires
                for _ in range(6): tube(p, drop(pa[-1], unit(pa[-1] - pa[-2]) + rng.normal(0, .5, 3), .2, 4), .0035, 3, caps=False, mat='dark', col=cols[rng.integers(len(cols))], lod=0)
        for i in range(4): # loops that still hang from two points
            th = rng.uniform(-1, .7); a, b = sec.H(T.uc - T.sgn * rng.uniform(.1, .6), th, .16), sec.H(T.uc - T.sgn * rng.uniform(.2, 1), th + rng.uniform(.25, .7), .16); t = np.linspace(0, 1, 12)[:, None]; pa = a * (1 - t) + b * t; pa[:, 1] -= (4 * t[:, 0] * (1 - t[:, 0])) * rng.uniform(.3, 1.0); pa[:, 2] += T.sgn * 4 * t[:, 0] * (1 - t[:, 0]) * rng.uniform(0, .4); tube(p, pa, rng.choice([.008, .013]), 5, caps=False, mat='dark', col=cols[rng.integers(3)], lod=1)
        for x, y, r, m, c in ((-.42, 4.93, .075, 'foil', (.75, .75, .73)), (.45, 4.92, .075, 'foil', (.75, .75, .73)), (1.63, 2.5, .055, 'comp', (.80, .78, .70)), (-1.62, 2.52, .055, 'comp', (.80, .78, .70)), (.1, 2.38, .014, 'steel', (.6, .6, .6)), (.2, 2.38, .010, 'steel', (.7, .7, .68)), (-.3, 2.38, .012, 'alu', (.7, .7, .7)), (-1.05, 2.40, .016, 'steel', (.55, .55, .56))): # air ducts and pipes
            L = np.linspace(-2.4, rng.uniform(-.2, .55), 9); z = T.uc + T.sgn * L; e = np.maximum(0, L + .5); w = rng.normal(0, .5, 2); pa = np.c_[x + e ** 2 * w[0], y + e ** 2 * w[1] - e * .05, z]; tube(p, pa, r * (1 - .5 * np.clip(e, 0, 1) * rng.random()), 9 if r > .03 else 5, caps=False, mat=m, col=c, lod=0 if r < .03 else 1)
        for i in range(9): # yellow oxygen masks on their hoses
            z = T.uc - T.sgn * rng.uniform(.5, 3); x = rng.choice([-1, 1]) * rng.uniform(1.05, 1.45); y0 = 4.10; l = rng.uniform(.45, .75); w = rng.normal(0, .05); tube(p, [(x, y0, z), (x + w * .4, y0 - l * .5, z + w), (x + w, y0 - l, z + w * 1.4)], .004, 3, caps=False, mat='rubber', col=(.8, .8, .78), lod=0); lathe(p, [(0, .012), (.01, .034), (.055, .038), (.075, .030)], 8, R=rot('x', PI / 2), t=(x + w, y0 - l, z + w * 1.4), mat='rubber', col=(.86, .66, .06), lod=0)
        return s
    def block(s, c, sz, col, kind='plain'): # galley, lavatory, closet: a box with a worked front (+x or z side is up to the caller)
        p = s.p; c, sz = np.array(c, float), np.array(sz, float); q = Part(); box(q, c, sz, mat='lining', col=col, lod=1)
        if kind == 'galley':
            sg = -np.sign(c[0]); f = c[0] + sg * (sz[0] / 2 + .006); y0 = c[1] - sz[1] / 2
            for r, (h, k) in enumerate(((.95, 4), (.30, 5), (.42, 3))):
                y = y0 + (.03 if r == 0 else 1.0 if r == 1 else 1.34)
                for i in range(k): w = sz[2] / k; box(q, (f, y + h / 2, c[2] - sz[2] / 2 + (i + .5) * w), (.02, h - .02, w - .02), mat='alu' if r else 'comp', col=(.66, .67, .68) if r else (.60, .62, .66), lod=0); box(q, (f + sg * .015, y + h * .8, c[2] - sz[2] / 2 + (i + .5) * w), (.012, .03, w * .5), mat='dark', col=(.45, .05, .04), lod=0)
            box(q, (f + sg * .03, y0 + 1.0 - .02, c[2]), (.08, .03, sz[2]), mat='alu', col=(.7, .7, .7), lod=0)
        q.warp(lambda P: s.fit(P[:, 0], P[:, 1], P[:, 2])); p.join(q); return s
    def quilts(s, T, lib, k=9): # crumpled insulation hanging from the break (simulated cloth from wreck_cloth.py)
        rng, sec = s.rng, s.sec
        for i in range(k):
            th = rng.choice([rng.uniform(-1.9, 1.9), rng.uniform(-2.8, 2.8)]); z = T.uc + T.sgn * rng.uniform(-.75, .1); P = sec.H(z, th, .10); q = lib[rng.integers(len(lib))]; b = Part(); col = (.76, .76, .72) if rng.random() < .55 else (.80, .75, .60)
            b.add(q['P'], q['F'], 'foil' if rng.random() < .7 else 'wool', col, m=q['m'], smooth=70, lod=0 if i % 3 else 1); s.p.join(b, R=rot('y', rng.uniform(0, 2 * PI)), t=P + [0, .02, 0], s=rng.uniform(.6, 1.15))
        return s

def overhead_bin(rng, open_=False, L=1.0): # one stowage bin on the right side, middle at z = 0
    b = Part(); q = BIN; n = len(q); z = np.array([-L / 2, L / 2]); body = [i for i in range(n)] + [0]; P = np.array([[(x, y, zz) for x, y in q] for zz in z]); i = np.arange(n); j = (i + 1) % n; door = (i >= 2) & (i <= 4); keep = ~door if open_ else np.ones(n, bool)
    F = np.r_[np.c_[i, j, j + n][keep], np.c_[i, j + n, i + n][keep]]; b.add(P.reshape(-1, 3), F, 'lining', (.86, .855, .82), smooth=30, hole=True)
    for k in (0, 1): c = [[0, a, a + 1] if k else [0, a + 1, a] for a in range(1, n - 1)]; b.add(P[k], c, 'lining', (.80, .79, .75), smooth=10, hole=True)
    if open_: # the lid swings up, dark inside, sometimes a bag
        d = q[2:6]; piv = d[-1]; a = rng.uniform(.9, 1.7); c, s_ = np.cos(a), np.sin(a); e = (d - piv) @ np.array([[c, s_], [-s_, c]]).T * [1, 1] + piv; Q = np.array([[(x, y, zz * .98) for x, y in e] for zz in z]); b.add(Q.reshape(-1, 3), grid(2, 4), 'lining', (.84, .83, .80), smooth=40, hole=True)
        if rng.random() < .6: box(b, (1.2, 4.30, rng.uniform(-.2, .2)), (.45, .24, .4), mat='fabric', col=[(.05, .05, .06), (.10, .13, .22), (.28, .08, .07)][rng.integers(3)], lod=0)
    else: box(b, (.955, 4.155, 0), (.012, .035, .16), R=rot('z', .5), mat='comp', col=(.35, .36, .37), lod=0)
    box(b, (.84, 4.20, L / 2 - .003), (.11, .16, .008), R=rot('z', -.25), mat='dark', col=(.25, .25, .25), lod=0); return b

def door_leaf(fu, k): # a cabin door, hatch or hold door cut from the hull; origin at its hinge, returned with the hinge line
    o = fu.door[k]; c = o.mean(0); q = c + (o - c) * .985; w = np.ptp(o[:, 0]); p = Part(); G = np.array([(x, y) for x in np.linspace(o[:, 0].min(), o[:, 0].max(), 6) for y in np.arange(o[:, 1].min(), o[:, 1].max(), .16)]); hatch = k[0] == 'O'; win = None
    if hatch: win = rrect(c[0], [t for z, t in fu.win[-1 if k[1] == 'L' else 1] if abs(z - c[0]) < .2][0] * RA if any(abs(z - c[0]) < .2 for z, t in fu.win[-1 if k[1] == 'L' else 1]) else c[1] + np.sign(c[1]) * -.12, .235, .34, .085)
    elif k[0] in 'LR': win = rrect(c[0] - .02, c[1] - np.sign(c[1]) * .40, .10, .13, .04)
    v, f = cut(q, [win] if win is not None else [], G, .2); th = v[:, 1] / RA; dep = .10 if hatch else .13; p.add(fu.h(v[:, 0], th), f, 'paint', uv=fu.uv(v[:, 0], th), m=fu.met(v[:, 0], v[:, 1]), lod=2, smooth=50); v2, f2 = cut(c + (q - c) * [.95, .97], [win] if win is not None else [], G, .3)
    p.add(fu.h(v2[:, 0], v2[:, 1] / RA, dep), f2[:, ::-1], 'lining', (.80, .80, .77), lod=1, smooth=40); n = len(q); i = np.arange(n); j = (i + 1) % n; e = c + (q - c) * [.95, .97]; p.add(np.r_[fu.h(q[:, 0], q[:, 1] / RA), fu.h(e[:, 0], e[:, 1] / RA, dep)], np.r_[np.c_[i, i + n, j + n], np.c_[i, j + n, j]], 'alu', (.62, .63, .62), lod=1, smooth=20)
    if win is not None: m = len(win); p.add(fu.h(win[:, 0], win[:, 1] / RA, .015), [[0, a, a + 1] for a in range(1, m - 1)], 'glass', (.03, .04, .05), lod=1); a = np.arange(m); b = (a + 1) % m; p.add(np.r_[fu.h(win[:, 0], win[:, 1] / RA), fu.h(win[:, 0], win[:, 1] / RA, dep)], np.r_[np.c_[a, b, b + m], np.c_[a, b + m, a + m]], 'lining', (.75, .75, .73), lod=0)
    if k[0] in 'LR': # handle, slide pack bustle
        C = fu.h(c[0], c[1] / RA + np.sign(c[1]) * .33, dep + .07); s_ = np.sign(c[1]); box(p, C, (.16, .42, .62), mat='comp', col=(.74, .74, .70), lod=0); H = fu.h(c[0] + .1, c[1] / RA - .02 * s_, dep + .03); box(p, H, (.03, .035, .30), mat='alu', col=(.65, .65, .66), lod=0); box(p, H + [-.012 * s_, .22, 0], (.012, .14, .34), mat='comp', col=(.62, .10, .08), lod=0)
    lo, hi = p.bounds(); side = np.sign(c[1]); piv = np.array([side * max(abs(lo[0]), abs(hi[0])), 0, o[:, 0].min() - .03]) if k[0] in 'LR' else np.array([fu.h(c[0], (np.abs(o[:, 1]).min() * side) / RA)[0], fu.h(c[0], (np.abs(o[:, 1]).min() * side) / RA)[1], c[0]]); p.move(t=-piv); return p, piv

def flight_deck(s): # seats, panels and columns, seen through broken panes and the open door
    p = s.p; D = (.10, .11, .12); G = (.32, .34, .36)
    p.add([(-1.25, FL, -16.6), (1.25, FL, -16.6), (1.55, FL, -14.95), (-1.55, FL, -14.95), (-.75, FL, -17.6), (.75, FL, -17.6)], [[0, 2, 1], [0, 3, 2], [4, 0, 1], [4, 1, 5]], 'fabric', D, lod=0)
    for sx in (-1, 1):
        x = sx * .53; box(p, (x, FL + .42, -16.05), (.50, .12, .50), mat='fabric', col=(.16, .17, .20), lod=0); box(p, (x, FL + .80, -15.80), (.48, .72, .12), R=rot('x', .16), mat='fabric', col=(.18, .19, .22), lod=0); box(p, (x, FL + 1.24, -15.76), (.28, .18, .10), mat='fabric', col=(.16, .17, .20), lod=0); box(p, (x, FL + .2, -16.05), (.34, .36, .40), mat='steel', col=(.35, .35, .35), lod=0); tube(p, [(x, FL, -16.62), (x, FL + .62, -16.58)], .03, 6, mat='dark', col=D, lod=0); tube(p, [(x - .15, FL + .78, -16.52), (x - .13, FL + .64, -16.56), (x + .13, FL + .64, -16.56), (x + .15, FL + .78, -16.52)], .018, 5, mat='dark', col=D, lod=0)
        for i in range(2): box(p, (sx * (.36 + .27 * i), FL + .82, -16.955), (.20, .20, .01), R=rot('x', .25), mat='glass', col=(.02, .03, .05), lod=0)
    box(p, (0, FL + .80, -17.0), (2.0, .42, .06), R=rot('x', .25), mat='comp', col=G, lod=0); box(p, (0, FL + 1.05, -16.93), (1.95, .05, .30), mat='comp', col=(.06, .06, .065), lod=0); box(p, (0, FL + .36, -16.35), (.32, .66, 1.0), mat='comp', col=G, lod=0); box(p, (0, 4.24, -16.0), (.75, .05, .75), R=rot('x', -.30), mat='comp', col=G, lod=0); return s

def panes(fu): # six flight deck panes as outlines in (z, a), measured from the painted band
    B = lambda *q: np.array([(z, a * RA) for z, a in q]); o = {1: B((-18.14, .035), (-18.02, .26), (-17.96, .49), (-17.55, .48), (-17.70, .25), (-17.84, .035)), 2: B((-17.90, .56), (-17.74, .84), (-17.50, .985), (-17.13, .74), (-17.46, .585)), 3: B((-17.42, 1.03), (-17.22, 1.13), (-16.60, 1.13), (-16.60, .90), (-17.03, .785))}
    return [(sd * k, q * [1, sd]) for sd in (-1, 1) for k, q in o.items()]
