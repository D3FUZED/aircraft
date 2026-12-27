# The fuselage: skin torn into petals, frames, stringers, quilts, lining, bins, floor, hold, doors, cockpit.
# Everything is built in hull space (z, angle, depth) on the intact shape, then bent, dented and pressed onto the ground.
import json
from wreck_lib import *
from PIL import Image
PITCH = .507; SG = .24                  # frame and stringer spacing in metres
FL = 2.65                               # cabin floor height (aircraft on its wheels)
PRIMER = (.565, .585, .43); CREAM = (.86, .85, .80); CARPET = (.13, .15, .20)

class Tear: # one ragged end. u runs along the piece (sgn = the open side), v across it. Petals between slits, each bent its own way
    def __init__(s, uc, sgn, v0, v1, k, rng, n=14, bias=lambda v: 0, curl=lambda v: 1, loop=True):
        s.uc, s.sgn, s.v0, s.v1, s.k, s.loop = uc, sgn, v0, v1, k, loop
        w = rng.gamma(2.2, 1, n) + .35; s.e = v0 + (v1 - v0) * np.r_[0, np.cumsum(w)] / w.sum(); s.n = n
        g = SG / k; s.e[1:-1] = np.round(s.e[1:-1] / g) * g + rng.normal(0, .06, n - 1) * g; s.e = np.unique(s.e); s.n = n = len(s.e) - 1 # slits follow the stringer rivets
        vc = (s.e[1:] + s.e[:-1]) / 2; s.vc = vc; b = np.array([bias(v) for v in vc]); s.len = b + rng.choice([-.55, -.25, 0, .2, .45, .8], n, p=[.12, .2, .26, .2, .14, .08]) + rng.normal(0, .07, n)
        end = np.r_[s.len[-1] if loop else s.len[0], s.len, s.len[0] if loop else s.len[-1]]; s.slit = np.minimum(end[:-1], end[1:]) - rng.gamma(1.6, .16, n + 1) - .05
        if loop: s.slit[-1] = s.slit[0]
        s.base = np.maximum(s.slit[:-1], s.slit[1:]) + .03; c = np.array([curl(v) for v in vc]); big = rng.random(n) < .42
        s.phi = np.where(big, rng.uniform(.5, 2.1, n), rng.uniform(.03, .4, n)) * np.where(rng.random(n) < .66, 1, -1) * c; s.r = np.where(big, rng.uniform(.10, .34, n), rng.uniform(.5, 1.4, n)); s.tw = rng.uniform(-.5, .5, n)
        s.prof = []
        for i in range(n):
            a, b = s.e[i], s.e[i + 1]; w = (b - a) * k; gap = min(.03 + rng.random() * .03, w * .2) / k; m = max(2, int(w / .055)); v = np.linspace(a + gap, b - gap, m); q = np.zeros(m); lev = rng.normal(0, .05)
            for j in range(m): # long straight runs along rivet lines, short diagonal jumps
                if rng.random() < .16: lev = rng.normal(0, .11)
                q[j] = lev + rng.normal(0, .010)
            q += np.linspace(-1, 1, m) * rng.normal(0, .07); s.prof.append((v, np.maximum(s.len[i] + q, s.slit[i:i + 2].max() + .06)))
    def outline(s): # along v from v0 to v1, as (u, v)
        o = []
        for i in range(s.n): o.append((s.slit[i], s.e[i])); o += list(zip(s.prof[i][1], s.prof[i][0]))
        o.append((s.slit[-1], s.e[-1])); o = np.array(o); return np.c_[s.uc + s.sgn * o[:, 0], o[:, 1]]
    def end(s, v): i = np.clip(np.searchsorted(s.e, v) - 1, 0, s.n - 1); return np.array([np.interp(x, *s.prof[j]) for x, j in zip(np.atleast_1d(v), np.atleast_1d(i))])
    def bend(s, u, v): # -> base u, shift along u, shift out, tilt
        u, v = np.asarray(u, float), np.asarray(v, float); i = np.clip(np.searchsorted(s.e, v) - 1, 0, s.n - 1); d = s.sgn * (u - s.uc) - s.base[i]; on = d > 0; d = np.maximum(d, 0); w = (v - s.vc[i]) / np.maximum(s.e[i + 1] - s.e[i], 1e-6)
        fm = np.abs(s.phi[i]) * (1 + s.tw[i] * w); r = s.r[i]; f = np.minimum(d / r, fm); rest = np.maximum(d - r * fm, 0); sg = np.sign(s.phi[i])
        ax = r * np.sin(f) + rest * np.cos(f); dn = (r * (1 - np.cos(f)) + rest * np.sin(f)) * sg; return np.where(on, s.uc + s.sgn * s.base[i], u), s.sgn * ax * on, dn * on, f * sg * on

