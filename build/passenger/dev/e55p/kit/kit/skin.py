# skin.py: the skin of the body as one clean net with real edges: doors, windows, wells, joints and changes of colour are lines in it, and what they enclose becomes a part of its own, glass, rubber or a hole.
import math, os, numpy as np
from core import *
HP = math.pi / 2

class Cut:
    """Something in the skin. L: its outline as (x, direction) from Loft.zy, yu or yo. part: the object that gets the piece (None: a hole; 'skin': it stays skin and only has the edge). look: 'white' (painted), 'glass', 'metal', 'rubber' or a plain colour. Outlines at the crown or the keel that reach over the middle are given as their left half, open at the middle"""
    def __init__(s, name, L, part='skin', look='white', sides=(1, -1), place=None): s.name, s.L, s.part, s.look, s.sides, s.place = name, [(float(x), float(t)) for x, t in L], part, look, sides, place # place: its own place in the picture (+ L or R), for a piece that needs more pixels than the body
class Flat: # the skin of one half laid flat, so that distances in it are nearly those on the aircraft: u along the body, v round it, 0 half way between keel and crown
    NT, NX = 181, 600
    def __init__(s, B):
        s.NT, s.NX = getattr(B, 'fine', (s.NT, s.NX)); s.B = B; x = s.x = np.linspace(B.x0, B.x1, s.NX); s.u = np.r_[0, np.cumsum(np.hypot(np.diff(x), np.hypot(np.diff(B.half(x)), np.diff((B.top(x) - B.bottom(x)) / 2))))]; g = s.g = np.linspace(-HP, HP, s.NT); P = B.P(np.clip(x, B.x0 + 1e-4, B.x1 - 1e-4)[:, None], g[None]); d = np.linalg.norm(np.diff(P, axis=1), axis=2) + 1e-9
        s.w = np.maximum(.03, d.sum(1) / math.pi); a = np.concatenate([np.zeros((s.NX, 1)), np.cumsum(d, 1)], 1); s.f = a / a[:, -1:]; q = np.linspace(0, 1, s.NT); s.t = np.array([np.interp(q, r, g) for r in s.f]) # w: metres round it for one radian on average; f: the share of the way from keel to crown; t: the other way round
    def _at(s, T, x, k): # between the rows and columns of a table; k: 0 to 1 over its columns
        i = np.clip((A(x) - s.x[0]) / (s.x[1] - s.x[0]), 0, s.NX - 1.0001); j = np.clip(A(k) * (s.NT - 1), 0, s.NT - 1.0001); a, b = i.astype(int), j.astype(int); u, v = i - a, j - b; return (T[a, b] * (1 - v) + T[a, b + 1] * v) * (1 - u) + (T[a + 1, b] * (1 - v) + T[a + 1, b + 1] * v) * u
    def share(s, x, t): return s._at(s.f, x, (A(t) + HP) / math.pi)
    def turn(s, x, f): return s._at(s.t, x, f) # the direction at the share f of the way
    def to(s, L): L = A(L); x, t = L[..., 0], L[..., 1]; return np.stack([np.interp(x, s.x, s.u), (s.share(x, t) - .5) * math.pi * np.interp(x, s.x, s.w)], -1)
    def back(s, Q): Q = A(Q); x = np.interp(Q[..., 0], s.u, s.x); f = Q[..., 1] / np.interp(x, s.x, s.w) / math.pi + .5; return np.stack([x, np.where(f > 1 - 8e-4, HP, np.where(f < 8e-4, -HP, s.turn(x, f)))], -1) # close to the middle is on the middle
    def grow(s, L, d): # the same outline, d metres wider (for a seal, a frame); points on the middle line stay on it
        o = s.back(grow(s.to(L), d)); e = [i for i, (x, t) in enumerate(L) if abs(abs(t) - HP) < 1e-6]
        for i in e: o[i, 1] = L[i][1]
        return [tuple(p) for p in o]
    def dense(s, L, step, closed=True): # the given points stay exactly where they are
        q = [tuple(map(float, p)) for p in s.to(L)]; own = {p: tuple(map(float, k)) for p, k in zip(q, L)}; D = dense(q, step, closed); B_ = s.back(A(D)); return [own.get(p, tuple(b)) for p, b in zip(D, B_)]
    def band(s, L, w): # a strip w metres wide along a line (x, direction): a seal or a joint that is a piece of its own
        q = s.to(L); d = unit(np.gradient(q, axis=0)); n = np.stack([-d[:, 1], d[:, 0]], 1) * w / 2; a, b = s.back(q + n), s.back(q - n)
        for i in (0, -1):
            if abs(abs(L[i][1]) - HP) < 1e-6: a[i, 1] = b[i, 1] = L[i][1]
        return [tuple(p) for p in a] + [tuple(p) for p in b[::-1]]
