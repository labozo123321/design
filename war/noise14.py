"""The noises of this film, tucked under the track it is cut to: far thuds, sirens, stairs, a phone that buzzes.
   python3 noise14.py TRACK.wav OUT.wav   (the track itself is not in the repo)"""
import importlib.util, os, subprocess, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); X = os.path.join(HERE, "../extra"); sys.path = [X] + [p for p in sys.path if os.path.abspath(p or ".") != HERE]
from music import SR, put, ta, lp, hp, bp, fade, rng, la, g, crash, motor, horn, clink
def _load(n, p):
    s = importlib.util.spec_from_file_location(n, p); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); return m
sc = _load("war_script", os.path.join(HERE, "script.py")); K = _load("elser_noise", os.path.join(HERE, "../elser/noise13.py")); SH, BEAT = sc.SH, sc.BEAT
UNDER = 10.0
DUR = sc.TOTAL / sc.FPS; N = int(DUR * SR); bus = lambda: np.zeros((N + 4 * SR, 2)); I = lambda x: g.integrated(x[:N])


def far(seed=0, v=1.0):
    """something heavy, a few streets away"""
    r = rng("far", seed); t = ta(2.0); n = r.standard_normal(len(t)); return fade(np.tanh((np.sin(2 * np.pi * np.cumsum(38 + 40 * np.exp(-t / .09)) / SR) * np.exp(-t / .45) * 1.5 + lp(n, 260, 2) * np.exp(-t / .5) * 5)) * .8 * v, .006, .5)


def siren(sec, lo=330, hi=560, rate=.55, ph=0.0):
    """the sound that means the stairs"""
    t = ta(sec); f = lo + (hi - lo) * (.5 - .5 * np.cos(2 * np.pi * (rate * t + ph))); p = 2 * np.pi * np.cumsum(f) / SR; x = np.sin(p) + .45 * np.sin(2 * p) + .22 * np.sin(3 * p); return fade(lp(x, 1900, 2) * .22, .10, .18)


def buzz(v=1.0):
    t = ta(.34); return fade((np.sin(2 * np.pi * 168 * t) + .5 * np.sin(2 * np.pi * 336 * t) + .3 * np.sin(2 * np.pi * 505 * t)) * (np.clip(np.sin(2 * np.pi * 3.4 * t) * 6, 0, 1)) * .5 * v, .004, .03)


def ping(f=1318, v=1.0):
    return K.ring(((f, .5, .16), (f * 1.5, .35, .12), (f * 2, .15, .08)), .6, v)


def rocket(sec=1.0, seed=0):
    r = rng("rk", seed); t = ta(sec); n = r.standard_normal(len(t)); return fade((lp(n, 500, 2) * 3.0 + bp(n, 500, 3200, 2) * .8) * np.exp(-((t - .18) / .42) ** 2) * (1 + .3 * np.sin(2 * np.pi * 31 * t)) * .7, .03, .25)


def glassy(seed=0, n=9):
    r = rng("gl", seed); x = np.zeros(int(.5 * SR))
    for _ in range(n):
        i = int(r.uniform(0, .25) * SR); y = K.ring(((r.uniform(2600, 6400), .5, .03), (r.uniform(5000, 9000), .3, .02)), .2, r.uniform(.2, .6)); x[i:i + len(y)] += y[:len(x) - i]
    return x


def brush(seed=0):
    r = rng("br", seed); t = ta(.36); return fade(bp(r.standard_normal(len(t)), 1800, 7000, 2) * np.sin(np.pi * t / .36) ** .8 * .5, .01, .05)


def wind(sec, seed=0):
    r = rng("wd", seed); t = ta(sec); return fade(bp(r.standard_normal(len(t)), 180, 700, 2) * (.6 + .4 * np.sin(2 * np.pi * .7 * t)) * .6, .15, .25)


