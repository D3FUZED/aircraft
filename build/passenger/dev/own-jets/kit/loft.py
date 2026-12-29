# loft.py: long round bodies as one smooth function of the place along them and the direction round them: fuselage, engine covers, bullets, tanks, the covers of flap tracks.
# x: metres behind the nose. t: the direction in radians, 0 to the left, pi/2 up, -pi/2 down, pi to the right; it is always measured from the body's middle line (y_mid, `centre`).
import math, numpy as np
from core import *

class Loft:
    """top, bottom, half: lines (tables or numbers) of the highest and the lowest place and half the width. widest: height of the widest place (middle between top and bottom if not given). up, low: how square the section is above and below the widest place: 2 an ellipse, 2.3 a little fuller, 4 nearly a box; may change along x.
    y: middle line sideways (engines). round0, round1: the front or the back end is round. fairing: see Fairing. centre: height from which directions are measured (widest if not given; put it low where a fairing sweeps out over the wing)"""
    def __init__(s, top, bottom, half, widest=None, up=2., low=2., y=0., round0=False, round1=False, fairing=None, centre=None, x0=None, x1=None):
        q = dict(round0=round0, round1=round1); s.top, s.bottom, s.half = curve(top, **q), curve(bottom, **q), curve(half, **q); s.x0, s.x1 = (table(half)[0][[0, -1]] if x0 is None else (x0, x1)) if not callable(half) else (x0, x1)
        s.widest = curve(widest, **q) if widest is not None else lambda x: (s.top(x) + s.bottom(x)) / 2
        s.up, s.low, s.y, s.fairing = curve(up), curve(low), curve(y), fairing; s._c = {}; s.centre = curve(centre) if centre is not None else s._low() if fairing is not None else s.widest
    def _low(s): # with a fairing the middle line goes down to its upper edge, so that no part of the fairing hides behind another as seen from that line; still lower for a fairing with a shelf over the wing, or its rays would run along that shelf
        f = s.fairing; L = f.x1 - f.x0; b = lambda x: float(s.widest(x)); m = lambda x: min(b(x), float(f.high(x)) + .06); X_ = np.linspace(f.x0 + .10 * L, f.x1 - .10 * L, 9); z = {}
        mid = X_[2:7]; lo, hi = [np.array([float(q(v)) for v in mid]) for q in (f.low, f.high)]; seen = lambda c: min(f.seen(v, s, c(v)) for v in mid)
        if seen(m) < .12:
            k = np.linspace(.3, 1, 29); g = [seen(lambda v, q=q: float(f.low(v)) + q * float(f.high(v) - f.low(v))) for q in k]; q = k[int(np.argmax(g))]; m = lambda x: min(b(x), float(f.low(x)) + q * float(f.high(x) - f.low(x)))
        x = [s.x0, *np.linspace(s.x0, f.x0 - .08 * L, 12)[1:], *X_, *np.linspace(f.x1 + .08 * L, max(s.x1, f.x1 + .1 * L), 9)]; return PchipInterpolator(x, [m(q) if f.x0 < q < f.x1 else b(min(q, s.x1)) for q in x])
    def own(s, x, t): # distance from the middle line to the skin without the fairing
        a = np.maximum(s.half(x), 1e-9); w = s.widest(x); up, dn = np.maximum(s.top(x) - w, 1e-9), np.maximum(w - s.bottom(x), 1e-9); nu, nl = s.up(x), s.low(x); c, q = np.cos(t), np.sin(t); e = s.centre(x) - w
        def r0(c, q): b, n = np.where(q >= 0, up, dn), np.where(q >= 0, nu, nl); return ((np.abs(c) / a) ** n + (np.abs(q) / b) ** n) ** (-1 / n)
        if np.abs(e).max() < 1e-9: return r0(c, q)
        lo, hi = np.zeros(np.shape(c)), np.full(np.shape(c), 6.) # the middle line isn't at the widest place: look for the skin along the ray
        for _ in range(25): m = (lo + hi) / 2; yy, zz = m * c, e + m * q; k = np.hypot(yy, zz); ins = k <= r0(yy / np.maximum(k, 1e-12), zz / np.maximum(k, 1e-12)); lo = np.where(ins, m, lo); hi = np.where(ins, hi, m)
        return (lo + hi) / 2
    def r(s, x, t):
        x, t = np.broadcast_arrays(A(x), A(t)); r = s.own(x, t)
        if s.fairing is None: return r
        f = s.fairing.r(x, t, s); k = s.fairing.melt(x); d = np.maximum(k - np.abs(r - f), 0); return np.maximum(r, f) + np.where(f > 0, d * d / (4 * np.maximum(k, 1e-6)), 0) # the two shapes melt into each other over the width k
    def P(s, x, t): x, t = np.broadcast_arrays(A(x), A(t)); x = np.clip(x, s.x0, s.x1); r = s.r(x, t); return np.stack([x, s.y(x) + r * np.cos(t), s.centre(x) + r * np.sin(t)], -1)
    def N(s, x, t):
        x, t = np.broadcast_arrays(A(x), A(t)); L = s.x1 - s.x0; e = min(2e-3, L * 1e-3) * (4 if s.fairing else 1); h = 8e-3 if s.fairing else 1e-3; a, b = np.clip(x - e, s.x0 + 1e-6 * L, s.x1 - 1e-6 * L), np.clip(x + e, s.x0 + 1e-6 * L, s.x1 - 1e-6 * L); n = np.cross(s.P(b, t) - s.P(a, t), s.P(x, t + h) - s.P(x, t - h)); c = np.stack([0 * x, np.cos(t), np.sin(t)], -1); n = unit(n); w = (n * c).sum(-1, keepdims=True); return n * np.where(w < 0, -1, 1)
    def mid(s, x): return np.stack(np.broadcast_arrays(A(x), s.y(x), s.centre(x)), -1)
    # ---- finding places on it
    def _ring(s, x):
        k = round(float(x), 4)
        if k not in s._c: t = np.linspace(-math.pi / 2, math.pi / 2, 1441); s._c[k] = (t, s.P(k, t))
        return s._c[k]
    def at(s, x, z): # the direction in which the left side has height z
        t, p = s._ring(x); z_ = np.maximum.accumulate(p[:, 2]); return float(np.interp(z, z_ + np.arange(len(t)) * 1e-12, t))
    def under(s, x, y): # the direction in which the underside is y metres from the middle
        t, p = s._ring(x); i = int(np.argmax(p[:, 1])); i = max(i, 2); return float(np.interp(y, np.maximum.accumulate(p[:i, 1]) + np.arange(i) * 1e-12, t[:i]))
    def over(s, x, y): # the same for the upper side
        t, p = s._ring(x); i = int(np.argmax(p[:, 1])); q = p[i:, 1][::-1]; return float(np.interp(y, np.maximum.accumulate(q) + np.arange(len(q)) * 1e-12, t[i:][::-1]))
    def zy(s, L): return [(float(x), s.at(x, z)) for x, z in L] # an outline drawn on the side (x, height) -> (x, direction)
    def yu(s, L): return [(float(x), s.under(x, y)) for x, y in L] # one drawn on the underside (x, y)
    def yo(s, L): return [(float(x), s.over(x, y)) for x, y in L] # one drawn on the upper side
    def on(s, x, z, sd=1, off=0.): t = s.at(x, z); p, n = s.P(x, t), s.N(x, t); return side(p + n * off, sd), side(n, sd)
    def z_low(s, x, y=0.): return float(s.P(x, s.under(x, y))[2]) if y else float(s.P(x, -math.pi / 2)[2])
    def z_top(s, x, y=0.): return float(s.P(x, s.over(x, y))[2]) if y else float(s.P(x, math.pi / 2)[2])
    def stations(s, tol=.004, step=.9, must=(), x0=None, x1=None, first=.012): # places along x so that no chord leaves the skin by more than tol (a number, or a function of x)
        at = tol if callable(tol) else lambda x: tol
        x0, x1 = s.x0 if x0 is None else x0, s.x1 if x1 is None else x1; T = np.radians([-90, -60, -35, -10, 15, 45, 70, 90]); G = np.linspace(x0, x1, 1501); P = s.P(G[:, None], T[None]); o = [0]; i = 0
        while i < 1500:
            j = min(1500, i + max(1, int(step / (x1 - x0) * 1500)))
            while j > i + 1:
                k = ((G[i:j + 1] - G[i]) / (G[j] - G[i]))[:, None, None]; d = np.linalg.norm((P[i:j + 1] - P[i] * (1 - k) - P[j] * k)[..., 1:], axis=-1).max()
                e = at((G[i] + G[j]) / 2)
                if d <= e: break
                j = max(i + 1, int(i + (j - i) * max(.5, min(.9, math.sqrt(e / d)))))
            o.append(j); i = j
        x = sorted({round(float(G[i]), 4) for i in o} | {round(float(m), 4) for m in must if x0 <= m <= x1}); keep = [x[0]]
        for q in x[1:]:
            if q - keep[-1] > .35 * at(q) ** .5 or q in {round(float(m), 4) for m in must} or q == x[-1]: keep.append(q)
        return keep
    def shell(s, o, place=None, uv=None, xs=None, n=16, mat='white', tol=.003, sweep=(-180, 180), ends=True, mats=None): # the whole of it as one sheet
        xs = s.stations(tol) if xs is None else xs; T = np.radians(np.linspace(*sweep, n + 1)); L = s.x1 - s.x0; Q = np.clip(A(xs), s.x0 + 2e-5 * L, s.x1 - 2e-5 * L); P = s.P(Q[:, None], T[None]); P[:, :, 0] = A(xs)[:, None]; grid(o, P, s.mid(A(xs)), mat, place, uv, close=sweep[1] - sweep[0] == 360, N=s.N(Q[:, None], T[None]), mats=mats)
        if ends:
            for i, d in ((0, -1), (-1, 1)):
                if s.half(xs[i]) > .004: o.fan(P[i][:-1] if sweep[1] - sweep[0] == 360 else P[i], mat, X * d, place, [uv(p, X * d, 0, 0) for p in (P[i][:-1] if sweep[1] - sweep[0] == 360 else P[i])] if place else None, [X * d] * len(P[i]) if place else None)
        return P