def tidy(V, T, Q, xs):
    """Two kinds of bad triangles go. Those between three corners of the crown, the keel or a round end lie outside the skin: they stood upright in the middle of the body. And very thin ones, where a corner lies on the edge of the next triangle: that one is cut in two instead, or a wedge of light shows there"""
    Q, V = np.asarray(Q, float), np.asarray(V, float); out_ = lambda t: any(all(abs(Q[i][k] - v) < 1e-6 for i in t) for k, v in ((1, HP), (1, -HP), (0, xs[0]), (0, xs[-1]))); T = [tuple(t) for t in T if not out_(t)]
    for _ in range(4):
        at, thin = {}, []
        for j, t in enumerate(T):
            for a, b in zip(t, (*t[1:], t[0])): at.setdefault(frozenset((a, b)), []).append(j)
            p = V[list(t)]; e = [np.linalg.norm(p[(k + 2) % 3] - p[(k + 1) % 3]) for k in range(3)]; k = int(np.argmax(e)); d1, d2 = p[1] - p[0], p[2] - p[0]
            if abs(d1[0] * d2[1] - d1[1] * d2[0]) / e[k] < 1e-4: thin.append((j, t[k], t[(k + 1) % 3], t[(k + 2) % 3]))
        done, add = set(), []
        for j, m, a, b in thin:
            o = [i for i in at[frozenset((a, b))] if i != j]
            if not o: done.add(j); continue
            if o[0] in done or j in done: continue
            d = [i for i in T[o[0]] if i not in (a, b)][0]; done |= {j, o[0]}; add += [(a, m, d), (m, b, d)]
        if not done: break
        T = [t for j, t in enumerate(T) if j not in done] + add
    return T
