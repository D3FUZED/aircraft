# shape.py: the Beechcraft King Air 350 (B300). The outlines of body, wing, engine housings and tail come from kingair.ac by Emmanuel Baranger (FlightGear, GPL 2), cut across at many places and laid as smooth curves; length, span, height, wheelbase, track, tail span and propeller from the maker, its wing 2.7 % narrower than the source's; windows, housings with their air intake, exhausts and landing gear drawn new beside the maker's photos.
# x metres behind the nose tip, y metres to the left, z metres above the ground.
import sys, os; HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(HERE + '/../..'); T = os.path.basename(HERE); sys.path.insert(0, ROOT + '/kit')
import math, numpy as np
from core import *; from loft import *; from skin import *; from surface import *; from engine import *; from gear import *; from small import *; from model import *; from more import *
M = Model(T, dict(exhaust=(.60, .595, .575))); part = M.part; LEN, SPAN, HEIGHT = 14.22, 17.65, 4.37
SX = 1.0057 # the source is 8 cm too short
NOSEBACK = curve([(0, 0), (.5, .02), (1.2, .10), (2.0, .20), (2.3, .21), (3.0, .21), (3.7, .12), (4.6, 0), (15, 0)]) # two air photos of the maker (seven windows, both spinners, the tips of the tail) say that the cockpit is 21 cm farther forward than in the source
def bx(x): return x * SX - float(NOSEBACK(min(x * SX, 14.9)))
def tab(t): return [(bx(float(p.split(':')[0])), float(p.split(':')[1])) for p in t.split()]
def tx(L): return [(x * SX, z) for x, z in L]

# ==== the body
B = Loft(top=tab('0:1.448 .01:1.478 .08:1.577 .15:1.627 .3:1.702 .5:1.778 .75:1.849 1:1.917 1.25:1.979 1.5:2.039 1.75:2.099 2:2.151 2.25:2.208 2.32:2.236 2.5:2.341 2.7:2.465 2.9:2.575 3.02:2.612 3.15:2.628 3.4:2.633 5:2.631 7:2.628 8:2.616 8.5:2.592 9:2.552 10:2.452 11:2.335 12:2.213 12.5:2.150 12.86:2.110'),
         bottom=tab('0:1.448 .01:1.419 .08:1.320 .15:1.269 .3:1.196 .5:1.140 .75:1.090 1:1.050 1.25:1.017 1.5:.990 1.75:.974 2:.963 2.5:.933 3:.898 3.6:.876 4.5:.874 6.5:.874 7:.888 7.5:.918 8:.972 8.5:1.048 9:1.133 9.5:1.225 10:1.322 10.5:1.425 11:1.532 11.5:1.645 12:1.765 12.5:1.888 12.78:1.965 12.86:2.015'),
         half=tab('0:0 .01:.034 .08:.149 .15:.202 .3:.277 .5:.362 .75:.437 1:.506 1.25:.565 1.5:.614 1.75:.655 2:.690 2.3:.727 2.6:.749 2.9:.766 3.2:.777 3.6:.785 6.5:.785 7:.777 7.5:.752 8:.712 8.5:.664 9:.610 9.5:.553 10:.492 10.5:.429 11:.363 11.5:.293 12:.219 12.5:.142 12.78:.090 12.86:.040'),
         widest=tab('0:1.448 .3:1.452 .5:1.475 1:1.495 1.5:1.475 2:1.462 2.4:1.44 2.7:1.46 3:1.52 3.6:1.58 7:1.60 8:1.62 8.5:1.67 9:1.74 10:1.86 11:1.95 12:2.02 12.86:2.065'),
         up=tab('0:2 .3:1.98 .75:2.0 1:2.1 1.25:2.45 1.5:2.8 2:3.3 2.35:3.6 2.6:3.6 3:3.45 3.6:3.35 7:3.35 8:3.25 9:3.0 10:2.8 11:2.6 12.86:2.2'), low=tab('0:2 .3:2.0 .5:2.6 .75:2.6 1:2.66 1.5:3.05 2:3.3 2.4:3.0 3:3.0 3.6:3.05 7:3.0 8:2.9 9:2.6 10:2.4 12.86:2.1'), round0=True)

