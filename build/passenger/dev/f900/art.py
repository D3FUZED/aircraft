# art.py: the small pictures of the Falcon 900 that need sharper pixels than the body has: the glass of the cockpit with its black gasket and the light frame inside, the cabin windows with their ring and some shades half down, the landing lamps, the treads of the stairs, grilles and plates. shape.py lays them on the shape, paint.py draws them. They are the same in every livery.
from core import *
from skin import RAMPS
W_, H_ = 2048, 1024; PX = 150; GASKET = .014 # pixels a metre; width of the black edge round a pane
LAND, ICE, DOT = (7.71, 1.263), (7.45, 1.53), (8.91, 1.865) # middles (x, z) of the landing lamp, the ice lamp and the dot over the right wing
RING, GLASS_, BLACK_ = (.030, 2.35), (.275, .357), (27, 28, 29)
def oval(a, b, n=22, p=2.6): return [(a * math.copysign(abs(math.cos(t)) ** (2 / p), math.cos(t)), b * math.copysign(abs(math.sin(t)) ** (2 / p), math.sin(t))) for t in 2 * math.pi * (np.arange(n) + .5) / n]
SHADES = {1: '010020010301', -1: '100103001020'} # for each window from the front: 0 clear, 1 shade half down, 2 a third, 3 nearly shut
TILES = {} # name -> (from, to) along and up, in metres
OTHER = dict(tread=(0, .58, 0, .32), louvres=(0, .66, 0, .21), grille=(0, .32, 0, .30), vent=(0, .12, 0, .12), plate=(0, .092, 0, .082), slats=(0, .62, 0, .18), gloom=(0, .42, 0, .04), soot=(0, .30, 0, .04)) # louvres and slats are drawn at twice their size, for sharper lines

def lay(M, B, S, WIN, WZ): # gives every piece of glass its place in these pictures instead of one even colour
    for k, g in B.panes.P.items(): u = g['uv'] * [1, -1]; TILES['p' + k] = tuple(np.stack([u.min(0) - GASKET - .012, u.max(0) + GASKET + .012], 1).ravel())
    w, h = GLASS_[0] / 2 + RING[0] + .008, GLASS_[1] / 2 + RING[0] + .008
    for k in range(4): TILES[f'win{k}'] = (-w, w, -h, h)
    TILES['land'] = (-.465, .465, -.182, .182); TILES['ice'] = (-.045, .045, -.045, .045)
    def flat(at): # (x, t) on the skin -> metres from a middle, as on_skin of shape.py has them
        t = B.at(*at); q = S.F.to((at[0], t)); g = np.linalg.norm(B.P(at[0], t + .01) - B.P(at[0], t - .01)); h = np.linalg.norm(np.diff(S.F.to([(at[0], t - .01), (at[0], t + .01)]), axis=0)); return lambda p: (S.F.to((p[0], math.atan2(p[2] - float(B.centre(p[0])), p[1]))) - q) * [1, g / h]
    F = {k: flat(v) for k, v in dict(land=LAND, ice=ICE, dot=DOT).items()}
    def which(P, sd):
        c = P.mean(0)
        if c[0] < 3.7 and c[2] > 2.3: n = min(B.panes.P, key=lambda k: float(B.panes.far(c[None], B.panes.P[k])[0]) + abs((c - B.panes.P[k]['c']) @ B.panes.P[k]['n'])); g = B.panes.P[n]; return 'p' + n, [((p - g['c']) @ g['u'], -(p - g['c']) @ g['v']) for p in P]
        i = int(np.argmin(np.abs(np.array(WIN) - c[0])))
        if abs(c[2] - WZ) < .25 and abs(WIN[i] - c[0]) < .2: return 'win' + SHADES[sd][i % 12], [(p[0] - WIN[i], p[2] - WZ) for p in P]
        big = F['land'](c); k = 'land' if abs(big[0]) < .475 and abs(big[1]) < .19 else min(('ice', 'dot'), key=lambda k: abs(c[0] - dict(ice=ICE, dot=DOT)[k][0])); return ('ice' if k == 'dot' else k), [F[k](p) for p in P]
    o = M.part['fuselageskin']; N_ = {}
    for i, (P, N, mat, place, Q) in enumerate(o.T):
        if place == '~glass': sd = 1 if P[:, 1].sum() > 0 else -1; n, q = which(P * [1, sd, 1], sd); N_[n] = N_.get(n, 0) + 1; o.T[i] = (P, N, mat, '~' + n, A(q))
    TILES.update(OTHER); print('glass:', N_); pos, size = pack(); M.place('art', PX, (0, size[0], 0, size[1])); old = M.layout
    def layout(*a, **k):
        old(*a, **k); s = M.sheet; q = s['art']; ka, kb = q['ka'], q['kb']
        for n, (x, y) in pos.items(): a0, a1, b0, b1 = TILES[n]; s['~' + n] = dict(x=q['x'] + x * ka, y=q['y'] + y * kb, ka=ka, kb=kb, a0=a0, a1=a1, b0=b0, b1=b1)
        return s
    M.layout = layout
