# lamps.py [more lights.json ...]: the lamps into ../p4/lights.json, and the rows for engines.json, wings.json and windows.json into game.json, all from the numbers of shape.py
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from shape import *; from ingame import *; import engine; from legs import LAMPF; from paint import FLAPS, TOP_, LOW_, BRAKES
G = Page(M); tip = [WING.P(YQ(y), 0, 1) for y in (9.915, 10.065)] if TIP == 'winglet' else [A([13.05, 9.45, 1.33]), A([13.10, 9.47, 1.33])]
G.lamp('nav', tip[0], (-.62, .78, .05), 62, ('green', 'red'), True); G.lamp('strobe', tip[1], (-.5, .86, .1), 112, 'white', True) # both under the black glass at the front of the bend
G.lamp('nav', (19.23, 0, 4.267), (1, 0, 0), 72, 'white'); G.lamp('strobe', (19.23, 0, 4.267), (.98, 0, .2), 100, 'white', aft=1) # in the end of the bullet behind the tailplane
G.lamp('beacon', (13.05, 0, 3.64), (0, 0, 1), 98, 'red'); G.lamp('beacon', (6.41, 0, 1.07), (0, 0, -1), 98, 'red')
G.lamp('landing', LAMP_AT[0], (-1, .10, -.06), 26, 'warm', True, skin=False); [l.update(s=1.7) for l in G.L[-2:]]; G.lamp('taxi', (3.110, LAMPF[1], LAMPF[2]), (-1, 0, -.10), 34, 'warm', skin=False, gear=1); G.lamp('wing', B.on(*ICE[:2])[0], (.68, .72, -.05), 42, 'warm', True)
for f in sys.argv[1:] or [ROOT + '/../p4/lights.json']: G.lamps(f, T, 3.7)
# the end of the nozzle, its edge and the small black fittings on it belong to the doors (`end`)
# the doors of the reverser lie above and below a level strip of the pod, between the two black cuts that paint.py draws (CUTS there). The back of the pod points inwards and down, so its middle there isn't behind the middle of the fan: `mid`
z = lambda x: x - G.mid; R0, R1 = 15.88, 16.60; xm = (R0 + R1) / 2; mid = [r3(POD.y(xm)), r3(POD.centre(xm))]; deg = lambda h: round(math.degrees(math.asin((h - mid[1]) / float(POD.half(xm))))); up, dn = deg(3.008), deg(2.824) # both turn about one level line through the middle of the pipe (`bowl`), a little ahead of the edge at the sides: open, their rear ends meet behind the nozzle
print('doors of the reverser from', up, 'and', dn, 'degrees around', mid)
wing = lambda y0, y1, turn: (lambda a, b: dict(a, under=[a['under'][0], b['under'][1]]))(G.flaps(WING, y0, y1, TOP_, LOW_(y0), turn), G.flaps(WING, y0, y1, TOP_, LOW_(y1), turn))
edge = lambda y0, y1: dict(x=[y0, y1], deep=[r3(WING.P(WING.at(SLAT, y), SLAT, 1)[0] - WING.P(WING.at(0, y), 0, 1)[0]) for y in (y0, y1)], turn=22)
rows = dict(engines=engine.facts([E[-1]], G.mid, {'kind': 'doors', 'from': R0, 'to': R1, 'angles': [[up, 180 - up], [-180 - dn, dn]], 'turn': 50, 'mid': mid, 'end': r3(16.91 - G.mid), 'bowl': [0, r3(16.64 - G.mid)]}),
    wings=dict(flaps=[wing(*FLAPS[0], 40), wing(*FLAPS[1], 40)], slats=[edge(1.545, 3.76), edge(3.79, 9.32)], spoilers=[G.spoilers(WING, y0, y1, k, 1) for y0, y1, k, _ in BRAKES]), windows={'y': 0, 'round': 2.6, 'room': 'L1', **G.windows(WIN, WIN, WZ, GH / 2 - .018, GW / 2 - .018)}); rows['engines']['fan']['screws'] = 12 # its middle is a grey dome. round: how round the outline of a window is; room: the door whose room lies behind them
json.dump(rows, open(HERE + '/game.json', 'w'), indent=1); print(json.dumps(rows)); print('len %.3f span %.3f height %.3f mid %.4f' % (G.len, G.span, G.height, G.mid)); print('wing top', [round(float(WING.P(WING.at(.7, y), .7, 1)[2]), 2) for y in (1.3, 3.8, 6.4, 9.3)])
