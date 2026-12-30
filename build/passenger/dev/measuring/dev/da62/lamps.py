# lamps.py [more lights.json ...]: the lamps into ../p4/lights.json, and the rows for engines.json, wings.json and windows.json into game.json, all from the numbers of shape.py
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from shape import *; from ingame import *
G = Page(M); tip = lambda k, y: tuple(map(float, WING.P(WING.at(k, y), k, 1)))
G.lamp('nav', tip(.0, 7.10), (-.64, .77, 0), 62, ('green', 'red'), True); G.lamp('strobe', tip(.05, 7.20), (-.5, .8, .2), 112, 'white', True); G.lamp('nav', tip(.995, 7.20), (.95, .3, 0), 72, 'white', True) # position and strobe lights sit in both wing tips, none on the tail
G.lamp('landing', (2.50, -.056, .886), (-1, 0, -.07), 24, 'warm', skin=False); G.lamp('taxi', (2.50, .056, .886), (-1, 0, -.14), 34, 'warm', skin=False) # in the housing under the belly
for f in sys.argv[1:] or [ROOT + '/../p4/lights.json']: G.lamps(f, T, 1.9)
zp = HX - .085; prop = dict(at=[[EY, r3(EZ - G.ground)]], r=.97, hub=.155, z=r3(zp - G.mid), cut=[r3(zp - .02 - G.mid), r3(zp + .02 - G.mid)], blades=3, rpm=2300, chord=[.095, .115, .140, .158, .165, .160, .145, .118, .070], rear=.06, slant=.02, boot=.58, stripes=[[.915, .97, 'white'], [.882, .900, 'white']]) # an MT propeller, its paint after the photo of N789KH; the green triangle of its maker is left out
rows = dict(engines=dict(prop=prop), wings=dict(flaps=[G.flaps(WING, y0 + .03, y1 - .03, k, k - .02, 42, arm=.05) for y0, y1, k in FLAPS]))
json.dump(rows, open(HERE + '/game.json', 'w'), indent=1); print(json.dumps(rows))
