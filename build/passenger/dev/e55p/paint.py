# paint.py: the white picture of the Phenom 300, drawn on the places that shape.py made, with the same numbers. Lines are metres wide: a joint .01, a door's seal .035.
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from shape import *; from paint_kit import *; import paint_kit, fin as FN
paint_kit.PANE = ([-1, -.2, 0, .25, .6, 1.], [(27, 28, 29), (32, 33, 34), (39, 40, 42), (53, 55, 57), (75, 78, 81), (97, 100, 104)]) # neutral grey glass, not blue (51704871228, 51259944255)
paint_kit.RUBBERS = ([-1, 0, 1.], [(44, 44, 45), (58, 59, 60), (84, 85, 87)]) # the seals are dark grey, not black (52764209817, 15537899258, 51771356990)
paint_kit.METAL = ([-1, -.55, -.2, -.06, 0, .05, .16, .4, .75, 1.], [(120, 118, 114), (134, 132, 128), (106, 104, 102), (78, 79, 81), (66, 69, 74), (176, 184, 192), (222, 228, 234), (194, 207, 222), (156, 176, 202), (140, 162, 192)]) # bare metal here mirrors a deeper blue above (52764209817, 15537899258)
SEALS = (168, 170, 172); VIS = (166, 164, 159); VIS2 = (207, 206, 202); SCREW = (104, 102, 98); GRILL = (190, 191, 192); MARK = (74, 77, 80)
RED = (178, 44, 40); UNDER = dict(glass=(36, 38, 40), rubber=(50, 51, 53))
def run():
    M.layout(**LAYOUT); p = Painter(M); b = B; zy = b.zy
    for sd in (1, -1):
        n = 'LR'[sd < 0]; a = p['body' + n]; body = lambda L: p.on_body(S, L, sd); dn = lambda L, s=.06: dense([tuple(q) for q in L], s, False); all_round = lambda x0, x1=None, c=FAINT, w=.009, lo=-HP, hi=HP: a.line(body([(x0 + ((x1 or x0) - x0) * (t + HP) / math.pi, t) for t in np.linspace(lo, hi, 60)]), w, c)
        for c in S.cuts: # what is glass or rubber close by, drawn once more under it: the shape for far away has only this picture there
            if sd in c.sides and c.look in UNDER and not c.name.startswith(('pane', 'sealroot')): a.fill(body(S.F.grow(c.L, -.018) if c.name.startswith('win') else c.L), UNDER[c.look]) # under a window's glass the dark stops short of the edge: one point of the picture is over a centimetre here, and dark ones stood out as steps round the glass
        a.fill(body(SEAL_MID), (140, 142, 144)) # the seal round the wing's root, for the farthest shape: only its middle and only grey. The picture has few points there, and black bled out into the white beside it
        all_round(.35, .53, (226, 227, 227), .008) # the nose cone's joint leans back at the top. On white one hardly sees it
        a.line(body([(1.43, HP), *zy(dn([(1.436, 1.60), (1.447, 1.45), (1.455, 1.30), (1.450, 1.235), (1.420, 1.205), (1.36, 1.192), (1.0, 1.165), (.66, 1.120)], .05))]), .008, FAINT) # the rear edge of the large hatch in the nose, with its round lower corner (505211 from Commons)
        for t in np.linspace(-.30, HP, 26): a.dot(body([(1.70, t)])[0], .0042, FAINT) # a seam of small screws behind it
        a.line(body([(.20, .72), (.29, .72), (.37, .72)]), .011, (92, 95, 98)) # two strips on the nose cone that lead lightning away, one on each side
        for x in (1.365, 1.41, 1.455, 1.50): a.line(body(zy([(x, .955), (x + .014, .915)])), .013, DARK) # four short louvres above the door of the nose wheel
        a.line(body(zy(dn([(12.33, 1.50), (12.35, 1.58), (12.39, 1.69), (12.46, 1.83), (12.545, 1.96), (12.60, 2.04), (12.71, 2.14), (12.82, 2.24), (12.98, 2.40), (13.05, 2.47), (13.09, 2.52)], .05))), .009, FAINT) # the joint of the tail cone leans back, measured on both sides
        for x in (8.98, 10.25): all_round(x, lo=.0)
        box_ = lambda x0, x1, z0, z1, r=.02, c=LINE, w=.009, fill=None: (a.fill(body(zy(dense(rounded(x0, x1, z0, z1, r, 3), .08))), fill) if fill else a, a.ring(body(zy(dense(rounded(x0, x1, z0, z1, r, 3), .08))), w, c))
        a.line(body(S.F.dense([NOSE[0], NOSE[1], NOSE[2], NOSE[3], NOSE[4]], .06, False)), .014, SEAM); a.line(body([(x, -HP + .004) for x in np.linspace(.40, 1.79, 24)]), .014, SEAM) # the doors of the nose wheel
        a.line(body(S.F.dense(B.yu([E1, D0, D1]), .08, False)), .012, SEAM); a.line(body(S.F.dense(B.yu([D2, E2]), .05, False)), .012, SEAM) # the door of the leg in the belly
        a.line(body(zy([(.857, 1.370), (.943, 1.396)])), .022, MARK); a.line(body(zy([(1.315, 1.353), (1.405, 1.356)])), .026, (52, 55, 58)); a.line(body(zy([(1.092, 1.16), (1.088, 1.075)])), .022, (44, 46, 49)) # two slots on the nose, one behind the other, and an upright one below them
        a.dot(body(zy([(1.117, 1.238)]))[0], .010, (70, 73, 76)); a.dot(body(zy([(1.766, 1.442)]))[0], .023, (74, 77, 79)); a.dot(body(zy([(1.766, 1.442)]))[0], .017, (128, 131, 132)) # the opening that feels the pressure of the air: a grey disc in a dark ring (c6488d from Commons)
        a.line(body(zy([(2.11, 1.53), (2.19, 1.53)])), .011, (222, 164, 160)) # the red letters above the probe
        if sd > 0: a.line(body(zy([(2.235, 1.700), (2.262, 1.700), (2.280, 1.683), (2.280, 1.664)])), .012, (196, 150, 104)) # a small orange angle below the side window, on the left only
        for c in S.cuts:
            if c.name.startswith('lamp'): a.fill(body(c.L), (196, 199, 204)) # the lamps under the belly, for the shapes far away
            if c.name.startswith('win') and sd in c.sides: (a.ring(body(S.F.grow(c.L, .003)), .021, (203, 206, 208)), a.ring(body(S.F.grow(c.L, .012)), .013, (158, 161, 165))) # the thin bright rim of a window and the dark joint round it
        O_ = B.yu(dense(rounded(9.23, 9.51, .39, .51, .025, 3), .06)); a.fill(body(O_), (206, 207, 207)); a.ring(body(O_), .008, SEAM) # a slatted opening on each side of the belly behind the wing
        for x in np.linspace(9.27, 9.47, 6): a.line(body(B.yu([(x, .405), (x, .495)])), .011, (150, 152, 154))
        if sd > 0:
            L = body(zy(dense(DOOR, .06))); q = p['doorsealL']; q.fill([(-99, -99), (99, -99), (99, 99), (-99, 99)], SEALS); q.ring(L, .010, (120, 123, 126)); q.ring(body(S.F.back(grow(S.F.to(zy(dense(DOOR, .06))), -RUBBER_))), .008, (138, 141, 144)); [q.line(body(zy([(x0, 1.133), (x1, 1.133)])), .024, (112, 116, 120)) for x0, x1 in ((4.24, 4.35), (4.59, 4.71))]; q.line(body(zy([(4.150, 1.108), (4.755, 1.108)])), .024, (212, 214, 215)) # the two hinges in its lower edge, and under them the bright sill
            a.ring(body(S.F.back(grow(S.F.to(zy(dense(DOOR, .06))), -RUBBER_ / 2))), RUBBER_, SEALS); a.line(body(zy([(4.150, 1.108), (4.755, 1.108)])), .024, (212, 214, 215)); [a.line(body(zy([(x0, 1.133), (x1, 1.133)])), .024, (112, 116, 120)) for x0, x1 in ((4.24, 4.35), (4.59, 4.71))] # the same seal as paint, for the lighter shapes, which have no triangles left for it
            a.ring(L, .008, (126, 129, 132)) # the seal of the main door: one flat grey band on the rim of the door, in a place of its own, filled to its border (or the black beside it eats teeth into the edge), because its colour belongs to the operator (OK-AMR has it black)
            L_ = lambda pts, w, c: a.line(body(zy(dense(pts, .05, False))), w, c); PALE_ = (232, 186, 183)
            box_(4.473, 4.637, 1.936, 2.068, .022, LINE, .007) # a square hatch, the bar to pull and its red letters
            L_([(4.40, 1.80), (4.56, 1.80)], .012, (120, 104, 104)); [a.dot(body(zy([(x, 1.80)]))[0], .018, (58, 40, 42)) for x in (4.40, 4.56)]; L_([(4.44, 1.735), (4.53, 1.735)], .010, PALE_); L_([(4.425, 1.695), (4.55, 1.695)], .010, PALE_)
            L_([(4.43, 1.37), (4.705, 1.37)], .034, (176, 34, 38)); a.dot(body(zy([(4.435, 1.37)]))[0], .027, (176, 34, 38)) # the red handle low on the door, and the angle that shows which way it turns
            L_([(4.680, 1.485), (4.712, 1.475), (4.722, 1.41)], .015, RED); L_([(4.722, 1.332), (4.707, 1.272), (4.680, 1.254)], .015, RED) # clear of the seal, which cut them off
            for x0, x1, z in ((4.545, 4.660, 1.485), (4.565, 4.665, 1.45), (4.53, 4.660, 1.275)): L_([(x0, z), (x1, z)], .010, PALE_)
            L = body(zy(dense(HOLD, .06))); a.ring(L, .009, (214, 215, 216)) # the baggage door: shut, one sees little more than its three dark latches
            for x, z in ((10.67, 1.455), (10.67, 1.54), (11.38, 1.52)): box_(x - .055, x + .055, z - .012, z + .012, .006, SEAM, .004, (86, 89, 92))
            for x, z in ((9.07, 1.42), (9.16, 1.30), (9.26, 1.19)): box_(x - .022, x + .022, z - .010, z + .010, .004, SEAM, .004, (96, 99, 102)) # three small marks behind the wing
            G_ = [(11.915, 12.146, 1.78, 1.978, 0), (11.50, 11.80, 2.27, 2.35, 2)]; 
            for z in (1.59, 1.49): # two small grilles of metal low on the left
                L = [(11.945, z - .030), (12.055, z - .008), (12.055, z + .042), (11.945, z + .020)]; a.fill(body(zy(dn(L + L[:1], .03))), (150, 152, 153)); a.ring(body(zy(dn(L, .03))), .007, (112, 115, 118)); [a.line(body(zy([(x, z - .018 + (x - 11.945) * .2), (x, z + .012 + (x - 11.945) * .2)])), .007, (92, 95, 98)) for x in (11.967, 11.989, 12.011, 12.033)]
        else:
            a.ring(body(zy(dense(rounded(7.01, 7.46, 1.876, 2.481, .13, 5), .05))), .052, (200, 205, 210)) # the emergency exit with its broad pale band
            G_ = [(11.566, 11.808, 1.843, 1.977, 1), (11.913, 12.13, 1.639, 1.79, 0)]; box_(4.795, 5.265, .845, 1.065, .03, FAINT, .008); [a.line(body(zy([(x - .155 - dx, z - dz), (x - .155 + dx, z + dz)])), .015, MARK) for x, z, dx, dz in ((5.39, 1.085, 0, .018), (5.145, 1.055, 0, .018), (5.49, 1.0, .02, 0), (5.47, .91, .008, 0), (5.45, .85, .02, 0), (5.31, .815, .008, 0), (5.12, .84, .008, 0))] # the panel for the fuel hose with its seven latches
            box_(9.24, 9.52, 1.09, 1.27, .02, FAINT, .008); [box_(x - .020, x + .020, 1.262, 1.280, .003, SEAM, .004, MARK) for x in (9.28, 9.38, 9.48)] # the hatch on the right behind the wing, three latches on its upper edge
        for x0, x1, z0, z1, kind in G_: # openings for air. 0: a fine dark mesh in a thin light frame, 1: upright slats, 2: a dark slot with slats
            box_(x0 - .012, x1 + .012, z0 - .012, z1 + .012, .034, (206, 207, 208), .006); box_(x0, x1, z0, z1, .03, SEAM if kind == 1 else MARK, .012, (GRILL, (104, 108, 110), (46, 48, 51))[(1, 0, 2)[kind]])
            for x in np.arange(x0 + .028, x1 - .02, .034 if kind == 1 else .021 if kind == 0 else .043): a.line(body(zy([(x, z0 + .02), (x, z1 - .02)])), (.007, .016, .010)[kind], ((74, 78, 80), (58, 61, 64), (122, 125, 128))[kind])
            for z in np.arange(z0 + .03, z1 - .02, .021) if kind == 0 else (): a.line(body(zy([(x0 + .02, z), (x1 - .02, z)])), .007, (74, 78, 80))
        if sd < 0: # the third outlet on the right, behind the joint of the tail cone, is white on white
            box_(12.75, 12.98, 1.837, 1.966, .02, (196, 198, 199), .009, (229, 230, 231)); box_(13.13, 13.60, 1.85, 2.07, .03, FAINT, .007)
            for x in np.linspace(12.775, 12.955, 6): a.line(body(zy([(x, 1.852), (x, 1.951)])), .013, (184, 186, 188))
        # the visor: bare blue-grey metal with a row of bright screws, and between the panes a seam with a row on each side of it
        v = p['visor' + n]; V = [tuple(q) for q in body(S.F.grow(VISOR, .05))]; o_ = A(body([(2.2, HP)])[0]) - A(body([(2.2, HP - .05)])[0]); o_ = o_ / np.linalg.norm(o_) * .05; v.fill(V + [tuple(A(q) + o_) for q in body([(x, HP) for x in np.linspace(2.61, 1.766, 15)])], VIS, top=VIS2); mid = lambda k, d: S.F.dense(S.F.grow(PANES[k], d), .045); v.ring(body(VISOR), .008, (92, 98, 106))
        for k in PANES: v.fill(body(PANES[k]), UNDER['glass']); v.ring(body(mid(k, .006)), .016, (22, 23, 25)) # the glass as the shape for far away has it, and the black rim of each pane
        inside_ = lambda L: [q for q in L if inside(S.F.to([q]), S.F.to(VISOR))[0]]
        for k in PANES:
            for q in inside_(S.F.back(A(dense([tuple(e) for e in S.F.to(S.F.grow(PANES[k], .032))], .042)))): v.dot(body([q])[0], .0042, SCREW)
        P1, P2 = A(S.F.to(PANES['pane1'])), A(S.F.to(PANES['pane2'])); r1 = P1[np.argsort((P1 - P2.mean(0)) @ (P2.mean(0) - P1.mean(0)))[-9:]]; c = (P1.mean(0) + P2.mean(0)) / 2
        lo_, hi_ = zy([(2.485, 1.985)])[0], zy([(2.755, 2.385)])[0]; v.line(body(S.F.dense([lo_, hi_], .05, False)), .006, (70, 76, 84))
        for x in np.arange(1.86, 2.55, .042): v.dot(body([(x, float(B.over(x, .020)))])[0], .0042, SCREW) # the post in the middle has two double rows
        if p.has('sealbelly' + n): q = p['sealbelly' + n]; q.fill([(-99, -99), (99, -99), (99, 99), (-99, 99)], UNDER['rubber']) # the black seal across the belly has a place of its own too: some operators paint it over
        # wings: the gaps round flaps and ailerons are shape. Here they stand once more, faint, for the shapes far away
        t, u = p[f'wing{n}t'], p[f'wing{n}b']; W1 = lambda L: p.on_wing(WING, dense(L, .25, False), sd, 1); W2 = lambda L: p.on_wing(WING, dense(L, .25, False), sd, -1); at = lambda k, y: (float(WING.P(WING.at(k, y), k, 1)[0]), y); GAP_ = (150, 153, 156); JOINT = (208, 210, 210)
        KT = [share_(8.63, 1.9), share_(9.0, 4.18), .80], [share_(8.48, 1.9), share_(8.89, 4.18), .795]; loop = lambda k, y0, y1: [at(.992, y0), *[(at(k, y)[0] - .009, y) for y in np.linspace(y0, y1, 5)], at(.992, y1)]
        for W_, g, K_ in ((W1, t, KT[0]), (W2, u, KT[1])): [g.line(W_(loop(k, y0, y1)), .012, GAP_) for k, y0, y1 in zip(K_, (1.05, 3.04, 5.73), (2.76, 5.312, 7.417))]
        t.ring(W1([(8.35, 3.35), (9.06, 5.3), (9.345, 5.3), (8.72, 3.35), (8.35, 3.35)]), .012, SEAM)
        u.line(W2([(E1[0], E1[1] + .004), tuple(H0), tuple(H1), (E2[0], E2[1] + .004)]), .012, SEAM)
        for y in (2.05, 3.1, 4.82, 6.3): t.line(W1([at(.12, y), at(.60, y)]), .010, JOINT); u.line(W2([at(.12, y), at(.60, y)]), .010, JOINT)
        for k in (.17, .56): t.line(W1([at(k, y) for y in np.linspace(1.10, 7.35, 12)]), .010, JOINT); u.line(W2([at(k, y) for y in np.linspace(1.70 if k > .3 else 1.10, 7.35, 12)]), .010, JOINT)
        for y in np.arange(1.95, 7.1, .30): x, _ = at(.36, y); r_ = .055 if y > 5 else .075; u.ring(W2([(x + 1.5 * r_ * math.cos(e), y + r_ * math.sin(e)) for e in np.linspace(0, 2 * math.pi, 17)]), .007, LINE)
        t.dot(W1([(7.97, 4.45)])[0], .055, SEAM); t.dot(W1([(7.97, 4.45)])[0], .044, STEEL)
        t.line(W1([at(k, 7.47) for k in np.linspace(.12, .99, 6)]), .009, LINE)
        # tailplane: the tab of the elevator. The gap in front of the elevator is shape
        for q, s_ in (('t', 1), ('b', -1)):
            g = p[f'tail{n}{q}']; T_ = lambda L: p.on_wing(TAIL, dense(L, .2, False), sd, s_); g.line(T_([(14.71, .20), (15.01, 1.278), (15.165, 1.278)]), .014, (214, 215, 216))
        # fin and rudder in side view
        F = p['fin' + n]; f_ = lambda L: [(x * sd, z) for x, z in L]; J_ = [(float(FN.JOINT(z)), z) for z in np.linspace(4.40, 3.19, 9)]; PALE = (186, 188, 189)
        F.line(f_([(x + .010, z) for x, z in J_]), .020, (146, 148, 150)); F.line(f_(FN.STEP + [FN.HEEL]), .012, PALE); F.line(f_([(x, z + .007) for x, z in FN.SOLE]), .010, (150, 152, 154)) # the joints of the rudder are shape close by; here they stand once more for the shapes far away
        for z in (4.262, 3.905): x = float(FN.JOINT(z)); F.line(f_([(x + .01, z - .002), (x + .146, z - .046)]), .030, (120, 121, 120)) # its two upper hinges
        F.line(f_([(float(FN.BACK(z)) - FN.TAB, z) for z in np.linspace(FN.TABTOP, 3.17, 5)] + [(13.985, 2.60)]), .010, (170, 172, 173)) # the tab along its rear edge
        F.line(f_([(12.955, 4.375), (14.12, 4.375)]), .008, FAINT); F.line(f_([(12.22, 3.42), (13.42, 3.32)]), .007, FAINT)
        for z in (3.003, 2.857): F.line(f_([(11.045, 2.93), (11.22, 2.93 + (z - 2.93) * .62), (11.365, z)]), .007, (205, 206, 206)) # the two fine edges that run forward from the scoop until they meet
        F.line(f_([(13.62, 1.81), (13.68, 1.51)]), .024, (186, 187, 189))
        # engines: the joints of the cover with their rows of fasteners, the small hatch, the row of slots behind the ring
        for h in 'oi':
            g = p[f'eng{n}{h}']; f = sd if h == 'o' else -sd; q = g.q; R_ = .434
            for x in (9.5, 10.97): g.line([(x * f, v_) for v_ in np.linspace(q['b0'], q['b1'], 12)], .008, FAINT); [g.dot((x * f, v_), .0060, (158, 161, 163)) for v_ in np.arange(q['b0'] + .03, q['b1'], .08)]
            for x in np.arange(9.58, 10.95, .08): g.dot((x * f, .01), .0055, LINE)
            if h == 'o':
                for x in (9.965, 10.085):
                    for z in (-.10, -.225): g.fill([(x_ * f, z_) for x_, z_ in rounded(x - .021, x + .021, z - .008, z + .008, .003)], MARK) # two latches above and two below a narrow panel
                g.ring([(x_ * f, z_) for x_, z_ in rounded(9.925, 10.125, -.262, -.063, .012)], .006, LINE) # in a fine rectangle
                for k in np.linspace(-1.35, -.45, 25): g.line([(9.222 * f, k * R_), (9.250 * f, k * R_)], .006, DARK)
    p.save(HERE, T)
if __name__ == '__main__': run()
