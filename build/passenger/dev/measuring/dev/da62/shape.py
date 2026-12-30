# shape.py: the Diamond DA62. The outlines of body, wing, engine housings, windows and doors come from da62.ac by Bea Wolf (D-ECHO) (FlightGear, GPL 2 or later), cut across at many places and laid as smooth curves; length, span, height, track, wheelbase, tyres and propeller from the maker's flight manual and the European type certificate; everything else is drawn new and looked at beside photos.
# x metres behind the nose tip, y metres to the left, z metres above the ground.
import sys, os; HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(HERE + '/../..'); T = os.path.basename(HERE); sys.path.insert(0, ROOT + '/kit')
import math, numpy as np
from core import *; from loft import *; from skin import *; from surface import *; from engine import *; from gear import *; from small import *; from model import *; from more import *
M = Model(T, dict(exhaust=(.60, .595, .575))); part = M.part; LEN, SPAN, HEIGHT = 9.17, 14.57, 2.82
NOSE, ENG = .10, .05
def mp(x): return float(np.interp(x, [0, 1.90, 5.0, 9.17], [0, 1.90 - NOSE, 5.0 - NOSE, 9.17])) # seen in a photo with everything else in its place, the source's nose is 10 cm too long before the windscreen and its tail as much too short behind the cabin
def xm(x): return mp(x * 9.17 / 9.083) # the source is 9 cm too short
def xe(x): x = xm(x); return x - ENG * float(np.clip((4.3 - x) / 2.0, 0, 1)) # the engines lie 5 cm farther forward
def tab(t): return [(xm(float(p.split(':')[0])), float(p.split(':')[1])) for p in t.split()]
def tabe(t): return [(xe(float(p.split(':')[0])), float(p.split(':')[1])) for p in t.split()]
def tx(L): return [(xm(x), z) for x, z in L] # places of the source, seen from the side
# what the photo says beside the source: the nose lies higher, the roof is fuller, the sides behind the cabin slimmer
def more(L, *k): return [(x, z + float(np.interp(x, *zip(*k)))) for x, z in L]

# ==== the body
B = Loft(top=more(tab('0:1.218 .03:1.263 .08:1.300 .15:1.336 .3:1.398 .5:1.460 .75:1.520 1:1.578 1.25:1.632 1.5:1.681 1.75:1.724 1.98:1.764 2.12:1.828 2.3:1.939 2.5:2.052 2.7:2.133 2.9:2.180 3.1:2.200 3.35:2.211 3.6:2.213 4:2.198 4.4:2.148 4.8:2.071 5.2:1.976 5.6:1.880 6:1.790 6.4:1.712 6.8:1.648 7.2:1.594 7.6:1.550 8:1.512 8.32:1.485'), (0, .035), (.3, .028), (.6, .040), (1.0, .050), (1.5, .052), (1.8, .03), (2.1, 0), (2.5, 0), (2.75, .02), (2.9, .042), (3.2, .045), (3.6, .040), (4.0, .012), (4.4, -.02), (4.8, -.015), (5.2, 0)),
         bottom=more(tab('0:1.218 .03:1.173 .08:1.153 .15:1.137 .3:1.108 .5:1.078 .75:1.051 1:1.028 1.25:1.007 1.5:.988 1.75:.966 2:.944 2.3:.918 2.7:.902 3:.899 3.3:.906 3.6:.916 4:.931 4.4:.954 4.8:.990 5.2:1.041 5.6:1.092 6:1.142 6.4:1.188 6.8:1.230 7.2:1.268 7.6:1.303 8:1.336 8.32:1.360'), (0, .045), (.6, .045), (1.0, .040), (1.6, .032), (2.2, .034), (2.8, .020), (3.1, 0)),
         half=more(tab('0:0 .01:.054 .03:.105 .08:.171 .15:.224 .3:.296 .5:.361 .75:.423 1:.473 1.25:.511 1.5:.541 1.75:.568 2:.592 2.3:.616 2.5:.630 2.7:.643 3.1:.661 3.6:.674 4:.671 4.4:.644 4.8:.571 5.2:.468 5.6:.374 6:.295 6.4:.230 6.8:.181 7.2:.142 7.6:.108 8:.074 8.32:.045'), (.02, 0), (.15, -.013), (.4, -.018), (.8, -.010), (1.1, 0), (3.9, 0), (4.3, -.020), (4.7, -.015), (5.1, 0)),
         widest=more(tab('0:1.218 .3:1.246 .75:1.275 1.25:1.312 1.75:1.318 2.15:1.300 2.5:1.340 2.9:1.40 3.3:1.43 3.6:1.47 4:1.49 4.4:1.50 5.2:1.461 6:1.438 6.8:1.42 8.32:1.42'), (0, .045), (.6, .04), (1.2, .02), (2.0, 0)),
         up=tab('0:2.3 .08:2.8 .3:3.05 .5:3.1 .75:2.93 1.25:2.65 1.75:2.60 2.15:2.72 2.5:2.88 2.9:3.1 3.3:3.05 3.6:2.9 4:2.84 4.8:2.8 5.6:2.68 6.4:2.5 8.32:2.3'), low=tab('0:2.3 .08:2.7 .3:2.96 .75:3.13 1.25:3.3 1.75:3.9 2.3:4.25 2.9:4.7 3.6:4.9 4.4:4.8 5.2:4.3 6:4.1 6.8:3.6 8.32:3'), round0=True)

