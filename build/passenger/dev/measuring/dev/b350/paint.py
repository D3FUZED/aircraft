# paint.py: the white picture of the King Air 350, drawn on the places that shape.py made, with the same numbers. Lines are metres wide: a joint .01, a door's seal .02 to .03.
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from shape import *; import paint_kit; from paint_kit import *
paint_kit.METAL = ([-1, -.5, -.12, .0, .12, .4, 1], [(120, 118, 114), (178, 176, 172), (122, 124, 128), (92, 98, 106), (196, 204, 212), (236, 240, 244), (214, 222, 232)]) # spinner and the lip of the intake are polished like mirrors
DIM, SEALS, GAP_, OVAL = (38, 43, 52), (52, 54, 57), (118, 121, 124), (206, 208, 208)
def run():
    M.layout(); p = Painter(M); b = B; zy = b.zy
    for sd in (1, -1):
        n = 'LR'[sd < 0]; a = p['body' + n]; body = lambda L: p.on_body(S, L, sd); side_ = lambda L, s=.05: body(zy(dense([tuple(q) for q in L], s))); open_ = lambda L, s=.05: body(zy(dense([tuple(q) for q in L], s, False)))
        round_ = lambda x, c=FAINT, w=.008, t0=-HP, t1=HP: a.line(body([(x, t) for t in np.linspace(t0, t1, 50)]), w, c)
        round_(.40, LINE, .010) # the nose cone
        for x in (2.95, 3.62, 7.36, 8.44, 9.75, 10.9): round_(x)
        round_(12.35, LINE, .010); a.dot(open_([(12.80, 2.06), (12.81, 2.06)])[0], .03, STEEL)
        for z, x0, x1 in ((2.50, 3.0, 10.2), (1.62, 3.0, 11.6)): a.line(open_([(x, z) for x in np.linspace(x0, x1, 40) if b.z_top(x) > z + .015]), .007, FAINT)
        # panes and windows once more under the glass: the farthest shape has no glass of its own
        for L, g in ((WS, .022), (TRI, .016), (DEE, .018)): a.fill(body(S.F.dense(S.F.grow(L, g), .05)), SEALS); a.fill(body(S.F.dense(L, .05)), DIM)
        a.ring(body(S.F.dense(S.F.grow(WS, .040), .05)), .008, LINE)
        for x in WINDOWS: a.fill(side_(circle(x, WZ, WR + .018, 26)), SEALS); a.fill(side_(circle(x, WZ, WR, 26)), DIM); a.ring(side_(circle(x, WZ, WR + .032, 26)), .008, LINE)
        a.fill(side_(circle(AFT, 2.13, .183, 22, .82)), SEALS); a.fill(side_(circle(AFT, 2.13, .165, 22, .80)), DIM)
        # hatches: the baggage and avionics doors on both sides of the nose with their latches, a panel in the rear
        a.ring(side_(rounded(1.02, 1.72, 1.50, 1.80, .05, 3)), .010, LINE); [a.dot(side_([(x, 1.515)])[0], .010, SEAM) for x in (1.12, 1.37, 1.62)]
        a.ring(side_(rounded(10.15, 10.62, 1.72, 2.05, .04, 3)), .008, LINE); a.dot(side_([(3.30, 1.52)])[0], .016, DARK); a.dot(side_([(9.45, 1.50)])[0], .022, STEEL)
        a.line(body(S.F.dense([(.50, -HP + .004), (.50, B.under(.50, .16)), (.62, B.under(.62, NB)), (2.14, B.under(2.14, NB)), (2.14, -HP + .004)], .06, False)), .012, SEAM); a.line(body([(x, -HP + .004) for x in np.linspace(.50, 2.14, 24)]), .010, SEAM)
        for x, y in ((3.3, .22), (7.35, .20), (8.0, .22)): a.ring(body(b.yu(dense(rounded(x - .16, x + .16, y - .11, y + .11, .03, 3), .06))), .007, LINE)
        if sd > 0:
            a.fill(side_(rounded(DX0 - .014, DX1 + .014, DZ0 - .014, DZ1 + .014, .11, 5)), GAP_); a.fill(side_(rounded(DX0 + .004, DX1 - .004, DZ0 + .004, DZ1 - .004, .10, 5)), WHITE)
            a.ring(side_(rounded(DX0 + .06, DX0 + .24, 1.64, 1.75, .02, 3)), .007, LINE); a.dot(side_([(DX1 - .10, 1.98)])[0], .012, SEAM)
        else: a.ring(side_(rounded(4.70, 5.22, 1.86, 2.54, .10, 5)), .012, SEAM) # the way out over the wing on the right: only painted, it never opens in the game
        # wings: flaps in two parts, ailerons, the tank's caps, joints
        t, u = p[f'wing{n}t'], p[f'wing{n}b']; W1 = lambda L, s=.25: p.on_wing(WING, dense(L, s, False), sd, 1); W2 = lambda L, s=.25: p.on_wing(WING, dense(L, s, False), sd, -1); at = lambda k, y: (float(WING.P(WING.at(k, y), k, 1)[0]), y)
        for y0, y1, k in ((.86, 2.30, .77), (2.93, 5.12, .76), (5.18, 8.05, .75)):
            L = [at(.995, y0), *[at(k, y) for y in np.linspace(y0, y1, 7)], at(.995, y1)]; t.line(W1(L), .014, GAP_); u.line(W2(L), .014, GAP_)
        t.line(W1([at(.93, 5.4), at(.93, 6.5)]), .008, SEAM) if sd > 0 else None
        for k in (.15, .52): t.line(W1([at(k, y) for y in np.linspace(.9, 8.0, 14)]), .006, FAINT); u.line(W2([at(k, y) for y in np.linspace(.9, 8.0, 14)]), .006, FAINT)
        for y in (3.18, 4.7, 6.4, 8.12): t.line(W1([at(k, y) for k in np.linspace(.12, .74, 6)]), .006, LINE if y == 3.18 else FAINT); u.line(W2([at(k, y) for k in np.linspace(.12, .74, 6)]), .006, FAINT)
        for k, y in ((.27, 7.35), (.24, 1.62)): t.dot(W1([at(k, y), at(k + .001, y)])[0], .052, SEAM); t.dot(W1([at(k, y), at(k + .001, y)])[0], .042, STEEL)
        for y in (3.6, 5.6, 7.3): u.ring(W2([at(.30, y - .13), at(.38, y - .13), at(.38, y + .13), at(.30, y + .13), at(.30, y - .13)], .1), .006, LINE)
        for q, s_ in (('t', 1), ('b', -1)):
            g = p[f'tail{n}{q}']; T_ = lambda L: p.on_wing(TAIL, dense(L, .2, False), sd, s_); e = lambda k, y: (float(TAIL.P(TAIL.at(k, y), k, 1)[0]), y); g.line(T_([*[e(.60, y) for y in np.linspace(.16, 2.56, 9)], e(.34, 2.56), e(.34, 2.70)]), .014, GAP_); g.line(T_([e(.995, .25), e(.88, .25), e(.88, 1.75), e(.995, 1.75)]), .009, SEAM)
        # fin: the rudder with its tab, joints
        F = p['fin' + n]; f_ = lambda L: p.on_fin(FIN, dense(L, .15, False), sd); e = lambda k, z: (float(FIN.P(FIN.at(k, z, 2), k, 1)[0]), z)
        F.line(f_([e(.995, 2.30), e(.62, 2.30), *[e(.62, z) for z in np.linspace(2.4, 4.06, 8)]]), .014, GAP_); F.line(f_([e(.995, 2.42), e(.86, 2.42), e(.86, 3.35), e(.995, 3.35)]), .009, SEAM); F.line(f_([e(k, 2.96) for k in np.linspace(.10, .60, 5)]), .006, FAINT)
        # housings: joints of the cowling with its catches, louvres, the black trace of the exhaust stays away: these aircraft are washed
        for h in 'oi':
            g = p[f'eng{n}{h}']; f = sd if h == 'o' else -sd; q = g.q; uvn = lambda L: [tuple(v) for v in (A([NS.uv(1 if (h == 'o') == (sd > 0) else -1, x, th) for x, th in L]))]
            ring_ = lambda x, c, w: g.line(uvn([(x, th) for th in np.linspace(-HP, HP, 40)]), w, c); zn = lambda x, z: (x, NAC.at(x, z)); nl = lambda L, s=.05: uvn([zn(*q_) for q_ in dense(L, s, False)])
            g.ring(nl([(2.092 + .150 * np.cos(a), 1.531 + .108 * np.sin(a)) for a in np.linspace(0, 2 * np.pi, 25)], .2), .020, DARK) # the gap round the exhaust
            ring_(3.02, SEAM, .012); ring_(4.02, FAINT, .007); g.line(nl([(2.05, 1.62), (3.02, 1.60)]), .009, SEAM); g.line(nl([(2.12, 1.24), (3.02, 1.12)]), .009, LINE)
            for x in (2.45, 2.75): g.dot(nl([(x, 1.585), (x + .01, 1.585)])[0], .010, DARK)
            for i in range(5): g.line(nl([(2.52 + i * .05, 1.30), (2.52 + i * .05, 1.38)], .03), .012, DARK)
            g.ring(nl([(3.25, 1.50), (3.75, 1.48), (3.75, 1.66), (3.25, 1.68), (3.25, 1.50)]), .008, LINE); g.line(uvn(NAC.yu(dense(BAY[1:-1], .08, False))), .011, SEAM); g.line(uvn([(x, -HP + .004) for x in np.linspace(4.08, 5.56, 20)]), .010, SEAM)
    p.save(HERE, T)
if __name__ == '__main__': run()