class Fuse:
    def __init__(s, work):
        s.h = Hull(work + '/hull.npz'); im = np.asarray(Image.open(work + '/hulltex.png').convert('L')).astype(float); s.win = {}
        for side, row in ((-1, 176), (1, 430)): # find the painted windows
            band = im[row - 14:row + 15].min(0) < 60; r = []; x = 330
            while x < 1530:
                if band[x]:
                    y = x
                    while band[y]: y += 1
                    if 6 < y - x < 20: c = (x + y) / 2; col = im[row - 30:row + 30, int(c)] < 90; r.append((-19.71 + c / 2048 * 39.42, -PI + (row - 30 + np.nonzero(col)[0].mean() + .5) / 608 * 2 * PI))
                    x = y
                x += 1
            s.win[side] = r
        s.f0 = s.win[1][0][0] + PITCH / 2; print('windows', len(s.win[-1]), len(s.win[1]), 'first', s.win[1][0], 'y', s.h(*s.win[1][0])[1])
        h = s.h; D = lambda z0, z1, y0, y1, side, r: rrect((z0 + z1) / 2, RA * (h.at_y(y0, (z0 + z1) / 2, side) + h.at_y(y1, (z0 + z1) / 2, side)) / 2, z1 - z0, RA * abs(h.at_y(y0, (z0 + z1) / 2, side) - h.at_y(y1, (z0 + z1) / 2, side)), r, 4)
        s.door = {'L1': D(-14.97, -13.97, 2.70, 4.32, -1, .13), 'R1': D(-14.97, -13.97, 2.70, 4.32, 1, .13), 'L2': D(11.69, 12.69, 2.61, 4.23, -1, .13), 'R2': D(11.69, 12.69, 2.61, 4.23, 1, .13),
                  'OL1': D(-3.09, -2.64, 3.08, 3.92, -1, .08), 'OL2': D(-2.35, -1.90, 3.08, 3.92, -1, .08), 'OR1': D(-3.09, -2.64, 3.08, 3.92, 1, .08), 'OR2': D(-2.35, -1.90, 3.08, 3.92, 1, .08), 'C2': D(6.43, 7.43, 1.42, 2.50, 1, .1), 'C1': D(-10.06, -9.06, 1.37, 2.47, 1, .1)}
    def uv(s, z, t): return np.c_[(np.asarray(z) + 19.71) / 39.42, (np.asarray(t) + PI) / (2 * PI) * 608 / 1024]
    def met(s, z, a): return np.c_[np.asarray(z) - s.f0, a]
    def kx(s, z): return s.h.rad(np.asarray(z, float), np.full(np.shape(z), PI / 2)) / 1.84
    def top(s, z): return (np.interp(z, s.h.Z, s.h.cy) + s.h.rad(np.asarray(z, float), np.zeros(np.shape(z))) - FL) / (5.138 - FL)

