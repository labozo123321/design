"""The ball in the ring. Every meeting falls on a beat; the gap always just misses it, until the last one. Units: pixels of a 1080 wide picture, centre of the ring at 0, 0, y up."""
import math
import numpy as np
from script import BEAT, FPS, HITS, OUT, PARTS, TOTAL
PI = math.pi
SIZE = [205, 245, 285, 330, 350, 350]
GAP = .40       # half the opening, in radians
RB = 17


def sm(x): x = min(1, max(0, x)); return x * x * (3 - 2 * x)


def radius(bt):
    """it grows a step with every layer, with a little spring in it"""
    r = SIZE[0]
    for k in range(1, len(PARTS)):
        u = (bt - PARTS[k][0] * 4) / .9
        if u > 0: r += (SIZE[k] - SIZE[k - 1]) * (1 - math.exp(-4.2 * u) * math.cos(7 * u))
    return r


def spin(bt):
    """the middle of the gap"""
    w = np.interp(bt, [0, 16, 24, 40, 52, 56, 64], [.34, .40, .62, .62, .30, .62, .62]); return None if w is None else w


_b = np.linspace(0, 64, 64 * 50 + 1); _w = np.array([spin(x) for x in _b]); _i = np.concatenate([[0], np.cumsum((_w[1:] + _w[:-1]) / 2 * np.diff(_b))])
OUTA = 1.15     # where it leaves: up and to the right


def gap(bt): return OUTA + float(np.interp(bt, _b, _i) - np.interp(OUT, _b, _i))


def far(a, b): return abs((a - b + PI) % (2 * PI) - PI)


def plan():
    r = np.random.default_rng(11); T = HITS; best = None
    for trial in range(400):
        th = [r.uniform(0, 2 * PI)]; ok = far(th[0], gap(T[0])) > GAP + .2; cost = 0
        for t in T[1:]:
            c = []
            for d in np.linspace(.30, 1.15, 12):
                for s in (-1, 1):
                    a = th[-1] + PI + s * d; f = far(a, gap(t))
                    if f > GAP + .16: c.append((abs(f - GAP - .28) * .25 + r.uniform(0, .5), a))
            if not c: ok = False; break
            q = min(c); cost += q[0]; th.append(q[1])
        if not ok: continue
        e = far(OUTA, th[-1] + PI); cost += 6 * e
        if best is None or cost < best[0]: best = (cost, th)
    return [float(x) for x in best[1]]


TH = plan()


def at(bt):
    """where the ball is at this beat, whether it is out, and the last meeting: (x, y, index of the last hit, beats since)"""
    T = HITS; k = int(np.searchsorted(T, bt + 1e-9)) - 1; p = lambda i: ((radius(T[i]) - RB - 7) * math.cos(TH[i]), (radius(T[i]) - RB - 7) * math.sin(TH[i]))
    k = max(0, k)
    if k < len(T) - 1:
        a, b = p(k), p(k + 1); u = (bt - T[k]) / (T[k + 1] - T[k]); return a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u, k, bt - T[k]
    a = p(k); R = radius(OUT); b = (R * math.cos(OUTA), R * math.sin(OUTA)); u = (bt - T[k]) / (OUT - T[k]); return a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u, k, bt - T[k]


if __name__ == "__main__":
    print(len(HITS), "hits; nearest miss %.2f rad past the edge" % min(far(a, gap(t)) - GAP for a, t in zip(TH, HITS)), "exit angle off by %.2f" % far(OUTA, TH[-1] + PI))
    worst = max(math.hypot(*at(f / FPS / BEAT)[:2]) - radius(f / FPS / BEAT) for f in range(int(OUT * BEAT * FPS))); print("furthest out before the end: %.1f px" % worst)
