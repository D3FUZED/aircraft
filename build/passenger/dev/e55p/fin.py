# fin.py: the fin, the long thin blade before it and the rudder, as one form: half the thickness over every place of the side view. shape.py cuts it into triangles with build().
# The blade is a knife from above, 2 to 6 cm wide; its sides are hollow where they widen into the fin (52764209817, e300med-186). The joint of the rudder is a real gap with the rudder's round front in it (51317168671, 51704871228).
from hull import *; from surface import foil
BACK = lambda z: 14.09 + (z - 2.54) * .3978 # the rear edge of the rudder
FRONT = [(9.50, 2.781), (10.0, 2.886), (10.55, 3.001), (11.1, 3.116), (11.6, 3.221), (12.02, 3.309), (12.12, 3.348), (12.20, 3.408), (12.275, 3.492), (12.43, 3.695), (12.66, 3.985), (12.90, 4.28), (12.95, 4.36), (12.975, 4.43)] # one straight line from the crown to a tight corner with the fin (51704871228, 51607319538)
_f = A(FRONT); _s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(_f, axis=0), axis=1))]
BLADE = curve('9.4:.009 10.0:.013 10.5:.018 11.1:.024 11.6:.030 12.1:.036 12.6:.04 13.1:.03 13.5:.007 15:.007'); THICK = straight('2.3:.304 2.8:.298 3.1:.290 3.5:.272 3.7:.260 3.99:.240 4.28:.222 4.36:.218 4.43:.214'); FROM = straight('2.3:11.30 3.49:12.27 3.7:12.43 3.99:12.66 4.28:12.90 4.36:12.95 4.43:12.975'); WIDE = straight('2.3:1.15 2.9:.95 3.2:.62 3.35:.34 3.49:.02 4.5:.02')
def edge_distance(x, z): # metres behind the front line
    p = np.stack(np.broadcast_arrays(A(x), A(z)), -1)[..., None, :]; a, b = _f[:-1], _f[1:]; d = b - a; t = np.clip(((p - a) * d).sum(-1) / (d * d).sum(-1), 0, 1); return np.linalg.norm(a + d * t[..., None] - p, axis=-1).min(-1)
def half(x, z): # half the thickness of the closed form, as if there were no joint
    x, z = np.broadcast_arrays(A(x), A(z)); xf = FROM(z); L = BACK(z) - xf; own = foil(np.clip((x - xf) / L, 0, 1), kind='wing')[0] * THICK(z); own = own - (foil(np.ones(1), kind='wing')[0][0] * THICK(z) - .007) * np.clip(1 - (BACK(z) - x) / .7, 0, 1); w = BLADE(x); d = np.clip(edge_distance(x, z) / (w * 1.15), 0, 1); knife = w * np.sqrt(1 - (1 - d) ** 2); k = np.clip((x - xf) / WIDE(z), 0, 1); k = k * k * (3 - 2 * k); return np.where(z > 3.49, own, knife * (1 - k) + np.maximum(own, knife) * k)
# the joint: from the round corner under the block down to the lowest hinge, where the skin of the fin reaches 13 cm over the rudder, and on to the foot
JOINT = lambda z: 13.42 + (A(z) - 3.17) * .5565
STEP = [(13.42, 3.17), (13.530, 3.106), (13.552, 3.052), (13.402, 2.966), (13.325, 2.985)]
HEEL = 13.196, 2.767 # the front lower corner of the rudder. From there its lower edge falls to the rear, and under it, after a slit, stands a foot that belongs to the fin
SOLE = [(13.196, 2.767), (13.34, 2.676), (13.6, 2.617), (13.85, 2.578), (14.082, 2.545)]; SLIT = .014
TOPZ = 4.404; TAB = .127; TABTOP = 3.778
def nose(x, z): # the rudder: the same form, but its front is a round of 6 cm that dips under the fin's skin
    d = np.clip((A(x) - JOINT(z)) / .058, -.62, 1); return np.maximum(half(x, z) - .058 * (1 - np.sqrt(np.clip(1 - (1 - np.maximum(d, 0)) ** 2, 0, 1))) - np.clip(-d, 0, 1) * .062, .007)
def normal(f, x, z, sd): e = 2e-3; g = lambda a, b: float(f(A([x + a]), A([z + b]))[0]); return unit([-(g(e, 0) - g(-e, 0)) / 2 / e, 1, -(g(0, e) - g(0, -e)) / 2 / e]) * [1, sd, 1]
class FIN: # the places other parts ask for
    @staticmethod
    def on(x, z, top=1, axis=2): return A([x, float(half(x, z)) * top, z]), normal(half, x, z, top)
