# Builds the whole wreck: three fuselage sections in their resting shape, the left wing (inner part on the hull, or torn off at the root with its engine), its outer part, engine, gear, doors, debris.
# usage: python wreck_build.py <workfolder>   (after wreck_decode.mjs, wreck_hull.py, wreck_tex.py, wreck_cloth.py)  then: node wreck_pack.mjs ...
import sys; from wreck_bits import *
W = sys.argv[1]; fu = Fuse(W); h = np.load(W + '/hull.npz'); cl = np.load(W + '/cloth.npz'); cm = np.load(W + '/comps.npz'); hang = [dict(P=cl[f'hang{i}_P'], F=cl[f'hang{i}_F'], m=cl[f'hang{i}_m']) for i in range(6)]
def raw(ids, col=(.82, .83, .83), org=(0, 0, 0), lod=2): f = cm['I'][np.isin(cm['fl'], ids)]; u, k = np.unique(f, return_inverse=True); p = Part(); p.add(cm['P'][u] - org, k.reshape(-1, 3), 'comp', col, lod=lod, smooth=40); return p
def droop(P): x = np.maximum(P[..., 0] - 5.5, 0); P = P.copy(); P[..., 1] -= 1.02 * (x / 10) ** 1.7; P[..., 2] += .25 * (x / 10) ** 2; return P
foils = dict(R=Foil(h, 'R', 1), Rb=Foil(h, 'R', 1, bend=droop), L=Foil(h, 'L', -1), SL=Foil(h, 'SL', -1, atlas=('stab', 'stab')), SR=Foil(h, 'SR', 1, atlas=('stab', 'stab')), F=Foil(h, 'F', 1, 1, atlas=('fin', 'fin')))
def cap(p, w, x, col): c = np.linspace(0, 1, 13); X = np.full(13, x); p.add(np.stack([w(X, c, 1), w(X, c, -1)], 1).reshape(-1, 3), grid(13, 2, flip=w.side * (1 if w.ax == 0 else -1) > 0), 'comp', col, lod=2); return p

# ---- how each section lies: aircraft coordinates -> wreck frame (centre section at the origin, travel towards -z)
def settle(R, P, press): t = np.zeros(3); t[1] = -(P @ R.T)[:, 1].min() - press; return t
z = np.linspace(-19.4, 18, 300); t = np.linspace(-PI, PI, 73); Zg, Tg = np.meshgrid(z, t); HP = fu.h(Zg.ravel(), Tg.ravel()); sel = lambda a, b: HP[(HP[:, 2] > a) & (HP[:, 2] < b)]
RC = euler(.07, -.006, -.070); tC = settle(RC, sel(-8, 4), .34)
RF = euler(.07 + .27, -.050, .10); tF = settle(RF, sel(-19.4, -9.2), .36); RT = euler(.07 - .25, .062, -.13); tT = settle(RT, sel(4.6, 18), .34)
def join(R, t, zc, pt): d = pt - (R @ np.array([0, 2.6, zc]) + t); d[1] = 0; return t + d
tF = join(RF, tF, -8.8, RC @ np.array([0, 2.6, -8.8]) + tC + [-.75, 0, -1.75]); tT = join(RT, tT, 4.2, RC @ np.array([0, 2.6, 4.2]) + tC + [1.0, 0, 2.05])
POSE = dict(F=(RF, tF), C=(RC, tC), T=(RT, tT))
def press(p, R, t, k=.10, wr=.05): # the ground flattens what would be under it, bulges it sideways and wrinkles it
    def f(P):
        q = P @ R.T + t; y = q[:, 1]; d = np.maximum(.25 - y, 0); y2 = np.where(y > 1.5, y, k * np.log1p(np.exp(np.clip(y / k, -40, 40)))); near = np.exp(-np.maximum(y2, 0) / .35); q[:, 1] = y2 + near * wr * np.abs(noise(q, (.42, .5, .3), 5)); m = np.array([P[:, 0], 0 * y, 0 * y], float).T; out = np.sign(P[:, 0]) * np.minimum(d, .8) * .30 * np.minimum(np.abs(P[:, 0]), 1.2); q += (np.stack([out, 0 * y, 0 * y], -1) @ R.T) * [1, 0, 1]; return (q - t) @ R
    p.warp(f)
    for b in p.b: y = (b['P'] @ R.T + t)[:, 1]; b['S'] = np.maximum(b['S'], np.clip(1.08 - y / .75, 0, 1)[:, None] * (.8 + .2 * noise(b['P'], 1.4, 8))[:, None])
