# facts62.py <type>: what the rules and tables of the game need of a small twin with propellers, measured on the finished shape. Rules count from the point between the main wheels, what is drawn from the middle of the model.
import sys, os, re, json; HERE = os.path.dirname(os.path.abspath(__file__)); T0 = sys.argv[1]; sys.path.insert(0, HERE + '/' + T0)
from shape import *; from ingame import *; import look
G = Page(M); r = lambda v, n=2: round(float(v), n) + 0.
pts = lambda n: np.concatenate([p.points() for k, p in M.part.items() if re.fullmatch(n, k) and p.T])
allp = np.concatenate([p.points() for k, p in M.part.items() if p.T]); nose, tail = allp[:, 0].min(), allp[:, 0].max()
wheels = {k: ((lambda P: ((P.min(0) + P.max(0)) / 2, np.ptp(P[:, 2]) / 2, np.ptp(P[:, 1]) / 2))(p.points())) for k, p in M.part.items() if 'wheel' in k.lower() and p.T}
for k, (c, rad, w) in wheels.items(): print('wheel', k, np.round(c, 3), 'radius', r(rad, 3), 'half width', r(w, 3))
mains = [c for k, (c, _, _) in wheels.items() if 'L' in k and abs(c[1]) > .5]; front = [c for c, _, _ in wheels.values() if abs(c[1]) < .4]
mx, fx = np.mean([c[0] for c in mains]), np.mean([c[0] for c in front]); track = np.mean([abs(c[1]) for c in mains])
print('length', r(tail - nose), 'span', r(2 * abs(allp[:, 1]).max()), 'height', r(allp[:, 2].max() - G.ground), 'ground', r(G.ground, 3), 'mid', r(G.mid, 3))
print('wheelbase', r(mx - fx), 'overhang', r(fx - nose), 'nose', r(mx - nose), 'tail', r(tail - mx), 'half track', r(track), '| from the middle: main', r(G.mid - mx), 'front', r(G.mid - fx))
rules = lambda p: [r(mx - p[0]), r(p[1]), r(p[2] - G.ground)]; note = lambda p: [r(G.mid - p[0]), r(p[1]), r(p[2] - G.ground)]
for k, p in M.part.items():
    if re.fullmatch('door(L1|C1|C1R|R1)', k):
        P = p.points(); a, b = P.min(0), P.max(0); print(k, 'x %.2f-%.2f y %.2f-%.2f z %.2f-%.2f' % (a[0], b[0], a[1], b[1], a[2], b[2]), 'rules, middle of its lower edge', rules([(a[0] + b[0]) / 2, P[P[:, 2] < a[2] + .1][:, 1].max(), a[2]]))
moves = [k for k in M.part if 'step' in k.lower() or 'stair' in k.lower()]; print('steps', moves)
for ch in ('L1', 'C1'):
    try: S = look.triangles(M, {'door/' + ch: 1.}, 'door' + ch + '.*')[1].reshape(-1, 3); print(ch, 'open: out to', r(S[:, 1].max()), 'low', r(S[:, 2].min() - G.ground), 'high', r(S[:, 2].max() - G.ground), 'x', r(S[:, 0].min()), r(S[:, 0].max()))
    except Exception as e: print(ch, repr(e))
print('parts', list(M.part))
for y in [float(v) for v in sys.argv[2].split(',')]:
    q = [WING.P(WING.at(k, y), k, t) for k in (0, .02, .3, .98, 1) for t in (1, -1)]; q = np.array(q); print('wing at', y, 'front', r(mx - q[:, 0].min()), 'rear', r(mx - q[:, 0].max()), 'top', r(q[:, 2].max() - G.ground), 'under', r(q[:, 2].min() - G.ground))
eng = [k for k in M.part if re.search('eng|pod|cowl|nac|spin', k.lower())]; P = np.concatenate([M.part[k].points() for k in eng if M.part[k].T]); P = P[P[:, 1] > 0]; print('engine parts', eng); print('engines: y', r(P[:, 1].min()), r(P[:, 1].max()), 'rules front', r(mx - P[:, 0].min()), 'rear', r(mx - P[:, 0].max()), 'middle front', r(G.mid - P[:, 0].min()), 'z', r(P[:, 2].min() - G.ground), r(P[:, 2].max() - G.ground))
gj = json.load(open(HERE + '/game.json'))['engines']['prop']; print('propeller: rules', r(mx - (gj['z'] + G.mid)), 'middle', r(-gj['z']), 'lowest', r(gj['at'][0][1] - gj['r']), 'inner', r(gj['at'][0][0] - gj['r']), 'outer', r(gj['at'][0][0] + gj['r']))
for x in np.arange(.3, tail, .5):
    try: a, b = B.on(x, 1.2, 1)[0], 0
    except Exception: continue