# ==== the engine housings: a round cowl behind the propeller, under it a flat air intake that grows out of it, both melting into one deep body
EY, EZ = 2.615, 1.544
class Nac(Loft):
    """Cowl, intake and what lies between them, as one skin seen from a middle line between the two"""
    K = .045 # how softly they melt into each other
    LIPX = 1.880 # the skin begins here; the round cowl before it is a piece of its own
    cx = staticmethod(curve([(1.88, 1.262), (2.2, 1.29), (2.6, 1.36), (3.2, 1.40), (7, 1.30)]))
    scoop = [curve(v) for v in ([(1.88, .245), (2.1, .262), (2.4, .295), (2.8, .33), (3.2, .35), (3.6, .30), (3.7, .30)], [(1.88, 1.112), (2.1, 1.108), (2.4, 1.098), (2.8, 1.08), (3.7, 1.10)], [(1.88, .090), (2.1, .103), (2.4, .128), (2.8, .165), (3.2, .20), (3.7, .12)])] # half its width, the height of its middle, half its height
    neck = staticmethod(curve([(1.88, .105), (2.0, .145), (2.2, .225), (2.45, .315), (2.8, .36), (3.7, .36)]))
    def own(s, x, t):
        x, t = np.broadcast_arrays(A(x), A(t)); xx, tt = x.ravel(), t.ravel(); a = s.half(xx); w = s.widest(xx); up, dn = s.top(xx) - w, w - s.bottom(xx); nu, nl = s.up(xx), s.low(xx); c0 = s.centre(xx); co, si = np.cos(tt), np.sin(tt); sw, sz, sh = [f(np.clip(xx, 1.88, 3.7)) for f in s.scoop]; nk = s.neck(np.clip(xx, 1.88, 3.7)); on = xx < 3.7
        def d(r):
            y, z = np.abs(r * co), c0 + r * si; u = z - w; b, n = np.where(u >= 0, up, dn), np.where(u >= 0, nu, nl); m = (((y / a) ** n + (np.abs(u) / b) ** n) ** (1 / n) - 1) * np.minimum(a, b)
            e = np.hypot(np.maximum(y - (sw - sh), 0), z - sz) - sh; k = np.hypot(np.maximum(y - (nk - .03), 0), np.maximum(np.abs(z - (w + sz) / 2) - (w - sz) / 2, 0)) - .03
            def j(p, q, K): h = np.maximum(K - np.abs(p - q), 0) / K; return np.minimum(p, q) - h * h * K / 4
            return np.where(on, j(j(m, k, s.K), e, s.K), m)
        hi = np.full(xx.shape, .9); lo = np.zeros(xx.shape); found = np.zeros(xx.shape, bool)
        for r in np.linspace(.9, .0, 76): i = ~found & (d(np.full(xx.shape, r)) <= 0); lo[i] = r; found |= i; hi[~found] = r
        for _ in range(16): m = (lo + hi) / 2; i = d(m) <= 0; lo = np.where(i, m, lo); hi = np.where(i, hi, m)
        return ((lo + hi) / 2).reshape(x.shape)
ntab = lambda t: [tuple(map(float, p.split(':'))) for p in t.split()]
NTOP = ntab('1.715:1.790 1.80:1.818 1.9:1.838 2.0:1.858 2.15:1.883 2.3:1.897 2.5:1.897 2.75:1.888 3.0:1.875 3.3:1.855 3.6:1.830 4.0:1.784 4.4:1.718 4.8:1.640 5.2:1.555 5.5:1.484 5.8:1.402 6.05:1.325 6.25:1.262 6.42:1.200 6.47:1.178')
NHALF = ntab('1.715:.247 1.80:.277 1.9:.300 2.0:.318 2.15:.340 2.3:.355 2.5:.370 3.0:.388 3.6:.396 4.0:.390 4.4:.370 4.8:.338 5.2:.304 5.5:.280 5.8:.245 6.05:.20 6.25:.145 6.42:.062 6.47:.010')
NLOW = ntab('1.715:1.297 1.80:1.288 1.9:1.270 2.0:1.248 2.15:1.200 2.3:1.140 2.5:1.045 2.75:.935 3.0:.862 3.3:.826 3.6:.814 4.0:.818 4.4:.842 4.8:.872 5.2:.905 5.5:.938 5.8:.985 6.05:1.04 6.25:1.09 6.42:1.142 6.47:1.162')
NAC = Nac(NTOP, NLOW, NHALF, widest=ntab('1.715:1.544 2.0:1.54 2.5:1.50 3.0:1.44 3.6:1.36 4.4:1.30 5.2:1.24 6.47:1.17'), up=ntab('1.715:2 2.2:2.1 2.8:2.25 3.6:2.4 4.8:2.5 6.47:2.1'), low=ntab('1.715:2 2.2:2.15 2.6:2.6 3.0:3.2 3.6:3.7 4.4:3.7 5.2:3.3 6.47:2.1'), centre=[(x, float(Nac.cx(x))) for x in (1.7, 1.88, 2.2, 2.6, 3.2, 4.4, 5.2, 6.47)], x0=1.88, x1=6.47)
COWL = Loft(NTOP, NLOW, NHALF, widest=1.544, up=2., low=2.) # only its front is used

