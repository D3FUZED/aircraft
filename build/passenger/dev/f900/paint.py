# paint.py: the white picture, drawn on the places that shape.py made. Every line comes from the same numbers as the shape. Lines are metres wide: a joint that one sees from ten metres .008, one that fades sooner .004, a door .010. The pictures of glass, grilles and stairs come from art.py.
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import re; from shape import *; from paint_kit import *
HAIR = (206, 207, 206); INSIDE = (30, 33, 35); POD_R = float(np.max(POD.half(np.linspace(POD.x0, POD.x1, 80))))
def on_pipe(L, sd): # places (x, z) on pipe and lower fin, seen from the side -> metres in their picture, which run round the pipe; from the flat pieces themselves
    T_ = [(t[0][:, [0, 2]], t[0][:, 1] * sd, t[4]) for t in part['sduct'].T if t[3] == 'sduct' + 'LR'[sd < 0] and t[0][:, 1].mean() * sd > 1e-3]; o = []
    for q in L:
        best = None
        for P, y, Q in T_:
            m = A([P[1] - P[0], P[2] - P[0]]).T
            if abs(np.linalg.det(m)) < 1e-9: continue
            u = np.linalg.solve(m, A(q) - P[0]); w = A([1 - u.sum(), *u])
            if w.min() > -1e-3 and (best is None or w @ y > best[0]): best = (w @ y, w @ Q)
        if best: o.append(tuple(best[1]))
    return o
