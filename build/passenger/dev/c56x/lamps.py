# lamps.py [more lights.json ...]: the lamps into ../p4/lights.json, and the rows for engines.json, wings.json and windows.json into dev/<type>/game.json, all from the numbers of shape.py. TYPE=c56p in front: the XLS+
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from shape import *; from ingame import *; import engine
G = Page(M); tip = A([7.47, 8.572, 1.345])
G.lamp('beacon', (15.155, 0, 5.21), (0, 0, 1), 105, 'red') # the only one: low and long, on top of the fin
G.lamp('nav', tip, (-.64, .77, 0), 62, ('green', 'red'), True); G.lamp('strobe', tip + [.16, .0, 0], (-.35, .93, 0), 112, 'white', True); G.lamp('nav', (15.36, 0, 2.352), (1, 0, 0), 80, 'white')
x, y = LAMP; G.lamp('landing', (x, y, B.z_low(x, y)), (-.93, 0, -.36), 26, 'warm', True); G.lamp('taxi', (x - .03, y, B.z_low(x - .03, y)), (-.97, .10, -.24), 40, 'warm', True, gear=1) # both flat in the belly, close to the middle: this aircraft has no lamp on the nose leg
p = WING.P(WING.at(0, 7.985), 0, 1); G.lamp('landing', p, (-.98, .06, -.18), 40, 'warm', True) # under the clear cover in the wing's front edge near the tip: a lamp for being seen and for landing, says the maker
G.lamp('wing', (5.80, float(B.on(5.80, 1.67)[0][1]), 1.67), (.60, .79, -.18), 50, 'warm', True); p, m_ = TAIL.on(14.02, 2.62, 1); G.lamp('logo', p + [0, -.03, .03], (.05, -.86, .50), 40, 'warm', True) # the wing's front edge from the body, the fin from the tailplane
if __name__ == '__main__':
    for f in sys.argv[1:] or [ROOT + '/../p4/lights.json']: G.lamps(f, T, 2.75)
    m = lambda *v: [r3(x - G.mid) for x in v]; flap = lambda y0, y1, t, u: dict(x=[y0, y1], top=m(*t), under=m(*u), turn=35, back=.26) # two on each side, which slide back and down on rails inside the wing. top: the line one sees from above, under: the one from below
    # the speed brakes: one plate above and one below on each wing, says the maker, with sealed gaps that no photo shows, so the place is a guess. The game knows plates on top only. This one ends before the gap between the two flaps, or a strip of the wing goes up with it, and begins outside the engine
    rows = dict(engines=engine.facts([E[-1]], G.mid, {'kind': 'buckets', 'from': 11.04, 'turn': TILT}), wings=dict(flaps=[flap(.97, 2.95, (9.19, 8.948), (8.93, 8.80)), flap(3.07, 4.70, (8.925, 8.702), (8.775, 8.55))], spoilers=[dict(x=[2.13, 2.93], front=m(8.62, 8.53), n=1, turn=50)]), windows={'y': 0, 'round': 3.2, 'room': 'L1', **G.windows([x for x, z in WL], [x for x, z in WR], float(np.mean([z for x, z in WL])), .1575, .121)}) # buckets: its shells come with the model. round: how round the outline of a window is; room: the door whose room lies behind them
    json.dump(rows, open(f'{ROOT}/dev/{T}/game.json', 'w'), indent=1); print(json.dumps(rows))