# ==== the engine housings: a smooth box round the engine, whose top falls towards the wing's rear edge and ends in a blunt tail behind it. Both carry the same engine, so the lower cowling is the same on both (a round bulge on the aircraft's right, a flat one low on the left); the upper one is mirrored: a deep scoop outside, a bulge inside
EY = 1.7255; HX, EZ = xe(1.933), 1.3585 # the middle of the propeller's hub
NAC = [(1.943, 1.739, 1.470, 1.225, .125), (1.95, 1.742, 1.539, 1.060, .201), (1.97, 1.747, 1.555, .918, .246), (2.0, 1.750, 1.569, .871, .281), (2.05, 1.748, 1.583, .843, .322), (2.1, 1.743, 1.592, .825, .355), (2.15, 1.736, 1.598, .814, .377), (2.25, 1.725, 1.605, .800, .400), (2.35, 1.716, 1.608, .794, .408), (2.5, 1.706, 1.603, .799, .403), (2.6, 1.703, 1.594, .808, .388), (2.8, 1.695, 1.568, .836, .346), (3.0, 1.692, 1.536, .867, .311), (3.2, 1.688, 1.501, .901, .296), (3.4, 1.682, 1.465, .937, .297), (3.6, 1.675, 1.430, .975, .306), (3.8, 1.671, 1.393, 1.015, .314), (4.0, 1.671, 1.354, 1.054, .314), (4.2, 1.670, 1.304, 1.076, .302), (4.4, 1.670, 1.253, 1.083, .272), (4.6, 1.672, 1.202, 1.093, .230), (4.67, 1.672, 1.180, 1.104, .200), (4.71, 1.672, 1.166, 1.115, .178), (4.732, 1.672, 1.141, 1.140, .02)]
ncol = lambda k: [(xe(r[0]), r[k]) for r in NAC]; POD_Y = curve(ncol(1))
POD = Loft(ncol(2), ncol(3), ncol(4), widest=tabe('1.943:1.35 1.95:1.31 1.97:1.215 2:1.19 2.1:1.172 2.4:1.163 2.8:1.170 3.2:1.186 3.6:1.200 4:1.204 4.2:1.19 4.4:1.168 4.67:1.142'), up=tabe('1.943:2.1 1.95:2.3 1.97:2.8 2.6:2.83 3:3.03 3.4:3.55 3.8:4.05 4.2:4.37 4.67:4.8'), low=tabe('1.943:2.1 1.95:2.35 1.97:3.05 2.6:3.06 3:3.28 3.4:3.8 3.8:4.16 4.2:4.37 4.67:4.9'), round1=True)
sm = lambda v: (lambda q: q * q * (3 - 2 * q))(np.clip(v, 0, 1)); bell = lambda v, m, s: np.exp(-((v - m) / s) ** 2)
def swell(x, t, h, g): # how much the skin stands out (m) at x and direction t (degrees) on the aircraft's left (h=1) or right side of the housing on the left (g=1) or right wing
    low = .022 * bell(x, 1.99, .10) * bell(t, -26, 13) if h > 0 else .030 * bell(x, 1.95, .11) * bell(t, 4, 15) - .012 * bell(t, 17, 4) * bell(x, 2.0, .15)
    return low + (.055 * sm((x - 1.98) / .17) * sm((3.05 - x) / .85) * sm((t + 16) / 31) * sm((86 - t) / 30) if h == g else .045 * sm((x - 1.90) / .22) * sm((3.0 - x) / .8) * sm((t - 2) / 30) * sm((88 - t) / 30))
def lean(x, z): return .125 * sm((1.24 - z) / .42) * np.clip(1 - (x - 1.80) / 1.1, 0, 1) # the chin leans back: seen from the side its mouth lies 12 cm behind the propeller's ring
def pod(x, t, h, g): # a place on the finished skin
    c = POD.centre(x); r = POD.r(x, t) + swell(x, np.degrees(t), h, g); y, z = r * np.cos(t), c + r * np.sin(t); return np.stack([x + lean(x, z), h * y, z], -1)
def podN(x, t, h, g):
    e = 2e-3; a, b = np.clip(x - e, POD.x0 + 1e-4, None), np.clip(x + e, None, POD.x1 - 1e-4); u, v = np.clip(t - .01, -HP, HP), np.clip(t + .01, -HP, HP); return unit(np.cross(pod(x, v, h, g) - pod(x, u, h, g), pod(b, t, h, g) - pod(a, t, h, g)) * h)
