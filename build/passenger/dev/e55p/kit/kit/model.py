# model.py: the whole aircraft: its parts, its movements, the places in its picture and the files for the pipeline.
import os, re, json, math, numpy as np
from core import *
from skin import RAMPS
COLOURS = dict(white=(.95, .95, .945), glass=(.12, .14, .17), lining=(.77, .745, .70), rim=(.55, .55, .54), step=(.33, .34, .36), steel=(.72, .73, .75), chrome=(.84, .85, .87), tyre=(.115, .115, .12), hub=(.74, .75, .76), leg=(.80, .81, .81), oleo=(.86, .87, .89), bay=(.40, .42, .40), dark=(.12, .12, .13), duct=(.36, .37, .39), metal=(.74, .76, .79), dull=(.50, .49, .47), rubber=(.10, .10, .10), hose=(.17, .17, .17), probe=(.40, .37, .33), lens=(.42, .44, .45), lamp=(.93, .90, .80), red=(.72, .10, .08), green=(.10, .55, .30), amber=(.80, .62, .25), pale=(.83, .835, .83), handle=(.45, .46, .47))
W, H = 2048, 1024
TO_FG = A([1, -1, 1]) # x back, y right, z up

class Move:
    def __init__(s, kind, parts, prop, table, at=(0, 0, 0), axis=(1, 0, 0)): s.kind, s.parts, s.prop, s.table, s.at, s.axis = kind, parts, prop, [(float(a), float(b)) for a, b in table], A(at), unit(A(axis))
    def matrix(s, u): # in the kit's axes
        v = float(np.interp(u, *zip(*s.table))); M = np.eye(4)
        if s.kind == 'translate': M[:3, 3] = s.axis * v; return M
        a, k = math.radians(v), s.axis * TO_FG; K = np.array([[0, -k[2], k[1]], [k[2], 0, -k[0]], [-k[1], k[0], 0]]); R = np.eye(3) + math.sin(a) * K + (1 - math.cos(a)) * K @ K; D = np.diag(TO_FG); M[:3, :3] = D @ R @ D; M[:3, 3] = s.at - M[:3, :3] @ s.at; return M
