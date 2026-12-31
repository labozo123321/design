"""loose paper"""
from place13 import *


class Papers13:
    def __init__(self, n=16, seed=1):
        r = np.random.default_rng(seed); m = pbr("#f4efe2", .9)
        self.o = [(cube((0, 0, 0), (.15, .21, .002), m, 0), r.uniform(-1, 1, 3), r.uniform(0, 6, 3)) for _ in range(n)]

    def key(self, f, a, at):
        for o, v, w in self.o:
            a_ = max(a, 0); put(o, T(at[0] + 1.7 * v[0] * a_ + .5 * v[0], at[1] + (1.1 * v[1] - .8) * a_, max(.02, at[2] + (2.6 + 1.2 * v[2]) * a_ - 2.0 * a_ * a_)) @ R(w[0] + 5 * a_, w[1] + 4 * a_, w[2]), f)