def warp(P, g, sink=None): # places of the plain housing (y = 0 in its middle) on the finished one
    P = A(P); h = np.where(P[:, 1].mean() >= 0, 1, -1); c = POD.centre(P[:, 0]); t = np.arctan2(P[:, 2] - c, np.abs(P[:, 1])); x = np.clip(P[:, 0], POD.x0 + 1e-5, POD.x1 - 1e-5); Q = pod(x, t, h, g); N = podN(x, t, h, g)
    return (Q, N) if sink is None else (Q + sink(x) * [1, h, 1], None)

# ==== wing with its winglets, tailplane with its bent tips, fin
def rw(y, xf, zf, xb, zb, t): return (xm(xf), y, zf, xm(xb), y, zb, t)
WING = Surface([(xm(2.80), .20, 1.075, xm(4.22), .20, 1.060, .085), (xm(2.70), .55, 1.030, xm(4.36), .55, 1.020, .125), rw(.85, 2.721, 1.012, 4.351, 1.018, .150), rw(1.70, 2.883, 1.104, 4.262, 1.077, .149), rw(2.05, 2.951, 1.142, 4.217, 1.117, .153), rw(6.46, 2.997, 1.527, 3.901, 1.508, .151), rw(6.57, 3.012, 1.543, 3.900, 1.526, .150), rw(6.66, 3.075, 1.566, 3.902, 1.549, .150), rw(6.76, 3.215, 1.605, 3.905, 1.590, .150), rw(6.88, 3.360, 1.665, 3.911, 1.652, .150), rw(7.02, 3.477, 1.736, 3.922, 1.726, .148), rw(7.14, 3.561, 1.785, 3.925, 1.777, .14), rw(7.23, 3.625, 1.811, 3.890, 1.806, .13), rw(7.285, 3.690, 1.822, 3.845, 1.820, .10)], kind='round')
FLAPS = ((2.13, 4.80, .772),) # from y to y, and where its front edge lies
TAIL = Surface([rw(0, 8.036, 2.752, 9.083, 2.778, .114), rw(1.42, 8.378, 2.736, 9.007, 2.755, .107), rw(1.52, 8.408, 2.732, 9.000, 2.751, .107), rw(1.60, 8.464, 2.719, 8.973, 2.736, .11), rw(1.70, 8.552, 2.693, 8.927, 2.706, .115), rw(1.79, 8.632, 2.667, 8.885, 2.676, .114), rw(1.835, 8.690, 2.654, 8.830, 2.659, .10)], kind='round')
# the fin: from the keel under the tail to the tailplane: (height, front, back, thickness)
FINR = [(1.005, 8.04, 8.14, .10), (1.03, 7.86, 8.32, .075), (1.10, 7.33, 8.70, .055), (1.165, 6.98, 8.975, .055), (1.30, 7.05, 8.978, .066), (1.50, 7.15, 8.978, .080), (1.70, 7.36, 8.978, .098), (1.82, 7.52, 8.978, .110), (1.95, 7.645, 8.990, .118), (2.10, 7.752, 9.012, .124), (2.40, 7.955, 9.052, .130), (2.60, 8.090, 9.030, .135), (2.76, 8.160, 8.990, .135)]
FIN = Surface([(xm(a), 0, z, xm(b), 0, z, t) for z, a, b, t in FINR], up=Y, soft=True, kind='round')