rng = np.random.default_rng(20)
box_ = lambda z0, z1, a0, a1, s: ragged(np.array([(z0, a0), (z1, a0), (z1, a1), (z0, a1)]), .08, .05, np.random.default_rng(s))
G = lambda k, d=0: fu.f0 + k * PITCH + d
seats = {'F': [], 'C': [], 'T': []}
def rows(sec, zs, ends): # seats bolted to their rails; tipped or missing near the breaks, skeletons where it burnt
    for z in zs:
        for sd in (-1, 1):
            d = min(abs(z - e) for e in ends); 
            if d < 1.0 and rng.random() < .35: continue
            tip = d < 1.7; R = euler(rng.normal(0, .25) if tip else rng.normal(0, .015), rng.normal(0, .22) if tip else rng.normal(0, .02), rng.normal(0, .12) if tip else 0); kx = float(fu.kx(np.array([z]))[0]); kind = 'seat3bent' if tip or rng.random() < .12 else 'seat3'
            seats[sec].append([kind, round(sd * .955 * min(1, kx + .02), 3), FL + (.05 if tip else .012), round(float(z), 3), *[round(float(x), 4) for x in R.ravel()]])

# ---- forward: nose to z = -8.8
TA = Tear(-8.8, 1, -PI, PI, RA, np.random.default_rng(5), 15, lambda v: .30 * np.cos(v), lambda v: 1 if abs(v) < 2.2 else .3)
F = Section(fu, -19.66, -8.8, 3, None, TA, gone=[box_(G(3, .03), G(5, -.03), -2.62, -1.95, 1)]); F.panes = panes(fu); F.skin(); F.skin(far=True); F.bones(); c = Cabin(F, rng)
c.floor(-15.0, -8.8, (-12.4, -8.8)); c.walls(-13.55, -8.8); c.tangle(TA); c.quilts(TA, hang); flight_deck(c); c.close()
def tuck(p): # keep furniture inside the hull
    def f(P): t = fu.h.theta(P[:, 0], P[:, 1], P[:, 2]); c_ = np.interp(P[:, 2], fu.h.Z, fu.h.cy); r = np.hypot(P[:, 0], P[:, 1] - c_); m = fu.h.rad(P[:, 2], t) - .14; k = np.minimum(1, m / np.maximum(r, 1e-6)); return np.c_[P[:, 0] * k, c_ + (P[:, 1] - c_) * k, P[:, 2]]
    return p.warp(f)
def block(cab, *a): keep = cab.p; cab.p = Part(); cab.block(*a); q = tuck(cab.p); cab.p = keep; keep.join(q)
block(c, (1.12, 3.62, -13.55), (1.0, 1.94, .66), (.80, .79, .75), 'galley'); block(c, (-1.10, 3.6, -15.42), (1.0, 1.9, .70), (.80, .79, .75)); block(c, (1.10, 3.6, -15.42), (1.0, 1.9, .70), (.80, .79, .75)); box(F.p, (0, 3.7, -15.72), (.9, 2.1, .04), mat='lining', col=(.70, .70, .67), lod=0)
o = np.linspace(-PI, PI, 25)[:-1]; F.p.add(np.r_[fu.h(np.full(24, -19.66), o), [[0, 2.66, -19.74]]], [[24, i, (i + 1) % 24] for i in range(24)], 'comp', (.86, .86, .86), lod=1, smooth=80); rows('F', np.arange(-12.2, -9.2, .79), [-8.8])