class Section: # part of the fuselage between two ends
    def __init__(s, fu, z0, z1, seed, t0=None, t1=None, gone=(), dent=.02):
        s.fu, s.z0, s.z1, s.t0, s.t1, s.rng, s.seed, s.gone, s.dent, s.p, s.panes = fu, z0, z1, t0, t1, np.random.default_rng(seed), seed, list(gone), dent, Part(), []
        s.ends = [t for t in (t0, t1) if t]
    def H(s, z, t, n=0): # hull point after bending of the petals and denting
        z, t = np.broadcast_arrays(np.asarray(z, float), np.asarray(t, float)); n = np.broadcast_to(np.asarray(n, float), z.shape); zb, ax, dn, f = z.copy(), 0 * z, 0 * z, 0 * z; sg = 1
        for T in s.ends:
            tt = np.clip(t, -PI, PI); b = T.bend(z, tt); m = np.abs(z - T.uc) < 2.5; zb = np.where(m, b[0], zb); ax = np.where(m, b[1], ax); dn = np.where(m, b[2], dn); f = np.where(m, b[3] * T.sgn, f)
            tc = T.vc[np.clip(np.searchsorted(T.e, tt) - 1, 0, T.n - 1)]
        P = s.fu.h(zb, t, 0); N = s.fu.h.normal(zb, t)
        near = sum(np.exp(-((z - T.uc) / 1.3) ** 2) for T in s.ends) if s.ends else 0 * z
        d = s.dent * (.35 + 2.6 * near) * noise(np.stack([z, t * RA], -1), (1.1, .8, 1), s.seed) + .10 * near * noise(np.stack([z, t * RA], -1), (2.2, 1.9, 1), s.seed + 1) + .05 * near * np.cos(2 * t + s.seed)
        P = P + N * (dn + d)[..., None] - n[..., None] * np.cos(f)[..., None] * N; P[..., 2] += ax + n * np.sin(f); return P
    def endz(s, T, t): return T.uc + T.sgn * T.end(t)
    def skin(s, far=False):
        fu, rng = s.fu, s.rng; A = PI * RA; a0, a1 = [np.c_[T.outline()[:, 0], T.outline()[:, 1] * RA] if T else None for T in (s.t0, s.t1)]
        if a0 is None: a0 = np.array([[s.z0, -A], [s.z0, A]])
        if a1 is None: a1 = np.array([[s.z1, -A], [s.z1, A]])
        d = .5 if far else .125; outer = np.r_[a0, a1[::-1]]
        za = np.arange(np.floor((s.z0 - 1 - fu.f0) / PITCH), (s.z1 + 1 - fu.f0) / PITCH) * PITCH + fu.f0; G = []
        if far: G = [(z, a) for z in np.r_[za[::2], [-19.5, -19.2, -18.9]] for a in np.linspace(-A, A, 23)]
        else:
            for z in np.r_[za, za + PITCH / 2, np.arange(-19.62, -15, .16)]:
                for j in range(-24, 25): G.append((z, j * SG))
            for T in s.ends: G += [(z, a) for z in np.arange(T.uc - 1.3, T.uc + 1.3, .125) for a in np.arange(-A, A, .12)]
        G = np.array(G, float); G = G + (rng.normal(0, .004, G.shape) if not far else 0); holes = []
        if not far:
            for side in (-1, 1):
                for z, t in fu.win[side]:
                    if s.z0 + .2 < z < s.z1 - .2 and all(T.sgn * (z - T.uc) < T.end([t])[0] - .42 for T in s.ends) and not any(inside(g, np.array([[z, t * RA]]))[0] for g in s.gone) and not (-3.2 < z < -1.8): holes.append(('w', rrect(z, t * RA, .235, .34, .095, 5), z, t))
            for k, o in fu.door.items():
                if o[:, 0].min() > s.z0 and o[:, 0].max() < s.z1 and k != 'C1' and all(np.abs(o[:, 0] - T.uc).min() > 1 for T in s.ends): holes.append((k, o))
            for g in s.gone: holes.append(('g', g))
            for k, o in s.panes: holes.append(('p', o, k))
        if not far:
            for side in (-1, 1):
                for z, t in fu.win[side]:
                    if not s.z0 + (.1 if s.t0 is None else -1.4) < z < s.z1 - (.1 if s.t1 is None else -1.4) or any(h[0] == 'w' and h[2] == z and h[3] == t for h in holes) or any(T.sgn * (z - T.uc) > min(T.end([t - .1])[0], T.end([t])[0], T.end([t + .1])[0]) - .14 for T in s.ends) or -3.2 < z < -1.8 or any(inside(g, np.array([[z, t * RA]]))[0] for g in s.gone): continue
                    o = rrect(z, t * RA, .245, .35, .095, 5); c = o.mean(0); q = c + (o - c) * [.84, .86]; n = len(o); i = np.arange(n); j = (i + 1) % n; r = np.r_[o, q]; s.p.add(s.H(r[:, 0], r[:, 1] / RA, -.004), np.r_[np.c_[i, j, j + n], np.c_[i, j + n, i + n]], 'alu', (.55, .55, .55), lod=1, hole=True); s.p.add(s.H(q[:, 0], q[:, 1] / RA, -.003), [[0, k, k + 1] for k in range(1, n - 1)], 'glass', (.035, .045, .055), lod=1, m=q, hole=True)
        s.holes = holes; v, f = cut(outer, [h[1] for h in holes], G, d); z, t = v[:, 0], v[:, 1] / RA
        s.p.add(s.H(z, t), f, 'paint', uv=fu.uv(z, t), m=fu.met(z, v[:, 1]), hole=True, lod=1 if not far else 3, smooth=50)
        if far: return s
        for h in holes:
            if h[0] == 'p' and h[2] not in (-3, 2): o = h[1]; c = o.mean(0); q = c + (o - c) * 1.01; s.p.add(s.H(q[:, 0], q[:, 1] / RA, .018), [[0, k, k + 1] for k in range(1, len(o) - 1)], 'glass', (.05, .06, .07) if h[2] != -1 else (.22, .24, .25), lod=1, m=q, smooth=60)
            if h[0] == 'p': o = h[1]; n = len(o); c = o.mean(0); q = c + (o - c) * .93; r = np.r_[o, q]; i = np.arange(n); j = (i + 1) % n; s.p.add(s.H(r[:, 0], r[:, 1] / RA, np.r_[np.zeros(n), np.full(n, .03)]), np.r_[np.c_[i, j, j + n], np.c_[i, j + n, i + n]], 'comp', (.30, .31, .32), lod=1)
            if h[0] != 'w': continue
            o = h[1]; c = o.mean(0); n = len(o); q = c + (o - c) * [.84, .86]; r = np.r_[o, q, q]; dep = np.r_[np.zeros(n), np.full(n, .012), np.full(n, .05)]; i = np.arange(n); j = (i + 1) % n
            s.p.add(s.H(r[:, 0], r[:, 1] / RA, dep), np.r_[np.c_[i, j, j + n], np.c_[i, j + n, i + n], np.c_[i + n, j + n, j + 2 * n], np.c_[i + n, j + 2 * n, i + 2 * n]], 'alu', (.62, .62, .62), lod=1)
            if rng.random() < .93: s.p.add(s.H(q[:, 0], q[:, 1] / RA, .02), [[0, k, k + 1] for k in range(1, n - 1)], 'glass', (.035, .045, .055), lod=2, m=q, hole=True)
        return s
    def bare(s, z, t): # is the structure visible here? near an end or in a hole
        r = np.zeros(np.shape(z), bool)
        for T in s.ends: r |= np.abs(z - T.uc) < 2.1
        q = np.c_[np.ravel(z), np.ravel(t) * RA]
        for g in s.gone: c = g.mean(0); r |= inside(c + (g - c) * 1.25, q).reshape(np.shape(z))
        return r
    def past(s, z, t): # metres of skin left beyond this point (negative: in the open)
        d = np.full(np.shape(z), 9.)
        for T in s.ends: d = np.minimum(d, T.end(np.clip(np.ravel(t), -PI, PI)).reshape(np.shape(t)) - T.sgn * (z - T.uc))
        return d
    def bones(s, crown=None): # frames, stringers and quilts where they can be seen; crown = (z0, z1, t0, t1) burnt open
        fu, rng, p = s.fu, s.rng, s.p; ks = np.arange(int((s.z0 - fu.f0) / PITCH) - 2, int((s.z1 - fu.f0) / PITCH) + 3); ang = np.linspace(-PI, PI, 97)
        for k in ks:
            z = fu.f0 + k * PITCH; zz = np.full(97, z); vis = s.bare(zz, ang); sag = 0 * ang
            if crown: c = (z > crown[0]) & (z < crown[1]) & (ang > crown[2] - .5) & (ang < crown[3] + .5); vis |= c; mid = (crown[2] + crown[3]) / 2; sag = np.where(c, np.maximum(0, np.cos((ang - mid) / (crown[3] - crown[2] + 1) * PI)) ** 2 * rng.uniform(.12, .55), 0)
            pa = s.past(zz, ang); on = vis & (pa > rng.uniform(-.3, .02)) if s.ends else vis; brk = rng.random(97) < (.05 if np.abs(pa).min() < .6 else .006); on &= ~brk; cov = pa > .06
            for g in s.gone: cov &= ~inside(g, np.c_[zz, ang * RA])
            if crown: cov &= ~c; sag = sag + .03 * c
            on &= ~(cov & (pa > .55)) # deeper in, quilts and lining hide them
            i = 0
            while i < 97:
                if not on[i]: i += 1; continue
                j = i
                while j < 96 and on[j + 1] and cov[j + 1] == cov[i + (i < 96)]: j += 1
                if j - i >= 2:
                    a = ang[i:j + 1]; q = zz[i:j + 1]; free = np.clip(-pa[i:j + 1], 0, .4); w = noise(np.c_[a * 3, a * 0 + k], 1, 7) * free * .8; m = len(a); sg_ = sag[i:j + 1]
                    sg_ = sg_ + .024 * np.clip(pa[i:j + 1] / .3, 0, 1) * (sg_ < .02); ring = [s.H(q + w + dz, a, dn + sg_ * (1 + .2 * noise(np.c_[a * 5, a * 0 + k], 1, 9))) for dz, dn in ((.028, .016), (0, .016), (0, .10), (.030, .10))]; P = np.stack(ring, 1).reshape(-1, 3)
                    p.add(P, grid(m, 4), 'primer', np.array(PRIMER) * rng.uniform(.88, 1.08) if rng.random() < .75 else (.62, .62, .59), lod=0 if cov[(i + j) // 2] else 1, smooth=25, m=np.c_[np.repeat(a * RA, 4), np.tile([0, .03, .12, .15], m)])
                i = j if j < 96 and j > i and on[j + 1] else j + 1 # the far version drops what the skin still covers
        for j in range(-24, 25): # stringers
            t = j * SG / RA
            if any(abs(t - w) * RA < .19 for _, w in fu.win[1 if t > 0 else -1][::9]): continue # none runs across the windows
            for T in s.ends:
                e = T.end([t])[0]; over = max(0, rng.normal(.12, .22)); u = np.arange(e - .75, e + over, .11); z = T.uc + T.sgn * u; i = np.clip(np.searchsorted(T.e, t) - 1, 0, T.n - 1); free = np.maximum(u - e, 0); kick = rng.normal(0, .9)
                P = np.stack([s.H(z, t + dx / RA + free * 0, dn - free ** 1.5 * kick + .020 * np.clip((e - u) / .3, 0, 1)) for dx, dn in ((-.022, .010), (-.012, .036), (.012, .036), (.022, .010))], 1); col = np.array(PRIMER) * rng.uniform(.85, 1.1) if rng.random() < .65 else (.60, .60, .575); m = min(int(np.searchsorted(u, e - .06)), len(u) - 1)
                for a, b, l in ((0, m + 1, 0), (m, len(u), 0 if over < .1 else 1)): # what lies under the skin is for the near version only, else it shows through
                    if b - a > 1: p.add(P[a:b].reshape(-1, 3), grid(b - a, 4), 'primer', col, lod=l, smooth=25)
            for g in s.gone + ([np.array([[crown[0], crown[2] * RA], [crown[1], crown[2] * RA], [crown[1], crown[3] * RA], [crown[0], crown[3] * RA]])] if crown else []):
                if g[:, 1].min() - .1 < t * RA < g[:, 1].max() + .1:
                    if g is not s.gone and rng.random() < .12: continue
                    z = np.arange(g[:, 0].min() - .2, g[:, 0].max() + .2, .17); hot = crown and not any(g is q for q in s.gone); sg_ = .10 * np.abs(np.sin((z - fu.f0) / PITCH * PI)) * rng.uniform(0, 1.6) + .12 * np.sin((z - z[0]) / np.ptp(z) * PI) + .03 if hot else 0 * z + .015
                    P = [s.H(z, t + dx / RA, dn + sg_) for dx, dn in ((-.02, .010), (-.012, .036), (.012, .036), (.02, .010))]; p.add(np.stack(P, 1).reshape(-1, 3), grid(len(z), 4), 'primer', PRIMER, lod=1, smooth=25)
        for k in ks: # quilts between the frames
            z = fu.f0 + k * PITCH; 
            for b in range(12):
                t0 = -PI + b * PI / 6; tm = t0 + PI / 12; zm = z + PITCH / 2
                if not s.bare(np.array([zm]), np.array([tm]))[0]: continue
                pa = s.past(np.array([zm]), np.array([tm]))[0]; ing = any(inside(g, np.array([[zm, tm * RA]]))[0] for g in s.gone)
                if pa < .25 or rng.random() < (.32 if pa < 1.2 or ing else .1): continue
                U, V = np.meshgrid(np.linspace(.02, .98, 6), np.linspace(0, 1, 9), indexing='ij'); zz = z + U.ravel() * PITCH; tt = t0 + V.ravel() * PI / 6; puff = np.sin(U.ravel() * PI) ** .5 * np.sin(V.ravel() * PI) ** .3; dn = .055 + .05 * puff + .018 * noise(np.c_[zz, tt * RA], .11, k + b * 31)
                p.add(s.H(zz, tt, dn), grid(6, 9), 'foil', (.74, .74, .70) if rng.random() < .6 else (.80, .76, .62), lod=0 if pa > 1 and not ing else 1, smooth=70, hole=True, m=np.c_[zz, tt * RA])
        return s
