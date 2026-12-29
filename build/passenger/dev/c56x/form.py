# form.py: the smooth forms of the Citation XLS (c56x) and XLS+ (c56p): body, belly fairing, wing, tail, fin, engine covers. Every number comes from the dossier, measures.json beside it, unless a remark says otherwise.
# x metres behind the nose tip of the XLS, y metres to the left, z metres above the ground. The nose of the XLS+ reaches forward to x -.20; all behind x 1.0 is the same aircraft. Which one is built: TYPE=c56p in front of a command makes the XLS+
import sys, os; HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(HERE + '/../..'); sys.path.insert(0, ROOT + '/kit')
import math, numpy as np
from scipy.interpolate import splrep, splev
from core import *; from loft import *; from surface import *; from skin import HP; from engine import pod
from dossier import Dossier, belly
T = os.environ.get('TYPE', 'c56x'); PLUS = T == 'c56p'; D = Dossier(HERE + '/measures.json'); NOSE = -.20 if PLUS else 0.; LEN, SPAN, HEIGHT = 15.80 - NOSE, 17.17, 5.23

def smooth(P, tol, x0=None, power=.5, ends=2., k=4):
    """One soft line through measured places: it may leave each by about `tol` metres, so that errors of a few millimetres don't become waves in the light. power: the line runs over (x - x0) ** power, .5 for a round nose"""
    P = A(sorted(P)); x0 = P[0, 0] if x0 is None else x0; w = lambda x: np.maximum(A(x) - x0, 0) ** power; t = np.broadcast_to(A(tol), len(P)).copy(); t[[0, -1]] /= ends * 3; f = splrep(w(P[:, 0]), P[:, 1], 1 / t, k=k, s=len(P) * .8); g = lambda x: splev(w(np.clip(x, P[0, 0], P[-1, 0])), f); g.off = float(np.abs(g(P[:, 0]) - P[:, 1]).max()); return g

