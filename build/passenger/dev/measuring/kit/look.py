# look.py: pictures of the model straight from its triangles, in seconds and without a browser: to look at while building, and to lay over photographs (match.py).
import math, sys, os, numpy as np
from PIL import Image, ImageDraw
from core import *

class Cam:
    """A camera. eye and aim in metres of the kit; fov: degrees from the left to the right border; or focal: pixels. size: (width, height); shift: how far the middle of the lens is from the middle of the picture"""
    def __init__(s, eye, aim, fov=30, size=(1200, 800), roll=0., focal=None, shift=(0, 0)):
        s.eye = A(eye); f = unit((A(aim) - eye) * FLIP); up = A([0, 0, 1]) if abs(f[2]) < .999 else A([-1, 0, 0]); r = unit(np.cross(f, up)); u = np.cross(r, f); c, q = math.cos(roll), math.sin(roll); s.r, s.u, s.f = r * c + u * q, u * c - r * q, f; s.size = size; s.k = focal or size[0] / 2 / math.tan(math.radians(fov) / 2); s.shift = shift
    def pixels(s, P): R = (A(P) - s.eye) * FLIP; z = R @ s.f; w = np.maximum(z, 1e-3); return np.stack([s.size[0] / 2 + s.shift[0] + s.k * (R @ s.r) / w, s.size[1] / 2 + s.shift[1] - s.k * (R @ s.u) / w], -1), z
    def scaled(s, m): c = object.__new__(Cam); c.__dict__.update(s.__dict__); c.size = (int(s.size[0] * m), int(s.size[1] * m)); c.k = s.k * m; c.shift = (s.shift[0] * m, s.shift[1] * m); return c
_C = None
def _fast(): # the loop over the triangles in C, compiled once; False without a compiler
    global _C
    if _C is None:
        import ctypes, subprocess, shutil; h = os.path.dirname(os.path.abspath(__file__)); so = h + '/raster.so'; _C = False
        try:
            if not os.path.exists(so) or os.path.getmtime(so) < os.path.getmtime(h + '/raster.c'): subprocess.run([shutil.which('gcc') or 'cc', '-O2', '-shared', '-fPIC', '-o', so, h + '/raster.c', '-lm'], check=True)
            _C = ctypes.CDLL(so).raster
        except Exception: pass
    return _C
def raster(P, cam, back=True):
    """P: triangles (n,3,3). Which triangle is seen in each pixel (-1: none), where in it, and how far away. back=False: triangles seen from behind aren't drawn, as in the game: holes and wrong sides show up"""
    W, H = cam.size; q, z = cam.pixels(P.reshape(-1, 3)); q, z = q.reshape(-1, 3, 2), z.reshape(-1, 3); I = np.full((H, W), -1, np.int32); D = np.full((H, W), 1e9); B = np.zeros((H, W, 3)); lo = np.maximum(np.ceil(q.min(1) - .5), 0).astype(int); hi = np.minimum(np.floor(q.max(1) - .5), [W - 1, H - 1]).astype(int); d = (q[:, 1, 0] - q[:, 0, 0]) * (q[:, 2, 1] - q[:, 0, 1]) - (q[:, 1, 1] - q[:, 0, 1]) * (q[:, 2, 0] - q[:, 0, 0]); ok = (hi >= lo).all(1) & (z.min(1) > .05) & (np.abs(d) > 1e-9)
    if not back: ok &= d < 0
    if _fast():
        import ctypes; p = lambda a: a.ctypes.data_as(ctypes.c_void_p); q, z, ok, I = np.ascontiguousarray(q, float), np.ascontiguousarray(z, float), np.ascontiguousarray(ok, np.uint8), np.ascontiguousarray(I); _C(len(q), p(q), p(z), p(ok), W, H, p(I), p(D), p(B)); return I, B, D
    for i in np.nonzero(ok)[0]:
        (x0, y0), (x1, y1) = lo[i], hi[i]; a, b, c = q[i]; X_, Y_ = np.arange(x0, x1 + 1) + .5, (np.arange(y0, y1 + 1) + .5)[:, None]; w1 = ((X_ - a[0]) * (c[1] - a[1]) - (Y_ - a[1]) * (c[0] - a[0])) / d[i]; w2 = ((b[0] - a[0]) * (Y_ - a[1]) - (b[1] - a[1]) * (X_ - a[0])) / d[i]; w0 = 1 - w1 - w2; m = (w0 >= -1e-7) & (w1 >= -1e-7) & (w2 >= -1e-7)
        if not m.any(): continue
        g = w0 / z[i, 0] + w1 / z[i, 1] + w2 / z[i, 2]; zz = 1 / np.maximum(g, 1e-9); s_ = (slice(y0, y1 + 1), slice(x0, x1 + 1)); m &= zz < D[s_]
        if m.any(): D[s_][m] = zz[m]; I[s_][m] = i; B[s_][m] = np.stack([w0 / z[i, 0], w1 / z[i, 1], w2 / z[i, 2]], -1)[m] * zz[m][:, None]
    return I, B, D
