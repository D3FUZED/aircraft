# legs.py: the landing gear of the Falcon 2000: made with the gear down, folded the real way (the nose leg forwards, the main legs inwards), with its hollows and doors.
from lifting import *; from skin import *; from gear import *; from small import *; from model import Move
def planar(M, names, prop, U, ang, at, off, axis): # a part that turns (degrees, against the clock in the plane it moves in, seen from the left or from behind) and shifts: ang and off (metres in two directions) for each step u of U. at: the place in the part that `off` belongs to
    k = {'y': (X, Z), 'x': (Y, Z)}[axis]
    for d, i in ((k[0], 0), (k[1], 1)):
        if np.ptp([o[i] for o in off]) > 1e-6: M.moves.append(Move('translate', names, M._prop(prop), [(u, o[i]) for u, o in zip(U, off)], (0, 0, 0), d))
    a = dict(y=Y, x=X)[axis]; m = Move('rotate', names, M._prop(prop), [(0, 90), (1, 90)], at, a); q = m.matrix(0)[:3, :3] @ k[0]; s = 1 if q @ k[1] > 0 else -1; M.moves.append(Move('rotate', names, M._prop(prop), [(u, s * v) for u, v in zip(U, ang)], at, a))
rot = lambda p, a: A([p[0] * math.cos(a) - p[1] * math.sin(a), p[0] * math.sin(a) + p[1] * math.cos(a)])

def tyre(part, name, at, r, w, rim, n, out, hub='hub'): # a round tyre whose grooves, and a hub whose holes and bolts, are drawn on places that all wheels share. out: the side that one sees well (1 left, -1 right): there the tyre is rounder and the hub a dish
    o = part(name, 50); at = A(at); k, h = r - rim, w / 2; T = np.linspace(0, 2 * math.pi, n + 1); ring = lambda y, q, T=T: [at + [q * math.cos(a), y, q * math.sin(a)] for a in T]
    prof = [(h * .74, rim), (h * 1., rim + k * .42), (h * .95, rim + k * .80), (h * .70, r), (-h * .70, r), (-h * .98, rim + k * .62)]; long = (0, .07, .125, .17, .31, .38) # where each row lies in the drawing: the tread from .17 to .31
    grid(o, [ring(y * out, q) for y, q in prof], np.array([at + [0, y * out * .5, 0] for y, q in prof])[:, None] + np.array([[rim * .9 * math.cos(a), 0, rim * .9 * math.sin(a)] for a in T])[None], 'tyre', 'tread', lambda p, d, i, j: (long[i], .012 + .016 * (j % 2)), close=True)
    u = part(name + 'hub', 32); d = h * .74; f = rim * 1.004; uv = lambda p, d, i, j: (p[0] - at[0], p[2] - at[2]); G = np.array([ring(out * y, q) for y, q in ((d, f), (d - .022, rim * .86), (d - .022, .0))]); c = at - [0, out * h * 8, 0] # the flange slopes in to the wheel's flat middle
    grid(u, G[:2], c, 'hub', hub, uv, close=True); [u.tri(G[1:, :][[0, 0, 1], [m, m + 1, 0]], [[0, out, 0]] * 3, 'hub', hub, [uv(p, 0, 0, 0) for p in G[1:, :][[0, 0, 1], [m, m + 1, 0]]]) for m in range(n)]
    o.fan([at + [0, -out * h * .97, 0] + A([math.cos(a), 0, math.sin(a)]) * (rim + k * .62) for a in T[:-1]], 'rubber', [0, -out, 0]) # the side towards the leg is flat: nobody sees more than its edge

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
            if np.linalg.norm(np.cross(u[0][1] - u[0][0], u[0][2] - u[0][0])) < 1e-8: continue
            if np.cross(u[0][1] - u[0][0], u[0][2] - u[0][0]) @ np.cross(P[1] - P[0], P[2] - P[0]) < 0: u = tuple(v[::-1] if isinstance(v, np.ndarray) and len(v) == 3 else v for v in u) # it keeps its front side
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
def bay(part, L, ceiling, name, lean=.94, by=.010): # a dark hollow whose walls begin behind the edge of the skin: L: outline on the skin, seen as (x, y)
    L = A(L); G = grow(L[:, :2], by); well(part, [(x, y, z + .008) for (x, y), z in zip(G, L[:, 2])], ceiling, name, lean)