# ==== wing with winglets, tailplane, fin, keel
def wy(y): return y * .943 if y < 3.3 else 3.112 + (y - 3.3) * (8.60 - 3.112) / (8.83 - 3.3) if y < 8.83 else 8.60 + (y - 8.83) * (.225 / .231)
def rw(y, xf, zf, xb, zb, t): return (xf * SX, wy(y), zf, xb * SX, wy(y), zb, t)
WING = Surface([(4.03, .20, 1.135, 6.56, .20, 1.085, .140), rw(.9, 4.010, 1.123, 6.512, 1.071, .160), rw(2.3, 4.060, 1.252, 6.390, 1.205, .165), rw(3.2, 4.085, 1.333, 6.345, 1.287, .160), rw(3.6, 4.131, 1.368, 6.318, 1.325, .155), rw(4.0, 4.172, 1.404, 6.256, 1.363, .152), rw(6, 4.396, 1.594, 5.947, 1.562, .137), rw(8, 4.506, 1.784, 5.637, 1.762, .115), rw(8.62, 4.560, 1.845, 5.541, 1.826, .105), rw(8.80, 4.72, 1.895, 5.56, 1.88, .10), rw(8.93, 4.99, 1.985, 5.585, 1.975, .095), rw(9.0, 5.212, 2.17, 5.655, 2.165, .09), rw(9.061, 5.452, 2.43, 5.743, 2.428, .085)], kind='round')
TAIL = Surface(ribs([(0, 12.03 * SX, 4.228, 13.68 * SX, 4.226), (2.70, 13.074 * SX, 4.262, 13.906 * SX, 4.262), (2.785, 13.16 * SX, 4.263, 13.90 * SX, 4.263)], '0:.105 2.8:.10'), kind='round')
FIN = Surface([(a * SX, 0, z, b * SX, 0, z, t) for z, a, b, t in ((2.10, 10.03, 12.74, .070), (2.6, 10.50, 12.99, .082), (3.0, 10.87, 13.19, .090), (3.5, 11.35, 13.44, .098), (4.0, 11.82, 13.69, .108), (4.22, 12.03, 13.79, .110))], up=Y, kind='round')
KEEL = Surface([(a * SX, 0, z, b * SX, 0, z, t) for z, a, b, t in ((1.72, 12.20, 12.36, .10), (1.60, 11.45, 12.31, .040), (1.40, 10.35, 12.23, .024), (1.25, 9.45, 12.16, .018))][::-1] and [(9.10 * SX, 0, 1.40, 12.62 * SX, 0, 2.02, .016), (9.10 * SX, 0, 1.172, 12.40 * SX, 0, 1.672, .012)], up=Y, kind='flat')

