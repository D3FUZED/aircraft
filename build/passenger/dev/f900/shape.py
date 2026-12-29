# shape.py: the Dassault Falcon 900 from its numbers (measures.json, taken from the makers' papers and measured in photos that were only looked at): shape, movements and the settings of the pipeline. Run it with ../../../venv/bin/python -I.
# Two aircraft come out of it: folder f900 the EX and LX with winglets, folder f90p the 900B, C and early EX with plain wing tips. TOP=plain gives the plain top of the fin with the beacon on it instead of the fat cap; CAMERA=0 leaves out the hump with the camera in front of the glass, which not every aircraft has.
# body.py: the round skin with its flat panes and the belly. tail.py: the pipe of the middle engine and the fin. rear.py: engines, pylons, tailplane. legs.py: landing gear. This file: wing, what is cut into the skin, doors, small things.
# x metres behind the nose tip, y metres to the left, z metres above the ground.
import sys, os; HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(HERE + '/../..'); sys.path[:0] = [HERE, ROOT + '/kit']
T = os.environ.get('TYPE') or os.path.basename(HERE); WINGLETS = T != 'f90p'; CAP = os.environ.get('TOP', 'cap') == 'cap'; CAMERA = os.environ.get('CAMERA', '1' if WINGLETS else '0') == '1'
from body import *; from skin import *; from surface import *; from engine import *; from gear import *; from small import *; from model import *; import tail as TA, legs, art; from rear import *
M = Model(T, dict(leg=(.62, .635, .65), web=(.34, .35, .37), tread=(.41, .38, .35), enamel=(.93, .93, .925), probe=(.66, .67, .68), sand=(.63, .54, .41), lamplet=(.76, .77, .74), burnt=(.23, .215, .20), gap=(.44, .445, .45), deep=(.030, .030, .034), duct2=(.22, .225, .235), duct3=(.10, .10, .11), cream=(.80, .78, .72), cream2=(.40, .39, .36), lens=(.78, .81, .83), red=(.62, .08, .08), green=(.06, .47, .29), mirror=(.80, .82, .85), seal=(.13, .13, .135), pane=(.055, .06, .068), yellow=(.85, .62, .12), shade=(.52, .53, .52), shade2=(.33, .34, .34), wire=(.24, .24, .25))); part = M.part; LEN, SPAN = 20.21, 21.38 if WINGLETS else 19.33
B = body(); zy = B.zy
import small
def wick(o, p, back=X, length=.11, r=.0032, mat='web'): p, b = A(p), unit(back); tube(o, [p - b * .02, p + b * length], [r * 1.3, r], mat, 3, caps=False)
small.wick = wick # leaner than the kit's: 6 triangles instead of 18
def pitot(o, p, n, out=.09, length=.27, r=.016, mat='probe', flow=X): n, f, w = small._axes(n, flow); e = A(p) + n * out + f * .03; tube(o, [A(p) - n * .01, e + n * r], [r * 1.35, r], mat, 5, False); tube(o, [e + f * .02, e - f * length], [r, r * .55], mat, 5) # 28 triangles instead of 52
def wiper(o, path, n, width, arm, mat, lift): m = unit(n); tube(o, A(path) + m * lift, width / 2, mat, 3); tube(o, A(arm) + m * lift * 1.5, width * .6, mat, 3, False) # thin, and without a ball at the axle

# ==== wing: straight lines between the root, the kinks at y 3.70 and 3.79 and the tip; the winglet from its two edges
W_ = {r[0]: r for r in D.rows('wing.points', 'place', 'y', 'x_front', 'z_front', 'x_back', 'z_back', 'thickness_share')}
def rib(y): # the edges at y, from the measured points, each edge as straight lines between its own corners
    f = lambda a, k: float(np.interp(y, *zip(*[(r[1], r[k]) for r in W_.values() if r[1] in a]))); return f((0, 1.28, 3.79, 9.34), 2), y, f((0, 1.28, 2.4, 3.79, 6.44, 9.34), 3), f((0, 1.28, 3.7, 9.34), 4), y, f((0, 1.28, 3.7, 6.44, 9.34), 5), f((0, 1.28, 3.7, 5.1, 9.34), 6), .0075
def winglet(): # from y 9.34: the two measured edges, made smooth by a stiff line along their length, and ribs across them. 0.10 thick at the foot, 0.05 at the tip
    F, K = [A([r[:3] for r in D.rows(f'wing.winglet.{e}_edge', 'x', 'y', 'z')]) for e in ('front', 'back')]; F = np.r_[[(12.881, 9.144, 1.365)], F]; K = np.r_[[(14.151, 9.144, 1.381)], K]
    def smooth(P, near): s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; s /= s[-1]; return [UnivariateSpline(s, P[:, k], w=np.r_[8, 8, np.full(len(P) - 4, 1), 3, 6] / near, k=4, s=len(P)) for k in range(3)]
    f, k = smooth(F, .008), smooth(K, .008); o = []
    for v in (.17, .24, .30, .36, .42, .48, .55, .64, .75, .87, .97, 1.): o.append((*A([g(v) for g in f]), *A([g(v) for g in k]), float(np.interp(v, [0, .3, .65, 1], [.10, .098, .08, .055])), .004))
    return o
TIPRIBS = winglet() if WINGLETS else [(12.994, 9.36, 1.365, 14.205, 9.36, 1.385, .10, .006), (13.075, 9.455, 1.367, 14.233, 9.455, 1.387, .092, .004), (13.22, 9.535, 1.371, 14.248, 9.535, 1.389, .078, .002), (13.46, 9.59, 1.377, 14.258, 9.59, 1.390, .060, .001), (13.80, 9.63, 1.383, 14.265, 9.64, 1.391, .045, 0)] # the plain tip: outline of two photos (9.54), stretched to the 19.33 m of the maker, who counts over the lamps
def flare(r): # where the wing goes into the body it grows thicker, like a hollow that was filled with a thumb: more below than above
    k = max(0., (1.36 - r[1]) / .175); k = min(k, 1.1) ** 2.2; c = r[3] - r[0]; return (r[0] - .006 * k, r[1], r[2] - .016 * k, *r[3:6], r[6] + .072 * k / c, r[7])
