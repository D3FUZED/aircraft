# lamps.py [more lights.json ...]: the lamps into ../p4/lights.json, and the rows for engines.json, wings.json and windows.json into game.json, all from the numbers of shape.py
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from shape import *; from ingame import *
G = Page(M)
G.lamp('beacon', (13.05, 0, 4.36), (0, 0, 1), 98, 'red'); G.lamp('beacon', (6.75, 0, .87), (0, 0, -1), 98, 'red')
G.lamp('nav', (4.75, 8.72, 1.89), (-.64, .77, 0), 62, ('green', 'red'), True); G.lamp('strobe', (4.90, 8.80, 1.95), (-.3, .95, 0), 112, 'white', True); G.lamp('nav', (14.10, 0, 4.24), (1, 0, .15), 72, 'white'); G.lamp('strobe', (14.18, 0, 4.25), (.9, 0, .3), 100, 'white', aft=1)
G.lamp('landing', (.49, .098, 1.165), (-1, 0, -.06), 24, 'warm', True, skin=False, gear=1); G.lamp('taxi', (.41, 0, 1.015), (-1, 0, -.13), 32, 'warm', skin=False, gear=1) # all three shine from the nose leg
G.lamp('wing', (3.0, EY + .39, 1.55), (.62, .78, -.02), 45, 'warm', True) # it shows ice on the wing, from the side of each engine
for f in sys.argv[1:] or [ROOT + '/../p4/lights.json']: G.lamps(f, T, 2.6)
zp = 1.590; prop = dict(at=[[EY, r3(EZ - G.ground)]], r=1.3335, hub=.205, z=r3(zp - G.mid), cut=[r3(zp - .02 - G.mid), r3(zp + .02 - G.mid)], blades=4, rpm=1700, chord=[.13, .155, .2, .236, .248, .245, .215, .2, .235], marks=1, feet=dict(r=.216, lean=.17, wide=.115))
rows = dict(engines=dict(prop=prop), wings=dict(flaps=[G.flaps(WING, .92, 2.20, .77, .75, 35, arm=.12), G.flaps(WING, 3.02, 5.08, .76, .74, 35, arm=.12)]), windows=dict(G.windows(WINDOWS, WINDOWS, WZ, WR, WR), round=2))
json.dump(rows, open(HERE + '/game.json', 'w'), indent=1); print(json.dumps(rows))