# ==== the skin of the body with all that is cut into it, laid out from the photo. The first cut that covers a place has it
S = Skin(B, n=18, tol=.0035); zy = B.zy; ov = lambda x, y: (x, B.over(x, y))
WS = [(2.070, HP), ov(2.068, .17), ov(2.085, .32), ov(2.13, .42), *zy([(2.205, 1.795), (2.27, 1.745), (2.35, 1.705), (2.415, 1.690), (2.452, 1.705), (2.468, 1.752), (2.500, 1.853), (2.530, 1.945), (2.548, 2.005)]), ov(2.575, .37), ov(2.605, .27), ov(2.625, .16), (2.632, HP)] # the windscreen, one bent pane from side to side, given as its left half
P1 = zy([(2.622, 1.625), (2.632, 1.592), (2.668, 1.578), (2.90, 1.583), (3.14, 1.589), (3.205, 1.603), (3.25, 1.640), (3.285, 1.715), (3.312, 1.80), (3.338, 1.92), (3.350, 2.02), (3.345, 2.085), (3.315, 2.122), (3.24, 2.142), (3.05, 2.152), (2.86, 2.146), (2.775, 2.128), (2.725, 2.092), (2.690, 2.02), (2.670, 1.94), (2.640, 1.80), (2.625, 1.70)])
P2 = zy([(3.500, 1.66), (3.507, 1.615), (3.545, 1.598), (3.70, 1.598), (3.90, 1.604), (4.05, 1.620), (4.16, 1.655), (4.235, 1.715), (4.29, 1.80), (4.345, 1.90), (4.378, 1.965), (4.375, 2.005), (4.340, 2.030), (4.20, 2.066), (3.98, 2.110), (3.76, 2.140), (3.60, 2.148), (3.545, 2.132), (3.523, 2.09), (3.517, 2.02), (3.505, 1.88), (3.498, 1.74)])
P3 = zy(tx([(4.745, 1.70), (4.765, 1.675), (4.83, 1.672), (4.93, 1.683), (5.02, 1.70), (5.06, 1.725), (5.105, 1.77), (5.128, 1.805), (5.12, 1.835), (5.08, 1.86), (4.98, 1.893), (4.84, 1.930), (4.765, 1.945), (4.738, 1.93), (4.732, 1.89), (4.738, 1.80)]))
VENT = [(2.825 + .125 * math.cos(a), 1.727 + .085 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 18, endpoint=False)] # the small window in the front pane that opens
S.cut('windscreen', WS, look='glass', step=.10)
FRONTDOOR = [*zy([(2.60, 1.33), (3.15, 1.33), (3.26, 1.35), (3.34, 1.41), (3.39, 1.53), (3.415, 1.70), (3.425, 1.90)]), ov(3.43, .50), ov(3.42, .18), ov(3.36, .115), ov(2.86, .115), ov(2.72, .16), ov(2.665, .30), *zy([(2.625, 1.98), (2.59, 1.83), (2.565, 1.66), (2.54, 1.52)])]
REARDOOR = [*zy(tx([(3.555, 1.42), (3.585, 1.385), (3.72, 1.392), (4.10, 1.438), (4.35, 1.478), (4.47, 1.525), (4.55, 1.61), (4.588, 1.74), (4.590, 1.90), (4.565, 2.00)])), ov(xm(4.51), .40), ov(xm(4.42), .16), ov(xm(4.36), .075), ov(xm(3.63), .075), ov(xm(3.565), .12), *zy(tx([(3.555, 1.95), (3.550, 1.70)]))]
S.cut('pane1', P1, look='glass', step=.10); S.cut('door2', P2, 'doorL1', 'glass', sides=(1,), step=.10); S.cut('pane2', P2, look='glass', sides=(-1,), step=.10); S.cut('pane3', P3, look='glass', step=.10)
S.cut('L1', REARDOOR, 'doorL1', sides=(1,), step=.16); S.line(FRONTDOOR + FRONTDOOR[:1])
# baggage doors on both sides of the nose, hinged beside the middle line. The left one opens in the game
NOSEDOOR = [ov(.755, .07), ov(.665, .16), *zy([(.585, 1.470), (.550, 1.372), (.568, 1.305), (.635, 1.278), (.88, 1.272), (1.115, 1.268), (1.190, 1.300), (1.235, 1.428), (1.285, 1.548)]), ov(1.375, .33), ov(1.445, .16), ov(1.455, .07)]
S.cut('C1', NOSEDOOR, 'doorC1', sides=(1,), step=.14); S.line(NOSEDOOR + NOSEDOOR[:1], sides=(-1,))
NB = lambda x: B.under(x, .118); NOSEBAY = [(.55, -HP), (.55, NB(.55)), (1.91, NB(1.91)), (1.91, -HP)]; S.cut('nosebay', NOSEBAY, 'geardoorF*')
S.root(WING, 'root wing')
out = S.build(part)
lining(part, 'doorL1', 'doorL1in', .035); jamb(part, out['L1'][1], 'jambL1', .05); lining(part, 'doorC1', 'doorC1in', .025, 'pale'); jamb(part, out['C1'][1], 'jambC1', .05, 'pale')
for n in 'LR': lining(part, 'geardoorF' + n, f'geardoorF{n}in', .014, 'pale', 'rubber')

# ==== wing, tail, fin
for sd in (1, -1):
    n = 'LR'[sd < 0]; WING.build(part, 'wings', (f'wing{n}t', f'wing{n}b'), sd, body=B, cols=(.0, .012, .04, .10, .20, .34, .52, .72, .87, 1.), edge='0:.060 3:.055 6.4:.045 7.3:.03', edge_look='metal', edge_to=(WING.at(0, .95), WING.at(0, 6.40)))
    TAIL.build(part, 'tailplane', (f'tail{n}t', f'tail{n}b'), sd, cols=(0, .015, .06, .16, .38, .68, 1), edge=.05, edge_look='metal', edge_to=(TAIL.at(0, .10), TAIL.at(0, 1.40)))
FIN.build(part, 'fin', ('finL', 'finR'), 1, cols=(0, .015, .06, .16, .38, .70, 1), tip='flat', step=.22)
dorsal(part, FIN, B, [(xm(x), z) for x, z in ((6.05, 1.775), (6.5, 1.742), (6.9, 1.722), (7.2, 1.725), (7.4, 1.77), (7.62, 1.89))], [(xm(x), w) for x, w in ((6.05, .012), (6.5, .055), (7.0, .075), (7.4, .078), (7.62, .070))])

