import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from shape import *; import look
C = lambda e, a, f, z=(1000, 640): look.Cam(e, a, fov=f, size=z); st = {'gear': 1, 'door': 0}; op = {'gear': 1, 'door': 1}
P = [look.picture(M, C((-1.3, 6.2, 2.3), (2.6, 2.6, 1.35), 26), state=st), look.picture(M, C((-3.2, 5.6, 2.6), (1.6, 0.2, 1.6), 30), state=st), look.picture(M, C((1.8, 9.0, 1.0), (5.0, 2.6, .8), 26), state=st), look.picture(M, C((9.5, 8.0, 2.8), (6.0, 1.8, 1.3), 34), state=op),
     look.picture(M, C((-2.4, 2.4, .7), (.8, 0, .85), 32), state=st), look.picture(M, C((2.2, 3.4, -1.6), (4.6, 1.6, 1.0), 60), state=st), look.picture(M, C((16.5, 6.0, 3.4), (12.2, 0, 3.0), 40), state=st), look.picture(M, C((8.6, 5.2, 1.7), (7.8, .6, 1.4), 36), state=op)]
look.sheet(P, ROOT + '/shots/b350_close.png', 2)
