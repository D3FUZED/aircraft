# shape.py: the Phenom 300 / 300E from numbers: body with glass and doors, wing, tail, engines, gear, small things. Run as a program it writes xml/e55p.ac and what belongs to it.
# x metres behind the nose tip, y metres to the left, z metres above the ground. The numbers come from the makers' papers and were measured in photos that were only looked at; the lines say so where it matters.
import sys, os; HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(HERE + '/../..'); T = os.path.basename(HERE); sys.path[:0] = [HERE, ROOT + '/kit']
import math, numpy as np
from core import *; from loft import *; from skin import *; from surface import *; from engine import *; from gear import *; from small import *; from model import *
from hull import *; from wingform import *
ROOF = os.environ.get('ROOF', 'pad') # what stands on the roof differs between aircraft. pad: a flat pad, a round one and the long hump of the satellite aerial (most: CS-PHC, CS-PHL, CS-PHN, OE-GBH); plain: the pads without the hump (D-CTOR, OK-AMR); fin: a shark's fin and a small round pad instead (CS-PHB); posts: two small posts side by side and the hump (OK-ELA, F-GXAE, OK-STS, N464QS and most 300E)
STAGE = int(os.environ.get('STAGE', 9)) # 1: only the body, 2: with wings and tail, 3: with engines ... for looking at one thing quickly
M = Model(T, dict(visor=(.44, .49, .56), leg=(.86, .86, .84), pale=(.86, .865, .865), sealgrey=(.55, .56, .57), net=(.09, .17, .36), probe=(.43, .39, .33), pit=(.085, .085, .075), olive=(.20, .21, .165), hubgrey=(.60, .61, .63), slot=(.13, .13, .135), soot=(.022, .022, .024), doorin=(.56, .56, .49), rim=(.17, .17, .175), black=(.07, .07, .075), bowl=(.80, .81, .83), tyre=(.135, .135, .135), wood=(.40, .205, .125), woodtop=(.60, .42, .29), carpet=(.50, .465, .41), dim=(.30, .205, .15), lampe=(1., .97, .88), burnt=(.20, .175, .145), inlet=(.34, .33, .31), beige=(.66, .60, .50), riser=(.27, .275, .29), wick=(.36, .36, .35), grille=(.40, .40, .39), cream=(.80, .76, .65), clear=(.78, .81, .83), gap=(.16, .165, .17), rubber=(.155, .16, .165), edge=(.62, .63, .63))); part = M.part; LEN, SPAN, HIGH = 15.64, 15.91, 5.10

# ==== the skin
# S.even: the tail cone has the same number of corners at every station, or its outline is wavy
B = Hull(WINGLINE); S = Skin(B, n=int(os.environ.get('SN', 6)), tol=float(os.environ.get('TOL', .03)), step=1.3, refine=tuple(float(v) for v in os.environ.get("RF", ".007,11").split(",")), most=int(os.environ.get("MOST", 1345))); S.sharp = lambda p: np.where((p[:, 0] < 1.1) | (p[:, 0] < 3.5) & (p[:, 2] > 2.33), 2.6, np.where(p[:, 0] > 14.0, 2.2, np.where((p[:, 0] > 10.2) & (p[:, 2] > 2.25), .35, 1.))); S.care = lambda p: np.where((p[:, 0] > 8.9) & (p[:, 0] < 11.6) & (p[:, 2] > 1.0) & (p[:, 2] < 2.2) & (abs(p[:, 1]) > .35), 2.2, 1.); S.even = [(10.4, 14.0, 10)]; zy = B.zy; Q0 = WING.at(0, SEAL)
def nose_at(y, z, lo=1.6, hi=3.5): # x of the skin where it has this width and height in front of the cabin
    for _ in range(40): m = (lo + hi) / 2; lo, hi = (m, hi) if B.F(A([m]), A([y]), A([z]))[0] > 0 else (lo, m)
    return lo
def from_front(P, n=5): # an outline of straight lines as seen from the front, (y, height) -> (x, direction)
    o = []
    for (a, b), (c, d) in zip(P, P[1:]):
        for k in np.arange(n) / n: y, z = a + (c - a) * k, b + (d - b) * k; x = nose_at(y, z); o.append((x, math.atan2(z - float(B.centre(x)), y)))
    y, z = P[-1]; x = nose_at(y, z); return o + [(x, math.atan2(z - float(B.centre(x)), y))]
round_ = lambda L, r, n=4: [tuple(p) for p in S.F.back(corners(S.F.to(L), r, n))]
def rear_(P, n): # a round line through these points
    from scipy.interpolate import CubicSpline
    P = A(P); u = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; return [tuple(map(float, p)) for p in CubicSpline(u, P)(np.linspace(0, u[-1], n))]
# the visor: four panes in one frame of bare metal that is flush with the skin
GAP = .082 # half the post between the two windscreens: with the black rims off, 14 cm of bare metal (three photos from the front; the dossier has 3.5 cm)
WS = from_front([(GAP, 1.985), (.665, 1.995)], 4) + from_front([(.50, 2.345), (GAP, 2.38)], 3)
SIDE = zy([(2.63, 2.022), (2.602, 2.024), (2.588, 2.036), (2.593, 2.058), (2.76, 2.283), (2.778, 2.308), (2.805, 2.326), (2.845, 2.334), *rear_([(3.0, 2.327), (3.09, 2.313), (3.14, 2.296), (3.175, 2.265), (3.193, 2.225), (3.203, 2.17), (3.205, 2.12), (3.196, 2.085), (3.172, 2.057), (3.13, 2.042), (3.06, 2.036)], 12)]) # front corners of 5 cm, a rear end that stands nearly upright with a corner of 9 cm above and a tighter one below (51607319538, 52764209817)
PANES = {'pane1': round_(WS, [.045, 0, 0, 0, .045, .045, 0, 0, .045], 5), 'pane2': SIDE}
for k, L in PANES.items(): S.cut(k, L, look='glass', step=.20) # their black rims are painted
def crown(x0, x1, step=.2, t=HP): n = max(2, int(math.ceil(abs(x1 - x0) / step))); return [(x0 + (x1 - x0) * k / n, t) for k in range(1, n)] # corners along the middle, or a strip beside it stays outside the outline
_u = [(2.98, 2.3605), (2.80, 2.365)]; _y = float(B.on(2.80, 2.365)[0][1]) # the frame is D-shaped: its rear edge stands nearly upright, the corner below it is tight
VISOR = from_front([(.004, 1.945), (.22, 1.941), (.45, 1.935), (.69, 1.944)], 2) + zy([(2.60, 1.957), (2.85, 1.973), *rear_([(3.06, 1.992), (3.155, 2.006), (3.222, 2.045), (3.260, 2.125), (3.266, 2.20), (3.252, 2.284), (3.189, 2.336), (3.09, 2.354)], 13), *_u]) + from_front([(_y - .046, 2.376), (_y - .126, 2.393), (.30, 2.409), (.13, 2.4205), (.004, 2.423)], 1)
VISOR = [(VISOR[0][0], HP)] + VISOR[1:-1] + [(VISOR[-1][0], HP)]; VISOR += crown(VISOR[-1][0], VISOR[0][0]); S.cut('visor', VISOR, place='visor', step=.24)
# cabin windows: x and height of their middles; the glass is upright with very round corners
WINS = {1: [(5.18, 2.15), (5.84, 2.16), (6.50, 2.18), (7.22, 2.19), (8.28, 2.22)], -1: [(4.54, 2.13), (5.18, 2.15), (5.84, 2.16), (6.50, 2.18), (7.22, 2.19), (8.28, 2.22)]}; WH, WW, WR = .168, .152, .108
for x, z in WINS[-1]: S.cut('win%.0f' % (x * 100), zy(rounded(x - WW, x + WW, z - WH, z + WH, WR, 5)), look='glass', sides=(1, -1) if x > 5 else (-1,), step=.3) # their fine light rim is painted
DOOR = rounded(4.085, 4.82, 1.092, 2.606, (.05, .05, .085, .085), 3); RUBBER_ = .055; S.cut('L1in', S.F.back(grow(S.F.to(zy(DOOR)), -RUBBER_)), 'doorL1', sides=(1,), step=.15); S.cut('L1', zy(DOOR), 'doorL1', sides=(1,), step=.15, place='doorseal') # the seal lies on the rim of the door as one flat band. It has its own place in the picture, because its colour belongs to the operator: grey on CS-PHB, black on OK-AMR
HOLD = corners([(10.56, 1.345), (10.70, 1.32), (11.38, 1.41), (11.49, 1.44), (11.49, 2.06), (10.56, 2.06)], [.07, .07, .1, .08, .10, .10], 4); S.cut('C1', zy(HOLD), 'doorC1', sides=(1,), step=.2) # 52204698776
NB = (.40, .186), (.75, .188), (1.10, .188), (1.45, .185), (1.705, .181) # its hinges: so far out that the lower edge of the open door is level, 17 cm under the skin
NOSE = [(NB[0][0] - .028, -HP), *B.yu(NB), *B.yu([(1.757, .163), (1.780, .115)]), (1.755, -HP), *crown(1.755, NB[0][0] - .028, .35, -HP)]; S.cut('nosebay', NOSE, 'geardoorF*', step=.4)
# the root of the wing: the wing's own rib at the seal, with the same corners as the wing
EDGE = curve([(0, .16), (WING.at(0, 7.4), .10), (99, .05)]); COLS = (0, .05, .24, .45, .70, .86, 1)
def columns(q): r, _ = WING.rib(q); w = float(EDGE(q)) / np.linalg.norm(r[3:6] - r[:3]); k = [c for c in COLS if c > .16]; return [0., w * .10, w * .42, w, w + (k[0] - w) * .35, *k]
# the wheel in the belly when the gear is up (from the photo from below), and the door on the outside of the leg. The line round which it turns runs a little inwards to the back, so its lower end goes forward when it shuts
UP_, RUP = (7.90, .545), .355; H0, H1 = A([7.735, 1.565]), A([8.335, 1.425]); hu = unit(H1 - H0); du = A([hu[1], -hu[0]]); LOW_ = .82
def upto_wheel(p, d): # from p in the direction d to the rim of the wheel's hole
    f = A(p) - UP_; b = f @ d; return A(p) + d * (-b - math.sqrt(b * b - f @ f + RUP * RUP))
D0 = H0 + du * LOW_; D1 = A(UP_) + RUP * A([math.cos(math.radians(160)), math.sin(math.radians(160))]); D2 = upto_wheel(H1, du); a1, a2 = [math.atan2(*(p - UP_)[::-1]) for p in (D1, D2)]; ARC = [tuple(A(UP_) + RUP * A([math.cos(a), math.sin(a)])) for a in np.linspace(a1, a2, 10)]
def cross(p, d): # where a line crosses the seal
    k = 0.
    for _ in range(20): k = (float(SEALY(p[0] + d[0] * k)) - p[1]) / d[1]
    return tuple(p + d * k)
E1, E2 = cross(H0, du), cross(H1, du) # where its front and back edge cross the seal's line
def seal_y(c, top): # y of the seal at the share c of the chord
    y = SEAL
    for _ in range(6): y = float(SEALY(WING.P(WING.at(0, y), c, top)[0]))
    return y
rootq = lambda c, top: WING.at(0, seal_y(c, top)); share = lambda x, q=Q0: (x - WING.rib(q)[0][0]) / (WING.rib(q)[0][3] - WING.rib(q)[0][0])
def rootline(): # from the back edge over the top to the front edge and back underneath: the places themselves and as (x, direction)
    C = columns(Q0); lo = sorted({*C, share(E1[0]), share(E2[0])}); P = [WING.P(rootq(c, 1), c, 1) for c in C[::-1]] + [WING.P(rootq(c, -1), c, -1) for c in lo[1:]]; return P, [(float(p[0]), math.atan2(p[2] - float(B.centre(p[0])), p[1])) for p in P]
ROOTP, ROOT_ = rootline(); C_ = columns(Q0); nt = len(C_)
low_ = ROOT_[nt:]; low_ = low_[min(range(len(low_)), key=lambda i: abs(low_[i][0] - E1[0])):min(range(len(low_)), key=lambda i: abs(low_[i][0] - E2[0])) + 1] # the corners on the line between belly and wing inside that door, front to back
S.cut('root', ROOT_, None, step=9)
def under_line(P, n): P = A(P); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; f = PchipInterpolator(d, P); q = f(np.linspace(0, d[-1], n)); return [(float(x), B.under(x, y)) for x, y in q[:-1]] + [(float(q[-1][0]), -HP)]
SEAL1 = S.F.band(under_line([(6.086, .885), (6.07, .78), (6.01, .63), (5.92, .49), (5.80, .30), (5.72, .12), (5.69, 0)], 13), np.interp(np.arange(13), [0, 4], [.043, .066])[:, None]); _a, _b = S.F.to([SEAL1[-1]])[0], S.F.to([SEAL1[0]])[0]; JOIN = [tuple(p) for p in S.F.back(A([_a * (1 - v) + _b * v for v in (.22, .56)]))]; S.cut('seal1', SEAL1 + JOIN, place='sealbelly', step=9) # it begins a hand's breadth inside the lower corner of the root, on the crease. There the end of the root's seal meets it, two fingers wide (52764209817, 51771356990, 16975666839)
SW, SW2 = .028, .066; _n = nt + min(range(len(ROOT_) - nt), key=lambda i: abs(ROOT_[nt + i][0] - 6.06)) + 1; NOSEROOT = ROOT_[:_n]; _w = [SW] * (nt - 4) + [.029, .032, .036, .040] + [.043] * (len(ROOT_) - nt); g = S.F.back(grow(S.F.to(ROOT_), A(_w)[:, None]))[:_n]; g[0], g[1] = [(x, float(B.over(x, y))) for x, y in ((8.898, .995), (8.480, .986))]; SEAL_MID = [tuple(A(u) * (1 - k) + A(v) * k) for k, o_ in ((.35, 1), (.65, -1)) for u, v in list(zip(NOSEROOT, g))[::o_]]; S.cut('sealroot', [tuple(p) for p in NOSEROOT] + JOIN[::-1] + [tuple(p) for p in g[::-1]], look='rubber', step=9) # the black seal: 3 cm wide along the whole top of the root, a hand's breadth less two fingers at its rear end (51317168671), wider round the front edge and under it; from there across the belly, where some operators paint it over: that part has its own place in the picture
def shelf_rows(X): # behind the wing's root the shelf narrows until it is gone: one row on its edge, one where its upper side meets the body
    E, F_ = [], []
    for x in X:
        t = np.linspace(-.5, .16, 1201); p = B.P(np.full(1201, x), t); d = np.diff(p, axis=0); s = np.r_[0, np.cumsum(np.linalg.norm(d, axis=1))]; a = np.unwrap(np.arctan2(d[:, 2], d[:, 1])); w = np.interp(s + .015, s[1:], a) - np.interp(s - .015, s[1:], a); E.append((x, float(t[np.argmax(w)]))); F_.append((x, float(t[np.argmin(w)])))
    return E, F_