# ==== engine housings: a plain skin round y = 0 with its openings, then pressed into its real form, then put on both sides
py_ = POD.zy; un = lambda x, y: (x, POD.under(x, y))
MOUTH = [(1.915, -HP), un(1.912, .10), un(1.903, .16), *py_([(1.888, .905), (1.868, .940), (1.850, .972)]), un(1.838, .15), un(1.834, .08), *[(x, -HP) for x in (1.833, 1.840, 1.848, 1.857, 1.867, 1.878, 1.890, 1.903)]] # the points on the middle line keep it straight there
CHINP = [*[(x, -HP) for x in (1.8335, 1.830, 1.827, 1.824, 1.8215)], un(1.8215, .10), un(1.8245, .128), un(1.8285, .150), un(1.8335, .175), un(1.8345, .10)] # the recessed panel between propeller and mouth
def spline(L, n): # a smooth closed line through some places
    from scipy.interpolate import CubicSpline; Q = A(L + L[:1]); d = np.r_[0, np.cumsum(np.hypot(np.diff(Q[:, 0]) / .3, np.diff(Q[:, 1]) / 40) ** .5)]; f = CubicSpline(d, Q, bc_type='periodic'); return [tuple(v) for v in f(np.linspace(0, d[-1], n, endpoint=False))]
SCOOPL = [(x, math.radians(t)) for x, t in spline([(1.875, 41), (1.895, 50), (1.94, 55), (2.04, 55.5), (2.12, 55), (2.155, 51), (2.165, 40), (2.165, 28), (2.150, 20), (2.10, 16.5), (2.00, 16), (1.93, 19), (1.89, 28)], 30)]
def finer(T, g, off=.004, bend=22): # halves the edges whose middle lies off the pressed skin, or whose light turns too far, until the bulges are round. An edge is judged by its two ends alone, so both triangles beside it agree
    k = lambda p: tuple(np.round(p, 6))
    for _ in range(2):
        E = {}; new = []; done = 0
        for P, N, m, pl, uv_ in T:
            if 1.85 < P[:, 0].max() and P[:, 0].min() < 3.0:
                for i in range(3):
                    e = tuple(sorted((k(P[i]), k(P[(i + 1) % 3]))))
                    if e not in E: E[e] = (P[i], P[(i + 1) % 3], 1 if P[:, 1].mean() >= 0 else -1)
        if E:
            K = list(E); a, b, h = A([E[e][0] for e in K]), A([E[e][1] for e in K]), A([E[e][2] for e in K])
            def at_(Q): c = POD.centre(Q[:, 0]); x = np.clip(Q[:, 0], POD.x0 + 1e-5, POD.x1 - 1e-5); t = np.arctan2(Q[:, 2] - c, np.abs(Q[:, 1])); r = np.empty_like(Q); n = np.empty_like(Q); [(r.__setitem__(h == s, pod(x[h == s], t[h == s], s, g)), n.__setitem__(h == s, podN(x[h == s], t[h == s], s, g))) for s in (1, -1) if (h == s).any()]; return r, n
            (ra, na), (rb, nb), (rm, _) = at_(a), at_(b), at_((a + b) / 2); bad = (np.linalg.norm(rm - (ra + rb) / 2, axis=1) > off) | (((na * nb).sum(1) < math.cos(math.radians(bend))) & (np.linalg.norm(ra - rb, axis=1) > .09) & (np.minimum(a[:, 0], b[:, 0]) > 1.90)); cut = {e for e, q in zip(K, bad) if q}
        for t in T:
            P, N, m, pl, uv_ = t; s_ = [tuple(sorted((k(P[i]), k(P[(i + 1) % 3])))) in cut for i in range(3)]; n = sum(s_)
            if not n: new.append(t); continue
            r = s_.index(True) if n == 1 else (s_.index(False) + 1) % 3 if n == 2 else 0; o = [r, (r + 1) % 3, (r + 2) % 3]; P, u = P[o], uv_[o]; W = A([[1, 0, 0], [0, 1, 0], [0, 0, 1], [.5, .5, 0], [0, .5, .5], [.5, 0, .5]]); done += 1
            for q in {1: ((0, 3, 2), (3, 1, 2)), 2: ((0, 3, 2), (3, 1, 4), (3, 4, 2)), 3: ((0, 3, 5), (3, 1, 4), (5, 4, 2), (3, 4, 5))}[n]: w = W[list(q)]; new.append((w @ P, None if N is None else w @ N[o], m, pl, w @ u))
        T = new
        if not done: break
    return T