# ==== the body
ST = [r for r in D.rows('body.stations', 'x', 'z_top', 'z_low', 'half_width') if r[0] < 13.7] + [(13.8, 2.56, 1.800, .25), (14.05, 2.525, 1.882, .215), (14.3, 2.492, 1.967, .182), (14.55, 2.468, 2.052, .152), (14.80, 2.458, 2.140, .125), (15.0, 2.446, 2.212, .100), (15.075, 2.440, 2.246, .088), (15.112, 2.426, 2.268, .070), (15.127, 2.400, 2.300, .042), (15.132, 2.350, 2.350, 0.)] # the cone ends blunt, .17 high, with a short lamp: photos CS-DXV and D-CAWH, both from the side. The dossier let it run out to a point, and its lower line had a wave there, because the drawing's fins cover it
if PLUS: ST = [(x + NOSE, a, b, w) for x, a, b, w in D.rows('body.xls_plus.stations', 'x', 'z_top', 'z_bottom', 'half_width')][:-1] + [r for r in ST if r[0] >= 1.0]
zt = (ST[1][1] + ST[1][2]) / 2 + .003; ST[0] = (ST[0][0], zt, zt, 0.) # the tip lies half way between the first top and the first bottom, or the light shows a dimple there
_d = lambda x: math.sqrt(x - ST[0][0]); _k = [sum(abs(r[j] - o) / _d(r[0]) for r in ST[1:3]) / 2 for j, o in ((1, zt), (2, zt), (3, 0.))]; ST[1:1] = [(ST[0][0] + d, zt + _k[0] * math.sqrt(d), zt - _k[1] * math.sqrt(d), _k[2] * math.sqrt(d)) for d in (.0004, .0016, .005)] # and it is round: without these three rows the smooth lines would make a small point of it
HOOD = [(1.40, 1.953), (1.55, 1.992), (1.64, 2.018), (1.70, 2.048), (1.76, 2.092), (1.85, 2.155), (2.00, 2.255), (2.15, 2.353), (2.33, 2.467), (2.45, 2.530)] # the middle line before and along the post between the windscreens: the dossier's row of tops has the white blisters in it, 4 cm too high there. From the post's two ends and the photos S and V
TOPS = sorted([(r[0], r[1]) for r in ST if not 1.35 < r[0] < 2.45] + HOOD)
X0, X1 = ST[0][0], ST[-1][0]; tol = [.002 + .003 * min(1, (r[0] - X0) / .8) for r in ST]; LOW, HALF = [smooth([(r[0], r[k]) for r in ST], tol) for k in (2, 3)]; TOP = smooth(TOPS, [.0015 if 1.3 < x < 2.5 else .002 + .003 * min(1, (x - X0) / .8) for x, z in TOPS])
SEC = D.rows('body.sections', 'x', 'z_top', 'z_low', 'z_widest'); share = [(X0, .485), *[(x, (w - b) / (a - b)) for x, a, b, w in SEC if .1 < x < 2 or x > 4.2], (2.1, .435), (2.4, .41), (2.8, .41), (3.2, .445), (3.6, .485), (4.0, .50)] # where the widest place lies between keel and crown
WIDE = (lambda f: lambda x: LOW(x) + (TOP(x) - LOW(x)) * f(x))(smooth(share, .008, X0 - .2, .5, 1, 3))
UP = '-.2:2 1.0:2.0 1.5:1.92 1.75:1.86 2.2:1.82 2.4:1.83 2.65:1.87 2.85:1.91 3.1:1.96 3.6:2 15.2:2' # fitted to the corners of the six panes: the side of the cockpit is flatter than an ellipse and leans in
DOWN = '-.2:2 .5:2.1 1.0:2.2 1.8:2.3 2.4:2.2 3.2:2.05 4:2 8.8:2 10.3:1.95 11.8:1.9 12.8:1.82 13.8:1.82 14.8:2'
BF = [(2.76, .893, .955, .410)] + [r for r in D.rows('body.belly_fairing.side', 'x', 'z_bottom', 'edge', 'half_width') if 3 < r[0] < 8.5] + [(8.8, .69, 1.40, .92), (9.4, .725, 1.285, .865), (9.9, .785, 1.29, .80), (10.3, .847, 1.325, .725), (10.75, .915, 1.24, .60), (11.2, .995, 1.125, .44), (11.6, 1.055, 1.075, .29)]; FL, FH, FW = [smooth([(r[0], r[k]) for r in BF], .006 * m, 2.0, 1., 1.) for k, m in ((1, 1), (2, 3), (3, 2))] # the rows of the dossier are read from photos, plus or minus a centimetre or two: one soft line through them. Behind x 8.5 from CS-DXD and D-CAWH, two photos with known cameras: the edge at z 1.43 from x 9.7 to 10.3, at 1.315 at 10.75, the tip at 11.5
class Tub(Fairing):
    """The belly fairing as one round formula instead of rows of points, so that no light finds a corner in it: below its widest place a full curve (power 4) whose sides lean in by LEAN towards the keel, above it an ellipse, HU high, that dives into the body: in front, where the photos of CS-DXU show a crisp lip that stands out, it dives at once. Fits the section of the dossier within 3 cm. Everything else as in Fairing"""
    LEAN, N, HU = .25, 4., staticmethod(curve('2.9:.13 4.3:.16 5.4:.26 6.8:.50 9.2:.50 10.5:.36 11.8:.2')); ROWS = (.985, .93, .82, .62, .32, .07)
    def __init__(s, low, edge, half, x0, x1, soft): s.low, s.high, s.half, s.x0, s.x1, s.soft, s._e, s._k = low, edge, half, x0, x1, curve(soft), {}, {}; s.corners = list(range(len(s.ROWS)))
    def mid(s, x): return np.maximum(s.high(x) - .03, s.low(x) + .08) # the height of its widest place
    def wide(s, x, z, known=None): # half its width at the height z
        zf, zl, w = known or (s.mid(x), s.low(x), s.half(x)); u = np.clip((zf - z) / (zf - zl), 0, 1); hu = s.HU(x); v = np.clip((z - zf) / hu, 0, 1); return w * np.where(z < zf, (1 - s.LEAN * (np.sqrt(u * u + .0144) - .12)) * (1 - u ** s.N) ** (1 / s.N), np.sqrt(1 - v * v)) - 9. * ((z < zl) | (z > zf + hu))
    def r(s, x, t, body):
        m = (x > s.x0) & (x < s.x1); q = np.clip(x, s.x0, s.x1); c = body.centre(q); lo, hi = np.zeros(x.shape), np.full(x.shape, 3.); known, ct, st = (s.mid(q), s.low(q), s.half(q)), np.abs(np.cos(t)), np.sin(t)
        for _ in range(24): k = (lo + hi) / 2; i = k * ct < s.wide(q, c + k * st, known); lo = np.where(i, k, lo); hi = np.where(i, hi, k)
        w = body.own(x, t); e = s._soft((q - s.x0) / .28) * s._soft((s.x1 - q) / .8); return np.where(m, w + (lo - w) * e, 0) # at both ends it takes the form of the body itself
    @staticmethod
    def _soft(v): k = np.clip(v, 0, 1); return k * k * (3 - 2 * k)
    def melt(s, x): return s.soft(x) * np.maximum(s._soft((x - s.x0) / 1.6) * s._soft((s.x1 - x) / 1.2), .01)
    def edge(s, x, body): # the directions of its upper edge and of the rows of corners
        k = round(float(x), 5)
        if k not in s._e: t = np.linspace(-math.pi / 2, .6, 700); X_ = np.full(700, k); d = s.r(X_, t, body) - body.own(X_, t); i = np.nonzero(d > 0)[0]; zf, lo = float(s.mid(k)), float(s.low(k)); c = float(body.centre(k)); z = [zf - u * (zf - lo) for u in s.ROWS]; s._e[k] = float(t[i[-1]]) if len(i) else -1.5; s._k[k] = [math.atan2(q - c, float(s.wide(A(k), A(q)))) for q in z]
        return s._e[k]
    def section(s, x, body): e = s.edge(x, body); return A([-math.pi / 2, e]), A([1., 1.])
    def corner(s, x, body): s.edge(x, body); return s._k[round(float(x), 5)]
    def seen(s, *a): return 1.