XSH = (8.945, 9.01, 9.09, 9.18, 9.27, 9.36); SH_E, SH_F = shelf_rows(XSH) # the shelf is as thin as a hand and lies along the rays, so that a trace more or less of the direction moves a corner by centimetres. That's why the corners on its edge and in the hollow above it get their places by hand: one calm line each (51317168671)
_ey, _ez = PchipInterpolator(*zip((8.897, 1.06), (8.945, .984), (9.01, .927), (9.09, .876), (9.18, .831), (9.27, .794), (9.36, .761))), PchipInterpolator(*zip((8.897, .928), (9.01, .914), (9.18, .893), (9.36, .873))); _vy, _vz = [PchipInterpolator((8.945, 9.01, 9.09, 9.18, 9.27), v) for v in ((.8675, .857, .8455, .833, .818), (.961, .956, .950, .944, .938))]
SNAP2 = {}
def placed(x, y, z): q = (float(x), math.atan2(float(z) - float(B.centre(x)), float(y))); SNAP2[round(q[0], 6), round(q[1], 6)] = A([x, float(y), float(z)]); return q
SH_E = [placed(x, _ey(x), _ez(x)) for x in XSH]; SH_F = [placed(x, _vy(x), _vz(x)) for x in XSH[:5]]
SEAL2 = S.F.band(under_line([(8.985, .88), (8.982, .82), (8.972, .70), (8.96, .50), (8.945, .30), (8.935, 0)], 10), SW2); SEAL2[0], SEAL2[-1] = SH_E[1], SH_E[0]; S.cut('seal2', SEAL2, place='sealbelly', step=9) # the second one begins on the edge of the shelf behind the wing (51317168671)
hole = [(UP_[0] + RUP * math.cos(a), UP_[1] + RUP * math.sin(a)) for a in np.linspace(a2, a1 - 2 * math.pi if a1 > a2 else a1, 16)[1:-1]]
S.cut('wheelbay', B.yu(ARC + hole), None, step=9); S.cut('legbay', [low_[0], *B.yu([D0, *ARC]), low_[-1], *low_[-2:0:-1]], None, step=.4)
# the landing lamps: four equal windows in one row across the front of the belly, each a shallow silver bowl with two round lamps (51771356990, 54121325066)
LAMPS = [(4.600, .14), (4.640, .38)]; LW, LL = .086, .050 # x and y of their middles; half as wide and half as long
for i, (x, y) in enumerate(LAMPS): S.cut(f'lamp{i}', B.yu(rounded(x - LL, x + LL, y - LW, y + LW, .040, 3)), None, step=9)
# rows of corners along the line where the fairing leaves the body, down over it to the wing, along the sharp edge of the shelf behind the wing, round the keel's ridge and round the hollow beside the engine, so that the light runs smoothly there
XS = [4.35, 4.5, 4.7, 4.9, 5.1, 5.3, 5.5, 5.7, 5.86, 5.98, 6.4, 6.85, 7.3, 7.75, 8.2, 8.55, 8.83, 9.15, 9.4, 9.7, 10.0, 10.3, 10.6, 10.9, 11.15]; rows_ = [[] for _ in range(6)]
for x in sorted({*XS, 4.42, 4.6, 4.8, 5.0, 5.2}): # the front of that line has more of them: it is sharp there and catches the light
    t = np.linspace(-1.5, 1.25, 1101); p = B.P(np.full(1101, x), t); a = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]; ac = float(np.interp(B.fold(x), t, a)); q = np.nonzero(p[:, 1] >= float(SEALY(x)) - 1e-4)[0]; wing_ = len(q) > 0; q = q if wing_ else np.nonzero(t < B.fold(x))[0]
    aw = a[q[-1]] if wing_ else a[q[np.argmax(p[q, 1])]]; h = ac - aw
    for k, v in enumerate((ac + (.030 if x < 5.3 else .07), ac, ac - .05, aw + h * .55, aw + h * .25, aw)):
        if (k < 3 or x in XS) and (k < 2 or h > (0, 0, .09, .16, .22, .08)[k]) and not (k == 5 and (x > 5.15 or wing_)): rows_[k].append((x, float(np.interp(v, a, t))))
def round_way(x): t = np.linspace(-HP, .4, 901); p = B.P(np.full(901, float(x)), t); return t, np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))] # metres round the body from the keel
def tip_rows(): # the front of that line, where it runs round the soft point under the belly: one row on it, one close in front of it and one behind it, in metres along the body and round it
    xs = np.r_[4.186, 4.20, 4.225, 4.26, 4.31, 4.37, 4.44, 4.52]; C = [(xs[0] - .010, 0.)]
    for x in xs: C.append((x, float(np.interp(B.fold(x), *round_way(x)))))
    C.insert(1, (xs[0] - .004, C[1][1] * .5)); C = A(C); T = np.gradient(C, axis=0); T[0] = (0, 1); T /= np.linalg.norm(T, axis=1)[:, None]; O = []
    for d in (.022, 0, -.030):
        q = C + np.c_[-T[:, 1], T[:, 0]] * d; O.append([(float(q[0][0]), -HP)] + [(float(x), float(np.interp(a, *round_way(x)[::-1]))) for x, a in q[1:] if a > .03])
    return O
for r_, tip in zip(rows_, tip_rows()): r_[:] = tip + [q for q in r_ if q[0] > max(4.56, tip[-1][0] + .02)]
for r in rows_: # a row stops where it meets the wing
    r = [q for q in r if not (q[0] > 8.9 and q[1] > .75)]; cut_ = [i for i in range(1, len(r)) if r[i][0] - r[i - 1][0] > .8 or r[i][0] > 8.9 and abs(r[i][1] - r[i - 1][1]) > .25] # or where the widest place jumps from the shelf up to the body: a line across there makes a fold
    for a, b in zip([0, *cut_], [*cut_, len(r)]):
        if b - a > 1: S.line(r[a:b], step=9)
def shelf_edge(x): # where the hard turn below the wing's height begins and where it ends, as directions
    t = np.linspace(-1.4, .4, 2401); p = B.P(np.full(2401, x), t); n = B.N(np.full(2401, x), t); g = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]; q = np.arange(0, g[-1], .01); w = np.degrees(np.diff(np.interp(q, g, np.unwrap(np.arctan2(n[:, 2], n[:, 1]))))); y, z = np.interp(q, g, p[:, 1]), np.interp(q, g, p[:, 2]); best, i = (0, 0, 0), 0
    while i < len(w): # runs that turn by more than 2.2 degrees in every centimetre
        j = i
        while j < len(w) and max(w[j:j + 4]) > 2.2 and y[j] > .38 and z[j] < 1.42: j += 1
        best = max(best, (float(w[i:j].sum()), i, j)); i = j + 1
    return [float(np.interp(q[k], g, t)) for k in best[1:]]
S.line([ROOT_[0], *SH_E], step=9); S.line(SH_F, step=9); print('shelf', [(x, *np.round(B.P(x, t)[1:], 3).tolist()) for x, t in SH_E + SH_F])
XE = (9.5, 9.7, 9.95, 10.2, 10.5, 10.8, 11.0, 11.15); EDGE_ = [shelf_edge(x) for x in XE]
for k in (0, 1): S.line([SH_E[-1], *((x, e[k]) for x, e in zip(XE, EDGE_))], step=9)
def collar(y, w): # on the round front of the finger that carries the wing's front edge on: at this y, seen from inside it, so far up (or down) from straight ahead
    xf, zf, _, _, _ = WINGLINE(y); f, r_, _g = COLLAR; k = np.clip((float(SEALY(5.9)) - y) / r_, 0, 1); x0, z0 = float(xf) - f * r_ * (1 - math.sqrt((1 - k) ** 2 + .0004)) + .13, float(zf); lo, hi = 0, .9
    for _ in range(30): m = (lo + hi) / 2; lo, hi = (m, hi) if B.F(A([x0 - m * math.cos(w)]), A([y]), A([z0 + m * math.sin(w)]))[0] <= 0 else (lo, m)
    x, z = x0 - lo * math.cos(w), z0 + lo * math.sin(w); return x, math.atan2(z - float(B.centre(x)), y)
TIPW = (-.75, -.4, 0, .4, .8, 1.15, 1.4); TIPY = []
for w in TIPW: # where that finger ends on the side of the fairing, all round its front
    lo, hi = .70, 1.06
    for _ in range(14):
        m = (lo + hi) / 2; x, t = collar(m, w); p = B.P(np.array([x]), np.array([t]))[0]; u, v = B.pieces(*[A([k]) for k in p]); lo, hi = (lo, m) if v[0] <= u[0] else (m, hi)
    TIPY.append(hi)
print('the finger ends at y', ' '.join('%.3f' % y for y in TIPY))
for d in (-.018, .022, .075): S.line([collar(y + d, w) for w, y in zip(TIPW, TIPY)], step=9)
for w, y in zip(TIPW[2:], TIPY[2:]): S.line([collar(k, w) for k in np.linspace(y + .075, 1.045, 3 if w < 1 else 2)], step=9)
def crease(x): # the edge below the wing, from the tip of that finger past the wheel to the flap: the place where fairing and stub meet, 25 mm before it and 25 mm behind it
    t = np.linspace(-1.45, .5, 2601); p = B.P(np.full(2601, x), t); a = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]; u, v = B.pieces(p[:, 0], p[:, 1], p[:, 2]); ok = (p[:, 1] > .55) & (p[:, 2] < 1.06); i = np.nonzero(ok[1:] & (u[:-1] <= v[:-1]) & (u[1:] > v[1:]))[0]
    if not len(i): return None
    i = i[0]; return [float(np.interp(a[i] + d, a, t)) for d in (-.025, 0, .025)], p[i]
XC = (5.66, 5.74, 5.84, 5.95, 6.15, 6.6, 7.3, 8.0, 8.6, 8.82); CREASED = [(x, c) for x in XC for c in [crease(x)] if c]; print('crease', ' '.join('%.2f:%.3f,%.3f' % (x, c[1][1], c[1][2]) for x, c in CREASED))
for k in (0, 1, 2): S.line([(x, c[0][k]) for x, c in CREASED], step=9)
for f in (1.0, .55): # the ridge
    a, b1, b2, e, _ = RIDGE; L = [(a - (b1 if math.cos(w) > 0 else b2) * f * math.cos(w), e * f * math.sin(w)) for w in np.linspace(0, math.pi, 10 if f > .9 else 6)]; q = B.yu([(x, max(y, .012)) for x, y in L]); S.line([(L[0][0], -HP), *q[1:-1], (L[-1][0], -HP)], step=9)
def hollow(x): # beside the engine: from the lower shoulder of the cut in the side to where it runs out above, as directions
    t = np.linspace(-.35, 1.40, 1401); p = B.P(np.full(1401, x), t); a = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]; zw = B.widest(p[:, 0]); d = egg(p[:, 1], p[:, 2], B.half(p[:, 0]), zw, B.top(p[:, 0]) - zw, zw - B.bottom(p[:, 0]), B.up(p[:, 0]), B.low(p[:, 0])); i = np.nonzero(d < -.0085)[0]
    if len(i) < 5: return None
    lo, hi = a[i[0]], a[i[-1]]; return [float(np.interp(lo + (hi - lo) * k + e, a, t)) for k, e in ((0, -.02), (0, .045), (.33, 0), (.66, 0), (1, 0))]
XH = (8.72, 8.84, 8.96, 9.08, 9.2, 9.32, 9.46, 9.65, 9.95, 10.35, 10.8, 11.2, 11.55, 11.8, 11.95); HOLLOWED = [(x, h) for x in XH for h in [hollow(x)] if h]; print('hollow', ' '.join('%.2f' % x for x, _ in HOLLOWED))
for k in range(5): S.line([(x, h[k]) for x, h in HOLLOWED], step=9)
S.snap = {(round(x, 6), round(t, 6)): p for (x, t), p in zip(ROOT_, ROOTP)} | SNAP2
S.must += [2.42, 2.55, 2.7, 2.82, 2.93, 3.05, 3.2, 3.42, .045, .12, .24, .55, .8, 1.1, 1.45]
S.line([(14.21, float(t)) for t in S.F.turn(np.full(13, 14.21), np.linspace(0, 1, 13))], step=9) # the tail cone ends in a narrow upright face with a clear edge round it (51607319538)
# the finished net is kept as long as nothing above this line, the body's form or the kit's skin.py changes
import hashlib, pickle; _src = open(HERE + '/shape.py').read(); _k = hashlib.md5(("".join(os.environ.get(k, "") for k in ("RF", "SN", "TOL")) + os.environ.get("MOST", "") + _src[:_src.index('# the finished net is ' + 'kept')] + open(HERE + '/hull.py').read() + open(HERE + '/wingform.py').read().split('# ---- the tailplane')[0] + open(ROOT + '/kit/skin.py').read()).encode()).hexdigest(); _f = f'{ROOT}/tmp/skin_{_k}.pkl'
if os.path.exists(_f): _p, out = pickle.load(open(_f, 'rb')); part.update(_p); S.outlines = out
else: out = S.build(part); os.makedirs(ROOT + '/tmp', exist_ok=True); pickle.dump((dict(part), out), open(_f, 'wb'))

# a pane bends evenly from edge to edge: its directions follow one straight rule over the whole pane, or the sky breaks into steps in it
def panes():
    G = [i for i, t in enumerate(part('fuselageskin').T) if t[2] == 'glass']; T_ = part('fuselageskin').T; key = lambda p: tuple(np.round(p, 5)); up_ = {}
    def root(k):
        while up_.setdefault(k, k) != k: k = up_[k]
        return k
    for i in G: a, b, c = [root(key(p)) for p in T_[i][0]]; up_[a] = up_[b] = c; up_[root(a)] = root(c)
    sets = {}; [sets.setdefault(root(key(T_[i][0][0])), []).append(i) for i in G]
    for I in sets.values():
        P_, N_ = [np.concatenate([T_[i][k] for i in I]) for k in (0, 1)]; m = P_.mean(0); D_ = np.c_[np.ones(len(P_)), P_ - m]; K, *_ = np.linalg.lstsq(D_, N_, rcond=1e-3)
        for i in I: t = list(T_[i]); t[1] = unit(np.c_[np.ones(3), t[0] - m] @ K); T_[i] = type(T_[i])(t)
    return len(sets)
