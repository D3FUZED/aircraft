# shape.py: the Dassault Falcon 2000 LX and LXS (with winglets and the fat cap on the fin), all of it from the numbers in measures.json. x metres behind the nose tip, y metres to the left, z metres above the ground.
# body.py: the round skin with its flat panes. lifting.py: wing, tailplane, fin; there TIP=plain and CAP=plain give the wing tip and the fin of the 2000EX. rear.py: engines, pylons, tail. legs.py: landing gear. This file: what is cut into the skin, doors, small things.
import sys, os; HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(HERE + '/../..'); T = os.environ.get('TYPE') or os.path.basename(HERE); sys.path[:0] = [HERE, ROOT + '/kit']
import math, numpy as np
from body import *; from lifting import *; from skin import *; from engine import *; from gear import *; from small import *; from model import *
M = Model(T, dict(seal=(.60, .61, .62), tread=(.40, .38, .36), brass=(.66, .55, .34), belly=(.95, .95, .945), leg=(.65, .66, .665), duct=(.105, .105, .11), zinc=(.35, .36, .33), bronze=(.27, .24, .20), mirror=(.70, .71, .72))); part = M.part; LEN, SPAN = 20.228, 21.38 if TIP == 'winglet' else 19.238
B = body(); zy = B.zy
from rear import *; import legs
import small
def wick(o, p, back=X, length=.14, r=.0045, mat='pale'): p, b = A(p), unit(back); tube(o, [p - b * .02, p + b * length], [r * 1.6, r * .9], mat, 3, caps=False)
def tip_glass(sd): # black glass that lies only over the front edge and follows the bend, pointed at both ends, with the red or green lamp at its inner end and the white one behind it
    a, b = YQ(9.835), YQ(10.180); q = [a, a + .035, *[v for v in WING.s if a + .06 < v < b - .06], b - .035, b]; o = part('tiplamp', 60); wide = lambda v: .068 * max(.22, 1 - abs((v - (a + b) / 2) / ((b - a) / 2)) ** 5); w0 = lambda v: float(np.interp(v, *zip(*EDGE))); G = np.array([[WING.P(v, c / LONG(v), t) for t, c in ((1, wide(v)), (1, min(w0(v) * .13, wide(v) * .5)), (1, 0), (-1, min(w0(v) * .13, wide(v) * .5)), (-1, wide(v)))] for v in q]); m = (G[:, 0] + G[:, -1]) / 2; N = directions(G, m)[0][2]; lk, pl, uv = looks('glass'); grid(o, side(G + N * .006, sd), side(m, sd), lk, pl, uv) # its rows are the wing's own, so that no metal comes through
    for a, r_, c in ((YQ(9.915), .026, 'red' if sd > 0 else 'green'), (YQ(10.065), .020, 'lamp')): p = WING.P(a, .0, 1); f = unit(p - WING.P(a, .06, 1) / 2 - WING.P(a, .06, -1) / 2); e = unit(WING.P(a + .02, 0, 1) - WING.P(a - .02, 0, 1)); g = np.cross(f, e); o.fan([side(p + f * .0085 + e * r_ * 1.5 * math.cos(t) + g * r_ * .62 * math.sin(t) - f * .012 * abs(math.sin(t)), sd) for t in np.linspace(0, 2 * math.pi, 8, endpoint=False)], c, side(f, sd))