# ---- centre: wing box, stub of the left wing with its engine, right wing sagging to the ground
r = np.random.default_rng(11); TB0, TB1 = Tear(-8.75, -1, -PI, PI, RA, np.random.default_rng(8), 15, lambda v: .15 * np.cos(v), lambda v: 1 if abs(v) < 2.1 else .3), Tear(4.2, 1, -PI, PI, RA, np.random.default_rng(31), 16, lambda v: .35 * np.cos(v), lambda v: 1 if abs(v) < 2.0 else .3)
C = Section(fu, -8.75, 4.2, 6, TB0, TB1, gone=[box_(G(10, .03), G(12, -.02), 1.25, 1.95, 2), box_(G(29, .03), G(31, -.03), -2.9, -2.2, 3)]); C.skin(); C.skin(far=True); C.bones(); c = Cabin(C, rng); c.floor(-8.75, 4.2, (-8.75, -4.9)); c.walls(-8.75, 4.2)
for T in (TB0, TB1): c.tangle(T, 24); c.quilts(T, hang, 8)
c.close()
rows('C', np.r_[np.arange(-8.0, -3.4, .79), np.arange(-3.0, 3.9, .79)], [-8.75, 4.2]); p = C.p; LI = Part() # LI: the inner left wing, a piece of its own, so that it can also be missing
wing(p, foils['Rb'], 1.9, 15.5, r, t1=True, seed=1); wing(LI, foils['L'], 1.9, 10.4, r, t1=True, seed=2, E=1)
for x0, x1, a in ((2.2, 4.1, .55), (5.75, 8.2, .62)): p.join(flap(foils['Rb'], x0, x1, a, rng=r))
q = flap(foils['Rb'], 8.3, 10.9, .7, rng=r); o = np.array(q.bounds()).mean(0); q.warp(lambda P: (P - o) @ euler(.22, .35, -.16).T + o + [.1, -.35, .35]); p.join(q); FL0 = flap(foils['L'], 2.2, 4.1, .75, rng=r); LI.join(FL0)
for i in (0, 1, 3): p.join(spoiler(foils['Rb'], 5.9 + i * 1.25, 7.1 + i * 1.25, .75 + .1 * i))
LI.join(spoiler(foils['L'], 6.0, 7.2, .5)); p.join(slat(foils['Rb'], 5.95, 8.4)); p.join(slat(foils['Rb'], 8.5, 10.9, .26, .16, .4)); LI.join(slat(foils['L'], 5.95, 8.2, .18, .2, .5))
LI.join(raw([33, 53, 7, 8, 5, 6])); q = raw([118, 119, 92, 100]); q.warp(droop); p.join(q)
g = Gear(W); MG = g.take((1.5, -1, -1), (4, 3, 2), org=(2.9, 1.2, .35)); p.join(MG, R=euler(.15, -1.50, .1), t=(3.05, 1.72, 1.55)); eng2 = engine_wing(r); LI.join(eng2, R=euler(-.04, .03, 0), t=(-5.05, 1.42, -3.68))
fire = lambda P: np.clip(1.22 - .135 * np.sqrt(((P[:, 0] + 3.6) / 1.25) ** 2 * (np.abs(P[:, 0] + 3.6) > 0) + ((P[:, 2] - 2.3) / .85) ** 2 + (np.where(P[:, 1] > 1.6, (P[:, 1] - 1.6) * .75, (1.6 - P[:, 1]) * .6)) ** 2) ** 1.35, 0, 1.2) # burning fuel under the left wing root, behind the spar
fire2 = lambda P: np.clip(1.0 - .30 * np.linalg.norm((P - [-10.2, 2.4, 2.6]) * [.8, .7, .75], axis=1) ** 1.1, 0, .86)
LS = Part(); wing(LS, foils['L'], 1.9, 2.75, np.random.default_rng(71), t1=True, seed=2, E=1) # what stays on the hull when the left wing tears off
for b in p.b + LI.b + LS.b: e = np.maximum(fire(b['P']), fire2(b['P'])); inside_ = (np.abs(b['P'][:, 0]) < 1.6) & (b['P'][:, 1] > 2.0); e = np.where(b['P'][:, 0] > -.35, e * np.clip(1 - (b['P'][:, 0] + .35) / 1.6, 0, 1), e); b['E'] = np.where(inside_, np.minimum(e, .62), np.minimum(e, 1))[:, None]