def triangles(M, state=None, only='.'): # everything that is drawn: corners, directions, colours, and where they are in the picture
    T = [(n, *t) for n, p in M.part.items() for t in p.T]; o = M.posed(only, **(state or {})); names, P, N, C, UV = [], [], [], [], []; import re; k = [t for t in T if re.search(only, t[0])]
    for (n, p, d, c), t in zip(o, k):
        f = unit(-np.cross(p[1] - p[0], p[2] - p[0])); names.append(n); P.append(p); N.append(np.repeat(f[None], 3, 0) if d is None else d); C.append(M.colours[c]); UV.append(np.full((3, 2), -1.) if not t[4] or not hasattr(M, 'sheet') else M.pixel(t[4], t[5]))
    return names, A(P), A(N), A(C), A(UV), [t[4] or '' for t in k]
def picture(M, cam, out=None, state=None, paint=None, only='.', sky=(203, 216, 228), smooth=2, clay=False, back=False, ground=True, T=None, zebra=0):
    """M: the Model. paint: folder with <type>.png and <type>m.png: with them it looks as painted, without them in plain colours. clay: all grey, the best way to see dents. back=False: as the game draws it; back='red': what shows its back is red (see wrong())"""
    names, P, N, C, UV, PL = T or triangles(M, state, only); c = cam.scaled(smooth); I, B, D = raster(P, c, back); H, W = I.shape; m = I >= 0; i, b = I[m], B[m]; n = unit((N[i] * b[..., None]).sum(1)) * FLIP; col = C[i].copy()
    if clay: col[:] = .72
    elif paint and hasattr(M, 'sheet'):
        im = [np.asarray(Image.open(f'{paint}/{M.type}{k}.png').convert('RGB'), float) / 255 for k in ('', 'm')]; uv = (UV[i] * b[..., None]).sum(1); w = np.array([p != '' for p in PL])[i]; r = np.array([p[:1] == '~' for p in PL])[i]
        for a, k in ((im[0], w & ~r), (im[1], r)): h_, w_ = a.shape[:2]; f = w_ / 2048; col[k] = a[np.clip((uv[k, 1] * f).astype(int), 0, h_ - 1), np.clip((uv[k, 0] * f).astype(int), 0, w_ - 1)]
    if back == 'red': r_ = behind(P, c)[0]; col[r_[m] >= 0] = (1, 0, .1)
    p = (P[i] * b[..., None]).sum(1); v = unit((cam.eye - p) * FLIP); sun = unit(A([-.45, .62, .75])); l = .52 + .20 * n[:, 2] + .42 * np.maximum(n @ sun, 0); h = unit(v + sun); g = np.maximum((n * h).sum(1), 0) ** 60 * .25; rim = (1 - np.maximum((n * v).sum(1), 0)) ** 4 * .12
    if clay: r_ = 2 * (n * v).sum(1, keepdims=True) * n - v; l = .30 + .30 * np.clip(n[:, 2] * .5 + .5, 0, 1) + .45 * np.maximum(n @ sun, 0) + .20 * np.maximum(n @ unit(A([.6, -.7, .3])), 0) + .12 * np.maximum(-n[:, 2], 0); g = g * 1.2 + (np.sin(r_[:, 2] * 26) > .0) * .05 * (clay == 'lines')
    if zebra: q = 2 * (n * v).sum(1)[:, None] * n - v; e = np.arctan2(q[:, 2], np.hypot(q[:, 0], q[:, 1])); k = np.clip(.5 + 3 * np.sin(e * zebra * 2), 0, 1); col = np.repeat((.15 + .75 * k)[:, None], 3, 1); l = np.ones(len(l)); g = g * 0; rim = rim * 0
    a = np.zeros((H, W, 3)) + A(sky) / 255
    if ground: y, x = np.mgrid[0:H, 0:W]; d = c.f[None, None] * c.k + (x - W / 2 - c.shift[0])[..., None] * c.r - (y - H / 2 - c.shift[1])[..., None] * c.u; a[(d[..., 2] < 0)] = A([.60, .61, .61])
    a[m] = np.clip(col * l[:, None] + g[:, None] + rim[:, None], 0, 1); im = Image.fromarray((a * 255).astype('u1')).resize(cam.size, Image.LANCZOS)
    if out: os.makedirs(os.path.dirname(out) or '.', exist_ok=True); im.save(out)
    return im