small.wick = wick # leaner than the kit's: 6 triangles instead of 18; light grey, as on every photo
def pitot(o, p, n, out=.09, length=.27, r=.016, flow=X): n, f, w = small._axes(n, flow); e = A(p) + n * out + f * .03; blade(o, p, n, length * .55, out + r, .75, .25, r * 1.6, 'white'); tube(o, [e + f * .02, e - f * length], [r, r * .6], 'chrome', 6) # a white foot and a silver tube
def wiper(o, path, n, width, arm, mat, lift): m = unit(n); tube(o, A(path) + m * lift, width / 2, mat, 4, False); tube(o, A(arm) + m * lift * 1.6, width * .7, mat, 4, False); lathe(o, [(-.01, width * 1.6), (lift * 2.4, width * 1.4), (lift * 2.5, .003)], arm[0], m, 6, mat, exact=True)
for n_, px in (('glass', 225), ('cabin', 225), ('fan', 170), ('plug', 300), ('grille', 330), ('hub', 387), ('hubn', 387), ('tread', (440, 160)), ('lampface', 620), ('icelamp', 420), ('bowl', 267), ('step', (90, 190)), ('cone', (90, 170)), *[(f'fin{k}', 66) for k in 'LR'], *[(f'fincap{k}', 55) for k in 'LR'], *[(f'tail{k}{q}', 36) for k in 'LR' for q in 'tb']): M.place(n_, px) # drawings that several parts share: more pixels a metre than the skin has. The fin gets more than its share, it is what one looks at from the side

# ==== the skin with all that is cut into it. The first cut that covers a place has it
NBODY = 16; S = Skin(B, n=NBODY, tol=.012, fold=False); S.tol = lambda x: .012 * max(.5, float(np.interp(x, S.F.x, S.F.w) / S.F.w.max()) ** .7) * (.40 if x < .7 else .55 if x < 4.2 else 1); S.thin = lambda x: .10 if x < 2.6 else .30 if x < 4 else .62; folds(S); S.stretch = .4; S.close = lambda x, t: .0096 if x < 4.2 else .0165 if t > -.55 else .028 # no edge of the net lies further inside the round skin than 1 cm at the nose, 1.6 cm elsewhere, 2.8 cm under the belly. Before that the shoulders behind the windows were dented by up to 11 cm
S.n = 22; S.ring(1.715); S.n = NBODY # the joint of the nose cone: a line that runs across the light, so it gets more corners than the rest
S.ring(17.60) # and of the tail cone
S.line([(float(x), B.over(float(x), max(.004, float(FIN.on(x, B.z_top(x) + .01, 1, 2)[0][1]) - .004))) for x in [*np.arange(15.1, 18.5, .45), 18.7]], step=9) # corners along the foot of the fin: without them the skin sinks away from it here and there, and the seam goes up and down
FLAT = lambda P: [(float(p[0]), math.atan2(p[2] - float(B.centre(p[0])), abs(p[1]))) for p in P] # places on the skin of the left side -> (x, direction)
def oval(x, z, a, b, n=22, p=2.6): return [(x + a * math.copysign(abs(math.cos(t)) ** (2 / p), math.cos(t)), z + b * math.copysign(abs(math.sin(t)) ** (2 / p), math.sin(t))) for t in 2 * math.pi * (np.arange(n) + .5) / n]
PANE_AT = dict(centre=.02, front=.63, middle=1.32, rear=1.98); RIM = .014 # where each pane begins on the place `glass`; how far its rubber and the silver line round that go beyond the glass
def pane_uv(k): q = B.panes.P[k]; return lambda p: (PANE_AT[k] + (abs((A(p) - q['c']) @ q['u']) if k == 'centre' else (A(p) - q['c']) @ q['u']), -(A(p) - q['c']) @ q['v'])
def pane_edge(k, d, r=.03, n=3): return corners(grow(B.panes.P[k]['uv'], d), r + max(d, 0), n) # its outline d metres outside the glass, in the metres of its own plane
def glass(): # the seven panes: each is a flat piece of its own, and its rubber, the silver line, what one sees behind it and what it mirrors are drawn on it (paint.py)
    for k, q in B.panes.P.items():
        L = A([q['c'] + q['u'] * a + q['v'] * b for a, b in dense(pane_edge(k, RIM), .16)])
        if k == 'centre': # goes over the middle: its left half, open at the crown
            i = [j for j in range(len(L)) if L[j][1] > 1e-3]; s = next(j for j in i if L[j - 1][1] <= 1e-3); L = np.roll(L, -s, 0); L = L[:next(j for j in range(len(L)) if L[j][1] <= 1e-3)]; a, b = [A([x, 0, B.z_top(x)]) for x in (L[0][0], L[-1][0])]; Q = [(a[0], HP), *FLAT(L), *[(x, HP) for x in np.linspace(b[0], a[0], 9)[:-1]]]
        else: Q = FLAT(L)
        S.cut('pane' + k, Q, step=.2, pic=('glass', pane_uv(k)))
