# paint_kit.py: the white picture of the aircraft, drawn in metres on the places that Model.layout() made, and the small picture with the ramps of bare metal, dull metal, glass and rubber.
import math, os, numpy as np
from PIL import Image
from core import *
W, H, SS = 2048, 1024, 2 # drawn twice as large, so that slanted lines are smooth
WHITE = (243, 243, 241); FAINT = (222, 223, 221); LINE = (196, 197, 197); SEAM = (150, 152, 153); DARK = (92, 94, 96); BLACK = (34, 35, 37); RUBBER = (58, 60, 62); STEEL = (176, 179, 183); FRAME = (150, 152, 154); GLASS = (44, 51, 60); SOOT = (206, 204, 199)
# what bare metal mirrors: light ground below, a soft grey horizon over a third of the edge, a light sky above. height of the direction -> colour. A sharp dark line at the horizon made a black stripe along every front edge; on photos of clean aircraft it is a broad, soft shade
METAL = ([-1, -.75, -.50, -.30, -.12, .04, .20, .38, .60, .82, 1.], [(164, 165, 165), (172, 173, 173), (176, 177, 176), (164, 166, 168), (147, 151, 157), (152, 159, 169), (180, 188, 199), (212, 220, 228), (234, 239, 243), (241, 244, 247), (238, 242, 246)])
MIRROR = ([-1, -.86, -.72, -.55, -.30, -.10, -.02, .05, .14, .30, .6, 1.], [(214, 217, 219), (150, 153, 156), (92, 95, 99), (188, 191, 193), (226, 228, 228), (170, 164, 155), (84, 78, 70), (98, 98, 98), (176, 186, 196), (214, 223, 231), (236, 241, 245), (248, 250, 251)]) # a polished lip: the apron, the dark side of the aircraft in it, a sharp brown horizon and the bright sky
DULL = ([-1, -.4, 0, .4, 1.], [(84, 80, 75), (104, 99, 93), (92, 89, 85), (128, 124, 118), (150, 147, 141)])
PANE = ([-1, -.2, 0, .25, .6, 1.], [(26, 29, 33), (30, 34, 39), (36, 41, 48), (48, 56, 66), (66, 77, 90), (84, 97, 112)])
RUBBERS = ([-1, 0, 1.], [(28, 28, 29), (36, 37, 38), (56, 57, 59)])

class Area:
    """One place in the picture. Points are metres in it, as the shape's own uv gives them: see where() of the painter for the usual ones"""
    def __init__(s, img, q): s.img, s.q = img, q
    def px(s, P): P = A(P); return np.stack([(s.q['x'] + (P[..., 0] - s.q['a0']) * s.q['ka']) * SS, (s.q['y'] + (s.q['b1'] - P[..., 1]) * s.q['kb']) * SS], -1)
    def _box(s, P, more): # the pixels round it, and where they are in metres
        q = s.px(P).reshape(-1, 2); m = more * max(s.q['ka'], s.q['kb']) * SS + 2; x0, y0 = s.q['x'] * SS - 6, s.q['y'] * SS - 6; x1, y1 = x0 + (s.q['a1'] - s.q['a0']) * s.q['ka'] * SS + 12, y0 + (s.q['b1'] - s.q['b0']) * s.q['kb'] * SS + 12; lo = np.maximum(q.min(0) - m, [max(0, x0), max(0, y0)]).astype(int); hi = np.minimum(q.max(0) + m, [min(W * SS, x1), min(H * SS, y1)]).astype(int)
        if (hi <= lo).any(): return None
        x, y = np.arange(lo[0], hi[0]) + .5, np.arange(lo[1], hi[1]) + .5; X_, Y_ = np.meshgrid((x / SS - s.q['x']) / s.q['ka'] + s.q['a0'], s.q['b1'] - (y / SS - s.q['y']) / s.q['kb']); return (slice(lo[1], hi[1]), slice(lo[0], hi[0])), np.stack([X_, Y_], -1)
    def _mix(s, sl, c, a): a = a[..., None]; s.img[sl] = s.img[sl] * (1 - a) + A(c) * a
    @staticmethod
    def _far(Q, L, closed): # distance to a line in metres
        L = A(L); E = list(zip(L, np.roll(L, -1, 0))) if closed else list(zip(L, L[1:])); d = np.full(Q.shape[:2], 1e9)
        for a, b in E: v = b - a; k = np.clip(((Q - a) @ v) / max(v @ v, 1e-12), 0, 1); d = np.minimum(d, np.hypot(Q[..., 0] - a[0] - k * v[0], Q[..., 1] - a[1] - k * v[1]))
        return d
    def one(s): return 1 / min(s.q['ka'], s.q['kb']) / SS # metres in one pixel
    def fill(s, L, c, soft=0., top=None): # an outline; top: the colour changes to this one towards its upper edge
        b = s._box(L, soft + .02)
        if b is None: return s
        sl, Q = b; i = inside(Q, L); d = s._far(Q, L, True) * np.where(i, 1, -1); a = np.clip(d / max(soft, s.one()) + .5, 0, 1)
        if top is not None: y = A(L)[:, 1]; k = np.clip((Q[..., 1:] - y.min()) / max(np.ptp(y), 1e-6), 0, 1); c = A(c) * (1 - k) + A(top) * k
        s._mix(sl, c, a); return s
    def line(s, L, w=.01, c=LINE, closed=False, soft=0.): # w: width in metres; a thinner one than a pixel becomes fainter instead
        b = s._box(L, w + soft)
        if b is None: return s
        sl, Q = b; L = A(L); a = np.zeros(Q.shape[:2]) # each piece is at least one whole pixel of the picture wide, measured across it: a thinner slanted line broke up into dots
        for p, q in (zip(L, np.roll(L, -1, 0)) if closed else zip(L, L[1:])):
            v = q - p; l = max(math.hypot(*v), 1e-9); o = abs(v[1] / l) / s.q['ka'] + abs(v[0] / l) / s.q['kb'] if l > 1e-5 else s.one(); k = np.clip(((Q - p) @ v) / max(v @ v, 1e-12), 0, 1); d = np.hypot(Q[..., 0] - p[0] - k * v[0], Q[..., 1] - p[1] - k * v[1]); w1 = max(w, o); a = np.maximum(a, np.clip((w1 / 2 - d) / max(soft, o) + .5, 0, 1) * min(1, (w / o) ** .7))
        s._mix(sl, c, a); return s
    def ring(s, L, w=.01, c=LINE, soft=0.): return s.line(L, w, c, True, soft) # round an outline
    def dot(s, p, r=.01, c=SEAM): return s.line([p, A(p) + 1e-6], 2 * r, c)
    def rivets(s, L, step=.05, r=.004, c=LINE):
        for p in dense(L, step, False): s.dot(p, r, c)
        return s
    def text(s, *a): raise SystemExit('no names, numbers or marks in the white picture: the paint kit puts them on')
