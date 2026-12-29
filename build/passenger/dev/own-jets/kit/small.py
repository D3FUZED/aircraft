# small.py: aerials, probes, lamps, wipers and the other small things that make an aircraft look real from close by, and the stairs.
# p, n: a place on a skin and its direction, from Loft.on(x, z, side) or Surface.on(x, y, top).
import math, numpy as np
from core import *

def _axes(n, flow=X): n = unit(n); f = unit(A(flow) - n * (A(flow) @ n)); return n, f, np.cross(n, f)
def blade(o, p, n, foot, height, tip=.6, sweep=.45, thick=.016, mat='white', sink=.012, flow=X):
    """A blade aerial or a drain mast. foot: its length on the skin, tip: the length of its outer end as a share, sweep: how far that end stands back as a share of the height"""
    n, f, w = _axes(n, flow); p = A(p) - n * sink; h = height + sink; a, b = p - f * foot / 2, p + f * foot / 2; c = a + n * h + f * h * sweep; d = c + f * foot * tip; t = foot * .38
    for s in (1, -1): m0, m1 = a + f * t + w * s * thick / 2, c + f * t * tip + w * s * thick * .32; o.quad([a, m0, m1, c], None, mat, out=w * s - f * .3); o.quad([m0, b, d, m1], None, mat, out=w * s + f * .2); o.tri([c, m1, d], None, mat, out=n)
def pad(o, p, n, length, width, height, mat='white', top=.7, flow=X, turn=0): # a low box with sloping sides: satellite aerials, small covers
    n, f, w = _axes(n, flow); p = A(p) - n * .01; h = height + .01; q = [(-1, -1), (1, -1), (1, 1), (-1, 1)]; b = [p + f * length / 2 * i + w * width / 2 * j for i, j in q]; t = [p + n * h + f * length / 2 * i * top + w * width / 2 * j * top for i, j in q]
    for i in range(4): j = (i + 1) % 4; o.quad([b[i], b[j], t[j], t[i]], None, mat, out=(b[i] + b[j]) / 2 - p + n * .02)
    o.fan(t, mat, n)
def dome(o, p, n, r, height, mat='red', sides=10): # a beacon or a round cover
    lathe(o, [(-.01, r), (height * .35, r * .97), (height * .75, r * .72), (height * .95, r * .3), (height, .003)], p, n, sides, mat, exact=True)
def pitot(o, p, n, out=.09, length=.27, r=.016, mat='probe', flow=X): # a tube on a short foot, pointing forward
    n, f, w = _axes(n, flow); e = A(p) + n * out + f * .03; tube(o, [A(p) - n * .01, e], [r * 1.35, r], mat, 6); tube(o, [e + f * .02, e - f * length * .8, e - f * length], [r, r * .8, r * .45], mat, 6)
def vane(o, p, n, length=.09, r=.026, mat='probe', flow=X): # the small wing that feels the angle of the air
    n, f, w = _axes(n, flow); lathe(o, [(-.005, r), (.006, r * .92), (.0065, .002)], p, n, 10, mat); blade(o, A(p) + f * length * .3, n, length * .55, length, .55, .5, .008, mat, .0)
def wiper(o, path, n, width=.012, arm=None, mat='hose', lift=.014):
    """A wiper: its blade along places on the glass (path), n: the glass's directions there (one or one for each), arm: the places from its axle to the middle of the blade"""
    P = A(path); N = np.broadcast_to(unit(n), P.shape); tube(o, P + N * lift, width / 2, mat, 4)
    if arm is not None: B = A(arm); m = unit(N.mean(0)); tube(o, B + m * lift * 2, width * .75, mat, 5); dome(o, B[0], m, width * 1.6, lift * 2.6, mat, 8)
def lamp(o, p, d, r=.045, glass='lamp', ring='steel', out=.012, sides=12): # a lamp with its metal ring and a glass that bulges a little; d: where it shines
    lathe(o, [(-.02, r * 1.12), (out * .6, r * 1.12), (out, r * .94)], p, d, sides, ring); lathe(o, [(out * .8, r * .95), (out * 1.6, r * .6), (out * 1.9, .002)], p, d, sides, glass, exact=True)
