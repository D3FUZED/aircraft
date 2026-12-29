# lifting.py: wing, tailplane, fin and pylon of the Falcon 2000 as Surfaces, from the points of the dossier (measures.json). The Falcon 900 has the same ones, moved: wing 0.508 back and 0.035 up, fin and tailplane 0.45 up.
# TIP: 'winglet' (LX, LXS, S) or 'plain' (2000EX, DX). CAP: 'fat' (the satellite aerial on the fin) or 'plain'. Both come from the environment: TIP=plain CAP=plain dev/<type>/all.sh
import sys, os; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, HERE + '/../../kit']
from body import *; from surface import *; from loft import *
TIP, CAP = os.environ.get('TIP', 'winglet'), os.environ.get('CAP', 'fat')

# ---- wing. Straight edges between the points: front kink at y 3.79, back kink at y 3.70. Thickness: 11 % at the root, 10 % outside; a little camber lifts the crest to the heights that the photos from the front show
W_ = {r[0]: r for r in D.rows('wing.points', 'place', 'y', 'x_front', 'z_front', 'x_back', 'z_back', 'thickness_share')}
def wpt(y): # the edges at y, from the measured points, each edge as straight lines between its own corners
    f = lambda y, a, k: float(np.interp(y, *zip(*[(r[1], r[k]) for r in W_.values() if r[1] in a]))) ; return f(y, (0, 1.28, 3.79, 9.34), 2), f(y, (0, 1.28, 2.4, 3.79, 6.44, 9.34), 3), f(y, (0, 1.28, 3.7, 9.34), 4), f(y, (0, 1.28, 3.7, 6.44, 9.34), 5), f(y, (0, 1.28, 3.7, 5.1, 9.34), 6)
KINKS = (3.70, 3.79)
def rib(y): a, b, c, d, t = wpt(y); return (a, y, b, c, y, d, t, .0075)
FOOT = [.30, 1.28, 2.4, 3.70, 3.79, 5.1, 6.44, 9.05]
def winglet():
    """From y 9.34: the two measured edges, made smooth by a stiff line along their length, and ribs across them. 0.10 thick at the foot, 0.04 at the tip"""
    F, K = [A(D.raw(f'wing.winglet.{e}')['rows']) for e in ('front_edge', 'back_edge')]; F = np.r_[[(12.373, 9.144, 1.33)], F]; K = np.r_[[(13.643, 9.144, 1.346)], K]
    def smooth(P, near): s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; s /= s[-1]; return [UnivariateSpline(s, P[:, k], w=np.r_[8, 8, np.full(len(P) - 4, 1), 3, 6] / near, k=4, s=len(P)) for k in range(3)]
    f, k = smooth(F, .008), smooth(K, .008); q = [.17, .23, .28, .32, .36, .40, .44, .50, .58, .69, .82, .96, 1.]; sf = np.r_[0, np.cumsum(np.linalg.norm(np.diff(F, axis=0), axis=1))]; o = []
    for v in q: a, b = A([g(v) for g in f]), A([g(v) for g in k]); o.append((*a, *b, float(np.interp(v, [0, .3, .65, 1], [.10, .098, .08, .055])), .004))
    return o[:-2] + [(14.466, 10.641, 2.778, *o[-2][3:]), (14.560, 10.6600, 2.868, 14.838, 10.6665, 2.908, .050, .003), (14.655, 10.6760, 2.920, 14.862, 10.6800, 2.942, .044, .002), (14.755, 10.6865, 2.950, 14.876, 10.6880, 2.962, .040, .002)] # its end is no straight cut: the front edge bends round to the back corner
TIPRIBS = winglet() if TIP == 'winglet' else [(12.476, 9.34, 1.33, 13.695, 9.34, 1.35, .10, .006), (12.56, 9.42, 1.332, 13.725, 9.42, 1.352, .092, .004), (12.72, 9.475, 1.336, 13.74, 9.475, 1.354, .074, .002), (12.98, 9.505, 1.342, 13.748, 9.505, 1.355, .052, 0)]
# the section where the wing comes out of the fairing, read off both sides of N34PC (MD1 and MD2 agree within 2 cm): (share of the chord, metres above the line from edge to edge, metres below it). Blunt, thickest in front, its crest already at a tenth of the chord. From there every line runs straight to the section at the kink
ROOTFOIL = A([(0, 0, 0), (.013, .085, .083), (.031, .143, .137), (.0585, .186, .172), (.11, .219, .213), (.18, .227, .262), (.255, .218, .298), (.32, .208, .314), (.394, .193, .314), (.47, .178, .295), (.578, .157, .245), (.73, .120, .160), (.86, .070, .080), (1, .006, .006)])
class Wing(Surface):
    nose = (.018, .075, .21, .50)
    top_, low_ = [PchipInterpolator(np.sqrt(ROOTFOIL[:, 0]), ROOTFOIL[:, k]) for k in (1, 2)]
    def P(s, q, c, top):
        p = Surface.P(s, q, c, top); r, n = s.rib(q); w = float(np.clip((3.79 - (r[1] + r[4]) / 2) / (3.79 - 1.28), 0, 1))
        if w <= 0: return p
        c_ = np.asarray(c, float); d = r[:3] + (r[3:6] - r[:3]) * c_[..., None]; h = top * (s.top_ if top > 0 else s.low_)(np.sqrt(np.clip(c_, 0, 1))); return p * (1 - w) + (d + n * h[..., None]) * w
