# paint.py: the white picture of the Citation XLS or, with TYPE=c56p in front, of the XLS+, drawn on the places that shape.py made. All lines from the numbers of form.py and shape.py, and from what the photos show: this aircraft is very smooth, so most lines are faint.
# Lines are metres wide: a joint .01, a door .014. No names, numbers or marks: the paint kit puts them on.
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from shape import *; BARE = METAL; from paint_kit import * # BARE: how far the wing's metal edge reaches back
SOFT = (208, 209, 208); LIGHT = (251, 251, 250); SLATE = (112, 120, 130); HAIR = (235, 236, 235); FRAME = (153, 158, 168)
_line = Area.line
def thin(s, L, w=.01, c=LINE, closed=False, soft=0.): # a gap between two plates: hair-thin and dark, and the edge of the plate beside it catches the light
    if w <= .016 and soft == 0 and c in (SEAM, LINE): _line(s, L, w * 1.9, LIGHT, closed); w *= .62; c = (118, 121, 124) if c == SEAM else (172, 174, 175)
    return _line(s, L, w, c, closed, soft)
Area.line = thin
def run():
    M.layout(); p = Painter(M); b = B; rr = lambda x0, x1, z0, z1, r=.03, n=4: dense(rounded(x0, x1, z0, z1, r, n), .06)
    for sd in (1, -1):
        n = 'LR'[sd < 0]; a = p['body' + n]; body = lambda L: p.on_body(S, L, sd); side_ = lambda L: body(zy(L)); low = lambda L: body(b.yu(L))
        hoop = lambda x, c=FAINT, w=.009, t0=-HP, t1=HP: a.line(body([(x, t) for t in np.linspace(t0, t1, 50)]), w, c)
        # ---- body: the plates' joints hardly show. The nose cone's joint is in the shape's own ring
        hoop(.32 if PLUS else .305, LINE, .009); PLUS or hoop(.70, (238, 239, 238), .007)
        for x in (3.30, 5.05, 7.05, 11.90): hoop(x)
        hoop(8.88, FAINT, .009, -HP, .1); hoop(12.96, FAINT)
        a.rivets(body([(14.02 + .10 * (t + HP) / 2, t) for t in np.linspace(-1.25, .55, 24)]), .055, .006, LINE) # the row of screws round the tail cone
        for z, x0, x1 in ((2.50, 3.30, 9.9), (1.62, 3.0, 9.9)): a.line(side_([(x, z) for x in np.linspace(x0, x1, 50)]), .007, FAINT)
        f = b.fairing; edge = [(x, f.edge(x, b)) for x in np.linspace(3.0, 11.6, 260)]; a.line(body([(x, t + .006) for x, t in edge]), .016, (226, 227, 226), soft=.012); a.line(body([q for q in edge if q[0] < 6.2]), .010, (206, 207, 206), soft=.006); a.rivets(body([(x, t - .035) for x, t in edge if x > 5.0]), .09, .004, HAIR) # upper edge of the belly fairing, with screws along it
        # nose: two short dark strips and a dark round spot on each side, the caps of the two luggage locks
        for x, z in (([(.92, 1.21), (1.43, 1.21)] if sd > 0 else [(.92, 1.02), (1.41, 1.02)]) if PLUS else ([(.84, 1.235), (1.28, 1.235)] if sd > 0 else [(.87, 1.02), (1.36, 1.02)])): a.line(side_([(x, z - .024), (x + .004, z + .024)]), .011, (96, 100, 104)); a.line(side_([(x + .012, z - .022), (x + .016, z + .022)]), .007, STEEL)
        px_, pz_ = (.813, 1.46) if sd > 0 else (.843, 1.27); a.dot(side_([(px_, pz_)])[0], .014, BLACK); a.ring(side_(ring(px_, pz_, .024, f=lambda L: L)), .006, SOFT)
        for x, z in ((4.86, 1.585), (3.02, 1.60)) if sd > 0 else ((4.86, 1.585),): a.dot(side_([(x, z)])[0], .040, (199, 203, 207)); a.ring(side_(ring(x, z, .040, n=16, f=lambda L: L)), .006, LINE); [a.dot(side_([(x + i, z + j)])[0], .005, DARK) for i, j in ((0, .013), (.013, -.008), (-.013, -.008))] # the static ports: light round plates with small holes
        # what is glass, rubber, metal or a hole close by, drawn once more under it: the shape for far away has only this picture there, and later paints see where they may not go
        a.fill(body([(1.655, HP), (1.665, B.over(1.665, .10)), (1.70, B.over(1.70, .33)), FL_, FU_, *FT_, *crown(2.285, 1.72, 6)]), FRAME); a.fill(body(round_(PANE1, (.012, .02, .03, .03, 0, 0, 0, .012), 3)), GLASS)
        for q, r in ((PANE2, (.055, .03, .025, .025)), (PANE3, (.02, .02, .018, .015))): a.fill(body(round_(dirs(q), r, 3)), GLASS)
        for x, z in (WL if sd > 0 else WR): a.fill(body(zy(barrel(x, z))), GLASS)
        for q, w in ([(DOOR, .018)] if sd > 0 else [(EXIT, .024)]): a.ring(body(S.F.grow(zy(q), w / 2)), w, (190, 193, 195))
        if sd < 0: oval = lambda x0, x1, z, h: rounded(x0, x1, z - h / 2, z + h / 2, h / 2 - .002, 6); a.fill(side_(oval(12.60, 13.28, 2.395, .172)), (176, 184, 194)); a.fill(side_(oval(12.66, 12.92, 2.395, .135)), BLACK); a.fill(side_(oval(13.145, 13.265, 2.395, .11)), BLACK)
        a.fill(low([(LAMP[0] + .082 * math.cos(t), LAMP[1] + .082 * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 14)[:-1]]), (222, 214, 184))
        # belly: plates of the fairing with screws round them, square plates round the lamps, a small inlet behind each lamp
        for y, x1 in ((.30, 10.6), (.80, 9.0)): a.rivets(low([(x, y) for x in np.linspace(5.15, x1, 60)]), .07, .0035, SOFT); a.line(low([(x, y - .012) for x in np.linspace(5.15, x1, 60)]), .006, FAINT)
        for x in (5.15, 6.0, 6.75, 7.55, 8.45, 9.3, 10.1): a.rivets(low([(x, y) for y in np.linspace(0, .80 if x < 9.2 else .55, 12)]), .07, .0035, SOFT)
        a.ring(low(rr(LAMP[0] - .12, LAMP[0] + .12, LAMP[1] - .12, LAMP[1] + .12, .02)), .009, SEAM); [a.dot(low([(LAMP[0] + i * .1, LAMP[1] + j * .1)])[0], .006, SEAM) for i in (-1, 0, 1) for j in (-1, 0, 1) if i or j]; a.fill(low([(6.16 + .055 * math.cos(t), .46 + .030 * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 14)[:-1]]), DARK, .008)
        for x, y, r in ((6.40, .16, .05), (7.15, .17, .05), (7.9, .16, .05), (8.75, .18, .05), (6.62, .30, .07), (7.28, .42, .07), (6.95, .62, .07), (7.62, .60, .07), (9.6, .55, .05), (4.4, .22, .05), (3.05, .15, .05), (2.35, .30, .05)): a.ring(low([(x + r * math.cos(t), y + r * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 14)[:-1]]), .007, SOFT)
        a.line(low([(3.28 + .46 * math.cos(t), .002 + .50 * math.sin(t)) for t in np.linspace(0, math.pi, 40)]), .010, SOFT, soft=.010) # a shallow oval in the belly before the wing, on CS-DXU
        a.ring(low(rr(2.02, 2.72, .14, .34, .03)), .008, SOFT); a.ring(low(rr(3.62, 4.02, .10, .30, .03)), .008, SOFT)
        nb = lambda x0, x1: [(x, -HP + .004) for x in (x0, x1)]; a.line(body(nb(NB[0], NB[2])), .010, SEAM)
        bay = [(x, B.under(x, NH * min(1, .72 + .28 * (x - NB[0]) / .3))) for x in (NB[0], .48, .65, 1.05, NB[1])]; a.line(body([(NB[0], -HP + .004), *bay, (NB[2], B.under(NB[2], NH)), (NB[2], -HP + .004)]), .012, SEAM); a.line(body([(NB[1], -HP + .004), bay[-1]]), .012, SEAM)
        # hatches behind the wing with their latches: fuel on the right, on the left the batteries and the ground power plug
        z_ = lambda L, w, c=HAIR: a.ring(side_(L), w, c)
        if sd > 0:
            z_(rr(8.93, 9.30, 1.03, 1.46), .007); z_(rr(9.36, 9.98, .95, 1.27), .006); [a.line(side_([(x - h * .022, z - v * .018), (x + h * .022, z + v * .018)]), .007, DARK) for x, z, h, v in ((9.46, 1.225, 1, 0), (9.60, 1.215, 0, 1), (9.74, 1.225, 1, 0), (9.88, 1.215, 0, 1), (9.47, 1.02, 1, 0), (9.60, .965, 1, 0), (9.93, .965, 1, 0))]; a.dot(side_([(9.57, 1.09)])[0], .009, DARK) # the battery behind six latches, read from CS-DXV
            z_(rr(11.64, 11.78, 1.245, 1.375, .015), .008, FAINT); a.dot(side_([(11.71, 1.262)])[0], .009, SEAM) # the socket for ground power; its flap opens upwards
        else:
            z_(rr(9.62, 10.22, .90, 1.10, .02), .006); [a.line(side_([(x, z - .019), (x, z + .019)]), .009, DARK) for x, z in ((10.075, 1.06), (10.175, 1.06), (9.66, .985), (9.85, .985))]; a.line(side_([(9.73, 1.015), (9.78, 1.015)]), .008, DARK) # where the fuel hose goes on: hair-thin outline, two groups of latches
            a.ring(side_(ring(3.40, 1.625, .050, n=20, f=lambda L: L)), .006, SEAM); PLUS or a.line(side_([(10.01, 1.675), (10.22, 1.675)]), .016, DARK); a.dot(side_([(12.13, 1.43)])[0], .016, DARK); a.dot(side_([(11.77, 1.51)])[0], .014, DARK)
            z_(rr(9.34, 9.52, .93, 1.08, .03), .007); a.dot(side_([(9.43, 1.055)])[0], .007, SEAM); a.fill(side_(rounded(12.20, 12.65, 1.872, 1.988, .02)), (222, 223, 222))
            for k in range(8): x = 12.243 + .052 * k; a.fill(side_(rounded(x - .015, x + .015, 1.89, 1.97, .012, 3)), BLACK) # the row of upright slots under the exhaust plate
            a.ring(side_(rr(12.570, 13.310, 2.282, 2.508, .11, 8)), .009, LINE)
        z_(rr(12.35, 12.66, 1.55, 1.75, .03) if sd > 0 else rr(12.9, 13.15, 1.75, 1.93, .03), .007)
        # exit, passenger door and hold: their outline inside the grey seal
        if sd > 0: a.ring(side_(dense(DOOR, .08)), .009, SEAM); a.ring(side_(dense(HOLD, .08)), .009, LINE); [a.fill(side_(rounded(x - .056, x + .056, z - .010, z + .010, .009, 3)), DARK) for x, z in ((10.19, 1.535), (10.79, 1.73), (10.83, 1.44))] # the hold's door shows hardly more than its three handles, on CS-DXO
        else: a.ring(side_(dense(EXIT, .08)), .012, SEAM);  a.ring(side_(ring(8.295, 2.455, .040, n=16, f=lambda L: L)), .007, SEAM); a.line(side_([(8.350, 2.462), (8.400, 2.440), (8.425, 2.410)]), .011, (196, 40, 34)); a.fill(side_([(8.408, 2.420), (8.440, 2.424), (8.434, 2.385)]), (196, 40, 34)) # the round handle and the small red arrow that shows which way it turns
        for c_ in S.cuts: (c_.name == 'root pylon' and sd in c_.sides) and a.ring(body(c_.L), .030, (84, 86, 88), .005) # the dark seal where the pylon meets the body
        # ---- wings
        t, u = p[f'wing{n}t'], p[f'wing{n}b']; W1 = lambda L: p.on_wing(WING, dense(L, .25, False), sd, 1); W2 = lambda L: p.on_wing(WING, dense(L, .25, False), sd, -1); xk = lambda k, y: float(WING.P(WING.at(k, y), k, 1)[0]); back_ = lambda y: xk(.997, y)
        t.line(W1([(9.19, .97), (9.03, 2.27), (8.994, 2.66), (8.948, 2.95)]), .014, SEAM); t.line(W1([(8.948, 2.95), (back_(2.955), 2.955)]), .014, SEAM); t.fill(W1([(8.93, 2.965), (back_(2.965), 2.965), (back_(3.062), 3.062), (8.925, 3.062)]), (232, 233, 232)); t.line(W1([(back_(3.065), 3.065), (8.925, 3.065), (8.861, 3.67), (8.702, 4.70), (back_(4.70), 4.70)]), .014, SEAM) # the flaps: only their last strip shows from above
        ail = [(back_(4.745), 4.745), (8.29, 4.74), (8.24, 5.26), (8.08, 7.33), (back_(7.345), 7.345)]; t.line(W1(ail), .014, SEAM); u.line(W2(ail), .014, SEAM)
        for x, y in ((8.262, 5.0), (8.19, 5.95), (8.105, 7.0)): t.fill(W1([(x - .05, y - .02), (x + .03, y - .02), (x + .03, y + .02), (x - .05, y + .02)]), LINE); u.fill(W2([(x - .06, y - .025), (x + .05, y - .025), (x + .05, y + .025), (x - .06, y + .025)]), SOFT)
        if sd > 0: t.line(W1([(back_(4.76), 4.76), (8.70, 4.76), (8.68, 5.15), (back_(5.15), 5.15)]), .010, SEAM); u.line(W2([(back_(4.76), 4.76), (8.70, 4.76), (8.68, 5.15), (back_(5.15), 5.15)]), .010, SEAM)
        x = xk(.34, 6.75); t.ring(W1([(x + .052 * math.cos(q), 6.75 + .052 * math.sin(q)) for q in np.linspace(0, 2 * math.pi, 17)[:-1]]), .009, SEAM); t.line(W1([(x - .03, 6.75), (x + .03, 6.75)]), .009, DARK) # the round cap of the fuel tank. The speed brakes show no line: their gaps are sealed
        for k in (.20, .56): t.line(W1([(xk(k, y), y) for y in np.linspace(1.1, 8.4, 16)]), .007, FAINT); t.rivets(W1([(xk(k + .008, y), y) for y in np.linspace(1.1, 8.4, 16)]), .10, .0035, FAINT)
        for y in (2.6, 4.72, 6.4): t.line(W1([(xk(.12, y), y), (xk(.70, y), y)]), .007, FAINT)
        t.line(W1([(xk(.10, 8.34), 8.34), (back_(8.34), 8.34)]), .010, LINE); u.line(W2([(xk(.10, 8.34), 8.34), (back_(8.34), 8.34)]), .010, LINE) # the tip is a piece of its own
        for y0, y1 in ((1.05, 2.45), (2.75, 4.6), (4.95, 8.2)): t.rivets(W1([(xk(float(np.interp(WING.at(.1, y), *zip(*BARE))) + .012, y), y) for y in np.linspace(y0, y1, 24)]), .075, .0035, SEAM); u.rivets(W2([(xk(float(np.interp(WING.at(.1, y), *zip(*BARE))) + .012, y), y) for y in np.linspace(y0, y1, 24)]), .075, .0035, SEAM)
        # below: the flaps' long front edges, round covers of the tank in two rows, the outline of the well and its door, a plate behind each hinge
        for L_, w in (([(8.93, .96), (8.86, 2.27), (8.80, 2.95)], .026), ([(back_(.97), .97), (8.93, .96)], .016), ([(8.80, 2.955), (back_(2.955), 2.955)], .022), ([(back_(3.065), 3.065), (8.775, 3.065)], .022), ([(8.775, 3.065), (8.55, 4.70)], .026), ([(8.55, 4.70), (back_(4.70), 4.70)], .020)): u.line(W2(L_), w, (74, 74, 73))
        for L_ in ([(8.915, 1.0), (8.846, 2.25), (8.788, 2.92)], [(8.762, 3.10), (8.538, 4.66)]): u.line(W2([(x + .010, y) for x, y in L_]), .007, STEEL) # the open slots of the flaps are dark, with a bright tube in them
        for x, y in ((8.84, 1.35), (8.80, 2.62), (8.72, 3.35), (8.58, 4.42)): u.line(W2([(x - .09, y), (x + .16, y + .012)]), .022, STEEL); u.line(W2([(x - .09, y + .016), (x + .16, y + .028)]), .008, DARK) # and their hinge arms
        for x, y in ((8.262, 5.0), (8.19, 5.95), (8.105, 7.0)): u.fill(W2([(x - .012, y - .035), (x + .02, y - .035), (x + .02, y + .035), (x - .012, y + .035)]), DARK) # the notches of the aileron
        x = xk(.46, 7.72); u.fill(W2([(x - .07, 7.68), (x + .07, 7.68), (x + .07, 7.76), (x - .07, 7.76)]), (88, 90, 92)); [u.line(W2([(x + i, 7.685), (x + i, 7.755)]), .006, (168, 170, 172)) for i in np.linspace(-.05, .05, 6)] # a small grille near each tip
        BARE_ = lambda y: float(np.interp(WING.at(.1, y), *zip(*BARE))); [u.dot(W2([(xk(BARE_(y) - .010, y), y)])[0], .006, c) for k, y in enumerate(np.arange(1.02, 3.6, .045)) for c in [(92, 94, 98) if k % 2 else (236, 238, 240)]] # the screws along the rear edge of the bare metal, from the root to beyond the kink, on CS-DXU
        for y in np.arange(3.62, 7.9, .47): r = .105 - .006 * y; x = xk(.36, y); u.ring(W2([(x + r * 1.35 * math.cos(q), y + r * math.sin(q)) for q in np.linspace(0, 2 * math.pi, 17)[:-1]]), .008, SOFT)
        for x, y in ((6.82, 1.12), (7.06, 1.30), (7.14, 1.02), (7.36, 1.08), (6.86, 1.55), (7.21, 1.71), (7.51, 2.06), (7.33, 2.33), (7.02, 2.12), (7.57, 2.76), (7.55, 3.18), (7.24, 2.90), (8.42, 1.86), (8.40, 2.32), (8.62, 1.95), (8.55, 2.62)): o_ = W2([(x + .085 * math.cos(q), y + .125 * math.sin(q)) for q in np.linspace(0, 2 * math.pi, 25)[:-1]]); u.fill(o_, (237, 237, 238), .004); u.ring(o_, .006, SOFT) # the covers of the tank: large ovals between the ribs, their places from CS-DXU
        for x, y, w in ((7.06, 1.42, .10), (8.36, 1.05, .13), (8.72, 1.52, .10)): u.fill(W2([(x, y - w * .25), (x + .34, y - w * .12), (x + .34, y + w * .12), (x, y + w * .25)]), (231, 228, 222), .05) # a little dirt that the wind has drawn backwards
        for y in np.arange(4.0, 8.0, .62): x = xk(.60, y); u.ring(W2([(x + .085 * math.cos(q), y + .065 * math.sin(q)) for q in np.linspace(0, 2 * math.pi, 15)[:-1]]), .007, SOFT)
        for k in (.215, .55): u.line(W2([(xk(k, y), y) for y in np.linspace(2.75, 8.3, 14)]), .007, FAINT); u.rivets(W2([(xk(k + .01, y), y) for y in np.linspace(2.75, 8.3, 14)]), .10, .0035, SOFT)
        rim_ = lambda a, k=1.012: (HOLE[0] + HOLE[2] * k * math.cos(a), HOLE[1] + HOLE[2] * k * math.sin(a)); u.line(W2([rim_(A3, 1.), P0, (SLOT[1], UP_), rim_(A1, 1.)]), .010, SEAM); u.line(W2([(SPLIT, UP_), rim_(A2, 1.)]), .010, SEAM)
        for y in (3.35, 4.42, 1.35, 2.62): x = 8.70 if y > 3 else 8.76; u.ring(W2([(x - .16, y - .035), (x + .02, y - .045), (x + .02, y + .045), (x - .16, y + .035), (x - .16, y - .035)]), .008, LINE)
        # ---- tailplane: elevator, its tab, the plate in front; the strakes
        T_ = lambda L, top: p.on_wing(TAIL, dense(L, .3, False), sd, top)
        for q, s in (('t', 1), ('b', -1)):
            g = p[f'tail{n}{q}']; g.line(T_([(14.22, .13), (14.20, 1.18), (14.236, 3.18), (14.56, 3.18)], s), .014, SEAM); g.line(T_([(14.80, .08), (14.508, .08), (14.50, 1.34), (14.655, 1.34)], s), .010, SEAM); g.line(T_([(float(TAIL.P(TAIL.at(.34, y), .34, 1)[0]), y) for y in np.linspace(.2, 3.05, 8)], s), .007, FAINT); g.line(T_([(13.76, 3.12), (14.22, 3.12)], s), .009, LINE)
            for y in (.62, 1.85, 2.95): x = float(np.interp(y, (1.18, 3.18), (14.20, 14.235))); g.fill(T_([(x - .035, y - .02), (x + .035, y - .02), (x + .035, y + .02), (x - .035, y + .02)], s), SOFT)
            v = p[f'vent{n}{q}']; v.line(p.on_wing(VENT, [(13.40, .42), (13.42, .62), (14.0, .62)], sd, s), .008, FAINT)
        # ---- fin: rudder with its horn, tab, two hinge covers and lower edge; the fin's joints; the inlet before the fin
        F, G_ = p['fin' + n], p['dorsal' + n]; fz = lambda L: [(x * sd, z) for x, z in L]
        F.line(fz([(14.82, 5.17), (15.05, 5.165), (14.905, 4.96), (15.33, 4.942)]), .014, SEAM); F.line(fz([(15.26, 3.69), (14.97, 3.057), (15.10, 3.057)]), .010, SEAM); F.line(fz([(15.24, 3.69), (15.41, 3.69)]), .010, SEAM); F.line(fz([(14.97, 3.057), (15.26, 3.057)]), .010, SEAM)
        xh = lambda z: float(ALONG(z)) + HINGE * (BACK(z) - float(ALONG(z)))
        for z in (4.883, 4.133, 3.45): k = (xh(z) - xh(z - .07)) / .07; F.line(fz([(xh(z) + .008, z), (xh(z) + .064, z - .056 * k * .8), (xh(z) + .064 - .072 * k, z - .072 - .056 * k * .8), (xh(z - .072) + .008, z - .072)]), .013, DARK) # the notches in the rudder's front edge for its hinges, on CS-DXD and CS-DXV
        F.line(fz([(14.50, 4.90), (14.905, 4.90)]), .008, FAINT); F.line(fz([(14.24, 4.05), (14.93, 4.05)]), .007, FAINT); F.line(fz([(14.78, 5.13), (14.42, 4.74), (13.62, 3.60)]), .008, SOFT)
        for x, z, r in ((13.52, 3.24, .075), (14.33, 2.83, .04), (14.02, 3.05, .04)):
            for g in (F, G_): g.ring(fz([(x + r * math.cos(q), z + r * math.sin(q)) for q in np.linspace(0, 2 * math.pi, 18)[:-1]]), .008, SOFT)
        for k in range(12): u_ = k / 12; x0, x1 = 11.66 + .40 * u_, 12.06; hw = lambda x: .008 + .087 * (x - 11.65) / .555; c_ = int(238 - 74 * u_ ** 1.3); G_.fill(fz([(x0, 2.770 - hw(x0) * .93), (x1, 2.770 - hw(x1) * .93), (x1, 2.770 + hw(x1) * .93), (x0, 2.770 + hw(x0) * .93)]), (c_, c_, c_ + 1), .012) # the air scoop: a sunk ramp, darker the deeper it lies, without any outline
        G_.fill(fz([(12.050, 2.692), (12.196, 2.672), (12.196, 2.864), (12.050, 2.848)]), (30, 31, 33), .003); [G_.line(fz([(12.066, z), (12.190, z + .003 * i)]), .0055, (126, 129, 133)) for i, z in enumerate(np.linspace(2.715, 2.825, 5))]; G_.line(fz([(12.050, 2.692), (12.196, 2.672)]), .008, (204, 206, 208)); G_.fill(fz([(12.196, 2.666), (12.232, 2.672), (12.232, 2.866), (12.196, 2.870)]), (250, 250, 250)) # its rear third is open, with vanes in it
        if sd < 0: q_ = rounded(11.560, 11.750, 2.532, 2.692, .022, 4); G_.fill(fz(grow(q_, .013)), (244, 245, 245)); G_.ring(fz(grow(q_, .016)), .007, LINE); G_.fill(fz(q_), (58, 60, 63)); G_.fill(fz([(11.585, 2.542), (11.745, 2.542), (11.745, 2.662), (11.585, 2.662)]), (36, 37, 39), .008) # the opening above the right pylon, through which the auxiliary engine is reached: CS-DXO and S5-BBC
        G_.line(fz([(12.95, 3.02), (12.95, 2.70)]), .007, FAINT); G_.line(fz([(11.0, 2.80), (11.0, 2.60)]), .007, FAINT)
        # ---- engines: joints with dark screws, hinges and latches of the cover, a small mark low on the front
        for h in 'oi':
            g = p[f'eng{n}{h}']; q = g.q; s = sd if h == 'o' else -sd; V = np.linspace(q['b0'], q['b1'], 30); E_ = lambda L: [(x * s, v) for x, v in L]
            g.line(E_([(9.42, v) for v in V]), .009, LINE); [g.dot(E_([(9.435, v)])[0], .005, SEAM) for v in np.linspace(q['b0'] + .06, q['b1'] - .06, 13)]; [g.dot(E_([(11.015, v)])[0], .004, SEAM) for v in np.linspace(q['b0'] + .05, q['b1'] - .05, 17)]
            g.line(E_([(9.42, -.56), (11.04, -.56)]), .009, SOFT); g.line(E_([(9.42, .52), (11.04, .52)]), .007, FAINT); g.line(E_([(10.35, -.56), (10.35, .52)]), .006, FAINT)
            for x in (9.75, 10.35, 10.85): g.fill(E_([(x - .035, -.575), (x + .035, -.575), (x + .035, -.545), (x - .035, -.545)]), LINE)
            if h == 'o': [g.line(E_([(x, (math.atan2(z - float(POD.centre(x)), .44)) * float(np.max(POD.half(A(E[sd].xs))))) for z in (2.083, 2.127)]), .010, DARK) for x in (9.96, 10.06)]; g.line(E_([(9.30, -.33), (9.305, -.27)]), .010, SEAM); g.ring(E_([(9.92, -.31), (10.10, -.31), (10.10, -.17), (9.92, -.17)]), .007, SOFT)
            o = p[f'horn{n}{h}']; o.line([(11.045 * s, z) for z in (1.9, 2.6)], .010, SEAM); [o.dot((11.075 * s, z), .0055, SEAM) for z in (2.215, 2.268, 2.333, 2.392, 2.438)]; [o.dot((11.50 * s, z), .0055, (112, 116, 120)) for z in (2.215, 2.262, 2.318, 2.367, 2.425)]
        for q, s in (('t', 1), ('b', -1)): p[f'pylon{n}{q}'].line(p.on_wing(PYL, [(9.62, .5), (9.62, 1.3)], sd, s), .007, FAINT); p[f'pylon{n}{q}'].line(p.on_wing(PYL, [(11.0, .5), (11.0, 1.3)], sd, s), .007, FAINT)
        if PLUS and sd > 0: v = p['pylonLb']; v.fill(p.on_wing(PYL, [(10.648, .80), (10.832, .80), (10.832, 1.04), (10.648, 1.04)], 1, -1), (247, 247, 247)); v.fill(p.on_wing(PYL, [(10.67, .82), (10.81, .82), (10.81, 1.02), (10.67, 1.02)], 1, -1), (40, 41, 43)) # an opening under the left pylon, on D-CDCM
    # ---- the inside of the exhaust: the pipe with its rows of rivets, the guide vanes with the twelve dark openings before them, the light chutes
    g = p['pipe']; q = g.q; W_ = 1.3; g.fill([(0, 11.0), (W_, 11.0), (W_, 11.70), (0, 11.70)], (103, 100, 87)); [g.line([(0, x), (W_, x)], .05, c, soft=.04) for x, c in ((11.09, (44, 44, 40)), (11.14, (62, 61, 54)), (11.20, (82, 80, 70)))]; g.line([(0, 11.115), (W_, 11.115)], .008, (178, 180, 180))
    for x in (11.27, 11.295, 11.52): [g.dot((v, x), .0055, (138, 136, 122)) for v in np.arange(.02, W_, .045)]
    for v in (.33, .98): g.line([(v, 11.12), (v, 11.61)], .006, (80, 78, 68)); [g.dot((v + s * .016, x), .005, (138, 136, 122)) for x in np.arange(11.15, 11.6, .035) for s in (1, -1)]
    g = p['core']; cr = lambda r, t: (r * math.sin(t), r * math.cos(t)); circle = lambda r, n=60: [cr(r, t) for t in np.linspace(0, 2 * math.pi, n + 1)[:-1]]; g.fill([(-.22, -.22), (.22, -.22), (.22, .22), (-.22, .22)], (30, 34, 37)); g.fill(circle(.207), (38, 44, 47)); g.ring(circle(.203), .005, (190, 194, 196))
    for r in (.172, .196): [g.dot(cr(r, t), .0016, (120, 126, 128)) for t in np.linspace(0, 2 * math.pi, 73)]
    for t in np.radians(np.arange(30, 391, 60)): g.line([cr(.137, t), cr(.200, t)], .012, (96, 101, 103)); g.line([cr(.137, t + .02), cr(.200, t + .015)], .003, (168, 172, 173)) # six struts
    g.fill(circle(.142), (150, 154, 157)); g.fill(circle(.133), (26, 27, 26)); g.fill(circle(.124), (92, 92, 82)); g.fill(circle(.074), (30, 29, 26)); [g.line([cr(.076, t), cr(.123, t + .06)], .0022, (40, 40, 35)) for t in np.linspace(0, 2 * math.pi, 61)]
    for k in range(12): t = 2 * math.pi * k / 12; u, w = A([math.sin(t), math.cos(t)]), A([math.cos(t), -math.sin(t)]); g.fill([tuple(u * r + w * y) for r, y in ((.118, -.026), (.140, -.0225), (.165, -.0215), (.180, -.0185), (.188, -.0105), (.191, 0), (.188, .0105), (.180, .0185), (.165, .0215), (.140, .0225), (.118, .026))], (9, 11, 14), .003)
    g = p['spoon']; L = [(y, -r) for r, y in (spoon(i) for i in range(11))]; q = g.q; g.fill([(q['a0'] - .02, q['b0'] - .02), (q['a1'] + .02, q['b0'] - .02), (q['a1'] + .02, q['b1'] + .02), (q['a0'] - .02, q['b1'] + .02)], (128, 126, 114)); g.fill([(-.010, -.145), (.010, -.145), (.0045, -.095), (-.0045, -.095)], (70, 69, 62), .006); g.line(L, .0042, (226, 228, 228))
    p.save(f'{ROOT}/dev/{T}', T)
def offset(L, d): # an outline laid flat, d metres further out, corners kept
    L = A(L); c = L.mean(0); e = np.roll(L, -1, 0) - L; keep = np.linalg.norm(e, axis=1) > 1e-6; L = L[keep]; e = unit(np.roll(L, -1, 0) - L); n = np.stack([e[:, 1], -e[:, 0]], 1); n *= np.sign(((L - c) * n).sum(1).mean()); m = unit(n + np.roll(n, 1, 0)); return L + m * d
run()
