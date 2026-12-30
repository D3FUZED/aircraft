# match.py: finds where a photograph was taken from, by points that are known in it and on the aircraft, lays the model's outline over it, and puts model and photo side by side. Photographs are only looked at: nothing of them goes into the game.
# marks.json: {"name": {"photo": "file.jpg", "marks": [[px, py, x, y, z, weight, "what"], ...]}} : pixels in the photo, and metres of the kit (x behind the nose, y to the left, z above the ground). Eight points or more, spread over the whole picture and not all in one plane. Weight 0: only shown
# In Python: cam, off = fit(marks, size); overlay(M, cam, photo, out). As a program: match.py <file.ac> <marks.json> <name> <out.png> [scale]
import sys, os, re, json, math, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation
from PIL import Image
from core import *
import look

def camera(p, size): # p: turns (3), place (3), log of the focal length, middle of the lens (2)
    c = object.__new__(look.Cam); R = Rotation.from_rotvec(p[:3]).as_matrix(); c.r, c.u, c.f = R[0], -R[1], R[2]; c.eye = (-R.T @ p[3:6]) * FLIP; c.k = math.exp(p[6]); c.size = tuple(size); c.shift = (p[7], p[8]) if len(p) > 7 else (0, 0); return c
def fit(marks, size, crop=False, focal=None, trust=2):
    """The camera of a photo of size = (width, height). crop: the photo is a piece of a larger one (the middle of the lens may lie elsewhere). focal: pixels, if known. Returns the camera and how far each point is off in pixels"""
    m = [q for q in marks if q[5] > 0]; U = A([q[:2] for q in m]); X3 = A([q[2:5] for q in m]) * FLIP; w = A([q[5] for q in m]); c = X3.mean(0); best = None; s = max(size) / 1500
    def res(p): Q = Rotation.from_rotvec(p[:3]).apply(X3) + p[3:6]; z = np.maximum(Q[:, 2], .5); f = math.exp(p[6]); e = np.stack([Q[:, 0] / z * f + size[0] / 2, Q[:, 1] / z * f + size[1] / 2], 1) - U; e = e + p[7:9] if len(p) > 7 else e; r = (e * w[:, None]).ravel() / s; return np.r_[r, (p[7:9] / s * .01 if len(p) > 7 else []), ((p[6] - math.log(focal)) * 300 if focal else [])]
    span = np.ptp(U, 0).max(); L = np.linalg.norm(np.ptp(X3, 0))
    for a in range(0, 360, 30):
        for el in (-8, 5, 30):
            for d in (25, 80): # tries from all sides, near and far
                f = -A([math.cos(math.radians(a)) * math.cos(math.radians(el)), math.sin(math.radians(a)) * math.cos(math.radians(el)), math.sin(math.radians(el))]); r = unit(np.cross(f, [0, 0, 1])); dn = np.cross(f, r); R = np.stack([r, dn, f]); p = np.r_[Rotation.from_matrix(R).as_rotvec(), -R @ (c - f * d), math.log(focal or span / L * d * 1.2)]
                q = least_squares(res, p, x_scale=np.r_[.02, .02, .02, .5, .5, 4, .1], loss="soft_l1", f_scale=1.5 * trust, max_nfev=60)
                if (best is None or q.cost < best.cost) and ((Rotation.from_rotvec(q.x[:3]).apply(X3) + q.x[3:6])[:, 2] > 1).all(): best = q
    p = np.r_[best.x, 0, 0] if crop else best.x; q = least_squares(res, p, x_scale=np.r_[.02, .02, .02, .5, .5, 4, .1, 20, 20][:len(p)], loss="soft_l1", f_scale=trust, max_nfev=4000); cam = camera(q.x, size); X4 = A([m_[2:5] for m_ in marks]); e = cam.pixels(X4)[0] - A([m_[:2] for m_ in marks]); return cam, e
def report(marks, cam, e): print('camera at x %.1f y %.1f z %.1f, %.0f px focal length; middle error %.1f px' % (*cam.eye, cam.k, np.median(np.hypot(*e.T)))); [print('  %-30s off by %6.1f right %6.1f down  (%.0f mm)' % (m[6], *d, np.hypot(*d) * (cam.pixels(A([m[2:5]]))[1][0]) / cam.k * 1000)) for m, d in zip(marks, e)]
def picks(folder, name): # the marks of a photo that the dossier's maker measured already: (photo file, marks)
    P = json.load(open(folder + '/obs.json'))['photos'][name]; S = json.load(open(folder + '/sol.json'))['points']; out = []
    for k, v in P['pts'].items():
        n, sd = k.rsplit('.', 1); q = S.get(n, S.get(n + '@' + P['group']))
        if q: out.append([v[0], v[1], q[0], q[1] * (-1 if sd == 'R' else 1), q[2], 1, k])
    return P['file'], out
