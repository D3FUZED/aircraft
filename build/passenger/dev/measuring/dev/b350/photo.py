# photo.py <name>: finds the camera of a maker's photo and lays the shape over it. The photos themselves stay in the workshop.
import sys, os, json; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from shape import *; import match, look
from PIL import Image; from scipy.optimize import minimize
DOC = ROOT + '/../docs/tadimg/'; SK = lambda x, z: tuple(B.on(x * SX, z)[0])
MARKS = {'air': ('i-004.jpg', [
  [2333, 1296, 1.240, 2.615, 1.544, 1, 'spinner L'], [2562, 354, 10.78 * SX, 0, 2.905, 1, 'fin foot'], [1901.5, 810, *SK(2.44, 2.035), 1, 'screen low corner'], [1977, 665, *SK(2.885, 2.418), 1, 'screen top corner'],
  [1700, 679, 2.27 * SX, 0, 2.21, 1, 'post foot'], [1788.5, 567, 2.78 * SX, 0, 2.50, 1, 'post top'], [1991, 798, *SK(3.00, 2.045), .7, 'dee low front'], [2046, 727, *SK(3.485, 2.22), .7, 'dee rear'], [1927, 798, *SK(2.595, 2.09), 1, 'tri low front'],
  [725, 571, 1.240, -2.615, 1.544, 1, 'spinner R'], [2617, 500, 12.77 * SX, 0, 2.16, .5, 'fin rear foot'], [3450, 246, 13.1 * SX, 2.70, 4.262, 0, 'tail tip']])}
def cams(): # as found by bundle3.py for the maker's two air photos and the one in the hangar
    v = np.load(ROOT + '/../m/b350cams.npy'); return [match.camera(v[9 * i:9 * i + 9], z) for i, z in enumerate([(3461, 1768), (2117, 1280), (1765, 1427)])]
if __name__ == '__main__':
    C = cams(); M.layout(); st = {'gear': 0, 'door': 0}
    match.overlay(M, C[0], DOC + 'i-004.jpg', ROOT + '/shots/b350_air.png', .55, state=st); match.overlay(M, C[2], DOC + 'i-002.jpg', ROOT + '/shots/b350_cov.png', 1.1, state=st, box=(0, 60, 1765, 1130)); match.overlay(M, C[1], DOC + 'i-035.jpg', ROOT + '/shots/b350_han.png', 2., state={'gear': 1, 'door': 0}, box=(500, 780, 1500, 1180))
