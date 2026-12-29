# gear.py: wheels, legs, stays, doors and the dark hollows of the landing gear. Everything is made with the gear down.
import math, numpy as np
from core import *

def wheel(parts, name, at, r, w, rim, n=28, out=1, hub='hub', holes=0, deep=.35, cap=.28, nose=False, light=False):
    """A wheel whose axle lies across the aircraft. at: the middle of the axle (its height is r, a little less if the tyre sits flat); r, w: tyre; rim: radius of the metal; n: corners, which stay with ROUND=whole; out: the side (1 left, -1 right) with the deep dish and the cap; holes: how many dark holes in the dish"""
    o = parts(name, 40); at = A(at); k, h = r - rim, w / 2; prof = [(-h * .70, rim), (-h * .97, rim + k * .22), (-h, rim + k * .50), (-h * .88, rim + k * .80), (-h * .56, r - .02 * k), (0, r), (h * .56, r - .02 * k), (h * .88, rim + k * .80), (h, rim + k * .50), (h * .97, rim + k * .22), (h * .70, rim)]
    if light: prof = [(-h * .68, rim), (-h * .99, rim + k * .36), (-h * .90, rim + k * .77), (-h * .54, r - .02 * k), (0, r), (h * .54, r - .02 * k), (h * .90, rim + k * .77), (h * .99, rim + k * .36), (h * .68, rim)] # light: fewer rows, and nothing but a plain disc on the inner side, where the brake sits
    T = np.linspace(0, 2 * math.pi, n + 1); ring = lambda y, q: [at + [q * math.cos(a), y, q * math.sin(a)] for a in T]; grid(o, [ring(y, q) for y, q in prof], np.array([at + [0, y * .5, 0] for y, q in prof])[:, None] + np.array([[rim * .9 * math.cos(a), 0, rim * .9 * math.sin(a)] for a in T])[None], 'tyre', close=True)
    u = parts(name + 'hub', 32); d = h * .70; T = T[::2] if n >= 20 else T; ring = lambda y, q: [at + [q * math.cos(a), y, q * math.sin(a)] for a in T]
    for sd in (1, -1):
        f = 1 if (nose or sd == out) else .55; c = d * (1.02 if nose or sd == out else .75); p = [(d * .985, rim * 1.027), (d * (1 - deep * f), rim * .93), (d * (1 - deep * f), rim * cap * 1.5), (c, rim * cap), (c, 0 if light else .004)]
        if light and not nose and sd != out: p = [(d * .985, rim * 1.027), (d * .6, rim * .8), (d * .6, 0)]
        G = np.array([ring(sd * y, q) for y, q in p]); grid(u, G, at - [0, sd * h, 0], hub, close=True, exact=False)
        for i in range(0 if light and sd != out else holes): a = 2 * math.pi * (i + .5) / holes; q = rim * (.93 + cap * 1.5) / 2; disc(u, at + [q * math.cos(a), sd * (d * (1 - deep * f) + .002), q * math.sin(a)], rim * (.165 if light else .105), [0, sd, 0], 'dark', 8 if light else 6)
def oleo(o, top, low, r, piston, share=.55, collar=1.18, n=12, mat='leg'): # a leg: the cylinder from the top over `share` of its length, a collar, the bright piston below
    top, low = A(top), A(low); m = top + (low - top) * share; d = unit(low - top); tube(o, [top, m], r, mat, n); tube(o, [m - d * r * .9, m + d * r * .25], r * collar, mat, n); tube(o, [m, low], piston, 'oleo', max(8, n - 2))
def links(o, top, low, reach, half=.045, r=.014, mat='leg'): # torque links: two arms that meet `reach` (a vector) off the line between their ends
    top, low = A(top), A(low); m = (top + low) / 2 + A(reach); a = np.cross(unit(low - top), unit(A(reach)))
    for s in (1, -1): tube(o, [top + a * half * s, m + a * half * .45 * s], [r * 1.15, r], mat, 6); tube(o, [m + a * half * .45 * s, low + a * half * s], [r, r * 1.15], mat, 6)
    tube(o, [m - a * half * .6, m + a * half * .6], r * 1.1, 'steel', 6)
def fork(o, axle, top, half, r=.03, mat='leg', twin=False): # what holds a nose wheel: two arms beside a single wheel (half: distance from the middle), or one post between two
    axle, top = A(axle), A(top)
    if twin: tube(o, [top, axle], r * 1.2, mat, 10); tube(o, [axle - Y * half, axle + Y * half], r * .8, mat, 8); return
    c = top; tube(o, [c - Y * half, c + Y * half], r * 1.25, mat, 8)
    for s in (1, -1): tube(o, [c + Y * half * s, axle + Y * half * s + (c - axle) * .22, axle + Y * half * s], [r * 1.2, r, r * .95], mat, 8); disc(o, axle + Y * (half + r * .4) * s, r * 1.3, Y * s, mat, 10)
    tube(o, [axle - Y * half, axle + Y * half], r * .6, 'steel', 8)
