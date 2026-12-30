# paint.py: the white picture of the DA62, drawn on the places that shape.py made, with the same numbers. Lines are metres wide: a joint .008, a door's edge .010. It is a hull of glass fibre and carbon: hardly a joint, no rivets.
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from shape import *; import paint_kit; from paint_kit import *
paint_kit.METAL = ([-1, -.5, -.12, .0, .12, .4, 1], [(120, 118, 114), (178, 176, 172), (122, 124, 128), (92, 98, 106), (196, 204, 212), (236, 240, 244), (214, 222, 232)]) # the spinner is polished like a mirror
DIM, SEALS, GAP_, CHIN_ = (38, 43, 52), (70, 72, 76), (118, 121, 124), (196, 198, 200)
def run():
    M.layout(); p = Painter(M); b = B; zy = b.zy
    for sd in (1, -1):
        n = 'LR'[sd < 0]; a = p['body' + n]; body = lambda L: p.on_body(S, L, sd); side_ = lambda L, s=.05: body(zy(dense([tuple(q) for q in L], s))); open_ = lambda L, s=.05: body(zy(dense([tuple(q) for q in L], s, False)))
        round_ = lambda x, c=FAINT, w=.007, t0=-HP, t1=HP: a.line(body([(x, t) for t in np.linspace(t0, t1, 50)]), w, c)
        round_(.49, SEAM, .009); [a.dot(side_([(.477, z)])[0], .007, STEEL) for z in (1.20, 1.30, 1.40)] # the nose cone and its screws
        round_(1.62, LINE); round_(1.80, FAINT); round_(5.55, FAINT); round_(8.02, LINE)
        for L, g in ((WS, .016), (P1, .012), (P2, .012), (P3, .012)): a.fill(body(S.F.dense(S.F.grow(L, g), .05)), SEALS); a.fill(body(S.F.dense(L, .05)), DIM) # panes once more under the glass: the farthest shape has no glass of its own
        a.ring(body(S.F.dense(S.F.grow(WS, .040), .05)), .007, LINE)
        a.ring(body(S.F.dense(FRONTDOOR, .05)), .010, SEAM); a.ring(body(S.F.dense(NOSEDOOR, .05)), .010, SEAM)
        for x, z in ((.655, 1.372), (1.165, 1.365)): L = side_(rounded(x - .030, x + .030, z - .018, z + .018, .004, 2)); a.fill(L, STEEL); a.ring(L, .005, SEAM) # the latches of the baggage door
        if sd > 0: a.fill(body(S.F.dense(S.F.grow(REARDOOR, .006), .05)), GAP_); a.fill(body(S.F.dense(S.F.grow(REARDOOR, -.006), .05)), WHITE); a.fill(body(S.F.dense(S.F.grow(P2, .012), .05)), SEALS); a.fill(body(S.F.dense(P2, .05)), DIM)
        else: a.line(body([b_ for b_ in S.F.dense([(xm(3.60), b.over(xm(3.60), .075)), (xm(4.36), b.over(xm(4.36), .075))], .05, False)]), .007, FAINT)
        a.dot(side_([(5.95, 1.46)])[0], .014, STEEL); a.dot(side_([(5.95, 1.46)])[0], .004, DARK) # static port
        a.line(body(S.F.dense(NOSEBAY, .06, False)), .010, SEAM); a.line(body([(x, -HP + .004) for x in np.linspace(.55, 1.91, 24)]), .009, SEAM)
        a.fill(side_(rounded(3.20, 3.30, 1.10, 1.16, .02, 3)), FAINT)
        # wings: flap, aileron with its tab, the tank's caps, the walkway on the inner wing with its black stripes
        t, u = p[f'wing{n}t'], p[f'wing{n}b']; W1 = lambda L, s=.25: p.on_wing(WING, dense(L, s, False), sd, 1); W2 = lambda L, s=.25: p.on_wing(WING, dense(L, s, False), sd, -1); at = lambda k, y: (float(WING.P(WING.at(k, y), k, 1)[0]), y)
        for y0, y1, k in FLAPS + ((4.85, 6.47, .755),):
            L = [at(.995, y0), *[at(k, y) for y in np.linspace(y0, y1, 7)], at(.995, y1)]; t.line(W1(L), .011, GAP_); u.line(W2(L), .011, GAP_)
        for y in (2.10, 4.835): t.line(W1([at(k, y) for k in np.linspace(.08, .74, 6)]), .006, FAINT); u.line(W2([at(k, y) for k in np.linspace(.08, .74, 6)]), .006, FAINT)
        for k, y in ((.33, 4.05),): t.dot(W1([at(k, y), at(k + .001, y)])[0], .046, SEAM); t.dot(W1([at(k, y), at(k + .001, y)])[0], .037, STEEL)
        for i in range(8): y = .74 + .060 * i; t.line(W1([(2.90 + .012 * i, y), (3.03 + .012 * i, y + .012)], .05), .024, (40, 42, 45))
        t.line(W1([(2.88, .70), (4.10, .70)]), .006, FAINT)
        for y in (2.9, 3.9): u.ring(W2([at(.40, y - .07), at(.47, y - .07), at(.47, y + .07), at(.40, y + .07), at(.40, y - .07)], .1), .006, LINE)
        for q, s_ in (('t', 1), ('b', -1)):
            g = p[f'tail{n}{q}']; T_ = lambda L: p.on_wing(TAIL, dense(L, .2, False), sd, s_); e = lambda k, y: (float(TAIL.P(TAIL.at(k, y), k, 1)[0]), y); g.line(T_([*[e(.66, y) for y in np.linspace(.03, 1.36, 9)], e(.30, 1.36), e(.02, 1.36)]), .011, GAP_); g.line(T_([e(.995, .10), e(.90, .10), e(.90, .95), e(.995, .95)]), .007, SEAM)
        # fin: the rudder with its tab
        F = p['fin' + n]; f_ = lambda L: p.on_fin(FIN, dense(L, .15, False), sd); r_ = lambda k, z: (float(FIN.P(FIN.at(k, z, 2), k, 1)[0]), z)
        F.line(f_([r_(.995, 1.32), (xm(8.44), 1.32), (xm(8.46), 1.90), (xm(8.54), 2.10), (xm(8.68), 2.60)]), .011, GAP_); F.line(f_([r_(.995, 1.40), (xm(8.86), 1.40), (xm(8.86), 1.80), r_(.995, 1.80)]), .007, SEAM); F.line(f_([(xm(7.0), 1.20), (xm(8.9), 1.20)]), .006, FAINT)
        # housings: the cowling's joints, the recessed panel between propeller and mouth
        for h in 'oi':
            l_ = (h == 'o') == (sd > 0); g = p[f'eng{n}{h}']; uvn = lambda L: [tuple(v) for v in (A([NS.uv(1 if l_ else -1, x, th) for x, th in L]))]; un_ = lambda x, y: (x, POD.under(x, y)); zn = lambda x, z: (x, POD.at(x, z)); nl = lambda L, s=.05: uvn([zn(*q_) for q_ in dense(L, s, False)])
            g.line(uvn([un_(1.8225, .11), un_(1.8255, .140), un_(1.8295, .163), un_(1.8345, .19)]), .010, SEAM)
            g.line(uvn([zn(1.823, 1.225), zn(1.86, 1.165), zn(1.97, 1.112), zn(2.15, 1.080), zn(2.45, 1.060), zn(2.95, 1.10)]), .008, SEAM); g.line(uvn([(x, th) for x, th in zip([2.95] * 30, np.linspace(-1.0, HP, 30))]), .008, LINE); g.line(uvn([(x, HP - .02) for x in np.linspace(1.84, 2.95, 20)]), .006, FAINT)
            if h == 'o': g.line(uvn([zn(1.84, 1.367), zn(1.875, 1.376)]), .007, LINE)
            for x in (2.0, 2.3, 2.7): g.dot(nl([(x, 1.13), (x + .01, 1.13)])[0], .007, DARK)
            g.ring(nl([(2.40, 1.36), (2.62, 1.36), (2.62, 1.48), (2.40, 1.48), (2.40, 1.36)]), .006, LINE)
    p.save(HERE, T)
if __name__ == '__main__': run()