def read_ac(f): # an .ac file as the triangles that look.py draws
    names, P, C = [], [], []; mats = []; name = ''; V = []; L = open(f).read().split('\n'); i = 0
    while i < len(L):
        l = L[i]
        if l.startswith('MATERIAL'): mats.append([float(v) for v in l.split('rgb')[1].split()[:3]])
        elif l.startswith('name'): name = l.split('"')[1]
        elif l.startswith('numvert'): n = int(l.split()[1]); V = A([[float(v) for v in q.split()[:3]] for q in L[i + 1:i + 1 + n]]).reshape(-1, 3)[:, [0, 2, 1]]; i += n
        elif l.startswith('mat '): mt = int(l.split()[1])
        elif l.startswith('refs'):
            n = int(l.split()[1]); q = [int(v.split()[0]) for v in L[i + 1:i + 1 + n]]; i += n
            for k in range(1, n - 1): names.append(name); P.append(V[[q[0], q[k], q[k + 1]]]); C.append(mats[mt])
        i += 1
    P = A(P); N = unit(-np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0])); return names, P, np.repeat(N[:, None], 3, 1), A(C), np.full((len(P), 3, 2), -1.), [''] * len(P)
def edges(T, cam, fold=.82): # two pictures: where the shape ends, and where its parts meet or fold
    names, P = T[0], T[1]; I, B, D = look.raster(P, cam); num = {n: i for i, n in enumerate(dict.fromkeys(names))}; ob = np.where(I >= 0, A([num[n] for n in names])[I], -1); f = unit(np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0])); n = np.where(I[..., None] >= 0, f[I], 0); z = np.where(I >= 0, D, 1e4); E, K = np.zeros(I.shape, bool), np.zeros(I.shape, bool)
    for ax in (0, 1): sl = [slice(None)] * 2; sl[ax] = slice(0, -1); sl = tuple(sl); d = np.abs(np.diff(z, axis=ax)); n1 = np.maximum(np.roll(d, 1, ax), np.roll(d, -1, ax)); E[sl] |= (d > .35) & ((d > 2.5 * n1) | (d > 50)); m = [slice(None)] * 2; m[ax] = slice(1, None); K[sl] |= (np.diff(ob, axis=ax) != 0) | ((n[sl] * n[tuple(m)]).sum(-1) < fold)
    return E, K & ~E & (I >= 0)
def overlay(M, cam, photo, out, scale=1.5, box=None, state=None, marks=None): # M: a Model or what read_ac gave. red: outline, yellow: parts and folds, blue rings: the marks. box: (x0, y0, x1, y1) of the photo
    T = look.triangles(M, state) if hasattr(M, 'part') else M; im = Image.open(photo).convert('RGB'); c = cam.scaled(scale); a = np.asarray(im.resize(c.size, Image.LANCZOS), float).copy(); E, K = edges(T, c); a[K] = a[K] * .35 + A([255, 230, 0]) * .65; a[E] = [255, 0, 60]
    for m in marks or []:
        x, y = int(m[0] * scale), int(m[1] * scale)
        if 0 <= x < a.shape[1] and 0 <= y < a.shape[0]: a[max(0, y - 5):y + 6, [max(0, x - 5), min(a.shape[1] - 1, x + 5)]] = [0, 90, 255]; a[[max(0, y - 5), min(a.shape[0] - 1, y + 5)], max(0, x - 5):x + 6] = [0, 90, 255]
    im = Image.fromarray(a.astype('u1')); im = im.crop([int(v * scale) for v in box]) if box else im; im.save(out); return im
def beside(M, cam, photo, out, scale=1., state=None, paint=None): # the photo and the model from the same place, side by side: the way to compare forms and light
    c = cam.scaled(scale); im = Image.open(photo).convert('RGB').resize(c.size, Image.LANCZOS); m = look.picture(M, c, state=state, paint=paint) if hasattr(M, 'part') else look.picture(None, c, T=M); return look.sheet([im, m], out, 2 if c.size[0] < 1.6 * c.size[1] else 1)
if __name__ == '__main__':
    ac, mk, name, out = sys.argv[1:5]; J = json.load(open(mk))[name]; ph = os.path.join(os.path.dirname(os.path.abspath(mk)), J['photo']); size = Image.open(ph).size; cam, e = fit(J['marks'], size, J.get('crop', False)); report(J['marks'], cam, e); T = read_ac(ac); s = float(sys.argv[5]) if len(sys.argv) > 5 else 1.5; overlay(T, cam, ph, out, s, marks=J['marks']); beside(T, cam, ph, out.rsplit('.', 1)[0] + '-beside.png')