print('panes', panes())
# Two triangles side by side can be cut along either way. On the round roof and the flanks the way that lies closer to the real skin is taken, or a flat fold shows against the sky when one looks along it. It costs no triangle.
def recut(x0=3.6, x1=10.2, low=.35):
    T_ = part('fuselageskin').T; r5 = lambda v: tuple(np.round(np.asarray(v, float), 5)); known = {}; done = 0
    def worst(p, q): # how far the straight line between two corners lies inside the real skin
        k = frozenset((r5(p), r5(q)))
        if k not in known: m = p + (q - p) * np.array([[.25], [.5], [.75]]); known[k] = float(np.linalg.norm(B.P(m[:, 0], np.arctan2(m[:, 2] - B.centre(m[:, 0]), abs(m[:, 1]))) * np.c_[np.ones(3), np.where(m[:, 1] < 0, -1, 1), np.ones(3)] - m, axis=1).max())
        return known[k]
    ok = lambda t: t[2] == 'white' and t[3] and t[3].startswith('body') and all(x0 < p[0] < x1 and math.atan2(p[2] - float(B.centre(p[0])), abs(p[1])) > low for p in t[0])
    for _ in range(12):
        E_ = {}; n = 0
        for i, t in enumerate(T_):
            if ok(t):
                k = [(r5(t[0][j]), r5(t[1][j]), r5(t[4][j])) for j in range(3)]
                for j in range(3): E_.setdefault((t[3], frozenset((k[j], k[(j + 1) % 3]))), []).append((i, j))
        used = set()
        for K_, v in E_.items():
            if len(v) != 2 or v[0][0] == v[1][0] or v[0][0] in used or v[1][0] in used: continue
            (i, j), (m, l) = v; t, u = T_[i], T_[m]; g = lambda w, j: [np.asarray(w[c][j % 3], float) for c in (0, 1, 4)]; a, b, c, d = g(t, j), g(t, j + 1), g(t, j + 2), g(u, l + 2); area = lambda p, q, r: float((q[2] - p[2])[0] * (r[2] - p[2])[1] - (q[2] - p[2])[1] * (r[2] - p[2])[0]); s_ = np.sign(area(a, b, c)); n1, n2 = s_ * area(c, a, d), s_ * area(c, d, b)
            if min(n1, n2) < .004 * np.linalg.norm(c[2] - d[2]) + 1e-6 or min(n1, n2) < .25 * min(s_ * area(a, b, c), abs(area(a, b, d))): continue
            if worst(c[0], d[0]) < worst(a[0], b[0]) - .0012: T_[i] = type(t)((*[np.array([c[k], a[k], d[k]]) for k in (0, 1)], t[2], t[3], np.array([c[2], a[2], d[2]]), *t[5:])); T_[m] = type(u)((*[np.array([c[k], d[k], b[k]]) for k in (0, 1)], u[2], u[3], np.array([c[2], d[2], b[2]]), *u[5:])); used |= {i, m}; n += 1
        done += n
        if not n: break
    return done
print('cut the other way', recut())
def endface(P, N): # the directions of the light on the upright face at the end of the tail cone: the face looks back, up to its edge
    a = np.radians(58 + 22 * np.clip((P[:, 0] - 14.21) / .08, 0, 1))[:, None]; r = N * [0, 1, 1]; return r / np.maximum(1e-9, np.linalg.norm(r, axis=1, keepdims=True)) * np.cos(a) + X * np.sin(a)
part('fuselageskin').T[:] = [(t[0], endface(t[0], t[1]), *t[2:]) if t[0][:, 0].min() > 14.2099 else t for t in part('fuselageskin').T]; print('faces at the end of the tail cone', sum(t[0][:, 0].min() > 14.2099 for t in part('fuselageskin').T))
# how the light falls on the skin. Each corner takes the direction of the smooth form averaged over about as many centimetres as its triangles are long: taken from the very point, a shoulder of 4 cm that lies between two corners showed as a dent or a lump under the floodlights. On a real edge (the shelf behind the wing) each side has its own
def relight(x0=3.7, x1=13.2, most=.06, sharp=38.):
    T_ = part('fuselageskin').T; I = [i for i, t in enumerate(T_) if t[2] in ('white', 'pale') and x0 < t[0][:, 0].mean() < x1]; P_ = A([T_[i][0] for i in I]); f = np.cross(P_[:, 2] - P_[:, 0], P_[:, 1] - P_[:, 0]); O = A([T_[i][1] for i in I]); f = f * np.sign((f * O.sum(1)).sum(1))[:, None]; area = np.linalg.norm(f, axis=1); f = unit(f)
    key = {}; id_ = np.array([[key.setdefault(tuple(np.round(p, 4)), len(key)) for p in t] for t in P_]); at = {}; [at.setdefault(int(k), []).append((n, j)) for n, r in enumerate(id_) for j, k in enumerate(r)]
    N1 = O.copy(); many = 0; pts, ids, es, fm = [], [], [], []
    for k, L in at.items():
        p = P_[L[0][0]][L[0][1]]; n = [n for n, _ in L]; F_ = f[n]; w = np.array([area[a] / max(1e-9, np.linalg.norm(P_[a][(j + 1) % 3] - p) * np.linalg.norm(P_[a][(j + 2) % 3] - p)) for a, j in L]) # the angle in this corner, or thin triangles would count for nothing
        long_ = np.median([np.linalg.norm(P_[a][(j + e) % 3] - p) for a, j in L for e in (1, 2)]); big = area[n] > 2e-5
        if p[0] < 7.2: pts.append(p); ids.append(L); es.append(.045); fm.append(None); continue # in front of the wing the shoulder of the belly is round, only tighter than the net. Taken for an edge, the sun drew a zigzag there
        if (F_[big] @ F_[big].T).min(initial=1) > math.cos(math.radians(sharp)): pts.append(p); ids.append(L); es.append(min(most, max(.004, .45 * long_))); fm.append(unit((F_ * w[:, None]).sum(0))); continue
        many += 1
        for (a, j), g in zip(L, F_): c = (F_ @ g > math.cos(math.radians(sharp))); N1[a, j] = unit((F_[c] * w[c][:, None]).sum(0))
    p = A(pts); s_ = np.where(p[:, 1] < 0, -1., 1.); q = p * np.c_[np.ones(len(p)), s_, np.ones(len(p))]; e = A(es); g = lambda a, b, c: B.F(q[:, 0] + a, q[:, 1] + b, q[:, 2] + c); D = np.zeros((len(p), 3))
    for k_, m_ in ((1., .5), (.5, .5)): h = e * k_; D += m_ * unit(np.stack([g(h, 0, 0) - g(-h, 0, 0), g(0, h, 0) - g(0, -h, 0), g(0, 0, h) - g(0, 0, -h)], -1))
    D = unit(D) * np.c_[np.ones(len(p)), s_, np.ones(len(p))]; M_ = A([d if m is None else m for m, d in zip(fm, D)]); k = np.clip((np.degrees(np.arccos(np.clip((D * M_).sum(1), -1, 1))) - 5) / 9, 0, 1)[:, None]; D = unit(D * (1 - k) + M_ * k) # where the net is too coarse for the form it counts how the net itself lies
    for L, d in zip(ids, D):
        for a, j in L: N1[a, j] = d
    on = np.clip((P_[..., 0] - x0) / .4, 0, 1) * np.clip((x1 - P_[..., 0]) / .4, 0, 1); N1 = unit(O * (1 - on[..., None]) + N1 * on[..., None])
    odd = 0
    for P, n in zip(P_, N1): # behind the wing the shelf ends in a crease. A triangle there that leaned half to the shelf and half to the wall caught the sun like a splinter of glass: the one corner that disagrees goes along with the two others
        if not (8.1 < P[:, 0].mean() < 9.4 and P[:, 2].mean() > .9 and abs(P[:, 1]).mean() > .8): continue
        up = n[:, 2] > .45
        if up.any() and not up.all(): j = int(np.argmax(up)) if up.sum() == 1 else int(np.argmin(up)); n[j] = unit(n[[k for k in range(3) if k != j]].sum(0)); odd += 1
    for i, n in zip(I, N1): t = list(T_[i]); t[1] = n; T_[i] = type(T_[i])(t)
    return len(at), many, odd
print('directions from the smooth form (corners, on a real edge):', relight())
# the hole for the leg and the wheel as the finished skin really has it: every line of the net that crosses its edge put a corner there, and the door and the walls behind it need the same ones
BAYS = {}
def bay_edge(sd):
    f = part('fuselageskin'); mean = lambda t: A(t[0]).mean(0) * [1, sd, 1]; f.T[:] = [t for t in f.T if not (lambda c: 7.60 < c[0] < 8.25 and .97 < c[1] and c[2] < .95)(mean(t))] # a sliver between the seal and the corners of the hole
    key = lambda p: tuple(np.round(p, 4)); E_, at = {}, {}
    for t in f.T:
        P = A(t[0])
        if not (7.3 < P[:, 0].mean() < 8.6 and P[:, 1].mean() * sd > .05 and P[:, 2].mean() < 1.0): continue
        for i in range(3): a, b = key(P[i]), key(P[(i + 1) % 3]); at[a], at[b] = P[i], P[(i + 1) % 3]; E_[(a, b)] = 1
    nxt = {}; [nxt.setdefault(a, []).append(b) for a, b in E_ if (b, a) not in E_]; near = lambda q, L: min(L, key=lambda k: math.hypot(k[0] - q[0], k[1] * sd - q[1])); d0, d1, d2 = [near(q, nxt) for q in (D0, D1, D2)]; e1, e2 = near(E1, nxt), near(E2, nxt)
    def walk(a, b, stop=40):
        L = [a]
        while L[-1] != b and len(L) < stop: L.append(min((k for k in nxt.get(L[-1], [b])), key=lambda k: math.hypot(k[0] - 7.9, k[1] * sd - .75)))
        return L
    fwd = len(walk(e2, d2)) < len(walk(d2, e2)); seq = (lambda a, b: walk(b, a)[::-1]) if fwd else walk; out_ = [[at[k] for k in seq(a, b)] for a, b in ((e1, d0), (d0, d1), (d1, d2), (d2, e2))]; lb = [A(p) for p in out['legbay'][sd]]; i, j = [min(range(len(lb)), key=lambda k: math.hypot(lb[k][0] - q[0], lb[k][1] * sd - q[1])) for q in (D1, D2)]
    BAYS[sd] = dict(front=out_[0] + out_[1][1:], ring=out_[2], rear=out_[3], arc=lb[i + 1:j]); print('bay', sd, [len(k) for k in out_])
for sd in (1, -1): bay_edge(sd)
# ==== the wing. Its first rib lies on the seal, with the same corners as the hole in the skin, and takes the light from the body's own form there
def skin_dir(P, e=1.5e-3): P = A(P); q = P * [1, np.sign(P[0][1]) if P[0][1] else 1, 1]; f = lambda d: B.F(q[:, 0] + d[0], q[:, 1] + d[1], q[:, 2] + d[2]); n = np.stack([f((e, 0, 0)) - f((-e, 0, 0)), f((0, e, 0)) - f((0, -e, 0)), f((0, 0, e)) - f((0, 0, -e))], 1); return unit(n) * [1, q[0][1] / P[0][1] if P[0][1] else 1, 1]
def wing_dir(P): # at its rear end the body has only the thin edge of the shelf there, and the flap beside it got a dark smudge from it: there the wing keeps its own directions
    N = skin_dir(P); P = A(P); sd = np.sign(P[0][1])
    for i in (0, 1, len(P) - 2, len(P) - 1): N[i] = WING.on(min(P[i][0], WING.P(WING.at(1, P[i][1] * sd), 1, 1)[0] - .02), max(P[i][1] * sd, SEAL), 1 if i < 2 else -1)[1] * [1, sd, 1]
    return N
Y1 = 1.62; Q1 = WING.at(0, Y1) # between the seal and this rib the underside has a net of its own, because the door of the leg lies in it
def underside(sd):
    C0, C1 = columns(Q0), columns(Q1); r0 = [WING.P(rootq(c, -1), c, -1) for c in sorted({*C0[3:], share(E1[0]), share(E2[0])})]; rim0 = {(round(float(p[0]), 6), round(float(p[1]), 6)) for p in r0}; r1 = [WING.P(Q1, c, -1) for c in C1[3:]]; at = {}
    key = lambda p: (round(float(p[0]), 6), round(float(p[1]), 6))
    for p in (*r0, *r1): at[key(p)] = p
    ring = [key(p) for p in r0] + [key(p) for p in r1[::-1]]; e1, e2 = [min((key(p) for p in r0), key=lambda k: abs(k[0] - e[0])) for e in (E1, E2)]; h0, h1 = key((*H0, 0)), key((*H1, 0)); mid = [k for k in (key(p) for p in r0) if e1[0] < k[0] < e2[0]]
    door = [e1, h0, h1, e2]; pts = [key((x, y, 0)) for y in (1.18, 1.33, 1.48) for x in np.linspace(float(WING.P(WING.at(0, y), .13, -1)[0]), float(WING.P(WING.at(0, y), .95, -1)[0]), 9) if not (7.60 < x < 8.42 and y < 1.5)] + [key((x, y, 0)) for x, y in ((7.9, 1.25), (8.12, 1.2), (8.0, 1.12))]
    V, T_, src = cdt(pts, [ring + ring[:1], door]); D = door + [k for k in mid[::-1]]; P, N, U = [], [], []
    for v in V:
        k = (round(v[0], 6), round(v[1], 6)); p, n = WING.on(v[0], max(v[1], SEAL - .02), -1); p = at.get(k, p)
        if k in rim0 and p[0] < 8.5: n = skin_dir([p])[0]
        q, c = WING.place(p[0], p[1]); P.append(side(p, sd)); N.append(side(n, sd)); U.append((-q * sd, -p[0]))
    n = 'LR'[sd < 0]
    for t in T_:
        c = np.mean([V[i] for i in t], 0)
        if inside(c, ring) and not inside(c, D): i = list(t); part('wings', 40).tri([P[j] for j in i], [N[j] for j in i], 'white', f'wing{n}b', [U[j] for j in i])
    return [side(at.get(k, WING.on(k[0], k[1], -1)[0]), sd) for k in (e1, h0, h1, e2)]