def pack(wide=2.9): # rows of pictures; those of glass come first, then the others
    pos, x, y, h, w = {}, 0, 0, 0, 0
    for g in ([n for n in TILES if n not in OTHER], list(OTHER)):
        for n in sorted(g, key=lambda n: TILES[n][2] - TILES[n][3]):
            a = TILES[n][1] - TILES[n][0] + .02
            if x + a > wide: x, y, h = 0, y + h, 0
            pos[n] = (x, y); x += a; h = max(h, TILES[n][3] - TILES[n][2] + .02); w = max(w, x)
        if g[0] not in OTHER: x, y, h = 0, y + h, 0; pack.glass = y
    return pos, (w, y + h)
def settings(M, T): # for the pipeline: which part of the small picture is copied, and which part of it is glass
    q = M.sheet['art']; x0, y0, x1, y1 = int(q['x']) - 3, int(q['y']) - 3, int(q['x'] + (q['a1'] - q['a0']) * q['ka']) + 3, int(q['y'] + (q['b1'] - q['b0']) * q['kb']) + 3; g = q['y'] + pack.glass * q['kb'] - 1.5
    return dict(tiles={T + 'm.png': [[int(r['x']) - 4, int(r['y']) - 4, int(r['x']) + 36, int(r['y']) + 68] for r in (M.sheet['~' + n] for n in RAMPS)] + [[x0, y0, x1, y1]]}, farglass=dict(within=6, pic='^%sm\\.png$' % T, box=[x0 / W_, 1 - g / H_, x1 / W_, 1 - (y0 - 2) / H_], round=.012))

def inset(L, D): # an outline whose edges move inwards, each by its own distance
    L = A(L); e = unit(np.roll(L, -1, 0) - L); a = (L[:, 0] * np.roll(L[:, 1], -1) - np.roll(L[:, 0], -1) * L[:, 1]).sum(); n = np.stack([-e[:, 1], e[:, 0]], 1) * (1 if a > 0 else -1); c = (n * L).sum(1) + A(D); o = []
    for i in range(len(L)): j = i - 1; o.append(np.linalg.solve(A([n[j], n[i]]), A([c[j], c[i]])))
    return A(o)