FAIR = Tub(FL, FH, FW, 2.76, 11.75, '2.76:.03 5:.035 6.2:.10 9:.12 11.6:.08')
class Nose(Loft):
    """The body, with the two front panes cut flat out of it: on both sides of the post the skin is drawn in towards a plane through the post and the pane's rear corners, by .6 of the way. Four photos (N725XL, N221XL, CS-DXU, D-CDCM) show the far pane's outline 5 to 10 cm lower than a round section has it, and the eyelids stand clear above the glass for the same reason"""
    Q = A([(1.70, .02, 2.048), (2.30, .02, 2.43), (2.195, .697, 1.95), (2.692, .497, 2.42)]); MID = Q.mean(0); UPW = np.linalg.svd(Q - MID)[2][2]; UPW = UPW * np.sign(UPW[2]); SHARE = .6
    def own(s, x, t):
        r = super().own(x, t); n = s.UPW; c, q = np.abs(np.cos(t)), np.sin(t); k = n[1] * c + n[2] * q; m = (x > 1.5) & (x < 2.9) & (k > .1); d = np.where(m, r - (n @ s.MID - n[0] * x - n[2] * s.centre(x)) / np.where(m, k, 1), -1.); d = np.where(d > .02, d, np.maximum(d + .02, 0) ** 2 / .08); y = r * c
        g = 1.2 * np.maximum(np.minimum(x - 1.655 - .136 * y, .603 * (x - 1.70) - .798 * (y - .33)), 0); return r - s.SHARE * d * g / np.maximum(d + g, 1e-6) # it begins at the lower edge of the frame, softly
def loft(fairing=FAIR, flat=True): return (Nose if flat else Loft)(TOP, LOW, HALF, WIDE, UP, DOWN, x0=X0, x1=X1, fairing=fairing)