glass()
WIN = [r[1] for r in D.rows('cabin_windows.middles', 'number', 'x')]; WZ = 2.628; GW, GH = .277, .358; LOOKS = (0, 1, 2, 1, 0, 1, 2, 1, 0) # size with the silver rim; which of the three drawings each window has: clear, the back of a seat behind it, the edge of the blind just in sight
for i, x in enumerate(WIN): S.cut(f'win{i}', zy(oval(x, WZ, GW / 2 + .002, GH / 2 + .002, 20, 2.6)), step=.14, pic=('cabin', lambda p, x=x, k=LOOKS[i]: (k * .32 + p[0] - x, p[2] - WZ)))
DOOR = rounded(3.888, 4.689, 1.38, 3.175, .13, 4); S.cut('L1', zy(DOOR), 'doorL1', sides=(1,), step=.2)
HOLD = rounded(12.02, 12.93, 1.37, 2.468, (.03, .03, .05, .02), 3); S.cut('C1', zy(HOLD), 'doorC1', sides=(1,), step=.2)
GRILLE = (17.20, 2.50, .1185, .086); S.cut('grille', zy(oval(*GRILLE, 18, 2.1)), sides=(-1,), step=.2, pic=('grille', lambda p: (p[0] - GRILLE[0], p[2] - GRILLE[1])))
# landing lamps: a big level oval of clear plastic in the front of the wing fairing with a lamp inside; the small round ice lamp above it
def on_skin(x0, z0, L): # a flat outline (metres along the body, metres round it) laid on the skin round (x0, z0)
    q = S.F.to((x0, B.at(x0, z0))); k = np.interp(x0, S.F.x, S.F.w); g = np.linalg.norm(B.P(x0, B.at(x0, z0) + .01) - B.P(x0, B.at(x0, z0) - .01)); h = np.linalg.norm(np.diff(S.F.to([(x0, B.at(x0, z0) - .01), (x0, B.at(x0, z0) + .01)]), axis=0)); s = h / g; return [tuple(v) for v in S.F.back(A([(q[0] + a, q[1] + b * s) for a, b in L]))]