def draw(img, M, B): # img: Painter.img of a picture of its own
    from paint_kit import Area
    at = lambda n: Area(img, M.sheet['~' + n]); full = lambda n: [(TILES[n][i], TILES[n][j]) for i, j in ((0, 2), (1, 2), (1, 3), (0, 3))]; box = lambda x, y, w, h, r=.006: rounded(x - w / 2, x + w / 2, y - h / 2, y + h / 2, r, 2); ring = lambda x, y, r, n=20: [(x + r * math.cos(t), y + r * math.sin(t)) for t in np.linspace(0, 2 * math.pi, n, endpoint=False)]
    for k, g in B.panes.P.items():
        a = at('p' + k); L = g['uv'] * [1, -1]; e = np.roll(L, -1, 0) - L; m = g['m'] * [1, -1]; world = m[:, :1] * g['u'] - m[:, 1:] * g['v'] # which edges lie above, which in front
        up, fore = world[:, 2] > .5, (world[:, 0] < -.35) & (np.abs(world[:, 2]) < .5); a.fill(full('p' + k), BLACK_); a.fill(corners(L, .030, 5), (70, 77, 73), top=(104, 112, 104)); I = inset(L, np.where(up, .018, np.where(fore & (k != 'centre'), .014, .006))); C = corners(I, .040, 5); a.fill(C, (15, 18, 18), top=(27, 33, 32))
        x0, y0 = I.min(0); x1, y1 = I.max(0); w, h = x1 - x0, y1 - y0; clip = a.img.copy(); q = lambda *P: [(x0 + w * u, y0 + h * v) for u, v in P]
        if k == 'middle': a.fill(q((.42, 0), (.44, .34), (.50, .50), (.55, .54), (.56, .70), (.62, .78), (.74, .78), (.80, .70), (.80, .54), (.86, .48), (.90, 0)), (40, 43, 42), .02) # the back of a seat
        if k == 'front': a.fill(q((0, 0), (0, .16), (.40, .22), (1, .13), (1, 0)), (37, 39, 37), .02); a.line(q((0, .165), (.40, .225), (1, .135)), .008, (66, 70, 66), soft=.01) # the cover over the instruments
        if k == 'centre': a.fill(q((0, 0), (0, .16), (1, .16), (1, 0)), (37, 39, 37), .02); a.line(q((.5, .16), (.5, 1)), .010, (52, 57, 54), soft=.01)
        if k == 'rear': a.fill(q((.30, 0), (.40, .62), (1.1, .30), (1.1, 0)), (34, 40, 41), .03)
        mask = Area(np.zeros_like(a.img), a.q); mask.fill(C, (1, 1, 1)); a.img[:] = clip * (1 - mask.img) + a.img * mask.img # nothing of it on the frame
    for k in range(4):
        a = at(f'win{k}'); g, o = oval(GLASS_[0] / 2, GLASS_[1] / 2, 40, RING[1]), oval(GLASS_[0] / 2 + RING[0] - .0075, GLASS_[1] / 2 + RING[0] - .0075, 40, RING[1]); a.fill(full(f'win{k}'), (243, 243, 241)); a.fill(o, (226, 228, 228), top=(176, 179, 181)); a.line(o, .005, (168, 170, 171), closed=True); a.fill(oval(GLASS_[0] / 2 + .005, GLASS_[1] / 2 + .005, 40, RING[1]), (92, 95, 97)); a.fill(g, (18, 21, 23), top=(34, 39, 42))
        low = (None, -.015, .055, -.115)[k]
        if low is not None: P = [(x, y) for x, y in oval(GLASS_[0] / 2 - .008, GLASS_[1] / 2 - .008, 60, RING[1]) if y > low]; a.fill(sorted(P, key=lambda p: math.atan2(p[1] - low - .02, p[0])), (150, 147, 138), top=(120, 118, 112)); w = max(p[0] for p in P if p[1] < low + .03); a.line([(-w, low), (w, low)], .010, (182, 179, 170))
    a = at('land'); a.fill(full('land'), (243, 243, 241)); a.fill(oval(.447, .1665, 48, 2.05), (74, 77, 78)); I = oval(.424, .142, 48, 2.05); a.fill(I, (236, 238, 235), top=(208, 214, 212)); a.line(I, .006, (120, 124, 124), closed=True); a.fill([(x, y) for x, y in I if x > .10], (150, 161, 158), top=(186, 196, 192)); a.line([(.10, -.135), (.075, .0), (.10, .135)], .008, (112, 120, 119)); x = .235 # white inside; at the rear end the round lamp behind its own rim
    for r, c, t in ((.108, (96, 104, 104), None), (.099, (176, 186, 184), (232, 238, 235)), (.052, (206, 213, 212), (250, 252, 250)), (.024, (252, 252, 244), None)): a.fill([(u, v) for u, v in ring(x, .004, r, 28)], c, top=t)
    a = at('ice'); a.fill(full('ice'), (243, 243, 241)); a.fill(ring(0, 0, .0335), (104, 107, 110)); a.fill(ring(0, 0, .029), (64, 67, 70)); a.fill(ring(0, 0, .023), (138, 146, 150), top=(196, 203, 206)); a.fill(ring(0, 0, .009), (244, 246, 240))
    a = at('tread'); a.fill(full('tread'), (104, 97, 89)); [a.line([(-.01, y), (.60, y)], .009, (128, 120, 110)) for y in np.arange(.012, .32, .020)]
    a = at('louvres'); a.fill(full('louvres'), (196, 199, 199)); a.ring(box(.33, .105, .652, .202, .012), .008, (140, 143, 145))
    for x in (.176, .484): a.fill(box(x, .105, .264, .142, .012), (86, 89, 91), top=(66, 69, 71)); [a.line([(x - .126, y), (x + .126, y)], .010, (112, 115, 117)) for y in (.070, .105, .140)]
    a = at('grille'); a.fill(full('grille'), (30, 31, 33)); [a.line([(x, .014), (x, .286)], .008, (66, 69, 72)) for x in np.arange(.030, .30, .026)]; a.line([(.012, .15), (.308, .15)], .008, (88, 91, 93)); a.ring(box(.16, .15, .314, .294), .008, (112, 115, 117))
    a = at('gloom'); G_ = [(-.02, 128, 131, 134), (.05, 104, 107, 110), (.14, 72, 74, 77), (.24, 42, 43, 46), (.34, 20, 20, 22), (.44, 9, 9, 10)]; [a.fill([(x, 0), (x + .0068, 0), (x + .0068, .04), (x, .04)], tuple(float(np.interp(x, [g[0] for g in G_], [g[k] for g in G_])) for k in (1, 2, 3))) for x in np.arange(0, .42, .0066)]; a.fill([(0, 0), (.013, 0), (.013, .04), (0, .04)], (52, 54, 57)) # a duct from its mouth, with the dark joint behind the bright lip, to where nothing is seen any more
    a = at('soot'); G_ = [(0, 176, 172, 162), (.05, 160, 155, 144), (.12, 106, 102, 95), (.20, 44, 43, 41), (.27, 14, 14, 15), (.31, 9, 9, 10)]; [a.fill([(x, 0), (x + .0068, 0), (x + .0068, .04), (x, .04)], tuple(float(np.interp(x, [g[0] for g in G_], [g[k] for g in G_])) for k in (1, 2, 3))) for x in np.arange(0, .30, .0066)] # the inside of a nozzle
    a = at('slats'); a.fill(full('slats'), (206, 209, 209)); a.ring(box(.31, .09, .604, .164, .010), .007, (156, 159, 161)); [(a.line([(x + .040, .028), (x - .012, .152)], .020, (164, 167, 169)), a.line([(x + .056, .028), (x + .004, .152)], .014, (228, 230, 229))) for x in np.arange(.052, .575, .057)] # light slats with thin shadows
    a = at('vent'); a.fill(full('vent'), (206, 208, 207)); a.ring(box(.06, .06, .114, .114), .006, (138, 141, 143)); [a.line([(.018, y), (.102, y)], .009, (132, 136, 138)) for y in (.03, .05, .07, .09)]
    a = at('plate'); a.fill(full('plate'), (164, 167, 169), top=(192, 195, 197)); a.ring(box(.046, .041, .087, .077), .005, (118, 121, 124)); [a.dot((x, y), .004, (84, 87, 90)) for x in (.012, .08) for y in (.011, .071)]; [a.dot((.046 + d, .041), .003, (70, 73, 76)) for d in (-.012, .012)]