def around(M, kind, zoom=1., size=(1200, 700), at=None, dist=None):
    """The usual places to look from: 'left', 'right', 'front', 'back', 'top', 'below', 'nose', 'tail', '3/4', '3/4back', 'above' (from behind and above, as the player often looks). at: what to look at"""
    P = np.concatenate([p.points() for p in M.part.values() if p.T]); lo, hi = P.min(0), P.max(0); c = A(at) if at is not None else (lo + hi) / 2; L = max(hi[0] - lo[0], (hi[1] - lo[1]) * (.9 if kind in ('top', 'below', 'front', 'back', '3/4', '3/4back', 'above') else 0)); zoom *= .55 if kind in ('top', 'below') else .85; d = dict(left=(0, 1, .04), right=(0, -1, .04), front=(-1, 0, .03), back=(1, 0, .06), top=(0, .001, 1), below=(0, .001, -1), nose=(-.8, .55, .12), tail=(.8, .6, .2), above=(.62, .45, .75)); d['3/4'] = (-.75, .7, .18); d['3/4back'] = (.75, .7, .22); q = unit(A(d[kind])); r = dist or 3.2 * L; return Cam(c + q * r, c, 2 * math.degrees(math.atan(.55 * L / r)) / zoom, size)
def sheet(pics, out, wide=2, label=None):
    w = max(p.size[0] for p in pics); h = max(p.size[1] for p in pics); n = (len(pics) + wide - 1) // wide; im = Image.new('RGB', (w * wide, h * n), (255, 255, 255)); d = ImageDraw.Draw(im)
    for i, p in enumerate(pics): im.paste(p, (w * (i % wide), h * (i // wide))); label and d.text((w * (i % wide) + 8, h * (i // wide) + 6), label[i], fill=(0, 0, 0))
    os.makedirs(os.path.dirname(out) or '.', exist_ok=True); im.save(out); return im
def holes(M, state=None): # edges that have a triangle on one side only, by part: (name, how many, metres). Open shells such as lids and fairings have some; the skin must have none but round its openings
    o = {}; k = lambda p: tuple(np.round(p, 4))
    for n, p, d, c in M.posed(**(state or {})):
        E = o.setdefault(n, {}); q = [k(v) for v in p]
        for a, b in zip(q, q[1:] + q[:1]):
            if a == b: continue
            if (b, a) in E and E[b, a] > 0: E[b, a] -= 1
            else: E[a, b] = E.get((a, b), 0) + 1
    r = []
    for n, E in o.items(): e = [q for q, v in E.items() if v > 0]; r.append((n, len(e), sum(np.linalg.norm(A(a) - b) for a, b in e)))
    return sorted(r, key=lambda q: -q[2])
def behind(P, cam, slack=.004): # which pixels show the back of a triangle with nothing right in front of it: a hole, or a sheet that faces the wrong way. Returns the picture of triangle numbers with -1 elsewhere
    I, B, D = raster(P, cam); J, _, F = raster(P, cam, False); return np.where((I >= 0) & (I != J) & (D < F - slack), I, -1), int((I >= 0).sum())
def wrong(M, state=None, size=(700, 420), only='.'):
    """What shows its back to somebody outside: holes in the skin, sheets that face the wrong way, wells that come out through the skin. Looks from ten places; returns [(part, thousandths of all pixels)], largest first. Openings behind open doors show up as well: the pipeline puts a room there"""
    T = triangles(M, state, only); names = T[0]; bad = {}; n = 0
    for k in ('left', 'right', 'front', 'back', 'top', 'below', 'nose', 'tail', '3/4back', 'above'):
        I, m = behind(T[1], around(M, k, 1., size)); n += m; u, c = np.unique(I[I >= 0], return_counts=True)
        for a, b in zip(u, c): bad[names[a]] = bad.get(names[a], 0) + int(b)
    return sorted(((k, round(v / n * 1000, 2)) for k, v in bad.items() if v / n > 2e-5), key=lambda q: -q[1])