# ==== the skin of the body with all that is cut into it. The first cut that covers a place has it
S = Skin(B, n=16, tol=.0045); zy = B.zy; cx_ = lambda L: [(bx(x), z) for x, z in L]
WS = [(bx(2.285), B.over(bx(2.285), .038)), (bx(2.290), B.over(bx(2.290), .22)), (bx(2.305), B.over(bx(2.305), .37)), (bx(2.335), B.over(bx(2.335), .50)), *zy(cx_([(2.385, 2.115), (2.455, 2.052), (2.52, 2.10), (2.66, 2.225), (2.80, 2.348), (2.868, 2.405)])), (bx(2.838), B.over(bx(2.838), .46)), (bx(2.795), B.over(bx(2.795), .30)), (bx(2.772), B.over(bx(2.772), .16)), (bx(2.765), B.over(bx(2.765), .038))]
WS = S.F.back(corners(S.F.to(WS), .03, 3))
TRI = zy(cx_([(2.60, 2.112), (2.617, 2.092), (2.87, 2.092), (2.905, 2.105), (2.912, 2.14), (2.908, 2.285), (2.893, 2.312), (2.862, 2.325), (2.835, 2.318), (2.70, 2.206), (2.612, 2.135)]))
DEE = zy(cx_([(2.985, 2.31), (2.972, 2.18), (2.985, 2.085), (3.02, 2.060), (3.10, 2.056), (3.21, 2.056), (3.29, 2.066), (3.355, 2.090), (3.398, 2.135), (3.415, 2.19), (3.410, 2.25), (3.385, 2.31), (3.34, 2.355), (3.28, 2.383), (3.20, 2.394), (3.10, 2.394), (3.03, 2.380), (2.998, 2.352)]))
S.cut('screen', WS, look='glass', seal=.022, step=.10); S.cut('tri', TRI, look='glass', seal=.016, step=.10); S.cut('dee', DEE, look='glass', seal=.018, step=.10)
W0, WS_, WN, WZ, WR = 3.935, .512, 7, 2.190, .192 # the seven round cabin windows on each side
WINDOWS = [W0 + i * WS_ for i in range(WN)]; circle = lambda x, z, r, n=16, q=1.: [(x + r * q * math.cos(a), z + r * math.sin(a)) for a in np.linspace(0, 2 * math.pi, n, endpoint=False)]
for i, x in enumerate(WINDOWS): S.cut(f'win{i}', zy(circle(x, WZ, WR)), look='glass', seal=.018, step=.15)
AFT = 9.00; S.cut('winaft', zy(circle(AFT, 2.13, .165, 16, .80)), look='glass', seal=.018, step=.15)
DX0, DX1, DZ0, DZ1 = 7.56, 8.24, 1.175, 2.485; S.cut('L1', zy(rounded(DX0, DX1, DZ0, DZ1, .10, 4)), 'doorL1', sides=(1,), step=.16)
NB = .185; NOSEBAY = [(.50, -HP), (.50, B.under(.50, .16)), (.62, B.under(.62, NB)), (2.14, B.under(2.14, NB)), (2.14, -HP)]; S.cut('nosebay', NOSEBAY, 'geardoorF*')
for z_ in (2.45, 1.86): S.line([(x, B.at(x, z_)) for x in np.linspace(3.45, 8.6, 12)]) # rows of corners above and below the windows keep the net even, and the light on it
S.root(WING, 'root wing')
out = S.build(part)
lining(part, 'doorL1', 'doorL1in', .05); jamb(part, out['L1'][1], 'jambL1', .08)
for n in 'LR': lining(part, 'geardoorF' + n, f'geardoorF{n}in', .016, 'pale', 'rubber')

# ==== wing, tail, fin
for sd in (1, -1):
    n = 'LR'[sd < 0]; WING.build(part, 'wings', (f'wing{n}t', f'wing{n}b'), sd, body=B, cols=(.0, .015, .05, .13, .26, .44, .66, .84, 1.), edge='0:.15 3:.15 8.3:.095 9.4:.05', edge_look='rubber', edge_to=(WING.at(0, 1.46), WING.at(0, 8.10)))
    TAIL.build(part, 'tailplane', (f'tail{n}t', f'tail{n}b'), sd, cols=(0, .06, .22, .52, 1), edge=.075, edge_look='rubber', edge_to=(TAIL.at(0, .18), TAIL.at(0, 2.66)))
