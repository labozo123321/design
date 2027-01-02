"""The ball and its rings, one inside the other. It strikes a wall on every beat. When a new layer of the song lands, the gap of the ring it is in has just come round:
it slips out and hits the next ring on that very beat. Units: pixels of a 1080 wide picture, centre of the rings at 0, 0, y up."""
import functools, math
import numpy as np
from script import BEATS, BREAKS, DROP, FB, FPS, HITS, OUT
PI = math.pi
RB = 17         # the ball
SKIN = RB + 7   # centre of the ball to the middle of the wall when they touch
N = len(BREAKS) + 1                       # rings; ring k is left at BREAKS[k], the last one at OUT
ENDS = [*BREAKS, OUT]
GAP = [.42, .38, .35, .33, .33, .36, .34, .32]   # half of each opening, radians
_A = [172, 213, 254, 295, 338]            # the nest while the song builds
_B = [None] * 4 + [216, 257, 297, 335]    # and after the drop, when more of them come in from outside


def sm(x): x = min(1, max(0, x)); return x * x * (3 - 2 * x)


def q_(b): return math.floor(b * FB + .5 + 1e-9) / FB      # the picture nearest to the beat: that is where the touch is drawn


def size(k, bt):
    """how big ring k is now"""
    if k < 4: r = _A[k]
    elif k == 4: r = _A[4] + (_B[4] - _A[4]) * sm((bt - DROP - .6) / 5.2)
    else: u = (bt - DROP - 1 - .9 * (k - 5)) / 2.2; r = _B[k] + 250 * (1 - sm(u)) ** 2
    for j, e in enumerate(BREAKS):        # everything outside gives a little when something breaks
        u = bt - q_(e)
        if u > 0 and k > j: r += 9 * math.exp(-u / .55) * math.sin(6.0 * u) * (1.0 if k == j + 1 else .6)
    return r


def seen(k, bt):
    """0 before it has arrived"""
    return 1.0 if k < 5 else sm((bt - DROP - 1 - .9 * (k - 5)) / 1.4)


def inside(bt):
    """which ring holds the ball"""
    return sum(bt >= q_(e) - 1e-6 for e in BREAKS)


def radius(bt): return size(inside(bt), bt)


def far(a, b): return abs((a - b + PI) % (2 * PI) - PI)


def _cross(a, ra, b, rb, r):
    """where the straight way from a to b goes through the circle r: (angle, how far along)"""
    ax, ay, bx, by = ra * math.cos(a), ra * math.sin(a), rb * math.cos(b), rb * math.sin(b); dx, dy = bx - ax, by - ay
    A, B, C = dx * dx + dy * dy, 2 * (ax * dx + ay * dy), ax * ax + ay * ay - r * r; u = (-B + math.sqrt(max(0, B * B - 4 * A * C))) / (2 * A); return math.atan2(ay + dy * u, ax + dx * u), u


@functools.lru_cache(None)
def _plan():
    """angles of every touch. In one ring it goes round like a real ball does, always the same bend, until it is let out"""
    T = HITS; ks = [inside(q_(t)) for t in T]; R = [size(k, q_(t)) - SKIN for k, t in zip(ks, T)]; rng = np.random.default_rng(5)
    def bend(r): return 2 * math.asin(min(.90, 405 / (2 * r)))
    th, side, turn = [2.2], 1, []
    for i in range(1, len(T)):
        if ks[i] != ks[i - 1]: side = -side if ks[i] % 2 else side
        m = bend((R[i] + R[i - 1]) / 2) + .10 * math.sin(i * 2.4); th.append(th[-1] + side * m)
    gaps = []
    for k in range(N):
        mine = [i for i, c in enumerate(ks) if c == k]; e = q_(ENDS[k]); i = mine[-1]
        if k < N - 1: a, u = _cross(th[i], R[i], th[i + 1], R[i + 1], size(k, e - .1)); at_ = q_(T[i]) + (q_(T[i + 1]) - q_(T[i])) * u
        else: a = th[i] + side * bend(R[i]) * .98; at_ = e
        best = None
        for w in np.arange(.26, .62, .004):
            for s in (-1, 1):
                clear = min([far(th[j], a + s * w * (q_(T[j]) - at_)) for j in mine]) - GAP[k]; c = min(clear, .45) * 3 - abs(w - .40) - (0 if s == (-1) ** k else .25)
                if best is None or c > best[0]: best = (c, s * w, clear)
        gaps.append((a, best[1], at_, best[2]))
    return th, R, ks, gaps


TH, TR, KS, GAPS = _plan(); TQ = [q_(t) for t in HITS]; OUTA = GAPS[-1][0]


def gap_of(k, bt): a, w, t, _ = GAPS[k]; return a + w * (bt - t)


def gap(bt): return gap_of(inside(bt), bt)


def at(bt):
    """where the ball is, the last touch, beats since"""
    k = max(0, int(np.searchsorted(TQ, bt + 1e-6)) - 1); p = lambda i: (TR[i] * math.cos(TH[i]), TR[i] * math.sin(TH[i])); a = p(k)
    if k < len(TQ) - 1: b, t1 = p(k + 1), TQ[k + 1]
    else: R = size(N - 1, OUT); b, t1 = (R * math.cos(OUTA), R * math.sin(OUTA)), q_(OUT)
    u = (bt - TQ[k]) / (t1 - TQ[k]); return a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u, k, bt - TQ[k]


def force(i):
    """how hard touch i is: the snare and the first of the bar hit harder, a new ring hardest"""
    t = HITS[i]; return 1.7 if t in BREAKS else 1.15 if t % 4 == 0 else .95 if t % 4 == 2 else .62


if __name__ == "__main__":
    print(len(HITS), "touches; gap clear of every touch by at least", [round(g[3], 2) for g in GAPS], "spin", [round(g[1], 2) for g in GAPS])
    P = [at(f / FB) for f in range(int(OUT * FB))]; v = [math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(P, P[1:])]; print("speed px/picture: least %.0f median %.0f most %.0f" % (min(v), np.median(v), max(v)))
    w = []
    for f in range(int(OUT * FB) * 8):  # does it ever touch a wall where there is one, between beats?
        b = f / 8 / FB; x, y, k, s = at(b); r, a = math.hypot(x, y), math.atan2(y, x); K = inside(b); R = size(K, b)
        if r > R - SKIN + 1.5:
            d = far(a, gap_of(K, b)); e = min(math.hypot(x - R * math.cos(gap_of(K, b) + s_ * GAP[K]), y - R * math.sin(gap_of(K, b) + s_ * GAP[K])) for s_ in (-1, 1))
            if d > GAP[K]: w.append((round(b, 2), K, round(r - R + SKIN, 1)))
            elif e < RB + 5: w.append((round(b, 2), K, "edge", round(e, 1)))
    print("through a wall:", w[:40], len(w))
    print("touch times off the beat, ms: most %.1f" % max(abs(a - b) * 375 for a, b in zip(TQ, HITS)))