class Painter:
    """p = Painter(M); p['wingLt'].line([(3, -8), (6, -9)]). M: the Model after layout(), or the folder with its shape.json"""
    def __init__(s, M, white=WHITE):
        import json; s.sheet = M.sheet if hasattr(M, 'sheet') else json.load(open(M + '/shape.json'))['sheet']; s.img = np.full((H * SS, W * SS, 3), white, float)
    def __getitem__(s, place): return Area(s.img, s.sheet[place])
    def has(s, place): return place in s.sheet
    @staticmethod
    def on_body(skin, L, sd=1): return [skin.uv(sd, x, t) for x, t in L] # an outline (x, direction) from Loft.zy, yu or yo, or from a Cut -> metres in bodyL or bodyR
    @staticmethod
    def on_wing(S, L, sd=1, top=1): return [(S.place(x, y)[0] * sd * top, -x) for x, y in L] # (x, y) in the plan -> metres in the wing's upper (top=1) or lower (-1) place
    @staticmethod
    def on_fin(S, L, left=1): return [(S.place(x, z, 2)[0] * left, -x) for x, z in L]
    def save(s, folder, name): # the picture, and the ramps beside it: <name>.png and <name>m.png
        os.makedirs(folder, exist_ok=True); im = s.img.reshape(H, SS, W, SS, 3).mean((1, 3)); Image.fromarray(np.clip(im + .5, 0, 255).astype('u1')).save(f'{folder}/{name}.png'); m = np.full((H, W, 3), 128.)
        for k, r in (('~metal', METAL), ('~dull', DULL), ('~glass', PANE), ('~rubber', RUBBERS), ('~mirror', MIRROR)): q = s.sheet[k]; x0, y0 = int(q['x']) - 4, int(q['y']) - 4; y = np.arange(y0, int(q['y'] + 64) + 5); n = 1 - (y + .5 - q['y']) / 32; h = np.clip(np.arange(-4, 37) / 32, 0, 1); c = np.stack([np.interp(n, r[0], A(r[1])[:, j]) for j in range(3)], -1)[:, None]; m[y0:y0 + len(y), max(0, x0):x0 + 41] = np.clip(c * (1.05 - .10 * h[None, :, None]) if k != '~rubber' else np.repeat(c, 41, 1), 0, 255)[:, max(0, -x0):]
        Image.fromarray(m.astype('u1')).save(f'{folder}/{name}m.png')