LAMP = (7.207, 1.236); ICE = (6.90, 1.484, .054) # their middles as seen from the side, and the radius of the ice lamp
_o = [(7.592, 1.207), (7.534, 1.144), (7.383, 1.104), (7.179, 1.100), (6.985, 1.134), (6.868, 1.198), (6.828, 1.264), (6.883, 1.321), (7.028, 1.358), (7.220, 1.362), (7.410, 1.332), (7.546, 1.274)] # the oval as a photo from the left shows it
LAMP_OUT = lambda n: [tuple(v) for v in PchipInterpolator(np.arange(-3, 16), A([_o[k % 12] for k in range(-3, 16)]))(np.arange(n) * 12 / n)]
_c, _n = B.on(*LAMP); _u = unit(X - _n * _n[0]); _w = np.cross(_n, _u); _w = _w if _w[2] > 0 else -_w; BOWL = lambda p: ((A(p) - _c) @ _u, (A(p) - _c) @ _w) # metres in its drawing
S.cut('landing', zy(LAMP_OUT(22)), step=.3, pic=('bowl', BOWL)) # its clear glass lies flush in the skin; the silver reflector and the round lamp behind it are drawn on it
S.cut('icelamp', on_skin(*ICE[:2], [(ICE[2] * math.cos(t), ICE[2] * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 12, endpoint=False)]), step=.3, pic=('icelamp', lambda p, c=B.on(*ICE[:2])[0]: (p[0] - c[0], math.copysign(math.hypot(p[1] - c[1], p[2] - c[2]), p[2] - c[2]))))
# hollows of the landing gear: in front two doors at the sides, then a narrow slot for the leg that two plates behind the leg close; under the wing root one door on each side
U = B.under; from legs import NF, NS
KEEL_ = lambda a, b: [(float(x), -HP) for x in np.linspace(b, a, max(2, int(math.ceil((b - a) / .11)) + 1))[:-1]] # the open side of an outline along the keel, with so many points that none of them leaves the middle line
S.cut('noseF', [(NF[0], -HP), (NF[0], U(NF[0], NF[2])), (NF[1], U(NF[1], NF[2])), *KEEL_(NF[0], NF[1])], 'geardoorF*', step=.2)
S.cut('noseL', [(NS[0], -HP), (NS[0], U(NS[0], NS[3])), (NS[1], U(NS[1], NS[3])), *KEEL_(NS[0], NS[1])], 'geardoorNL', step=.2)
S.cut('noseU', [(NS[1], -HP), (NS[1], U(NS[1], NS[3])), (NS[2], U(NS[2], NS[4])), *KEEL_(NS[1], NS[2])], 'geardoorNU', step=.2)
MB = (10.42, 11.14, .74, 1.165); S.cut('mainbay', S.F.dense([(MB[0], U(MB[0], MB[2])), (MB[1], U(MB[1], MB[2])), (MB[1], B.at(MB[1], MB[3])), (MB[0], B.at(MB[0], MB[3]))], .19), 'geardoorB*', step=.4)
S.root(WING, 'root wing'); S.root(PYL, 'root pylon')
out = S.build(part); _q = part('fuselageskin'); _was = len(_q.T); _q.T = [t for t in _q.T if min(float(p[0]) for p in t[0]) < B.x1 - .001]; print('the lid of the rear end is gone:', _was - len(_q.T), 'triangles') # the skin closes its rear end with a flat white lid. The end of the tail is an open pipe (rear.py): behind that lid nobody would see how deep it is
LAMP_AT = (_c + _n * .02 + _u * .03, _n)

# ==== wings with their bare metal front edge, tail, engines, landing gear
YQ = lambda y: WING.at(.5, y); chord = lambda y: float(np.interp(y, [0, 1.28, 3.79, 9.34], [4.81, 4.065, 2.638, 1.219])); GAPS = [(YQ(3.782), YQ(3.797)), (YQ(9.335), YQ(9.345))]; END = WING.s[-3] + .073 if TIP == 'winglet' else WING.s[-1]; LONG = lambda q: float(np.linalg.norm(WING.rib(q)[0][3:6] - WING.rib(q)[0][:3]))
q9 = YQ(9.34); JOINT = YQ(9.755); GAPS += [(q, q + .008) for q in (JOINT, WING.s[int(np.argmin(np.abs(WING.s - YQ(10.215))))], END - .080)] if TIP == 'winglet' else []; GAPS = [(a, min(b, a + .005) if a > END - .1 else b) for a, b in GAPS]; EDGE = [(YQ(y), SLAT * chord(y)) for y in (.3, 1.28, 2.5, 3.79, 6, 9.34)] + ([(q9 + .5, .105), (q9 + 1.0, .088), (END, .070)] if TIP == 'winglet' else [(WING.s[-1], .08)])
for sd in (1, -1):
    n = 'LR'[sd < 0]; WING.build(part, 'wings', (f'wing{n}t', f'wing{n}b'), sd, cols=(0, .010, .04, .28, .50, .76, 1.), edge=EDGE, edge_to=(YQ(1.275), END - .080) if TIP == 'winglet' else (YQ(1.0), 99), body=B, step=9, must=(JOINT,) if TIP == 'winglet' else ())
    for a, b in GAPS: # the ends of the slats: thin dark lines round the metal edge
        w = float(np.interp(a, *zip(*EDGE))) / LONG(a); K_ = [w, *[w * v for v in (.50, .16, .035)], 0]; Q_ = [[WING.P(q, c, 1 if i < len(K_) else -1) for q in (a, b)] for i, c in enumerate(K_ + K_[-2::-1])]; m = WING.P(a, .3, 1) / 2 + WING.P(a, .3, -1) / 2; Q_ = np.array(Q_); t = unit(np.array([Q_[min(i + 1, len(Q_) - 1), 0] - Q_[max(i - 1, 0), 0] for i in range(len(Q_))])); n_ = Q_[:, 0] - m; n_ = unit(n_ - t * (n_ * t).sum(1)[:, None]); Q_ = side(Q_ + n_[:, None] * (.0035 if a < q9 + .1 else .0045), sd) # lifted straight off the skin, or it dips under at the corners
        for g, h, n_i in zip(Q_, Q_[1:], n_): part('slatgaps', 30).quad([g[0], g[1], h[1], h[0]], None, 'dark', out=side(n_i, sd))