# ==== main legs. The leg turns in the wing; its big plate has a hinge of its own on the wing and is pushed by the leg; the belly door is shut again when the wheels are down
FOLD = 98; AX = A([10.78, 2.22, .32]); PIV = A([10.79, 2.26, 1.30]); HOLE = [(10.49, 2.333), (11.02, 2.333), (11.02, 2.064), (11.035, 1.56), (11.105, 1.42), (11.105, 1.362), (10.665, 1.362), (10.655, 1.50), (10.464, 1.70), (10.486, 2.064)]
def main(M, B, out):
    part = M.part
    for sd in (1, -1):
        n = 'LR'[sd < 0]; q = lambda p: side(p, sd); g = 1 if sd > 0 else 2
        for y, o in ((2.42, 1), (2.02, -1)): tyre(part, f'wheel{n}{"o" if o > 0 else "i"}', AX * [1, 0, 1] + [0, y * sd, 0], .32, .185, .2016, 30 if o > 0 else 24, o * sd)
        o = part('gear' + n, 35); c = lambda z, y=2.22: q((10.79 - .010 * (1.17 - z) / .86, y, z)); K = lambda z0, z1, r, mat='leg', k=9, caps=True: tube(o, [c(z0), c(z1)], r, mat, k, caps)
        tube(o, [q(PIV - X * .20), q(PIV + X * .20)], .045, 'leg', 8); K(1.31, 1.17, .085, caps=False); K(1.175, 1.12, .092, 'dull'); K(1.12, .90, .074, caps=False); K(.905, .875, .080, 'steel'); K(.88, .665, .066, 'oleo', caps=False); K(.675, .625, .072, 'dull'); K(.63, .43, .062, caps=False); K(.44, .23, .072) # collar, barrel, bright cylinder, its nut, the lower barrel and the block that holds the axle
        tube(o, [q((AX[0], 2.335, AX[2])), q((AX[0], 2.105, AX[2]))], .062, 'leg', 8, False)
        for y in (2.345, 2.095): tube(o, [q((AX[0], y - .018, AX[2])), q((AX[0], y + .018, AX[2]))], .115, 'dull', 10) # the brakes
        links(o, c(.68) + X * .06, c(.36) + X * .06, (.16, 0, 0), .05, .014); hose(o, [c(1.12) + q((.085, .02, 0)), c(.85) + q((.095, .03, 0)), c(.62) + q((.09, .05, 0)), c(.42) + q((.10, .06, 0))], .009); hose(o, [c(1.10) - q((.085, .03, 0)), c(.80) - q((.082, .03, 0)), c(.50) - q((.08, .05, 0))], .009)
        M.slide(f'(gear{n}$|wheel{n})', f'gear/{g}', [(0, -.17 * sd), (.4, 0), (1, 0)], Y) # near the end of the way in the whole leg moves inwards, so that the wheels lie inside the skin
        leg = M.turn(f'(gear{n}$|wheel{n})', f'gear/{g}', [(0, FOLD), (1, 0)], q(PIV - X), q(PIV + X), q(AX), (0, -sd, 0))
        for i, dx in enumerate((-.09, .09)): telescope(M, f'gearstay{i}{n}', q((10.79 + dx, 1.60, 1.24)), q((10.79 + dx * .55, 2.15, 1.05)), leg, .019, .013, 7)
        hole = pierce(part, 'wings', WING, HOLE, -1, sd, 'geardoorP' + n); lining(part, 'geardoorP' + n, f'geardoorP{n}in', .018, 'zinc', 'pale'); bay(part, hole, lambda x, y: WING.z(x, abs(y), 1) - .05, 'legwell' + n, .97)
        h = WING.on(10.75, 2.333, -1)[0]; a0, a1 = 180., math.degrees(math.atan2(.32 - 1.165, 2.742 - 2.333)); M.turn('geardoorP' + n, f'gear/{g}', [(0, 0), (1, 180 + a1)], q((10.4, h[1], h[2])), q((11.1, h[1], h[2])), q((10.75, 1.5, 1.2)), -Z)
        L = out['mainbay'][sd]; bay(part, L, 1.63, 'mainwell' + n, .96, .002); lining(part, 'geardoorB' + n, f'geardoorB{n}in', .022, 'zinc', 'rubber'); y = min(abs(p[1]) for p in L); z = [min((p for p in L if abs(p[0] - x) < .02), key=lambda p: abs(p[1]))[2] for x in (10.42, 11.14)]; M.turn('geardoorB' + n, f'gear/{g}', [(0, 0), (.16, 86), (.84, 86), (1, 0)], q((10.42, y, z[0])), q((11.14, y, z[1])), q((10.8, 1.3, 1.0)), -Z)