WING = Surface([flare(rib(y)) for y in (.30, 1.185, 1.235, 1.306, 1.36, 2.4, 3.70, 3.79, 5.1, 6.44, 7.9, 9.05)] + TIPRIBS); SLAT, UNDER = .14, .32 # share of the chord that is slat, bare metal

# ==== the skin with all that is cut into it. The first cut that covers a place has it
S = Skin(B, n=14, tol=.0065, x1=SHELL, fold=False); S.tol = lambda x: .0065 * max(.5, float(np.interp(x, S.F.x, S.F.w) / S.F.w.max()) ** .7) * (.70 if 1.2 < x < 4.2 else 1 if x < 15.8 else .55); folds(S); S.ring(1.715) # the joint of the nose cone
foot, base, TL = TA.build(part, B); in_ = lambda i, x, y: (x, max(y - .005, y * .5)) if i > 2 else tuple(A([x, y]) + unit(A([foot[3][0] - x, -y])) * .012) # round the front of the keel the skin reaches a finger's breadth over its toe, elsewhere half a centimetre
S.cut('duct', [(x, B.over(x, y) if y > 1e-3 else HP) for x, y in [in_(i, *q) for i, q in enumerate(foot)]] + [(foot[-1][0] + .001, HP)], None, step=9)
Q_ = [A([x, y - .004, B.z_top(x, y) - .005]) for i, (x, y) in enumerate(foot) if y > 1e-3 and i > 1] # a hidden hem under the foot of the pipe: through the hair-thin gap between its straight edge and the round skin one would see into the body
for p, q in zip(Q_, Q_[1:]):
    for sd in (1, -1): P = [side(v, sd) for v in (p, q, q - [0, .005, .035], p - [0, .005, .035])]; part['sduct'].quad(P, [side(unit([0, .6, .8]), sd)] * 4, 'white', 'sduct' + 'LR'[sd < 0], [(v[0] * sd, v[2]) for v in P], out=side(Y, sd))
FLAT = lambda P: [(float(p[0]), math.atan2(p[2] - float(B.centre(p[0])), abs(p[1]))) for p in P] # places on the skin of the left side -> (x, direction)
for k in B.panes.P: # the seven panes: each is a flat piece of its own with a dark seal round it, and the painted posts stay skin
    L = B.panes.on(k, .028, .16)
    if k == 'centre': # goes over the middle: its left half, open at the crown
        i = [j for j in range(len(L)) if L[j][1] > 1e-3]; s = next(j for j in i if L[j - 1][1] <= 1e-3); L = np.roll(L, -s, 0); L = L[:next(j for j in range(len(L)) if L[j][1] <= 1e-3)]; a, b = L[0][0], L[-1][0]; Q = [(a, HP), *FLAT(L), *[(x, HP) for x in np.linspace(b, a, 9)[:-1]]]
    else: Q = FLAT(L)
    S.cut('pane' + k, S.F.grow(S.F.dense(Q, .2), art.GASKET), look='glass', step=.2) # with its black gasket: glass and gasket are one flat piece, drawn in art.py
oval = art.oval
WIN = [r[0] for r in D.rows('cabin_windows.middles', 'x', 'z')]; WZ = 2.665; GW, GH, WR, WP = .275, .357, .030, 2.35 # the glass, the light ring round it, how full its oval is
for i, x in enumerate(WIN): S.cut(f'win{i}', zy([(x + a, WZ + b) for a, b in oval(GW / 2 + WR, GH / 2 + WR, 14, WP)]), look='glass', step=.2)
DOOR = rounded(3.888, 4.689, 1.40, 3.195, (.14, .14, .23, .23), 6); S.cut('L1', zy(DOOR), 'doorL1', sides=(1,), step=.2)
HOLD = rounded(14.19, 15.14, 1.60, 2.35, .07, 3); S.cut('C1', zy(HOLD), 'doorC1', sides=(1,), step=.2)
def on_skin(x0, z0, L): # a flat outline (metres along the body, metres round it) laid on the skin round (x0, z0)
    t = B.at(x0, z0); q = S.F.to((x0, t)); g = np.linalg.norm(B.P(x0, t + .01) - B.P(x0, t - .01)); h = np.linalg.norm(np.diff(S.F.to([(x0, t - .01), (x0, t + .01)]), axis=0)); return [tuple(v) for v in S.F.back(A([(q[0] + a, q[1] + b * h / g) for a, b in L]))]