class Model:
    """M = Model('e55p'); M.part('wings') gives a part, M.turn(...) and M.slide(...) make it move, M.write() makes the files.
    Names: 'doorL1...' belongs to that door, 'gear...' and 'wheel...' go away with the gear, 'geardoor...' are its doors and stay to be seen; all else is the body"""
    def __init__(s, type_, colours=None): s.shear = {}; s.type, s.part, s.moves, s.info, s.colours, s.px, s.placed = type_, Parts(), [], {}, {**COLOURS, **(colours or {})}, {}, {}
    # ---- movements: `table` is [(0,degrees),...,(1,degrees)] over the way of the door (0 shut, 1 open: 'door/L1') or of the leg (0 up, 1 down: 'gear/0', 'gear/1', 'gear/2'). Parts are made as they are with doors shut and gear down. The movement that is written first is the outermost
    def _prop(s, p): return p if '[' in p or not p.startswith('gear/') else 'gear/gear[%s]/position-norm' % p.split('/')[1]
    def turn(s, parts, prop, table, a, b, tip=None, to=None):
        """turns the parts (a pattern for their names) round the line from a to b. tip and to: a place on the part and the direction in which it sets off: then positive degrees go there, on both sides of the aircraft"""
        ax = unit(A(b) - a)
        if tip is not None and np.cross(ax * TO_FG, (A(tip) - a) * TO_FG) @ (A(to) * TO_FG) < 0: ax = -ax
        m = Move('rotate', parts, s._prop(prop), table, a, ax); s.moves.append(m); return m
    def slide(s, parts, prop, table, axis): m = Move('translate', parts, s._prop(prop), table, (0, 0, 0), axis); s.moves.append(m); return m
    def matrix(s, name, state): # state: {'door': .., 'gear': 1 down} or single ones like {'door/L1': 1}
        M = np.eye(4)
        for m in s.moves:
            if re.match(m.parts, name):
                k = m.prop.replace('gear/gear[', 'gear/').replace(']/position-norm', ''); u = state.get(k, state.get(k.split('/')[0], 1 if k.startswith('gear') else 0)); M = M @ m.matrix(u)
        return M
    def back(s, name, P, **state): # a place on the open door -> where it is while the door is shut, for steps that are easier to draw open: M.back('doorL1', P, door=1)
        q = np.linalg.inv(s.matrix(name, state)); P = A(P); return P @ q[:3, :3].T + q[:3, 3]
    def posed(s, only='.', **state): # all triangles as they stand: [(name, points, directions, colour)]
        o = []
        for n, p in s.part.items():
            if not re.search(only, n) or not p.T: continue
            M = s.matrix(n, state); I = np.allclose(M, np.eye(4)); o += [(n, t[0] if I else t[0] @ M[:3, :3].T + M[:3, 3], None if t[1] is None else t[1] if I else t[1] @ M[:3, :3].T, t[2] if not t[3] or t[3][0] != '~' else t[3][1:]) for t in p.T]
        return o
    # ---- the picture
    def place(s, name, px=None, box=None, shear=None): # px: pixels a metre (one number, or along and across); box: (a0,a1,b0,b1) metres that it must have at least; shear: see sheared() in core.py: a swept wing leans back until its hinge lines run along the rows of the picture. They stay sharp then, and the place needs less room. The bends must be at ribs that the net has
        if shear: s.shear[name] = shear
        if px: s.px[name] = px
        if box: s.placed[name] = box
    def layout(s, body=None, margin=4):
        """Every place gets its own part of the picture, as large as fits. The body goes over the full width. M.place(name, px) asks for more or fewer pixels a metre than others get"""
        box = dict(s.placed)
        for p in s.part.values():
            for t in p.T:
                if t[3] and t[3][0] != '~': q = sheared(s.shear.get(t[3]), t[4]); b = box.get(t[3]); lo, hi = q.min(0), q.max(0); box[t[3]] = (lo[0], hi[0], lo[1], hi[1]) if b is None else (min(b[0], lo[0]), max(b[1], hi[0]), min(b[2], lo[1]), max(b[3], hi[1]))
        main = [n for n in box if re.match('body[LR]$', n)]; rest = [n for n in box if n not in main]; kx = (W - 2 * margin - 2) / max(box[n][1] - box[n][0] for n in main) if main else 100; REF = [('body', 1), ('fin|bullet|dorsal|root', .8), ('eng|pod|nac', .8), ('winglet|tip|vent', .62), ('tail', .5), ('wing', .46), ('', .55)]
        def want(n, k): p = s.px.get(n) or s.px.get(re.sub('[LR]?[io]?$', '', n)); p = (p, p) if np.isscalar(p) else p; w = next(w for r, w in REF if re.match(r, n)); return p or (kx * w * k,) * 2
        def pack(k, ky):
            R = []; pos = {}
            for n in main: b = box[n]; R.append((n, W, int(math.ceil((b[3] - b[2]) * ky)) + 2 * margin, kx, ky))
            for n in rest: b = box[n]; a, c = want(n, k); R.append((n, int(math.ceil((b[1] - b[0]) * a)) + 2 * margin, int(math.ceil((b[3] - b[2]) * c)) + 2 * margin, a, c))
            R.append(('~', 4 * 40 + 8, 72, 0, 0)); sky = np.zeros(W, int); R.sort(key=lambda r: (r[0] not in main, -r[2], -r[1]))
            for n, w, h, a, c in R:
                if w > W: return None
                best = min(((int(sky[x:x + w].max()), x) for x in range(0, W - w + 1, 4)), default=None)
                if best is None or best[0] + h > H - 18: return None
                y, x = best; sky[x:x + w] = y + h; pos[n] = (x + margin, y + margin, a, c)
            return pos
        lo, hi, got = .2, 3., None
        for ky in ([body] if body else [kx, .9 * kx, .8 * kx, .7 * kx, .62 * kx]): # the body's height gives way before the wings get less than their share
            if pack(.92, ky): got = ky; break
        got = got or body or .55 * kx # a number that was asked for holds, and the others share what is left
        for _ in range(18): k = (lo + hi) / 2; lo, hi = (k, hi) if pack(k, got) else (lo, k)
        P = pack(lo, got); assert P, 'the places do not fit: give some fewer pixels with M.place(name, px)'
        s.sheet = {n: dict(x=P[n][0], y=P[n][1], ka=P[n][2], kb=P[n][3], a0=box[n][0], a1=box[n][1], b0=box[n][2], b1=box[n][3], **({'shear': s.shear[n]} if n in s.shear else {})) for n in box}; x, y = P['~'][:2]
        for i, r in enumerate(RAMPS): s.sheet['~' + r] = dict(x=x + 42 * i, y=y, ka=32., kb=32., a0=0., a1=1., b0=-1., b1=1.)
        print('picture: body %.0f x %.0f px/m, others x %.2f:' % (kx, got, lo), ', '.join('%s %.0f' % (n, q['ka']) for n, q in sorted(s.sheet.items()) if n[0] != '~' and n not in main)); return s.sheet
    def pixel(s, place, Q): # metres in a place -> pixels of the 2048 x 1024 picture, from the upper left
        q = s.sheet[place]; Q = sheared(q.get('shear'), Q); return np.stack([q['x'] + (Q[..., 0] - q['a0']) * q['ka'], q['y'] + (q['b1'] - Q[..., 1]) * q['kb']], -1)
    # ---- the files
    def write(s, root):
        """xml/<type>.ac, .xml and _n.npz in the folder above the kit, and dev/<type>/shape.json"""
        if not hasattr(s, 'sheet'): s.layout()
        T, mats = s.type, list(s.colours); os.makedirs(root + '/xml', exist_ok=True); OB = {}; NP, NN = [], []
        for n, p in s.part.items():
            for q, N, mat, place, Q in p.T:
                look = place and place[0] == '~'; key = n + ('' if place and not look else '~m' if look else '~c'); o = OB.setdefault(key, dict(tex=T + '.png' if place and not look else T + 'm.png' if look else '', cr=p.crease, V=[], at={}, F=[])); ids = []
                for v in q:
                    k = tuple(round(float(c), 5) for c in v)
                    if k not in o['at']: o['at'][k] = len(o['V']); o['V'].append(k)
                    ids.append(o['at'][k])
                if len(set(ids)) < 3: continue
                U = [(0, 0)] * 3 if not place else [(u / W, 1 - v / H) for u, v in s.pixel(place, Q)]; o['F'].append((mats.index(mat), [(i, *u) for i, u in zip(ids, U)]))
                if N is not None and (place or mat == 'gap' or n.startswith(('room', 'bay', 'nosewell'))): NP += list(q); NN += list(N) # the dark pieces in a gap too: their direction was lost without a word
        names = {}; f = open(f'{root}/xml/{T}.ac', 'w'); f.write('AC3Db\n')
        for m in mats: f.write('MATERIAL "%s" rgb %.3f %.3f %.3f  amb 1 1 1  emis 0 0 0  spec 0.2 0.2 0.2  shi 10  trans 0\n' % (m, *s.colours[m]))
        f.write('OBJECT world\nkids %d\n' % len(OB))
        for n, o in OB.items():
            ac = n.replace('~m', '_m').replace('~c', '_c'); names.setdefault(n.split('~')[0], []).append(ac)
            f.write('OBJECT poly\nname "%s"\n' % ac + ('texture "%s"\n' % o['tex'] if o['tex'] else '') + 'crease %.1f\nnumvert %d\n' % (o['cr'], len(o['V']))); f.writelines('%.5f %.5f %.5f\n' % (x, z, y) for x, y, z in o['V']); f.write('numsurf %d\n' % len(o['F']))
            for m, r in o['F']: f.write('SURF 0x10\nmat %d\nrefs 3\n' % m); f.writelines('%d %.6f %.6f\n' % q for q in r)
            f.write('kids 0\n')
        f.close(); an = []
        for m in s.moves:
            who = [a for n in names if re.match(m.parts, n) for a in names[n]]; c, a = m.at * TO_FG, m.axis * TO_FG
            if not who: print('NOTHING MOVES WITH', m.parts, m.prop); continue
            an.append('<animation><type>%s</type>' % m.kind + ''.join('<object-name>%s</object-name>' % n for n in who) + '<property>%s</property><interpolation>' % m.prop + ''.join('<entry><ind>%g</ind><dep>%g</dep></entry>' % e for e in m.table) + '</interpolation><center><x-m>%.4f</x-m><y-m>%.4f</y-m><z-m>%.4f</z-m></center><axis><x>%.5f</x><y>%.5f</y><z>%.5f</z></axis></animation>' % (*c, *a))
        open(f'{root}/xml/{T}.xml', 'w').write('<?xml version="1.0"?>\n<PropertyList>\n' + '\n'.join(an) + '\n</PropertyList>\n'); np.savez_compressed(f'{root}/xml/{T}_n.npz', p=A(NP) * TO_FG, n=A(NN) * TO_FG)
        os.makedirs(f'{root}/dev/{T}', exist_ok=True); json.dump(dict(sheet=s.sheet, **s.info), open(f'{root}/dev/{T}/shape.json', 'w'), default=lambda v: v.tolist() if hasattr(v, 'tolist') else str(v)); s.count()
    def count(s):
        n = {k: len(p.T) for k, p in s.part.items()}; G = sum(v for k, v in n.items() if re.match('gear|wheel', k)); P = np.concatenate([p.points() for p in s.part.values() if p.T]); print('triangles', sum(n.values()), 'of which gear', G, '| length %.3f width %.3f height %.3f lowest %.3f' % (*np.ptp(P, 0)[[0, 1]], P[:, 2].max(), P[:, 2].min())); print('  ', ', '.join('%s %d' % q for q in sorted(n.items(), key=lambda q: -q[1]))); return n
    def config(s, root, doors, real, name=None, halfwidth=None, glass=6, **more):
        """cfg/<type>.json and the entry in doorspec.json. doors: {'L1':('stairs',7), 'C1':('cargo',5)}: kind (stairs, swing, cargo) and seconds; further values: deep (metres of the room behind it), room=0, own=['postA','net']: parts doorL1postA.. that move on the door by themselves (M.turn on 'door/L1', shut to open). real: (length, span)"""
        T = s.type; ramp = s.sheet['~glass']; ch = lambda d: d[0] if d[0] in 'LRC' else 'C'
        c = dict(bodies=[dict(file=f'xml/{T}.ac', xml=[f'xml/{T}.xml'])], main=[f'{T}.png'], normals=f'xml/{T}_n.npz', places=1, real=list(real), textures={f'{T}.png': None, f'{T}m.png': f'{root}/dev/{T}/{T}m.png'},
            doors={d: dict(parts='^door%s(?![0-9])' % d, kind=v[0], ch=ch(d), xml=['^door/%s$' % d, 1], **(v[2] if len(v) > 2 else {})) for d, v in doors.items()}, drop='^$', metal='$^', glass='$^', dark='$^', keep='^fuselageskin', gear='(?i)^(gear|wheel)', showUp='(?i)geardoor', fine='.', always='^(duct|disc|pipe|nozzle|mixer|cone|spinner|sduct)', holes=1,
            halfwidth=halfwidth or 1.5, farglass=dict(within=glass, pic='^%sm\\.png$' % T, box=[(ramp['x'] - 1) / W, 1 - (ramp['y'] + 65) / H, (ramp['x'] + 33) / W, 1.01 - ramp['y'] / H]), liveries=dict(Default=dict(paint=f'{root}/dev/{T}/{T}.png')))
        for d in list(doors):
            for k_ in c['doors'][d].pop('own', []): c['doors'][f'{d} {k_}'] = dict(parts=f'^door{d}{k_}', kind=c['doors'][d]['kind'], ch=ch(d), room=0, of=d)
        c.update(more); os.makedirs(root + '/cfg', exist_ok=True); json.dump(c, open(f'{root}/cfg/{T}.json', 'w'), indent=1); S = json.load(open(root + '/doorspec.json')); k = {'way': 'keep'}; kinds = {}
        for d, v in doors.items(): kinds.setdefault(v[0], {**k, 'secs': v[1]})
        S['types'][T] = dict(all=kinds, doors={d: {**k, 'secs': v[1]} for d, v in doors.items()}); json.dump(S, open(root + '/doorspec.json', 'w'), indent=1)