class Skin:
    """Skin(B).cut(...).line(...).build(part). n: triangles from crown to keel on each side; tol: how far a chord may leave the round skin where the body is thickest; less where it is thin, because a nose or a tail cone shows its corners sooner"""
    def __init__(s, B, n=16, tol=.005, step=.9, x0=None, x1=None, fold=True, refine=None, most=4200): s.refine, s.most = refine, most; s.fold, s.B, s.F, s.n, s.step, s.cuts, s.lines, s.must, s.snap = fold, B, Flat(B), n, step, [], [], [], {}; s.x0, s.x1 = B.x0 if x0 is None else x0, B.x1 if x1 is None else x1; s.tol = lambda x: tol * max(.3, float(np.interp(x, s.F.x, s.F.w) / s.F.w.max()) ** .7)
    def cut(s, *a, seal=0, frame=0, frame_look='metal', step=.18, **k):
        """seal: a rubber ring so many metres wide round it, as a piece of its own; frame: a ring of metal (or another look) round that"""
        c = Cut(*a, **k); c.L = s.F.dense(c.L, step); s.cuts.append(c); L = c.L
        if seal: L = s.F.grow(L, seal); s.cuts.append(Cut(c.name + '_seal', L, 'skin', 'rubber', c.sides))
        if frame: s.cuts.append(Cut(c.name + '_frame', s.F.grow(L, frame), 'skin', frame_look, c.sides))
        return s
    def line(s, L, sides=(1, -1), step=.25): s.lines.append((s.F.dense(L, step, False), sides)); return s # an edge without anything in it: the border of a colour, the fold beside a fairing
    def root(s, S, name='root', hole=True, inset=.02, sides=(1, -1), n=13): # where a wing, a pylon or a ventral fin (a Surface) comes out of the skin: a real edge there, and no skin behind it. Call it for each of them, before build
        c = np.linspace(0, 1, n) ** 1.4 * .95; P = []
        for top in (1, -1):
            for k in (c if top > 0 else c[:0:-1]):
                q = S.meets(s.B, k, top, 0.)
                if q is None: print(name, ': the surface does not start inside the body'); return s
                p = S.P(q, k, top); z = float(s.B.centre(p[0])); P.append((p[0], math.atan2(p[2] - z, p[1])))
        return s.cut(name, s.F.grow(P, -inset) if inset else P, None if hole else 'skin', sides=sides, step=.15)
    def ring(s, x, look=None, x2=None): # an edge right round; with look and x2 the whole band between the two has that look
        s.must += [x] + ([x2] if x2 else []); s.lines.append(([(x, t) for t in np.linspace(-HP, HP, s.n + 1)], (1, -1)))
        if look: s.cuts.append(Cut('ring', [(x, t) for t in np.linspace(-HP, HP, s.n + 1)] + [(x2, t) for t in np.linspace(HP, -HP, s.n + 1)], 'skin', look))
        return s
    def _fold(s): # rows of corners along the edge of the fairing, so that the net follows the fold
        f = s.B.fairing; L = f.x1 - f.x0; xs = f.x0 + .02 + (L - .04) * (1 - np.cos(np.linspace(0, math.pi, max(16, int(L / .22))))) / 2; E = [(x, f.section(x, s.B)[0][-1]) for x in xs]; row = lambda L: len(L) > 2 and s.lines.append((s.F.dense(L, .45, False), (1, -1)))
        for k in (-1, 0, 1, 2.1):
            L = []
            for x, a in E:
                p = s.F.to((x, a)); q = s.F.back((p[0], p[1] + k * .55 * float(f.melt(x))))
                if q[1] > -HP + .05: L.append((x, float(q[1])))
            row(L)
        for i in range(len(f.corners)): # and along the places where its section turns, as far as they lie apart from that edge and from the keel
            row([(x, t) for x, a in E[2:-2] for t in [float(f.corner(x, s.B)[i])] if t > -HP + .12 and (a - t) * float(np.interp(x, s.F.x, s.F.w)) > .8 * float(f.melt(x))])
    def build(s, parts, name='fuselageskin', place='body', uv=None):
        """Makes the skin and all pieces in it. `sharp` (places -> numbers) makes a distance count for more or less there, `care` makes a distance and a bend in the light count for more. With refine=(metres, degrees) in Skin(...) edges that leave the skin or its shading by more than that are halved, until `most` corners a side: for bodies whose form isn't a plain tube (a hollow above the wing, a carved side). A body with .plain() (itself without what hangs under it) gets the extra rings of its lower half only there: .fold(x) is where that ends. place + 'L' or 'R' are the places in the picture. Returns {cut name: {side: outline as points}}"""
        if s.B.fairing is not None and s.fold: s._fold()
        B, F = s.B, s.F; xs = B.stations(s.tol, s.step, s.must, s.x0, s.x1); low = {}; tip0, tip1 = B.half(s.x0 + 1e-6) < .02, B.half(s.x1 - 1e-6) < .02; out = {}
        if B.fairing is not None: # the upper half needs only the rings of the plain body
            f = B.fairing; B.fairing = None; x0_ = B.stations(s.tol, s.step, s.must, s.x0, s.x1); B.fairing = f; low = {x: float(f.section(x, B)[0][-1]) + .22 for x in xs if f.x0 < x < f.x1 and min(abs(x - q) for q in x0_) > .06}; xs = sorted({*x0_, *low})
        elif hasattr(B, 'plain'): x0_ = B.plain().stations(s.tol, s.step, s.must, s.x0, s.x1); low = {x: B.fold(x) + .12 for x in xs if B.bx[0] < x < B.bx[1] and min(abs(x - q) for q in x0_) > .06}; xs = sorted({*x0_, *low})
        if tip0: xs = [xs[0] + min(.004, .3 * (xs[1] - xs[0]))] + xs[1:]
        if tip1: xs = xs[:-1] + [xs[-1] - min(.004, .3 * (xs[-1] - xs[-2]))]
        for sd in (1, -1):
            C = [c for c in s.cuts if sd in c.sides]; loops = [q for c in C for q in s.open(c.L)] + [L for L, k in s.lines if sd in k]; known = {tuple(np.round(q, 6)): (x, t) for L in loops for (x, t), q in zip(L, F.to(L))}; E = np.array([(*a, *b) for L in loops for q in [F.to(L)] for a, b in zip(q, q[1:])]).reshape(-1, 4)
            def near(p): a, b = E[:, :2], E[:, 2:]; d = b - a; t = np.clip(((p - a) * d).sum(1) / np.maximum(1e-12, (d * d).sum(1)), 0, 1); return np.linalg.norm(a + d * t[:, None] - p, axis=1).min() if len(E) else 9
            holes_ = [np.array(F.to(c.L)) for c in C if c.part is None]; gone = lambda p: any(bool(inside(np.array([p]), h)[0]) for h in holes_) # nothing is drawn there, so no corners are spent on it
            pts = []
            for i, x in enumerate(xs):
                w = float(np.interp(x, F.x, F.w)); g = float(F.w.max()); n = max(6, int(round(s.n * min(1, (w / g) ** .5)))); n = next((k for a, b, k in getattr(s, 'even', ()) if a <= x <= b), n); gap = w * math.pi / n
                for t in F.turn(np.full(n - 1, x), np.linspace(0, 1, n + 1)[1:-1]):
                    if x in low and t > low[x]: continue
                    q = F.to((x, t))
                    if near(q) > max(.01, min(.075, .36 * gap)) and not gone(q): pts.append(tuple(q))
            ends = sorted({t for t in (-HP, HP)}); edges = []
            for t in ends:
                X_ = sorted({*[x for x in xs if t < 0 or x not in low], *[round(x, 6) for L in loops for x, a in L if abs(a - t) < 1e-6 and xs[0] < x < xs[-1]]}); edges.append([tuple(F.to((x, t))) for x in X_])
            n0 = 8; edges += [[tuple(F.to((x, t))) for t in np.linspace(-HP, HP, n0 + 1 if tip else s.n + 1)] for x, tip in ((xs[0], tip0), (xs[-1], tip1))]
            rim = [[tuple(p) for p in F.to(L)] for L in loops] + edges; free = sum(len(s.open(c.L)) for c in C); V, T, src = cdt(pts, rim) # free: from this one on they are lines and the crown and the keel, which may get more corners
            def exact(V): # corners that were given keep their exact place
                Q = F.back(V)
                for i, v in enumerate(V):
                    k = known.get((round(v[0], 6), round(v[1], 6)))
                    if k: Q[i] = k
                return Q
            T = tidy(V, T, exact(V), xs)
            for turn_ in range(14 if s.refine else 0):
                if turn_ == 0: first_ = len(V); print('skin: %d corners before halving' % first_) if os.environ.get('SHOWBAD') else None
                room = int(min(s.most - len(V), 60 + (s.most - first_) / 6))
                if room <= 0 and turn_ == 0: break
                if room <= 0:
                    k = np.argsort(-g)[:200]; print('skin: %d corners, %d after halving; %d edges are left that are too far off, the worst %.1f times' % (first_, len(V), (g > 1).sum(), g.max()), 'at', ' '.join('(%.2f %.2f %.2f: %.0f mm %.0f deg)' % (*pm[i], d[i] * 1000, a[i]) for i in k[:int(os.environ.get('SHOWBAD', 3))])); break
                Q = exact(V); p, n_ = B.P(Q[:, 0], Q[:, 1]), B.N(Q[:, 0], Q[:, 1]); G = np.array(sorted({(min(a, b), max(a, b)) for t in T for a, b in zip(t, (*t[1:], t[0]))})); v = A(V); m = (v[G[:, 0]] + v[G[:, 1]]) / 2; q = F.back(m); pm, nm = B.P(q[:, 0], q[:, 1]), B.N(q[:, 0], q[:, 1]); d = np.abs(((pm - (p[G[:, 0]] + p[G[:, 1]]) / 2) * nm).sum(1)); d = d * (s.sharp(pm) if getattr(s, 'sharp', None) else 1); a = np.degrees(np.arccos(np.clip((unit(n_[G[:, 0]] + n_[G[:, 1]]) * nm).sum(1), -1, 1))); l = np.linalg.norm(p[G[:, 0]] - p[G[:, 1]], axis=1); g = np.maximum(d / s.refine[0], a / s.refine[1] * np.clip((l - .08) / .12, 0, 1)); g = g * (s.care(pm) if getattr(s, 'care', None) else 1); g[l < .05] = 0; g[[k_ for k_ in np.nonzero(g > 1)[0] if near(m[k_]) > 1e-3 and gone(m[k_])]] = 0; new = []; r6 = lambda p: (round(p[0], 6), round(p[1], 6)); on = {frozenset((r6(a_), r6(b_))): (k_, b_) for k_ in range(free, len(rim)) for a_, b_ in zip(rim[k_], rim[k_][1:])}; more = 0
                for i in np.argsort(-g):
                    if g[i] <= 1 or len(new) + more >= room: break
                    w_ = on.get(frozenset((r6(V[G[i][0]]), r6(V[G[i][1]]))))
                    if w_ and w_[0] >= len(rim) - 2: continue # the round ends are closed with these same corners
                    if w_:
                        if all(math.hypot(m[i][0] - z[0], m[i][1] - z[1]) > .3 * l[i] for z in new): rim[w_[0]].insert(rim[w_[0]].index(w_[1]), tuple(m[i])); more += 1
                        continue
                    if near(m[i]) > .012 and not gone(m[i]) and all(math.hypot(m[i][0] - z[0], m[i][1] - z[1]) > .45 * l[i] for z in new): new.append(m[i])
                if os.environ.get('SHOWBAD'): print('turn', turn_, 'room', room, 'new', len(new), 'more', more, 'off', [(*[round(float(v), 2) for v in pm[i]], round(float(g[i]), 1), [tuple(round(float(v), 2) for v in Q[j]) for j in G[i]], round(float(near(m[i])), 3)) for i in np.argsort(-g)[:3]])
                if not new and not more: break
                pts += [tuple(z) for z in new]; V, T, src = cdt(pts, rim); T = tidy(V, T, exact(V), xs)
            Q = exact(V); P = np.array(B.P(Q[:, 0], Q[:, 1]))
            for i, q in enumerate(Q): # snap: corners (x, direction) whose place is given: the end of a wing
                if (round(q[0], 6), round(q[1], 6)) in s.snap: P[i] = s.snap[round(q[0], 6), round(q[1], 6)]
            if s.snap: # and corners that came between two of them lie on the straight line between these
                kn = [(np.array(F.to(a)), np.array(F.to(b)), s.snap[ka], s.snap[kb]) for c in C if c.part is None for a, b in zip(c.L, c.L[1:] + c.L[:1]) for ka, kb in [((round(a[0], 6), round(a[1], 6)), (round(b[0], 6), round(b[1], 6)))] if ka in s.snap and kb in s.snap]
                for i, v in enumerate(V):
                    for a, b, pa, pb in kn:
                        d_ = b - a; f_ = float((A(v) - a) @ d_ / (d_ @ d_))
                        if 1e-4 < f_ < 1 - 1e-4 and np.linalg.norm(a + d_ * f_ - v) < 2e-5: P[i] = pa + (pb - pa) * f_
            P, N = side(P, sd), side(B.N(Q[:, 0], Q[:, 1]), sd); LU = [F.to(c.L) for c in C]; Vx = A(V); pl = place + 'LR'[sd < 0]; uv_ = uv or s.uv; UV_ = np.stack(np.broadcast_arrays(*B.uv(sd, Q[:, 0], Q[:, 1])), -1) if hasattr(B, 'uv') and not uv else [uv_(sd, *q) for q in Q]; mid = Vx[np.array(T, int)].mean(1); own = np.full(len(T), -1)
            for k in range(len(C) - 1, -1, -1): own[inside(mid, LU[k])] = k # the first cut that holds a triangle has it
            for t, k in zip(T, own):
                c = C[k] if k >= 0 else None
                if c and c.part is None: continue
                o = parts(name if not c or c.part == 'skin' else c.part.replace('*', 'LR'[sd < 0]), 40); look = c.look if c else 'white'; i = list(t); fn = unit(np.cross(P[i[2]] - P[i[0]], P[i[1]] - P[i[0]])); fn = fn if fn @ N[i].sum(0) >= 0 else -fn; put(o, P[i], np.where((N[i] @ fn)[:, None] < .30, fn, N[i]), look, c.place + 'LR'[sd < 0] if c and c.place else pl, [UV_[j] for j in i]) # a corner on a knife edge has no direction of its own there: it takes the one of the face
            for x, e, tip in ((xs[0], s.x0, tip0), (xs[-1], s.x1, tip1)): # both ends come together in one point, or are closed by a flat lid
                g = np.array(sorted({round(float(q[1]), 9) for q in Q if abs(q[0] - x) < 1e-6})); R = side(B.P(np.full(len(g), x), g), sd); nr = side(B.N(np.full(len(g), x), g), sd); d = X * (-1 if e == s.x0 else 1); c = A([e, 0, (B.top(e) + B.bottom(e)) / 2 if tip else float(B.centre(e))])
                for a, b in zip(range(len(g) - 1), range(1, len(g))): put(parts(name, 40), [c, R[a], R[b]], [d, nr[a], nr[b]] if tip else [d] * 3, 'white', pl, [uv_(sd, e, 0), uv_(sd, x, g[a]), uv_(sd, x, g[b])], out=d)
            for c in C: q = A(c.L); out.setdefault(c.name, {})[sd] = side(B.P(q[:, 0], q[:, 1]), sd)
        s.outlines = out; return out
    @staticmethod
    def open(L): # the edges of an outline without those along the crown or the keel, which has its own
        o = [[L[0]]]
        for a, b in zip(L, L[1:] + L[:1]):
            if abs(abs(a[1]) - HP) < 1e-6 and abs(a[1] - b[1]) < 1e-6: o.append([b])
            else: o[-1].append(b)
        return [q for q in o if len(q) > 1]
    def uv(s, sd, x, t):
        if hasattr(s.B, 'uv'): return s.B.uv(sd, x, t)
        return (x * sd, (float(s.F.share(x, t)) - .5) * math.pi * s.W) # metres in the picture: along the body, and round it: 0 half way between keel and crown; the same height at the nose as in the middle, so more pixels where the body is thin
    @property
    def W(s): return float(s.F.w.max())
    def far(s, M, root, leave=lambda p, mat: False, name='fuselageskin', place='body', inside=lambda p: None): # inside(middle): the name of another place that the piece lies in, such as the frame round the panes of the cockpit
        """For the shape that is drawn far away: xml/<type>_far.json, with the place in the body's own picture for every corner of the windows, seals, lamps and plates in the skin. fardoors.mjs gives them that place in the last shape, where it has no triangles left for windows: they are paint there, so paint the same things in the white picture too. Call it after M.write. leave(middle, colour): pieces that keep their own colour, such as the panes of the cockpit"""
        import json; F, off = {}, 0.
        for P, N, mat, pl, Q in M.part[name].T:
            sd = 1 if P[:, 1].mean() >= 0 else -1; t = np.arctan2(P[:, 2] - s.B.centre(P[:, 0]), np.maximum(P[:, 1] * sd, 1e-9)); u = [s.uv(sd, float(x), float(a)) for x, a in zip(P[:, 0], t)]
            if pl and pl[0] != '~' and not pl.startswith(place): continue # a place of its own, such as the frame of the windscreen
            if pl and pl[0] != '~': off = max(off, float(np.abs(A(u) - Q)[np.abs(t) < 1.5].max(initial=0))); continue
            if leave(P.mean(0), mat if not pl else pl): continue
            for p, q in zip(P, M.pixel((inside(P.mean(0)) or place) + 'LR'[sd < 0], A(u))): F[tuple(round(float(c), 4) for c in p)] = [round(float(q[0]) / 2048, 6), round(float(q[1]) / 1024, 6)]
        json.dump([[*k, *v] for k, v in F.items()], open(f'{root}/xml/{M.type}_far.json', 'w')); print('places for the farthest shape', len(F), 'largest difference on the skin %.4f m' % off)