LAND = lambda f=1., n=22: on_skin(*art.LAND, oval(.455 * f, .172 * f, n, 2.05))
# landing lamps: a big level oval of clear glass with a dark rim, white inside and the round lamp at its rear end, in the front of the wing fairing; the small round ice lamp above it, and on the right another one over the wing root
S.cut('land', LAND(), look='glass', step=.3); S.cut('icelamp', on_skin(*art.ICE, oval(.036, .036, 10, 2)), look='glass', step=.3); S.cut('caplamp', on_skin(*art.DOT, oval(.030, .030, 8, 2)), look='glass', sides=(-1,), step=.3)
APU = (16.83, 2.93); S.cut('apu', on_skin(*APU, oval(.105, .105, 24, 2)), None, sides=(-1,), frame=.025, frame_look='cream', step=.3) # the exhaust of the auxiliary power unit: only on the right
# hollows of the landing gear: in front two doors at the sides, then a narrow slot for the leg that two plates behind the leg close; under the wing root one door on each side
U = B.under; from legs import NF, NS, NU; MB = (10.88, 11.66, .74, 1.195)
MID = lambda a, b: [(x, -HP) for x in np.linspace(a, b, round((b - a) / .1) + 1)[::-1]] # the middle line of the belly, in short steps: a long straight step left slivers of skin across the open slot
S.cut('noseF', [(NF[0], U(NF[0], NF[2])), (NF[1], U(NF[1], NF[2])), *MID(*NF[:2])], 'geardoorF*', step=.2)
S.cut('noseL', [(NS[0], U(NS[0], NS[3])), (NS[1], U(NS[1], NS[3])), *MID(*NS[:2])], 'geardoorNL', step=.2)
S.cut('noseU', [*[(x, U(x, w)) for x, w in NU[::-1]], *MID(*NS[1:3])], 'geardoorNU', step=.2)
S.cut('mainbay', S.F.dense([(MB[0], U(MB[0], MB[2])), (MB[1], U(MB[1], MB[2])), (MB[1], B.at(MB[1], MB[3])), (MB[0], B.at(MB[0], MB[3]))], .19), 'geardoorB*', step=.4)
S.root(WING, 'root wing'); S.root(PYL, 'root pylon')
out = S.build(part); art.lay(M, B, S, WIN, WZ)
for n_, q_ in dict(sduct=84, fin=84, cap=96, troot=84, tail=(46, 60), eng=64, pylon=48).items(): M.place(n_, q_) # pixels a metre: there is room in the picture: finer lines on the tail

# ==== wings with their bare metal front edge, tail, engines, landing gear
YQ = lambda y: WING.at(.5, y); chord = lambda y: float(np.interp(y, [0, 1.28, 3.79, 9.34], [4.81, 4.065, 2.638, 1.219])); GAPS = [(3.757, 3.768), (9.338, 9.345)]; q9 = YQ(9.34)
EDGE_ = [(YQ(y), SLAT * chord(y)) for y in (.3, 1.28, 2.5, 3.79, 6, 9.34)] + ([(q9 + .5, .105), (q9 + 1.0, .070), (WING.s[-1], .045)] if WINGLETS else [(WING.s[-1], .08)])
for sd in (1, -1):
    n = 'LR'[sd < 0]; WING.build(part, 'wings', (f'wing{n}t', f'wing{n}b'), sd, cols=(0, .010, .04, .28, .50, .76, 1.), edge=EDGE_, edge_to=(0, 99), body=B, step=9, edge_under=UNDER)
    for a, b in GAPS: # the ends of the slats: thin dark lines round the metal edge
        w = float(np.interp(YQ(a), *zip(*EDGE_))) / chord(a); C_ = [w, w * .42, w * .10, 0, w * .04, w * .16, w * .42]; Q_ = [[WING.P(YQ(y), c, 1 if i <= 3 else -1) for y in (a, b)] for i, c in enumerate(C_)]; m = WING.P(YQ(a), .3, 1) / 2 + WING.P(YQ(a), .3, -1) / 2; N_ = [unit(np.cross(A(Q_[min(i + 1, 6)][0]) - Q_[max(i - 1, 0)][0], A(g[1]) - g[0])) for i, g in enumerate(Q_)]; N_ = [n_ if n_ @ (g[0] - m) > 0 else -n_ for n_, g in zip(N_, Q_)]; L_ = [[side(p + n_ * .003, sd) for p in g] for g, n_ in zip(Q_, N_)]
        for g, h, n_ in zip(L_, L_[1:], N_): part('slatgaps', 30).quad([g[0], g[1], h[1], h[0]], None, 'gap', out=side(n_, sd))
    for y in np.linspace(3.80, 9.33, 11)[:-1]: # under the wing the bare metal is only a hand wide; behind it, outside the first bend, the dark slot, with a small link every half metre. Its own strips: 2 cm painted along a slanted edge got teeth
        q = [WING.P(YQ(v), SLAT * c, -1) for v, c in ((y + .02, UNDER - .012), (y + .533, UNDER - .012), (y + .533, .41), (y + .02, .41))]; m = np.cross(q[1] - q[0], q[3] - q[0]); m = unit(m if m[2] < 0 else -m); part('slatgaps', 30).quad([side(v + m * .003, sd) for v in q], None, 'gap', out=side(m, sd))
for y, x0, x1, w, d, spike in ((2.4, 11.94, 12.545, .17, .115, 0), (3.7, 12.02, 12.70, .18, .125, 0), (5.0, 12.42, 13.43, .18, .125, 1), (7.75, 13.0, 13.55, .15, .05, 0)): # the covers of the flap tracks under the rear of the wing: broad low lenses with a soft keel; the third runs out in a point behind the flap, the fourth sits in front of the aileron
    k = np.array([0, .04, .16, .36, .58, .80, 1.]) if not spike else np.array([0, .03, .12, .28, .46, .62, .80, 1.]); xs = x0 + (x1 - x0) * k; f = np.sqrt(np.clip(1 - np.abs(2 * k - 1) ** 2.1, 0, 1)) if not spike else np.array([0, .42, .80, 1., .88, .55, .26, .02]); back = rib(y)[3]; low = np.array([WING.z(q, y, -1) for q in np.minimum(xs, back - .03)]) + .006; hw = w / 2 * np.maximum(f, .02); deep = d * (f ** 1.2); A_ = np.linspace(0, math.pi, 5)
    for sd in (1, -1):
        up_ = lambda q, h: .02 if q > back - .02 else 0. # behind the flap it stands free and is closed above
        G = np.array([[(q, y + math.cos(a) * h, z - math.sin(a) ** .8 * g + up_(q, h)) for a in A_] for q, h, z, g in zip(xs, hw, low, deep)]); o = part('flaptracks' + 'LR'[sd < 0], 45); pl = f'wing{"LR"[sd < 0]}b'; grid(o, side(G, sd), side(np.array([(q, y, z + .03) for q, z in zip(xs, low)]), sd), 'white', pl, lambda p, n, i, j, sd=sd: (WING.at(.5, abs(p[1])) * -sd, -p[0])); o.T = [(p_, unit(np.minimum(A(n_) * [.14, .14, 1], [9, 9, -.55])) if n_ is not None else n_, *r_) for p_, n_, *r_ in o.T] # they catch the light as the flat wing above them does, or they look lighter than it
        if spike: [o.quad([side(v, sd) for v in (a[0], a[-1], b_[-1], b_[0])], None, 'white', pl, [(WING.at(.5, v[1]) * -sd, -v[0]) for v in (a[0], a[-1], b_[-1], b_[0])], out=Z) for a, b_ in zip(G[4:], G[5:])]