FIN.build(part, 'fin', ('finL', 'finR'), 1, cols=(0, .015, .05, .14, .30, .52, .72, 1), tip=None, step=.5) # its front edge has no rubber boot: on the maker's photos the paint shines right round it
KEEL.build(part, 'keel', ('keelL', 'keelR'), 1, cols=(0, .06, .5, 1), tip='flat', step=1)
dorsal(part, FIN, B, tx([(8.45, 2.590), (8.9, 2.640), (9.6, 2.740), (10.3, 2.838), (10.78, 2.905), (10.95, 2.99)]), tx([(8.45, .015), (8.9, .05), (9.6, .075), (10.3, .09), (10.78, .098), (10.95, .10)]))
BULLET = Loft([(11.76, 4.228), (11.80, 4.265), (11.90, 4.300), (12.1, 4.338), (12.5, 4.360), (13.2, 4.360), (13.7, 4.338), (14.0, 4.300), (14.22, 4.250)], [(11.76, 4.228), (11.80, 4.190), (11.90, 4.150), (12.1, 4.110), (12.5, 4.085), (13.2, 4.085), (13.7, 4.112), (14.0, 4.150), (14.22, 4.205)], [(11.76, 0), (11.80, .035), (11.90, .070), (12.1, .105), (12.5, .128), (13.2, .125), (13.7, .095), (14.0, .055), (14.22, .018)], round0=True)
for sd, n in ((1, 'L'), (-1, 'R')): BULLET.shell(part('bullet'), 'bullet' + n, lambda p, d, i, j, sd=sd: (p[0] * sd, p[2]), tol=.005, n=6, sweep=(-90, 90) if sd > 0 else (90, 270), ends=False)

# ==== engine housings: made round y = 0, then put on both sides
nac = Parts(); NS = Skin(NAC, n=16, tol=.005, refine=(.007, 15), most=500); NS.ring(3.02)
BAY = [(4.08, .0), (4.08, .20), (4.16, .245), (5.50, .225), (5.56, .18), (5.56, .0)]; BAYU = [(4.08, -HP), *NAC.yu(BAY[1:-1]), (5.56, -HP)]; NS.cut('mainbay', BAYU, 'geardoorM*')
nout = NS.build(nac, 'nacelle', place='nac')
# the front of the skin at the intake: the kit closes it with a lid; here only the wall between cowl and intake stays
o = nac['nacelle']; o.T = [t for t in o.T if not (np.abs(t[0][:, 0] - NAC.LIPX) < 1e-4).all()]
rim = NAC.P(NAC.LIPX, np.radians(np.linspace(-180, 180, 73)))[:-1]; SW2, SZ, SH = [float(f(NAC.LIPX)) for f in NAC.scoop]
def stadium(w, h, z, n=7): k = w - h; return [(k + h * math.cos(a), z + h * math.sin(a)) for a in np.radians(np.linspace(-90, 90, n))] + [(-k + h * math.cos(a), z + h * math.sin(a)) for a in np.radians(np.linspace(90, 270, n))]
mouth = stadium(SW2 - .003, SH - .003, SZ); L_ = [(p[1], p[2]) for p in rim]; V, T_, _ = cdt([], [L_ + L_[:1], mouth + mouth[:1]]); cr = float(COWL.half(NAC.LIPX)) - .01
for t in T_:
    c = np.mean([V[i] for i in t], 0)
    if inside(c, L_) and not inside(c, mouth) and not all(math.hypot(V[i][0], V[i][1] - 1.544) < cr for i in t): P = [(NAC.LIPX, *V[i]) for i in t]; o.tri(P, [-X] * 3, 'white', 'nacL' if c[0] > 0 else 'nacR', [(p[1], p[2]) for p in P], out=-X)