RAMPS = ('metal', 'dull', 'glass', 'rubber') # looks whose colour follows from the direction of the skin, as what they mirror: see paint_kit.py
def put(o, P, N, look, place, Q, out=None): # a painted triangle, or one with another look
    if look == 'white': o.tri(P, N, 'white', place, Q, out)
    elif look in RAMPS: o.tri(P, N, look, '~' + look, [ramp(n) for n in A(N)], out)
    else: o.tri(P, N, look, None, None, out)
def ramp(n): n = unit(n); return (abs(math.atan2(n[1], -n[0])) / math.pi, float(np.clip(n[2], -1, 1)))
def looks(look): # for grid(): (colour, place, uv)
    return (look, '~' + look, lambda p, n, i, j: ramp(n)) if look in RAMPS else (look, None, None)

# ---- doors
def lining(parts, src, name, thick=.06, mat='lining', edge='rim', bulge=None, plain=False):
    """The inside of a door: the piece that was cut out of the skin once more, `thick` metres farther in, and the edge all round. src: name of the object with the outer sheet. plain: only the corners of its outline are used, for an inner side without corners of its own that would cost triangles"""
    F = [t[0] for t in parts[src].T]; o = parts(name, 40); n = {}; k = lambda p: tuple(np.round(p, 5))
    for f in F:
        m = -np.cross(f[1] - f[0], f[2] - f[0])
        for p in f: n[k(p)] = n.get(k(p), 0) + m
    ins = {p: A(p) - unit(v) * thick for p, v in n.items()}; E = {}
    for f in F:
        q = [k(p) for p in f]; plain or o.tri([ins[c] for c in q], [-unit(n[c]) for c in q], mat, out=-np.sum([unit(n[c]) for c in q], 0))
        for a, b in zip(q, q[1:] + q[:1]):
            if (b, a) in E: E.pop((b, a))
            else: E[(a, b)] = 1
    c = np.mean([p for f in F for p in f], 0); m = unit(sum(n.values()))
    if plain:
        go = dict(E.keys()); at = next(iter(go)); L = [at]
        while go[L[-1]] != at: L.append(go[L[-1]])
        P = A([ins[p] for p in L]); u = unit(np.cross(Z, m)); w = np.cross(m, u); Q = [(float(p @ u), float(p @ w)) for p in P]; V, T, _ = cdt([], [Q + Q[:1]]); at = {tuple(np.round(q, 6)): i for i, q in enumerate(Q)}
        for t in T:
            if inside(np.mean([V[i] for i in t], 0), Q): i = [at[tuple(np.round(V[j], 6))] for j in t]; o.tri(P[i], [-unit(n[L[j]]) for j in i], mat, out=-m)
    for a, b in E: d = (A(a) + b) / 2 - c; o.quad([a, b, ins[b], ins[a]], None, edge, out=d - m * (d @ m))
    return ins
def jamb(parts, outline, name, depth=.08, mat='rim', inward=None): # the edge of the opening in the skin, so that one doesn't see how thin it is
    o = parts(name, 40); L = A(outline); c = L.mean(0); m = unit(inward if inward is not None else A([c[0], 0, c[2]]) - c)
    for a, b in zip(L, np.roll(L, -1, 0)): d = c - (a + b) / 2; o.quad([a, b, b + m * depth, a + m * depth], None, mat, out=d - m * (d @ m))