def wick(o, p, back=X, length=.14, r=.004, mat='hose'): p, b = A(p), unit(back); tube(o, [p - b * .02, p + b * .035], r * 1.9, 'pale', 4); tube(o, [p + b * .03, p + b * length], r, mat, 3, caps=False) # a static wick on a rear edge
def wicks(o, S, places, top=1, sd=1, share=1., axis=1, **k): # a row of them along the rear edge of a wing, a tailplane or a fin: places are y (or z with axis=2)
    for a in places: q = S.at(share, a, axis); wick(o, side(S.P(q, share, top), sd), side([1, 0, -.12 if axis == 1 else 0], sd), **k)
def handle(o, p, n, length=.16, mat='handle', along=X, thick=.006): n, f, w = _axes(n, along); pad(o, A(p), n, length, length * .32, .003, 'rim', 1, along); tube(o, [A(p) - f * length * .38 + n * .008, A(p) + f * length * .38 + n * .008], thick, mat, 5) # a door handle in its dish
def step(o, p, n, width=.2, deep=.09, drop=.0, mat='step', along=X): n, f, w = _axes(n, along); c = A(p) + n * deep / 2 - Z * drop; box(o, c, width / 2, deep / 2, .006, mat, [f, unit(n * [1, 1, 0]), Z]) # a foot step beside a door
def glass_cover(o, S, y0, y1, share=.10, sd=1, n=4, lift=.004, mat='lens', top=(1, -1)): # the clear piece in the front edge of a wing with the lamps behind it, a little proud of the skin
    a, b = S.at(0, y0), S.at(0, y1); C = [share, share * .45, share * .12, 0]; g = [[S.P(q, c, t) for t, c in [(1, c) for c in C] + [(-1, c) for c in C[-2::-1]]] for q in np.linspace(a, b, n)]; G = A(g); m = (G[:, 0] + G[:, -1]) / 2; N = directions(G, m)[0][2]; grid(o, side(G + N * lift, sd), side(m, sd), mat, exact=True)

def stairs(M, door, x0, x1, head, foot, n=5, tread=.24, mat='step', cheek='pale', width=.022, high=.20, rails=(), under=True):
    """Steps that fold with a door: drawn as they stand when the door `door` (the key of its movement, such as 'L1') is open, and turned back into the closed door. head, foot: (y, z) of the front edge of the highest and the lowest step, y to the left; n: how many; tread: how deep; high: height of the side plates. rails: lists of (x, y, z) for ropes or bars. Makes door<door>steps and door<door>rail. The door's own movement must be there first"""
    p = 'door' + door; key = {'door/' + door: 1}; b = lambda P: M.back(p, P, **key); o = M.part(p + 'steps', 30); H, F = A(head), A(foot); d = unit(F - H); q = lambda x, y, z: b((x, y, z)); inn = A([-1, 0]) if F[0] > H[0] else A([1, 0])
    def slab_(P4, th, dn, m): # a plate through four places of the open stairs
        P = A(P4); D = A(dn) * th; c = P.mean(0) + D / 2; f = [P, P + D] + [[P[i], P[(i + 1) % 4], P[(i + 1) % 4] + D, P[i] + D] for i in range(4)]
        for g in f: w = A(g).mean(0); o.quad([b(v) for v in g], None, m, out=b(w) - b(c))
    for k in range(n):
        y, z = H + (F - H) * (k / max(1, n - 1)); slab_([(x0 + width, y, z), (x1 - width, y, z), (x1 - width, y + inn[0] * tread, z), (x0 + width, y + inn[0] * tread, z)], .028, (0, 0, -1), mat)
        if under and k < n - 1: y2, z2 = H + (F - H) * ((k + 1) / (n - 1)); slab_([(x0 + width, y + inn[0] * tread * .98, z - .028), (x1 - width, y + inn[0] * tread * .98, z - .028), (x1 - width, y2 + inn[0] * tread * .98, z2), (x0 + width, y2 + inn[0] * tread * .98, z2)], .008, (0, inn[0], 0), cheek)
    a, e = H - d * .10, F + d * .06; u = A([-d[1], d[0]]); u = u if u[1] > 0 else -u; L = [a + u * high * .3, e + u * high * .3, e - u * high * .7, a - u * high * .7]
    for x in (x0, x1 - width): slab_([(x, *v) for v in L], width, (1, 0, 0), cheek)
    for r in rails: tube(M.part(p + 'rail', 30), [b(v) for v in r], .011, 'steel', 6)
