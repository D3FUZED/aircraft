# dossier.py: reads a type's dossier (jets/<type>/measures.json) and turns its tables into the first form of the kit: body, fairing, wing with winglet, tail, pods, windows. The dossiers were written by different hands: the names of their columns differ, this knows them all.
# In Python: D = Dossier('e55p'); D('overall.length'); D.rows('wing.points', 'y', 'x_front'); body(D), wing(D), tail(D), fin(D), pods(D). As a program: dossier.py <type> [out.png] builds that first form, says how far length, span and height are off and draws it from five sides in plain grey.
# It is a beginning. Read LOOK.md and every "note" in measures.json as well: the forms between the numbers, and what makes the type itself, stand there in words.
import sys, os, json, math, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from core import *; from loft import *; from surface import *; from engine import pod
JETS = os.environ.get('JETS') or next((p for d in range(3, 7) for p in [os.path.join(os.path.abspath(__file__).rsplit('/', d)[0], 'jets')] if os.path.isdir(p)), '')
NAMES = dict(z_low=('z_bottom_body_only', 'z_bottom_of_round_body', 'z_bottom_body', 'z_bottom'), up=('power_above_widest', 'power_above'), low=('power_below_widest', 'power_below'), hw=('half_width', 'radius', 'radius_sideways'), hh=('half_height', 'radius', 'radius_up'), y=('y', 'y_middle'), z=('z', 'z_middle'), edge=('z_upper_edge', 'z_where_it_leaves_the_body'), t=('thickness_share',))

class Dossier:
    def __init__(s, t): s.file = t if t.endswith('.json') else f'{JETS}/{t}/measures.json'; s.d = json.load(open(s.file)); s.type = os.path.basename(os.path.dirname(os.path.abspath(s.file)))
    def raw(s, *paths): # the first of these that is there, such as 'gear.main' or 'landing_gear.main'
        for p in paths:
            v = s.d
            for k in p.split('.'): v = v.get(k) if isinstance(v, dict) else None
            if v is not None: return v
    def __call__(s, *paths): v = s.raw(*paths); return v['value'] if isinstance(v, dict) and 'value' in v else v # a single measure without its source
    def note(s, path): v = s.raw(path); return v.get('note') if isinstance(v, dict) else None
    def rows(s, paths, *cols): # a table as a list of tuples with these columns, whatever they are called in this dossier (see NAMES); lines without all of them are left out. Lists of points give x, y, z
        v = s.raw(*([paths] if isinstance(paths, str) else paths)); out = []
        if not isinstance(v, dict) or not {'points', 'value', 'rows'} & set(v) or 'rows' not in v and 'points' not in v and not isinstance(v['value'], list): return out
        if 'points' in v: R = [dict(zip('xyz', p)) for p in v['points']]
        elif isinstance(v.get('value'), list): R = [dict(zip(cols, p)) for p in v['value']]
        else: R = [r if isinstance(r, dict) else dict(zip(v['columns'], r)) for r in v['rows']]
        for r in R:
            for k, i in (('leading_edge', 'front'), ('trailing_edge', 'back')): r.update({f'{a}_{i}': q for a, q in zip('xyz', r[k])} if k in r else {})
            q = [next((r[n] for n in (c, *NAMES.get(c, ())) if r.get(n) is not None), None) for c in cols]
            if None not in q: out.append(tuple(q))
        return out

def round_box(n, k, top): return [(math.sin(t) ** (2 / n), k * (1 - math.cos(t) ** (2 / n))) for t in np.radians([0, 22, 38, 52, 66, 80, 90])] + [(top, 1)] # a fairing's section: a superellipse with power n up to the share k of its height, then a side that leans in
def belly(D): # the fairing under the wing, or None
    R = D.rows('body.belly_fairing.side', 'x', 'z_bottom', 'edge', 'half_width'); form = None
    if not R and D.raw('belly_fairing.lowest_line'):
        G = D.rows('belly_fairing.rings', 'x', 'half_width', 'z_widest', 'z_bottom', 'low'); w = [(g[0], g[1]) for g in G] or D('belly_fairing.half_width_at_wing_height')
        low, up, w = [table(q) for q in ([(p[0], p[2]) for p in D.rows('belly_fairing.lowest_line', 'x', 'y', 'z')], [(p[0], p[2]) for p in D.rows('belly_fairing.upper_line', 'x', 'y', 'z')], w)]
        x = sorted({q for q in (*w[0], *up[0]) if up[0][0] + .1 < q < up[0][-1] - .1}); R = [(q, *(float(np.interp(q, *k)) for k in (low, up, w))) for q in x]; form = [(0, 0), (.55, .004), (.72, .03), (.77, .12), (.80, .3), (.94, .5), (1, .66), (.985, .82), (.9, 1)]
        if G: n = np.median([g[4] for g in G]); k = np.median([(g[2] - g[3]) / (float(np.interp(g[0], *up)) - g[3]) for g in G]); form = round_box(n, k, .96)
    S = D.rows('body.belly_fairing.section_at_the_wing', 'y', 'z')
    if S: S = S[::-1]; w, a, b = max(p[0] for p in S), S[0][1], S[-1][1]; form = [(y / w, (z - a) / (b - a)) for y, z in S]
    elif not form and (P := D.rows('body.belly_fairing.side', 'low', 'z_widest', 'z_bottom', 'edge')): n = np.median([p[0] for p in P]); k = np.median([(p[1] - p[2]) / (p[3] - p[2]) for p in P]); form = round_box(n, k, .93)
    R = [r for r in R if r[3] > .02 and r[2] > r[1] + .03]
    return dict(rows=R, form=form) if R else None