WING = Wing([rib(y) for y in FOOT] + TIPRIBS)
SLAT = .14 # share of the chord that is slat, or fixed bare metal inside the kink on an LX

# ---- tailplane: hangs down 4 degrees. Its front edge runs straight on to 6 cm before the tip, where the corner has a radius of a few centimetres; the inner end of the rear edge lies at x 19.04 (three photos: 10, 13 and 19 cm further forward than the dossier)
def tribs():
    a, b = (.155, 16.30, 4.175), (3.715, 19.05, 3.935); c, d = (.35, 19.035, 4.155), (3.78, 20.228, 3.965); L = lambda p, q, y: [p[i] + (q[i] - p[i]) * (y - p[0]) / (q[0] - p[0]) for i in (1, 2)]; o = []
    for y in (0, .14, .42, 2.0, 3.735, 3.782, 3.80): u = max(0, (y - 3.735) / .065); dx = .075 * (1 - (1 - min(1, u) ** 2) ** .5); f, zf = L(a, b, y); k, zk = L(c, d, min(y, 3.78)); x = min(k, 18.74 + max(0, y - .14) * 1.139); o.append((f + dx, y, zf, x, y, zk, (.09 - .030 * u ** 2) * (k - f) / (x - f))) # the inner rear corner of the elevator is cut off, so that it goes past the round cone (PW308C photo)
    return o
TAIL = Surface(tribs())

# ---- fin: the front edge runs forward into the roof in one long bend, the back edge below the tailplane into the tail cone
FE = curve([(3.690, 14.800), (3.720, 14.852)] + [(z, x) for x, z in D.raw('fin.front_edge')['rows'][2:]]); # it runs straight down to the top of the intake's ring
BU = straight([(z, x) for x, z in D.raw('fin.back_edge')['rows'][::-1]]); HOLLOW = lambda z: .045 * math.exp(-((z - 3.40) / .21) ** 2); BL = curve([(z, x - HOLLOW(z)) for x, z in D.raw('fin.back_edge_below_tailplane')['rows'][::-1]] + [(4.30, 18.69), (4.429, 18.766)]) # its rear foot is 4 to 5 cm hollower than in the dossier (N34PC, right)
FTOP = 6.94 if CAP == 'plain' else 6.72
def fribs():
    o = []
    for z in [2.96, 3.06, 3.13, 3.21, 3.29, 3.375, 3.47, 3.58, 3.70, 3.745, 3.80, 3.89, 4.0, 4.13, 4.28, 4.429, 4.66, 5.55, 6.538] + ([6.655, 6.72] if CAP == 'fat' else [6.70, 6.82, 6.90, 6.94]):
        f = float(FE(max(z, 3.70))) + (.05 if z < 3.70 else 0) if z <= 6.538 else 17.975 + (z - 6.538) * 1.02 if CAP == 'fat' else float(np.interp(z, [6.538, 6.578, 6.828, 6.898, 6.934], [17.975, 17.995, 18.208, 18.289, 18.385])); b = float(BL(max(z, 3.054))) - (max(0, 3.054 - z)) * 1.5 if z < 4.429 else float(BU(z)); w = float(np.interp(z, [3.0, 3.5, 3.72, 4.2, 4.6, 5.5, 6.5, 6.94], [.30, .30, .27, .27, .26, .20, .15, .135])); o.append((f, 0, z, b, 0, z, w / (b - f)))
    return o