# the same wing torn off at the root, with its engine: lies on the engine, the rear edge and the outer end, burnt out
rl = np.random.default_rng(72); LT = Part(); fl = foils['L']; wing(LT, fl, 3.05, 10.4, rl, t0=True, t1=True, seed=2, E=1); LT.join(FL0); LT.join(spoiler(fl, 6.0, 7.2, .5)); LT.join(spoiler(fl, 7.3, 8.5, .7)); LT.join(slat(fl, 5.95, 8.2, .18, .2, .5)); LT.join(raw([33, 53, 7, 8, 5, 6])); LT.join(eng2, R=euler(-.04, .03, 0), t=(-5.05, 1.42, -3.68))
for c, w_ in ((.16, 1), (.62, 1)): x = np.linspace(5.2, 8.2, 12); LT.add(np.stack([fl(x, c, f) for f in (.95, 0, -.95)], 1).reshape(-1, 3), grid(12, 3), 'primer', np.array(PRIMER) * .95, lod=1, smooth=30) # spars and ribs in between, seen where the skin is burnt through
for x in np.arange(5.55, 8.0, .62): c = np.linspace(.03, .74, 13); LT.add(np.stack([fl(np.full(13, x), c, f * .96) for f in (1, .4, -.4, -1)], 1).reshape(-1, 3), grid(13, 4), 'primer', np.array(PRIMER) * rl.uniform(.85, 1), lod=1, smooth=30)
for b in LT.b: P = b['P']; q = np.sqrt(((P[:, 0] + 4.6) / 3.0) ** 2 + ((P[:, 2] - .9) / 2.2) ** 2); b['E'] = np.clip(1.22 - .30 * q ** 1.6 + .10 * noise(P, 1.1, 41), .30, 1.05)[:, None]; k = P[:, 2] < -2.0; b['E'][k] = np.minimum(b['E'][k], .74)