# the moving parts of the wing: flaps (y from, y to), whose border stands 7 cm beside the cover of a flap track; where they begin above and below, as a share of the chord; three airbrakes on each wing
FLAPS = ((1.52, 3.82), (3.84, 6.37)); TOP_ = .885; LOW_ = lambda y: 1 - float(np.interp(y, [1.28, 3.7, 4.98, 6.44], [.158, .253, .232, .19])); BRAKES = ((1.75, 3.55, .64, .76), (3.90, 5.0, .62, .75), (5.0, 6.03, .62, .75))
E = engines(M, B); FIN = TA.fin(part, TL, CAP); tail(M, B, TL); tail_end(M, B, S); legs.main(M, B, out, WING, MB); legs.nose(M, B, out)
L = out['apu'][-1]; c = L.mean(0); m = -side(B.N(APU[0], B.at(*APU)), -1); w = part('apupipe', 30); PIPE_ = [*L[::6], *(L[::6] + m * .16)]
for a, b in zip(L, np.roll(L, -1, 0)): w.quad([a, b, b + m * .16, a + m * .16], None, 'burnt', out=c - (a + b) / 2)
w.fan([p + m * .16 for p in L], 'dark', -m)

# ==== the passenger door: swings out and down round its lower edge; stairs on its inside, one rail, two thin struts (as on the Falcon 2000)
HINGE = (float(B.on(4.29, 1.40)[0][1]), 1.395); OPEN = 128.; M.turn('doorL1(?!strut|rod)', 'door/L1', [(0, 0), (1, OPEN)], (3.8, *HINGE), (4.8, *HINGE), (4.3, .9, 3.0), Y); lining(part, 'doorL1', 'doorL1in', .055, 'pale', 'enamel'); jamb(part, out['L1'][1], 'jambL1', .10, 'gap')
def posed_point(name, p, state): q = M.matrix(name, state); return q[:3, :3] @ A(p) + q[:3, 3]
def airstair(): # drawn as it stands when the door is open, then turned back into the shut door
    o = part('doorL1steps', 30); b = lambda p: M.back('doorL1steps', p, **{'door/L1': 1}); x0, x1 = 4.075, 4.645
    def face(P, mat, out_, tile=None, uv=None):
        c = A(P).mean(0); q = [b(p) for p in P]; d = b(c + A(out_)) - b(c)
        if tile: [o.tri([q[i] for i in t], None, mat, '~' + tile, [uv[i] for i in t], out=d) for t in ((0, 1, 2), (0, 2, 3))]
        else: o.poly(q, mat, out=d)
    ang = np.linspace(B.at(4.36, 1.46), B.at(4.36, 3.07), 9); shell = [(lambda q: (q[1], q[2]))(posed_point('doorL1in', B.P(4.36, t) - A([0, math.cos(t), math.sin(t)]) * .054, {'door/L1': 1})) for t in ang]
    LIP = [tuple(np.array([1.21, 1.25]) + (np.array([2.075, .30]) - [1.21, 1.25]) * k / 5) for k in range(6)]; top = [(shell[0][0] + .02, 1.38), (1.02, 1.365)]
    for (y, z), nx in zip(LIP, LIP[1:] + [None]): top += [(y - .19, z), (y, z)] + ([(y - .015, z - .035)] if nx else [(y - .01, z - .07)])
    L = top + [p for p in shell[::-1] if p[0] < top[-1][0] - .03]
    for x, d in ((x0, -1), (x1, 1)): face([(x, *p) for p in L], 'enamel', (d, 0, 0))
    a0, a1, w = x0 + .012, x1 - .012, x1 - x0 - .024
    def tread(P, out_): # a brown cover with ribs along its length: lines of (y, z) from the back over the round nose
        s_ = np.r_[0, np.cumsum(np.linalg.norm(np.diff(A(P), axis=0), axis=1))]
        for p, q, s0, s1, d in zip(P, P[1:], s_, s_[1:], out_): face([(a0, *p), (a1, *p), (a1, *q), (a0, *q)], 'tread', (0, *d), 'tread', [(0, s0), (w, s0), (w, s1), (0, s1)])
    for (y, z), k in zip(LIP, range(6)):
        tread([(y - .20, z + .012), (y - .012, z + .014), (y + .012, z + .004), (y + .014, z - .016), (y + .002, z - .036)], [(0, 1), (.5, 1), (1, .2), (1, -.6)])
        a, c = (y - .004, z - .03), ((LIP[k + 1][0] - .20, LIP[k + 1][1]) if k < 5 else (y - .02, z - .10)); face([(x0, *a), (x1, *a), (x1, *c), (x0, *c)], 'enamel', (0, 1, .1))
        if k < 5: # the small lamp right under the nose of each step, by turns in front and behind, the uppermost in front
            m = A(a) * .84 + A(c) * .16; e = (A(c) - a); e = e / np.linalg.norm(e); xm = (x0 + .115, x1 - .115)[k % 2]
            for hw, hh, lift, mat in ((.056, .024, .004, 'steel'), (.047, .016, .007, 'lamplet')): face([(xm - hw, *(m - e * hh + [lift, 0])), (xm + hw, *(m - e * hh + [lift, 0])), (xm + hw, *(m + e * hh + [lift, 0])), (xm - hw, *(m + e * hh + [lift, 0]))], mat, (0, 1, .1))
    tread([(.90, 1.46), (1.05, 1.28)], [(1, .6)]); y, z = LIP[4]; tube(o, [b((x0 - .004, y - .10, z - .045)), b((x0 - .034, y - .10, z - .045)), b((x0 - .034, y - .02, z - .03))], .008, 'yellow', 4) # the yellow lever on the front side of the stairs, near the fifth step
    for t in np.linspace(B.at(3.95, 1.64), B.at(3.95, 2.97), 6): p = B.P(3.945, t); d = A([0, math.cos(t), math.sin(t)]); box(part('doorL1pins', 30), p - d * .062, .012, .012, .012, 'steel', [X, d, np.cross(X, d)], skip='+y') # latch pins along the front edge
    y3, z3 = LIP[2]; rail = [(4.625, 1.00, 2.36), (4.655, 1.13, 2.04), (4.765, 1.45, 1.34), (4.815, 1.60, .99), (4.822, 1.625, .92), (4.805, 1.615, .875), (4.765, 1.59, z3 - .015), (x1 - .005, y3 - .03, z3 - .015)]; tube(part('doorL1rail', 40), [M.back('doorL1rail', p, **{'door/L1': 1}) for p in rail], .016, 'chrome', 7, False) # the only rail: out of the cabin, down behind the stairs, and with a curl to the side of the third step