def birds(sec=1.8):
    r = rng("bd", 1); x = np.zeros(int(sec * SR))
    for _ in range(12):
        i = int(r.uniform(0, sec - .2) * SR); t = ta(.09); f = r.uniform(2600, 4200) + r.uniform(-900, 900) * t / .09; y = fade(np.sin(2 * np.pi * np.cumsum(f) / SR) * .25, .01, .03); x[i:i + len(y)] += y
    return x


def sounds():
    s = bus(); B = SH; P = lambda x, k, b=0.0, v=1.0, pan=0.0: put(s, x, B[k]["start"] / 24 + b * BEAT, v, pan); n = lambda k: B[k]["frames"] / 24
    P(buzz(), "her", 0, .8, -.3); P(far(1), "her", 1, .8, .3); P(buzz(), "him_", 0, .8, .3); P(far(2), "him_", 1, .8, -.3)
    for k in ("down_f", "down_m"):
        P(siren(n(k) + .1, ph=.2 if k == "down_m" else 0), k, 0, .9); P(far(3 + (k == "down_m")), k, 1, .8)
        for b in range(4):
            P(K.step(b + 9 * (k == "down_m")), k, b * .5, .9, (-.3, .3)[b % 2])
    for b in range(3):
        P(far(10 + b), "strangers", b, 1.0, (-.5, .5, 0)[b]); P(K.rubble(.4, b, 8), "strangers", b + .1, .4)
    for b in range(4):
        P(K.slam(b), "map_", b, .9); P(K.tock(b % 2 == 0), "map_", b, .8)
    P(la.crowd(1.1, 3, 1.0), "sunrise", 0, .8); P(rocket(1.0, 1), "sunrise", 0, 1.0, .4); P(rocket(1.0, 2), "sunrise", 1, .9, -.2); P(far(20), "hiding", 0, 1.0, .4); P(far(21), "hiding", 1, 1.0, -.4)
    P(clink(), "chair", 0, .9, .2)
    for b in range(4):
        P(K.tock(b % 2 == 0), "chair", b, 1.6)
    P(wind(n("gaza")), "gaza", 0, .6); P(far(22), "gaza", 0, 1.1, -.4); P(far(23), "gaza", 2, 1.0, .4)
    for b in range(8):
        P(K.step(20 + b), "gaza", b * .5, .7, (-.2, .2)[b % 2])
    P(wind(n("kite"), 2), "kite", 0, .9); [P(la.whoosh(.3, 900, 2600, b), "kite", b, .35, .2) for b in range(4)]
    P(motor(n("north1"), 40, 46, 2), "north1", 0, .6); P(horn(.3, (392, 494)), "north1", 1, .6, .4); P(motor(n("north2"), 46, 42, 3), "north2", 0, .6); [P(K.step(40 + b), "north2", b * .5, .9, (-.2, .2)[b % 2]) for b in range(4)]
    P(clink(), "teahouse", 0, 1.1, -.3); P(far(24), "teahouse", 1, .7); P(clink(), "teahouse", 1, .6, .3); P(la.crowd(1.0, 6, .6), "teahouse", 1, .5)
    [P(rocket(1.0, 5 + b), "arcs", b * .5, .9, (-.4, .4)[b % 2]) for b in range(4)]
    P(siren(n("rooftop") + .1), "rooftop", 0, .6); [P(far(30 + int(2 * b)), "rooftop", b, 1.1, (-.4, .4)[int(2 * b) % 2]) for b in (0, .5, 1)]
    for b in range(4):
        P(K.slam(20 + b), "desks", b, 1.0, (-.5, .5)[b % 2]); P(ping(1046, .5), "desks", b, .4, (-.5, .5)[b % 2])
    for b in range(2):
        P(far(40 + b), "tea", b, 1.3, (-.3, .3)[b]); P(glassy(b), "tea", b + .03, 1.3); P(far(42 + b), "shelter", b, 1.3); P(K.rubble(.6, 30 + b), "shelter", b + .06, .9)
    P(siren(n("shelter") + .1, ph=.5), "shelter", 0, .35)
    for b in range(4):
        P(brush(b), "sweep", b, 1.0, (-.3, .3)[b % 2]); P(glassy(10 + b, 6), "sweep", b + .2, .7, (-.3, .3)[b % 2])
    [P(far(50 + int(2 * b), 1.1), "window_", b, 1.3, (-.4, .4)[int(2 * b) % 2]) for b in (0, .5, 1)]; P(la.crowd(1.1, 8, 1.0), "carry", 0, 1.0); P(far(54), "carry", 0, 1.0); [P(K.step(60 + b, 1.2), "carry", b * .5, 1.0, (-.3, .3)[b % 2]) for b in range(4)]
    for b in range(4):
        P(buzz(), "phones", b, 1.0, (-.5, .5, -.2, .3)[b]); P(ping((1318, 1174, 1046, 1318)[b], .6), "phones", b + .05, .6, (.4, -.4, .2, 0)[b])
    P(K.ring(((523, .5, .5), (784, .3, .4)), 1.2), "father", 0, .5); P(K.knock(3), "porch", 0, .9, -.1); P(K.knock(4), "porch", .25, .9, -.1); P(K.ring(((392, .5, .6), (523, .3, .5)), 1.4), "porch", 1, .6)
    for b in range(4):
        P(ping((880, 988, 1108, 1318)[b], .7), "pump", b, .8, -.3); P(motor(.5, 60, 64, b), "pump", b, .3)
    P(K.tock(), "deal", 0, 1.0); P(la.crowd(.6, 12, .4), "deal", 1, .5); P(K.slam(33), "deal", 2, 1.3); P(far(60), "deal", 2, 1.0); P(la.whoosh(.7, 700, 4200, 3), "deal", 2, 1.2); P(K.slam(34), "deal", 3, .8)
    for b in (0, 1, 1.5):
        P(rocket(1.3, 20 + int(2 * b)), "launch", b, 1.5, (-.4, 0, 0, .4)[int(2 * b)])
    P(siren(n("lookup") + .1), "lookup", 0, .7); [P(far(70 + int(2 * b)), "lookup", b, 1.1, (-.4, .4)[int(2 * b) % 2]) for b in (0, .5, 1)]
    for k, q in (("count_f", 0), ("count_m", 2)):
        for b in range(2):
            P(far(80 + q + b, 1.2), k, b, 1.9, (-.3, .3)[b]); P(K.rubble(.5, 90 + q + b, 10), k, b + .1, .7)
    P(la.whoosh(.25, 900, 3000, 1), "texts", 0, .8); P(ping(1174, .7), "texts", 0, .9, -.3); P(ping(1396, .7), "texts", .25, .9, .3); P(buzz(.9), "texts", 3, 1.2); P(ping(1568, .9), "texts", 3, 1.2)
    P(far(90, .7), "wall_", 0, .9, -.5); P(far(91, .6), "wall_", 2, .7, .5); P(wind(n("dawn_") + .2, 5), "dawn_", 0, .5); P(birds(n("dawn_")), "dawn_", .2, 1.3)
    return s


if __name__ == "__main__":
    a = np.zeros((N, 2)); x = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", sys.argv[1], "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout, np.float32).reshape(-1, 2)[:N]; a[:len(x)] = x
    a *= 10 ** (2.7 / 20); s = sounds()[:N]; s *= 10 ** ((I(a) - UNDER - I(s)) / 20); mix = g.limit((a + s) * np.clip((DUR - np.arange(N) / SR) / .085, 0, 1)[:, None], ceil_db=-2.0)
    g.write_wav24(sys.argv[2], mix); r = lambda x, k: 20 * np.log10(np.sqrt((x[int(k * 4 * BEAT * SR):int((k + 1) * 4 * BEAT * SR)] ** 2).mean()) + 1e-9)
    print(f"track {I(a):.1f}, mix {I(mix):.1f} LUFS, peak {g.true_peak_db(mix):.1f} dBTP"); print("bars       ", " ".join(f"{r(mix, k):.0f}" for k in range(24))); print("sfx - track", " ".join(f"{r(s, k) - r(a, k):.0f}" for k in range(24)))