def ribs(part, B, NF): # what one sees on the inside of the two front doors: three stiff bars across
    for sd in (1, -1):
        o = part('geardoorF' + 'LR'[sd < 0] + 'in'); q = lambda x, y, h: side(B.P(x, B.under(x, y)) + B.N(x, B.under(x, y)) * -h, sd)
        for x in (NF[0] + .09, (NF[0] + NF[1]) / 2, NF[1] - .09):
            G = [[q(x + dx, y, h) for y in (.03, NF[2] - .035)] for dx, h in ((-.020, .012), (-.012, .032), (.012, .032), (.020, .012))]
            for a, b in zip(G, G[1:]): o.quad([a[0], a[1], b[1], b[0]], None, 'zinc', out=Z)

# ==== nose leg: folds forwards. Two doors at the sides in front; behind the leg an upper plate on the skin and a lower one on the torque link, which shut the slot
LAMPF = (3.140, -.185, .722); OPENL = A([3.500, .665]), A([3.726, .439]) # the taxi lamp beside the leg; where the lower plate stands when the wheels are down: 8 cm before the lower end of the upper one, slanting (N34PC, LXS)
NX = A([3.39, 0, .18]); NP = A([3.235, 0, 1.36]); UP = 103.
NF = (1.80, 2.45, .272); NS = (2.45, 2.77, 3.42, .175, .125) # front doors: x from, to, their hinges' distance from the middle (corners measured in two photos); the slot behind: x of the lower plate, of the upper one, half its width at its front and at its rear end
def nose(M, B, out): # every height and width of the leg read off three photos (an LXS and an LX from the left, a 2000 from the right)
    part = M.part; o = part('gearF', 35); a, b = A([3.275, 0, 1.17]), A([3.340, 0, .30]); at = lambda z: a + (b - a) * (a[2] - z) / (a[2] - b[2])
    for y, s in ((.12, 1), (-.12, -1)): tyre(part, 'wheelF' + 'LR'[s < 0], NX + [0, y, 0], .18, .135, .100, 24, s, 'hubn')
    K = lambda z0, z1, r0, r1=None, mat='leg', k=10, caps=False: tube(o, [at(z0), at(z1)], [r0, r1 or r0], mat, k, caps)
    tube(o, [NP - Y * .15, NP + Y * .15], .035, 'leg', 8); K(1.38, 1.14, .098, caps=True); K(1.14, .885, .098, .072); K(.888, .60, .064); K(.748, .706, .078, caps=True); K(.628, .596, .064, caps=True, k=10); K(.60, .43, .040, mat='oleo', k=10); K(.447, .398, .052, caps=True, k=10); K(.40, .25, .037, .031, k=9); tube(o, [at(.25), NX], [.033, .038], 'leg', 9); tube(o, [NX - Y * .09, NX + Y * .09], .026, 'steel', 7, False) # one silver-grey casting, only the sliding part is bright
    for s in (1, -1): # the cast head: a web on both sides from the lug of the stay up to its broad top
        slab(o, [(at(z)[0] - .016, y * s, z) for y, z in ((.068, .915), (.085, .985), (.118, 1.070), (.170, 1.165), (.170, 1.200), (.090, 1.235))], .032, -X, 'leg')
        tube(o, [(3.125, .072 * s, .812), (3.475, .072 * s, .808)], .021, 'chrome', 7); tube(o, [(3.21, .072 * s, .8115), (3.39, .072 * s, .809)], .029, 'leg', 7) # the steering jack of this side
        tube(o, [at(.725) + Y * .05 * s, at(.725) + Y * .150 * s], [.030, .020], 'leg', 6); tube(o, [at(.424) + Y * .035 * s, at(.424) + Y * .098 * s], .017, 'leg', 6)
        box(o, NX + [-.052, .030 * s, -.012], .030, .007, .026, 'steel', skip='+x') # the two lugs for the tow bar in front of the axle
    tube(o, [(3.165, -.10, .775), (3.165, .10, .775)], .023, 'leg', 7); tube(o, [at(.918), (3.150, 0, .918)], [.044, .034], 'leg', 7); box(o, at(.332) - X * .036, .004, .027, .020, 'amber', skip='+x') # the jack across the front, the lug of the stay, a yellow plate
    links(o, at(.648) + X * .040, at(.415) + X * .030, (.170, 0, .0045), .050, .013); hose(o, [at(1.08) + [.095, .03, 0], at(.84) + [.105, .045, 0], at(.60) + [.080, .04, 0], at(.36) + [.050, .02, 0]], .008); hose(o, [at(1.00) + [.085, -.035, 0], at(.78) + [.095, -.05, 0], at(.52) + [.060, -.03, 0]], .006)
    l = part('gearFlamp', 30); q = A(LAMPF); lathe(l, [(-.028, .056), (.0, .060), (.070, .045), (.085, .004)], q, X, 10, 'leg'); disc(l, q - X * .0285, .057, -X, 'brass', 12, r0=.046); M_ = [q - X * .029 + (Y * math.cos(t) + Z * math.sin(t)) * .047 for t in np.linspace(0, 2 * math.pi, 13)]; [l.tri([q - X * .027, u, v], None, 'lamp', 'lampface', [(0, 0)] + [((p - q)[1], (p - q)[2]) for p in (u, v)], out=-X) for u, v in zip(M_, M_[1:])]; tube(l, [q + [.055, .02, 0], at(.722) - Y * .05], .018, 'leg', 6, False)
    leg = M.turn('(gearF|wheelF)', 'gear/0', [(0, UP), (1, 0)], NP - Y, NP + Y, NX, -X)
    top = A([2.80, 0, 1.262]); telescope(M, 'gearstayF', top, (3.158, 0, .918), leg, .026, .019, 9); f = part('gearstayF')
    for s in (1, -1): tube(f, [top + [.045, 0, -.043], top + Y * .060 * s, top + Y * .172 * s], [.022, .020, .018], 'leg', 6, False) # one thick bright stay; its fork reaches both walls of the hollow and turns with it
    P = lambda x, y: B.P(x, B.under(x, abs(y))) * [1, np.sign(y) or 1, 1]; (f0, f1, fw), (s0, s1, s2, sw, sr) = NF, NS
    L = [P(x, y) for x, y in dense([(f0, fw), (f1, fw), (f1, sw), (s1, sw), (s2, sr), (s2, -sr), (s1, -sw), (f1, -sw), (f1, -fw), (f0, -fw)], .17)]; bay(part, L, lambda x, y: 1.78 if x < 2.47 else 1.62, 'nosewell', 1.)
    for sd in (1, -1): n = 'LR'[sd < 0]; lining(part, 'geardoorF' + n, f'geardoorF{n}in', .012, 'zinc', 'pale'); h = [side(P(x, fw), sd) for x in (f0, f1)]; e = P(2.12, fw) - P(2.12, 0.); up = 93 - math.degrees(math.atan2(e[2], e[1])); M.turn('geardoorF' + n, 'gear/0', [(0, 0), (.3, up), (1, up)], h[0], h[1], (2.1, 0, 1.2), -Z)
    ribs(part, B, NF)
    lining(part, 'geardoorNU', 'geardoorNUin', .018, 'pale', 'pale'); lining(part, 'geardoorNL', 'geardoorNLin', .018, 'pale', 'pale') # these two are light grey inside (LXS), the doors dark
    h = P(s2, 0.); M.turn('geardoorNU', 'gear/0', [(0, 0), (1, 123)], h - Y, h + Y, P(s1, 0.), -Z)
    # the lower plate rides on the torque link: worked out in the leg's own axes, then turned with the leg
    xz = lambda p: A([p[0], p[2]]); C = xz(NP); a0, b0 = xz(P(s1, 0.)), xz(P(s0, 0.)); a1, b1 = OPENL; an = lambda v: math.degrees(math.atan2(v[1], v[0])) % 360; U = np.linspace(0, 1, 11); psi = lambda u: math.radians(-UP * (1 - u)); r0 = C + rot(a0 - C, math.radians(UP)); t0, t1 = an(b0 - a0) + UP, an(b1 - a1); G = [C + rot(r0 + (a1 - r0) * u - C, psi(u)) for u in U]; W_ = [t0 + (t1 - t0) * u + math.degrees(psi(u)) - an(b0 - a0) for u in U]
    planar(M, 'geardoorNL', 'gear/0', U, W_, (a0[0], 0, a0[1]), [g - a0 for g in G], 'y')