M.slide('doorL1rail', 'door/L1', [(0, -.32), (.55, -.32), (1, 0)], X); airstair()
def strut(name, top, low): # a thin stay that grows out of its tube: top on the frame, low (where it holds the open door) on the door
    low0 = M.back('doorL1in', low, **{'door/L1': 1}); U_ = np.linspace(0, 1, 13); yz = lambda p: A(p)[1:] - A(top)[1:]; P = [yz(posed_point('doorL1in', low0, {'door/L1': u})) for u in U_]; an = np.degrees(np.unwrap([math.atan2(p[1], p[0]) for p in P])); ln = [np.linalg.norm(p) for p in P]; d = unit(A([0, *P[0]])); t = A(top) * [0, 1, 1] + X * low[0]; k = min(ln) * .94; o = part('doorL1strut' + name, 40)
    tube(o, [t, t + d * k * .56], .0175, 'steel', 7); tube(o, [t + d * k * .55, t + d * k], .0135, 'chrome', 6, False); tube(o, [t + d * k * .54, t + d * k * .60], .0195, 'web', 7); tube(o, [t + d * (k - .03), t + d * k], .0155, 'web', 6); o = part('doorL1rod' + name, 40); tube(o, [t + d * (ln[0] - (ln[-1] - k) - .04), t + d * ln[0]], .0095, 'steel', 6); tube(o, [t + d * (ln[0] - .03), t + d * (ln[0] + .012)], .017, 'web', 6); names = f'doorL1(strut|rod){name}$'; legs.planar(M, names, 'door/L1', U_, an - an[0], t, [(0, 0)] * 13, 'x'); M.moves.append(Move('translate', f'doorL1rod{name}$', 'door/L1', [(u, l - ln[0]) for u, l in zip(U_, ln)], (0, 0, 0), d))
strut('A', (4.03, .895, 1.63), (4.03, 1.50, .87)); strut('B', (4.669, .895, 1.63), (4.669, 1.50, .87)) # one on each side, from the frame just over the sill to the third step
yb = float(B.on(4.29, 1.45)[0][1]); box(part('sill'), (4.29, yb - .155, 1.46), .355, .13, .012, 'steel'); [box(part('sill'), (x, yb - .13, 1.515), w, .10, .05, 'sand', skip='-z') for x, w in ((3.975, .045), (4.545, .105))] # the bright plate on the sill, and the two boxes beside it
# ==== the baggage door behind the wing: drawn as hinged at its lower edge (no photo shows it open)
lining(part, 'doorC1', 'doorC1in', .05, 'pale', 'enamel'); jamb(part, out['C1'][1], 'jambC1', .07, 'enamel'); hy = B.on(14.66, 1.61)[0]; M.turn('doorC1', 'door/C1', [(0, 0), (1, 104)], (14.19, hy[1], hy[2]), (15.14, hy[1], hy[2]), (14.66, 1.2, 2.3), Y)

# ==== small things
a = part('small', 30); up = lambda x, y=0.: (A([x, y, B.z_top(x, abs(y)) if y else B.z_top(x)]) - [0, 0, 1e-3], B.N(x, HP)); dn = lambda x, y=0.: (B.P(x, B.under(x, abs(y))) * [1, 1 if y >= 0 else -1, 1], -Z if abs(y) < .1 else side(B.N(x, B.under(x, abs(y))), 1 if y > 0 else -1)); on_pipe = lambda x: (A([x, 0, float(TA.top_(x)) - .002]), unit([-(float(TA.top_(x + .05)) - float(TA.top_(x - .05))) / .1, 0, 1]))
for y in (.045, -.045): blade(a, *up(5.49, y), .032, .085, .35, .75, .012) # two thin pins that lean back
for x in (3.89, 4.33): pad(a, *up(x), .13, .09, .022, 'white', .80)
pad(a, *up(5.85), .30, .20, .016, 'white', .78); pad(a, *up(6.345), .32, .20, .016, 'white', .78); pad(a, *up(8.6), .13, .09, .022); pad(a, *up(10.9), .12, .07, .012)
for x in (13.19, 13.595): blade(a, *on_pipe(x), .080, .066, .50, .55, .012) # two short pins on the pipe of the middle engine
p, m = on_pipe(13.94); blade(a, p, m, .14, .165, .50, .82, .012); q = p + A([.105, 0, .165]); slab(a, [q + [-.040, 0, -.004], q + [.185, 0, .010], q + [.198, 0, .020], q + [-.012, 0, .014]], .012, Y, 'white') # the swept VHF blade with its level tip
blade(a, dn(4.515)[0], -Z, .21, .38, .48, .71, .022); blade(a, *dn(3.95), .075, .065, .7, .4, .012); blade(a, *dn(5.00), .075, .075, .7, .4, .012); blade(a, dn(14.0, -.154)[0], -Z, .19, .29, .50, 1.02, .018)
p = B.P(10.37, B.under(10.37, .90)); blade(a, p, -Z, .15, .165, .75, .10, .016); q = p + A([.02, 0, -.168]); slab(a, [q + [-.075, .055, 0], q + [.085, .055, 0], q + [.085, -.055, 0], q + [-.075, -.055, 0]], .012, -Z, 'white') # a mast like a T turned over