for y, x0, x1, w, d in ((2.4, 11.42, 11.99, .10, .10), (3.7, 11.52, 12.16, .10, .115), (4.94, 11.95, 13.0, .12, .162), (6.42, 12.46, 12.90, .055, .040), (7.5, 12.80, 13.13, .05, .045)):
    k = np.array([0, .09, .36, .72, 1.]); xs = x0 + (x1 - x0) * k; f = np.where(k < .42, np.sqrt(np.abs(1 - (1 - k / .42) ** 2)), np.clip(1 - ((k - .42) / .58) ** 2, 0, 1) ** .8); low = np.array([WING.z(q, y, -1) for q in np.minimum(xs, wpt(y)[2] - .02)]) + .006; hw = w / 2 * np.maximum(f, .03) ** .8; A_ = np.radians((-180, -135, -90, -45, 0)) # the cover of a flap track: a long drop under the skin; its upper half inside the wing is not drawn
    for sd in (1, -1): G = np.array([[(q, y + math.cos(a) * h, z + math.sin(a) * (d * g + .008)) for a in A_] for q, h, z, g in zip(xs, hw, low, f)]); grid(part('flaptracks' + 'LR'[sd < 0], 45), side(G, sd), side(np.array([(q, y, z + .02) for q, z in zip(xs, low)]), sd), 'white', 'track' + 'LR'[sd < 0], lambda p, n, i, j, sd=sd: (p[0] * sd, float(A_[j]) * .04)); H = side(G, sd); [part('flaptracks' + 'LR'[sd < 0], 45).quad([H[i][0], H[i + 1][0], H[i + 1][-1], H[i][-1]], None, 'white', out=Z) for i in (2, 3)] # and a lid where it ends behind the wing
E = engines(M, B); tail(M, B); legs.main(M, B, out); legs.nose(M, B, out)