def housing(g): # g: 1 the one on the left wing, -1 on the right
    nac = Parts(); NS = Skin(POD, n=18, tol=.0042, step=.45)
    NS.cut('mouth', MOUTH, 'mouth', 'dark', step=.04); NS.cut('scoop', SCOOPL, 'scoop', 'dark', sides=(g,), step=.05); NS.cut('chin', CHINP, 'chin', 'pale', step=.04)
    for x in (1.97, 2.25): NS.line([(x, math.radians(t)) for t in np.linspace(-88, 88, 25)])
    NS.build(nac, 'nacelle', place='nac'); sunk = {'mouth': lambda x: A([.10, 0, 0]) + 0 * x[:, None], 'scoop': lambda x: .125 * sm((x - 1.87) / .24)[:, None] * A([.55, -.80, -.15])} # how far the floor of an opening lies behind the skin
    for k in list(nac):
        p = nac[k]; p.T = finer(p.T, g) if k in ('nacelle', 'chinL', 'chinR') else p.T; s_ = next((f for q, f in sunk.items() if k.startswith(q)), None); new = []
        for P, N, mat, place, uv_ in p.T: Q, N_ = warp(P, g, s_); new.append((Q, N_, mat, place, uv_))
        p.T = new
    edge_ = {k: A([POD.P(np.clip(x, POD.x0 + 1e-4, None), t) for x, t in NS.F.dense(L, .04 if k == 'mouth' else .05)]) for k, L in (('mouth', MOUTH), ('scoop', SCOOPL))}
    for h in (1, -1):
        for k in ('mouth', 'scoop'):
            if k == 'scoop' and h != g: continue
            E = edge_[k] * [1, h, 1]; E[:, 1] += h * 1e-7; Eo, Ei = warp(E, g)[0], warp(E, g, sunk[k])[0]; w = nac(k + 'wall', 40); c = Ei.mean(0)
            for i in range(len(E)):
                j = (i + 1) % len(E)
                if k == 'mouth' and abs(E[i, 1]) + abs(E[j, 1]) < 6e-3: continue
                w.quad([Eo[i], Eo[j], Ei[j], Ei[i]], None, 'dark', out=c - (Eo[i] + Eo[j]) / 2)
            if k == 'mouth': tube(nac('lip', 50), [q - [.004, 0, .001] for q in Eo[:next(i for i, q in enumerate(Eo) if q[2] > .95)]], .0065, 'pale', 5) # its lower lip shines
            else: tube(nac('lip', 50), list(Eo) + [Eo[0]], .006, 'white', 4, caps=False)
            if k == 'mouth': [tube(nac('grille', 30), [(1.99 + .4 * (z - .87), .20 * h, z), (1.99 + .4 * (z - .87), 0, z)], .004, 'bay', 3) for z in (.895, .925)]
    def at_top(x, t, h): t = math.radians(t); return pod(A([x]), A([t]), h, g)[0], podN(A([x]), A([t]), h, g)[0]
    q_ = nac('nacsmall', 30); p, n_ = at_top(2.70, 60, -g); pad(q_, p, n_, .16, .10, .022, top=.6); disc(q_, p + A([.082, 0, .006]), .02, X, 'dark', 6) # the way out of the cooling air, on top
    p, n_ = at_top(2.24, -62, -1); tube(q_, [p + A([-.05, 0, .03]), p + A([.02, 0, -.018]), p + A([.09, 0, -.030])], .034, 'exhaust', 9, caps=False); disc(q_, p + A([.07, 0, -.027]), .034, X, 'dark', 9) # the exhaust: out of the lower cowling, says the flight manual
    for x in (2.45, 3.4): p, n_ = at_top(x, -88, 1); blade(q_, p, -Z, .05, .04, .6, .4, .008)
    R = [(-.4185, .0006), (-.416, .006), (-.405, .022), (-.36, .055), (-.29, .092), (-.20, .128), (-.10, .156), (-.03, .168), (.0, .170), (.012, .166)]; lk, pl, uv = looks('metal'); lathe(nac('spinner', 50), R, (HX, 0, EZ), X, 20, lk, exact=True, place=pl, uv=uv)
    return nac, NS
for sd in (1, -1):
    n = 'LR'[sd < 0]; nac, NS = housing(sd)
    for k, p in nac.items():
        o = part(k + n, p.crease)
        for P, N, mat, place, uv_ in p.T:
            if place and place[:3] == 'nac': h = 'o' if (place[3] == 'L') == (sd > 0) else 'i'; place = f'eng{n}{h}'
            y_ = np.full(3, EY) if k == 'spinner' else POD_Y(np.clip(P[:, 0], POD.x0, POD.x1)); P_ = P + np.stack([0 * y_, sd * y_, 0 * y_], 1); o.T.append((P_, N, mat, place, uv_))

