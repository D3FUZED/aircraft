# hull.py: the body of the Phenom 300 as one smooth function: a round body, the deep belly under the wing and the stub of the wing itself, melted into each other. Where they meet the skin is a hollow curve, as on the real one.
# x metres behind the nose tip, y to the left, z above the ground. The numbers were measured; the lines run smoothly through the measured points (each within a centimetre), because every small step in a measured row shows as a dent in the light.
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../kit'))
import math, numpy as np
from core import *; from loft import Loft
from scipy.interpolate import LSQUnivariateSpline
# x, top, lowest with the belly, lowest of the round body, half width
ROWS = [(0, 1.06, 1.06, 1.06, 0), (.03, 1.165, .97, .97, .096), (.06, 1.189, .936, .936, .141), (.1, 1.221, .926, .926, .183), (.15, 1.257, .914, .914, .232), (.2, 1.285, .906, .906, .268), (.3, 1.341, .895, .895, .323), (.4, 1.393, .892, .892, .369), (.5, 1.439, .889, .889, .413), (.6, 1.484, .887, .887, .45), (.8, 1.567, .882, .882, .513), (1, 1.645, .882, .882, .567), (1.2, 1.724, .882, .882, .614), (1.4, 1.798, .882, .882, .652), (1.6, 1.873, .886, .886, .688), (1.8, 1.943, .893, .893, .721), (1.9, 1.99, .896, .896, .731), (2, 2.07, .899, .899, .742), (2.1, 2.14, .901, .901, .752), (2.2, 2.2, .904, .904, .762), (2.3, 2.27, .906, .906, .771), (2.4, 2.33, .909, .909, .78), (2.5, 2.393, .911, .911, .79), (2.6, 2.455, .912, .912, .796), (2.7, 2.5, .913, .913, .801), (2.8, 2.536, .913, .913, .807), (2.9, 2.573, .914, .914, .812), (3, 2.6, .915, .915, .818), (3.1, 2.618, .917, .917, .822), (3.3, 2.642, .922, .922, .829), (3.5, 2.65, .926, .926, .837), (3.75, 2.662, .935, .935, .846), (4, 2.67, .938, .938, .853), (4.25, 2.674, .928, .94, .854), (4.5, 2.678, .868, .943, .855), (5, 2.688, .78, .953, .857), (5.5, 2.702, .679, .967, .857), (6, 2.708, .598, .973, .857), (6.5, 2.718, .545, .983, .857), (7, 2.729, .489, .994, .857), (7.5, 2.738, .464, 1.003, .857), (8, 2.749, .5, 1.014, .857), (8.5, 2.76, .567, 1.025, .857), (9, 2.775, .646, 1.06, .855), (9.5, 2.785, .77, 1.095, .847), (10, 2.79, .909, 1.13, .825), (10.5, 2.785, 1.047, 1.187, .783), (11, 2.775, 1.194, 1.244, .718), (11.5, 2.76, 1.301, 1.301, .628), (12, 2.735, 1.4, 1.4, .513), (12.5, 2.7, 1.5, 1.5, .386), (13, 2.655, 1.642, 1.642, .263), (13.5, 2.611, 1.792, 1.792, .175), (13.8, 2.585, 1.875, 1.875, .13), (14.0, 2.56, 1.915, 1.915, .094), (14.1, 2.542, 1.95, 1.95, .08), (14.2, 2.51, 2.043, 2.043, .05), (14.26, 2.465, 2.145, 2.145, .03), (14.29, 2.34, 2.34, 2.34, 0)]
END = ROWS[-1][0]
def way(x, c=.5, d=.25): x = np.clip(A(x), 0, END); return np.sqrt(x * (x + c)) - np.sqrt((END - x) * (END - x + d)) # a measure along the body in which both round ends are straight lines
def smooth(x, y, knots, w=None): # one curve with two smooth derivatives; few knots: smoother
    q = way(x); f = LSQUnivariateSpline(q, y, way(A(knots)), w=w); return lambda v: f(way(v))
