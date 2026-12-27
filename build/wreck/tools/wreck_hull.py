# Step 1 of the wreck: measure the 737-800's hull and wings from data/b738 and store them as smooth maps.
# in: b738.json (from wreck_decode.mjs), Default.png (the white paint of assets/aircraft/b738, which we drew ourselves). out: hull.npz (radius per z and angle, wing tops and bottoms), hulltex.png (hull unrolled)
# usage: python wreck_hull.py <workfolder>
import bpy, json, sys, numpy as np
from mathutils.bvhtree import BVHTree
from mathutils import Vector
from PIL import Image
from scipy.ndimage import gaussian_filter1d, gaussian_filter
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
W = sys.argv[1]; d = json.load(open(W + '/b738.json'))
def get(k): m = d[k]; return np.array(m['pos']).reshape(-1, 3), np.array(m['uv']).reshape(-1, 2), np.array(m['idx'], int).reshape(-1, 3)
P, U, I = get('body0'); DP, DU, DI = get('move0')
key = np.unique(np.round(P, 3), axis=0, return_inverse=True)[1].ravel(); a = key[I]; e = np.r_[a[:, :2], a[:, 1:]]; n = key.max() + 1
fl = connected_components(coo_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), shape=(n, n)), directed=False)[1][a[:, 0]]
box = [(P[I[fl == i].ravel()].min(0), P[I[fl == i].ravel()].max(0)) for i in range(fl.max() + 1)]
hull = [i for i, (lo, hi) in enumerate(box) if hi[0] < 1.95 and lo[0] > -1.95 and hi[1] < 5.6]
# Of all that moves only what lies on the hull: its doors, and not the wheels and flaps.
c = DP[DI].mean(1); DI = DI[(np.abs(c[:, 0]) < 1.95) & (c[:, 1] < 5.6) & (np.hypot(c[:, 0], c[:, 1] - 3.2) > 1.6) & (np.hypot(c[:, 0], c[:, 1] - 3.2) < 2.3)]
V = np.r_[P, DP]; UV = np.r_[U, DU]; T = np.r_[I[np.isin(fl, hull)], DI + len(P)]
bvh = lambda T: BVHTree.FromPolygons([Vector(v) for v in V], [tuple(int(x) for x in t) for t in T])
b = bvh(T)
Z = np.arange(-19.70, 18.31, .05); nz = len(Z); A = np.linspace(-np.pi, np.pi, 241)
def y_at(z, up):
    o = [b.ray_cast(Vector((x, -3 if up else 9, z)), Vector((0, 1 if up else -1, 0)))[0] for x in ((-.7, -.3, .3, .7) if up else (-.3, -.2, .2, .3))]; o = [p.y for p in o if p]; return (min(o) if up else max(o)) if o else np.nan
top = np.array([y_at(z, 0) for z in Z]); bot = np.array([y_at(z, 1) for z in Z])
bad = np.isnan(top) | np.isnan(bot) | (top - bot < .02); top[bad] = np.nan; bot[bad] = np.nan
ok = ~np.isnan(top); top = np.interp(Z, Z[ok], top[ok]); bot = np.interp(Z, Z[ok], bot[ok])
cy = gaussian_filter1d((top + bot) / 2, 6); cy = np.where(Z < -16.9, np.interp(Z, [-19.71, -16.9], [2.66, np.interp(-16.9, Z, cy)]), cy)
R = np.full((nz, 241), np.nan)
for i, z in enumerate(Z):
    for j, t in enumerate(A):
        dv = Vector((np.sin(t), np.cos(t), 0)); h = b.ray_cast(Vector((0, cy[i], z)) + dv * 4, -dv, 3.98)
        if h[0]: R[i, j] = 4 - h[3]
# holes (nose gear bay, fin root): fill along the angle, then smooth a little so that facets of the old mesh vanish
for i in range(nz):
    r = R[i]; med = np.nanmedian(r); g = ~np.isnan(r) & (r > med * .55)
    if g.sum() > 20: R[i] = np.interp(A, A[g], r[g])
    else: R[i] = R[i - 1] if i else 0