def body(D, fairing=True, **k):
    """The Loft of the body. More keywords go to Loft and replace what comes from the dossier; fairing=False leaves the belly round"""
    S = D.rows(('body.stations', 'body.outline'), 'x', 'z_top', 'z_low', 'half_width'); C = D.rows('body.sections', 'x', 'z_widest', 'up', 'low'); w = D.rows(('body.stations', 'body.outline'), 'x', 'z_widest') or [(c[0], c[1]) for c in C]; x0, x1 = S[0][0], S[-1][0]
    if w[0][0] > x0 + 1e-6: w = [(x0, S[0][1]), *w]
    f = belly(D) if fairing else None; q = dict(top=[(r[0], r[1]) for r in S], bottom=[(r[0], r[2]) for r in S], half=[(r[0], r[3]) for r in S], widest=w, up=[(c[0], c[2]) for c in C], low=[(c[0], c[3]) for c in C], round0=True, fairing=Fairing(**f) if f else None); q.update(k); return Loft(**q)
def wing(D, winglet=True):
    """The Surface of the wing: the ribs of the dossier, and the winglet from its two edges. info: number of the first rib of the winglet"""
    W = D.rows(('wing.points', 'wing.stations'), 'y', 'x_front', 'z_front', 'x_back', 'z_back', 't'); R = [(xf, y, zf, xb, y, zb, t) for y, xf, zf, xb, zb, t in W]; n = len(R)
    if R[0][1] > .3: a, b = A(R[0]), A(next(r for r in R if r[1] > R[0][1] + .5)); R = [tuple(a - (b - a) * (a[1] - .3) / (b[1] - a[1])), *R] # its lines carried on to well inside the body
    F = D.rows(('wing.winglet.front_edge', 'wing.winglet.leading_edge'), 'x', 'y', 'z'); B = D.rows(('wing.winglet.back_edge', 'wing.winglet.trailing_edge'), 'x', 'y', 'z')
    if winglet and not F and (H := D.rows('wing.winglet.heights', 'y', 'z_on_ground')): F, B = [[(x, y, float(np.interp(y, *zip(*H)))) for x, y in D.rows(f'wing.winglet.{e}_edge', 'x', 'y')] for e in ('front', 'back')]
    if winglet and F and B: # both edges cut into the same number of steps along their length
        B = B[::-1] if B[0][2] > B[-1][2] else B; F, B = A(F), A(B); u = np.unique(np.r_[np.linspace(0, 1, 9), .12, .2]); at = lambda P: np.stack([np.interp(u, (d := np.r_[0, np.cumsum(np.linalg.norm(np.diff(P[:, 1:], axis=0), axis=1))]) / d[-1], P[:, k]) for k in range(3)], 1); f, b = at(F), at(B); t0 = R[-1][6]
        R = [r for r in R if r[1] < min(f[0][1], b[0][1]) - .02]; n = len(R); R += [(*p, *q, t0 + (.075 - t0) * k) for p, q, k in zip(f, b, u)]
    S = Surface(R); S.info = dict(winglet=n); return S