def drape(o, rows, ax, sd, mat, lift=.0035, up=1, on=None): # flat dark bands laid on a finished sheet. rows: two or more lines of places (x and height for the fin, x and y for a wing). ax: 1 seen from the side, 2 from above (up 1) or below (up -1)
    T_ = A([t[0] for t in (on or o).T]); k = (0, 2) if ax == 1 else (0, 1); T2 = T_[:, :, k]; a, b, c = T2[:, 0], T2[:, 1], T2[:, 2]; det = (b[:, 0] - a[:, 0]) * (c[:, 1] - a[:, 1]) - (b[:, 1] - a[:, 1]) * (c[:, 0] - a[:, 0]); ok = np.abs(det) > 1e-9; T_, a, b, c, det = T_[ok], a[ok], b[ok], c[ok], det[ok]
    def lay(p):
        p = A(p) * ([1, 1] if ax == 1 else [1, sd]); u = ((p[0] - a[:, 0]) * (c[:, 1] - a[:, 1]) - (p[1] - a[:, 1]) * (c[:, 0] - a[:, 0])) / det; v = ((b[:, 0] - a[:, 0]) * (p[1] - a[:, 1]) - (b[:, 1] - a[:, 1]) * (p[0] - a[:, 0])) / det; m = (u > -1e-3) & (v > -1e-3) & (u + v < 1.001); h = T_[m, 0, ax] * (1 - u[m] - v[m]) + T_[m, 1, ax] * u[m] + T_[m, 2, ax] * v[m]; s_ = sd if ax == 1 else up
        if not len(h): raise SystemExit(f'nothing under the band at {p}')
        h = float((h * s_).max()) * s_ + lift * s_; return (p[0], h, p[1]) if ax == 1 else (p[0], p[1], h)
    out_ = side(Y, sd) if ax == 1 else Z * up; bands_.append((o, [[lay(p) for p in r] for r in rows], mat, out_))