# ==== landing gear, made with the gear down: tyres 6.00-6 on all three legs
RW, WW = .220, .150; MX = 3.49; AX = A([MX, 1.475, .213]); leg = {}; wz = lambda x, y: WING.z(x, y, -1); TILT = 100
for sd in (1, -1):
    n = 'LR'[sd < 0]; q = lambda p: side(p, sd); wheel(part, 'wheel' + n, q(AX), RW, WW, .095, 24, sd, holes=5); g = part('gear' + n, 35)
    TOPM = A([MX - .12, 1.335, .99]); PIV = A([MX - .17, 1.335, .40]); trailing(part, 'gear' + n, TOPM, PIV, A([MX, 1.335, .213]), .036, .028, sd=sd, shock=(.10, .80), mat='bay'); tube(g, [q((MX, 1.325, .213)), q((MX, 1.52, .213))], .018, 'steel', 8)
    box(g, q((MX + .085, 1.375, .185)), .055, .030, .060, 'hose'); hose(g, [q((MX - .14, 1.37, .93)), q((MX - .20, 1.385, .62)), q((MX - .16, 1.382, .42)), q((MX + .05, 1.375, .27))], .006); tube(g, [q((MX - .17, 1.335, .43)), q((MX - .17, 1.45, .455)), q((MX - .03, 1.47, .455))], .009, 'hose', 5)
    leg[sd] = M.turn(f'(gear{n}$|gear{n}arm|wheel{n})', f'gear/{1 if sd > 0 else 2}', [(0, TILT), (1, 0)], q((3.1, 1.335, .99)), q((3.6, 1.335, .99)), q(AX), (0, -sd, 0)); telescope(M, 'gearstay' + n, q((MX - .15, .98, .985)), q((MX - .13, 1.325, .70)), leg[sd], .015)
    # the plate that covers the leg: it lies flat under the wing when the leg is up, and hangs beside the wheel when it is down
    h0 = A([MX - .10, 1.425, wz(MX - .10, 1.425) - .004]); LP, a_ = .62, math.radians(27); d_ = A([0, math.sin(a_), -math.cos(a_)]); o_ = A([0, math.cos(a_), math.sin(a_)]); up_ = lambda x, s: h0 + A([x - h0[0], 0, 0]) + d_ * s
    slab(part('geardoor' + n, 30), [q(up_(x, s)) for x, s in ((MX - .245, .0), (MX + .07, .0), (MX + .07, .50), (MX + .02, LP), (MX - .245, LP - .10))], .010, side(o_, sd), 'white', back='bay'); b_ = part('geardoor' + n); [tube(b_, [q(up_(MX - .09, .10) - o_ * .01), q((MX - .12, 1.36, .80))], .012, 'leg', 6)] if 0 else None
    slope = math.degrees(math.atan2(wz(MX - .1, 1.42) - wz(MX - .1, .85), .57)); M.turn(f'geardoor{n}', f'gear/{1 if sd > 0 else 2}', [(0, 117 - slope), (1, 0)], q(h0), q(h0 + X * .2), q(up_(MX, .4)), (0, -sd, 0))
NX = 1.58; AXN = A([NX, 0, .213]); wheel(part, 'wheelF', AXN, RW, WW, .095, 24, nose=True); G = part('gearF', 35); PN = A([NX + .30, 0, 1.06]); KN = A([NX + .06, 0, .50])
for k in (1, -1): tube(G, [KN + A([-.005, .030 * k, .015]), KN + A([-.012, .082 * k, -.010]), KN + A([-.022, .099 * k, -.075]), AXN + A([.004, .099 * k, .03]), AXN + A([0, .099 * k, -.012])], [.030, .027, .022, .017, .016], 'hose', 8); disc(G, AXN + A([0, .118 * k, 0]), .015, Y * k, 'steel', 8)
tube(G, [AXN - A([0, .116, 0]), AXN + A([0, .116, 0])], .012, 'steel', 6); tube(G, [KN + A([0, 0, .035]), KN + A([-.002, 0, -.02])], .040, 'hose', 10); oleo(G, PN, KN, .040, .027, .50); m_ = KN + (PN - KN) * .50; tube(G, [m_ - A([0, 0, .035]), m_ + A([.01, 0, .035])], .056, 'hose', 10); links(G, tuple(KN + (PN - KN) * .46), tuple(KN + (PN - KN) * .04), (.11, 0, .01), .028, .012, 'hose')
nose = M.turn('(gearF$|wheelF)', 'gear/0', [(0, 88), (1, 0)], PN - [0, .1, 0], PN + [0, .1, 0], AXN, -X); telescope(M, 'gearstayF', (1.44, 0, 1.13), tuple(KN + (PN - KN) * .62), nose, .014)
well(part, bothsides(out['nosebay'][1], out['nosebay'][-1]), 1.36, 'nosewell', .92)
for sd in (1, -1): n = 'LR'[sd < 0]; H = out['nosebay'][sd]; a, b = [min(H, key=lambda p: np.hypot(p[0] - x, (abs(p[1]) - .118) * 9)) for x in (.55, 1.91)]; M.turn(f'geardoorF{n}', 'gear/0', [(0, 0), (.25, 88), (1, 88)], a, b, (1.25, 0, 1.0), -Z)
# the hollows of the main wheels, open while the gear is up: a round one across the body's edge for the wheel, a long one for the leg
WY = .546; WELL = [(MX - .24, 1.42), (MX - .24, WY + .07), *[(MX + .25 * math.cos(a), WY + .25 * math.sin(a)) for a in np.radians(np.linspace(180, 434, 22))], (MX + .07, 1.42)]
for sd in (1, -1):
    L = [(x, y * sd) for x, y in WELL]; f_ = part('fuselageskin'); high = [t for t in f_.T if t[0][:, 2].max() > 1.03]; f_.T = [t for t in f_.T if t[0][:, 2].max() <= 1.03]; pocket(part, 'wings', L, bay=None); pocket(part, 'fuselageskin', L, bay=None); f_.T += high; b_ = part('mainwell' + 'LR'[sd < 0], 30); D = dense(L, .10); low_ = lambda x, y: min(wz(x, abs(y)) if abs(y) > .2 else 9, B.z_low(x, abs(y)) if abs(y) < .62 else 9); ceil_ = lambda y: 1.13 if abs(y) < .80 else 1.10
    e0 = A([[x, y, low_(x, y)] for x, y in D]); c = e0.mean(0); e1 = A([[c[0] + (x - c[0]) * .97, c[1] + (y - c[1]) * .985, ceil_(y)] for x, y in D])
    for i in range(len(D)): j = (i + 1) % len(D); b_.quad([e0[i], e0[j], e1[j], e1[i]], None, 'bay', out=(A([MX, WY * sd if abs(e0[i, 1]) < .8 else e0[i, 1], 1.0]) - (e0[i] + e0[j]) / 2) * [1, 1, 0] + 1e-9)
    V, T_, _ = cdt([], [[tuple(p[:2]) for p in e1] + [tuple(e1[0, :2])]]); [b_.tri([(*V[i], ceil_(V[i][1])) for i in t], None, 'bay', out=-Z) for t in T_ if inside(np.mean([V[i] for i in t], 0), [tuple(p[:2]) for p in e1])]