# ==== the passenger door: swings out and down round its lower edge; stairs on its inside, one rail, two thin struts
HINGE = (.735, 1.375); OPEN = 128.; M.turn('doorL1(?!strut|rod)', 'door/L1', [(0, 0), (1, OPEN)], (3.8, *HINGE), (4.8, *HINGE), (4.3, .9, 3.0), Y); lining(part, 'doorL1', 'doorL1in', .055, 'pale', 'pale'); jamb(part, out['L1'][1], 'jambL1', .10, 'pale')
def airstair(): # drawn as it stands when the door is open, then turned back into the shut door
    o = part('doorL1steps', 30); b = lambda p: M.back('doorL1steps', p, **{'door/L1': 1}); mid = b((4.36, 1.6, .5)); x0, x1 = 4.075, 4.645
    def face(P, mat, out_): c = A(P).mean(0); o.poly([b(p) for p in P], mat, out=b(c + A(out_)) - b(c))
    ang = np.linspace(B.at(4.36, 1.44), B.at(4.36, 3.05), 9); shell = [(lambda q: (q[1], q[2]))(M.posed_point('doorL1in', B.P(4.36, t) - A([0, math.cos(t), math.sin(t)]) * .054, {'door/L1': 1})) for t in ang]
    LIP = [(1.20, 1.23), (1.375, 1.028), (1.55, .826), (1.72, .624), (1.89, .422), (2.06, .22)]; top = [(shell[0][0] + .02, 1.36), (1.02, 1.345)]
    for (y, z), nx in zip(LIP, LIP[1:] + [None]): top += [(y - .19, z), (y, z)] + ([(y - .015, z - .035)] if nx else [(y - .01, z - .05)])
    top = [top[0], top[1]] + [p for i, p in enumerate(top[2:])]; L = top + [p for p in shell[::-1] if p[0] < top[-1][0] - .03]
    for x, d in ((x0, -1), (x1, 1)): face([(x, *p) for p in L], 'pale', (d, 0, 0))
    for (y, z), k in zip(LIP, range(6)):
        P = [b(p) for p in ((x0 + .012, y - .20, z + .012), (x1 - .012, y - .20, z + .012), (x1 - .012, y + .012, z + .012), (x0 + .012, y + .012, z + .012))]; o.quad(P, None, 'white', 'step', [(0, 0), (.55, 0), (.55, .21), (0, .21)], b((x0 + .2, y - .1, z + .5)) - P[0]); face([(x0 + .012, y + .012, z + .012), (x1 - .012, y + .012, z + .012), (x1 - .012, y + .004, z - .028), (x0 + .012, y + .004, z - .028)], 'pale', (0, 1, 0)) # a dark tread with a light front edge
        a, c = (y, z - .02), ((LIP[k + 1][0] - .20, LIP[k + 1][1]) if k < 5 else (y - .01, z - .05)); face([(x0, *a), (x1, *a), (x1, *c), (x0, *c)], 'pale', (0, 1, .1))
    face([(x0 + .03, .90, 1.44), (x1 - .03, .90, 1.44), (x1 - .03, 1.05, 1.26), (x0 + .03, 1.05, 1.26)], 'step', (0, 1, .6))
    for t, z in zip(np.linspace(B.at(3.95, 1.62), B.at(3.95, 2.95), 4), range(4)): p = B.P(3.945, t); d = A([0, math.cos(t), math.sin(t)]); box(part('doorL1pins', 30), p - d * .062, .012, .012, .012, 'steel', [X, d, np.cross(X, d)], skip='+y') # latch pins along the front edge
    R_ = lambda *P: tube(part('doorL1rail', 40), [M.back('doorL1rail', p, **{'door/L1': 1}) for p in P], .0125, 'chrome', 6, False)
    for x in (RAILS['A'][0], RAILS['B'][0]): # the lower ends of both rails bend back level to the edge of the door; a thin upright brace holds each of them
        y9, z9 = RAILS['A'][2]; low = min(shell, key=lambda p: abs(p[1] - (z9 - .065))); R_((x, y9 - .010, z9 + .010), (x, y9 + .004, z9 - .022), (x, y9 - .016, z9 - .052), (x, y9 - .07, z9 - .063), (x, low[0] - .01, z9 - .065)); q = min(shell, key=lambda p: abs(p[1] - 1.20)); R_((x, 1.42, z9 + (y9 - 1.42) * .96), (x, q[0] - .01, q[1]))
RAILS = dict(A=(3.95, (.785, 2.29), (2.17, .96)), B=(4.65, (.785, 2.29), (2.17, .96))) # the two handrails, steel, 2.5 cm: from a guide in the doorway to a place outside the door that moves with it (y, z)
def posed_point(name, p, state): q = M.matrix(name, state); return q[:3, :3] @ A(p) + q[:3, 3]
M.posed_point = posed_point
airstair()
def strut(name, x, top, low, a, c, r=(.0125, .0105), k=7): # a rail that slides in its guide: a tube of `a` metres turns round `top` on the frame, a bar of `c` metres comes out of it and holds `low`, a place that moves with the door
    low0 = M.back('doorL1in', (x, *low), **{'door/L1': 1}); U = np.linspace(0, 1, 13); yz = lambda p: A(p)[1:] - A(top); P = [yz(M.posed_point('doorL1in', low0, {'door/L1': u})) for u in U]; an = np.degrees(np.unwrap([math.atan2(p[1], p[0]) for p in P])); ln = [np.linalg.norm(p) for p in P]; d = unit(A([0, *P[0]])); t = A([x, *top])
    tube(part('doorL1strut' + name, 40), [t, t + d * a], r[0], 'chrome', k); tube(part('doorL1rod' + name, 40), [t + d * (ln[0] - c), t + d * ln[0]], r[1], 'chrome', k, False); names = f'doorL1(strut|rod){name}$'; legs.planar(M, names, 'door/L1', U, an - an[0], t, [(0, 0)] * 13, 'x'); M.moves.append(Move('translate', f'doorL1rod{name}$', 'door/L1', [(u, l - ln[0]) for u, l in zip(U, ln)], (0, 0, 0), d))