def run():
    M.layout(); p = Painter(M); b = B
    for sd in (1, -1):
        n = 'LR'[sd < 0]; a = p['body' + n]; body = lambda L: p.on_body(S, L, sd); round_ = lambda x, c=FAINT, w=.009, t0=-HP, t1=HP: a.line(body([(x, t) for t in np.linspace(t0, t1, 50)]), w, c); low = lambda x, z: b.at(x, z)
        # ---- joints between the plates: hardly to be seen on the body, clear at the nose cone and on the tail
        for x in (3.30, 6.0, 12.55, 13.75, 15.6): round_(x, HAIR, .0016) # gone from ten metres on
        round_(1.715, LINE, .004)
        for x in (16.96, 17.83, 18.44, 18.70): round_(x, LINE, .006)
        for z, x0, x1 in ((3.30, 4.9, 12.5), (2.18, 4.9, 13.4)): a.line(body(b.zy([(x, z) for x in np.linspace(x0, x1, 40)])), .0016, HAIR)
        for x0, z0, x1, z1 in ((.27, 1.962, .60, 2.087), (.27, 1.763, .60, 1.757), (.27, 1.605, .60, 1.512)): a.line(body(b.zy([(x, z0 + (z1 - z0) * (x - x0) / (x1 - x0)) for x in np.linspace(x0, x1, 7)])), .006, SEAM) # the three strips on each side of the nose cone that lead lightning away
        for c in S.cuts: # under the glass: dark, for the lightest shape, which has no panes of its own. It stays off the edge of the hole, or its dark pixels show as teeth round the pane
            if sd in c.sides and c.name[:3] in ('win', 'pan', 'lan'): a.fill(body(S.F.grow(c.L, -.035 if c.name[:3] == 'pan' else -.045)), INSIDE if c.name[:3] != 'lan' else (176, 180, 181))
        a.ring(body(zy([(12.0 + .24 * math.cos(t), 3.36 + .055 * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 24, endpoint=False)])), .010, FAINT) # a flush plate on each shoulder, in front of the third mouth
        o = lambda x, z, r=.022, c=SEAM: a.dot(body(zy([(x, z)]))[0], r, c); box_ = lambda x, z, w, h, c, r=.008, **k: a.fill(body(zy(rounded(x - w / 2, x + w / 2, z - h / 2, z + h / 2, r, 2))), c, **k); edge_ = lambda x, z, w, h, c=LINE, r=.02, lw=.010: a.ring(body(zy(dense(rounded(x - w / 2, x + w / 2, z - h / 2, z + h / 2, r, 2), .1))), lw, c)
        o(1.819, 2.046, .024, LINE); o(1.819, 2.046, .010, DARK); o(1.64, 1.716, .012, LINE); o(2.93, 2.30, .036, STEEL); o(3.38, 1.818, .030, STEEL)
        for x, z in ((8.05, 1.36), (8.62, 1.30)): o(x, z, .012, SEAM)
        a.ring(body([(q[0], q[1]) for q in next(c.L for c in S.cuts if c.name == 'mainbay')]), .010, SEAM)
        a.line(body([(NF[0], -HP + .001), (NF[0], U(NF[0], NF[2])), (NF[1], U(NF[1], NF[2])), (NF[1], U(NF[1], NS[3])), (NS[1], U(NS[1], NS[3])), *[(x, U(x, w)) for x, w in NU[::-1]], (NS[2], -HP + .001)]), .005, LINE)
        # ---- wing: flaps, aileron, airbrakes, tank cap, joints
        t, u = p[f'wing{n}t'], p[f'wing{n}b']; W1 = lambda L: p.on_wing(WING, dense(L, .3, False), sd, 1); W2 = lambda L: p.on_wing(WING, dense(L, .3, False), sd, -1); at = lambda k, y: (float(WING.P(WING.at(k, y), k, 1)[0]), y)
        for y0, y1 in FLAPS: u.line(W2([at(.995, y0), at(LOW_(y0), y0), at(LOW_(y1), y1), at(.995, y1)]), .012, SEAM); t.line(W1([at(.995, y0), at(.885, y0), *[at(.885, y) for y in np.linspace(y0, y1, 6)[1:-1]], at(.885, y1), at(.995, y1)]), .011, SEAM)
        for g, w in ((t, W1), (u, W2)): g.line(w([at(.995, 6.47), (12.978, 6.47), (13.818, 9.03), at(.995, 9.05)]), .011, SEAM)
        for y0, y1, c0, c1 in BRAKES: t.ring(W1([at(c0, y0), at(c0, y1), at(c1, y1), at(c1, y0)]), .010, SEAM)
        for y in (3.72, 6.455, 9.2): t.line(W1([at(.17, y), at(.60, y)]), .004, LINE); u.line(W2([at(.17, y), at(.70, y)]), .004, LINE)
        for k in (.30, .58): t.line(W1([at(k, y) for y in np.linspace(1.5, 9.2, 14)]), .004, HAIR); u.line(W2([at(k, y) for y in np.linspace(1.5, 9.2, 14)]), .004, HAIR)
        t.dot(W1([(11.708, 6.0)])[0], .050, STEEL); t.ring(W1([(11.708 + .062 * math.cos(q), 6.0 + .062 * math.sin(q)) for q in np.linspace(0, 6.2, 14)]), .010, SEAM)
        for y in (2.0, 2.9, 4.4, 5.6, 7.0, 8.2): u.ring(W2([(at(.45, y)[0] + .11 * math.cos(q), y + .07 * math.sin(q)) for q in np.linspace(0, 2 * math.pi, 16, endpoint=False)]), .004, HAIR) # the covers of the tanks underneath
        u.line(W2([*legs.HOLE, legs.HOLE[0]]), .009, SEAM)
        # ---- tailplane: the elevator ends at 60 % of the half span
        T_ = lambda L, top: p.on_wing(TAIL, dense(L, .3, False), sd, top)
        for q, s in (('t', 1), ('b', -1)): p[f'tail{n}{q}'].line(T_([*ELEVATOR, (19.62, 2.3)], s), .009, SEAM); p[f'tail{n}{q}'].line(T_([(17.0, .9), (19.0, 3.42)], s), .003, HAIR)
        # ---- fin with its rudder; the pipe of the middle engine with its joint and the grille
        F = p['fin' + n]; f_ = lambda L: [(FIN.q(z) * sd, -x) for x, z in dense(L, .2, False)]; hx = lambda z: float(np.interp(z, (4.945, 6.031, 7.10), (18.194, 18.605, 19.016))) # the front edge of the rudder
        F.line(f_([(hx(5.0), 5.0), (hx(6.031), 6.031), (hx(TA.GAP), TA.GAP)]), .010, LINE); F.line(f_([(hx(TA.GAP), TA.GAP), (19.60, TA.GAP)]), .012, SEAM); F.line(f_([(16.98, 5.72), (18.42, 5.72)]), .003, HAIR)
        for z in (5.06, 5.81, 6.77): F.line(f_([(hx(z - .020), z - .020), (hx(z + .020), z + .020)]), .009, DARK) # its hinges: three small dark marks
        s = p['sduct' + n]; s.line([((13.275 - .065 * math.cos(math.pi * (5.06 - z) / 1.61)) * sd, z) for z in np.linspace(3.44, 5.06, 20)], .004, HAIR) # a level cut through the pipe, leaning back below; heights in the picture run round the pipe
        W_ = lambda L, w, c: s.line(on_pipe(dense(L, .08, False), sd), w, c); W_([(x, 4.27 + (x - 12.8) * .054) for x in np.linspace(12.8, 15.75, 24)], .005, LINE) # the seam at half height of the pipe
        W_([(hx(5.0), 4.995), (18.194, 4.95), (18.74, 4.935)], .010, SEAM) # the rudder's lower edge
        W_([(16.345, 4.655), (16.81, 4.952), (17.31, 4.955), (17.315, 4.905), (18.30, 4.905)], .006, LINE); W_([(16.30, 4.525), (16.81, 4.338), (16.93, 4.350), (17.0, 4.54)], .006, LINE) # the plate in which the tailplane moves: its edges above and below
        for x, z in ((16.205, 4.80), (16.25, 4.625), (16.265, 4.585), (16.28, 4.49)): W_([(x - .022, z), (x + .022, z)], .010, DARK) # the marks that show how the tailplane is trimmed
        if p.has('cap' + n): k = p['cap' + n]; k.line([(TA.CAP_JOINT * sd, 7.33 + v * .37) for v in np.linspace(-1, 1, 8)], .005, FAINT); k.line([(x * sd, 7.33 - (.075 if x > 17.95 else .075 * (x - 17.74) / .21)) for x in np.linspace(17.76, 19.27, 24)], .005, LINE) # the seam along its underside
        # ---- side engines: two ring joints, the line between the two doors of the cowling, vents near the front, latches
        for h in 'oi':
            g = p[f'eng{n}{h}']; q = g.q; k = sd if h == 'o' else -sd
            for x, c in ((13.48, LINE), (14.60, HAIR)): g.line([(x * k, v) for v in np.linspace(q['b0'], q['b1'], 12)], .005, c)
            g.line([(13.138 * k, v) for v in np.linspace(q['b0'], q['b1'], 12)], .008, SEAM) # the dark joint behind the bright lip
            g.line([(x * k, .080 - (x - 13.48) * .03) for x in np.linspace(13.48, 14.60, 9)], .006, LINE); g.dot((14.12 * k, .061), .012, SEAM) # the two halves of the cover meet at mid height
            if h == 'o':
                for x, z in ((13.44, 3.345), (13.40, 2.61)): # two small openings, light grey inside, with a thin black edge that is thicker above and behind
                    v = math.asin(max(-1, min(1, (z - float(POD.centre(x))) / float(POD.half(x))))) * POD_R; r = lambda w_, h_, dx=0, dv=0: [(c * k, w) for c, w in rounded(x + dx - w_ / 2, x + dx + w_ / 2, v + dv - h_ / 2, v + dv + h_ / 2, .006, 2)]
                    g.fill(r(.108, .138), (40, 42, 44)); g.fill(r(.084, .114, -.004, -.004), (178, 181, 181)); g.fill(r(.060, .090, -.004, -.006), (196, 198, 197))
                for d in (0, .055): v = math.asin((3.365 - float(POD.centre(14.25 + d))) / float(POD.half(14.25 + d))) * POD_R; g.line([((14.20 + d) * k, v + .035), ((14.27 + d) * k, v - .035)], .013, DARK) # two small slots side by side on the upper rear
    # ---- what is only on one side
    a = p['bodyL']; o = lambda L: p.on_body(S, zy(L), 1); ring = lambda x0, x1, z0, z1, r, w=.012, c=LINE: a.ring(o(dense(rounded(x0, x1, z0, z1, r, 3), .1)), w, c)
    a.line(o([(x, z + .012) for x, z in DOOR if z > 3.02]), .036, (172, 175, 176), soft=.006); a.ring(o(dense(DOOR, .05)), .017, (112, 115, 117)); ring(4.25, 4.37, 1.60, 1.80, .012, .005, SEAM); a.ring(o(dense(HOLD, .06)), .005, HAIR)
    for x, z, r in ((4.28, 1.77, .007), (4.34, 1.77, .007), (4.31, 1.70, .010), (4.31, 1.645, .010)): a.dot(o([(x, z)])[0], r, DARK) # the plate of the door's handle with its small dots
    a.ring(o([(4.89 + .038 * math.cos(q), 1.59 + .038 * math.sin(q)) for q in np.linspace(0, 6.2, 20)]), .007, DARK); [a.dot(o([q])[0], .009, DARK) for q in ((4.885, 1.475), (4.93, 1.475))] # behind the door: a thin open ring and two small fittings below it
    for x, z in ((14.36, 2.19), (15.07, 2.22), (14.33, 1.855), (15.05, 1.88)): a.dot(o([(x, z)])[0], .020, DARK) # the latches of the baggage door
    for x, z in ((15.86, 1.905), (16.01, 1.94)): a.dot(o([(x, z)])[0], .020, LINE); a.dot(o([(x, z)])[0], .010, DARK) # two small round fittings behind it
    for x, z, r in ((16.86, 2.86, .020), (16.87, 2.265, .045), (16.82, 2.135, .045)): a.dot(o([(x, z)])[0], r, DARK)
    ring(12.78, 13.02, 1.32, 1.48, .02, .003, HAIR) # fresh water
    e = p['bodyR']; o = lambda L: p.on_body(S, zy(L), -1); ring = lambda x0, x1, z0, z1, r, w=.012, c=LINE: e.ring(o(dense(rounded(x0, x1, z0, z1, r, 3), .1)), w, c)
    ring(9.21, 9.75, 2.19, 3.09, .08, .008, SEAM); ring(9.42, 9.54, 2.93, 3.01, .01, .006) # the exit over the wing: it never opens in the game
    for x, z in ((17.74, 3.30), (15.96, 1.86), (15.54, 1.78)): e.dot(o([(x, z)])[0], .02, DARK)
    ring(7.98, 8.62, 1.66, 1.93, .02, .004, HAIR); [ring(*q, .02, .003, HAIR) for q in ((12.98, 13.24, 1.40, 1.56), (13.58, 13.84, 1.33, 1.44), (14.86, 15.12, 1.58, 1.76), (15.20, 15.40, 1.66, 1.80))] # refuelling under pressure, toilet, ground power, hydraulics
    p.save(f'{ROOT}/dev/{T}', T); q = Painter(M); art.draw(q.img, M, B); im = np.array(Image.open(f'{ROOT}/dev/{T}/{T}m.png')).astype(float); x0, y0, x1, y1 = art.settings(M, T)['tiles'][T + 'm.png'][-1]; im[y0:y1, x0:x1] = q.img.reshape(1024, 2, 2048, 2, 3).mean((1, 3))[y0:y1, x0:x1]; Image.fromarray(np.clip(im + .5, 0, 255).astype('u1')).save(f'{ROOT}/dev/{T}/{T}m.png')
run()
