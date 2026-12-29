# paint.py: the white picture, drawn on the places that shape.py made. Every line comes from the same numbers as the shape; where the plates join was read off two photos with a grid of metres over them (left side a 2000LX, right side a 2000LXS). Widths in metres. The joints are hairlines of 4 mm that nobody sees from 20 metres (see Fine); dark are only the gaps at the foot of the rudder, before the flaps and round the doors.
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from shape import *; from paint_kit import *
GAP = (134, 137, 139); PANEL = (206, 208, 207); BRASS = (168, 150, 108); BAND = (196, 198, 199); SOFT = (229, 230, 228); SILVER = (204, 207, 210)
class Fine(Area): # joints as they are on a clean aircraft: every light line half as wide as it is written, and with less than half of its darkness. Dark lines and broad bands stay
    def line(s, L, w=.01, c=LINE, closed=False, soft=0.):
        if min(c) >= 140 and w < .03: w, c = w * .55, tuple(243 - (243 - v) * .5 for v in c)
        return Area.line(s, L, w, c, closed, soft)
class Skins(Painter):
    fine = False
    def __getitem__(s, place): return (Fine if s.fine else Area)(s.img, s.sheet[place])
circle = lambda x, z, r, n=18, k=1.: [(x + r * math.cos(t), z + r * k * math.sin(t)) for t in np.linspace(0, 2 * math.pi, n, endpoint=False)]
def drawings(p, b_=B): # what several parts share: the panes with what lies behind them, the cabin windows, hubs, treads, lamps
    a = p['glass']; q = a.q; at = lambda k, L: [(PANE_AT[k] + u, v) for u, v in L]; uv = lambda k, d, r=.03: [(u, -v) for u, v in pane_edge(k, d, r, 5)]
    a.fill([(q['a0'] - 1, q['b0'] - 1), (q['a1'] + 1, q['b0'] - 1), (q['a1'] + 1, q['b1'] + 1), (q['a0'] - 1, q['b1'] + 1)], SILVER) # the silver line that is left round the rubber
    see = {'centre': [], 'front': [], # what shines through from the other side of the cockpit: sky between the posts
        'middle': [([(-.17, -.16), (-.03, .10), (.10, .13), (.20, .13), (.06, -.09)], (122, 135, 136))], 'rear': [([(-.17, -.13), (.01, .10), (.10, .10), (-.05, -.15), (-.12, -.16)], (126, 139, 140)), ([(.00, -.17), (.13, .03), (.18, .02), (.21, -.17)], (116, 129, 130))]}
    for k in B.panes.P:
        w = {'centre': ((104, 115, 112), (146, 160, 160)), 'front': ((84, 94, 93), (124, 138, 140)), 'middle': ((68, 77, 76), (99, 111, 112)), 'rear': ((64, 73, 72), (94, 106, 107))}[k]
        a.fill(at(k, uv(k, .0095)), (30, 31, 32)); sl, Q_ = a._box([(q['a0'], q['b0']), (q['a1'], q['b1'])], .01); shut = a.img[sl].copy(); a.fill(at(k, uv(k, .004)), w[0], top=w[1])
        for L, c in see[k]: a.fill(at(k, L), c, .012)
        if k == 'centre': a.fill(at(k, [(0, -.28), (.145, -.28), (.13, -.12), (0, -.10)]), (76, 85, 83), .03) # the screen over the instruments
        if k == 'front': a.fill(at(k, [(-.30, -.27), (.10, -.27), (.02, -.17), (-.22, -.18)]), (74, 82, 80), .03); a.fill(at(k, [(.02, .30), (.40, .30), (.22, -.20), (-.10, -.12)]), (142, 156, 157), .22)
        if k == 'middle': a.fill(at(k, [(-.24, -.25), (.02, -.25), (-.02, -.13), (-.15, -.16)]), (66, 74, 72), .02); a.fill(at(k, circle(.045, -.115, .058, 20, 1.15)), (62, 68, 67), .02)
        if k == 'rear': a.fill(at(k, rounded(.105, .225, -.21, -.055, .055, 6)), (106, 112, 110), .012); a.line(at(k, [(.03, .10), (-.04, -.05), (-.13, -.18)]), .026, (54, 62, 62), soft=.006) # the back of a seat, a post
        a.img[sl] = np.where(inside(Q_, at(k, uv(k, 0)))[..., None], a.img[sl], shut) # nothing of it lies on the rubber
    a = p['cabin']; q = a.q; a.fill([(q['a0'] - 1, q['b0'] - 1), (q['a1'] + 1, q['b0'] - 1), (q['a1'] + 1, q['b1'] + 1), (q['a0'] - 1, q['b1'] + 1)], SILVER)
    seat = lambda u, v: (lambda f: (u / max(f, 1), v / max(f, 1)))((abs(u / (GW / 2 - .040)) ** 2.5 + abs(v / (GH / 2 - .040)) ** 2.5) ** .4); SEAT = [seat(u, v) for u, v in dense(rounded(-.02, .10, -.20, -.015, .035, 6), .01)] # it ends inside the glass
    for k in range(3): # a smooth silver ring, a thin seal, light grey glass with the far side of the cabin behind it; k 1: the back of a seat, 2: the blind a little down
        W_ = lambda d, k=k: [(k * .32 + u, v) for u, v in oval(0, 0, GW / 2 - d, GH / 2 - d, 60, 2.5)]; cut_ = lambda z0, z1: [(u, min(max(v, z0), z1)) for u, v in W_(.026)]; a.fill(W_(.010), (190, 193, 196)); a.ring(W_(.0015), .003, (182, 185, 188)); a.fill(W_(.020), (74, 78, 80)); a.fill(W_(.0245), (92, 101, 107), top=(136, 149, 158))
        if k == 1: a.fill([(k * .32 + u, v) for u, v in SEAT], (100, 102, 99), .012)
        if k == 2: a.fill(cut_(.108, 1), (178, 180, 176), .004)
        ring_ = W_(.0222); a.ring(ring_, .0045, (74, 78, 80))
    a = p['fan']; a.fill(circle(0, 0, .42, 60), (12, 12, 13)) # 21 broad, nearly black blades with little curve, a grey dome held by 12 screws
    for i in range(21): t = 2 * math.pi * i / 21; E_ = lambda d: [(r * math.cos(t + d + .15 * ((r - .125) / .277) ** 1.5), r * math.sin(t + d + .15 * ((r - .125) / .277) ** 1.5)) for r in np.linspace(.125, .402, 9)]; a.fill(E_(0) + E_(.215)[::-1], (34, 33, 32), .006); a.fill(E_(.0) + E_(.06)[::-1], (46, 44, 42), .01)
    a.fill(circle(0, 0, .1375, 50), (86, 92, 92), top=(116, 123, 123)); a.fill(circle(0, .02, .07, 40), (124, 131, 131), .04); [a.dot((.117 * math.cos(t), .117 * math.sin(t)), .0062, (226, 227, 226)) for t in 2 * math.pi * np.arange(12) / 12]
    a = p['plug']; q = a.q; a.fill([(q['a0'] - 1, -1), (q['a1'] + 1, -1), (q['a1'] + 1, 1), (q['a0'] - 1, 1)], (7, 7, 8)); a.fill(circle(0, 0, .127, 40), (66, 64, 61)); [a.ring(circle(0, 0, r_, 40), w_, c_) for r_, w_, c_ in ((.119, .006, (84, 81, 77)), (.092, .004, (42, 41, 40)), (.060, .005, (80, 78, 75)), (.026, .007, (86, 84, 80)))]; [a.dot((.106 * math.cos(t), .106 * math.sin(t)), .0035, (96, 93, 88)) for t in 2 * math.pi * np.arange(16) / 16] # the blunt end of the plug deep in the nozzle, and black for everything round it
    a = p['grille']; q = a.q; a.fill([(q['a0'] - 1, -1), (q['a1'] + 1, -1), (q['a1'] + 1, 1), (q['a0'] - 1, 1)], (226, 227, 226)); O_ = oval(0, 0, GRILLE[2] - .007, GRILLE[3] - .007, 60, 2.1); a.fill(O_, (20, 21, 22)); keep = a._box([(q['a0'], q['b0']), (q['a1'], q['b1'])], .01); [a.line(L, .0095, (228, 229, 227)) for L in ([(-.12, .002), (.12, .002)], *[[(x - .012, -.09), (x + .012, .09)] for x in (-.066, -.022, .022, .066)])]; a.ring(oval(0, 0, GRILLE[2] - .003, GRILLE[3] - .003, 60, 2.1), .010, (226, 227, 226)); a.ring(O_, .003, (150, 152, 153)) # a dark oval opening with one level and four upright white bars
    a = p['hub']; R0 = .2016; a.fill(circle(0, 0, .21, 60), (160, 163, 166)); a.ring(circle(0, 0, R0 - .012, 60), .004, (108, 110, 112)); a.ring(circle(0, 0, R0 - .024, 60), .007, (188, 191, 194)); a.fill(circle(0, 0, R0 - .034, 60), (104, 105, 107)); a.fill(circle(0, 0, R0 - .040, 60), (132, 133, 135), .010); a.ring(circle(0, 0, .092, 40), .006, (156, 158, 161)) # main wheel: two flange rings, ten large round holes close to the rim, bolts between them, a cap; darkened by the dust of the brakes
    for i in range(10): t = 2 * math.pi * i / 10; x, y = math.cos(t), math.sin(t); a.fill(circle(x * .132, y * .132, .0275, 24), (166, 168, 170)); a.fill(circle(x * .132, y * .132, .0230, 24), (17, 17, 19)); x, y = math.cos(t + .314), math.sin(t + .314); a.fill(circle(x * .150, y * .150, .0062, 10), (184, 186, 188)); a.dot((x * .150, y * .150), .0022, (70, 71, 73))
    a.fill(circle(0, 0, .062, 40), (146, 148, 151)); a.ring(circle(0, 0, .062, 40), .004, (74, 75, 77)); a.fill(circle(0, 0, .026, 24), (168, 170, 173)); a.ring(circle(0, 0, .026, 24), .003, (80, 81, 83))
    for i in range(6): t = math.pi * i / 3; a.dot((math.cos(t) * .045, math.sin(t) * .045), .0045, (84, 85, 87))
    a = p['hubn']; a.fill(circle(0, 0, .12, 50), (206, 208, 210)); a.ring(circle(0, 0, .092, 50), .003, (142, 145, 148)); a.fill(circle(0, 0, .077, 50), (92, 94, 96), .004); a.fill(circle(0, 0, .072, 50), (58, 59, 61), .006); a.ring(circle(0, 0, .036, 30), .004, (120, 122, 125)); a.fill(circle(0, 0, .024, 30), (134, 136, 139)); a.dot((0, 0), .009, (206, 208, 210)) # nose wheel: a wide bright rim round a dark middle, as in all three photos
    for i in range(8): t = math.pi * i / 4; a.dot((math.cos(t) * .056, math.sin(t) * .056), .0062, (160, 162, 165))
    a = p['tread']; box_ = lambda x0, x1: [(x0, -.05), (x1, -.05), (x1, .09), (x0, .09)]; a.fill(box_(-.02, .42), (44, 44, 46)); a.fill(box_(.170, .310), (36, 36, 37), .004); [a.fill(box_(x - .0038, x + .0038), (10, 10, 11)) for x in (.198, .2265, .2535, .282)]; [a.fill(box_(x - .0014, x + .0014), (62, 62, 64)) for x in (.030, .088, .112)] # four clear grooves, and fine rings on the side
    a = p['lampface']; a.fill(circle(0, 0, .08, 40), (58, 59, 60)); a.fill(circle(0, 0, .0550, 40), (188, 190, 190)); a.fill(circle(0, 0, .0505, 40), (70, 73, 75)); a.fill(circle(0, 0, .0470, 40), (132, 139, 143), top=(204, 210, 213)); a.fill(circle(0, 0, .028, 40), (158, 165, 168), .010, top=(196, 202, 204)); a.fill([(-.034, .008), (-.008, .038), (.006, .034), (-.020, .002)], (238, 241, 241), .010); a.fill([(.010, -.036), (.034, -.012), (.028, -.006), (.006, -.028)], (224, 228, 228), .010); a.fill([(-.040, -.012), (.040, -.012), (.036, -.022), (-.036, -.022)], (112, 119, 122), .010); a.fill(circle(0, 0, .006, 20), (232, 232, 222), .003) # a polished bowl
    a = p['bowl']; q = a.q; V = [BOWL(b_.on(*v)[0]) for v in LAMP_OUT(60)]; box_ = [(q['a0'] - 1, -1), (q['a1'] + 1, -1), (q['a1'] + 1, 1), (q['a0'] - 1, 1)] # the landing lamp: an oval glass flush in the skin with a thin dark line round it, satin silver behind it, and the round lamp, hardly to be seen, near its rear end (F-HLXS: only the silver; LXS and D-BOOK: also the lamp)
    a.fill(box_, (206, 208, 208)); a.fill(grow(V, -.005), (96, 99, 101)); a.fill(grow(V, -.0105), (182, 187, 189), .003, top=(206, 211, 213)); a.fill(grow(V, -.05), (196, 201, 203), .05, top=(216, 220, 222))
    at_ = (.125, .004); C_ = lambda r_, n_=48: circle(at_[0], at_[1], r_, n_, .96); a.fill(C_(.100), (166, 172, 174), .004); a.fill(C_(.0955), (188, 193, 195), .003, top=(206, 211, 213)); a.fill(C_(.070), (180, 186, 188), .02, top=(208, 213, 215)); a.fill(C_(.030), (212, 216, 216), .02); a.line([(-.22, .072), (.02, .090)], .008, (228, 232, 233), soft=.012)
    a = p['icelamp']; a.fill(circle(0, 0, .08, 40), (40, 41, 43)); a.fill(circle(0, 0, .0485, 40), (222, 223, 221)); a.fill(circle(0, 0, .0405, 40), (52, 54, 56)); a.fill(circle(0, 0, .0365, 40), (104, 108, 108), top=(146, 151, 152)); a.fill(circle(.006, -.010, .013, 24), (206, 209, 208), .006); a.line([(-.018, .020), (.010, .026)], .006, (190, 195, 197), soft=.004)
    a = p['step']; a.fill([(-.1, -.1), (.7, -.1), (.7, .3), (-.1, .3)], (104, 97, 89)); [a.line([(-.1, y), (.7, y)], .006, (131, 123, 112)) for y in np.arange(.012, .175, .019)]; [a.line([(-.1, y), (.7, y)], .004, (76, 70, 64)) for y in np.arange(.0215, .175, .019)]; a.fill([(-.1, .184), (.7, .184), (.7, .3), (-.1, .3)], (206, 207, 205)) # a brown mat with ribs, with a light front edge (D-BOOK, N918MJ)
    a = p['cone']; m = lambda n: [float(np.interp(n, METAL[0], A(METAL[1])[:, j])) for j in range(3)] # the polished end of the tail, with its rows of rivets
    for t in np.linspace(-.5, .5, 97)[:-1]: a.fill([(t - .001, -.01), (t + .012, -.01), (t + .012, .26), (t - .001, .26)], m(math.sin((t + .005) * 2 * math.pi) * .92 + .10))
    for y in (.014, .078, .134): [a.dot((t, y), .0032, (92, 95, 100)) for t in np.arange(-.49, .5, .026)] # three rows
    [a.line([(t, -.01), (t, .26)], .004, (92, 95, 100)) for t in (-.375, .125, .375)]
