# dossier.py: reads the measures of a type (dev/<type>/measures.json, its dossier) as tables. The dossiers were made at different times and the names of their columns differ: this knows them.
# D = Dossier('f2th') or Dossier(file); D('overall.length') one measure; D.rows('wing.points', 'y', 'x_front') a table with these columns; D.note('body.stations') the remark beside it. belly(D): the fairing under the wing.
import sys, os, json, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
DEV = os.path.dirname(os.path.abspath(__file__)) + '/../dev'
NAMES = dict(z_low=('z_bottom_body_only', 'z_bottom_body', 'z_bottom'), up=('power_above_widest',), low=('power_below_widest', 'power_below'), hw=('half_width', 'radius'), hh=('half_height', 'radius'), y=('y', 'y_middle'), z=('z', 'z_middle'), edge=('z_upper_edge', 'z_where_it_leaves_the_body'), t=('thickness_share',))
class Dossier:
    def __init__(s, t): s.file = t if t.endswith('.json') else f'{DEV}/{t}/measures.json'; s.d = json.load(open(s.file)); s.type = os.path.basename(os.path.dirname(os.path.abspath(s.file)))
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
def belly(D): # the rows and the section for Fairing, or None
    R = D.rows('body.belly_fairing.side', 'x', 'z_bottom', 'edge', 'half_width'); S = D.rows('body.belly_fairing.section_at_the_wing', 'y', 'z')[::-1]; R = [r for r in R if r[3] > .02 and r[2] > r[1] + .03]
    if not R or not S: return None
    w, a, b = max(p[0] for p in S), S[0][1], S[-1][1]; return dict(rows=R, form=[(y / w, (z - a) / (b - a)) for y, z in S])