FIN = Surface(fribs(), up=Y)
# ---- what sits round the crossing of fin and tailplane: the root of the tailplane, which moves with it (its top lies inside the fin: where the two skins meet runs the upper edge that the photos show), and behind it the round cone with the white rear lamp in its glass end. One body
def roots(o, sd): # one half: from the fin's skin in a hollow curve out into the tailplane's root, above and below; upper and lower edge are the ones that the photos show on the fin, straight between their corners. Behind the fin it is a round cone
    X_ = (16.253, 16.275, 16.42, 16.68, 16.775, 17.30, 17.665, 17.70, 18.25, 18.62, 18.90, 19.185); f = lambda t: straight(t); up = f('16.253:4.208 16.268:4.234 16.30:4.254 16.42:4.327 16.68:4.490 16.775:4.540 17.30:4.504 17.665:4.492 17.70:4.375 18.25:4.385 18.62:4.375 19.03:4.327 19.185:4.302'); low = f('16.253:4.184 16.268:4.158 16.30:4.136 16.42:4.082 16.68:3.955 16.80:3.888 17.05:3.928 17.53:4.002 18.25:4.055 18.62:4.115 19.03:4.202 19.185:4.232'); half = f('16.253:.118 16.268:.136 16.30:.150 16.42:.164 16.68:.175 17.30:.186 18.0:.180 18.25:.168 18.62:.132 18.84:.102 19.03:.068 19.185:.035'); G = []
    for x in X_:
        t, b, h = float(up(x)), float(low(x)), float(half(x)); q = lambda z: float(abs(FIN.on(x, z, 1, 2)[0][1])) + .002 if x < 18.60 else 0.; r = min(.062, (t - b) / 2.02, h * .98); k = .7071 * r; m = max(b + .01, min(t - .01, 4.180 if x > 16.4 else 4.197))
        if x > 18.4: G.append([(x, min(q(t), h - r), t), (x, h - r, t), (x, h - r + k, t - r + k), (x, h, t - r), (x, h, b + r), (x, h - r + k, b + r - k), (x, h - r, b), (x, min(q(b), h - r), b)])
        else: G.append([(x, max(q(e + (m - e) * g), 0) + min(a, max(h - q(m), .01)), e + (m - e) * g) for e, L in ((t, ((0, 0), (.014, .35), (.038, .70), (.25, .93))), (b, ((.25, .93), (.038, .70), (.014, .35), (0, 0)))) for a, g in L])
    G = [[(16.248, float(abs(FIN.on(16.248, 4.196, 1, 2)[0][1])) - .006, 4.196 + e * .004) for e in (3, 2, 1, 0, 0, -1, -2, -3)]] + G; G = np.array(G); grid(o, side(G, sd), side(G.mean(1) * [1, .3, 1], sd), 'white', 'troot' + 'LR'[sd < 0], lambda p, d, i, j: (p[0] * sd, p[2]), breaks=(7, 8))
# ---- the fat cap on the fin: a round pod whose underside flows in a soft hollow curve (r 5 cm) into the fin and whose rear end closes to a thin upright edge in one line with the rudder's. Tables over x: crown, lowest place of the pod, half width
CTOP = curve('17.712:6.921 17.735:6.960 17.76:6.982 17.843:7.042 18.055:7.091 18.327:7.111 18.75:7.106 19.6:7.041'); CLOW = curve('17.712:6.915 17.735:6.882 17.76:6.858 17.838:6.798 17.95:6.755 18.135:6.724 18.5:6.712 19.0:6.712 19.6:6.712')
CWID = curve('17.712:.004 17.735:.056 17.78:.092 17.88:.134 18.05:.164 18.35:.18 18.8:.170 19.1:.138 19.3:.096 19.45:.054 19.56:.010'); JOIN = lambda x: 6.655 + .020 * (x - 18.1) # where it ends on the fin: a level joint that rises a little to the rear
CLEAN = lambda x, z: x + (z - 7.041) * .39 * float(np.clip((x - 19.1) / .35, 0, 1)) # its rear end leans forward with the rudder's edge
def cap(x): # one half of its section at x, from the crown down to the joint: (x, half width, height)
    t, w, lo, j = float(CTOP(x)), float(CWID(x)), float(CLOW(x)), JOIN(x); m = (t + lo) / 2 + .004; q = lambda a, h, n: (w * max(0, math.cos(a)) ** (2 / n), m + h * math.copysign(abs(math.sin(a)) ** (2 / n), math.sin(a))); o = [(0., t)] + [q(math.radians(a), t - m, 2.3) for a in (62, 36, 10)]; k = float(np.clip((x - 18.02) / .16, 0, 1)); xf = CLEAN(x, j)
    f = min(float(abs(FIN.on(xf, j, 1, 2)[0][1])) + .0015 if 18.085 < xf < 19.40 else .003, w * .98); mix = lambda a, y, z: (lambda p: (min(p[0] * (1 - k) + y * k, w), p[1] * (1 - k) + z * k))(q(math.radians(a), m - lo, 2.4))
    o += [q(math.radians(-24), m - lo, 2.4), mix(-52, max(w * .60, f + .028) if w > f + .03 else w, lo + .020), mix(-76, f + .016, j + .036), mix(-88, f + .004, j + .014), mix(-90, f, j)]; return [(CLEAN(x, z), y, z) for y, z in o]
if __name__ == '__main__':
    for y in (1.45, 2.8, 3.8, 6.6, 8.86): x = np.linspace(wpt(y)[0] + .05, wpt(y)[2] - .05, 60); print(y, round(max(WING.z(a, y, 1) for a in x), 3))
    B = body()
    for x in (10.3, 10.5, 10.8, 11.0, 11.2): print(x, [round(float(v), 3) for y in (1.3, 1.45, 1.6, 2.0, 2.33) for v in (WING.z(x, y, -1), WING.z(x, y, 1))], 'fairing at 1.5:', np.round(B.on(x, 1.2)[0], 3), [round(B.z_low(x, y), 3) for y in (0., .5, .8, 1., 1.2, 1.35)])
