# Mesh kit for the wreck: parts with paint, burn and scrape data per vertex, sheets cut along ragged outlines, tubes, lathes, noise.
import bpy, numpy as np
from mathutils.geometry import delaunay_2d_cdt
from mathutils.bvhtree import BVHTree
from mathutils import Vector
from scipy.ndimage import map_coordinates
from scipy.spatial import cKDTree
PI = np.pi
MAT = {k: i for i, k in enumerate(['paint', 'alu', 'primer', 'fabric', 'lining', 'foil', 'rubber', 'steel', 'glass', 'dark', 'comp', 'wool'])}
WHITE = (.9905, .9905)  # a plain white spot of the atlas, for everything that has only a colour

def rot(ax, a):
    c, s = np.cos(a), np.sin(a)
    return np.array({'x': [[1, 0, 0], [0, c, -s], [0, s, c]], 'y': [[c, 0, s], [0, 1, 0], [-s, 0, c]], 'z': [[c, -s, 0], [s, c, 0], [0, 0, 1]]}[ax])
def euler(y=0, x=0, z=0): return rot('y', y) @ rot('x', x) @ rot('z', z)
def unit(v): v = np.asarray(v, float); return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-12)

def _hash(i, seed): # stable lattice noise
    h = (i[..., 0] * 374761393 + i[..., 1] * 668265263 + i[..., 2] * 2147483647 + seed * 1274126177) & 0xffffffff
    h = ((h ^ (h >> 13)) * 1274126177) & 0xffffffff; return ((h ^ (h >> 16)) & 0xffff) / 65535.
def noise(P, scale=1, seed=0): # -1..1
    p = np.asarray(P, float); p = (p if p.shape[-1] == 3 else np.concatenate([p, np.zeros(p.shape[:-1] + (3 - p.shape[-1],))], -1)) / scale
    i = np.floor(p).astype(np.int64); f = p - i; f = f * f * (3 - 2 * f); r = 0
    for dx in (0, 1):
        for dy in (0, 1):
            for dz in (0, 1): r = r + _hash(i + np.array([dx, dy, dz]), seed) * (f[..., 0] if dx else 1 - f[..., 0]) * (f[..., 1] if dy else 1 - f[..., 1]) * (f[..., 2] if dz else 1 - f[..., 2])
    return r * 2 - 1
def ss(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)

