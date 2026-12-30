# close.py [clay]: near pictures of the parts that matter: housing from three sides, gear, belly with the gear up, nose
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from shape import *; import look, inspect
M.layout(); C = lambda e, t, f=35: look.Cam(e, t, f, (1000, 640)); st = {'gear': 1, 'door': 0}; up = {'gear': 0, 'door': 0}
V = [(C((-.6, 2.6, 1.7), (2.2, 1.75, 1.2), 32), st), (C((.2, -.9, 1.3), (2.4, -1.75, 1.15), 32), st), (C((1.6, 5.0, 1.3), (2.7, 1.7, 1.1), 36), st), (C((-.6, 2.0, .7), (3.0, 1.2, .55), 32), st), (C((1.2, 1.4, -1.6), (3.2, .4, 1.0), 45), up), (C((-1.4, 1.9, 1.5), (1.2, .1, 1.3), 40), {'gear': 1, 'door': 1})]
look.sheet([look.picture(M, c, state=s, clay=len(sys.argv) > 1) for c, s in V], ROOT + '/shots/da62_close.png', 2)