# ---- aft: z = 4.2 to the tail, crown burnt through
TC = Tear(4.25, -1, -PI, PI, RA, np.random.default_rng(14), 15, lambda v: .1 * np.cos(v), lambda v: 1 if abs(v) < 2.1 else .3); burn = (5.6, 10.7, -1.35, .95)
S = Section(fu, 4.25, 18.3, 9, TC, None, gone=[box_(G(35, .02), G(38, -.03), -2.75, -2.0, 4)]); S.skin(); S.skin(far=True); S.bones(burn); c = Cabin(S, rng); c.floor(4.25, 13.3, (4.25, 11.0)); c.walls(4.25, 11.6); c.tangle(TC); c.quilts(TC, hang, 8); c.close(); p = S.p
block(c, (1.05, 3.6, 13.0), (1.0, 1.9, .5), (.80, .79, .75), 'galley'); block(c, (-1.05, 3.6, 13.0), (1.0, 1.9, .5), (.80, .79, .75)); block(c, (0, 3.6, 13.5), (2.6, 1.9, .12), (.80, .79, .75), 'plain'); block(c, (-1.02, 3.6, 11.25), (.95, 1.9, .7), (.80, .79, .75)); block(c, (1.02, 3.6, 11.25), (.95, 1.9, .7), (.80, .79, .75)); rows('T', np.arange(5.3, 10.8, .79), [4.25])
o = np.linspace(-PI, PI, 25)[:-1]; e = fu.h(np.full(24, 18.3), o); m_ = e.mean(0); p.add(np.r_[e, m_ + (e - m_) * .55 + [0, .05, .28], m_ + (e - m_) * .45 + [0, .05, .10]], np.r_[[[i, (i + 1) % 24, (i + 1) % 24 + 24] for i in range(24)], [[i, (i + 1) % 24 + 24, i + 24] for i in range(24)], [[i + 24, (i + 1) % 24 + 24, (i + 1) % 24 + 48] for i in range(24)], [[i + 24, (i + 1) % 24 + 48, i + 48] for i in range(24)]], 'steel', (.45, .44, .43), lod=2, smooth=30)
fin, sl, sr = foils['F'], foils['SL'], foils['SR']; wing(p, fin, 4.4, 11.55, r, t1=True, seed=4, spars=(.12, .66)); wing(p, sr, .35, 5.88, r, seed=5); cap(p, sr, 5.88, (.8, .8, .8)); wing(p, sl, .35, 3.7, r, t1=True, seed=6)
def heatT(P):
    z, th = P[:, 2], fu.h.theta(P[:, 0], P[:, 1], P[:, 2]); q = np.sqrt(((z - 8.0) / 3.1) ** 2 + ((th + .22) / 1.32) ** 2); e = np.where(q < 1, 1.20 - .26 * q ** 2.2, .94 - .62 * (q - 1)); out = np.hypot(P[:, 0], P[:, 1] - np.interp(z, fu.h.Z, fu.h.cy)) > fu.h.rad(z, th) - .06
    lip = .72 - .30 * (z - 4.0); e = np.maximum(e, np.where(P[:, 1] > 2.6, lip, lip - .3)); inn = np.where(P[:, 1] > FL + .75, 1.18 - .20 * np.maximum(0, np.abs(z - 7.6) - 3.2) ** 1.2 * 1.0, .66 - .10 * np.maximum(0, np.abs(z - 7.6) - 3.4)); inn = np.where((P[:, 1] < FL - .1), .30, inn); return np.clip(np.where(out | (P[:, 1] > 5.25), e, np.where(z > 12.3, .45, inn)), 0, 1.05)
for b in p.b: b['E'] = heatT(b['P'])[:, None] * (1 if not (b['P'][:, 1].min() > 5.2 or np.abs(b['P'][:, 0]).max() > 2.1) else .55)
for (kind, x, y, z_, *_), row in zip([tuple(s) for s in seats['T']], seats['T']): row.append(1 if z_ < 11 else 0)