class Fairing:
    """The fairing under the wing. rows: (x, lowest height, height of its upper edge on the body, half its width). form: its section from the keel (0,0) to the upper edge as parts of half width and height, (0,0) (1,.5) (.8,1): the default is a flat keel with a round corner and a side that comes in at the top; a hollow curve (Phenom) or a box works as well. soft: over how many metres it melts into the body (.05 a visible soft fold, .3 none); a number or a table along x. ends: the share of its length at both ends where it grows out of the body"""
    FORM = [(0, 0), (.45, .004), (.72, .05), (.88, .15), (.965, .3), (1, .47), (.985, .64), (.94, .82), (.88, 1)]
    def __init__(s, rows, form=None, soft=.2, ends=.16):
        s.ends = ends
        R = A(rows); s.x0, s.x1 = R[0, 0], R[-1, 0]; s.low, s.high, s.half = [curve(R[:, [0, k]]) for k in (1, 2, 3)]; s.soft = curve(soft); f = A(form or s.FORM); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(f, axis=0), axis=1))]; from_ = np.linspace(0, d[-1], 160); s.form = np.stack([PchipInterpolator(d, f[:, k])(from_) for k in (0, 1)], 1); s._c, s._k = {}, {}; i = np.arange(-6, 7); g = np.exp(-(i / 2.2) ** 2); s.form[6:-6] = np.stack([np.convolve(s.form[:, k], g / g.sum(), 'valid') for k in (0, 1)], 1) # its corners are round over some centimetres
        q = s.form * [float(np.median(R[:, 3])), float(np.median(R[:, 2] - R[:, 1]))]; t = np.unwrap(np.arctan2(*np.diff(q, axis=0).T[::-1])); c = np.r_[0, np.cumsum(np.abs(np.diff(t)))]; n = max(1, round(c[-1] / .55)); s.corners = sorted({int(np.searchsorted(c, (k + .5) / n * c[-1])) + 1 for k in range(n)}) # where its section turns: a row of corners of the net for every 30 degrees
    def section(s, q, body): # the fairing's section at x as (direction from the middle line, distance), up to where it reaches the body
        q = round(float(q), 5)
        if q not in s._c:
            lo, hi, w = float(s.low(q)), float(s.high(q)), max(float(s.half(q)), 1e-3); zc = float(body.centre(q)); g = np.linspace(-math.pi / 2, math.pi / 2, 361); rb = body.own(np.full(361, q), g); zb = np.maximum.accumulate(zc + rb * np.sin(g)); yb = float(np.interp(hi, zb + np.arange(361) * 1e-12, rb * np.cos(g))) # half the body's width where the fairing ends on it
            v = s.form[:, 1]; k = np.clip((v - .4) / .6, 0, 1); yy = s.form[:, 0] * w + (yb - s.form[-1, 0] * w) * k * k * (3 - 2 * k); zz = lo + v * (hi - lo) - zc; a = np.arctan2(zz, np.maximum(yy, 1e-6)); r = np.hypot(yy, zz); i = np.maximum.accumulate(a); keep = np.r_[True, np.diff(i) > 1e-7]; s._c[q] = (a[keep], r[keep]); s._k[q] = a[s.corners]
            if a.max() - a[-1] > .03 and not s.said: s.said = 1; print('the fairing folds back under itself at x %.2f as seen from the middle line: give the Loft a lower `centre` there' % q)
        return s._c[q]
    def corner(s, x, body): s.section(x, body); return s._k[round(float(x), 5)] # the directions at x of the places where its section turns
    def seen(s, x, body, centre): # how well its section can be seen from a middle line at that height: 1 everywhere square to the rays, 0 a part runs along them, below 0 a part hides behind another
        lo, hi, w = float(s.low(x)), float(s.high(x)), float(s.half(x)); zb = np.linspace(float(body.bottom(x)), float(body.top(x)), 200); u = zb - float(body.widest(x)); n, h = np.where(u > 0, float(body.up(x)), float(body.low(x))), np.where(u > 0, float(body.top(x)) - float(body.widest(x)), float(body.widest(x)) - float(body.bottom(x))); yb = float(np.interp(hi, zb, float(body.half(x)) * np.clip(1 - (np.abs(u) / h) ** n, 0, 1) ** (1 / n)))
        v = s.form[:, 1]; k = np.clip((v - .4) / .6, 0, 1); yy = s.form[:, 0] * w + (yb - s.form[-1, 0] * w) * k * k * (3 - 2 * k); zz = lo + v * (hi - lo) - centre; a = np.arctan2(zz, np.maximum(yy, 1e-6)); return float((np.diff(a) * np.hypot(yy, zz)[1:] / np.maximum(np.hypot(np.diff(yy), np.diff(zz)), 1e-9)).min())
    said = 0
    def r(s, x, t, body):
        o = np.zeros(x.shape); m = (x > s.x0) & (x < s.x1); t = np.where(np.cos(t) < 0, math.pi - t, t); t = (t + math.pi) % (2 * math.pi) - math.pi
        for q in np.unique(np.round(x[m], 5)):
            a, r = s.section(q, body); u = m & (np.abs(x - q) < 6e-6); o[u] = np.where(t[u] <= a[-1], np.interp(t[u], a, r), np.maximum(r[-1] + min(0, (r[-1] - r[-6]) / max(1e-3, a[-1] - a[-6])) * (t[u] - a[-1]) - 11 * r[-1] * (t[u] - a[-1]) ** 2, 0)) # above its edge it bends into the body without a corner, so that the fold can be soft
        e = np.clip(np.minimum(x - s.x0, s.x1 - x) / (s.ends * (s.x1 - s.x0)), 0, 1); w = body.own(x, t); return np.where(m, w + (o - w) * e * e * (3 - 2 * e), 0) # at both ends it takes the form of the body itself
    def melt(s, x): e = (s.x1 - s.x0) * .12; return s.soft(x) * np.clip(np.minimum(x - s.x0, s.x1 - x) / e, .02, 1) # sharper towards both ends, where there is nothing left to melt