class Part:
    def __init__(self): self.b = []; self.n = 0
    def add(self, P, F, mat='paint', col=(1, 1, 1), uv=None, m=None, E=0, S=0, lod=0, smooth=35, hole=False):
        P = np.asarray(P, float).reshape(-1, 3); F = np.asarray(F, int).reshape(-1, 3); n = len(P)
        if not len(F): return self
        full = lambda v, k: np.broadcast_to(np.asarray(v, float).reshape(-1, k) if k > 1 else np.asarray(v, float).reshape(-1, 1), (n, k)).copy()
        if m is None: m = np.c_[P[:, 2] + P[:, 0] * .37, P[:, 1] + P[:, 0] * .61]
        self.b.append(dict(P=P, F=F, mat=MAT[mat] + (32 if hole else 0), col=full(col, 3), uv=full(WHITE if uv is None else uv, 2), m=full(m, 2), E=full(E, 1), S=full(S, 1), lod=lod, smooth=smooth)); return self
    def move(self, R=None, t=(0, 0, 0), s=1):
        for b in self.b: b['P'] = (b['P'] * s) @ (np.eye(3) if R is None else R).T + np.asarray(t, float)
        return self
    def warp(self, f): 
        for b in self.b: b['P'] = f(b['P'])
        return self
    def heat(self, f): # set exposure from position
        for b in self.b: b['E'] = np.maximum(b['E'], np.asarray(f(b['P']), float).reshape(-1, 1))
        return self
    def join(self, o, R=None, t=(0, 0, 0), s=1, lod=None, E=None):
        for b in o.b: c = {k: (v.copy() if isinstance(v, np.ndarray) else v) for k, v in b.items()}; c['P'] = (c['P'] * s) @ (np.eye(3) if R is None else R).T + np.asarray(t, float); c['lod'] = b['lod'] if lod is None else lod; self.b.append(c); (E is not None) and c.update(E=np.maximum(c['E'], E))
        return self
    def tris(self): return sum(len(b['F']) for b in self.b)
    def bounds(self): P = np.concatenate([b['P'] for b in self.b]); return P.min(0), P.max(0)
    def finish(self, minlod=0): # corner normals by crease angle, then weld
        V = {k: [] for k in ('P', 'N', 'uv', 'm', 'col', 'E', 'S', 'mat')}; Fs = []; L = []; off = 0
        for b in self.b:
            if b['lod'] < minlod: continue
            P, F = b['P'], b['F']; A, B, C = P[F[:, 0]], P[F[:, 1]], P[F[:, 2]]; fn = np.cross(B - A, C - A); ar = np.linalg.norm(fn, axis=1); ok = ar > 1e-9; F = F[ok]; fn = fn[ok]; ar = ar[ok]
            if not len(F): continue
            un = fn / ar[:, None]; key = np.unique(np.round(P * 2e4).astype(np.int64), axis=0, return_inverse=True)[1].ravel(); ck = key[F].ravel(); cf = np.repeat(np.arange(len(F)), 3)
            o = np.argsort(ck, kind='stable'); sk, sf = ck[o], cf[o]; st = np.searchsorted(sk, sk, 'left'); en = np.searchsorted(sk, sk, 'right'); cnt = en - st; mx = cnt.max(); acc = np.zeros((len(o), 3)); ct = np.cos(np.radians(b['smooth']))
            for j in range(mx):
                g = np.nonzero(cnt > j)[0]; nf = sf[st[g] + j]; same = (un[nf] * un[sf[g]]).sum(1) > ct; acc[g[same]] += fn[nf[same]]
            N = np.zeros_like(acc); N[o] = unit(acc); ci = F.ravel(); q = np.c_[np.round(N * 100).astype(int), ci]; uq, inv = np.unique(q, axis=0, return_inverse=True); vi = uq[:, 3]
            first = np.zeros(len(uq), int); first[inv.ravel()[::-1]] = np.arange(len(ci))[::-1]
            V['P'].append(P[vi]); V['N'].append(N[first]); V['uv'].append(b['uv'][vi]); V['m'].append(b['m'][vi]); V['col'].append(b['col'][vi]); V['E'].append(b['E'][vi, 0]); V['S'].append(b['S'][vi, 0]); V['mat'].append(np.full(len(vi), b['mat'])); Fs.append(inv.reshape(-1, 3) + off); L.append(np.full(len(F), b['lod'])); off += len(vi)
        r = {k: np.concatenate(v) for k, v in V.items()}; r['F'] = np.concatenate(Fs); r['lod'] = np.concatenate(L); r['N'] = np.where(np.isfinite(r['N']), r['N'], [0, 1, 0]); return r

# ---------------------------------------------------------------- solids
def box(p, c, s, R=None, **k):
    x, y, z = np.asarray(s, float) / 2; V = np.array([[a * x, b * y, d * z] for a in (-1, 1) for b in (-1, 1) for d in (-1, 1)]); V = V if R is None else V @ R.T
    p.add(V + c, [[0, 1, 3], [0, 3, 2], [4, 6, 7], [4, 7, 5], [0, 4, 5], [0, 5, 1], [2, 3, 7], [2, 7, 6], [0, 2, 6], [0, 6, 4], [1, 5, 7], [1, 7, 3]], smooth=20, **k); return p
def grid(nu, nv, flip=False): # triangles of a (nu, nv) point grid
    i, j = np.meshgrid(np.arange(nu - 1), np.arange(nv - 1), indexing='ij'); a = (i * nv + j).ravel(); F = np.r_[np.c_[a, a + nv, a + nv + 1], np.c_[a, a + nv + 1, a + 1]]; return F[:, ::-1] if flip else F
def frames(path): # stable frames along a path
    T = unit(np.gradient(path, axis=0)); u = np.array([0, 1, 0]) if abs(T[0][1]) < .9 else np.array([1, 0, 0]); U = []
    for t in T: u = unit(u - t * (u @ t)); U.append(u)
    U = np.array(U); return T, U, np.cross(T, U)