_x, _t, _f, _l, _h = [A([r[k] for r in ROWS]) for k in range(5)]; _w = np.where((_x < .001) | (_x > END - .001), 60, 1.)
TOP = smooth(_x, _t, [.12, .6, 1.4, 1.78, 1.92, 2.06, 2.6, 2.9, 3.2, 4.2, 9, 12, 13.7, 14.15], _w)
LOW = smooth(_x, _l, [.08, .35, 1.2, 3, 5.5, 9, 11.5, 12.8, 13.6, 14.0, 14.2], _w)
HALF = smooth(_x, _h, [.12, .8, 2, 3.5, 7.5, 9.5, 11.6, 12.6, 13.2, 13.8], _w)
WIDEST = smooth(*map(A, zip((0, 1.06), (.1, 1.059), (.5, 1.12), (1, 1.187), (1.8, 1.334), (2.6, 1.591), (3.3, 1.713), (4, 1.752), (6, 1.788), (8, 1.829), (10, 1.927), (11.5, 2.03), (12.6, 2.133), (13.6, 2.251), (14.1, 2.319), (END, 2.34))), [1, 2.6, 4, 9, 12.5])
UP = curve('0:2 1:2.05 1.9:2.12 2.5:2.28 3.0:2.38 3.4:2.26 4.0:2.08 4.8:2.05 8:2.05 10:2 14:2'); DOWN = curve('0:2 .5:2.15 1:2.25 1.8:2.35 2.6:2.42 3.3:2.5 4:2.6 8.5:2.6 10:2.3 11.5:2.02 12.6:1.85 13.6:1.7 14.1:1.8')

# ---- the wing's section: long and flat on top, thickest far back, then falling fast to the flap. Shares of the chord, and heights as shares of the thickness above the line from front to back edge
FOIL = A([(0, 0, 0), (.0025, .068, -.068), (.01, .135, -.133), (.03, .228, -.215), (.06, .312, -.288), (.10, .388, -.352), (.15, .447, -.410), (.25, .484, -.460), (.38, .500, -.432), (.50, .520, -.320), (.58, .520, -.222), (.66, .475, -.142), (.75, .360, -.086), (.85, .195, -.055), (.93, .082, -.032), (1, 0, 0)]) # the rear half of its underside is nearly flat: the door of the leg starts there at z .93 to 1.0 in three photos
_u = PchipInterpolator(np.sqrt(FOIL[:, 0]), FOIL[:, 1]); _d = PchipInterpolator(np.sqrt(FOIL[:, 0]), FOIL[:, 2])
def section(c): c = np.sqrt(np.clip(A(c), 0, 1)); return _u(c), _d(c) # the upper and the lower line

# ---- under the wing: one full body that carries the wing. Its side leaves the round body at a clear line, stands nearly upright, bulges forward round the root of the wing and dies away long behind it (photos 52764209817, 15537899258, 51317168671, 54753978593)
# x, lowest (without the ridge), half width, height of its widest place, how round it is below (2: an ellipse, less: flatter sides that slope up)
FAIR = [(4.18, .938, .06, .955, 2.0), (4.35, .915, .33, .968, 2.0), (4.5, .872, .48, .975, 2.0), (4.75, .822, .63, .985, 2.0), (5.0, .780, .712, .98, 2.0), (5.5, .688, .785, .95, 2.0), (6.0, .612, .862, .91, 1.95), (6.5, .558, .902, .87, 1.9), (7.0, .525, .915, .85, 1.9), (7.5, .513, .93, .84, 1.9), (8.0, .528, .925, .85, 1.9), (8.5, .588, .90, .875, 1.95), (9.0, .664, .855, .905, 2.0), (9.5, .775, .785, .965, 2.0), (10.0, .907, .72, 1.075, 2.05), (10.5, 1.048, .65, 1.205, 2.1), (11.0, 1.20, .53, 1.33, 2.1), (11.4, 1.37, .24, 1.44, 2.1)]
CREASE = '4.18:.95 4.35:.99 4.5:1.04 4.75:1.115 5:1.18 5.3:1.255 5.6:1.32 6:1.385 6.5:1.43 7:1.45 8.7:1.455 9.5:1.46 10.5:1.47 11:1.46 11.4:1.46' # height of the line where it leaves the round body
RIDGE = (7.42, .62, .80, .20, .10) # the boat-shaped keel between the wheels: its deepest place, how far it runs forward and back from there, half its width, how deep it hangs
COLLAR = .50, .45, .03 # in front of the seal the front edge of the wing turns: so many metres forward for each metre towards the middle, as far as so many metres (e300med-186), and a trace thicker there: a round finger that ends on the side of the fairing with an edge above and below (52764209817, 15537899258)
SHELF = '.0:.55 .66:.55 .74:.46 .80:.33 .86:.21 .92:.125 .98:.06 1.03:.02 1.06:.01' # and backwards behind it: by y how far its rear edge is carried on (52204698776, 51317168671, 51704871228)
WAIST = curve('7.8:1.05 8.3:.92 8.6:.845 8.9:.755 9.1:.682 9.32:.598 9.5:.556 9.7:.541 10.4:.536 11.5:.543 11.85:.555 12.1:.60 12.5:.72') # beside the engines the side is cut back to this half width (e300med-186: a straight line along the pylon, and in front of it the side turns in by 4 dm on the metre)
HOLLOW = 1.32, 2.27, .60, .67, 3.0, 2.3, .05, .15 # that cut is an egg lying beside the body: y and z of its middle, how far up and down it reaches, how square it is there, and how wide its soft shoulder is below and above the pylon. Its foot is a wide round just above z 1.6 (52765239903, 54753978593)
LAMPSTEP = curve('4.30:0 4.42:-.55 4.54:-1 4.60:-.25 4.66:.75 4.74:1 4.95:0') # the skin round the four landing lamps is tilted forward: from the front one sees windows 6 cm high (52764209817, 51771356990)
SEAL = 1.05; SEALY = curve('5.7:1.078 5.93:1.074 6.15:1.056 6.55:1.034 7.2:1.02 7.9:1.027 8.45:1.043 8.9:1.06 9.2:1.06') # y of the black seal where wing and body meet: about here, and by x: it is a curve (e300med-186, five photos)
def soft(a, b, k): # the smaller of two distances; where they differ by less than k the two shapes run into each other without a step in the light
    h = np.maximum(k - np.abs(a - b), 0) / np.maximum(k, 1e-6); return np.minimum(a, b) - h ** 3 * k / 6