for k_, v_ in RAILS.items(): strut(k_, *v_, .975, .965) # both at the same height, so that full2.py lets one moving part do for the two
for k_, x_ in (('C', 4.03), ('D', 4.60)): strut(k_, x_, (.895, 1.63), (1.50, .87), .55, .50, (.0115, .0080), 4) # the two thin stays beside the lower steps, from the frame just over the sill to the third step
box(part('sill'), (4.29, .52, 1.44), .355, .13, .012, 'dull') # it ends behind the lining of the shut door
# ==== the baggage door behind the wing: drawn as hinged at its lower edge (no photo shows it open)
lining(part, 'doorC1', 'doorC1in', .05, 'pale', 'rim'); jamb(part, out['C1'][1], 'jambC1', .07, 'pale'); hy = B.on(12.5, 1.385)[0]; M.turn('doorC1', 'door/C1', [(0, 0), (1, 104)], (12.02, hy[1], hy[2]), (12.93, hy[1], hy[2]), (12.5, 1.2, 2.3), Y)

# ==== small things
a = part('small', 30); up = lambda x, y=0.: (A([x, y, B.z_top(x, abs(y)) if y else B.z_top(x)]) - [0, 0, 1e-3], B.N(x, math.pi / 2)); dn = lambda x, y=0.: (B.P(x, B.under(x, abs(y))) * [1, 1 if y >= 0 else -1, 1], -Z if abs(y) < .1 else side(B.N(x, B.under(x, abs(y))), 1 if y > 0 else -1))
blade(a, *up(7.42), .25, .285, .36, .92, .020); drop(a, *up(6.38), .32, .21, .036, front=.42, rows=(0, .08, .25, .50, .82, 1.)); pad(a, *up(8.22), .13, .09, .022); pad(a, *up(10.6), .12, .07, .012) # a low round lens at x 6.4
for y in (.075, -.075): blade(a, *up(5.465, y), .055, .055, .6, .75, .016) # a pair of small swept aerials
for x, foot, h, tip, sweep, t in ((4.515, .25, .30, .52, .92, .022), (3.93, .075, .065, .7, .4, .012), (5.00, .075, .075, .7, .4, .012), (5.87, .075, .075, .7, .4, .012)): blade(a, *dn(x), foot, h, tip, sweep, t)
pad(a, *dn(5.53), .40, .035, .040, 'white', .85); blade(a, *dn(7.96, .85), .07, .06, .8, .3, .012); blade(a, dn(13.91, .34)[0], -Z, .24, .225, .52, .95, .020)
p, m = dn(NF[0] + .03, -NF[2] - .055); tube(a, [p - m * .01, p + m * .055 + X * .01, p + m * .10 + X * .035], [.013, .010, .006], 'bronze', 5) # a dark peg at the front upper corner of the right nose gear door
for sd in (1, -1): p, m = B.on(11.93, 1.205, sd); drop(a, p, m, .62, .15, .075, front=.60, rows=(0, .08, .30, .60), back=(.60, 'dark')) # behind the wing the fairing ends in a small stub with a dark half-round opening
for p, m in (up(13.05), dn(6.41)): lathe(part('beacons'), [(-.01, .064), (.020, .0615), (.044, .044), (.056, .003)], p, m, 9, 'red', exact=True)
# no window for a camera on the nose: one aircraft of the five on the photos has it (D-BOOK), the LXS of the maker has none
for x0, x1 in ((3.86, 4.29), (4.29, 4.75)): (p, m), (q, _) = B.on(x0, 3.214), B.on(x1, 3.214); f = unit(q - p); m = unit(m - f * (m @ f)); box(a, (p + q) / 2, float(np.linalg.norm(q - p)) / 2, .007, .005, 'white', [f, m, np.cross(f, m)], skip='-y') # the strip above it that keeps the rain out
for sd in (1, -1):
    p, m = B.on(2.93, 2.285, sd); lathe(a, [(-.005, .031), (.008, .028), (.0085, .002)], p, m, 9, 'dark'); tube(a, [p + m * .006, p + m * .030 + X * .022, p + m * .036 + X * .170], [.012, .010, .0045], 'dull', 4) # the vane: a round hub with a slim pin
    pitot(a, *B.on(3.40, 1.80, sd), .085, .16, .014); p, m = dn(3.33, .518 * sd); pitot(a, p, m, .065, .13, .011)
    G_ = B.panes.P['front']; C = G_['uv']; foot = sorted([G_['c'] + G_['u'] * u + G_['v'] * v for u, v in C], key=lambda p: p[2])[:2]; f0, f1 = sorted(foot, key=lambda p: -p[1]); m = G_['n']; dw = unit(f1 - f0); off_ = np.cross(dw, m); off_ = off_ if off_[2] < 0 else -off_; tube(part('wipers', 30), [side(f0 + dw * .010 + off_ * .030 + m * .008, sd), side(f0 + dw * .10 + off_ * .022 + m * .012, sd), side(f0 + dw * .195 + off_ * .010 + m * .008, sd)], [.0065, .005, .004], 'hose', 4) # a short black arm at the lower outer corner of the front window
    wicks(a, WING, (8.2, 8.7, 9.2), sd=sd, length=.12); wicks(a, TAIL, (2.6, 3.1, 3.6), sd=sd, length=.11)
    if TIP == 'winglet': tip_glass(sd)
    else: glass_cover(part('tiplamp'), WING, 9.38, 9.50, .30, sd)
