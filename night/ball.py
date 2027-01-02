"""The ball in the ring. Every meeting falls on a beat; the gap always just misses it, until the last one. Units: pixels of a 1080 wide picture, centre of the ring at 0, 0, y up."""
import math
import numpy as np
from script import BEAT, BEATS, FPS, HITS, OUT, PARTS, TOTAL
PI = math.pi
SIZE = [200, 232, 264, 298, 335, 335]
GAP = .40       # half the opening, in radians
RB = 18


def sm(x): x = min(1, max(0, x)); return x * x * (3 - 2 * x)


def radius(bt):
    """it grows a step with every layer, with a little spring in it"""
    r = SIZE[0]
    for k in range(1, len(PARTS)):
        u = (bt - PARTS[k][0]) / .9
        if u > 0: r += (SIZE[k] - SIZE[k - 1]) * (1 - math.exp(-4.2 * u) * math.cos(7 * u))
    return r


def spin(bt): return float(np.interp(bt, [0, 18, 26, 31.5, 32.5, 33.8, 34.2, 58, 66], [.30, .36, .50, .50, .06, .06, .62, .62, .45]))


_b = np.linspace(0, BEATS, BEATS * 50 + 1); _w = np.array([spin(x) for x in _b]); _i = np.concatenate([[0], np.cumsum((_w[1:] + _w[:-1]) / 2 * np.diff(_b))])
OUTA = 1.15     # where it leaves: up and to the right


def gap(bt): return OUTA + float(np.interp(bt, _b, _i) - np.interp(OUT, _b, _i))


def far(a, b): return abs((a - b + PI) % (2 * PI) - PI)


def plan():
    """a path that always moves at about the same speed: a short wait is a short hop along the wall, a long one goes right across"""
    r = np.random.default_rng(11); T = HITS; best = None
    for trial in range(1500):
        th = [r.uniform(0, 2 * PI)]; ok = far(th[0], gap(T[0])) > GAP + .2; cost = 0; side = 1
        for i, t in enumerate(T[1:]):
            dt = t - T[i]; want = min(1.93, {.5: .80, 1.0: 1.42, 1.5: 1.78}.get(dt, 1.93)); mid = 2 * math.asin(want / 2); c = []
            for d in np.linspace(-.28, .28, 7):
                for s in (-1, 1):
                    a = th[-1] + s * min(PI, mid + d); f = far(a, gap(t))
                    if f > GAP + .18: c.append((abs(d) * 1.2 + (0 if s == side or dt > .6 else .25) + r.uniform(0, .6), a, s))
            if not c: ok = False; break
            q = min(c); cost += q[0]; th.append(q[1]); side = q[2]
        if not ok: continue
        e = far(OUTA, th[-1] + PI); cost += 9 * e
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