def tube(p, path, r, sides=6, caps=True, **k):
    path = np.asarray(path, float); T, U, V = frames(path); a = np.linspace(0, 2 * PI, sides, endpoint=False); r = np.broadcast_to(r, len(path)); n = len(path)
    P = path[:, None] + r[:, None, None] * (U[:, None] * np.cos(a)[None, :, None] + V[:, None] * np.sin(a)[None, :, None]); i, j = np.meshgrid(np.arange(n - 1), np.arange(sides), indexing='ij'); a0 = (i * sides + j).ravel(); a1 = (i * sides + (j + 1) % sides).ravel()
    F = np.r_[np.c_[a0, a1, a1 + sides], np.c_[a0, a1 + sides, a0 + sides]]; P = P.reshape(-1, 3)
    if caps: F = np.r_[F, [[0, i + 1, i] for i in range(1, sides - 1)], [[(n - 1) * sides, (n - 1) * sides + i, (n - 1) * sides + i + 1] for i in range(1, sides - 1)]]
    k.setdefault('smooth', 60); p.add(P, F, **k); return p
def lathe(p, prof, n=32, R=None, t=(0, 0, 0), a0=0, a1=2 * PI, squash=None, uvf=None, **k): # profile [(z, r)], axis z
    prof = np.asarray(prof, float); a = np.linspace(a0, a1, n + 1); z, r = prof[:, 0], prof[:, 1]
    P = np.stack([r[:, None] * np.sin(a), r[:, None] * np.cos(a), np.repeat(z[:, None], n + 1, 1)], -1); P = P if squash is None else squash(P); s = np.r_[0, np.cumsum(np.hypot(np.diff(z), np.diff(r)))]
    m = np.stack([np.repeat(s[:, None], n + 1, 1), a * max(r.max(), .1) + 0 * s[:, None]], -1)
    if uvf is not None: k['uv'] = uvf(np.repeat(((z - z.min()) / max(1e-6, np.ptp(z)))[:, None], n + 1, 1).ravel(), np.broadcast_to((a - a0) / (2 * PI), (len(z), n + 1)).ravel())
    P = P.reshape(-1, 3); P = P if R is None else P @ R.T; p.add(P + t, grid(len(z), n + 1), m=m.reshape(-1, 2), **{'smooth': 40, **k}); return p
def ribbon(p, path, prof, normal=None, **k): # sweep an open or closed 2D profile [(side, out)] along a path
    path = np.asarray(path, float); T = unit(np.gradient(path, axis=0)); N = frames(path)[1] if normal is None else unit(np.asarray(normal) - T * (np.asarray(normal) * T).sum(1, keepdims=True)); B = np.cross(T, N); prof = np.asarray(prof, float)
    P = path[:, None] + B[:, None] * prof[None, :, :1] + N[:, None] * prof[None, :, 1:2]; p.add(P.reshape(-1, 3), grid(len(path), len(prof)), **{'smooth': 25, **k}); return p

# ---------------------------------------------------------------- sheets with ragged outlines
def inside(poly, q):
    a = np.asarray(poly); b = np.roll(a, -1, 0); r = np.zeros(len(q), bool)
    for (x0, y0), (x1, y1) in zip(a, b):
        if y0 == y1: continue
        c = (y0 > q[:, 1]) != (y1 > q[:, 1]); r ^= c & (q[:, 0] < (x1 - x0) * (q[:, 1] - y0) / (y1 - y0) + x0)
    return r
def dense(poly, d, closed=True):
    a = np.asarray(poly, float); o = []
    for i in range(len(a) - (0 if closed else 1)): p, q = a[i], a[(i + 1) % len(a)]; n = max(1, int(np.ceil(np.linalg.norm(q - p) / d))); o += [p + (q - p) * k / n for k in range(n)]
    return np.array(o if closed else o + [a[-1]])