bc = part('beacons', 40); [lathe(bc, [(-.01, r), (h * .50, r * .93), (h * .85, r * .60), (h, .003)], *q, 9, 'red', exact=True) for q, r, h in (((on_pipe(14.972) if CAP else (A([19.0, 0, 7.427]), Z)), .043, .040), (dn(8.83), .043, .045))] # flat red domes
if CAMERA: # the low white hump in front of the glass with the small framed window of the camera that sees through fog
    z = lambda x, y=0.: B.z_top(x, abs(y)) - .003; hi, lo = 1.150, 1.035; V_ = A([-1, -.74, -.60, 0, .60, .74, 1]); T_ = A([.0, .86, .99, 1, .99, .86, .0]); row_ = lambda x, h, w: [(x, w * v, z(x, w * v) + h * t) for v, t in zip(V_, T_)]
    G = A([row_(hi, .094, .098), row_(1.34, .052, .078), row_(1.56, .0, .050)]); T2 = [(G[i][j], G[i][j + 1], G[i + 1][j + 1], G[i + 1][j]) for i in (0, 1) for j in range(6)]; [a.quad(q, None, 'white', out=sum(q) / 4 - A([1.3, 0, 1.9])) for q in T2]; f0, f1 = A([(lo, .100 * v, z(lo, .100 * v)) for v in V_]), G[0] # a box with a nearly level top that runs out behind; its flat front leans back and has a dark pane in a white frame all round
    for i in range(6): a.quad([f0[i], f0[i + 1], f1[i + 1], f1[i]], None, 'white', out=A([-1, 0, 1]))
    m_ = (f0[3] + f1[3]) / 2; n_ = unit(np.cross(Y, f1[3] - f0[3])); n_ = n_ if n_[0] < 0 else -n_; u_ = f1[3] - f0[3]; a.quad([m_ + u_ * k + Y * w * j + n_ * .004 for k, w, j in ((-.33, .064, -1), (-.33, .064, 1), (.36, .046, 1), (.36, .046, -1))], None, 'pane', out=n_)
TIP_COVER, TIP_LAMP = ((9.66, 9.88), A([.50, .66])) if WINGLETS else ((9.455, 9.59), A([.34, .45])) # the clear cover in the front edge of the tip, along the wing, and which part of it the small coloured lamp takes
for sd in (1, -1):
    vane(a, *B.on(2.93, 2.30, sd), .10, .030); pitot(a, *B.on(3.38, 1.818, sd), .085, .16, .014); sd < 0 and pitot(a, *dn(3.40, -.56), .06, .11, .010); t = B.over(1.62, .47); pitot(a, side(B.P(1.62, t), sd), side(B.N(1.62, t), sd), .018, .036, .006)
    G_ = B.panes.P['front']; C = G_['uv']; ft = sorted([G_['c'] + G_['u'] * u + G_['v'] * v for u, v in C], key=lambda p: p[2])[:2]; f0, f1 = sorted(ft, key=lambda p: -p[1]); m = G_['n']; dw = unit(f1 - f0); off_ = np.cross(dw, m); off_ = off_ if off_[2] < 0 else -off_; w = [side(f0 + dw * .02 + off_ * .030, sd), side(f0 + dw * .31 + off_ * .030, sd)]; axle = side(f0 - dw * .015 + off_ * .048, sd); wiper(part('wipers', 30), w, side(m, sd), .008, [axle, side(f0 + dw * .16 + off_ * .031, sd)], 'hose', .008)
    wicks(a, WING, (8.1, 8.5, 8.9, 9.2) if WINGLETS else (8.2, 8.6, 9.0, 9.3), sd=sd); wicks(a, TAIL, (2.6, 3.1, 3.6), sd=sd)
    q0, q1 = [WING.at(0, v) for v in TIP_COVER]; QS = np.unique(np.round([q0, *[q for q in WING.s if q0 < q < q1], *(q0 + (q1 - q0) * TIP_LAMP), q1], 4)) # the clear front corner: light glass that follows the edge, and in it the small red or green lamp. Its rows and columns are those of the skin, so nothing comes through
    def round_(q): w = float(np.interp(q, *zip(*EDGE_))) / np.linalg.norm(np.diff(WING.rib(q)[0][:6].reshape(2, 3), axis=0)); C_ = [0, w * .10, w * .42, w] + ([] if WINGLETS else [w + (.28 - w) * .35, .28]); return [WING.P(q, c, 1) for c in C_[::-1]] + [WING.P(q, c, -1) for c in C_[1:]]
    K_ = A([round_(q) for q in QS]); m = (K_[:, 0] + K_[:, -1]) / 2; dk, d1 = q0 + (q1 - q0) * TIP_LAMP; o = part('tiplamp'); N_ = directions(K_, m)[0][2]
    grid(o, side(K_ + N_ * .005, sd), side(m, sd), 'lens', exact=True, mats=lambda i, j, nj=K_.shape[1] - 1: (None, ('red', 'green')[sd < 0] if dk - 1e-3 < QS[i] < d1 - 1e-3 and (1 if WINGLETS else 3) <= j < nj - (1 if WINGLETS else 3) else 'lens', None, None))