# ---- the outer left wing and the other big pieces
LW = Part(); wing(LW, foils['L'], 10.45, 16.95, r, t0=True, seed=7); LW.join(raw([0, 1], (.93, .93, .93))); LW.join(slat(foils['L'], 13.2, 15.6)); LW.join(flap(foils['L'], 10.6, 11.0, .6, n=2)); LW.move(t=(13.6, -3.2, -2.7))
WT = Part(); wing(WT, foils['R'], 15.6, 16.95, r, t0=True, seed=8); WT.join(raw([124, 126], (.93, .93, .93))); WT.move(t=(-16.6, -3.6, -4.2)); ST = Part(); wing(ST, sl, 3.75, 5.88, r, t0=True, seed=9); cap(ST, sl, 5.88, (.8, .8, .8)); ST.move(t=(4.8, -5, -18.4)); FT = Part(); wing(FT, fin, 11.62, 12.42, r, t0=True, seed=10); cap(FT, fin, 12.42, (.85, .85, .85)); FT.move(t=(0, -12, -18.5))
E1 = engine_loose(np.random.default_rng(4)); NG = g.take((-.7, -1, -17.2), (.7, 3, -14), org=(0, 1, -15.4)); nose_doors(NG); tube(NG, [(0, .5, .1), (.02, .75, .15), (.1, .95, .3)], .05, 7, mat='steel', col=(.6, .6, .6), lod=1); tube(NG, [(.05, .4, 0), (.2, .7, .1), (.35, .8, .5), (.3, .5, .9)], .012, 4, mat='dark', col=(.12, .12, .12), lod=0); MG2 = Part(); MG2.join(MG); tube(MG2, [(0, .7, .0), (-.02, 1.05, .02), (.06, 1.25, .1)], .11, 8, mat='steel', col=(.6, .61, .62), lod=1)
for i in range(4): tube(MG2, [(.05 * i - .1, .9, .1), (.1 * i - .2, 1.2, .2 + .1 * i), (.15 * i - .1, 1.0, .5 + .08 * i)], .011, 4, mat='dark', col=(.15, .14, .13), lod=0)
doors, leaf = {}, {}
for k in ('L1', 'R1', 'L2', 'R2', 'OL1', 'OL2', 'OR1', 'OR2', 'C2'): q, piv = door_leaf(fu, k); leaf[k] = q; o = fu.door[k]; ce = fu.h(*[o.mean(0)[0], o.mean(0)[1] / RA]); sill = fu.h(o[:, 0].mean(), (np.abs(o[:, 1]).max() * np.sign(o[0, 1])) / RA); doors[k] = dict(sec='F' if k in ('L1', 'R1') else 'T' if k in ('L2', 'R2', 'C2') else 'C', pivot=[round(float(x), 3) for x in piv], axis='y' if k[0] in 'LR' else 'z', open=round(float((-172 if k[0] == 'L' else 172) if k[0] in 'LR' else (-1 if k[1] == 'L' or k == 'C2' and 0 else 1) * 118), 1), sill=[round(float(x), 3) for x in sill], side=int(np.sign(ce[0])))
B = all_bits(fu, foils, cl, W); B['holdDoor'] = leaf.pop('C2'); 
for k, v in dict(outerWing=LW, innerWing=LT.move(t=(6.3, -2, 0)), mound=mound(), wingTip=WT, stabTip=ST, finTip=FT, engine=E1, noseGear=NG, mainGear=MG2).items(): B[k] = v; [b.update(E=np.maximum(b['E'], .55 if k in ('outerWing', 'engine') else 0 if k == 'mound' else .4)) for b in v.b]

# ---- press onto the ground, light, save
info = dict(poses={}, seats=seats, doors=doors, floor=FL, spans=dict(F=[-19.7, -8.8], C=[-8.75, 4.2], T=[4.25, 19.7])); out = []; quat = lambda R: (lambda m: [round(float(x), 6) for x in m])(__import__('mathutils').Matrix(R.tolist()).to_quaternion()[:]); names = dict(F=F.p, C=C.p, T=S.p); arr = []
RL = euler(0, .13, .27); LT.move(t=(-6.3, 2, 0)); PL = np.concatenate([b['P'] for b in LT.b if b['lod'] in (1, 2)]); tL = settle(RL, PL, .30); press(LT, RL, tL); LT.move(t=(6.3, -2, 0)); tL = tL + RL @ [-6.3, 2, 0]; press(LI, RC, tC); press(LS, RC, tC); aL = LI.finish(); arr += [('wingL', aL, (RC, tC), {}, dict(err=[.0015, .022, .11])), ('stubL', LS.finish(), (RC, tC), {}, dict(far=60))]
for k, p in names.items():
    R, t = POSE[k]; press(p, R, t); a = p.finish(); P = a['P'][np.unique(a['F'][a['lod'] >= 1])]; P = np.r_[P, aL['P'][np.unique(aL['F'][aL['lod'] >= 1])]] if k == 'C' else P; lay = P @ R.T + t; hh = P[np.unique(ConvexHull(P).simplices)]; d = np.array([[np.cos(u) * np.sqrt(1 - v * v), v, np.sin(u) * np.sqrt(1 - v * v)] for v in np.linspace(-1, 1, 11) for u in np.arange(0, 2 * PI, PI / 8)]); ii = np.unique((hh @ d.T).argmax(0)); q = quat(R); info['poses'][k] = dict(p=[round(float(x), 4) for x in t], q=[q[1], q[2], q[3], q[0]], pts=[[round(float(x), 3) for x in v] for v in hh[ii]]); print(k, 'lowest', lay[:, 1].min().round(3), 'tris', len(a['F']), 'box', lay.min(0).round(2), lay.max(0).round(2)); arr.append((k, a, (R, t), {}, dict(err=[.0015, .022, .11])))