def cut(outer, holes=(), pts=None, d=.25): # triangles of a flat shape with holes; returns (points, faces)
    rings = [dense(outer, d)] + [np.asarray(h, float) for h in holes]; V = np.concatenate(rings); E = []; o = 0
    for r in rings: E += [(o + i, o + (i + 1) % len(r)) for i in range(len(r))]; o += len(r)
    if pts is not None and len(pts):
        seg = np.concatenate([dense(r, d * .3) for r in rings]); near = cKDTree(seg).query(pts)[0] > d * .38 if np.isscalar(d) else True; q = pts[near & inside(rings[0], pts)]
        for h in rings[1:]: q = q[~inside(h, q)]
        if len(q): pr = cKDTree(q).query_pairs(d * .45, output_type='ndarray'); q = np.delete(q, np.unique(pr[:, 1]) if len(pr) else [], 0) # no slivers: they flip and show as dark specks
        V = np.r_[V, q]
    v, _, f = delaunay_2d_cdt([Vector(x) for x in V], E, [], 0, 1e-5)[:3]; v = np.array([tuple(x) for x in v]); f = np.array([t[:3] for t in f if len(t) >= 3], int); c = v[f].mean(1); k = inside(rings[0], c)
    for h in rings[1:]: k &= ~inside(h, c)
    f = f[k]; x = v[f]; s = (x[:, 1, 0] - x[:, 0, 0]) * (x[:, 2, 1] - x[:, 0, 1]) - (x[:, 1, 1] - x[:, 0, 1]) * (x[:, 2, 0] - x[:, 0, 0]); f = np.where(s[:, None] < 0, f[:, ::-1], f); f = f[np.abs(s) > 1e-8]
    u, i = np.unique(f, return_inverse=True); return v[u], i.reshape(-1, 3)
def rrect(cx, cy, w, h, r, n=3): # rounded rectangle, counter-clockwise
    o = []
    for sx, sy, a0 in ((1, 1, 0), (-1, 1, PI / 2), (-1, -1, PI), (1, -1, 1.5 * PI)): o += [(cx + sx * (w / 2 - r) + r * np.cos(a0 + a), cy + sy * (h / 2 - r) + r * np.sin(a0 + a)) for a in np.linspace(0, PI / 2, n)]
    return np.array(o)
def ragged(poly, d, amp, rng, keep=None): # tear a straight-edged outline: straight runs of very different length, a few deep bites, little fuzz
    a = dense(poly, d); n = np.roll(a, -1, 0) - np.roll(a, 1, 0); n = unit(np.c_[n[:, 1], -n[:, 0]]); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(a, axis=0), axis=1))]; L = s[-1] + np.linalg.norm(a[0] - a[-1]); b = [0]
    while b[-1] < L: b.append(b[-1] + d * (rng.uniform(.4, 1.6) if rng.random() < .45 else rng.uniform(2.5, 8)))
    b = np.array(b[:-1]); o = rng.normal(0, .75, len(b)) * amp; o[rng.random(len(b)) < .14] -= amp * 2.2; w = np.interp(s, b, o, period=L) + rng.normal(0, 1, len(a)) * amp * .10
    return a + n * (w if keep is None else w * keep(a))[:, None]

# ---------------------------------------------------------------- the hull as a map (z, angle, depth) -> metres
class Hull:
    def __init__(self, f):
        h = np.load(f); self.h = h; self.Z, self.cy = h['Z'], h['cy']; R = h['R'].copy(); Z = self.Z
        for a, b in ((-3.35, -1.6), (.0, 1.35)): # wheel wells and wing root notches: bridge them from their neighbours
            i = np.nonzero((Z > a) & (Z < b))[0]; r0, r1 = R[i[0] - 1], R[i[-1] + 1]; w = ((Z[i] - Z[i[0]]) / (Z[i[-1]] - Z[i[0]]))[:, None]; br = r0 * (1 - w) + r1 * w; br += .10 * np.exp(-((np.abs(h['A']) - 2.35) / .35) ** 2) * np.sin(w * PI) * .4; R[i] = np.maximum(np.minimum(R[i], br * 1.03), br) if a < -3 else br
        self.R = R
    def rad(self, z, t): i, j = np.broadcast_arrays(np.interp(z, self.Z, np.arange(len(self.Z))), (np.asarray(t, float) + PI) / (2 * PI) * 240); return map_coordinates(self.R, [i.ravel(), j.ravel()], order=1, mode='nearest').reshape(i.shape)
    def __call__(self, z, t, n=0):
        z, t = np.broadcast_arrays(np.asarray(z, float), np.asarray(t, float)); r = self.rad(z, t) - n; c = np.interp(z, self.Z, self.cy); return np.stack([r * np.sin(t), c + r * np.cos(t), z], -1)
    def normal(self, z, t): return np.stack([np.sin(t), np.cos(t), 0 * np.asarray(t)], -1)
    def theta(self, x, y, z): return np.arctan2(x, y - np.interp(z, self.Z, self.cy))
    def at_y(self, y, z, side): # angle where the hull has this height
        ts = np.linspace(.05, PI - .05, 400); return side * ts[np.argmin(np.abs(self(np.full(400, z), ts)[:, 1] - y))]