wicks(a, FIN, (6.66,), axis=2) # only one on the rudder
def beside_(x, z): # how far out the pipe's own flat pieces lie there
    o = [0.]
    for t in part['sduct'].T:
        a, b, c = t[0]; m = np.array([(b - a)[[0, 2]], (c - a)[[0, 2]]]).T
        if t[0][:, 1].min() > 0 and abs(np.linalg.det(m)) > 1e-6: u = np.linalg.solve(m, [x - a[0], z - a[2]]); o += [a[1] + u @ [b[1] - a[1], c[1] - a[1]]] if u.min() > -1e-6 and u.sum() < 1 + 1e-6 else []
    return max(o)
def tile(name, at, w, h, sd=1, turn=0., lift=.004, n=1, k=1.): # k: drawn so many times larger; a small flat piece of art.py on the skin: (x, z) of its middle, its size, its slope along the body
    x, z = at; o = part('small', 30); q = lambda u, v: (lambda X_, Z_: side(B.P(X_, B.at(X_, Z_)) + B.N(X_, B.at(X_, Z_)) * lift, sd))(x + u, z + v + u * turn); U = np.linspace(-w / 2, w / 2, n + 1)
    for a_, b_ in zip(U, U[1:]): P = [q(a_, -h / 2), q(b_, -h / 2), q(b_, h / 2), q(a_, h / 2)]; uv = [(u_ * k, v_ * k) for u_, v_ in ((a_ + w / 2, 0), (b_ + w / 2, 0), (b_ + w / 2, h), (a_ + w / 2, h))]; [o.tri([P[i] for i in t], None, 'white', '~' + name, [uv[i] for i in t], out=side(B.N(x, B.at(x, z)), sd)) for t in ((0, 1, 2), (0, 2, 3))]
tile('plate', (3.60, 1.665), .092, .082); tile('plate', (3.60, 1.665), .092, .082, -1); tile('vent', (15.29, 2.05), .12, .12); [part('small', 30).tri([P[i] for i in t], None, 'white', '~slats', [((0, 0), (.62, 0), (.62, .18), (0, .18))[i] for i in t], out=Y * s_) for s_ in (1, -1) for P in [[(x, s_ * (beside_(x, z) + .004), z) for x, z in ((15.19, 4.083), (15.50, 4.083), (15.50, 4.173), (15.19, 4.173))]] for t in ((0, 1, 2), (0, 2, 3))]; tile('louvres', (16.785, 2.068), .33, .105, -1, turn=.20, k=2.)
o = part('small', 30); P = [(x, y, float(B.P(x, B.under(x, abs(y)))[2]) - .004) for y in (-.15, 0, .15) for x in (14.85, 15.17)]; [o.tri([P[i] for i in t], None, 'white', '~grille', [((0, 0), (.32, 0), (0, .15), (.32, .15), (0, .30), (.32, .30))[i] for i in t], out=-Z) for t in ((0, 1, 3), (0, 3, 2), (2, 3, 5), (2, 5, 4))] # the dark grille in the belly behind the wing
for x, z, sd, l, w in ((16.67, 1.955, 1, .11, .075), (16.44, 1.99, -1, .07, .05)): p, m = B.on(x, z, sd); scoop(o, p, m, l, w, .030)
M.info.update(windows=WIN, len=LEN, span=SPAN)
def widen(name, by=.0016): # a door reaches this much over the edge of its hole. Body and moving parts are rounded to places of their own, more than a millimetre apart, and a dark dashed crack showed all round the shut door
    k = lambda p: tuple(np.round(p, 5)); E = {}; out_ = {}
    for t in part[name].T:
        for a, b, c in ((0, 1, 2), (1, 2, 0), (2, 0, 1)): E.setdefault(frozenset((k(t[0][a]), k(t[0][b]))), []).append((t[0][a], t[0][b], t[0][c]))
    for q in E.values():
        if len(q) == 1: a, b, c = q[0]; v = unit(b - a); n = unit((a - c) - v * ((a - c) @ v)); [out_.setdefault(k(p), []).append(n) for p in (a, b)]
    go = {p: unit(sum(n)) * by for p, n in out_.items()}
    for o in (part[name], part[name + 'in']): o.T = [(A([p + go.get(k(p), 0.) for p in t[0]]), *t[1:]) for t in o.T]