# ==== doors
r0, r1 = B.P(xm(3.68), B.over(xm(3.68), .075)), B.P(xm(4.30), B.over(xm(4.30), .075)); M.turn('doorL1', 'door/L1', [(0, 0), (1, 78)], r0 + [0, 0, -.01], r1 + [0, 0, -.01], (3.85, .67, 1.5), Y)
k0, k1 = B.P(*ov(.78, .07)), B.P(*ov(1.43, .07)); M.turn('doorC1', 'door/C1', [(0, 0), (1, 72)], k0 + [0, 0, -.004], k1 + [0, 0, -.004], (.95, .45, 1.35), Y)

# ==== small things
for sd in (1, -1): v_ = [side(B.on(x, z, 1, .002)[0], sd) for x, z in VENT]; tube(part('vent', 30), v_ + v_[:1], .0032, 'hose', 3, caps=False)
a = part('aerials', 30); blade(a, (2.98, 0, B.z_top(2.98)), Z, .09, .055, .7, .3, .012); tube(a, [(3.90, .0, B.z_top(3.90) - .01), (4.10, 0, B.z_top(4.10) + .30)], [.007, .003], 'white', 5); pad(a, (3.62, 0, B.z_top(3.62)), Z, .11, .075, .018); pad(a, (4.45, .0, B.z_top(4.45)), Z, .11, .075, .018)
blade(a, (4.10, 0, B.z_low(4.10)), -Z, .11, .10, .7, .35, .012); l_ = part('bellylamps', 35)
for y in (.056, -.056): tube(l_, [(2.52, y, .886), (2.60, y, .893), (2.76, y, .935)], [.050, .050, .030], 'white', 10); lamp(l_, (2.522, y, .886), -X, .043) # landing light on the right, taxi light on the left, in a housing under the belly
for k in (1, -1): p, d = FIN.on(8.42, 2.42, 1, 2); tube(a, [side(p - d * .01, k), side(p + d * .16 + A([.02, 0, 0]), k)], [.007, .004], 'white', 5)
for sd in (1,): # the pressure head under the left inner wing: a slanting strut with a short tube
    p = A([2.98, 1.02, wz(2.98, 1.02)]); tube(a, [p + A([0, 0, .01]), p + A([-.02, .06, -.145])], .009, 'probe', 6); tube(a, [p + A([-.13, .062, -.146]), p + A([.02, .062, -.146])], .008, 'probe', 6)
for sd in (1, -1):
    wicks(a, WING, (5.2, 5.9, 6.35), sd=sd, length=.12); wicks(a, TAIL, (1.0, 1.35), sd=sd, length=.055)
    x = 6.58; glass_cover(part('winglamp'), WING, 6.46, 6.62, .07, sd, lift=.002)
    p, d = B.on(2.90, 1.40, sd); box(a, p, .055, .022, .010, 'step') if 0 else None
wick(a, FIN.P(FIN.at(1, 1.6, 2), 1, 1), length=.09)
handle(part('doorL1handle', 30), *B.on(3.62, 1.47), .10); handle(part('handles', 30), *B.on(3.13, 1.44), .10); handle(part('handles', 30), *B.on(3.13, 1.44, -1), .10)
M.info.update(len=LEN, span=SPAN)
if __name__ == '__main__':
    import look; M.layout(); M.write(ROOT)
    M.config(ROOT, {'L1': ('swing', 5, dict(deep=1.1, within=.03)), 'C1': ('cargo', 4, dict(deep=.7, within=.03))}, (LEN, SPAN), halfwidth=.72)
    st = {'gear': 1, 'door': 0}; look.sheet([look.picture(M, look.around(M, k, size=(1000, 600)), state=st, clay=len(sys.argv) > 1 and sys.argv[1] == 'clay') for k in ('left', 'front', 'top', '3/4', '3/4back', 'below')], ROOT + '/shots/da62_first.png', 2); print(look.wrong(M)[:12])