# the polished lip of the intake, round its edge, and the dark duct behind it
def rings(rows, mat, name, hollow=False): G = np.array([[(x, y, z) for y, z in (lambda q: q + q[:1])(stadium(w, h, SZ))] for x, w, h in rows]); lk, pl, uv = looks(mat); return G, lk, pl, uv
w0, h0 = SW2, SH; LIP = [(1.905, w0 + .004, h0 + .004), (1.872, w0 + .003, h0 + .003), (1.850, w0 - .004, h0 - .004), (1.840, w0 - .013, h0 - .013), (1.846, w0 - .022, h0 - .022), (1.870, w0 - .027, h0 - .027)]
G, lk, pl, uv = rings(LIP, 'metal', 'lip'); mid_ = np.array([[(1.872, y, z) for y, z in (lambda q: q + q[:1])(stadium(w0 - .013, h0 - .013, SZ))]] * len(LIP)); grid(nac('lip', 50), G, mid_, lk, pl, uv, close=True)
G, *_ = rings([(1.870, w0 - .027, h0 - .027), (1.98, w0 - .032, h0 - .034), (2.12, w0 - .05, h0 - .045)], 'dark', 'duct'); grid(nac('duct', 50), G, np.array([[(g[0][0], 0, SZ)] * len(g) for g in G]), 'duct', close=True, hollow=True); nac('duct').fan([p for p in G[-1][:-1]], 'dark', -X)
# the round cowl before it
def cuv(p, n, i, j, h): return (p[0] * (1 if h == 'L' else -1), math.atan2(p[2] - 1.544, abs(p[1]) + 1e-9) * .3)
for h, (a, b) in (('L', (-90, 90)), ('R', (90, 270))): COWL.shell(nac('nacelle', 40), 'nac' + h, lambda p, n, i, j, h=h: cuv(p, n, i, j, h), xs=[1.7155, 1.75, 1.80, 1.86, 1.905], n=12, sweep=(a, b), ends=False)
disc(nac('cowlback', 40), (1.7165, 0, EZ), .245, -X, 'dark', 24)
# spinner: a short drum and a pointed cone with a line between them
SP = [(-.470, .004), (-.42, .060), (-.35, .108), (-.27, .152), (-.19, .188), (-.12, .213), (-.080, .2215), (-.02, .230), (-.004, .231), (-.004, .20)]; lk, pl, uv = looks('metal'); lathe(nac('spinner', 32), SP, (1.708, 0, EZ), X, 20, lk, exact=True, place=pl, uv=uv)
# two exhausts that come out of the sides of the cowl and bend back
for sd in (1, -1):
    e = nac('exhaust', 50); lk, pl, uv = looks('exhaust'); PE = [(2.115, .22, 1.530, .135, .092), (2.085, .33, 1.532, .130, .092), (2.075, .41, 1.532, .112, .090), (2.105, .485, 1.531, .096, .088), (2.185, .530, 1.530, .086, .087), (2.285, .545, 1.529, .080, .086), (2.350, .548, 1.529, .080, .086)]
    pipe(e, PE, 10, 'exhaust', sd, hollow=False); IE = [(2.350, .548, 1.529, .073, .079), (2.25, .543, 1.529, .072, .078)]; pipe(e, IE, 10, 'dark', sd, hollow=True); q = side(hoop(IE[1][:3], IE[1][3], IE[1][4], (1, .05, 0), np.radians(np.linspace(-180, 180, 11))), sd); e.fan(list(q[:-1]), 'dark', X); r0, r1 = [side(hoop(PE[-1][:3], w, h, (1, .05, 0), np.radians(np.linspace(-180, 180, 11))), sd) for w, h in ((.080, .086), (.073, .079))]
    for i in range(10): e.quad([r0[i], r0[i + 1], r1[i + 1], r1[i]], None, 'steel', out=X)
    box(nac('nacsmall', 30), (2.03, .275 * sd, 1.40), .035, .02, .012, 'dark') # the drain below the exhaust
# air scoops on top: one behind the spinner, a flat dark inlet, one at the fire wall
a = nac('nacsmall', 30); pad(a, (1.93, 0, NAC.z_top(1.93)), Z, .06, .15, .022, top=.6); pad(a, (2.95, .20, NAC.z_top(2.95, .20)), unit(A([0, .35, 1])), .12, .06, .03); blade(a, (2.75, -.12, NAC.z_top(2.75, .12)), Z, .10, .06, .5, .6, .012); blade(a, (4.35, .02, NAC.z_top(4.35)), Z, .10, .05, .5, .5, .012)
for sd in (1, -1):
    n = 'LR'[sd < 0]
    for k, p in nac.items():
        name = f'geardoorM{n}{"o" if k[-1] == "L" else "i"}' if k.startswith('geardoorM') and sd > 0 else f'geardoorM{n}{"i" if k[-1] == "L" else "o"}' if k.startswith('geardoorM') else k + n
        q = part(name, p.crease)
        for P, N, mat, place, uv_ in p.T:
            if place and place[:3] == 'nac': h = 'o' if (place[3] == 'L') == (sd > 0) else 'i'; place = f'eng{n}{h}'
            q.T.append((P + [0, EY * sd, 0], N, mat, place, uv_))