def tail(D): # the tailplane; its upper and lower line are given by its middle, corners at the tip come from the dossier's points
    t = D('tailplane.thickness_share') or .1; P = D.raw('tailplane.points')
    if P: N = {r[0]: r[1:] for r in D.rows('tailplane.points', 'place', 'x', 'y', 'z')}; g = lambda *w: next(A(v) for k, v in N.items() if all(q in k for q in w)); f0, b0 = g('front', 'root') if 'front root' in N else g('front', 'fin'), next(A(v) for k, v in N.items() if k in ('back root', 'back edge at the fin')); f1 = next(A(v) for k, v in N.items() if k in ('front tip', 'tip curve') or 'before the round corner' in k); b1 = next(A(v) for k, v in N.items() if 'back' in k and 'tip' in k)
    else: L, T = D.rows('tailplane.leading_edge', 'x', 'y', 'z'), D.rows('tailplane.trailing_edge', 'x', 'y', 'z'); f0, f1, b0, b1 = map(A, (L[0], L[-1], T[0], T[-1]))
    root = lambda a, b: a + (b - a) * ((.02 - a[1]) / (b[1] - a[1])); e = max(f1[1], b1[1]) # to the middle line, and both edges to the same place at the tip
    return Surface([(*root(f0, f1), *root(b0, b1), t), (*f1, *(b0 + (b1 - b0) * (f1[1] - b0[1]) / (b1[1] - b0[1])), t), ((k := b1 - f1)[0] * .45 + f1[0], e, f1[2] + k[2] * .45, *b1[[0]], e, b1[2], t)] if e > f1[1] + .02 else [(*root(f0, f1), *root(b0, b1), t), (*f1, *b1, t)])
def fin(D, foot=None): # up to where the front edge of the dossier ends; foot: height where it begins
    F, B = [D.rows(q, 'x', 'z') for q in (('fin.front_edge', 'fin.leading_edge'), ('fin.back_edge', 'fin.trailing_edge'))]; T = D.rows(('fin.thickness',), 'z', 'half_width') or [(z, w) for z, w in (D('fin.half_thickness') or [])]; B = sorted(B, key=lambda p: p[1]); F = [p for p in sorted(F, key=lambda p: p[1])]; keep = [F[0]]
    for p in F[1:]:
        if p[1] > keep[-1][1] + .02 and p[0] >= keep[-1][0] - 1e-9: keep.append(p)
    z1 = min(keep[-1][1], B[-1][1]); z0 = keep[0][1] if foot is None else foot; Z_ = np.unique(np.r_[z0, [p[1] for p in keep if z0 < p[1] < z1 - .06], z1]); ex = lambda P, z: float(np.interp(z, [p[1] for p in P], [p[0] for p in P])) if P[0][1] <= z <= P[-1][1] else float(np.polyval(np.polyfit([p[1] for p in P[-3:]], [p[0] for p in P[-3:]], 1), z)) if z > P[-1][1] else float(P[0][0] - (P[0][1] - z) * (P[1][0] - P[0][0]) / (P[1][1] - P[0][1]))
    return Surface([(ex(keep, z), 0, z, ex(B, z), 0, z, 2 * float(np.interp(z, *zip(*T))) / (ex(B, z) - ex(keep, z))) for z in Z_], up=Y)
def pods(D, **k): return pod(D.rows('engines.pod', 'x', 'hw', 'hh', 'y', 'z'), **k) # the outside of the left engine's cover
def windows(D, side='left'): # [(x, z)] of the middles of the cabin windows
    return D.rows((f'cabin_windows.{side}', 'cabin_windows.middles'), 'x', 'z')

if __name__ == '__main__':
    from model import Model; from skin import Skin; import look
    T = sys.argv[1]; D = Dossier(T); M = Model(T); B, W, H, F, E = body(D), wing(D), tail(D), fin(D), pods(D); S = Skin(B); S.root(W); S.build(M.part)
    for sd in (1, -1): W.build(M.part, 'wings', ('w', 'w'), sd, body=B); H.build(M.part, 'tailplane', ('t', 't'), sd); E.shell(M.part('pods', 40)) if sd > 0 else M.part('pods').T.extend([(side(p, -1)[::-1], None, 'white', None, None) for p, *_ in list(M.part['pods'].T)])
    F.build(M.part, 'fin', ('f', 'f'), 1, tip='flat'); P = np.concatenate([p.points() for p in M.part.values()]); g = lambda k: D('overall.' + k)
    for n, v, w in (('length', np.ptp(P[:, 0]), g('length')), ('span', np.ptp(P[:, 1]), g('span') or g('span_with_winglets')), ('height', P[:, 2].max(), g('height'))): print('%-7s %.3f   dossier %.3f   %+.1f %%' % (n, v, w, (v / w - 1) * 100), '(without the bullet or cap on the fin)' * (n == 'height'))
    if len(sys.argv) > 2: look.sheet([look.picture(M, look.around(M, k), clay=True) for k in ('left', 'top', 'front', '3/4', 'below', 'above')], sys.argv[2], 2)