def on_mesh(p): # where a place of the skin lies in the picture: found on the triangles themselves, not on the smooth body. A long triangle bends every straight line that is drawn past it otherwise, on the nose above all
    side_T = {}
    for sd, n in ((1, 'bodyL'), (-1, 'bodyR')): T_ = [t for o in M.part.values() for t in o.T if t[3] == n and t[4] is not None]; P, Q = A([t[0] for t in T_]), A([t[4] for t in T_]); e, f = P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]; side_T[sd] = (P[:, 0], np.linalg.inv(np.stack([e, f, unit(np.cross(e, f))], -1)), Q, np.linalg.norm(e, axis=1) + np.linalg.norm(f, axis=1))
    def at(skin, L, sd=1):
        P0, I, Q, l = side_T[sd]; o = []; L = [tuple(v) for v in L]; X3 = side(A([B.P(x, t) for x, t in L]), sd)
        for (x, t), v in zip(L, X3):
            w = np.einsum('nij,nj->ni', I, v - P0); out = np.maximum(np.maximum(-w[:, 0], -w[:, 1]), np.maximum(w[:, 0] + w[:, 1] - 1, 0)) * l; k = int(np.argmin(out * 3 + np.abs(w[:, 2]))); o.append(tuple(Q[k][0] + (Q[k][1] - Q[k][0]) * w[k, 0] + (Q[k][2] - Q[k][0]) * w[k, 1]) if out[k] < .004 and abs(w[k, 2]) < .05 else skin.uv(sd, x, t))
        return o
    return at