RA = 1.9 # metres of arc per radian in the flat map (z, a = angle * RA)

# ---------------------------------------------------------------- light and export
def shade(items, rays=48, dist=2.6, gy=None, tmp=None): # how open the sky is at each vertex, front and back. items = [(arrays, ground plane matrix or None)]
    import time
    dirs = []; g = (1 + 5 ** .5) / 2
    for i in range(rays * 2): z = 1 - (2 * i + 1) / (rays * 2); r = (1 - z * z) ** .5; a = 2 * PI * i / g; dirs.append((r * np.cos(a), z, r * np.sin(a)))
    for a, plane in items: # Cycles bakes this quickly; front from the normals, back from the flipped mesh
        out = []
        for flip in (0, 1):
            bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.samples = rays; sc.cycles.device = 'CPU'; sc.render.threads_mode = 'FIXED'; sc.render.threads = 3
            w = bpy.data.worlds.new('w'); sc.world = w; w.light_settings.distance = dist
            use = a['lod'] < 3; F = a['F'][use]; F = F[:, ::-1] if flip else F; P = a['P']; me = bpy.data.meshes.new('m'); me.from_pydata(P.tolist(), [], F.tolist()); me.polygons.foreach_set('use_smooth', np.ones(len(F), bool)); me.normals_split_custom_set_from_vertices(((-a['N']) if flip else a['N']).tolist()); ob = bpy.data.objects.new('o', me); sc.collection.objects.link(ob)
            if plane is not None: # (R, t): y = 0 in the resting pose
                R, t = plane; q = (np.array([[-60, -.01, -60], [60, -.01, -60], [60, -.01, 60], [-60, -.01, 60]]) - t) @ R; g_ = bpy.data.meshes.new('g'); g_.from_pydata(q.tolist(), [], [(0, 1, 2, 3)]); sc.collection.objects.link(bpy.data.objects.new('g', g_))
            at = me.color_attributes.new('ao', 'FLOAT_COLOR', 'POINT'); me.color_attributes.active_color = at; bpy.context.view_layer.objects.active = ob; ob.select_set(True); mt = bpy.data.materials.new('x'); me.materials.append(mt)
            sc.render.bake.target = 'VERTEX_COLORS'; bpy.ops.object.bake(type='AO'); c = np.zeros(len(P) * 4, np.float32); at.data.foreach_get('color', c); out.append(np.clip(c.reshape(-1, 4)[:, 0], 0, 1))
        a['ao'], a['aob'] = out
        far = np.unique(a['F'][a['lod'] == 3]); a['ao'][far] = np.maximum(a['ao'][far], .9); a['aob'][far] = .15

def save(work, pieces, info): # pieces = [(name, arrays, meta, opts)]
    import json
    buf = bytearray(); recs = []
    def put(x, ty): o = len(buf); buf.extend(np.ascontiguousarray(x, ty).tobytes()); return o
    for name, a, meta, opt in pieces:
        n = len(a['P']); X = np.c_[a['E'], a['S'], a['mat'], a.get('ao', np.ones(n)), a.get('aob', np.ones(n))]
        recs.append(dict(name=name, nv=n, nf=len(a['F']), P=put(a['P'], 'f4'), N=put(a['N'], 'f4'), uv=put(a['uv'], 'f4'), m=put(a['m'], 'f4'), col=put(a['col'], 'f4'), X=put(X, 'f4'), F=put(a['F'], 'u4'), L=put(a['lod'], 'u4'), meta=meta, **opt))
    open(work + '/raw.bin', 'wb').write(buf); json.dump(dict(pieces=recs, info=info), open(work + '/raw.json', 'w'))
