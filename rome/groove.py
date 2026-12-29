"""The beat drives everything: on every beat the camera steps in and the people snap to the next pose, then it all holds still until the next one."""
import math
from script import SH, FPS, BEAT, F as CUTF, OFF

HITS = [max(0, round((OFF + k * BEAT) * FPS)) if k else 0 for k in range(100)]  # the frame of every beat
NOW = dict(f=0, k=0, j=0, n=4, s=0.0, p=0.0, t=0.0)


def snap(s):
    """0 -> 1 in about three frames, a hair too far, back. s: seconds since the frame before the hit"""
    return 1 - math.exp(-s / .068) * math.cos(8.5 * s)


def jolt(s, d=.11):
    """1 on the hit, gone in a few frames"""
    return math.exp(-max(0, s) / d)


def beat_of(f):
    k = 0
    while HITS[k + 1] <= f:
        k += 1
    return k


def at(shot, f):
    """set the clock to frame f of a shot; returns the shot's own time, which leaps on the beat and then nearly stops"""
    v = SH[shot]
    f = max(0, min(v["frames"] - 1, f))
    g = v["start"] + f
    k, k0, k1 = beat_of(g), beat_of(v["start"]), beat_of(v["start"] + v["frames"] - 1)
    s = (g - HITS[k]) / FPS
    p = (g - HITS[k]) / (HITS[k + 1] - HITS[k])
    j = k - k0
    NOW.update(f=f, k=k, j=j, n=k1 - k0 + 1, s=s, p=p, t=f / FPS, e=snap(s + 1 / FPS), J=jolt(s))
    h = lambda i: 0.0 if i < 0 else (i + 1) * BEAT - .03
    return h(j - 1) + (h(j) - h(j - 1)) * (.95 * NOW["e"] + .05 * p)


def between(fn, i=None):
    """a value that has one setting per beat and snaps from the last to the next"""
    i = NOW["k"] if i is None else i
    a, b = fn(i - 1), fn(i)
    return a + (b - a) * NOW["e"]


def env(t):
    """time for sea, fire, sparks and coins: it surges on the beat but never quite stops"""
    return .55 * t + .45 * NOW["t"]


def accent(i, a=1.0):
    """what a body does with the beat on top of its acting: tilts to the other side, turns a little, drops and comes up"""
    tilt = between(lambda k: (1 if (k + i) % 2 else -1) * (.085, .11, .07, .12)[(k + 2 * i) % 4])
    turn = between(lambda k: (.07, -.05, -.09, .06)[(k + i) % 4])
    lean = between(lambda k: (1 if (k + i) % 2 else -1) * .035)
    J = NOW["J"]
    return dict(headr=(.085 * J * a, tilt * a, turn * a), bend=(.045 * J * a, lean * a, .5 * turn * a), hip=(between(lambda k: (1 if (k + i) % 2 else -1) * .010) * a, 0, -.022 * J * a), shrug=.45 * J * a, brow=.45 * J * a)