# ==== wing, tailplane, fin, the two strakes under the tail
W_ = [(.40, 5.96, .985, 9.565, .795, .088)] + [(y, a, b, c, d, t) for _, y, a, b, c, d, t in D.rows('wing.points', 'place', 'y', 'x_front', 'z_front', 'x_back', 'z_back', 't') if y not in (4.79, 7.82)]; W_ = sorted([(y, a - (.008 if y == 2.6 else 0), *r) for y, a, *r in W_] + [(2.632, 6.960, 1.048, 9.186, .963, .12)]) # the bare front edge of the inner part ends at the kink in a small step
WING = Surface([(a, y, b, c, y, d, t, float(np.interp(y, [.8, 2.6, 8.5], [.002, .006, .004]))) for y, a, b, c, d, t in W_])
TAIL = Surface([(13.24, .02, 2.873, 14.853, .02, 2.905, .10), (13.770, 3.228, 3.391, 14.556, 3.228, 3.412, .10)])
FX = D.rows('fin.front_edge', 'x', 'z'); ALONG = curve([(2.4, 12.60), (2.9, 12.975), *[(z, x) for x, z in FX[:6]], (5.11, 14.665), (5.135, 14.70), (5.15, 14.75), (5.158, 14.82)]); BACK = lambda z: 15.8 - (5.163 - z) * (15.8 - 15.096) / (5.163 - 2.381); FT = curve('2.4:.36 2.85:.31 3.25:.236 3.8:.182 4.48:.130 5.0:.090 5.11:.060 5.158:.045')
FIN = Surface([(float(ALONG(z)), 0, z, BACK(z), 0, z, float(FT(z)) / (BACK(z) - float(ALONG(z)))) for z in (2.40, 2.9, 3.499, 3.767, 4.308, 4.682, 4.903, 5.0, 5.072, 5.11, 5.135, 5.15, 5.158)], up=Y)
HINGE = .66 # the rudder's hinge lies at this share of the chord from top to bottom
RIDGE = smooth([(10.02, 2.813), (10.31, 2.826), *D.rows('fin.dorsal', 'x', 'z')[2:], (13.43, 3.50), (13.56, 3.685)], .006, 0., 1., 1.); XR = [10.02, 10.3, 10.7, 11.2, 11.7, 12.15, 12.48, 12.72, 12.89, 13.02, 13.13, 13.22, 13.29, 13.35]
FOOT = curve('10.02:2 10.6:14 11.3:24 12.2:34 12.7:38 13.2:43 13.7:58 14.1:62 14.33:52') # degrees from the crown to the line where it lies on the body
CF = [0, .012, .045, .12, .25, .42, .56, HINGE]; ZF = [3.50, 3.485, 3.44, 3.34, 3.17, 2.97, 2.76, 2.535] # the columns of the fin, and the height where each runs over into the fillet at its foot
XF = curve('10.02:10.02 11.7:11.68 12.2:12.10 12.6:12.42 12.92:12.66 13.13:12.82 13.28:12.95 13.43:13.09') # where the row of corners that leaves the ridge at x reaches the body: the rows fan out forwards, so that the round front edge of the fin opens into the broad low fin as in the photos
def foot(B): # the line on the body where the long low fin and the fillet round the fin's foot end: the skin is cut there. [(x, direction)]
    x = [float(XF(q)) for q in XR] + [13.09, 13.16, 13.27, 13.44, 13.66, 13.95, 14.20, 14.33]; return [(q, HP - math.radians(float(FOOT(q)))) for q in x]