# ==== landing gear, made with the gear down
RW, WW = .237, .165; AX = A([5.335, EY, RW - .008]); leg = {}
for sd in (1, -1):
    n = 'LR'[sd < 0]; q = lambda p: side(p, sd); g = part('gear' + n, 35); TOPM = A([5.30, EY, 1.13])
    for k in (1, -1): wheel(part, 'wheel' + n + 'oi'[k < 0], q(AX + [0, .155 * k, 0]), RW, WW, .115, 24, sd * k, holes=6, light=True)
    oleo(g, q(TOPM - [0, 0, .10]), q(AX), .048, .033, .60); tube(g, [q(AX - [0, .12, 0]), q(AX + [0, .12, 0])], .030, 'leg', 10); links(g, q((5.31, EY, .60)), q((5.335, EY, .30)), (.13, 0, 0), .035, .011)
    for k in (1, -1): tube(g, [q((5.27, EY + .19 * k, 1.14)), q((5.305, EY + .03 * k, .80))], [.026, .022], 'leg', 8) # the legs of the V at its top
    tube(g, [q((5.27, EY - .20, 1.14)), q((5.27, EY + .20, 1.14))], .028, 'leg', 8); hose(g, [q((5.36, EY + .03, 1.05)), q((5.37, EY + .05, .72)), q((5.44, EY + .02, .50)), q((5.36, EY + .05, .28))], .007)
    leg[sd] = M.turn(f'(gear{n}$|wheel{n}[oi])', f'gear/{1 if sd > 0 else 2}', [(0, 98), (1, 0)], q((5.27, EY - .1, 1.14)), q((5.27, EY + .1, 1.14)), q(AX), -X); telescope(M, 'gearstay' + n, q((4.62, EY, 1.24)), q((5.285, EY, .80)), leg[sd], .020)
    E = nout['mainbay']; well(part, [p + [0, EY * sd, 0] for p in bothsides(E[1], E[-1])], 1.32, 'mainwell' + n, .95)
    for h, k in (('o', 1), ('i', -1)):
        name = f'geardoorM{n}{h}'; lining(part, name, name + 'in', .012, 'pale', 'rubber'); s_ = k * sd; e0, e1 = [min(E[s_], key=lambda p: np.hypot(p[0] - x, (abs(p[1]) - w) * 9)) + [0, EY * sd, 0] for x, w in ((4.16, .245), (5.50, .225))]
        M.turn(name, f'gear/{1 if sd > 0 else 2}', [(0, 0), (.22, 92), (1, 92)], e0, e1, (4.8, EY * sd, .82), -Z)
RN = .283; AXN = A([.387, 0, RN - .008]); wheel(part, 'wheelF', AXN, RN, .165, .135, 24, nose=True, light=True); G = part('gearF', 35); PN = A([.60, 0, 1.20]); KN = A([.425, 0, .66])
tube(G, [KN + [0, .05, .01], KN + [0, -.05, 0], (.432, -.105, .60), (.418, -.128, .50), AXN + [0, -.128, 0]], [.034, .036, .034, .030, .028], 'leg', 9); disc(G, AXN + [0, -.160, 0], .036, -Y, 'leg', 10); tube(G, [AXN - [0, .158, 0], AXN + [0, .07, 0]], .020, 'steel', 8); oleo(G, PN + (KN - PN) * .10, KN, .044, .031, .66); links(G, (.475, 0, .86), (.43, 0, .67), (.12, 0, .02), .032, .010)
for k in (1, -1): tube(G, [(.615, .135 * k, 1.235), (.53, .02 * k, .98)], [.024, .020], 'leg', 8)
tube(G, [(.615, -.145, 1.235), (.615, .145, 1.235)], .024, 'leg', 8)
for k in (1, -1): lamp(G, (.505, .098 * k, 1.165), -X, .058); tube(G, [(.52, .098 * k, 1.165), (.60, .07 * k, 1.16)], .018, 'leg', 6)
lamp(G, (.43, 0, 1.015), -X, .052); tube(G, [(.44, 0, 1.015), (.53, 0, 1.0)], .018, 'leg', 6)
nose = M.turn('(gearF$|wheelF)', 'gear/0', [(0, 95), (1, 0)], (.615, .1, 1.235), (.615, -.1, 1.235), AXN, X); telescope(M, 'gearstayF', (1.35, 0, 1.30), (.49, 0, .88), nose, .017)
well(part, bothsides(out['nosebay'][1], out['nosebay'][-1]), 1.46, 'nosewell', .93)
for sd in (1, -1): n = 'LR'[sd < 0]; H = out['nosebay'][sd]; a_, b_ = [min(H, key=lambda p: np.hypot(p[0] - x, (abs(p[1]) - NB) * 9)) for x in (.62, 2.14)]; M.turn(f'geardoorF{n}', 'gear/0', [(0, 0), (.22, 88), (1, 88)], a_, b_, (1.4, 0, 1.0), -Z)