def trailing(parts, name, top, pivot, axle, r=.06, arm=.045, half=.0, shock=(.55, .62), sd=1, mat='leg'):
    """The leg of a Citation or Falcon with a trailing link: a post from `top` to `pivot`, an arm that swings from the pivot back to the `axle`, and a shock absorber between them. shock: where it holds the post and the arm (shares). half: the arm is a pair so far apart round the wheel. Makes name and name+'arm'"""
    q = lambda p: side(p, sd); top, pivot, axle = A(top), A(pivot), A(axle); o = parts(name, 35); a = parts(name + 'arm', 35); tube(o, [q(top), q(pivot + (top - pivot) * .06)], [r * 1.1, r], mat, 12); tube(o, [q(pivot - Y * (half + r * 1.2)), q(pivot + Y * (half + r * 1.2))], r * .8, mat, 10)
    tube(o, [q(pivot + (top - pivot) * .30), q(pivot + (top - pivot) * .42)], r * 1.22, mat, 12); s0 = pivot + (top - pivot) * shock[0]; s1 = pivot + (axle - pivot) * shock[1]; b = unit(X - unit(top - pivot) * (X @ unit(top - pivot))); s0 = s0 + b * r * 1.1; k = s0 + (s1 - s0) * .52
    for y in ((half, -half) if half else (0,)): tube(a, [q(pivot + Y * y), q((pivot + axle) / 2 + Y * y + Z * .012), q(axle + Y * y)], [arm * 1.15, arm, arm * .95], mat, 10)
    tube(a, [q(axle - Y * (half + arm)), q(axle + Y * (half + arm))], arm * 1.05, mat, 10)
    if half: tube(a, [q(s1 - Y * half), q(s1 + Y * half)], arm * .7, mat, 8)
    tube(o, [q(s0), q(k)], r * .72, mat, 10); tube(o, [q(k - (s1 - s0) * .02), q(k + (s1 - s0) * .03)], r * .84, mat, 10); tube(o, [q(k), q(s1)], r * .42, 'oleo', 8); disc(o, q(s0), r * .5, q(b), 'steel', 8); return o, a
def hose(o, path, r=.008, n=None): tube(o, path, r, 'hose', n or (5 if r > .009 else 3), caps=False) # a thin one is only a line, three sides are enough
def bothsides(L, R): return [*A(L), *A(R)[::-1]] # one outline round the middle from its left and right half
def well(parts, L, ceiling, name='bay', lean=.94, mat='bay', drop=0.):
    """The hollow above an opening. L: the opening's outline on the skin (Skin.outlines, bothsides(...) for one across the middle). ceiling: a height, or a function of (x, y) such as lambda x, y: wing.z(x, y, 1) - .07: keep it 6 cm or more under the upper skin. The walls lean inwards, so that they stay under a round skin"""
    o = parts(name, 30); L = A(L); L = L[np.linalg.norm(L - np.roll(L, 1, 0), axis=1) > 1e-4]; c = L.mean(0); f = ceiling if callable(ceiling) else lambda x, y: ceiling; U = np.array([(q := c + (p - c) * [lean, lean, 1]) * [1, 1, 0] + [0, 0, f(q[0], q[1])] for p in L]); m = A([c[0], c[1], f(c[0], c[1])])
    turn_ = 1 if sum(p[0] * q[1] - q[0] * p[1] for p, q in zip(L, np.roll(L, -1, 0))) > 0 else -1 # which way round the outline runs: so also a wall in an angle looks into the hollow
    for a, b, u, v in zip(L, np.roll(L, -1, 0), U, np.roll(U, -1, 0)): d = A([a[1] - b[1], b[0] - a[0], 0]) * turn_ + 1e-9; o.quad([a, b, v, u], [unit(unit(d) - Z * 2)] * 4, mat, out=d) # its walls take their light as if they looked down out of the opening, or they mirror the sky from the side
    l = [(float(p[0]), float(p[1])) for p in U]; V, T, _ = cdt([], [l + l[:1]]) # the ceiling
    for t in T:
        if inside(np.mean([V[i] for i in t], 0), l): o.tri([(*V[i], f(*V[i])) for i in t], None, mat, out=-Z)
def telescope(M, name, top, low, leg, r=.022, piston=None, n=8, mat='leg', rod='oleo'):
    """A side stay that keeps between a fixed place `top` and a place `low` on the leg while the leg turns (leg: what M.turn gave back): its outer tube turns round the top, its inner tube round the place on the leg, one slides in the other. Makes name and name+'rod'"""
    top, low = A(top), A(low); F = A([1, -1, 1]); d = unit(low - top); m = top + (low - top) * .62; tube(M.part(name, 35), [top, m], r, mat, n); tube(M.part(name + 'rod', 35), [top + (low - top) * .5, low], piston or r * .62, rod, n); ax = leg.axis; k = ax * F; pr = lambda v: (lambda w: w - k * (w @ k))(v * F); U = np.linspace(0, 1, 11); T = []
    for u in U: B = leg.matrix(u); p = B[:3, :3] @ low + B[:3, 3]; a, b = pr(low - top), pr(p - top); T.append(math.degrees(math.atan2(np.cross(a, b) @ k, a @ b)))
    T = np.degrees(np.unwrap(np.radians(T))); T -= T[-1]; L = [float(np.interp(u, *zip(*leg.table))) for u in U]; from model import Move; M.moves.append(Move('rotate', name + '$', leg.prop, list(zip(U, T)), top, ax)); M.moves.append(leg.__class__('rotate', name + 'rod$', leg.prop, leg.table, leg.at, ax)); M.moves.append(Move('rotate', name + 'rod$', leg.prop, [(u, t - l) for u, t, l in zip(U, T, L)], low, ax))