def tailfoot(): return [((14.53, HP - math.radians(44)), .74, 2.482), ((14.76, HP - math.radians(36)), .83, 2.466), ((14.95, HP - math.radians(26)), .915, 2.452), ((15.06, HP - math.radians(14)), .975, 2.443)] # the top of the tail cone under the rudder: between the two an open wedge grows wider to the rear
def tailfin(part, B, n=5, zs=(5.158, 5.148, 5.125, 5.07, 4.965, 4.945, 4.72, 4.36, 4.0, 3.68), name='fin'):
    """Fin, the long low fin before it and the fillet round its foot as one skin: every row of corners runs on, so there is no seam and no crease. The rudder stands on the crown behind the hinge"""
    L = foot(B); u = np.linspace(0, 1, n + 1)[:, None] ** 1.1; low, side_, m = [], [], len(XR)
    for i, (x, t) in enumerate(L):
        F = B.P(x, t); k = unit(B.P(x, t + .004) - B.P(x, t - .004)); along = (B.P(x + .01, t) - B.P(x - .01, t)) / .02
        if i < m: R = A([XR[i], 0, float(RIDGE(XR[i]))]); y = F[1] * (.34 - .14 * max(0, (XR[i] - 12.6) / .8))
        else: c, z = CF[i - m], ZF[i - m]; P = lambda z: FIN.P(FIN.at(c, z, 2), c, 1); R = P(z); y = F[1] * .20 if i == m else R[1] + (.022 if c < .05 else .012); side_.append([P(v) for v in zs] + [R])
        C = F + k * ((y - F[1]) / k[1]) + along * (R[0] - x) * .55; C[2] = min(C[2], R[2] - .1 * (R[2] - F[2])); low.append((1 - u) ** 2 * R + 2 * u * (1 - u) * C + u ** 2 * F)
    low, up = np.array(low), np.array(side_); old = low.copy()
    for j in range(1, n): q = np.r_[0, np.cumsum(np.linalg.norm(np.diff(old[:, j], axis=0), axis=1))]; w = np.exp(-((q[:, None] - q[None]) / .22) ** 2) * np.gradient(q)[None]; w /= w.sum(1, keepdims=True); i = np.arange(len(old)); low[:, j] += (w @ old[:, j] - old[:, j]) * (math.sin(math.pi * j / n) ** .7 * np.clip((i - 5) / 4, 0, 1) * np.clip((len(old) - 1 - i) / 2, 0, 1))[:, None] # the rows made soft along the aircraft, so that the fin's round front edge fades away in them
    whole = np.concatenate([up, low[m:, 1:]], 1); far = lambda G: A([(g[0][0], 0, 1.2) for g in G]); N0 = directions(low, far(low))[0][2]; N1 = directions(whole, A([(14.4, 0, 3.5)] * len(whole)))[0][2]
    for j, (x, t) in enumerate(L): N0[j, -1] = B.N(x, t); (j >= m) and N1[j - m].__setitem__(-1, B.N(x, t))
    w = len(zs); N0[m + 1:] = N1[1:, w:]; N0[m, 0] = unit(N0[m, 0] * [1, 0, 1] + [0, .35, 0]); N1[0, w:] = N0[m]; N1[0, :w] = unit(N1[0, :w] * [1, .3, 1])
    wide = lambda z: .009 / (BACK(z) - float(ALONG(z))) * (z < 4.95); zr = (*zs, 3.1); R_ = np.array([[(lambda q: FIN.P(FIN.at(q, z, 2), q, 1))(c + (wide(z) if c == HINGE else 0)) for z in (*zr, 2.505 + .025 * (c - HINGE) / (1 - HINGE))] for c in (HINGE, .76, .87, .97, 1.)]) # the rudder, 9 mm behind the fin: a real gap, dark inside
    slot = [(FIN.P(FIN.at(HINGE, z, 2), HINGE, 1), FIN.P(FIN.at(HINGE + wide(z) / 2, z, 2), HINGE + wide(z) / 2, 1) * [1, .72, 1], FIN.P(FIN.at(HINGE + wide(z), z, 2), HINGE + wide(z), 1)) for z in (*[v for v in zs if v < 4.97], 3.1, 2.505)]
    for sd in (1, -1): [part(name, 60).quad(side([a[i], a[i + 1], b[i + 1], b[i]], sd), None, 'dark', out=side(X * (1 - 2 * i) * .3 + Y, sd)) for a, b in zip(slot, slot[1:]) for i in (0, 1)]; [part(name, 60).quad([side(a[-1], 1), side(b[-1], 1), side(b[-1], -1), side(a[-1], -1)], None, 'dark', out=-Z) for a, b in zip(R_, R_[1:]) if sd > 0]
    for sd, q in ((1, 'L'), (-1, 'R')):
        uv = lambda p, d, i, j, sd=sd: (p[0] * sd, p[2]); g = lambda G, N, pl, nm: grid(part(nm, 60), side(G, sd), side(A([(v[0][0], 0, 2.) for v in G]), sd), 'white', pl + q, uv, N=side(N, sd))
        g(low, N0, 'dorsal', name); g(whole[:, :w + 1], N1[:, :w + 1], 'fin', name); grid(part(name, 60), side(R_, sd), side(A([(14.9, 0, 3.5)] * len(R_)), sd), 'white', 'fin' + q, uv)
    top = [whole[i, 0] for i in range(len(CF))] + [R_[i, 0] for i in range(1, len(R_))]; 
    for sd in (1, -1): [part(name, 60).quad(side(A([[p[0], p[1] * f, z] for p, f, z in ((a, 0., 5.165), (a, 1., 5.158), (b, 1., 5.158), (b, 0., 5.165))]), sd), None, 'white', 'fin' + 'LR'[sd < 0], [(p[0] * sd, z) for p, z in ((a, 5.165), (a, 5.158), (b, 5.158), (b, 5.165))], Z) for a, b in zip(top, top[1:])]
    end = [low[-1]]; ends = [N0[-1]]; rest = tailfoot() # behind the hinge the fillet runs out along the tail cone, under the rudder
    for (x, t), c, z in rest:
        F = B.P(x, t); k = unit(B.P(x, t + .01) - B.P(x, t - .01)); R = FIN.P(FIN.at(c, z, 2), c, 1); R[1] = min(R[1], F[1] * .82); C = F + k * max(0, (R[1] + .008 - F[1]) / min(k[1], -.05)); C[2] = min(C[2], R[2] - .1 * (R[2] - F[2])); end.append((1 - u) ** 2 * R + 2 * u * (1 - u) * C + u ** 2 * F)
    lid = [e[0] for e in end]; [part(name, 60).quad([side(a, 1), side(b, 1), side(b, -1), side(a, -1)], None, 'gunmetal', out=Z) for a, b in zip(lid, lid[1:])]
    end = np.array(end); NE = directions(end, far(end))[0][2]; NE[0] = N0[-1]
    for j, ((x, t), c, z) in enumerate(rest): NE[j + 1, -1] = B.N(x, t); NE[j + 1, 0] = unit(NE[j + 1, 0] * [.3, 1, .3])
    for sd, q in ((1, 'L'), (-1, 'R')): grid(part(name, 60), side(end, sd), side(far(end), sd), 'white', 'dorsal' + q, lambda p, d, i, j, sd=sd: (p[0] * sd, p[2]), N=side(NE, sd))
    e = R_[-1]; [part(name, 60).quad([side(a, 1), side(b, 1), side(b, -1), side(a, -1)], None, 'pale', out=X) for a, b in zip(e, e[1:])]; return whole, low