def build(part, top_of): # top_of(x, y): the height of the body there
    """The three sheets on each side. Returns how many triangles"""
    n0 = sum(len(p.T) for p in part.values()); C = lambda z: BACK(z) - FROM(z)
    rows = []
    for x, z in FRONT: # behind every place of the front line: how far in, square to it, the round of the edge has places of its own
        i = [k for k, p in enumerate(FRONT) if p == (x, z)][0]; t = unit(_f[min(i + 1, len(_f) - 1)] - _f[max(i - 1, 0)]); m = A([t[1], -t[0]]); w = float(BLADE(x)) * 1.15
        rows.append([(x, z)] + ([tuple(A([x, z]) + m * w * k) for k in (.28, 1.0)] if z < 3.45 else [(x + float(C(z)) * c, z) for c in (.007, .03)]))
    lines = [[r[k] for r in rows] for k in range(3)]
    base = [(x, top_of(x, float(half(x, top_of(x, 0)))) - .015) for x in (9.62, 10.2, 10.8, 11.35, 11.8, 12.25, 12.7, 13.1, 13.5, 13.85)] + [(14.05, 2.53)]
    jz = [4.23, 3.91, 3.54]; J = [(float(JOINT(z)), z) for z in jz]; top = [(12.975 + float(C(4.43)) * k, 4.43) for k in (.09, .20, .4)] + [(14.225, 4.43), (14.150, 4.413), (14.103, 4.385)]
    rim = [tuple(p) for p in FRONT] + top + J + STEP + [HEEL] + SOLE[1:] + base[::-1]
    inner = [(float(FROM(z)) + float(C(z)) * c, z) for z in (3.695, 3.985, 4.28) for c in (.09, .22, .45)] + [(12.22, 3.24), (12.42, 3.40), (12.58, 3.49), (12.95, 3.49), (11.35, 2.97), (11.75, 2.97), (12.05, 3.0), (12.05, 3.12), (12.35, 3.05), (12.38, 3.24), (12.8, 3.22), (12.8, 2.93), (11.75, 3.13), (12.3, 2.84)]
    line_ = lambda d, zs: [(float(JOINT(z)) + d, z) for z in zs]; zr = [TOPZ, 4.23, 3.91, 3.54, 3.17, 2.98]; heel = [(HEEL[0] + SLIT * .3, HEEL[1] + SLIT)] + [(x + .004, z + SLIT) for x, z in SOLE[1:]]
    back = lambda z, d=0: (float(BACK(z)) - d, z); notch = [back(TABTOP - .022), back(TABTOP + .010, TAB + .014), back(TABTOP - .036)]
    foot_ = [(heel[0][0] + d, heel[0][1] - max(d, 0) * .6) for d in (-.036, 0, .017, .058)]
    rr = line_(-.036, zr) + [foot_[0], *heel[1:], back(2.98), back(3.4), notch[2], notch[1], notch[0], back(4.05), back(TOPZ)]; stripes = [line_(d, zr) + [foot_[k + 1]] for k, d in enumerate((0, .017, .058)) if k != 1]; tab = [notch[1], back(3.4, TAB), back(2.98, TAB), (13.985, 2.572 + SLIT)]
    ri = [(float(JOINT(z)) + (float(BACK(z)) - float(JOINT(z))) * k, z) for z in (4.1, 3.6, 3.2) for k in (.35, .62)]
    for sd, nm in ((1, 'finL'), (-1, 'finR')):
        for f, L, extra, pts in ((half, rim, [lines[1], lines[2]], inner), (nose, rr, [*stripes, tab], ri)):
            V, T, src = cdt([p for p in pts if inside(p, L)], [list(L) + [L[0]], *extra]); P = [A([x, sd * (0 if f is half and min(math.hypot(x - a, z - b) for a, b in FRONT) < 1e-5 else float(f(x, z))), z]) for x, z in V]; N = []
            for (x, z), p in zip(V, P):
                if f is half and abs(p[1]) < 1e-9: i = min(range(len(FRONT)), key=lambda k: math.hypot(FRONT[k][0] - x, FRONT[k][1] - z)); t = unit(_f[min(i + 1, len(_f) - 1)] - _f[max(i - 1, 0)]); N.append(A([-t[1], 0, t[0]]))
                else:
                    n_ = A(normal(f, x, z, sd))
                    if f is nose and n_[0] < -.03: n_ = A(normal(half, float(JOINT(max(z, 2.985))) + .06, z, sd)) # the front of the rudder curves into the gap, where no sun gets. The game's shadows are too coarse for that, and it was a bright line on a dark fin: it takes the light like the skin behind it
                    N.append(n_)
            o = part('fin', 40)
            under = lambda k: f is nose and V[k][0] < float(JOINT(max(V[k][1], 2.985))) + .002 # this strip of the rudder lies in the gap
            for t in T:
                if not inside(np.mean([V[i] for i in t], 0), L): continue
                i = list(t)
                if f is nose and V[i[0]][1] > 2.98 and all(under(k) for k in i): o.tri([P[k] for k in i], [N[k] for k in i], 'gap', out=Y * sd)
                else: o.tri([P[k] for k in i], [N[k] for k in i], 'white', nm, [(P[k][0] * sd, P[k][2]) for k in i], Y * sd)
        o = part('fin', 40); s_ = lambda p, h: A([p[0], sd * h, p[1]]); K = [(14.150, 4.413), (14.103, 4.385), *J, (13.42, 3.17), (13.325, 2.985), HEEL]
        for a, b in zip(K, K[1:]): # the hollow behind the skin of the fin. It is dark in every paint: in the colour of the body it was a bright line on a dark blue fin
            q = [s_(p, float(half(*p)) - g) + X * dx for p, g, dx in ((a, 0, 0), (b, 0, 0), (b, .075, -.034), (a, .075, -.034))]; o.quad(q, None, 'gap', out=X + Y * sd * .3)
        if sd > 0: # and a wall across the middle, or the sky shines through between the end of that hollow and the front of the rudder
            for a, b in zip(K, [*K[1:], (13.245, 2.735)]): w = lambda p, k: A([p[0] - .034, k * (max(0, float(half(*p)) - .075) + .001), p[1]]); o.quad([w(a, 1), w(b, 1), w(b, -1), w(a, -1)], None, 'gap', out=X)
        for a, b in zip(SOLE, SOLE[1:]): o.quad([s_(a, float(half(*a))), s_(b, float(half(*b))), s_(b, 0), s_(a, 0)], [unit(Y * sd * .8 + unit(A([a[1] - b[1], 0, b[0] - a[0]])) * .6)] * 4, 'gap') # the top of the foot, in the slit under the rudder. It takes the light nearly like the skin beside it: facing up it mirrored the sky from the side. More than 60 degrees off, and full2.py takes its own direction again
        for L, out_ in (([(float(JOINT(TOPZ)) + .058, TOPZ), back(TOPZ)], Z), (heel, -Z)): # the upper and the lower end of the rudder
            for a, b in zip(L, L[1:]): o.quad([s_(a, float(nose(*a))), s_(b, float(nose(*b))), s_(b, 0), s_(a, 0)], None, 'gap', out=out_)
    o = part('fin', 40) # the blunt rear edge of the rudder, and the walls of the slit above the tab
    for L in ([heel[-1], back(2.98), back(3.4), notch[2]], [notch[0], back(4.05), back(TOPZ)], notch):
        for a, b in zip(L, L[1:]): h, k = float(nose(*a)), float(nose(*b)); o.quad([(a[0], h, a[1]), (b[0], k, b[1]), (b[0], -k, b[1]), (a[0], -h, a[1])], None, 'white', 'finL', [(a[0], a[1]), (b[0], b[1]), (b[0], b[1]), (a[0], a[1])], X)
    return sum(len(p.T) for p in part.values()) - n0
