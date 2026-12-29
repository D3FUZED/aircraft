# lamps.py [more lights.json ...]: the lamps into ../p4/lights.json, and the rows for engines.json, wings.json and windows.json into game.json, all from the numbers of shape.py
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from shape import *; from ingame import *; import engine
G = Page(M); k_ = TIP_LAMP.mean(); tip = WING.P(WING.at(0, TIP_COVER[0] + (TIP_COVER[1] - TIP_COVER[0]) * k_), 0., 1) + [-.012, .004, 0]
G.lamp('nav', tip, (-.62, .78, .05), 62, ('green', 'red'), True); G.lamp('strobe', tip + [.05, .02, 0], (-.5, .86, .1), 112, 'white', True) # both under one clear cover at the front of the tip
G.lamp('nav', (19.275, 0, 4.77), (1, 0, 0), 72, 'white', skin=False); G.lamp('strobe', (19.275, 0, 4.77), (.98, 0, .2), 100, 'white', aft=1, skin=False) # in the end of the cone behind the tailplane
G.lamp('beacon', (14.972, 0, 4.76) if CAP else (19.0, 0, 7.45), (0, 0, 1), 98, 'red'); G.lamp('beacon', (8.83, 0, .943), (0, 0, -1), 98, 'red')
on = lambda x, z, d=.01: tuple(B.on(x, z)[0] + B.on(x, z)[1] * d); G.lamp('landing', on(*art.LAND), (-1, .10, -.06), 26, 'warm', True, skin=False); G.lamp('taxi', (3.15, -.115, .735), (-1, 0, -.10), 34, 'warm', skin=False, gear=1); G.lamp('wing', on(*art.ICE), (.68, .72, -.05), 42, 'warm', True) # lamps that light the fin are an extra that not all have: left out
for f in sys.argv[1:] or [ROOT + '/../p4/lights.json']: G.lamps(f, T, 4.7)
z = lambda x: r3(x - G.mid); LAST = 19.50
def flap(y0, y1, turn): a, b = G.flaps(WING, y0, y1, TOP_, LOW_(y0), turn), G.flaps(WING, y0, y1, TOP_, LOW_(y1), turn); return dict(a, under=[a['under'][0], b['under'][1]])
slat = lambda y0, y1: dict(x=[y0, y1], deep=[r3(SLAT * chord(y)) for y in (y0, y1)], turn=22)
rows = dict(engines=engine.facts([E[-1]], G.mid, {'kind': 'doors', 'from': SHELL, 'to': LAST, 'angles': [[-(90 - math.degrees(SLIT)), 90 - math.degrees(SLIT)]], 'turn': 57, 'tail': 2.9, 'bowl': [0, z(19.47)]}), # only the middle engine turns its thrust round: two half shells, left and right, with a slit between them
    wings=dict(flaps=[flap(*FLAPS[0], 48), flap(*FLAPS[1], 48)], slats=[slat(1.56, 3.74), slat(3.79, 9.33)], spoilers=[G.spoilers(WING, 1.75, 3.55, .64, 1), G.spoilers(WING, 3.90, 6.03, .62, 2)]), windows={'y': 0, 'round': 2.4, 'room': 'L1', **G.windows(WIN, WIN, WZ, GH / 2, GW / 2)}) # round: how round the outline of a window is; room: the door whose room lies behind them
json.dump(rows, open(f'{HERE}/{T}.game.json', 'w'), indent=1); print(json.dumps(rows)); print('len %.3f span %.3f height %.3f mid %.4f' % (G.len, G.span, G.height, G.mid))