TIPQ = WING.at(0, 7.742) - .02 # from here on the wing stands up as a winglet
bands_ = [] # they are drawn after everything they lie on, so that no band lies on another one
WDOOR = {}
if STAGE >= 2:
    for sd in (1, -1):
        n = 'LR'[sd < 0]; WING.build(part, 'wings', (f'wing{n}t', f'wing{n}b'), sd, cols=COLS, edge=EDGE, edge_to=(0, WING.at(0, 7.47)), q0=Q0, start_at=rootq, step=9, tip='flat', first=wing_dir, skip=lambda i, c, top: i == 0 and top < 0 and c >= 3); WDOOR[sd] = underside(sd)
        for i, t in enumerate(M.part['wings'].T): # the winglets carry thin stripes, so they have places of their own with far more dots
            if t[3] and t[3].startswith('wing') and min(abs(float(u[0])) for u in t[4]) > TIPQ: M.part['wings'].T[i] = (*t[:3], 'tip' + t[3][4:], *t[4:])
        # the tailplane in two pieces: what stands still, and the elevator with its horn, the outermost piece in front of the hinge. Between them a real gap (51607319538, 51317168671)
        def tailpart(o, place_n, ys, f0, f1, k_, edge=None, close=None, tip=False): # a sheet round the section from the share f0(y) to f1(y) of the chord. k_: columns between the two; edge: width of the metal front edge in metres
            top_, low_ = [], []
            for y in ys:
                q_ = TAIL.at(0, y); r_, _n = TAIL.rib(q_); L_ = np.linalg.norm(r_[3:6] - r_[:3]); a_, b_ = f0(y), f1(y); e_ = min(edge(y) / L_, b_ * .5) if edge else 0; c_ = [0, e_ * .35, e_, *[e_ + (b_ - e_) * k for k in k_]] if edge else [a_ + (b_ - a_) * k for k in (0, *k_)]
                top_.append([(TAIL.P(q_, c, 1), q_) for c in c_]); low_.append([(TAIL.P(q_, c, -1), q_) for c in c_])
            m_ = len(top_[0]); G = A([[p for p, _ in t[::-1]] + [p for p, _ in l[1 if edge else 0:]] for t, l in zip(top_, low_)]); Q_ = [t[0][1] for t in top_]; mids = A([(g[m_ - 1] + g[0]) / 2 for g in G]); mids[:, 2] = (G[:, m_ // 2, 2] + G[:, -(m_ // 2) - 1, 2]) / 2; Pg = side(G, sd); N_ = np.zeros_like(Pg)
            for a, b, t in ((0, m_, 1), (m_ - (1 if edge else 0), G.shape[1], -1)): n1 = directions(Pg[:, a:b], None)[0][2]; n1 = n1 * np.sign((n1[..., 2] * t).sum() + 1e-9); N_[:, a:b] = n1 if not (edge and t < 0) else np.concatenate([N_[:, a:a + 1], n1[:, 1:]], 1)
            if edge: N_[:, m_ - 1] = unit(N_[:, m_ - 2] + N_[:, m_] + [-1.2, .5 * sd, 0])
            for i in range(len(G) - 1):
                for j in range(G.shape[1] - 1):
                    if not edge and j == m_ - 1: continue
                    t = 1 if j < m_ - 1 else -1; k = [(i, j), (i, j + 1), (i + 1, j + 1), (i + 1, j)]; P = [Pg[c] for c in k]; D_ = [N_[c] for c in k]; strip = edge and (m_ - 3 <= j <= m_) and ys[i] < 2.56
                    if strip: o.quad(P, D_, 'metal', '~metal', [ramp(d) for d in D_], sum(D_))
                    else: # both sheets are cut along the same way, or they cross each other where the piece is thin
                        U_ = [(Q_[c[0]] * sd * t, -G[c][0]) for c in k]
                        for i_ in ((0, 1, 3), (1, 2, 3)) if t > 0 else ((0, 1, 2), (0, 2, 3)): i_ = list(i_); o.tri([P[v] for v in i_], [D_[v] for v in i_], 'white', f'tail{n}{"t" if t > 0 else "b"}', [U_[v] for v in i_], sum(D_))
            T0, B0 = Pg[:, 0 if edge else m_ - 1], Pg[:, -1 if edge else m_] # the wall at the hinge
            for i in range(len(G) - 1): o.quad([T0[i], T0[i + 1], B0[i + 1], B0[i]], None, 'slot' if edge else 'white', out=X if edge else -X)
            if tip:
                R0 = Pg[-1]; f_, b_ = R0[R0[:, 0].argmin()], R0[R0[:, 0].argmax()]; zc = f_[2] + (R0[:, 0] - f_[0]) / (b_[0] - f_[0]) * (b_[2] - f_[2]); R1 = np.c_[R0[:, 0] * .97 + R0[:, 0].mean() * .03, R0[:, 1] + .011 * sd, zc + (R0[:, 2] - zc) * .45]; N1 = unit(N_[-1] * .55 + side(Y, sd)) # the end is round: one more row, thinner and a little further out
                for j in range(len(R0) - 1):
                    if not edge and j == m_ - 1: continue
                    t = 1 if j < m_ - 1 else -1; o.quad([R0[j], R0[j + 1], R1[j + 1], R1[j]], [N_[-1][j], N_[-1][j + 1], N1[j + 1], N1[j]], 'white', f'tail{n}{"t" if t > 0 else "b"}', [((Q_[-1] + h) * sd * t, -p[0]) for h, p in ((0, R0[j]), (0, R0[j + 1]), (.012, R1[j + 1]), (.012, R1[j]))], N_[-1][j] + N_[-1][j + 1])
                o.fan([*R1[:-1]], 'white', side(Y, sd))
            else: o.fan([*Pg[-1][:-1]], 'white', side(Y, sd))
            if not edge: o.fan([*Pg[0]], 'white', -side(Y, sd))
            return G
        chord_ = lambda y: float(np.linalg.norm(TAIL.rib(TAIL.at(0, y))[0][3:6] - TAIL.rib(TAIL.at(0, y))[0][:3])); HY, HS = 2.478, .645; GX = .012
        back_share = lambda y: float(np.interp(y, (0, HY, 2.60, 2.72, 2.86), (HS, HS, .485, .30, .06))); front_share = lambda y: float(np.interp(y, (0, HY - .012, HY - .0119, 2.60, 2.72, 2.865), (HS + GX / 1.5, HS + GX / .92, HS + GX / .92, .485 + .034, .30 + .042, 0)))
        tailpart(part('tailplane'), 'tail', (.10, .147, 1.40, HY, 2.60, 2.72, 2.86), lambda y: 0, back_share, (.36, .70, 1), edge=curve('0:.09 2.57:.075 9:.05'))
        for y0, y1 in ((.155, .20), (.23, .275), (.60, .635), (.67, .70)): part('tailplane').quad([side(TAIL.P(TAIL.at(0, y), c, -1) - Z * .003, sd) for y, c in ((y0, .612), (y1, .612), (y1, HS - .002), (y0, HS - .002))], None, 'gap', out=-Z) # the pockets of its hinges, from below (51317168671)
        el = f'geardoorElev{n}'; tailpart(part(el), 'tail', (.165, 1.40, HY - .012, 2.60, 2.72, 2.865, 2.935, 2.972), front_share, lambda y: 1, (.10, .42, 1), tip=True); mid_ = lambda y: TAIL.P(TAIL.at(0, y), HS + .012, 1) # it turns just under its upper skin: the gap above stays as narrow as it is, and from below the front of the elevator slips into the tailplane
        M.turn(el, 'gear/0', [(0, 0), (.35, 0), (1, 9.5)], side(mid_(.15), sd), side(mid_(HY), sd), side(TAIL.P(TAIL.at(0, 1.4), 1, 1), sd), -Z) # they hang when the aircraft stands, and are level when the wheels are up
    import fin; print('fin', fin.build(part, B.z_top)); fin.marks(part)
    o = part('fin', 40); G = A([hood(z) for z in (4.43, 4.52, 4.62, 4.72, 4.79, 4.845, 4.88, 4.90)]); k = G.shape[1] // 2; c = np.repeat(A([[13.27, 0, 4.6]]), len(G), 0); c[:, 2] = np.minimum(G[:, 0, 2], 4.72); N_ = directions(G, c)[0][2]
    for h, s_ in (('L', slice(0, k + 1)), ('R', slice(k, None))): grid(o, G[:, s_], c, 'white', 'fin' + h, lambda p, n, i, j, f=1 if h == 'L' else -1: (p[0] * f, p[2]), N=N_[:, s_])
    back_ = [g[0] for g in G] + [g[-1] for g in G[::-1]]; o.poly(back_, 'gap', X) # the rear face of the hood, in the gap before the moving cap: dark in every paint
    for d_ in (Y, -Y): o.quad([(13.28, 0, 4.40), (13.45, 0, 4.40), (13.45, 0, 4.86), (13.28, 0, 4.86)], None, 'gap', out=d_) # and a wall along the middle of that gap, or one looks through it
    for sd, n in ((1, 'L'), (-1, 'R')):
        CAP.shell(part('cap'), 'cap' + n, lambda p, d, i, j, sd=sd: (p[0] * sd, p[2]), xs=[13.365, 13.80, 14.3, 14.85, 15.2, 15.45, 15.59, 15.625, 15.64], n=7, sweep=(-90, 90) if sd > 0 else (90, 270), ends=False); half_ring = np.radians(np.linspace(-90, 90, 8) if sd > 0 else np.linspace(90, 270, 8))
        F_ = [CAP.P(15.64, t) for t in half_ring]; part('cap').fan(F_, 'white', X, 'cap' + n, [(p[0] * sd, p[2]) for p in F_], [X] * len(F_)); part('cap').fan([CAP.P(13.365, t) for t in half_ring], 'gap', -X)
        fin_ = lambda p, d, i, j, sd=sd: (p[0] * sd, p[2]); xs_ = (13.352, 13.48, 13.62, 13.80, 13.98, 14.11, 14.17, 14.65, 15.06); K_ = [BLOCK_(x) for x in xs_]; q = lambda p: side(p, sd)
        flare = lambda x, h, t: [q((x, max(float(fin.half(x, z)) + .0012, float(fin.half(x, z)) * (1 - k) + h * k), z)) for z, k in (((4.335, 0), (4.375, .12), (4.410, .5)) if x < 14.05 else ((4.402, 0), (4.410, .2), (4.425, .6))) + (((4.42 + t) / 2, .85), (t, 1))] # before the rudder the skin of the fin itself widens up to the edge
        L_ = [flare(x, h, t) if x < 14.15 else [q((x, 0, b)), q((x, h * .55, b)), q((x, h * .90, b + .008)), q((x, h, b + .030)), q((x, h, t))] for x, (h, b, t) in zip(xs_, K_)]; grid(part('fin', 40), L_, [[14.2, 0, 4.60]] * len(L_), 'white', 'fin' + n, fin_); part('fin').fan(L_[-1] + [q((15.06, 0, K_[-1][2]))], 'white', X, 'fin' + n, [(15.05 * sd, p[2]) for p in L_[-1]] + [(15.05 * sd, 4.6)])
        L_ = [[q((x, h, t)), q((x, h - .014, float(CAP.bottom(x)) + .025))] for x, (h, b, t) in zip(xs_, K_)]; grid(part('fin', 40), L_, [[14.2, 0, 4.60]] * len(L_), 'gap', N=np.tile(unit(Y * sd * .83 + Z * .56), (len(L_), 2, 1))); part('fin').quad([L_[-1][0], L_[-1][1], q((15.06, 0, L_[-1][1][2])), q((15.06, 0, L_[-1][0][2]))], None, 'gap', out=X)
    for o_, G_, m_, d_ in bands_:
        for r0, r1 in zip(G_, G_[1:]):
            for i in range(len(r0) - 1): o_.quad([r0[i], r0[i + 1], r1[i + 1], r1[i]], [d_] * 4, m_, out=d_)
    bands_ = []
    # the gaps before and beside the flaps and ailerons: thin dark bands, just outside the lines along which the game cuts them out (54753978593 from below, 51259944255 from above)
    w_ = part('wings'); share_ = lambda x, y: (lambda r: (x - r[0]) / (r[3] - r[0]))(WING.rib(WING.at(0, y))[0]); at_y = lambda y, k: float(WING.P(WING.at(k, y), k, 1)[0])
    for sd in (1, -1):
        for up, k1, k2, k3, wide in ((1, share_(8.63, 1.9), share_(9.0, 4.18), .80, .011), (-1, share_(8.48, 1.9), share_(8.89, 4.18), .795, .016)):
            front = lambda k, ys: drape(w_, [[(at_y(y, k) - .003 - wide, y) for y in ys], [(at_y(y, k) - .003, y) for y in ys]], 2, sd, 'gap', up=up)
            front(k1, (1.054, 1.62, 2.775)); front(k2, (3.025, 3.06, 4.82, 5.335)); front(k3, (5.715, 6.61, 7.425))
            for k, y0, y1 in ((k1, 0, 1.068), (k1, 2.747, 2.747 + .028), (k2, 3.025, 3.053), (k2, 5.305, 5.32), (k3, 5.725, 5.74), (k3, 7.41, 7.425)): drape(w_, [[(x(y1) if not y0 else x(y), y) for y in (y0 or float(SEALY(x(y1))) + .004, y1)] for x in (lambda y: at_y(y, k) - .003, lambda y: at_y(y, .5 + k / 2), lambda y: at_y(y, .992))], 2, sd, 'gap', up=up) # beside the root the seal itself is the border
    for o_, G_, m_, d_ in bands_:
        for r0, r1 in zip(G_, G_[1:]):
            for i in range(len(r0) - 1): o_.quad([r0[i], r0[i + 1], r1[i + 1], r1[i]], [d_] * 4, m_, out=d_)
    bands_ = []
    # the single fin under the tail: 6 cm thick, its upper edge 3 cm inside the body
    low_z = straight('12.36:1.492 12.4:1.492 13.65:1.51 13.72:1.513 13.9:1.55 14.03:1.585 14.15:1.995'); half_ = curve('12.36:.004 12.55:.018 12.85:.029 13.7:.030 14.03:.018 14.15:.006'); V_ = part('ventral', 45)
    for sd, n in ((1, 'L'), (-1, 'R')):
        G = []
        for x in (12.36, 12.60, 12.95, 13.65, 13.90, 14.03, 14.15): h, z = float(half_(x)), float(low_z(x)); zt = max(z + .012, B.z_low(min(x, 14.15), h) + .03); G.append([(x, h, zt), (x, h, min(zt - .004, z + .035)), (x, h * .72, min(zt - .003, z + .009)), (x, 0, z)])
        grid(V_, side(A(G), sd), None, 'white', 'fin' + n, lambda p, d, i, j, sd=sd: (p[0] * sd, p[2]), N=[[unit([0, sd * a, -b]) for a, b in ((1, 0), (1, .05), (.8, .6), (0, 1))] for g in G])

# ==== engines
def CHROME(o, u): # what the ring round the mouth mirrors: its rim the bright sky ahead, its inside the shade of the duct, its outside the blue above, a dark horizon and the grey ground below, which pass into each other over a third of the ring (52764209817, 15537899258)
    f = lambda a, b: (lambda k: k * k * (3 - 2 * k))(min(max((o - a) / (b - a), 0), 1)); k, d = f(.15, .60), f(-.35, -.95); return (.17 - .135 * d) * (1 - k) + k * float(np.interp(u, [-1, -.60, -.25, .25, 1], [-.70, -.24, -.08, .22, .95]))
    k = min(max((o - .15) / .45, 0), 1); k = k * k * (3 - 2 * k); return .17 * (1 - k) + k * float(np.interp(u, [-1, -.35, .25, 1], [-.30, -.12, .22, .95]))
E = {}
if STAGE >= 3:
    L_ = pod(POD)
    for sd in (1, -1):
        n = 'LR'[sd < 0]; e = E[sd] = Engine(part, L_, n, sd, n=28); e.cover(9.2, bands=[(11.778, 11.8, 'rim')], tol=.006).lip(9.2, .16, .295, rows=3, axis=(1.507, 2.437), fine=2, mirror=CHROME).duct([(9.45, 1.507, 2.432, .3185, .3185), (9.70, 1.507, 2.430, .3185, .3185)], mat='inlet', fan=(9.5, .3175, .098), cone=[(0, .003), (.05, .080), (.12, .098)], cut=(.13, .16), blades=17, rpm=15500, look='edged').nozzle(.42, .010, mat='burnt', edge='rim', dark='soot').mixer(11.39, 11.56, .150, .165, lobes=8, deep=.13, look='burnt', light=2)
        PYL.build(part, 'pylons', (f'pylon{n}t', f'pylon{n}b'), sd, (0, .008, .035, .10, .25, .5, .8, 1.), None, body=B, end=L_, tip=None)
        # the wide mouth of the cooler under the ring: a low hump in the cover, open in front, with a bright frame
        q = lambda p: side(p, sd); zc = lambda x, y: float(L_.widest(x)) - float(L_.top(x) - L_.widest(x)) * math.sqrt(max(0, 1 - ((y - float(L_.y(x))) / float(L_.half(x))) ** 2)); ym = 1.485; G = []
        for x, w, h in ((9.218, .060, .043), (9.30, .058, .040), (9.39, .044, .022), (9.47, .020, -.016)): G.append([(x, ym + w * a, zc(x, ym + w * a) - h * b + .004) for a, b in ((-1, -.1), (-.93, .55), (-.74, 1), (.74, 1), (.93, .55), (1, -.1))]) # behind the frame it runs out like a drop
        o = part('nacelle' + n, 40); grid(o, q(A(G)), q(A([(g[0][0], ym, g[3][2] + .3) for g in G])), 'white', f'eng{n}o', lambda p, d, i, j: (9.6, -.2)); z_ = zc(9.212, ym); K_ = [A([9.207, ym + y, z_ + z]) for y, z in ((-.063, .010), (-.057, .012), (.057, .012), (.063, .003), (.050, -.043), (-.050, -.043))] # a flat frame of six sides, wider above, that touches the ring
        o.fan([q(p + A([.008, 0, 0])) for p in K_], 'black', -X); s_ = part('scoop' + n, 40); c_ = q((9.207, ym, z_ - .016)); K2 = [A([p[0], ym + (p[1] - ym) * .86, z_ - .016 + (p[2] - z_ + .016) * .74]) for p in K_]
        for i in range(6):
            j = (i + 1) % 6; a, b, a2, b2 = K_[i], K_[j], K2[i], K2[j]; s_.quad([q(a), q(b), q(b2), q(a2)], None, 'chrome', out=-X); s_.quad([q(a), q(b), q(b + [.016, 0, 0]), q(a + [.016, 0, 0])], None, 'chrome', out=q((a + b) / 2) - c_)
        s_.quad([q((9.211, ym + s * .053, z_ - .013 + t)) for s, t in ((-1, -.004), (1, -.004), (1, .004), (-1, .004))], None, 'chrome', out=-X) # the bar across it
        K_ = [[PYL.P(PYL.at(c, y), c, -1) for y in (.925, 1.075)] for c in (.014, .036)]; d_ = q(unit([-.75, 0, -.66])); part('pylons').quad([q(p) + d_ * .004 for p in (K_[0][0], K_[0][1], K_[1][1], K_[1][0])], None, 'slot', out=d_) # the slot for air low on the front of the pylon

# ==== landing gear, made with the gear down
from fold import *
LEG = {}
def shut_z(x, y): # the shut door is the skin itself: the underside of the wing outside the seal, the belly inside it. The leg lies above it
    return float(WING.z(x, y, -1)) if y >= float(SEALY(x)) else float(B.P(x, B.under(x, y))[2])
def reach(a): f = A(a) - UP_; b = f @ du; q = b * b - f @ f + RUP * RUP; return min(LOW_, float(-b - math.sqrt(q))) if q > 0 else LOW_ # from the hinge to the rim of the wheel's hole
def shutdoor(sd, name):
    e1, h0, h1, e2 = WDOOR[sd]; K = BAYS[sd]; rim = [A(h0), A(e1), *K['front'][1:], *K['arc'], *K['rear'][:-1], A(e2), A(h1)]; pts = []
    for u in (.14, .38, .62, .86):
        a = H0 + (H1 - H0) * u; far = reach(a); vs = float((A(cross(a, du)) - a) @ du); pts += [tuple(a + du * v) for v in (vs * .5, vs - .004, vs + .05, vs + .13, (vs + .13 + far) / 2)] # a row along the seal, where the underside of the wing and the belly meet
    V, T_, src = cdt(pts, [[(float(p[0]), float(p[1] * sd)) for p in rim] + [(float(rim[0][0]), float(rim[0][1] * sd))]]); at = {(round(float(p[0]), 5), round(float(p[1] * sd), 5)): p for p in rim}; P, N = [], []; e = .02
    for v in V:
        k = at.get((round(v[0], 5), round(v[1], 5))); P.append(k if k is not None else side((v[0], v[1], shut_z(*v)), sd)); g = lambda x, y: shut_z(x, y); N.append(side(unit([(g(v[0] + e, v[1]) - g(v[0] - e, v[1])) / 2 / e, (g(v[0], v[1] + e) - g(v[0], v[1] - e)) / 2 / e, -1]), sd))
    l = [(float(p[0]), float(p[1] * sd)) for p in rim]; o = part(name, 40)
    for t in T_:
        if inside(np.mean([V[i] for i in t], 0), l): i = list(t); o.tri([P[j] for j in i], [N[j] for j in i], 'white', out=-Z)
def wheel_(name, at, r, w, rim, n, sd, slots=8, nose=False): # a round tyre and a hub of dull silver: a bright rim, a hollow ring with rounded slots, a cap in the middle. nose: both sides alike and shallower
    o = part(name, 40); at = A(at); k, h = r - rim, w / 2; T_ = np.linspace(0, 2 * math.pi, n + 1); ring = lambda y, q, T=T_: [at + [q * math.cos(a), y, q * math.sin(a)] for a in T]
    prof = [(-h * .66, rim), (-h * .98, rim + k * .42), *([(-h * .90, r - .10 * k), (-h * .66, r), (h * .66, r), (h * .90, r - .10 * k)] if nose else [(-h * .80, r - .13 * k), (0, r), (h * .80, r - .13 * k)]), (h * .98, rim + k * .42), (h * .66, rim)] # the nose tyre has a flat tread and square shoulders
    grid(o, [ring(y, q) for y, q in prof], np.array([at + [0, y * .5, 0] for y, q in prof])[:, None] + np.array([[rim * .9 * math.cos(a), 0, rim * .9 * math.sin(a)] for a in T_])[None], 'tyre', close=True)
    u = part(name + 'hub', 28); T2 = T_[::2] if n >= 20 else T_
    for s_ in (1, -1):
        full_ = nose or s_ == sd; p = ([(.67, 1.045), (.70, .91), (.44, .80), (.40, .46), (.60, .36), (.60, 0)] if not nose else [(.67, 1.06), (.60, .86), (.40, .74), (.46, .38), (.62, 0)]) if full_ else [(.67, 1.045), (.35, .84), (.35, 0)]
        grid(u, [ring(s_ * h * y, rim * q, T2) for y, q in p], at - [0, s_ * h, 0], 'hubgrey' if not nose else 'leg', close=True, exact=False)
        for i in range(slots if full_ else 0):
            a = 2 * math.pi * (i + .5) / slots; q0, q1 = (.50, .76) if not nose else (.46, .68); y = s_ * h * (.435 if not nose else .455); w_ = rim * (.105 if not nose else .075); c, q_ = A([math.cos(a), 0, math.sin(a)]), A([-math.sin(a), 0, math.cos(a)]); L = [at + Y * y + c * rim * q + q_ * w_ * v for q, v in ((q0, 0), (q0 * .85 + q1 * .15, .8), (q0 * .2 + q1 * .8, 1), (q1, 0), (q0 * .2 + q1 * .8, -1), (q0 * .85 + q1 * .15, -.8))]; u.fan(L, 'slot', Y * s_)
if STAGE >= 4:
    # the leg on the ground: an upright strut, a cast knuckle with a pivot, an open yoke down to a level barrel, and from its inner end a stout arm back to the axle. In the air the arm hangs steeply down (54121325066)
    TUBE = A([7.935, 1.20, .315]); AXLE = A([8.30, 1.425, .300]); KNEE = A([7.945, 1.385, .60]); HEAD = A([7.945, 1.39, 1.07]); DROOP = 50.; ARM = 1.195 # y of the arm
    def swing(P, deg): a = math.radians(deg); d = A(P) - TUBE; return TUBE + [d[0] * math.cos(a) + d[2] * math.sin(a), d[1], -d[0] * math.sin(a) + d[2] * math.cos(a)] # the arm hangs down when no weight stands on it
    STAY = A([7.84, .845, .845]); HANG = swing(AXLE, DROOP); cu, cn = B.P(UP_[0], B.under(*UP_)), B.N(UP_[0], B.under(*UP_)); lean_ = unit(cn + Y * math.sin(math.radians(7.6))); UPAT = cu - lean_ * .104 # folded, the wheel lies 6 degrees flatter than the skin round it, or the leg would not find room above its door
    for sd in (1, -1):
        n = 'LR'[sd < 0]; q = lambda p: side(p, sd); o, a, w = part('gear' + n, 35), part('gear' + n + 'arm', 35), 'wheel' + n
        wheel_(w, q(AXLE), .300, .203, .190, 24, sd) # as high as it stands under its load, and round, because it rolls
        L_ = np.linalg.norm(KNEE - HEAD); lathe(o, [(.02, .058), (L_ * .55, .060), (L_ * .565, .069), (L_ * .65, .069), (L_ * .665, .058), (L_ * .80, .058), (L_ * .82, .066), (L_ + .03, .068), (L_ + .075, .046)], q(HEAD), side(KNEE - HEAD, sd), 9, 'leg')
        for k in (.42, .74): disc_ = q(HEAD + (KNEE - HEAD) * k); tube(o, [disc_ + Z * .007, disc_ - Z * .007], .0635, 'slot', 9, caps=False) # the dark clamps that hold the hoses
        piv = KNEE + A([-.075, -.012, -.03]); tube(o, [q(piv + [.05, 0, 0]), q(piv)], .050, 'leg', 10); disc(o, q(piv - [.001, 0, 0]), .024, -X, 'steel', 8) # the bolt that the brace holds
        for y1, y0, r_ in ((1.255, -.040, (.050, .036, .046)), (1.360, .002, (.050, .038, .044))): e0, e1 = KNEE + [0, y0, -.03], A([TUBE[0], y1, TUBE[2] + .02]); tube(o, [q(e0), q((e0 + e1) / 2 + [-.018, .012, .02]), q(e1)], r_, 'leg', 8, caps=False) # the yoke, with an opening between its arms
        tube(o, [q((TUBE[0], 1.125, TUBE[2])), q((TUBE[0], 1.396, TUBE[2]))], .052, 'leg', 10)
        for y, s_ in ((1.124, -1), (1.397, 1)): disc(o, q((TUBE[0], y, TUBE[2])), .024, q((0, s_, 0)), 'steel', 8)
        tube(a, [q((TUBE[0] + .01, ARM, TUBE[2] - .002)), q((8.10, ARM, .308)), q((8.19, ARM, .303)), q((8.335, ARM + .01, .300))], [.064, .058, .050, .047], 'leg', 8); tube(a, [q((8.30, ARM - .02, .300)), q((8.30, 1.37, .300))], .040, 'leg', 8)
        lathe(a, [(0, .02), (0, .140), (.055, .140), (.055, .06)], q((8.30, 1.285, .300)), Y * sd, 10, 'slot'); tube(a, [q((8.235, 1.325, .395)), q((8.235, 1.245, .395))], .030, 'steel', 6) # the brake with one of its pistons
        # the damper: a second upright tube beside and behind the strut, from high up in the leg's bay down to the inner end of the axle. Its rod stays in it when the arm hangs (54121325066, 52764209817, 51771356990)
        DT, DL = A([8.240, 1.225, .985]), A([8.300, 1.215, .335]); dr = unit(DL - DT); ld = np.linalg.norm(DL - DT); lathe(part(f'gear{n}damp', 35), [(0, .030), (.02, .046), (ld * .80, .046), (ld * .805, .053), (ld * .86, .053), (ld * .865, .030)], q(DT), side(dr, sd), 10, 'leg'); tube(part(f'gear{n}damprod', 35), [q(DT + dr * ld * .42), q(DL)], .027, 'oleo', 8)
        for k_, h in enumerate((0, .030)): hose(o, [q((7.99, 1.325, .86)), q((8.0 + h, 1.305 - h, .72)), q((7.995 + h, 1.262 - h, .60)), q((7.985 + h, 1.215 - h, .52)), q((7.965 + h, 1.185 - h * .6, .44)), q((7.95 + h, 1.180 - h * .5, .362))], .008) # two soft hoses hang behind the strut and bend down to the inner end of the barrel
        far, Q_, u_, deg = fold(HANG, UPAT, lean_, HEAD - Z * .07); m = M.turn(f'(gear{n}$|gear{n}arm$|gear{n}damp|{w})', f'gear/{1 if sd > 0 else 2}', [(0, deg), (.14, deg), (1, 0)], q(Q_), q(Q_ + u_)); T4 = m.matrix(0)
        if np.linalg.norm(T4[:3, :3] @ q(HANG) + T4[:3, 3] - q(UPAT)) > .02: m.axis = -m.axis; T4 = m.matrix(0)
        print('leg', n, 'the line it turns round passes %.0f mm from its head, %.0f degrees; the wheel ends %.0f mm from its hole' % (far * 1000, deg, 1000 * np.linalg.norm(T4[:3, :3] @ q(HANG) + T4[:3, 3] - q(UPAT)))); LEG[sd] = m
        tube(part('bay' + n), [q((7.835, .85, 1.03)), q((7.835, .85, .815))], [.052, .040], 'leg', 6) # the brace ends at a cast fitting on the rim of the wheel's hollow (54121325066)
        telescope(M, f'gear{n}stay', q(STAY), q(piv + [.02, -.03, .02]), m, .023, mat='steel', rod='chrome')
        M.slide(f'gear{n}damp', f'gear/{1 if sd > 0 else 2}', [(0, .165), (.14, .165), (.55, 0), (1, 0)], q(Y)) # folded it lies beside the strut, or it would come out of the top of the wing
        M.turn(f'(gear{n}arm$|gear{n}damprod$|{w})', f'gear/{1 if sd > 0 else 2}', [(0, DROOP), (.55, DROOP), (1, 0)], q(TUBE), q(TUBE + Y * .2), q(AXLE), -Z)
        DH = swing(DL, DROOP); lag = math.degrees(math.atan2(DL[0] - DT[0], DT[2] - DL[2]) - math.atan2(DH[0] - DT[0], DT[2] - DH[2])); gp_ = f'gear/{1 if sd > 0 else 2}'; M.turn(f'gear{n}damprod$', gp_, [(0, DROOP - lag), (.55, DROOP - lag), (1, 0)], q(DL), q(DL + Y * .2), q(DL + X * .1), Z); M.turn(f'gear{n}damp$', gp_, [(0, lag), (.55, lag), (1, 0)], q(DT), q(DT + Y * .2), q(DL), -X)
        # Shut, one door covers the opening, cut out of the skin itself. Open, the photos show another form: a strip that comes out of the wing, and from a bend on a flat door that leans 30 degrees outwards, with a lip bent out farther along its lower edge, which is cut out round the wheel. The skin's piece swings in over the wheel bay; the flat door comes down from inside the wing
        gp, dn = f'gear/{1 if sd > 0 else 2}', 'geardoor' + n; e1, h0, h1, e2 = WDOOR[sd]; shutdoor(sd, dn + 'skin'); M.turn(dn + 'skin', gp, [(0, 0), (.16, 180), (1, 180)], q((7.7, .74, 1.0)), q((8.3, .74, 1.0)), q((8, 1.47, .93)), -Z)
        K = BAYS[sd]; well(part, [h0, A(e1), *K['front'][1:], *K['ring'][1:-1], *K['rear'][:-1], A(e2), h1], lambda x, y: min(1.03, WING.z(x, max(y * sd, 1.05), 1) - .075), 'bay' + n, .96, mat='pit')
        DX = (7.755, 7.88, 7.99, 8.09, 8.20, 8.31); k_ = [(x - DX[0]) / (DX[-1] - DX[0]) for x in DX]; bend = [A([x, 1.55 - .05 * k, .826 + .058 * k]) for x, k in zip(DX, k_)]; fz = (.312, .330, .368, .418, .452, .468); lz = (.225, .225, .238, .345, .395, .405); tn = [math.tan(math.radians(27 + 5 * k)) for k in k_]
        fl = [A([x, b[1] + (b[2] - z) * t, z]) for x, b, z, t in zip(DX, bend, fz, tn)]; lip_ = [A([x + (.012 if i == 2 else 0), f[1] + .135, z]) for i, (x, f, z) in enumerate(zip(DX, fl, lz))]; mid_ = [(a * .5 + b * .5) + [0, .004, 0] for a, b in zip(bend, fl)]; root_ = [A([x, 1.645 + .012 * k, WING.z(x, 1.65, -1) + .012]) for x, k in zip(DX, k_)]
        def sheet(o, R, mat, inner, t=.022): # a bent plate: its outer side, its inner side, its edge
            R = A(R); C = R.mean((0, 1)); N_ = np.zeros_like(R); f = lambda i, j: np.cross(R[min(i + 1, len(R) - 1), j] - R[max(i - 1, 0), j], R[i, min(j + 1, R.shape[1] - 1)] - R[i, max(j - 1, 0)])
            for i in range(R.shape[0]):
                for j in range(R.shape[1]): v = unit(f(i, j)); N_[i, j] = v if v[1] > 0 else -v
            I = R - N_ * t; h, w = R.shape[:2]
            for i in range(h - 1):
                for j in range(w - 1): K = [(i, j), (i, j + 1), (i + 1, j + 1), (i + 1, j)]; m = side(N_[i, j], sd); o.quad([q(R[k]) for k in K], [q(N_[k]) for k in K], mat, out=m); o.quad([q(I[k]) for k in K], None, inner, out=-m)
            ring = [(0, j) for j in range(w)] + [(i, w - 1) for i in range(1, h)] + [(h - 1, j) for j in range(w - 2, -1, -1)] + [(i, 0) for i in range(h - 2, 0, -1)]
            for a_, b_ in zip(ring, ring[1:] + ring[:1]): m = (R[a_] + R[b_]) / 2; o.quad([q(R[a_]), q(R[b_]), q(I[b_]), q(I[a_])], None, 'rim', out=q(m) - q(C))
        sheet(part(dn, 25), [bend, mid_, fl, lip_], 'white', 'doorin'); sheet(part(dn + 'top', 25), [root_, [b + [0, .004, .010] for b in bend]], 'white', 'doorin', .012)
        c_, w_ = A([0, 1.525, .855]), A([0, 1.69, 1.01]); m_ = (c_ + w_) / 2; g_ = w_ - c_; piv = m_ + A([0, g_[2], -g_[1]]) / 2 / math.tan(math.radians(60)) # one turn of 120 degrees lays the door flat inside the wing, above the skin's piece
        M.turn(dn + '$', gp, [(0, 120), (.14, 0), (1, 0)], q(piv), q(piv + X), q(piv - Z), -Y * sd); h_ = root_[0], root_[-1]; M.turn(dn + 'top$', gp, [(0, 52), (.14, 0), (1, 0)], q(h_[0] + [0, 0, .004]), q(h_[1] + [0, 0, .004]), q(bend[0]), Z)
        rod_ = part(f'gear{n}link', 25); tube(rod_, [q((7.985, 1.38, .60)), q((8.0, 1.627, .628))], .013, 'steel', 6); M.moves.append(m.__class__('rotate', f'gear{n}link$', m.prop, m.table, m.at, m.axis)); M.turn(f'gear{n}link$', gp, [(0, 88), (.6, 88), (1, 0)], q((7.985, 1.38, .60)), q((8.2, 1.38, .60)), q((8.0, 1.627, .628)), Z) # the rod that holds the door to the leg. Folded it lies along the strut
    # the nose leg: a thick upper part that widens like a bell, a collar with the steering motor, a bright piston, links behind it and a fork with round shoulders over the one wheel. It folds forward
    NAX = A([1.68, 0, .186]); NTOP = A([1.60, 0, 1.12]); CROWN = A([1.662, 0, .43]); G = part('gearF', 32); wheel_('wheelF', NAX, .186, .160, .087, 20, 1, 7, True); dn_ = unit(CROWN - NTOP); atz = lambda z, y=0, x=0: NTOP + dn_ * (NTOP[2] - z) / -dn_[2] + [x, y, 0]; dz_ = lambda z: (NTOP[2] - z) / -dn_[2]
    lathe(G, [(dz_(z), r_) for z, r_ in ((1.10, .046), (.80, .050), (.72, .060), (.655, .080), (.595, .086), (.588, .060))], NTOP, dn_, 10, 'leg'); lathe(G, [(dz_(z), r_) for z, r_ in ((.592, .055), (.590, .068), (.545, .068), (.540, .030))], NTOP, dn_, 8, 'steel'); tube(G, [atz(.56), atz(.42)], .033, 'oleo', 8)
    for s_ in (1, -1): tube(G, [NTOP + Y * .150 * s_, atz(.745, .034 * s_)], [.022, .019], 'leg', 5, caps=False) # the brace that spreads to both sides of the bay
    tube(G, [atz(.562, .040, -.045), atz(.562, .040, -.20)], .021, 'leg', 8); tube(G, [atz(.562, .040, -.19), atz(.562, .040, -.245)], .010, 'steel', 6); tube(G, [atz(.562, -.040, -.045), atz(.562, -.040, -.11)], .021, 'steel', 8) # the steering
    for y in (.075, -.075): tube(G, [atz(.572, y * .7), atz(.572, y * 1.25)], .013, 'steel', 6) # where the tow bar holds it
    links(G, atz(.565, 0, .055), atz(.445, 0, .035), (.185, 0, -.035), .036, .012); tube(G, [atz(.70, .055, -.04), atz(.74, .13, -.13)], .008, 'steel', 5); tube(G, [atz(.70, -.055, -.04), atz(.74, -.13, -.13)], .008, 'steel', 5) # and the two rods of its doors
    for s_ in (1, -1): tube(G, [atz(.430), atz(.424, s_ * .050), atz(.404, s_ * .088), atz(.368, s_ * .112), atz(.318, s_ * .120, .004), NAX + [.004, s_ * .114, .075], NAX + [0, s_ * .1035, -.014]], [.034, .032, .029, .025, .022, .020, .023], 'leg', 6); disc(G, NAX + Y * .1255 * s_, .018, Y * s_, 'steel', 8)
    tube(G, [NAX - Y * .125, NAX + Y * .125], .017, 'steel', 6)
    nose = M.turn('(gearF$|wheelF)', 'gear/0', [(0, 98), (.12, 98), (1, 0)], NTOP - Y * .1, NTOP + Y * .1, NAX, -X); telescope(M, 'gearFstay', (1.06, 0, 1.13), atz(.86), nose, .017)
    well(part, bothsides(out['nosebay'][1], out['nosebay'][-1]), lambda x, y: min(1.36, B.z_top(x) - .09), 'nosewell', .94, mat='olive')
    for sd in (1, -1):
        n = 'LR'[sd < 0]; H = out['nosebay'][sd]; h = [p for p in H if abs(p[1]) > .172]; f_, r_ = min(h, key=lambda p: p[0]), max(h, key=lambda p: p[0]); lining(part, f'geardoorF{n}', f'geardoorF{n}in', .016, 'doorin', 'rim')
        for x in (.62, 1.08, 1.52): # three ribs across its inner side
            a_, b_ = [side(B.P(x, B.under(x, y)), sd) + Z * .017 for y in (.045, .160)]; o = part(f'geardoorF{n}in', 40); w_ = X * .014; u_ = Z * .020; o.quad([a_ - w_ + u_, a_ + w_ + u_, b_ + w_ + u_, b_ - w_ + u_], None, 'doorin', out=Z); [o.quad([a_ + w_ * k, b_ + w_ * k, b_ + w_ * k + u_, a_ + w_ * k + u_], None, 'doorin', out=X * k) for k in (1, -1)]
        M.turn(f'geardoorF{n}', 'gear/0', [(0, 0), (.22, 79), (1, 79)], f_, r_, (1.1, 0, .88), -Z)

# ==== doors: the movement first; then what is on them, drawn as it stands when they are open
def rim(k, sd=1): # the outline of a hole with the corners that the net has added on its edge: without them light shows between skin and frame
    E = {}; key = lambda p: tuple(np.round(p, 5)); L = [A(p) for p in out[k][sd]]
    for t in part('fuselageskin').T:
        for a, b in ((0, 1), (1, 2), (2, 0)): e = tuple(sorted((key(t[0][a]), key(t[0][b])))); E[e] = E.get(e, 0) + 1
    for p in {v for e, n in E.items() if n == 1 for v in e}:
        p = A(p)
        if min(np.linalg.norm(p - q) for q in L) < .0015: continue
        d = [(np.linalg.norm(p - a - np.clip((p - a) @ (b - a) / max((b - a) @ (b - a), 1e-12), 0, 1) * (b - a)), i) for i, (a, b) in enumerate(zip(L, L[1:] + L[:1]))]; d, i = min(d)
        if d < .009: L.insert(i + 1, p)
    return L
def inward(a, b, c): e = A(b) - A(a); n = unit([-e[2], 0, e[0]]); return n * np.sign(n @ (A(c) - A(a)))
def opening(k, name, wide, deep, frame, wall, near=0, edge='slot', behind='pit'): # near: so far in, the walls beside the way in are part of the frame. edge: the colour of the skin's own thickness; a dark one shows as a dotted dark line round the shut door
    # the edge of an opening: the dark joint, a flat frame, and behind it the walls of a room of its own, which the game shows only while a door is open. Returns its inner outline
    L = rim(k); L = [p for i, p in enumerate(L) if np.linalg.norm(p - L[i - 1]) > .004]; (x0, _, z0), (x1, _, z1) = A(L).min(0), A(L).max(0); in_ = lambda x, z: (lambda q: q[0] - q[1] * .028)(B.on(x, z)); a = [in_(p[0], p[2]) for p in L]; i_ = [in_(min(max(p[0], x0 + wide), x1 - wide), min(max(p[2], z0 + wide), z1 - wide)) for p in L]; c = A(i_).mean(0); m = -Y; o = part('jamb' + k, 40); r = part(name, 40); far = [A([p[0], max(deep, .07 - float(B.on(p[0], p[2])[0][1])), p[2]]) for p in i_]; flat_ = [p for i, p in enumerate(far) if np.linalg.norm(p - far[i - 1]) > 1e-4]; r.poly(flat_, behind, Y)
    for q in range(len(L)):
        w = (q + 1) % len(L); d = c - (L[q] + L[w]) / 2; d = d - m * (d @ m); o.quad([L[q], L[w], a[w], a[q]], None, edge, out=d); o.quad([a[q], a[w], i_[w], i_[q]], None, frame if d[2] < .4 or not near else 'pale', out=Y) if wide else None; side_ = near and abs(unit(d)[0]) > .75; mid_ = [i_[q] - Y * near, i_[w] - Y * near] if side_ else [i_[q], i_[w]]; n4 = [unit(Y + unit(d) * .35)] * 4; r.quad([i_[q], i_[w], mid_[1], mid_[0]], n4, frame) if side_ else None; r.quad([*mid_, far[w], far[q]], n4, wall((i_[q] + i_[w]) / 2, inward(i_[q], i_[w], c))) # these walls take their light as if they looked out of the door: from the side the game would mirror the sky in them
    return i_, far
if STAGE >= 5:
    sill = B.on(4.45, 1.12)[0]; yh = float(sill[1]) + .015; ys = yh + .023; OPEN = 139; lining(part, 'doorL1', 'doorL1in', .045, 'pale', 'slot', plain=True)
    # inside: a warm entry with a cabinet of reddish wood across it, its light top at half the height, a lamp over it, and in the frame the grey bolts that hold the door (52204698776, a photo of the open door from Commons). In the photos it is nearly black, as against the sun. In the game that was a black hole, so its colours are what one sees when one stands before it
    i_, far = opening('L1', 'roomL1', .045, -.60, 'beige', lambda p, d: 'carpet' if d[2] > .6 else 'cream' if d[2] < -.6 else 'wood' if d[0] < -.7 and p[2] < 1.85 else 'cream', near=.13, behind='dim'); r = part('roomL1'); zs = [p[2] for p in far]; lo, hi = min(zs), max(zs); q_ = lambda x0, x1, z0, z1, y, m: r.quad([(x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1)], None, m, out=Y)
    q_(4.17, 4.77, lo, 1.815, -.28, 'wood'); q_(4.17, 4.77, 1.815, 1.85, -.274, 'woodtop'); r.quad([(4.17, -.274, 1.85), (4.77, -.274, 1.85), (4.77, -.62, 1.85), (4.17, -.62, 1.85)], None, 'woodtop', out=Z); [q_(x - .004, x + .004, lo + .06, 1.80, -.277, 'pit') for x in (4.375, 4.575)]; q_(4.17, 4.77, lo, lo + .05, -.276, 'pit') # three doors with dark joints and a dark foot
    zl = max(zs) - .012; r.quad([(4.33, .12, zl), (4.60, .12, zl), (4.60, .30, zl), (4.33, .30, zl)], None, 'lampe', out=-Z)
    for z in (1.50, 1.90, 2.27): # six dark plates for the bolts of the door
        for x, k in ((4.133, 1), (4.772, -1)): y = float(B.on(x, z)[0][1]); e_ = unit(B.on(x, z + .03)[0] - B.on(x, z - .03)[0]); part('jambL1').quad([A([x + .0035 * k, y - v, z]) + e_ * w for v, w in ((.040, -.030), (.095, -.030), (.095, .030), (.040, .030))], None, 'dark', out=X * k)
    M.turn('doorL1', 'door/L1', [(0, 0), (1, OPEN)], (4.0, yh, 1.115), (4.9, yh, 1.115), (4.45, .7, 2.4), Y) # this line lies outside the skin: the lower rear corner of the open door then stays clear of the fairing
    st = part('doorL1steps', 30); bk = lambda P: M.back('doorL1steps', P, door=1); _m = M.matrix('doorL1in', dict(door=1)); q_ = part('doorL1in').points(); q_ = q_ @ _m[:3, :3].T + _m[:3, 3]; q_ = q_[(abs(q_[:, 0] - 4.45) < .42) & (q_[:, 1] > ys + .02)]; q_ = q_[np.argsort(q_[:, 1])]; _y = np.linspace(ys + .06, float(q_[:, 1].max()) - .02, 10); _z = [float(np.max(q_[np.argsort(abs(q_[:, 1] - y))[:4], 2])) for y in _y]; foot = lambda y: float(np.interp(y, _y, _z)) - .012 # where the inside of the open door is
    # one white body with four treads. Its fronts lean outwards at the top; treads and fronts are covered in grey, with a white border at the cheeks. It leaves a gutter on both sides of the door, the wider one in front (c6488d from Commons, 52204698776)
    X0, X1 = 4.250, 4.690; ST = [(.305, .98), (.585, .75), (.855, .54), (1.0, .31)]; ZZ = [(ys + .05, .98)]
    for i, (y, z) in enumerate(ST): ZZ += [(ys + y, z)] + ([(ys + y - .042, ST[i + 1][1])] if i < 3 else [])
    ground_ = [(ys + 1.0, foot(ys + 1.0))] + [(y, foot(y)) for y in np.linspace(ys + .92, ys + .05, 6)]
    for x, k in ((X0, -1), (X1, 1)): V, T_, _ = cdt([], [ZZ + ground_ + ZZ[:1]]); [st.tri([bk((x, *V[v])) for v in t], None, 'white', out=bk((x + k, 1, 1)) - bk((x, 1, 1))) for t in T_ if inside(np.mean([V[v] for v in t], 0), ZZ + ground_)]
    for i, (a, b) in enumerate(zip(ZZ, ZZ[1:] + [(ys + 1.0, foot(ys + 1.0))])):
        u = unit(A([0, b[0] - a[0], b[1] - a[1]])); n_ = A([0, -u[2], u[1]]); P = lambda x, p, e=0, l=0: bk(A([x, *p]) + u * e + n_ * l); o_ = bk(n_) - bk((0, 0, 0)); e_ = .016
        st.quad([P(X0, a), P(X1, a), P(X1, b), P(X0, b)], None, 'white', out=o_)
        if i < 7: st.quad([P(X0 + .024, a, .004, .004), P(X1 - .024, a, .004, .004), P(X1 - .024, b, -e_, .004), P(X0 + .024, b, -e_, .004)], None, 'step' if i % 2 == 0 else 'riser', out=o_)
        if i in (1, 3, 5): c_ = (A(a) + b) / 2; st.quad([bk(A([x, *(A(a) * (1 - v) + A(b) * v)]) + n_ * .008) for x, v in ((4.44, .22), (4.50, .22), (4.50, .30), (4.44, .30))], None, 'pale', out=o_) # a light grip in each front
    tube(st, [bk(p) for p in ((X0 - .012, ys + .60, .395), (X0 - .014, ys + .845, .372), (X0 + .004, ys + .880, .385), (X0 + .010, ys + .872, .455))], .013, 'red', 4) # a red strap at the front end of the lowest step
    print('the inside of the open door under the steps', [(round(float(a), 2), round(b, 2)) for a, b in zip(_y, _z)]) if os.environ.get('SAY') else None
    # on each side a thin rod from the doorway down to the lowest step, and in front a thick rail beside its upper end. While the door is shut they lie slanting in the cabin
    di = A([0, math.cos(math.radians(40)), -math.sin(math.radians(40))]); at_ = lambda s, x: A([x, ys, 1.125]) + di * s; shut = lambda P: M.back('doorL1', P, door=1); F0, T0 = [shut((0, y, z)) for y, z in ((ys + .92, .335), (ys + .05, 1.78))]; g_ = math.degrees(math.atan2(1.22 - F0[2], -.36 - F0[1]) - math.atan2(T0[2] - F0[2], T0[1] - F0[1])); g_ = (g_ + 180) % 360 - 180
    m = M.turn('doorL1railbar', 'door/L1', [(0, abs(g_)), (.55, abs(g_)), (1, 0)], F0, F0 + X, T0, Y); want = unit(A([0, -.36, 1.22]) - F0)
    if unit(m.matrix(0)[:3, :3] @ (T0 - F0)) @ want < .99: m.axis = -m.axis
    for x in (4.150, 4.765):
        rb = part('doorL1railbar', 40); q = lambda y, z, x=x: shut((x, ys + y, z)); tube(rb, [q(.92, .335, 4.205 if x < 4.4 else 4.735), q(.05, 1.78)], .008, 'chrome', 5)
        if x < 4.4: tube(rb, [q(.0, 1.86), q(.05, 1.855), q(.35, 1.575), q(.385, 1.53)], .019, 'chrome', 7) # the thick rail stands on the front side only
    # the baggage door: hinged above on a level line, it stands out under the pod on two dark arms; a sagging net of blue straps hangs out of the black opening
    lining(part, 'doorC1', 'doorC1in', .035, 'black', 'grille', plain=True); i_, far = opening('C1', 'roomC1', 0, .05, 'slot', lambda p, d: 'pit', edge='edge'); hin = B.on(11.02, 2.05)[0]; h0, h1 = [hin + A([x, -.29 * x, 0]) for x in (-.46, .46)] # this line runs along the door's lower edge, or the free edge of the open door would hang lower at the rear
    low_e = B.on(11.0, 1.40)[0]; a_shut = math.degrees(math.atan2(low_e[2] - hin[2], low_e[1] - hin[1])); r_c = np.linalg.norm(low_e - hin); a_open = -math.degrees(math.asin(min(1, .24 / r_c)))
    M.turn('doorC1($|in|arm)', 'door/C1', [(0, 0), (1, a_open - a_shut)], h0, h1, low_e, Y)
    for x in (10.66, 11.38): yh = float(B.on(x, 2.05)[0][1]); tube(part('doorC1arm', 30), [M.back('doorC1arm', p, door=1) for p in ((x, yh - .10, 1.78), (x, yh + .40 * math.cos(math.radians(a_open)), hin[2] + .40 * math.sin(math.radians(a_open)) - .05))], .012, 'dark', 5)
    # the net hangs from a line just inside the lower edge, which climbs to the rear with the body; when the door shuts it is folded up inside
    sill_ = lambda x: B.on(x, 1.365 + (x - 10.70) * .13)[0]; nA, nB = [sill_(x) + [0, -.05, .015] for x in (10.70, 11.34)]; net = part('doorC1net', 30); M.turn('doorC1net', 'door/C1', [(0, 158), (.55, 158), (1, 0)], nA, nB, (nA + nB) / 2 - Z * .4, -Y); pin = lambda P: M.back('doorC1net', P, door=1)
    def strap(L, w=.022): # flat, seen from both sides
        L = A(L); d = unit(np.cross(L[-1] - L[0], Y)) * w / 2
        for a, b in zip(L, L[1:]):
            for s_ in (1, -1): net.quad([pin(p) for p in (a - d + Y * s_ * .002, b - d + Y * s_ * .002, b + d + Y * s_ * .002, a + d + Y * s_ * .002)], None, 'net', out=pin(a + Y * s_) - pin(a))
    ups = [(x, sill_(x) + [0, .022, .02]) for x in np.linspace(10.72, 11.32, 5)]
    for x, e_ in ups: strap([nA + (nB - nA) * (x - 10.70) / .64, e_, (x, e_[1], .90 + (.03 if 10.8 < x < 11.2 else 0))])
    for z, sag in ((1.30, .030), (1.15, .036), (.985, .012)): strap([(x, e_[1] + .003, z + .06 * (x - 10.72) - sag * (1 - ((x - 11.0) / .30) ** 2)) for x, e_ in ups])

# ==== small things
if STAGE >= 6:
    a = part('aerials', 35); top_ = lambda x, y=0: ((x, y, B.z_top(x, abs(y)) if y else B.z_top(x)), (lambda e: unit([B.z_top(x - e) - B.z_top(x + e), 2 * e * y / float(B.half(x)) * 1.2, 2 * e]))(.05)); low_ = lambda x, y=0: ((x, y, B.z_low(x, abs(y))), -Z)
    glass_ = lambda o, p, n, r, h, mat, k=8: lathe(o, [(0, r), (h * .62, r * .80), (h, .002)], p, n, k, mat, exact=True) # a small glass or lamp, three rows round
    def oval(o, p, n, length, width, h, mat='white', flat=.72, tail=0, k=8): # a low round pad: satellite aerials and covers. tail: how much narrower its rear end is
        n = unit(n); f = unit(X - n * (X @ n)); w = np.cross(n, f); T_ = np.linspace(0, 2 * math.pi, k + 1); R = [[A(p) + f * length / 2 * q * math.cos(t) + w * width / 2 * q * math.sin(t) * (1 - tail * (math.cos(t) + 1) / 2) + n * v for t in T_] for q, v in ((1, -.008), (.95, h * .7), (flat, h))]; grid(o, R, A(p) - n * .05, mat, close=True); o.fan(R[-1][:-1], mat, n)
    def flag(o, p, n, foot, h, sweep, plate, wide=.036, thick=.022, mat='white'): # a big blade that leans back, with a flat plate at its end that points to the rear
        blade(o, p, n, foot, h, .62, sweep / h, thick, mat); c = A(p) + unit(n) * h + X * (sweep + foot * .12); box(o, c + X * plate / 2 - X * foot * .25, plate / 2, wide / 2, .006, mat)
    if ROOF == 'posts': [blade(a, A(top_(3.87)[0]) + [0, y, .002], Z, .10, .085, .8, .1, .045) for y in (.036, -.036)]; oval(a, *top_(3.87), .16, .16, .010)
    else: oval(a, *top_(3.89), .29, .15, .024)
    if ROOF == 'fin': blade(a, top_(4.58)[0], Z, .275, .132, .46, 1.12, .028); oval(a, *top_(7.69), .15, .15, .022)
    else: oval(a, *top_(4.52), .13, .13, .022)
    for x in (5.28, 5.49): oval(a, *top_(x), .10, .10, .022, k=7)
    U = np.linspace(0, 1, 9); H_ = [] # the oblong hump of the satellite aerial
    for u in (-1, -.90, -.55, .55, .90, 1) if ROOF in ('pad', 'posts') else (): k = max(0, 1 - abs(u) ** 5) ** (1 / 5); H_.append([(7.535 + .29 * u, .088 * k * math.cos(t), B.z_top(7.535 + .29 * u, .088 * k * abs(math.cos(t))) - .006 + .046 * k * math.sin(t) ** .5) for t in np.linspace(0, math.pi, 8)])
    if H_: grid(a, H_, A([(h[0][0], 0, 2.70) for h in H_]), 'white')
    blade(a, *top_(6.62), .07, .055, .6, .6, .012); flag(a, top_(8.44)[0], Z, .19, .262, .18, .17); tube(a, [A(top_(8.95)[0]) - Z * .01, A(top_(8.95)[0]) + Z * .055], .010, 'pale', 6)
    be = part('beacons'); lathe(be, [(-.006, .050), (.010, .046)], *top_(9.26), 8, 'steel'); glass_(be, *top_(9.26), .040, .040, 'clear') # three clear glasses: before the fin, on the cap, on the ridge under the belly. By day they are nearly white
    for p_, n_ in (((14.3, 0, CAP.z_top(14.3) - .003), Z), low_(7.29)): lathe(be, [(-.006, .050), (.010, .046)], p_, n_, 8, 'steel'); glass_(be, p_, n_, .040, .038, 'clear')
    # under the nose, on the left one behind the other: a small mast, a shallow dome, a long low rail straight on the skin, the big blade; on the right two small ones (c6488d, 505211 from Commons)
    blade(a, *low_(2.13, .30), .05, .06, .7, .5, .012); p_, n_ = B.on(2.38, B.z_low(2.38, .30)); n_ = B.N(2.38, B.under(2.38, .30)); oval(a, B.P(2.38, B.under(2.38, .30)), n_, .38, .15, .034, 'white', .62); p_, n_ = B.P(2.86, B.under(2.86, .30)), B.N(2.86, B.under(2.86, .30)); box(a, p_ + n_ * .018, .19, .012, .032, 'white', [X, np.cross(X, n_), n_], '+z' if n_[2] > 0 else '-z')
    flag(a, *low_(3.73, .25), .21, .235, .20, .16); blade(a, *low_(2.70, -.22), .09, .10, .6, .8, .014); blade(a, *low_(3.80, -.17), .06, .05, .6, .6, .012)
    p_ = A(low_(6.04, .15)[0]); blade(a, p_, -Z, .050, .075, .7, .30, .014); box(a, p_ + [.030, 0, -.078], .050, .010, .006, 'white'); flag(a, *low_(11.90), .13, .165, .14, .08, .018, .016); flag(a, *low_(10.35), .11, .175, .075, .06, .018, .016) # two swept blades under the tail, each with a small foot at its end (51704871228, 54753978593)
    oval(a, *low_(9.315), .43, .29, .007, 'white', .90, k=14)
    for sd in (1, -1): # two small black inlets in front of the wheels, each a hollow with a lip behind it
        q = lambda x, y, h: side(A(low_(x, y)[0]) - Z * h, sd); g = [q(5.205, .160, .003), q(5.275, .137, .003), q(5.275, .183, .003)]; a.tri(g, None, 'black', out=-Z); a.quad([q(5.272, .134, 0), q(5.272, .186, 0), q(5.300, .180, .012), q(5.300, .140, .012)], None, 'pale', out=-Z - X * .3); a.quad([q(5.300, .180, .012), q(5.300, .140, .012), q(5.33, .145, -.002), q(5.33, .175, -.002)], None, 'pale', out=-Z)
    pr = part('probes', 35)
    for sd in (1, -1): # the main probe: a plate in a dark joint, on it a broad flat foot that sweeps forward and goes over into a tapering tube without a step (c6488d from Commons)
        p_, n_ = B.on(2.150, 1.410, sd); f_ = unit(X - n_ * n_[0]); w_ = np.cross(n_, f_); w_ = w_ * np.sign(w_[2])
        for l, h, up_, mat in ((.0625, .046, .002, 'dark'), (.0565, .040, .004, 'dull')): pr.fan([p_ + n_ * up_ + f_ * l * u + w_ * h * v for u, v in ((-1, .5), (-.72, 1), (.72, 1), (1, .5), (1, -.5), (.72, -1), (-.72, -1), (-1, -.5))], mat, n_)
        S_ = [] # rows from the plate outwards: front edge, rear edge, half thickness, how far out, how far down
        for a0, a1, t, l, dn in ((-.050, .050, .020, .000, 0), (-.052, .048, .015, .030, .004), (-.058, .046, .015, .052, .008)): m = p_ + n_ * l - w_ * dn; S_.append([m + f_ * u + w_ * t * v for u, v in ((a0, 0), (a0 * .55, 1), (a1 * .55, 1), (a1, 0), (a1 * .55, -1), (a0 * .55, -1), (a0, 0))])
        grid(pr, S_, [g[0] * .5 + g[3] * .5 for g in S_], 'probe', close=True); e_ = p_ + n_ * .058 - w_ * .009; tube(pr, [e_ + f_ * .052, e_ + f_ * .030, e_ - f_ * .060, e_ - f_ * .170 - w_ * .006, e_ - f_ * .240 - w_ * .012], [.004, .0145, .0155, .0125, .004], 'probe', 6)
    p_, n_ = B.on(1.905, 1.86, 1); lathe(pr, [(-.004, .037), (.007, .036), (.011, .023), (.043, .0135), (.045, .004), (.060, .0025)], p_, n_, 8, 'hubgrey', exact=True) # the sensor for the angle of the air: a grey cone on a round flange with a pin at its end, on the left only (52764209817, 15537899258, 16975666839)
    p_, n_ = B.on(2.175, 1.094, -1); blade(pr, p_, n_, .10, .085, .6, .3, .024, 'steel'); e_ = p_ + n_ * .085; tube(pr, [e_ + [.03, 0, 0], e_ - [.15, 0, .004], e_ - [.20, 0, .008]], [.012, .010, .005], 'probe', 6)
    p_, n_ = B.on(5.80, 1.49); disc(pr, p_ + n_ * .003, .055, n_, 'steel', 12, r0=.043); disc(pr, p_ + n_ * .003, .043, n_, 'grille', 12) # the round grey outlet with its ring
    for sd in (1, -1):
        n = 'LR'[sd < 0]; q = lambda p: side(p, sd)
        for i, (x, y) in enumerate(LAMPS): # a silver bowl in each opening under the front of the belly, and in it two round lamps
            L = out[f'lamp{i}'][sd]; c = A(L).mean(0); m = B.N(x, B.under(x, y)) * [1, sd, 1]; o = part('lampbowls', 60); w_ = [A(p) * .72 + c * .28 - m * .040 for p in L]; o.fan(w_, 'bowl', m)
            for k in range(len(L)): j = (k + 1) % len(L); o.quad([L[k], L[j], w_[j], w_[k]], None, 'bowl', out=c - (A(L[k]) + L[j]) / 2)
            for d in (.041, -.041): disc(o, c - m * .027 + Y * d, .028, m, 'lamp', 8)
        for y, x0 in ((2.785, 8.52), (3.012, 8.56), (5.525, 9.30)): # dark arms of the flaps in the gaps at their ends
            zb = lambda x: float(WING.z(x, y, -1)); slab(part('flapbracket' + n, 30), [q((x, y + .012, zb(x) + h)) for x, h in ((x0, .010), (x0 + .05, -.030), (x0 + .13, -.026), (x0 + .19, .010))], .024, Y * sd, 'gap')
        yv = lambda x: float(fin.half(x, 3.93)); o = part('vorplates', 30); L_ = [q((x, y, 3.930)) for x, y in ((12.985, yv(12.985) + .035), (13.090, .235), (13.150, .27), (13.300, .27), (13.250, yv(13.25) + .035))]; slab(o, [p + Z * .010 for p in L_], .020, Z, 'white'); blade(o, q((13.105, yv(13.105), 3.930)), Y * sd, .13, .075, .8, .3, .040, 'white') # a plate on each side of the fin that stands on a foot
        G = []; at_ = lambda x, z, l: q((x, float(fin.half(x, z)) + l, z)) # the scoop on the long ridge before the fin: an upright opening with a pale lip that looks forward, and behind it a hump that runs out in a point (15537899258, 51317168671)
        for x, h, l in ((11.370, .072, .032), (11.420, .070, .034), (11.490, .050, .025), (11.555, .025, .013)): G.append([at_(x, 2.930 + h * v, l * u - .002) for v, u in ((-1, 0), (-.90, .70), (-.62, 1), (.62, 1), (.90, .70), (1, 0))])
        o = part('scoops', 40); G.append([at_(11.612, 2.930, 0)] * 6); grid(o, G, [q((g[2][0], 0, 2.930)) for g in G], 'white'); o.fan([p + X * .010 for p in G[0]], 'inlet', -X); c = A(G[0]).mean(0)
        for b, e in zip(G[0], G[0][1:]): o.quad([b, e, c + (e - c) * .84 + X * .004, c + (b - c) * .84 + X * .004], None, 'pale', out=-X)
        w_ = part('wicks', 20); wk = lambda p, b=(1, 0, 0), o=w_: tube(o, [A(p) - unit(A(b)) * .01, A(p) + unit(A(b)) * .11], .0028, 'wick', 3, caps=False)
        for y in (6.96, 7.14, 7.31): wk(q(WING.P(WING.at(1, y), 1., 1)))
        for z in (1.85, 2.03): wk(q(WING.P(WING.at(1, z, 2), 1., 1)), (1, 0, .12))
        for y in (2.25, 2.62, 2.86): wk(q(TAIL.P(TAIL.at(1, y), 1., 1)), o=part('geardoorElev' + n))
        C_ = (.115, .045, .010, 0); g_ = A([[WING.P(WING.at(0, y), c * w, t) for t, c in [(1, c) for c in C_] + [(-1, c) for c in C_[-2::-1]]] for y, w in ((7.565, .10), (7.585, .65), (7.62, 1), (7.66, 1), (7.70, .85), (7.726, .50), (7.745, .08))]); m_ = (g_[:, 0] + g_[:, -1]) / 2; N_ = directions(g_, m_)[0][2]; grid(part('tiplamp', 40), side(g_ + N_ * .008, sd), side(m_, sd), 'bowl', exact=True) # a pointed oval glass, level with the skin, a bright hollow behind it and the coloured lamp at its inner end (51607319538, 52765239903, 54753978593)
        g_ = A([[WING.P(WING.at(0, TIPLAMP + y), c * w, t) for t, c in ((1, .036), (1, .010), (1, 0), (-1, .010), (-1, .036))] for y, w in ((-.024, .45), (-.012, 1), (.012, 1), (.024, .45))]); m_ = (g_[:, 0] + g_[:, -1]) / 2; N_ = directions(g_, m_)[0][2]; grid(part('tipbulbs', 40), side(g_ + N_ * .0105, sd), side(m_, sd), 'green' if sd < 0 else 'red', exact=True) # the coloured lamp fills the inner end of the glass and stands no more than a hair out of it
        p_ = A([BOOM[2], BOOM[0], BOOM[3]]); tube(part('tipbulbs'), [q((BOOM[1], BOOM[0], BOOM[3] - .012)), q(p_)], [.006, .022], 'white', 6, caps=False); glass_(part('tipbulbs'), q(p_ - [.004, 0, 0]), (1, 0, 0), .0205, .034, 'lamp', 6) # a thin spindle under the rear edge where the aileron ends, with the white lamp as its end (e300med-186, e300med-188, 54753978593)
        blade(part('drains', 30), q((10.10, 1.455, float(pod(POD).bottom(10.10)))), -Z, .085, .060, .8, .35, .022, 'white'); box(part('drains', 30), q((10.13, 1.455, float(pod(POD).bottom(10.13)) - .062)), .034, .013, .005, 'white') # the one drain under the engine, a short stub with a foot
    for z in (4.12, 4.30): wk((float(fin.BACK(z)), 0, z))
    dome(part('drains', 30), (12.255, 0, float(B.z_low(12.255, 0)) + .008), (0, 0, -1), .024, .045, 'white', 6) # the small white knob under the front end of the tail cone
M.place('visor', 165)
LAYOUT = dict(body=82) # dots a metre round the body, where the stripes of the operators run
for sd in (1, -1): # the places of the swept surfaces lean, so that the lines before flaps, ailerons, elevators and rudder run straight along the picture
    n = 'LR'[sd < 0]
    for S_, nm, line_ in ((WING, 'wing', [(0, 0), (2.77, 0), (3.05, .05), (4.82, .627), (7.40, 1.63), (7.82, 1.80)]), (TAIL, 'tail', [(0, 0), (3, 1.104)])):
        lean = [(float(q_), float(np.interp(r_[1], *zip(*line_)) + (.5 * (r_[2] - 1.5) if nm == 'wing' and r_[2] > 1.5 else 0))) for q_, r_ in zip(S_.s, S_.R)]
        for top, k in (('t', sd), ('b', -sd)): M.place(f'{nm}{n}{top}', shear=('b', [(q_ * k, h_) for q_, h_ in lean]))
        if nm == 'wing': [M.place(f'tip{n}{top}', 110, shear=('b', [(q_ * k, h_) for q_, h_ in lean])) for top, k in (('t', sd), ('b', -sd))]
    M.place('fin' + n, shear=('a', [(0, 0), (9, -.542 * 9 * sd)]))
M.info.update(windows=WINS[1], windows_right=WINS[-1], len=LEN, span=SPAN)
def boxes_(*K): return [[int(q['x']) - 3, int(q['y']) - 3, int(q['x'] + (q['a1'] - q['a0']) * q['ka']) + 4, int(q['y'] + (q['b1'] - q['b0']) * q['kb']) + 4] if 'a0' in q else [int(q['x']) - 4, int(q['y']) - 4, int(q['x']) + 36, int(q['y']) + 68] for q in (M.sheet[k] for k in K)] # places in the picture that stay as they are painted, up to their edges (see bake.py)
def seam_(): # the joint between the two doors of the nose wheel runs along the edge of the body's place
    R = []
    for n, sd in (('L', 1), ('R', -1)): u = M.pixel('body' + n, A([S.uv(sd, x, -HP) for x in (.42, 1.77)])); R.append([int(u[:, 0].min()), int(u[:, 1].min()) - 2, int(u[:, 0].max()) + 1, int(u[:, 1].max()) + 3])
    return R
if __name__ == '__main__':
    M.layout(**LAYOUT); M.write(ROOT); S.far(M, ROOT, inside=lambda p: 'visor' if p[0] < 3.35 and p[2] > 1.9 else None)
    import json; F_ = {} # the door's own seal is paint in the lighter shapes: fardoors.mjs gives its corners their place in the body's picture
    for P_, N_, mat_, pl_, Q_ in M.part['doorL1'].T:
        if pl_ and pl_.startswith('doorseal'):
            for p_, q_ in zip(P_, M.pixel('bodyL', A([S.uv(1, float(p_[0]), math.atan2(p_[2] - float(B.centre(p_[0])), p_[1])) for p_ in P_]))): F_[tuple(round(float(c), 4) for c in p_)] = [round(float(q_[0]) / 2048, 6), round(float(q_[1]) / 1024, 6)]
    json.dump([[*k, *v] for k, v in F_.items()], open(f'{ROOT}/xml/{T}_fardoors.json', 'w')); print('corners of the door seal for the lighter shapes', len(F_))
    M.config(ROOT, {'L1': ('stairs', 7, dict(room=0, own=['railbar'])), 'C1': ('cargo', 5, dict(room=0, own=['net']))}, (LEN, SPAN), halfwidth=.9, farglass=None, copyright='Drawn new for this game, GPL-2.0. See the credits.', showUp='(?i)geardoor|wheel[LR]', room='^room', whitest=244, ramps=[f'{T}m.png', boxes_(*[k for k in M.sheet if k[0] == '~'])], whole=boxes_('sealbellyL', 'sealbellyR', 'doorsealL') + seam_())
