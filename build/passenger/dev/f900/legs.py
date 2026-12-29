# legs.py: the landing gear of the Falcon 900: made with the gear down, folded the real way (the nose leg forwards, the main legs inwards), with its hollows and doors. The same gear as on the Falcon 2000 with bigger tyres.
from body import *; from surface import *; from skin import *; from gear import *; from small import *; from model import Move
def planar(M, names, prop, U, ang, at, off, axis): # a part that turns (degrees, against the clock in the plane it moves in, seen from the left or from behind) and shifts: ang and off (metres in two directions) for each step u of U. at: the place in the part that `off` belongs to
    k = {'y': (X, Z), 'x': (Y, Z)}[axis]
    for d, i in ((k[0], 0), (k[1], 1)):
        if np.ptp([o[i] for o in off]) > 1e-6: M.moves.append(Move('translate', names, M._prop(prop), [(u, o[i]) for u, o in zip(U, off)], (0, 0, 0), d))
    a = dict(y=Y, x=X)[axis]; m = Move('rotate', names, M._prop(prop), [(0, 90), (1, 90)], at, a); q = m.matrix(0)[:3, :3] @ k[0]; s = 1 if q @ k[1] > 0 else -1; M.moves.append(Move('rotate', names, M._prop(prop), [(u, s * v) for u, v in zip(U, ang)], at, a))
rot = lambda p, a: A([p[0] * math.cos(a) - p[1] * math.sin(a), p[0] * math.sin(a) + p[1] * math.cos(a)])

