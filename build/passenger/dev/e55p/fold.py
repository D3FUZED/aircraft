# fold.py: how the main leg swings: the one turn round a skew line that brings the hanging wheel flush into its hole in the belly, with its outer side down
from core import *
FL = A([1, -1, 1]) # right-handed axes for the turning
def rot(u, a): u = unit(u); K = A([[0, -u[2], u[1]], [u[2], 0, -u[0]], [-u[1], u[0], 0]]); return np.eye(3) + math.sin(a) * K + (1 - math.cos(a)) * K @ K
def fold(W, W2, d2, near):
    """W: middle of the hanging wheel, its axle along y; W2, d2: middle and direction of its outer side when it is up; near: a place that the line should pass close to. The wheel is round, so it may stand at any angle in its hole: that gives the freedom to do it with one turn. Returns a place on the line, its direction and the degrees (in the kit's axes)"""
    w, w2, d, n = A(W) * FL, A(W2) * FL, unit(A(d2) * FL), A(near) * FL; a = A([0, -1, 0]); c = np.cross(a, d); R0 = rot(c, math.atan2(np.linalg.norm(c), a @ d)); best = None
    def slide(f): R = rot(d, f) @ R0; u = A([R[2, 1] - R[1, 2], R[0, 2] - R[2, 0], R[1, 0] - R[0, 1]]); u = unit(u); return u @ (w2 - w), R, u
    F = np.linspace(-math.pi, math.pi, 721); v = [slide(f)[0] for f in F]
    for i in range(720):
        if v[i] * v[i + 1] > 0 or abs(v[i] - v[i + 1]) > .3: continue
        lo, hi = F[i], F[i + 1]
        for _ in range(40): m = (lo + hi) / 2; lo, hi = (m, hi) if slide(m)[0] * slide(lo)[0] > 0 else (lo, m)
        _, R, u = slide(lo); q = np.linalg.lstsq(np.vstack([np.eye(3) - R, u]), np.r_[w2 - R @ w, u @ n], rcond=None)[0]; ang = math.degrees(math.atan2(np.linalg.norm([R[2, 1] - R[1, 2], R[0, 2] - R[2, 0], R[1, 0] - R[0, 1]]) / 2, (np.trace(R) - 1) / 2)); far = np.linalg.norm(q - n)
        if best is None or far < best[0]: best = (far, q * FL, u * FL, ang)
    return best