R = gaussian_filter(np.c_[R[:, -9:-1], R, R[:, 1:9]], (1.2, 2.2), mode='nearest')[:, 8:-8]
R[:, 0] = R[:, -1] = (R[:, 0] + R[:, -1]) / 2
print('hull width', np.nanmax(R), 'cy', cy[::40].round(2))
# wings, tailplane and fin as height maps: both faces over (span, chord part), root to tip
out = dict(Z=Z, A=A, R=R, cy=cy); C = (1 - np.cos(np.linspace(0, np.pi, 41))) / 2
def foil(name, comps, X, ax, sg): # ax = span axis (0 for wings, 1 for the fin), faces looked at along the other one
    w = bvh(I[np.isin(fl, comps)]); k = 1 - ax; zz = np.arange(P[I[np.isin(fl, comps)].ravel(), 2].min() - .05, P[I[np.isin(fl, comps)].ravel(), 2].max() + .05, .01); n = len(X); le, te, fa, fb = np.zeros(n), np.zeros(n), np.zeros((n, 41)), np.zeros((n, 41))
    def hit(x, z, up): o = [0, 0, z]; o[ax] = x * sg; o[k] = 14 if up else -6; dd = [0, 0, 0]; dd[k] = -1 if up else 1; h = w.ray_cast(Vector(o), Vector(dd))[0]; return h[k] if h else np.nan
    for i, x in enumerate(X):
        z = [q for q in zz if hit(x, q, 1) == hit(x, q, 1)]; le[i], te[i] = min(z), max(z)
        for j, f in enumerate(C): q = le[i] + .004 + (te[i] - le[i] - .008) * f; fa[i, j], fb[i, j] = hit(x, q, 1), hit(x, q, 0)
    for q in (fa, fb):
        for i in range(n): g = ~np.isnan(q[i]); q[i] = np.interp(C, C[g], q[i][g])
    out.update({name + '_x': X, name + '_le': gaussian_filter1d(le, 1.2), name + '_te': gaussian_filter1d(te, 1.2), name + '_a': gaussian_filter(fa, (1.2, .6)), name + '_b': gaussian_filter(fb, (1.2, .6))}); print(name, 'root', le[0].round(2), te[0].round(2), 'tip', le[-1].round(2), te[-1].round(2))
near = lambda lo, hi: [i for i, (a, b) in enumerate(box) if np.all(a > np.array(lo) - .06) and np.all(b < np.array(hi) + .06)]
foil('L', near((-17.03, 1.55, -5.17), (-1.4, 3.73, 4.8))[:0] + [i for i, (a, b) in enumerate(box) if a[0] < -16.9 and b[0] > -1.6 and b[0] < -1.2], np.linspace(1.45, 16.95, 156), 0, -1)
foil('R', [i for i, (a, b) in enumerate(box) if b[0] > 16.9 and a[0] < 1.6 and a[0] > 1.2], np.linspace(1.45, 16.95, 156), 0, 1)
foil('SL', near((-5.95, 4.05, 14.8), (-.1, 5.4, 19.5)), np.linspace(.5, 5.88, 40), 0, -1); foil('SR', near((.1, 4.05, 14.8), (5.96, 5.4, 19.5)), np.linspace(.5, 5.88, 40), 0, 1)
foil('F', near((-.45, 4.7, 7.4), (.45, 12.5, 19.75)), np.linspace(5.2, 12.42, 60), 1, 1)
np.savez(W + '/hull.npz', **out)
np.savez(W + '/comps.npz', P=P, U=U, I=I, fl=fl)
# the hull's paint unrolled: u = z, v = angle from the belly seam round
tw, th = 2048, 608; im = np.asarray(Image.open(W + '/Default.png').convert('RGB')).astype(float); H, WW = im.shape[:2]; tex = np.zeros((th, tw, 3)); hitm = np.zeros((th, tw), bool)
for x in range(tw):
    z = -19.71 + (x + .5) / tw * 39.42; c = np.interp(z, Z, cy)
    for y in range(th):
        t = -np.pi + (y + .5) / th * 2 * np.pi; dv = Vector((np.sin(t), np.cos(t), 0)); h = b.ray_cast(Vector((0, c, z)) + dv * 4, -dv, 3.98)
        if not h[0]: continue
        p = np.array(h[0]); f = T[h[2]]; A0, B0, C0 = V[f]; v0, v1, v2 = B0 - A0, C0 - A0, p - A0; d00, d01, d11, d20, d21 = v0 @ v0, v0 @ v1, v1 @ v1, v2 @ v0, v2 @ v1; q = d00 * d11 - d01 * d01
        if abs(q) < 1e-14: continue
        g = (d11 * d20 - d01 * d21) / q; k = (d00 * d21 - d01 * d20) / q; uv = UV[f[0]] * (1 - g - k) + UV[f[1]] * g + UV[f[2]] * k
        X, Y = uv[0] * WW - .5, uv[1] * H - .5; x0, y0 = int(np.floor(X)), int(np.floor(Y)); fx, fy = X - x0, Y - y0; px = lambda a, b_: im[np.clip(b_, 0, H - 1), np.clip(a, 0, WW - 1)]
        tex[y, x] = (px(x0, y0) * (1 - fx) + px(x0 + 1, y0) * fx) * (1 - fy) + (px(x0, y0 + 1) * (1 - fx) + px(x0 + 1, y0 + 1) * fx) * fy; hitm[y, x] = True
tex[~hitm] = (228, 228, 228); Image.fromarray(tex.astype(np.uint8)).save(W + '/hulltex.png')