def tyre(part, name, at, r, w, rim, n, out, slots=0, bolts=0, cap='dull', dish='hub'): # round tyre, and a hub that is worked out where one sees it. slots: narrow dark openings that run outwards in the web, as on the main wheels; bolts: a ring of them in the dish, as on the nose wheels
    o = part(name, 40); at = A(at); k, h = r - rim, w / 2; T = np.linspace(0, 2 * math.pi, n + 1); ring = lambda y, q, T=T: [at + [q * math.cos(a), y, q * math.sin(a)] for a in T]
    prof = [(-h * .74, rim), (-h * 1., rim + k * .42), (-h * .58, r), (h * .58, r), (h * 1., rim + k * .42), (h * .74, rim)]
    grid(o, [ring(y, q) for y, q in prof], np.array([at + [0, y * .5, 0] for y, q in prof])[:, None] + np.array([[rim * .9 * math.cos(a), 0, rim * .9 * math.sin(a)] for a in T])[None], 'tyre', close=True); u = part(name + 'hub', 32); d = h * .72; T2 = T[::2]
    grid(u, np.array([ring(sd * y, q, T2) for sd in (-out,) for y, q in ((d, rim * 1.02), (d - .045, .004))]), at + [0, out * h, 0], dish, close=True, exact=False) # the side that looks at the leg
    sd = out; G = np.array([ring(sd * y, q) for y, q in ((d + .003, rim * 1.03), (d + .003, rim * .90))]); grid(u, G, at - [0, sd * h, 0], 'hub', close=True, exact=True) # the light ring outside
    b, m = (d - .020, d - .026) if slots else (d - .024, d - .030); grid(u, np.array([ring(sd * y, q, T2) for y, q in ((d + .003, rim * .905), (b, rim * .83), (m, rim * .38), (d + .001, rim * .31))]), at - [0, sd * h, 0], dish, close=True, exact=False); disc(u, at + [0, sd * (d + .001), 0], rim * .315, [0, sd, 0], cap, n // 2)
    if not slots: disc(u, at + [0, sd * (d + .004), 0], rim * .16, [0, sd, 0], 'dark', 6)
    def patch(a, q0, q1, w0, w1): c, e = A([math.cos(a), 0, math.sin(a)]), A([-math.sin(a), 0, math.cos(a)]); y = lambda q: sd * (b + (m - b) * (rim * .83 - q) / (rim * .45) + .0015); u.quad([at + c * q + e * v + [0, y(q), 0] for q, v in ((q0, -w0), (q1, -w1), (q1, w1), (q0, w0))], None, 'dark', out=A([0, sd, 0]))
    for i in range(slots): patch(2 * math.pi * (i + .5) / slots, rim * .45, rim * .79, rim * .055, rim * .095)
    for i in range(bolts): patch(2 * math.pi * (i + .5) / bolts, rim * .56, rim * .66, rim * .05, rim * .05)

def pierce(part, name, S, L, top=-1, sd=1, piece=None): # a hole through one skin of a wing: L in the plan (x, y). Every triangle under it is cut along the outline and keeps its picture. piece: the part that gets what was cut out. Returns the outline on the skin
    o = part[name]; keep = []; L = [tuple(p) for p in L]; edge = {}; q = part(piece, 40) if piece else None
    for t in o.T:
        P, N, mat, place, Q = t; F = P[:, :2] * [1, sd]
        if (P[:, 1] * sd).min() < -.01 or N is None or (N[:, 2].mean() > 0) != (top > 0) or F[:, 0].max() < min(p[0] for p in L) or F[:, 0].min() > max(p[0] for p in L) or F[:, 1].max() < min(p[1] for p in L) or F[:, 1].min() > max(p[1] for p in L): keep.append(t); continue
        V, T, _ = cdt([], [[*map(tuple, F), tuple(F[0])], [*L, L[0]]]); M2 = np.linalg.inv(np.vstack([F.T, np.ones(3)])); cut = False; new = []
        for i in T:
            c = np.mean([V[j] for j in i], 0)
            if not inside(c, F): continue
            w = np.array([M2 @ [*V[j], 1] for j in i]); u = (w @ P, w @ N, mat, place, None if Q is None else w @ Q); h = bool(inside(c, L)); cut |= h
            k = np.cross(u[0][1] - u[0][0], u[0][2] - u[0][0])
            if np.linalg.norm(k) < 1e-8: continue
            if k @ u[1].sum(0) > 0: u = (u[0][::-1], u[1][::-1], mat, place, None if Q is None else u[4][::-1]) # x back, y left, z up is a left-handed frame, so a face turns against its normal. Turned the wrong way full2 takes it for the inside and leaves it out: a hole in one wing
            if h: q is not None and q.tri(u[0], u[1], mat, place, u[4]); [edge.__setitem__(tuple(np.round(p[:2] * [1, sd], 5)), p) for p in u[0]]
            else: new.append(u)
        keep += new if cut else [t]
    def off(k, a, b): return abs((b[0] - a[0]) * (k[1] - a[1]) - (b[1] - a[1]) * (k[0] - a[0])) / math.dist(a, b) + 9 * (not (min(a[0], b[0]) - 1e-4 <= k[0] <= max(a[0], b[0]) + 1e-4 and min(a[1], b[1]) - 1e-4 <= k[1] <= max(a[1], b[1]) + 1e-4))
    o.T = keep; pts = [p for k, p in edge.items() if min(off(k, a, b) for a, b in zip(L, L[1:] + L[:1])) < 1e-4]
    def along(p): # how far round the outline
        d = 0
        for a, b in zip(L, L[1:] + L[:1]):
            v = A(b) - a; l = np.linalg.norm(v); w = A([p[0], p[1] * sd]) - a; k = w @ v / l
            if -1e-4 <= k <= l + 1e-4 and np.linalg.norm(w - v * k / l) < 1e-4: return d + k
            d += l
        return d
    return A(sorted(pts, key=along))
def bay(part, L, ceiling, name, lean=.94): # a dark hollow whose walls begin behind the edge of the skin: L: outline on the skin, seen as (x, y)
    L = A(L); G = grow(L[:, :2], .010); well(part, [(x, y, z + .008) for (x, y), z in zip(G, L[:, 2])], ceiling, name, lean)

# ==== main legs. The leg turns in the wing; its big plate has a hinge of its own on the wing and is pushed by the leg; the belly door is shut again when the wheels are down
AX = A([11.27, 2.22, .352]); PIV = A([11.285, 2.26, 1.33]); HOLE = [(11.0, 2.335), (11.50, 2.335), (11.51, 2.064), (11.535, 1.375), (11.18, 1.355), (11.145, 1.59), (10.93, 1.78), (10.96, 2.064)] # the plate, as it lies in the wing: its lower end stands 0.28 m above the ground and 0.57 m outside the leg
def main(M, B, out, WING, MB):
    part = M.part
    for sd in (1, -1):
        n = 'LR'[sd < 0]; q = lambda p: side(p, sd); g = 1 if sd > 0 else 2
        for y, o in ((2.41, 1), (2.03, -1)): tyre(part, f'wheel{n}{"o" if o > 0 else "i"}', AX * [1, 0, 1] + [0, y * sd, 0], .352, .196, .190, 28, o * sd, slots=11, dish='web')
        o = part('gear' + n, 35); c = lambda z, y=2.22: q((11.285 - .015 * (1.17 - z) / .86, y, z + .02)); K = lambda z0, z1, r, mat='leg', k=11, caps=True: tube(o, [c(z0), c(z1)], r, mat, k, caps)
        tube(o, [q(PIV - X * .20), q(PIV + X * .20)], .045, 'leg', 8); K(1.31, 1.17, .085, caps=False); K(1.175, 1.12, .092, 'dull'); K(1.12, .90, .074, caps=False); K(.905, .875, .080, 'steel'); K(.88, .665, .066, 'oleo', caps=False); K(.675, .625, .072, 'dull'); K(.63, .43, .062, caps=False); K(.44, .23, .072) # collar, barrel, bright cylinder, its nut, the lower barrel and the block that holds the axle
        tube(o, [q((AX[0], 2.335, AX[2])), q((AX[0], 2.105, AX[2]))], .062, 'leg', 8, False)
        for y in (2.345, 2.095): tube(o, [q((AX[0], y - .018, AX[2])), q((AX[0], y + .018, AX[2]))], .115, 'dull', 11) # the brakes
        links(o, c(.68) + X * .06, c(.36) + X * .06, (.16, 0, 0), .05, .014); hose(o, [c(1.12) + q((.085, .02, 0)), c(.85) + q((.095, .03, 0)), c(.62) + q((.09, .05, 0)), c(.42) + q((.10, .06, 0))], .009); hose(o, [c(1.10) - q((.085, .03, 0)), c(.80) - q((.082, .03, 0)), c(.50) - q((.08, .05, 0))], .009)
        leg = M.turn(f'(gear{n}$|wheel{n})', f'gear/{g}', [(0, 94), (1, 0)], q(PIV - X), q(PIV + X), q(AX), (0, -sd, 0))
        for i, dx in enumerate((-.09, .09)): telescope(M, f'gearstay{i}{n}', q((11.285 + dx, 1.60, 1.27)), q((11.285 + dx * .55, 2.15, 1.07)), leg, .019, .013, 7)
        hole = pierce(part, 'wings', WING, HOLE, -1, sd, 'geardoorP' + n); lining(part, 'geardoorP' + n, f'geardoorP{n}in', .018, 'pale', 'pale'); bay(part, hole, lambda x, y: WING.z(x, abs(y), 1) - .05, 'legwell' + n, .97)
        h = WING.on(11.25, 2.335, -1)[0]; a0, a1 = 180., math.degrees(math.atan2(.30 - 1.17, 2.775 - 2.335)); M.turn('geardoorP' + n, f'gear/{g}', [(0, 0), (1, 180 + a1)], q((10.9, h[1], h[2])), q((11.6, h[1], h[2])), q((11.25, 1.5, 1.2)), -Z)
        L = out['mainbay'][sd]; bay(part, L, 1.72, 'mainwell' + n, .96); lining(part, 'geardoorB' + n, f'geardoorB{n}in', .022, 'pale', 'gap'); y = min(abs(p[1]) for p in L); z = [min((p for p in L if abs(p[0] - x) < .02), key=lambda p: abs(p[1]))[2] for x in MB[:2]]; M.turn('geardoorB' + n, f'gear/{g}', [(0, 0), (.16, 86), (.84, 86), (1, 0)], q((MB[0], y, z[0])), q((MB[1], y, z[1])), q((11.27, 1.3, 1.0)), -Z)

def links(o, top, low, reach, half=.045, r=.014): # as in the kit, without the hidden ends: half the triangles
    top, low = A(top), A(low); m = (top + low) / 2 + A(reach); a = np.cross(unit(low - top), unit(A(reach)))
    for s in (1, -1): tube(o, [top + a * half * s, m + a * half * .45 * s, low + a * half * s], [r * 1.15, r, r * 1.15], 'leg', 5, False)
    for p, h, q in ((m, .62, 1.1), (top, 1.15, 1.35), (low, 1.15, 1.35)): tube(o, [p - a * half * h, p + a * half * h], r * q, 'steel', 5)

def tray(part, src, name, thick=.032, w=.017, floor='shade', rim='pale', ribs=()): # the inside of a door as a shallow dark tray with a pale rim: src: the piece that was cut out of the skin. ribs: pairs of places (from, to) on the skin
    F = [t[0] for t in part[src].T]; o = part(name, 40); k = lambda p: tuple(np.round(p, 5)); n = {}; E = {}
    for f in F:
        for p in f: n[k(p)] = n.get(k(p), 0) - np.cross(f[1] - f[0], f[2] - f[0])
    ins = lambda p, d=thick: A(p) - unit(n[p]) * d
    for f in F:
        q = [k(p) for p in f]; o.tri([ins(c, thick - .003) for c in q], None, floor, out=-np.sum([unit(n[c]) for c in q], 0))
        for a, b, c in zip(q, q[1:] + q[:1], q[2:] + q[:2]):
            if (b, a) in E: E.pop((b, a))
            else: v = unit(A(b) - a); E[(a, b)] = unit((A(c) - a) - v * ((A(c) - a) @ v)) # towards the middle of the door
    I = {}
    for (a, b), v in E.items(): I[a] = I.get(a, 0) + v; I[b] = I.get(b, 0) + v
    at = lambda p: ins(p) + unit(I[p]) * w
    for (a, b), v in E.items(): o.quad([a, b, ins(b), ins(a)], None, rim, out=-v); o.quad([ins(a), ins(b), at(b), at(a)], None, rim, out=-unit(n[a]))
    for a, b in ribs:
        a, b = [A(p) + Z * (.029 if thick > .02 else .036) for p in (a, b)]; v = unit(np.cross(b - a, Z)) * .009; t = Z * .015
        for s in (1, -1): o.quad([a + v * s, b + v * s, b + t, a + t], None, 'leg', out=v * s + Z * .009)

# ==== nose leg: folds forwards. Two doors at the sides in front; behind the leg a small plate on the torque link and a longer one on the skin, whose sides swing like an S. Places read from Falcon_900_Detail.jpg (from the side, 2003 px a metre) and N47EG (rays)
NX = A([3.37, 0, .212]); NP = A([3.235, 0, 1.37]); UP = 103.
NF = (1.83, 2.47, .235); NS = (2.47, 2.80, 3.47, .115) # front doors: x from, to, their hinges' distance from the middle; the slot behind them: x of the plate on the leg, of the long one, half the width of the first
NU = [(NS[2] - (NS[2] - NS[1]) * s, w) for s, w in ((0, .140), (.05, .182), (.18, .180), (.36, .153), (.55, .130), (.71, .127), (.78, .143), (.84, .170), (.91, .183), (.97, .178), (1, .150))] # half the width of the long one, from its hinge to its free end
def nose(M, B, out):
    part = M.part; o = part('gearF', 35); a, b = A([3.288, 0, 1.17]), A([3.306, 0, .30]); at = lambda z: a + (b - a) * (a[2] - z) / (a[2] - b[2])
    for y, s in ((.123, 1), (-.123, -1)): tyre(part, 'wheelF' + 'LR'[s < 0], NX + [0, y, 0], .212, .146, .120, 26, s, bolts=7)
    K = lambda z0, z1, r0, r1=None, mat='leg', k=10, caps=False: tube(o, [at(z0), at(z1)], [r0, r1 or r0], mat, k, caps)
    tube(o, [NP - Y * .15, NP + Y * .15], .035, 'leg', 7); K(1.36, .925, .056); K(.925, .902, .058, mat='web'); K(.902, .735, .063, caps=True); K(.857, .837, .0645, mat='red'); K(.79, .757, .067, mat='dull', caps=True); K(.74, .665, .049); K(.675, .655, .053, caps=True); K(.66, .45, .035, mat='oleo'); K(.475, .40, .050, caps=True); K(.448, .426, .0512, mat='yellow'); K(.41, .24, .042, .036); tube(o, [at(.25), NX], [.036, .040], 'leg', 7); tube(o, [NX - Y * .09, NX + Y * .09], .026, 'steel', 6, False) # casting, sleeve with its red band, the collar that steers, nut, bright piston, the ring of the torque link with a yellow band, the post between the wheels
    tube(o, [at(.437) - Y * .085, at(.437) + Y * .085], .013, 'steel', 6) # the pins for the tow bar
    lug = A([3.185, 0, .966]); tube(o, [lug - Y * .056, lug + Y * .056], .031, 'leg', 10); tube(o, [lug - Y * .060, lug + Y * .060], .014, 'web', 6)
    for s in (1, -1): # two flat arms of the casting, that sweep from the lug in front up and out to both ends of its axle
        f = [side(p, s) for p in ((3.176, .046, .995), (3.226, .056, 1.050), (3.246, .080, 1.130), (3.246, .150, 1.36))]; g = [side(p, s) for p in ((3.250, .044, .925), (3.330, .056, 1.030), (3.330, .078, 1.130), (3.300, .150, 1.36))]; m = side((-.004, -.014, 0), s)
        for p, q, u, v in zip(f, f[1:], g, g[1:]): o.quad([p, q, v, u], None, 'leg', out=side((0, 1, -.3), s)); o.quad([p, q, q + m, p + m], None, 'leg', out=-X)
        o.quad([f[0], g[0], A(g[0]) * [1, 0, 1], A(f[0]) * [1, 0, 1]], None, 'leg', out=-Z)
        tube(o, [at(.773) + [.01, .064 * s, 0], [3.180, .052 * s, .773]], [.015, .011], 'steel', 6); tube(o, [[3.182, .052 * s, .773], [3.168, .051 * s, .773]], .013, 'dark', 6) # the horns of the collar
        tube(o, [at(.694) + [.105, .036 * s, 0], [3.488, .070 * s, .772]], .011, 'leg', 4, False) # the arms of the small door
    tube(o, [[3.123, -.076, .862], [3.465, -.076, .862]], .0225, 'leg', 8); box(o, (3.235, -.074, .900), .020, .018, .022, 'leg') # the cylinder that steers, on the right
    box(o, (3.422, .004, .898), .034, .044, .034, 'leg'); tube(o, [(3.420, .010, .868), (3.420, .010, .818)], .028, 'dull', 8); box(o, (3.385, .0, .786), .026, .034, .024, 'web'); box(o, (3.394, .0, 1.128), .017, .030, .028, 'dark'); box(o, (3.418, .012, .985), .017, .022, .020, 'dark') # valves and plugs behind the leg
    tube(o, [at(.950) + X * .05, (3.488, 0, .958)], .013, 'steel', 6); tube(o, [(3.470, 0, .957), (3.500, 0, .959)], .017, 'dark', 6) # the rod to the long door
    links(o, at(.712) + X * .064, at(.445) + X * .056, (.146, 0, .006), .045, .013); tube(o, [(3.515, 0, .578), (3.588, 0, .612)], .010, 'leg', 4, False)
    for y, L in ((.066, ((3.360, 1.16), (3.372, 1.04), (3.318, .912), (3.328, .855), (3.368, .826))), (-.062, ((3.362, 1.14), (3.366, 1.02), (3.330, .930), (3.392, .840)))): hose(o, [(x, y * (1 if i not in (0, 1) else .4), z) for i, (x, z) in enumerate(L)], .0075)
    for L in (((3.390, .02, 1.10), (3.442, .02, 1.03), (3.446, .015, .93)), ((3.33, -.085, .70), (3.385, -.050, .62), (3.375, -.050, .47)), ((3.352, .045, .665), (3.420, .052, .640), (3.372, .050, .46))): tube(o, L, .005, 'wire', 3, False)
    l = part('gearFlamp', 30); c = A([3.296, -.128, .735]); lathe(l, [(-.035, .016), (-.010, .040), (.022, .051)], c, -X, 13, 'steel'); lathe(l, [(.022, .051), (.024, .044)], c, -X, 13, 'chrome'); lathe(l, [(.020, .045), (.031, .025), (.034, .003)], c, -X, 13, 'lens', exact=True); tube(l, [c + X * .02 + Z * .02, at(.76)], .012, 'leg', 5, False)
    leg = M.turn('(gearF|wheelF)', 'gear/0', [(0, UP), (1, 0)], NP - Y, NP + Y, NX, -X)
    telescope(M, 'gearstayF', (2.80, 0, 1.335), lug - X * .02 + Z * .015, leg, .021, .016, 7) # one stay in front, in the middle
    P = lambda x, y: B.P(x, B.under(x, abs(y))) * [1, np.sign(y) or 1, 1]; (f0, f1, fw), (s0, s1, s2, sw) = NF, NS
    h_ = dense([(f0, fw), (f1, fw)], .17)[:-1]; h_ = [q for q in h_ if q[1] == fw] + [(f1, fw), (f1, sw), (s1, sw), *NU[::-1]]; L = [P(x, y) for x, y in h_ + [(x, -y) for x, y in h_[::-1]]]; bay(part, L, lambda x, y: 1.82 if x < 2.45 else 1.64, 'nosewell', 1.)
    for sd in (1, -1): n = 'LR'[sd < 0]; tray(part, 'geardoorF' + n, f'geardoorF{n}in', .018, .008, 'shade2', 'seal', [(P(x, sd * .06), P(x, sd * .20)) for x in (2.0, 2.3)]); h = [side(P(x, fw), sd) for x in (f0, f1)]; M.turn('geardoorF' + n, 'gear/0', [(0, 0), (.3, 104), (1, 104)], h[0], h[1], (2.1, 0, 1.2), -Z)
    tray(part, 'geardoorNU', 'geardoorNUin', ribs=[(P(x, -w), P(x, w)) for x, w in ((3.36, .15), (3.20, .12), (3.04, .105), (2.89, .15))] + [(P(3.36, 0.), P(2.89, 0.))]); tray(part, 'geardoorNL', 'geardoorNLin', .026, .014, ribs=[(P(2.56, -.09), P(2.56, .09)), (P(2.71, -.09), P(2.71, .09))])
    h = P(s2, 0.); M.turn('geardoorNU', 'gear/0', [(0, 0), (1, 119)], h - Y, h + Y, P(s1, 0.), -Z)
    # the small plate rides on the torque link: worked out in the leg's own axes, then turned with the leg
    xz = lambda p: A([p[0], p[2]]); C = xz(NP); a0, b0 = xz(P(s1, 0.)), xz(P(s0, 0.)); a1, b1 = A([3.492, .800]), A([3.655, .518]); an = lambda v: math.degrees(math.atan2(v[1], v[0])) % 360; U = np.linspace(0, 1, 11); psi = lambda u: math.radians(-UP * (1 - u)); r0 = C + rot(a0 - C, math.radians(UP)); t0, t1 = an(b0 - a0) + UP, an(b1 - a1); G = [C + rot(r0 + (a1 - r0) * u - C, psi(u)) for u in U]; W_ = [t0 + (t1 - t0) * u + math.degrees(psi(u)) - an(b0 - a0) for u in U]
    planar(M, 'geardoorNL', 'gear/0', U, W_, (a0[0], 0, a0[1]), [g - a0 for g in G], 'y')