def run():
    M.layout(); p = Skins(M); b = B; drawings(p); p.fine = True; p.on_body = on_mesh(p)
    for sd in (1, -1):
        n = 'LR'[sd < 0]; a = p['body' + n]; raw = lambda L: p.on_body(S, L, sd); side_ = lambda L, step=.12, closed=False: raw(b.zy(dense(L, step, closed)))
        up = lambda x, t0=-HP, t1=HP: raw([(x, t) for t in np.linspace(t0, t1, 60)])
        # ---- joints between the plates. All of them faint: an aircraft that is washed every week
        a.line(up(1.715), .008, SEAM); a.line(up(17.60), .010, LINE)
        a.line(up(5.62, b.at(5.62, 1.5), HP), .008, FAINT); a.line(up(10.33, b.at(10.33, 2.40), HP), .007, FAINT)
        level = [(1.745, 2.205), (2.6, 2.185), (3.855, 2.160)]; a.line(side_(level) if sd > 0 else side_([(1.745, 2.205), (2.6, 2.185), (3.855, 2.160), (5.60, 2.160)]), .008, LINE) # the level joint of the nose: from the nose cone to the door, on the right in one line on to the ring behind the cockpit
        if sd > 0: a.line(side_([(4.755, 2.150), (5.62, 2.150)]), .008, LINE)
        a.line(side_([(5.62, 2.37), (10.08, 2.37), (10.17, 2.40), (12.05, 2.468), (13.2, 2.46)]), .009, LINE) # the long joint under the windows
        for x, z0, z1 in (((8.03, .95, 2.37), (10.15, 1.60, 2.39), (7.65, 1.05, 2.05)) if sd > 0 else ((7.67, 1.0, 2.37), (8.05, .95, 2.37), (10.19, 1.60, 2.40), (12.02, 1.30, 2.468))): a.line(side_([(x, z0), (x, z1)]), .008, FAINT if x < 11 else LINE)
        if sd < 0: a.line(side_([(12.84, 1.25), (12.86, 1.7), (12.84, 2.1), (12.80, 2.46)]), .008, LINE)
        a.ring(side_(rounded(7.15, 7.62, 1.40, 1.66, .015), .1, True), .006, FAINT)
        a.line(side_([(13.0, 2.30), (14.3, 2.36), (15.6, 2.44), (17.5, 2.52)]), .007, FAINT)
        for x, t0 in ((3.3, .75), (6.7, .55), (11.6, .55), (13.4, .75)): a.line(up(x, t0, HP), .007, SOFT)
        a.line(raw([(x, b.at(x, 3.46) if b.z_top(x) > 3.49 else HP) for x in np.linspace(5.0, 12.6, 40)]), .007, SOFT)
        # ---- nose: strips against lightning, static plates, the posts between the panes with their screws
        for L in ([(.262, 1.930), (.645, 2.086)], [(.250, 1.735), (.552, 1.735)], [(.290, 1.570), (.690, 1.462)]): a.line(raw([(x, b.at(x, z)) for x, z in dense(L, .012, False)]), .010, (120, 122, 124)) # strips against lightning
        a.line(raw([(x, HP - .01) for x in np.linspace(.24, .57, 12)]), .010, (120, 122, 124))
        a.fill(raw(FLAT([(x, y, b.z_top(x, y)) for x, y in dense([(7.605, .002), (7.605, .042), (7.70, .042), (7.70, .002)], .03, False)])), (74, 76, 79)) # a dark plate behind the large aerial on the roof (LXS)
        a.fill(side_(rounded(3.552, 3.645, 1.602, 1.675, .012), .03, True), BRASS); a.ring(side_(rounded(3.552, 3.645, 1.602, 1.675, .012), .03, True), .008, SEAM); a.dot(side_([(3.60, 1.64), (3.601, 1.64)])[0], .008, DARK)
        a.fill(side_(circle(1.841, 2.023, .026), 9, True), (128, 130, 132)); a.ring(side_(circle(1.841, 2.023, .026), 9, True), .006, DARK) # static ports: a plate, and two small holes on the nose cone
        for x, z in ((1.657, 1.690), (1.700, 1.813))[:2 if sd > 0 else 1]: a.dot(side_([(x, z), (x + .001, z)])[0], .012, DARK)
        # the frame of the cockpit's panes: a plate with a fine edge, and rows of screws beside every pane
        for L in ([(2.330, 2.602), (3.482, 2.632), (3.470, 2.712), (3.398, 2.713), (3.330, 3.110), (3.300, 3.122), (3.000, 3.119)],): a.line(side_(L, .08), .007, PANEL); a.line(side_([(x, z - .010) for x, z in L[:2]], .08), .006, SOFT)
        # ---- cabin windows: see drawings()
        for c in S.cuts: # under every pane and window the skin is painted dark: from far away the lighter shapes show the skin there
            if c.name.startswith(('pane', 'win')) and sd in c.sides: a.fill(raw([tuple(v) for v in (c.L if c.name == 'panecentre' else S.F.grow(c.L, -.020))]), (88, 98, 104) if c.name.startswith("win") else (84, 94, 92)) # what the far models show: as bright as the glass is on average
        # ---- the fairing under the wing: its upper edge is soft, only a hairline; the round lamp or cap in it, the lines round the big oval
        J = [(p_[0], math.atan2(p_[2] - float(b.centre(p_[0])), p_[1])) for c, t in [(c, 1) for c in np.linspace(SLAT, 0, 14)] + [(c, -1) for c in np.linspace(0, SLAT, 14)[1:]] for p_ in [WING.P(WING.meets(b, c, t, 0.), c, t)]]; a.line(raw(J), .005, (132, 135, 137)) # one thin line where the wing comes out of the body
        if sd < 0: a.fill(raw(on_skin(8.372, 1.812, circle(0, 0, .042))), (196, 199, 200)); a.ring(raw(on_skin(8.372, 1.812, circle(0, 0, .042))), .007, SEAM)
        # ---- tail: panels with a row of screws round them, the hatch of the intake
        def panel(L, step=.062, c=(118, 120, 122)): a.ring(side_(L, .05, True), .006, LINE); [a.dot(v, .0062, c) for v in side_(dense(grow(L, -.028), step), 9, True)]
        if sd > 0:
            [a.dot(v, .0035, (200, 201, 201)) for x in (17.57, 17.63) for v in side_([(x, z) for z in np.arange(2.10, 3.30, .05)], 9)]
            panel(rounded(17.82, 18.51, 2.68, 2.97, .06)); [a.fill(side_([(x, z) for x, z in rounded(x0, x0 + .035, 2.82, 2.89, .005)], 9, True), DARK) for x0 in (17.98, 18.13)]; a.line(side_([(18.0, 2.74), (18.17, 2.74)]), .010, SEAM)
            DR = corners([(14.42, 2.42), (14.42, 1.95), (14.455, 1.50), (15.160, 1.645), (15.115, 1.95), (15.09, 2.42)], (.02, .4, .05, .05, .4, .02), 4); a.ring(side_(DR, .06, True), .012, SEAM) # the door of the rear compartment, its upper edge behind the pod
            H_ = [(14.675, 1.930), (14.70, 1.958), (14.76, 1.966), (14.965, 1.940), (14.968, 1.922), (14.76, 1.896), (14.70, 1.902)]; a.fill(side_(H_, .03, True), (150, 152, 154)); a.ring(side_(H_, .03, True), .006, (104, 106, 108)); a.line(side_([(14.72, 1.931), (14.95, 1.931)]), .010, (188, 190, 192)) # its handle in a sunk dish like a drop, a placard, the two hinges
            a.fill(side_(rounded(14.755, 14.83, 1.842, 1.878, .004), 9, True), (214, 215, 214)); [a.line(side_([(14.763, z), (14.822, z)]), .004, SEAM) for z in (1.853, 1.866)]
            for x0, x1 in ((14.49, 14.72), (14.97, 15.06)): a.line(side_([(x, 1.50 + (x - 14.455) * .2057 - .012) for x in (x0, x1)]), .012, DARK)
            for x, z, r_ in ((15.92, 1.962, .026), (17.25, 2.55, .025)): a.fill(side_(circle(x, z, r_), 9, True), DARK); a.ring(side_(circle(x, z, r_ + .004), 9, True), .006, LINE) # two round holes
            [a.line(side_([(16.99, z), (17.11, z)]), .006, (214, 164, 160)) for z in (2.040, 2.022)]; [a.dot(v, .0035, (196, 197, 197)) for v in side_([(13.30 + k * .62, 2.40 - k * .92) for k in np.linspace(0, 1, 24)], 9)] # two lines of small red text; a slanting row of screws before the rear door
        else:
            panel(corners([(17.71, 2.53), (18.19, 2.54), (18.17, 2.80), (18.04, 2.98), (17.75, 2.98)], (.07, .07, .05, .05, .07), 4)); panel(corners([(18.07, 2.86), (18.66, 2.84), (18.69, 3.02), (18.58, 3.16), (18.10, 3.10)], (.05, .05, .04, .05, .05), 4)); a.ring(side_(rounded(18.13, 18.34, 2.905, 3.045, .02), .05, True), .006, LINE); a.fill(side_(circle(18.56, 3.045, .017), 9, True), DARK)
            a.fill(side_(circle(18.095, 2.45, .045), 9, True), DARK); a.ring(side_(circle(18.095, 2.45, .05), 9, True), .010, LINE)
            a.ring(side_(rounded(14.80, 15.11, 1.55, 1.81, .02), .05, True), .009, LINE) # the socket for electricity: latches and hinges
            for x, z in ((14.96, 1.760), (15.06, 1.717), (14.96, 1.703), (14.87, 1.695)): a.fill(side_(rounded(x - .008, x + .008, z - .016, z + .016, .003), 9, True), DARK)
            for x, z in ((15.04, 1.594), (14.90, 1.563)): a.fill(side_(rounded(x - .018, x + .018, z - .008, z + .008, .003), 9, True), DARK)
        # ---- wings. On the upper side the flaps go under the skin, below one sees them whole
        t, u = p[f'wing{n}t'], p[f'wing{n}b']; W1 = lambda L: p.on_wing(WING, dense(L, .25, False), sd, 1); W2 = lambda L: p.on_wing(WING, dense(L, .25, False), sd, -1); at = lambda k, y: (float(WING.P(WING.at(k, y), k, 1)[0]), y)
        for y0, y1 in FLAPS: t.line(W1([at(.995, y0), at(TOP_, y0), at(TOP_, y1), at(.995, y1)] if y0 < 2 else [at(.995, y0), *[at(TOP_, y) for y in np.linspace(y0, y1, 5)], at(.995, y1)]), .009, GAP); u.line(W2([at(.995, y0), *[at(LOW_(y), y) for y in np.linspace(y0, y1, 7)], at(.995, y1)]), .009, GAP)
        q = [at(.995, 6.47), (12.47, 6.47), (13.31, 9.03), at(.995, 9.05)]; t.line(W1(q), .012, SEAM); u.line(W2(q), .012, SEAM)
        for y0, y1, k0, k1 in BRAKES: t.ring(W1([at(k0, y0), at(k0, y1), at(k1, y1), at(k1, y0), at(k0, y0)]), .010, LINE)
        for y in (1.62, 3.79, 5.9, 7.7): c = [at(k, y) for k in (.17, .6)]; t.line(W1(c), .007, FAINT); u.line(W2(c), .007, FAINT)
        for k in (.20, .60): c = [at(k, y) for y in np.linspace(1.4, 9.2, 14)]; t.line(W1(c), .007, FAINT); u.line(W2(c), .007, FAINT)
        t.fill(W1([(11.2 + .055 * math.cos(v), 6.0 + .055 * math.sin(v)) for v in np.linspace(0, 6.28, 16)]), STEEL); t.ring(W1([(11.2 + .055 * math.cos(v), 6.0 + .055 * math.sin(v)) for v in np.linspace(0, 6.28, 16)]), .007, SEAM) # the fuel cap
        for y in (4.3, 5.4, 6.6, 7.8): u.ring(W2([(at(.40, y)[0] + .16 * math.cos(v), y + .10 * math.sin(v)) for v in np.linspace(0, 6.28, 18)]), .007, LINE) # hatches of the tank
        u.line(W2([(x, y) for x, y in legs.HOLE + legs.HOLE[:1]]), .009, LINE)
        if TIP == 'winglet':
            for g, s in ((t, 1), (u, -1)): g.line([(WING.at(.5, 9.34) * sd * s, -x) for x in np.linspace(12.5, 13.7, 5)], .010, LINE)
        # ---- tailplane: the gap round the elevator is a dark strip of its own (rear.py)
        for q, s in (('t', 1), ('b', -1)): g = p[f'tail{n}{q}']; T_ = lambda L: p.on_wing(TAIL, dense(L, .2, False), sd, s); h = lambda k, y: (float(TAIL.P(TAIL.at(k, y), k, 1)[0]), y); g.line(T_([h(.24, .4), h(.24, 3.3)]), .006, FAINT)
        for q, s in (('t', 1), ('b', -1)): # black seal where the pylon meets the pod, and a strip with screws along the body
            g = p[f'pylon{n}{q}']; c_ = np.r_[0, .002, .006, .016, .04, np.linspace(.08, .985, 22)]; end = [(PYL.leaves(POD, c, s) * sd * s, -float(PYL.P(PYL.leaves(POD, c, s), c, s)[0])) for c in c_ if PYL.P(PYL.leaves(POD, c, s), c, s)[0] < 16.62]; g.line(end, .012, (72, 74, 76)); foot = [(v[0], v[1]) for v in ((PYL.meets(b, c, s, 0.), c) for c in c_) if v[0] is not None]; at_ = lambda d: [((q_ + d) * sd * s, -float(PYL.P(q_, c, s)[0])) for q_, c in foot]; g.line(at_(.006), .008, (150, 153, 154)); g.line(at_(.055), .006, LINE); [g.dot(v, .0042, SEAM) for v in dense(at_(.030), .07, False)]
            g = p['troot' + n] if s > 0 else g
        # ---- fin and rudder
        F = p['fin' + n]; Q = lambda L: p.on_fin(FIN, dense(L, .15, False), sd); F.line(Q([(19.40, 6.652), (19.016, 6.652)]), .008, (128, 131, 133)); F.line(Q([(18.99, 6.655), (18.948, 6.585), (18.386, 5.086), (18.160, 4.526)]), .006, SEAM); F.line(Q([(19.030, 6.655), (18.428, 5.087), (18.205, 4.512)]), .006, SEAM); F.line(Q([(18.160, 4.526), (18.30, 4.498), (18.75, 4.470)]), .010, (104, 107, 109)) # the rudder: a fine double line in front, a dark gap at its foot
        for x, z in ((18.868, 6.375), (18.475, 5.340), (18.215, 4.640)): F.fill(Q([(x - .017, z - .022), (x - .006, z + .024), (x + .010, z + .020), (x - .003, z - .024)]), DARK)
        F.line(Q([(16.32, 4.66), (18.10, 6.60)]), .006, FAINT); [F.dot(v, .004, LINE) for v in Q([(16.80 + k * 1.50, 4.99 + k * 1.62) for k in np.linspace(0, 1, 30)])]
        def hatch(x, z, w, h, turn=0., rr=.07): c, e = math.cos(turn), math.sin(turn); L = [(x + u * c - v * e, z + u * e + v * c) for u, v in rounded(-w / 2, w / 2, -h / 2, h / 2, rr, 4)]; F.ring(Q(L + L[:1]), .005, PANEL); [F.dot(v, .0045, LINE) for v in Q(dense(grow(L, -.018), .05))]
        for x, z, w, h, t in (((17.214, 5.09, .26, .23, .5), (17.214, 4.84, .24, .22, .3), (17.985, 5.325, .33, .25, -.25), (18.224, 5.740, .26, .23, .3), (18.00, 6.39, .26, .22, .3), (18.60, 6.29, .30, .20, -.1)) if sd > 0 else ((18.00, 6.39, .26, .22, .3),)): hatch(x, z, w, h, t)
        if sd > 0: L = [(17.640, 5.665), (17.790, 5.795), (18.385, 5.500), (18.350, 5.340), (18.235, 5.325), (17.650, 5.600)]; F.ring(Q(L + L[:1]), .005, PANEL); [F.dot(v, .0045, LINE) for v in Q(dense(grow(L, -.02), .05))]
        for z in (4.058, 4.135, 4.215, 4.360): F.line(Q([(16.16, z), (16.225, z)]), .009, DARK) # marks beside the tailplane's front end: how far it is trimmed
        F.line(Q([(17.06, 3.62), (17.12, 4.0)]), .006, LINE); F.ring(Q(rounded(16.72, 17.0, 3.66, 4.0, .04)), .006, LINE) if sd > 0 else hatch(16.42, 3.98, .21, .14, 0., .03)
        [F.dot(v, .0045, SEAM) for v in Q([(x, 3.345 + (x - 16.4) * -.03) for x in np.arange(16.3, 18.7, .07)])] # a level row where the fin stands on the tail
        [F.dot(v, .005, SEAM) for v in Q([(17.71, z) for z in np.arange(3.35, 4.0, .06)] + [(17.82, z) for z in np.arange(3.35, 4.0, .06)])[::1]]
        # ---- engines: joints of the cowling, the level split, the two cuts beside the reverser's doors
        for h in 'oi':
            g = p[f'eng{n}{h}']; q = g.q; f = sd * (1 if h == 'o' else -1); R_ = float(np.max(POD.half(np.linspace(13.3, 16.8, 80)))); E_ = lambda x, z: (x * f, math.asin(np.clip((z - float(POD.centre(x))) / float(POD.half(x)), -1, 1)) * R_)
            for x, c, w in ((13.555, LINE, .009), (15.74, LINE, .009), (15.88, SEAM, .012)): g.line([(x * f, v) for v in np.linspace(q['b0'], q['b1'], 12)], w, c)
            g.line([E_(x, 2.875) for x in np.linspace(13.3, 15.74, 14)], .009, LINE)
            for z0, z1 in CUTS: g.line([E_(x, z0 + (z1 - z0) * (x - 15.88) / .92) for x in np.linspace(15.88, 16.80, 12)], .017, BLACK) # the two cuts between the doors, black, 1.5 cm wide
            for x in (15.80, 16.0): [g.dot(E_(x, z), .006, SEAM) for z in (2.85, 2.93, 3.00)]
            g.fill([E_(x, z) for x, z in oval(13.455, 2.42, .065, .022, 20, 2.)], BLACK) # an oval vent on both sides of the lip's foot
            if h == 'o' and sd > 0: [g.fill([E_(x, z) for x, z in rounded(x0 - .011, x0 + .011, 2.346, 2.367, .003)], DARK) for x0 in (13.398, 13.431, 13.464)] # three slots, on the left engine only
            if h == 'o' and sd < 0: L = [E_(x, z) for x, z in rounded(14.215, 14.385, 2.445, 2.655, .035, 4)]; g.ring(L, .008, SEAM); [g.dot(v, .004, SEAM) for v in dense(grow(L, -.02), .05)] # a small upright hatch, on the right engine only
    # ---- doors: the broad grey seal, the cut in it, the plates of the handles
    a = p['bodyL']; o = lambda L: p.on_body(S, L, 1); a.ring(o(S.F.grow(zy(dense(DOOR, .06)), .0265)), .053, BAND); a.ring(o(S.F.grow(zy(dense(DOOR, .06)), .053)), .006, SEAM); a.ring(o(zy(dense(DOOR, .06))), .009, (120, 122, 124)) # the joint of the passenger door: one flat grey band
    PL = [(4.243, 1.552), (4.362, 1.552), (4.397, 1.793), (4.257, 1.793)]; a.ring(o(zy(dense(PL, .05))), .007, SEAM); a.fill(o(zy(dense([(4.262, 1.562), (4.345, 1.562), (4.352, 1.606), (4.270, 1.606)], .05))), STEEL); a.line(o(zy([(4.262, 1.560), (4.350, 1.560)])), .008, DARK); a.fill(o(zy(circle(4.300, 1.672, .011))), DARK) # its handle lies flush
    a.line(o(zy(dense([(12.055, 1.27), (12.02, 1.40), (12.02, 2.418), (12.07, 2.468), (12.91, 2.468), (12.93, 2.448), (12.93, 1.40), (12.965, 1.27)], .06, False))), .012, SEAM); a.ring(o(zy(dense([(12.485, 1.352), (12.655, 1.352), (12.640, 1.588), (12.479, 1.588)], .05))), .008, SEAM); a.ring(o(zy(dense([(12.533, 1.355), (12.638, 1.355), (12.626, 1.510), (12.521, 1.510)], .05))), .007, SEAM); a.fill(o(zy(circle(12.575, 1.432, .012))), DARK); a.fill(o(zy([(12.500, 1.352), (12.535, 1.352), (12.532, 1.374), (12.500, 1.374)])), DARK) # the baggage door: plate of the handle
    a.fill(o(zy(rounded(12.413, 12.447, 1.358, 1.470, .004))), BLACK); a.ring(o(zy(rounded(12.305, 12.404, 1.502, 1.577, .003))), .005, PANEL); [a.line(o(zy([(x, z), (x + .035, z)])), .005, SEAM) for x, z in ((12.355, 1.567), (12.352, 1.552), (12.355, 1.528), (12.352, 1.514))]; a.line(o(zy([(12.505, 1.780), (12.579, 1.780)])), .007, SEAM) # a slot and a placard beside it (LX)
    for x, z, r, c in ((4.866, 1.600, .024, DARK), (4.862, 1.478, .022, (206, 203, 194)), (4.976, 1.487, .030, None)): c and a.fill(o(zy(circle(x, z, r))), c); a.ring(o(zy(circle(x, z, r))), .007, SEAM)
    a = p['bodyR']; o = lambda L: p.on_body(S, L, -1); X_ = rounded(8.724, 9.255, 2.161, 3.049, .13, 5); a.ring(o(S.F.grow(zy(dense(X_, .06)), -.025)), .052, (172, 175, 177)) # the exit over the wing never opens in the game
    a.fill(o(zy(circle(8.970, 3.004, .027))), (92, 24, 28)); a.fill(o(zy(circle(8.970, 3.006, .017))), (150, 34, 38)); [a.line(o(zy([(8.970 - e, z), (8.970 + e, z)])), .005, (190, 104, 102)) for z, e in ((2.958, .072), (2.940, .046))] # its handle: a round dark red knob of 5 cm, and two thin lines of red text (N34PC, F-HLXS)
    [a.fill(o(zy(rounded(x, x + .022, 1.47, 1.53, .003))), DARK) for x in (12.15, 12.38)]
    a.ring(o(zy(dense(rounded(12.195, 12.355, 1.43, 1.57, .01), .05))), .007, SEAM) # one hatch between them. Nothing is drawn where fuel and the toilet are guessed (facts.py): two sharp photos show nothing there
    # ---- belly
    for sd in (1, -1):
        a = p['body' + 'LR'[sd < 0]]; o = lambda L: p.on_body(S, L, sd)
        for x in (8.6, 9.7, 11.5): a.line(o([(x, t) for t in np.linspace(-HP, b.under(x, 1.0), 14)]), .007, FAINT)
        for L in (((14.0, 0), (14.0, .24), (14.9, .24), (14.9, 0)),): a.line(o(b.yu(dense(L, .1, False))), .009, LINE)
        E2 = lambda x, y, a_, b_, n_=24: o([(x + a_ * math.cos(t), (b.under(max(8, x + a_ * math.cos(t)), abs(y + b_ * math.sin(t))) if (y + b_ * math.sin(t)) > 0 else -HP)) for t in np.linspace(0, 2 * math.pi, n_, endpoint=False)]) # from below, two photos: oval hatches on the fairing, two dark slots with a round hatch between them, a panel
        for x, y in ((8.55, .62), (9.15, .66), (9.75, .66), (12.15, .55), (12.75, .48)): L = E2(x, y, .13, .085); a.ring(L, .009, SEAM)
        if sd > 0: a.fill(o(b.yu(dense(rounded(10.60, 10.82, .36, .43, .01), .05))), (40, 41, 43)); a.ring(E2(10.70, .20, .07, .07), .009, SEAM); a.fill(o(b.yu(dense([(10.62, .005), (10.80, .005), (10.80, .045), (10.62, .045)], .05))), (40, 41, 43))
        else: a.fill(o(b.yu(dense([(10.62, .005), (10.80, .005), (10.80, .08), (10.62, .08)], .05))), (40, 41, 43)); a.ring(o(b.yu(dense(rounded(9.35, 9.95, .10, .42, .02), .08))), .008, SEAM)
    p.save(HERE, T)
CUTS = ((2.835, 2.812), (3.020, 2.995)) # height of the two cuts beside the doors of the reverser, in front (x 15.88) and at the edge of the nozzle: they run down a little to the rear (N34PC, left)
FLAPS = ((1.56, 3.83), (3.85, 6.35)); TOP_ = .885; LOW_ = lambda y: 1 - float(np.interp(y, [1.28, 3.7, 4.98, 6.44], [.158, .266, .238, .19])); BRAKES = ((1.75, 3.55, .64, .76), (3.90, 5.0, .62, .75), (5.0, 6.03, .62, .75))
if __name__ == '__main__': run()