# ==== the door with its steps
sill = B.on((DX0 + DX1) / 2, DZ0)[0]; M.turn('doorL1', 'door/L1', [(0, 0), (1, 136)], (DX0, sill[1] - .02, sill[2]), (DX1, sill[1] - .02, sill[2]), (7.9, .8, 2.4), Y)
stairs(M, 'L1', DX0 + .07, DX1 - .07, (sill[1] + .34, 1.02), (sill[1] + .95, .48), 4, .17, high=.13, rails=[[(x, sill[1] + .22, 1.12), (x, sill[1] + .44, 1.52), (x, sill[1] + 1.05, .92), (x, sill[1] + .93, .50)] for x in (DX0 + .06, DX1 - .06)])

# ==== small things
a = part('aerials', 30); top = lambda x: B.on(x, B.z_top(x) - 1e-3)
dome(a, (3.95, 0, B.z_top(3.95) - .004), Z, .055, .03, 'white', 10); pad(a, (4.55, 0, B.z_top(4.55)), Z, .42, .15, .045); pad(a, (5.75, .10, B.z_top(5.75, .10)), Z, .20, .11, .03); blade(a, (6.35, 0, B.z_top(6.35)), Z, .09, .09, .6, .5, .012); blade(a, (7.10, 0, B.z_top(7.10)), Z, .34, .32, .42, .62, .022); blade(a, (2.95, 0, B.z_low(2.95)), -Z, .20, .22, .8, .15, .02); blade(a, (9.25, 0, B.z_low(9.25)), -Z, .14, .13); blade(a, (7.0, 0, B.z_low(7.0)), -Z, .22, .16)
dome(part('beacons'), (6.75, 0, B.z_low(6.75)), -Z, .05, .065); dome(part('beacons'), (13.05, 0, 4.355), Z, .042, .05)
for sd in (1, -1):
    x = .72; t = B.under(x, .19); pitot(a, side(B.P(x, t), sd), side(B.N(x, t), sd), .10, .27, .013)
    for y0, y1 in ((.0, .16),): blade(a, side(FIN.on(11.56, 3.05, 1, 2)[0], sd), Y * sd, .40, .15, .75, .35, .014)
    Lw = [(2.115, B.over(2.115, .10)), (2.32, B.over(2.32, .10)), (2.49, B.over(2.49, .10))]; wiper(a, [side(B.P(x, t), sd) for x, t in Lw], side(B.N(2.35, B.over(2.35, .1)), sd), arm=[side(B.P(x, t), sd) for x, t in ((2.04, B.over(2.04, .13)), (2.33, B.over(2.33, .115)))])
    wicks(a, WING, (6.4, 7.7), sd=sd); wicks(a, TAIL, (2.2,), sd=sd); glass_cover(part('winglamp'), WING, 7.92, 8.08, .05, sd)
for sd in (1, -1): # the louvres on both sides of the nose
    for i in range(6):
        x = .80 + .026 * i; tube(part('vents', 30), [side(B.on(x + .012 * k, 1.355 + .27 * k, 1, .001)[0], sd) for k in (0, .5, 1)], .0065, 'rim', 3, caps=False)
handle(part('doorL1handle', 30), *B.on(DX0 + .14, 1.70), .13)
M.info.update(windows=WINDOWS, len=LEN, span=SPAN)
if __name__ == '__main__':
    import look; M.layout(); M.write(ROOT)
    M.config(ROOT, {'L1': ('stairs', 5, dict(deep=1.2))}, (LEN, SPAN), halfwidth=.86)
    st = {'gear': 1, 'door': 0}; look.sheet([look.picture(M, look.around(M, k, size=(1000, 600)), state=st, clay=len(sys.argv) > 1 and sys.argv[1] == 'clay') for k in ('left', 'front', 'top', '3/4', '3/4back', 'below')], ROOT + '/shots/b350_first.png', 2); print(look.wrong(M)[:12])