VENT = Surface([(11.98, .03, 1.888, 14.205, .03, 1.888, .010), (12.10, .30, 1.727, 14.13, .30, 1.727, .011), (12.235, .50, 1.608, 14.078, .50, 1.608, .012), (13.33, .645, 1.521, 14.036, .645, 1.521, .028), (13.43, .672, 1.505, 14.018, .672, 1.505, .032), (13.47, .682, 1.499, 13.985, .682, 1.499, .032)], up=A([0, .513, .859]), kind='flat') # two flat plates, 31 degrees below level, that almost meet in the middle: rear edge, tips and slope from D-CAWH and CS-DXV

# ==== engine covers and pylons
_p = [tuple(r) for r in D.rows('engines.pod', 'x', 'hw', 'hh', 'y', 'z')]; POD = pod([(8.765, *_p[0][1:]), (8.81, *_p[1][1:]), (8.884, *_p[2][1:]), *_p[3:]])
PYL = Surface([(9.08, .40, 2.06, 12.19, .40, 1.905, .058), (9.13, .86, 2.155, 11.82, .86, 2.11, .062), (9.17, 1.18, 2.225, 11.71, 1.18, 2.215, .070), (9.20, 1.42, 2.28, 11.60, 1.42, 2.29, .075)], kind='flat')

if __name__ == '__main__':
    print('off by at most', TOP.off, LOW.off, HALF.off); B = loft(None)
    for p, c, x, y, z in D.rows('cockpit_windows', 'pane', 'corner', 'x', 'y', 'z'): q = float(B.centre(x)); r = math.hypot(y, z - q); print('%-16s %-12s x %.3f  %+.0f mm outside the skin' % (p, c, x, 1000 * (r - float(B.r(x, math.atan2(z - q, y))))))