def marks(part): # what lies on it: the notches of the hinges with their small fittings, the fin's skin that reaches over the rudder at the lowest one, the joint of the tab and the cover of its rod
    for sd, nm in ((1, 'finL'), (-1, 'finR')):
        o = part('fin', 40); on = lambda x, z, l, f=nose: A([x, sd * (float(half(x, z)) + l), z]); lay = lambda Q, mat, l: o.quad([on(x, z, l) for x, z in Q], None, mat, out=Y * sd)
        for z in (4.262, 3.905):
            x = float(JOINT(z)); lay([(x + .012, z + .012), (x + .150, z - .030), (x + .142, z - .062), (x + .006, z - .016)], 'gap', .0025); lay([(x + .066, z - .008), (x + .122, z - .026), (x + .114, z - .050), (x + .060, z - .031)], 'probe', .008) # 51704871228: the upper one is grey, the next bronze
        lay([(13.44, 3.18), (13.545, 3.118), (13.572, 3.050), (13.40, 2.950)], 'gap', .0022)
        q = [on(x, z, .0060) for x, z in STEP]; o.poly(q, 'white', Y * sd, nm, lambda p: (p[0] * sd, p[2])); lay([(13.535, 3.098), (13.572, 3.075), (13.566, 3.040), (13.535, 3.030)], 'probe', .0085)
        g = lambda z, d: (float(BACK(z)) - d, z); lay([g(TABTOP + .008, TAB + .008), g(TABTOP + .006, TAB - .001), g(3.17, TAB - .001), g(3.17, TAB + .008)], 'gap', .0020); lay([g(3.17, TAB + .008), g(3.17, TAB - .001), (13.989, 2.587), (13.980, 2.588)], 'gap', .0020)
        if sd < 0: G = [[A([x, -float(half(x, 2.68)) - h * k, 2.68 + v]) for v, k in ((-.024, 0), (-.012, 1), (.012, 1), (.024, 0))] for x, h in ((13.80, .003), (13.835, .017), (13.95, .017), (14.0, .004))]; grid(o, G, [[p[0][0], 0, 2.68] for p in G], 'white', nm, lambda p, d, i, j: (-p[0], p[2]))