def egg(y, z, a, zc, up, dn, nu, nd): # how far a place is outside a rounded section, measured along the line from its middle
    v = z - zc; b = np.where(v >= 0, up, dn); n = np.where(v >= 0, nu, nd); a, b = np.maximum(a, 1e-5), np.maximum(b, 1e-5); k = ((np.abs(y) / a) ** n + (np.abs(v) / b) ** n) ** (1 / n); return np.hypot(y, v) * (1 - 1 / np.maximum(k, 1e-6)) + np.where(k < 1e-6, -np.minimum(a, b), 0)

def curves(R, lams): # a table along the body as smooth lines; more points where it begins
    from scipy.interpolate import make_smoothing_spline
    R = A(R); a, b = R[0, 0], R[-1, 0]; w = lambda x: np.sqrt(np.maximum((np.clip(x, a, b) - a) * (np.clip(x, a, b) - a + 1.2), 0)); return [(lambda f: lambda x: np.maximum(f(w(x)), 1e-3))(make_smoothing_spline(w(R[:, 0]), R[:, k + 1], lam=l)) for k, l in enumerate(lams)]
class Hull(Loft):
    """The skin of the body. wing: (y) -> front edge x, z, back edge x, z, thickness in metres: the wing's own lines carried on to the middle, so that the stub that is part of the body is exactly the wing"""
    def __init__(s, wing=None):
        super().__init__(TOP, LOW, HALF, widest=WIDEST, up=UP, low=DOWN, x0=0., x1=END); s.wing = wing; s.bx = (4.18, 11.4); s.crease = cr = curve(CREASE); R = []
        wall = lambda x, z: s.half(x) * np.clip(1 - np.clip((s.widest(x) - z) / (s.widest(x) - s.bottom(x)), 0, 1) ** s.low(x), 0, 1) ** (1 / s.low(x)) # half width of the round body at this height
        for x, lo, w, zc, n in FAIR: # so high that its side meets the round body at the line
            c = float(cr(x)); k = min(.985, float(wall(x, c)) / w); R.append((x, lo, w, zc, max(.03, (c - zc) / (1 - k ** 2.4) ** (1 / 2.4)), n))
        s.b = curves(R, (2e-5, 1e-4, 2e-4, 6e-4, 1e-4)); s.shelf = curve(SHELF)
        s.ka = curve('4.18:.004 4.5:.02 5.0:.03 6.0:.035 8.5:.04 9.5:.05 10.2:.08 10.9:.10 11.4:.10'); s.zw = curve('5.5:.93 6.0:.97 6.6:1.02 8:1.0 9:.95 10:.95'); s.kw = curve('5.2:.10 5.6:.17 6.1:.21 6.6:.24 8.6:.24 9.2:.19 10.0:.12') # how wide the hollow is where it leaves the round body, and where the wing comes out of it
        m = curve([(0, 0), (3.0, 0), (4.2, .42), (4.9, .56), (5.6, .68), (6.2, .74), (7.0, .80), (7.6, .88), (8.0, .95), (8.3, .97), (8.8, .955), (9.2, .94), (9.6, .92), (9.9, .88), (10.2, .80), (10.6, .66), (11.2, .46), (11.9, .10), (12.3, 0), (END, 0)]); s.centre = lambda x: s.widest(x) - m(x) # rays start lower under the wing, so that they see the hollow above it
    def round_(s, x, y, z): # the body alone, with the shallow hollow in its side beside the engine
        d = egg(y, z, s.half(x), s.widest(x), s.top(x) - s.widest(x), s.widest(x) - s.bottom(x), s.up(x), s.low(x)); m = (x > 7.8) & (x < 12.5)
        if not m.any(): return d
        cy, cz, up, dn, nu, nd, k, k2 = HOLLOW; k = k + (k2 - k) * np.clip((z[m] - 2.18) / .27, 0, 1); w = WAIST(x[m] - .20 * np.clip((2.32 - z[m]) / .5, 0, 1)); e = egg(np.abs(y[m]) - cy, z[m], cy - w, cz, up, dn, nu, nd); d = d.copy(); d[m] = -soft(-d[m], e, k); return d
    def pieces(s, x, y, z): # the fairing and the wing's stub, each alone: where they are equal lies the crease between them
        Y_ = np.abs(y); lo, w, c, h, n_ = [f(x) for f in s.b]; return egg(Y_, z, w, c, h, np.maximum(c - lo, 1e-3), 2.4, n_), s.slab(x, Y_, z)
    def F(s, x, y, z): # below 0 inside
        m = (x > 4.30) & (x < 4.95) & (z < 1.0)
        if m.any(): z = np.where(m, z + .0165 * LAMPSTEP(x) * np.clip((.60 - np.abs(y)) / .14, 0, 1) ** 1.5, z)
        d = s.round_(x, y, z); m = (x > s.bx[0]) & (x < s.bx[1])
        if not m.any(): return d
        X_, Y_, Z_ = x[m], np.abs(y[m]), z[m]; lo, w, c, h, n_ = [f(X_) for f in s.b]; a, b1, b2, e, t = RIDGE; k = np.maximum(1 - ((X_ - a) / np.where(X_ < a, b1, b2)) ** 2 - (Y_ / e) ** 2, 0); g = egg(Y_, Z_ + t * k * (Z_ < c), w, c, h, np.maximum(c - lo, 1e-3), 2.4, n_)
        if s.wing is not None:
            n = (X_ > 5.0) & (X_ < 11.0) & (Y_ > .12)
            if n.any(): g = g.copy(); g[n] = soft(g[n], s.slab(X_[n], Y_[n], Z_[n]), s.kw(X_[n]) * (.2 + .8 * np.clip((Z_[n] - s.zw(X_[n])) / .22, 0, 1) ** 1.5))
        d = d.copy(); d[m] = soft(d[m], g, s.ka(X_)); return d
    def slab(s, x, y, z): # the wing carried on into the body: it grows forward into a full round collar and backwards into a shelf that tapers
        def q(x, y, z):
            Y0 = SEALY(x); xf, zf, xb, zb, t = s.wing(np.minimum(y, SEAL + .1)); L = xb - xf; c = (x - xf) / L; f, r, g = COLLAR; k = np.clip((Y0 - y) / r, 0, 1); f = f * r * (1 - np.sqrt((1 - k) ** 2 + .0004)) / L; t = t * (1 + g * k * np.clip((.35 - c) / .3, 0, 1)); e = s.shelf(np.minimum(y, 1.06)) / L
            q_ = np.clip(c / .45, 0, 1); i = np.where(c < .45, c + f * (1 - q_ * q_ * (3 - 2 * q_)), np.where(c > .85, .85 + (c - .85) * .15 / (.15 + e), c)); u, d = section(np.clip(i, 0, 1)); h = (u - d) / 2 + .055 * np.clip((1.0 - y) / .10, 0, 1) ** 2 * np.clip((i - .8) / .15, 0, 1)
            return ((z - zf - (zb - zf) * c - (u + d) / 2 * t) / t) ** 2 - h * h - np.where(i < 0, 1.88 * i, np.where(i > 1, -3 * (i - 1), 0)) # above and below 0: the square of half its height there
        e = 2e-3; v = q(x, y, z); g = np.sqrt(((q(x + e, y, z) - v) / e) ** 2 + ((q(x, y + e, z) - v) / e) ** 2 + ((q(x, y, z + e) - v) / e) ** 2); return v / np.maximum(g, 1e-3)
    def r(s, x, t):
        x, t = np.broadcast_arrays(A(x), A(t)); x = np.clip(x, 0, END); c, q, zc = np.cos(t), np.sin(t), s.centre(x); lo, hi = np.zeros(x.shape), np.full(x.shape, 2.2)
        hi = np.minimum(hi, SEALY(x) / np.maximum(np.abs(c), 1e-9)); sh = x.shape; x_, c_, q_, z_, lo, hi = [np.atleast_1d(v).ravel() for v in (x, c, q, zc, lo, hi)]; lo, hi = lo.copy(), hi.copy()
        for _ in range(9): m = (lo + hi) / 2; i = s.F(x_, m * c_, z_ + m * q_) <= 0; lo = np.where(i, m, lo); hi = np.where(i, hi, m)
        a, b = s.F(x_, lo * c_, z_ + lo * q_), s.F(x_, hi * c_, z_ + hi * q_)
        for _ in range(6): # then straight at it: the function is nearly a distance
            m = np.where((a <= 0) & (b > 0), lo - a * (hi - lo) / np.where(b - a > 1e-12, b - a, 1), (lo + hi) / 2); m = np.clip(m, lo, hi); v = s.F(x_, m * c_, z_ + m * q_); i = v <= 0; a2, b2 = np.where(i, v, a * .5), np.where(i, b * .5, v); lo, hi, a, b = np.where(i, m, lo), np.where(i, hi, m), a2, b2
        return m.reshape(sh)
    def N(s, x, t): # from the function itself: at the seal it knows nothing of the wing's cut end, so the light runs on into the wing
        P = s.P(x, t); sh = P.shape; p = P.reshape(-1, 3); e = 1.5e-3; L = np.clip(p[:, 0], 2e-3, END - 2e-3); f = lambda a, b, c: s.F(np.clip(L + a, 1e-5, END - 1e-5), p[:, 1] + b, p[:, 2] + c); n = np.stack([f(e, 0, 0) - f(-e, 0, 0), f(0, e, 0) - f(0, -e, 0), f(0, 0, e) - f(0, 0, -e)], -1); return unit(n).reshape(sh)
    fine = (181, 640)
    def P(s, x, t):
        x, t = np.broadcast_arrays(A(x), A(t)); x = np.clip(x, s.x0, s.x1)
        if x.size > 9000: # large tables are kept from one run to the next
            import hashlib, inspect; h = os.path.dirname(os.path.abspath(__file__)); k = hashlib.md5(open(h + '/hull.py', 'rb').read() + open(h + '/wingform.py', 'rb').read().split(b'# ---- the tailplane')[0] + str(s.bx).encode() + np.ascontiguousarray(x).tobytes() + np.ascontiguousarray(t).tobytes()).hexdigest(); os.makedirs(h + '/../../tmp', exist_ok=True); f = h + '/../../tmp/' + k + '.npy'
            if os.path.exists(f): return np.load(f)
            r = s.r(x, t); p = np.stack([x, r * np.cos(t), s.centre(x) + r * np.sin(t)], -1); np.save(f, p); return p
        r = s.r(x, t); return np.stack([x, r * np.cos(t), s.centre(x) + r * np.sin(t)], -1)
    def plain(s): B = Hull(); B.bx = (90, 91); B.centre = s.centre; return B # the body without what hangs under it
    def fold(s, x): # the direction in which the line lies where the fairing leaves the body; higher up the soft shoulder of the hollow beside the engine is off the round body too
        t = np.linspace(-1.5, 1.2, 541); p = s.P(np.full(541, float(x)), t); d = s.round_(p[:, 0], p[:, 1], p[:, 2]); i = np.nonzero((d > .0025) & (p[:, 2] < 1.7))[0]; return float(t[i[-1]]) if len(i) else -1.5
    # where a place is in the picture: metres along the body, and round it as seen from a line that no part of the skin hides behind
    _z = staticmethod(curve([(0, 1.06), (1, 1.12), (2, 1.15), (4, 1.10), (6, 1.05), (8.8, 1.05), (9.5, 1.12), (10, 1.25), (10.5, 1.42), (11, 1.6), (12, 1.9), (13, 2.15), (13.6, 2.26), (END, 2.34)])); _g = np.radians(np.linspace(-90, 90, 181)); _s = np.interp(np.linspace(-90, 90, 181), [-90, -50, -25, -5, 10, 45, 60, 75, 90], [.45, .55, .75, 1.35, 1.55, 1.6, 1.4, 1.1, 1.0]); _v = np.r_[0, np.cumsum((_s[1:] + _s[:-1]) / 2 * np.radians(1))]
    def uv(s, sd, x, t): x = np.clip(A(x), 1e-4, END - 1e-4); p = s.P(x, t); a = np.arctan2(p[..., 2] - s._z(x), np.maximum(p[..., 1], 0)); v = np.interp(a, s._g, s._v) - 1.4; return (x * sd, v) if np.ndim(v) else (float(x) * sd, float(v))
