# lamps.py [more lights.json ...]: the lamps into ../p4/lights.json, and the rows for engines.json, wings.json and windows.json into game.json, all from the numbers of shape.py
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from shape import *; from ingame import *; import engine
def page():
    G = Page(M); tip = WING.P(WING.at(0, TIPLAMP), .01, 1)
    G.lamp('beacon', (14.3, 0, CAP.z_top(14.3) + .045), (0, 0, 1), 98, 'red'); G.lamp('beacon', (7.29, 0, B.z_low(7.29) - .045), (0, 0, -1), 98, 'red') # on the cap and under the belly
    G.lamp('nav', tip, (-.64, .77, 0), 62, ('green', 'red'), True); G.lamp('strobe', tip + [.10, .06, 0], (-.6, .8, 0), 112, 'white', True) # both under the clear piece in the front edge, just inside the winglet
    b_ = (BOOM[2] + .034, BOOM[0], BOOM[3]); G.lamp('nav', b_, (1, .12, .05), 72, 'white', True) # the white ones look back from where the ailerons end
    for i, (x, y) in enumerate(LAMPS): G.lamp('landing' if i else 'taxi', B.P(x, B.under(x, y)), (-1, .10 if i else 0, -.08), 24 if i else 34, 'warm', True) # behind the four windows under the front of the belly: the outer ones are the bright landing lamps (54121325066). There is none between the doors of the nose wheel
    G.lamp('wing', (5.35, .86, 1.45), (.72, .68, -.12), 45, 'warm', True); G.lamp('logo', (14.6, 1.0, 4.83), (-.1, -.55, -.8), 50, 'warm', True); [l.update(s=.35) for l in G.L if l['k'] == 'logo'] # weak ones: the fin is small and they are close to it
    return G
if __name__ == '__main__':
    G = page()
    for f in sys.argv[1:] or [ROOT + '/../p4/lights.json']: G.lamps(f, T, 2.9); J = json.load(open(f)); J['types'][T]['fin'].append(2.7); json.dump(J, open(f, 'w'), separators=(',', ':'), ensure_ascii=False) # where the fin stands on the body, measured: without that the two lamps under the tailplane light the body too
    share = lambda x, y, t: (lambda q: q[1])(WING.place(x, y)); inner, outer = (1.07, 2.745), (3.055, 5.303) # as far as the dark gaps
    rows = dict(engines=engine.facts([E[-1]], G.mid, None), wings=dict(flaps=[G.flaps(WING, *inner, share(8.63, 1.9, 1), share(8.48, 1.9, -1), 35), G.flaps(WING, *outer, share(9.0, 4.18, 1), share(8.89, 4.18, -1), 35)], spoilers=[G.spoilers(WING, 3.38, 5.27, share(8.70, 4.32, 1), 1, 50)]), windows={'y': 0, 'round': 3.3, **G.windows([x for x, z in WINS[1]], [x for x, z in WINS[-1]], 2.175, WH, WW), 'y': 2.21, 'k': .0235}) # the row of windows rises towards the tail: 2.13 m high at the first, 2.22 at the last. round: a rectangle of .304 by .336 with corners of .108 fills 90 % of its box
    rows['engines']['fan']['dome'] = 6 # the spinner is a plain grey dome with six clips, without a white line (photos 52764209817, 51771356990)
    json.dump(rows, open(HERE + '/game.json', 'w'), indent=1); print(json.dumps(rows))