for n in ('doorL1', 'doorC1'): widen(n)
DOORS_ = [p for n in ('doorL1', 'doorC1') for t in part[n].T for p in t[0]]
def rings(level=0): # corners that stay, in metres of the page. 0: in the first shape: the round edges of the mouths and nozzles, corner by corner. 1: in the second shape, 2: in the third one, which is made from the second. 'doors': in the first two
    o = []; near = lambda name, *q: (lambda P: o.append(P[np.argmin(np.linalg.norm(P - A(q), axis=1))]))(np.concatenate([t[0] for t in part[name].T]))
    for name, picks in [] if level == 'doors' else [('lip' + k, ('front', 'out', 'in')) for k in 'LRM'] + [('nozzle' + k, ('back', 'edge')) for k in 'LR'] + [('tailpipe', ('back',))]:
        P = np.concatenate([t[0] for t in part[name].T]); c = (P.min(0) + P.max(0)) / 2; r = np.hypot(P[:, 1] - c[1], P[:, 2] - c[2]); a = np.degrees(np.arctan2(P[:, 2] - c[2], P[:, 1] - c[1]))
        f = dict(front=P[:, 0], out=-r - 9 * (P[:, 0] > P[:, 0].max() - .003), back=-P[:, 0] - .1 * r, edge=-P[:, 0] + .1 * r); f['in'] = r
        for p in picks:
            if level and p == 'edge': continue
            every = 30. if level == 2 or name == 'tailpipe' or level and p == 'in' else 15. if level else 360 / LIPS # the first shape keeps every corner of the round edges: with only those the simplifier leaves, a mouth had sixteen sides
            for k in range(0, round(360 / every), 2 if level == 2 and ('nozzle' in name or p == 'in' or p == 'out' and name != 'lipM') else 1):
                d = np.abs((a - every * k + 180) % 360 - 180); n = np.flatnonzero(d < 7 if name == 'tailpipe' else d < min(4, every / 3)); v = f[p][n]; m = n[v < v.min() + 1e-4]; o.append(P[m[np.argmin(d[m])]])
    if not level: # the round edges that one looks straight into, corner by corner: where the bright lip ends in the duct, the rim of the middle nozzle and, every other corner, where the inside of the three nozzles turns black
        ends = lambda name: np.unique(np.round(np.concatenate([t[0] for t in part[name].T]), 4), axis=0)
        for n in 'LRM': o += list(E[dict(L=1, R=-1, M=0)[n]].mouth * [1, -1 if n == 'R' else 1, 1])
        q = ends('tailpipe'); o += [p for p in q if p[0] > 19.36]
        for n in 'LRM': o += list(ends('lip' + n)) # every corner of the bright lips, or their reflection gets a zigzag
        for q in (q[q[:, 0] < 19.24], *(p[p[:, 0] < p[:, 0].min() + .002] for p in map(ends, ('nozzleL', 'nozzleR')))): o += list(q[np.argsort(np.arctan2(q[:, 2] - q[:, 2].mean(), q[:, 1] - q[:, 1].mean()))][::2])
    if level == 'doors': # the skin keeps every corner that it shares with one of the two doors, or a dashed crack shows beside the painted line
        k = lambda n: {tuple(np.round(p, 4)): p for t in part[n].T for p in t[0]}; o += [p for q, p in k('fuselageskin').items() if any(math.dist(p, d) < .003 for d in DOORS_)]
    if level in (1, 2): # places round both doors, or a black gap opens between door and body; where the two shells of the reverser begin and end; the corners of the fin and its cap; the edges of the dark in the nozzle and in the exhaust of the auxiliary power unit
        for x in (3.888, 4.689): [near('doorL1', x, B.on(x, z)[0][1], z) for z in (1.53, 1.95, 2.4, 2.85, 3.065)]
        [near('doorL1', x, B.on(x, z)[0][1], z) for x in (4.02, 4.56) for z in (1.40, 3.195)]; [near('doorC1', x, B.on(x, z)[0][1], z) for x in (14.19, 15.14) for z in (1.67, 1.97, 2.28)]
        o += [side(B.P(x, t), sd) for x, t in [(SHELL, HP - SLIT), (SHELL, .6), (SHELL, -.6), (SHELL, SLIT - HP), (float(EDGE(HP)), HP - SLIT), (float(EDGE(HP)), SLIT - HP)] for sd in (1, -1)]
        for t in (HP, .6, -.6, -HP): [near('fuselageskin', *side(B.P(SHELL, t), sd)) for sd in (1, -1)]
        for q in ((16.07, 0, 5.), (18.804, 0, 5.), (19.388, 0, 7.04), (18.68, .048, 6.93), (18.68, -.048, 6.93), *([(17.72, 0, 7.366), (18.5, 0, 7.558), (18.42, .16, 7.36), (18.42, -.16, 7.36)] if CAP else [])): near('fin', *q)
        for q, k in [(WING.s[-1], .02), (WING.s[-1], 1.), (YQ(3.79), 0.), (YQ(3.79), 1.), (YQ(9.05), 0.), (q9 + (.33 if WINGLETS else 0), 0.)] + ([(q9 + .45, 0.), (q9 + .45, 1.)] if WINGLETS else []): [near('wings', *side(WING.P(q, k, 1), sd)) for sd in (1, -1)] # the tips of the wings, their bend, and the front edge where the outer slat ends: without it the edge of the second shape lies up to 7 cm too far back there, and a piece of the wing stays standing in front of the slat's cut
        c = A([19.4, 0, 2.90]); S_ = [(.925, .30)]
        for s, back in S_:
            for t in np.radians((-90, -30, 30, 90) if level == 2 else (-90, -60, -30, 0, 30, 60, 90)): [near('tailpipe', *side([EDGE(t) - back, *(c[1:] + (B.P(EDGE(t), t)[1:] - c[1:]) * s)], sd)) for sd in (1, -1)]
        o += PIPE_
        [near('sduct', *q) for q in [(12.742, 0, 3.72), (12.69, 0, 3.64)] + [(x, y * sd, z) for x, y, z in ((13.42, .222, 3.75), (14.10, .38, 3.80)) for sd in (1, -1)] + [(15.5, 0, 4.7)]] # the front edge of the pipe's keel, its sides, and the back of the pipe
    return [[round(float(-p[1]), 4), round(float(p[2]), 4), round(float(p[0]) - LEN_ / 2, 4)] for p in o]
if __name__ == '__main__':
    LEN_ = np.concatenate([p.points() for p in part.values() if p.T]); LEN_ = float(LEN_[:, 0].max() + LEN_[:, 0].min())
    M.layout(); M.write(ROOT); M.config(ROOT, {'L1': ('stairs', 7, dict(deep=1.2)), 'C1': ('cargo', 5, dict(deep=.8))}, (LEN, SPAN), halfwidth=1.35, holdglass='all', places=[[(q['x'] - 2) / 2048, (q['y'] - 2) / 1024, (q['x'] + (q['a1'] - q['a0']) * q['ka'] + 2) / 2048, (q['y'] + (q['b1'] - q['b0']) * q['kb'] + 2) / 1024] for q in M.sheet.values()], hold=rings('doors'), finehold=rings(), midhold=rings(1), farhold=rings(2), finebox=[[-1, 1, 7.12, 9, 7, 10], [-.62, .62, 3.4, 4.05, 2.55, 4.6]], farflat=[[-1, 1, 4.95, 9, 5, 10]], farthin=[dict(box=[.05, 4, 4.28, 4.90, 6.2, 10.4], n=12), dict(box=[.6, 1.45, 2.66, 3.10, 2.45, 6.8], n=10)], **art.settings(M, T)) # every window keeps its corners in the first two shapes
