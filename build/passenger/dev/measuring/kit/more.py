# more.py: what the propeller types needed beside the kit: a pocket cut into any part, and a pair of engine housings from one skin.
import math, numpy as np
from core import *
from skin import put, ramp, RAMPS

def pocket(parts, name, L, up=-1, depth=None, ceiling=None, bay='bay', mat='bay', lean=.96):
    """Cuts the outline L (places (x, y) seen from below, or from above with up=1) out of the faces of the part `name` that look that way, and builds a hollow behind it. ceiling: height of its end, or a function of (x, y); bay: the part of the hollow (None: only the hole). Returns the edge as points on the skin"""
    o = parts[name]; L = [tuple(map(float, p)) for p in L]; Q = A(L); lo, hi = Q.min(0), Q.max(0); keep = []; H = []
    for t in o.T:
        P, N, mat_, place, uv = t; n = -np.cross(P[1] - P[0], P[2] - P[0]); p2 = P[:, :2]
        if n[2] * up <= 0 or (p2.max(0) < lo).any() or (p2.min(0) > hi).any(): keep.append(t); continue
        ar = lambda a, b, c: (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0]); d = ar(*p2)
        if abs(d) < 1e-10: keep.append(t); continue
        w = lambda q: A([ar(q, p2[1], p2[2]), ar(p2[0], q, p2[2]), ar(p2[0], p2[1], q)]) / d
        V, T, _ = cdt([], [[tuple(p) for p in p2] + [tuple(p2[0])], L + L[:1]]); cut = False; new = []
        for i in T:
            c = np.mean([V[k] for k in i], 0); wc = w(c)
            if wc.min() < -1e-6: continue
            if inside(c, L): cut = True; H.append([w(V[k]) @ P for k in i]); continue
            W_ = A([w(V[k]) for k in i]); new.append((W_ @ P, None if N is None else unit(W_ @ N), mat_, place, None if uv is None else W_ @ uv))
        if cut: keep += [(q if np.dot(np.cross(q[0][1] - q[0][0], q[0][2] - q[0][0]), -n) > 0 else tuple(None if v is None or isinstance(v, str) else v[[0, 2, 1]] for v in q)) for q in new]
        else: keep.append(t)
    o.T = keep
    if not H: print('pocket in', name, ': nothing was cut'); return None
    H = A(H).reshape(-1, 3); from scipy.interpolate import LinearNDInterpolator, NearestNDInterpolator; f, g = LinearNDInterpolator(H[:, :2], H[:, 2]), NearestNDInterpolator(H[:, :2], H[:, 2]); D = dense(L, .12); z = f(A(D)); z = np.where(np.isnan(z), g(A(D)), z); E = np.c_[A(D), z]
    if bay:
        b = parts(bay, 30); c = E.mean(0); top = ceiling if callable(ceiling) else (lambda x, y: ceiling) if ceiling is not None else (lambda x, y: float(g(x, y)) - up * depth); U = A([[c[0] + (p[0] - c[0]) * lean, c[1] + (p[1] - c[1]) * lean, 0] for p in E]); U[:, 2] = [top(x, y) for x, y in U[:, :2]]; m = A([c[0], c[1], top(c[0], c[1])])
        for a, e, u, v in zip(E, np.roll(E, -1, 0), U, np.roll(U, -1, 0)): b.quad([a, e, v, u], None, mat, out=(c - (a + e) / 2) * [1, 1, 0] + 1e-9)
        for u, v in zip(U, np.roll(U, -1, 0)): b.tri([u, v, m], None, mat, out=Z * up)
    return E

def pair(M, tmp, y, places=('eng',), move=lambda n, sd: n):
    """Puts the parts in `tmp` (built round y = 0 by a Skin with place 'nac', or by hand) on both sides at y: the left one as it is, the right one the same or turned over (names in `turned`). Places 'nacL' and 'nacR' (its left and its right half) become eng + L or R + o (outer) or i (inner). move(name, sd): the name of the part there"""
    for sd in (1, -1):
        n = 'LR'[sd < 0]
        for name, p in tmp.items():
            o = M.part(move(name, sd), p.crease)
            for P, N, mat, place, uv in p.T:
                if place and place[:3] == 'nac': h = (place[3] == 'L') == (sd > 0); place = f'eng{n}{"o" if h else "i"}' + place[4:]
                o.T.append((P + [0, y * sd, 0], N, mat, place, uv))