for k, q in leaf.items(): arr.append((k, q.finish(), None, {}, dict(far=40)))
AT = dict(innerWing=(-6.3, 2, 0), outerWing=(-13.6, 3.2, 2.7), wingTip=(16.6, 3.6, 4.2), stabTip=(-4.8, 5, 18.4), finTip=(0, 12, 18.5), engine=(4.90, 1.36, -3.68), noseGear=(0, 1, -15.4), mainGear=(-2.9, 1.2, .35)) # where they sat on the aircraft
for k, q in B.items():
    big = k in ('outerWing', 'innerWing', 'engine'); lo, hi = q.bounds(); c_ = (lo + hi) / 2 if not k.startswith('seat') else np.zeros(3); q.move(t=-c_); a = q.finish(); ok = (a['lod'] >= 1) & (a['lod'] < 3); P = a['P'][np.unique(a['F'][ok if ok.sum() > 8 else a['lod'] < 3])]; rs, pts = rests(P, 1 if k.startswith('seat') or k.startswith('quilt') or k.startswith('vest') or k in ('slide', 'wires', 'hose', 'outerWing') else 3, up=k == 'outerWing')
    if k.startswith(('quilt', 'vest')) or k in ('slide', 'wires', 'hose'): rs = [[0, 0, 0, 1]]
    if k == 'innerWing': rs = [[*(lambda q: [q[1], q[2], q[3], q[0]])(quat(RL))]]
    if k == 'mound': rs = [[0, 0, 0, 1]]
    at = {'at': [round(float(x), 3) for x in c_ + AT[k]]} if k in AT else {}
    arr.append((k, a, (RL, tL + RL @ c_) if k == 'innerWing' else None, dict(**at, rest=rs, pts=pts, size=[round(float(x), 2) for x in hi - lo]), dict(far=600 if k == 'innerWing' else 420 if k in ('mainGear', 'noseGear') else 260 if big else 60 if k in ('mound', 'hullPart', 'flap', 'cowl') else 24, err=[.0015, .02, .07])))
import time; t0 = time.time(); by = {k: a for k, a, *_ in arr}; cw = [by['C'], by['wingL']]; n0 = len(cw[0]['P']); one = {k: np.concatenate([a[k] for a in cw]) for k in ('P', 'N', 'lod')}; one['F'] = np.r_[cw[0]['F'], cw[1]['F'] + n0] # the hull and its left wing shade each other
shade([(one, (RC, tC))] + [(a, pl) for k, a, pl, m, o in arr if k not in ('engine', 'C', 'wingL')], 40, 2.4); [cw[0].update({k: one[k][:n0]}) or cw[1].update({k: one[k][n0:]}) for k in ('ao', 'aob')]; shade([(a, pl) for k, a, pl, m, o in arr if k == 'engine'], 40, .9)
for k, a, pl, m, o in arr:
    if k not in ('F', 'C', 'T', 'wingL', 'stubL', 'innerWing', 'mound'): a['ao'] = .38 + .62 * a['ao']; a['aob'] = .38 + .62 * a['aob']
print('light', round(time.time() - t0), 's')
save(W, [(k, a, m, o) for k, a, pl, m, o in arr], info); print('pieces', len(arr))
