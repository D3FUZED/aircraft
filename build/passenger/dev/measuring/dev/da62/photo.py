# photo.py: finds the camera of a photo and lays the shape over it. The photos themselves stay in the workshop.
import sys, os, json; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from shape import *; import match, look
from PIL import Image
P0 = ROOT + '/../photos/da62/0.jpg'; SK = lambda x, z: tuple(B.on(x * SX, z)[0])
MARKS = [[932, 437, 1.5345, 1.7255, 1.3585, 1, 'spinner L'], [170, 415, 1.5345, -1.7255, 1.3585, 1, 'spinner R'], [525, 715, 1.54, 0, 0, 0, 'nose tyre'], [946, 672, 3.45, 1.475, 0, 0, 'main tyre L'], [434, 632, 3.45, -1.475, 0, 0, 'main tyre R'],
  [1121, 280, 8.84, 1.835, 2.656, 1, 'tail tip L'], [728, 354, *SK(2.455, 1.60), 1, 'screen corner L'], [749, 380, *SK(2.665, 1.545), 1, 'front pane low front'], [789, 384, *SK(3.19, 1.518), 1, 'front pane low rear'], [806, 378, *SK(3.59, 1.565), 1, 'rear pane low front'], [736, 270, 2.60 * SX, .33, B.at(2.60*SX,1)*0+2.05, 0, 'x'], [660, 251, 3.0, 0, 2.195, .0, 'roof'], [874, 283, *map(float, FIN.P(FIN.at(0, 2.60, 2), 0, 1)), 1, 'fin front high'], [854, 361, *map(float, FIN.P(FIN.at(0, 1.95, 2), 0, 1)), .5, 'fin front low'], [1069, 262, *map(float, TAIL.P(TAIL.at(0, 1.42), 0, 1)), 1, 'tail bend']]
if __name__ == '__main__':
    im = Image.open(P0); cam, e = match.fit(MARKS, im.size); match.report(MARKS, cam, e); M.layout(); st = {'gear': 1, 'door': 0}
    match.overlay(M, cam, P0, ROOT + '/shots/z.png', 1.5, state=st, marks=MARKS); match.beside(M, cam, P0, ROOT + '/shots/z2.png', 1.2, state=st)