wicks(a, FIN, (6.62, 6.24), axis=2, length=.12); p, m = B.on(17.90, 2.345, -1); drop(a, p, m, .25, .092, .060, mouth='dark', front=.12, rows=(0, .12, .35, .68, 1.)) # scoop on the right of the tail: half a drop with a dark mouth in front
M.info.update(windows=WIN, len=LEN, span=SPAN)
if __name__ == '__main__':
    MID = max(float(p.points()[:, 0].max()) for p in M.part.values() if len(p.T)) / 2; near = lambda c, h: [round(c - h / 2 - .006, 3), round(c + h / 2 + .006, 3)] # the cabin windows keep six corners each in the farthest shape (fardoors.mjs); its metres are across, up and behind the middle
    M.layout(); M.write(ROOT); M.config(ROOT, {'L1': ('stairs', 7, dict(deep=1.2)), 'C1': ('cargo', 5, dict(deep=.9))}, (LEN, SPAN), halfwidth=1.35, farthin=[dict(box=[.8, 1.4, *near(WZ, GH + .004), *near(x - MID, GW + .004)], n=4, hold=1) for x in WIN], farglass=dict(within=6, pic='^%s\\.png$' % T, box=[(M.sheet['glass']['x'] - 1) / 2048, 1 - (M.sheet['glass']['y'] + (M.sheet['glass']['b1'] - M.sheet['glass']['b0']) * M.sheet['glass']['kb'] + 1) / 1024, (M.sheet['glass']['x'] + (M.sheet['glass']['a1'] - M.sheet['glass']['a0']) * M.sheet['glass']['ka'] + 1) / 2048, 1 - (M.sheet['glass']['y'] - 1) / 1024]))
