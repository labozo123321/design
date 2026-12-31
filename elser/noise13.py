"""Thirteen Minutes: the same phonk track as Background Guy, with every hammer blow, tick and falling beam of this film on top.
   python3 noise13.py OUT.wav"""
import importlib.util, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); X = os.path.join(HERE, "../extra"); sys.path = [X] + [p for p in sys.path if os.path.abspath(p or ".") != HERE]
import music as M, phonk
from music import B, BEAT, N, PAD, SR, DUR, bus, put, once, ta, smooth, lp, hp, bp, fade, rng, la, g, crash, motor, horn, clink, screech
_s = importlib.util.spec_from_file_location("elser_script", os.path.join(HERE, "script.py")); sc = importlib.util.module_from_spec(_s); _s.loader.exec_module(sc); SH = sc.SH
I = lambda x: g.integrated(x[:N])


def ring(fs, sec=.4, v=.5):
    t = ta(sec); return fade(sum(a * np.sin(2 * np.pi * f * t) * np.exp(-t / d) for f, a, d in fs) * v, 0, .04)


def knock(seed=0, v=1.0):
    """steel on steel on brick"""
    r = rng("kn", seed); t = ta(.30); k = r.uniform(.94, 1.06)
    return fade((ring(((2350 * k, .5, .05), (3710 * k, .4, .035), (5230 * k, .25, .02)), .30, 1.0) + bp(r.standard_normal(len(t)), 500, 3800, 2) * np.exp(-t / .018) * 1.4 + np.sin(2 * np.pi * 170 * t) * np.exp(-t / .04) * .9) * .5 * v, 0, .05)


def rubble(sec=.6, seed=0, n=16):
    r = rng("rub", seed); t = ta(sec); x = np.zeros(len(t))
    for _ in range(n):
        i = int(r.uniform(0, .75) ** 1.4 * len(t)); u = t[:len(t) - i]; x[i:] += np.sin(2 * np.pi * r.uniform(300, 1500) * u + r.uniform(0, 6)) * np.exp(-u / r.uniform(.008, .03)) * r.uniform(.2, .8)
    return fade((x + bp(r.standard_normal(len(t)), 400, 2600, 2) * np.exp(-t / (sec * .4)) * .3) * .35, .002, .05)


def tock(hi=True, v=1.0):
    k = 1.0 if hi else .78; t = ta(.12); return fade((ring(((3100 * k, .6, .010), (1850 * k, .8, .016), (900 * k, .5, .022)), .12, 1.0) + hp(rng("tk", hi).standard_normal(len(t)), 3000, 2) * np.exp(-t / .003) * .5) * v, 0, .02)


def step(seed=0, v=1.0):
    r = rng("st", seed); t = ta(.16); return fade((np.sin(2 * np.pi * (75 + 40 * np.exp(-t / .02)) * t) * np.exp(-t / .035) + bp(r.standard_normal(len(t)), 500, 2600, 2) * np.exp(-t / .014) * .6) * .6 * v, 0, .03)


def slam(seed=0):
    r = rng("sl", seed); t = ta(.9); return fade((np.sin(2 * np.pi * (62 + 50 * np.exp(-t / .03)) * t) * np.exp(-t / .16) * 1.2 + lp(r.standard_normal(len(t)), 900, 2) * np.exp(-t / .06) * 2.2 + ring(((410, .3, .12), (633, .2, .09)), .9, 1.0)) * .6, 0, .2)


def bigblast(seed=0):
    r = rng("bb", seed); t = ta(2.6); n = r.standard_normal(len(t)); x = np.tanh(3 * np.sin(2 * np.pi * np.cumsum(34 + 90 * np.exp(-t / .07)) / SR)) * np.exp(-t / .55) + lp(n, 700, 2) * np.exp(-t / .5) * 3.0 + bp(n, 700, 5000, 2) * np.exp(-t / .12) * 1.6
    return fade(np.tanh(x * 1.3) * .75, 0, .6)


def beams(sec=1.6, seed=0):
    r = rng("bm", seed); x = np.zeros(int(sec * SR) + SR)
    for k in range(9):
        c = crash(200 + seed * 20 + k, r.uniform(.5, 1.0)); i = int(r.uniform(0, sec * .8) * SR); x[i:i + len(c)] += c[:len(x) - i] * .6
    t = np.arange(len(x)) / SR; return fade(np.tanh(x + lp(r.standard_normal(len(x)), 380, 2) * np.sin(np.pi * np.clip(t / (sec + .6), 0, 1)) * 1.3), .01, .3)


def drone(sec, f0=78, f1=70, seed=0):
    """engines overhead"""
    t = ta(sec); x = sum(motor(sec, f0 * k, f1 * k, seed + i) for i, k in enumerate((1, 1.021, 1.493))); return fade(lp(x[:len(t)], 900, 2) * (1 + .35 * np.sin(2 * np.pi * 9 * t)) * .8, .08, .1)


def fall(sec=.8):
    t = ta(sec); f = 1900 - 1150 * t / sec; return fade(np.sin(2 * np.pi * np.cumsum(f) / SR) * (.3 + .7 * t / sec) * .22, .05, .02)


def chuff(seed=0, v=1.0):
    r = rng("ch", seed); t = ta(.42); return fade(bp(r.standard_normal(len(t)), 260, 2800, 2) * np.exp(-((t - .06) / .10) ** 2) * v * 1.1, .005, .05)


def flame(seed=0):
    r = rng("fl", seed); t = ta(.5); return fade(bp(r.standard_normal(len(t)), 1200, 6000, 2) * np.exp(-t / .05) * .7 + lp(r.standard_normal(len(t)), 500, 2) * np.sin(np.pi * t / .5) * .9, .002, .1)


def shave(sec=.36, seed=0):
    r = rng("sv", seed); t = ta(sec); return fade(bp(r.standard_normal(len(t)), 1500, 6500, 2) * np.sin(np.pi * t / sec) ** .6 * (1 + .4 * np.sin(2 * np.pi * 85 * t)) * .5, .01, .05)


def sounds():
    s = bus(); P = lambda x, k, b=0.0, v=1.0, pan=0.0: put(s, x, SH[k]["start"] / 24 + b * BEAT, v, pan)
    P(slam(1), "close_", 1, 1.1)
    for b in (0, .5, 1.5):
        P(step(b * 2), "close_", b, .6, -.2)
    P(ring(((2600, .6, .02), (1500, .5, .03)), .2), "hide", 1, .9)
    for b in range(4):
        P(knock(b), "dig", b, 1.2, .2); P(rubble(.5, b), "dig", b + .06, .7, .25)
    P(la.whoosh(.5, 250, 1500, 2), "pillar", 0, .8); P(step(3), "pillar", 1, .7, .3)
    for b in range(8):
        P(step(10 + b), "out_", b * .5, .55, (-.2, .2)[b % 2])
    P(ring(((523, .5, .5), (1046, .3, .4), (1310, .2, .25)), 1.2), "out_", 0, .5, .3); P(ring(((523, .5, .5), (1046, .3, .4), (1310, .2, .25)), 1.2), "out_", 2, .5, .3)
    P(la.crowd(1.5, 2, .7), "beer", 0, .6); P(clink(), "beer", 1, 1.4); P(clink(), "beer", 2, 1.3, .3)
    P(motor(1.6, 38, 44, 3), "eyes_", 0, .25)
    P(la.crowd(1.9, 5, 1.0), "him", 0, .8)
    for b in (1, 3):
        P(slam(5 + b), "him", b, .7)
    P(la.crowd(1.0, 7, 1.0), "cheer", 0, 1.1); P(clink(), "cheer", 0, 1.3, -.3); P(clink(), "cheer", 1, 1.3, .3)
    for b in range(4):
        P(tock(b % 2 == 0), "build", b * .5, .9)
    for i, b in enumerate((0, 1)):
        P(la.boom(i, 48, .5), "tanks_", b, 1.2); P(crash(30 + i, .8), "tanks_", b + .04, .8, (-.3, .3)[i])
    P(motor(.84, 40, 46, 7), "tanks_", 0, .8); P(drone(.85, 82, 74, 1), "planes", 0, 1.3); P(fall(.42), "planes", 0, 1.0); P(bigblast(1), "planes", 1, .8)
    P(bigblast(2), "fall1", 0, .9, -.2); P(crash(33), "fall1", .5, .8); P(bigblast(3), "fall1", 1, .8, .2); P(la.crowd(.8, 9, 1.0), "fall1", .1, .7)
    P(motor(.84, 55, 62, 8), "fall2", 0, .8, .3); P(bigblast(4), "fall2", 1, .8, .3)
    for b in range(4):
        P(step(30 + b, 1.2), "fall2", b * .5, .9, -.3)
    for k in range(4):
        P(knock(20 + k), "fast", k * .5 * .5 if k < 2 else 3 + (k - 2) * .5, 1.0, .2)
    for k in range(3):
        P(shave(.13, k), "fast", 1 + k * .32, 1.1)
    P(ring(((1900, .5, .06), (2850, .4, .05)), .3), "fast", 2, 1.0)
    for k in range(4):
        P(tock(True), "fast", 2 + k * .25, .7)
    for b in range(8):
        P(tock(b % 2 == 0), "clocks", b * .5, 1.5, (-.3, .3)[b % 2])
    P(slam(9), "shut", 1, .9); P(motor(.84, 95, 60, 9), "cars", 0, 1.0); P(la.door_slide(.3, 1), "cars", 1, .7)
    P(la.crowd(.9, 11, .8), "talk", 0, .7); P(slam(12), "talk", 1, .7)
    for b in range(4):
        P(tock(b % 2 == 0), "ticking", b * .5, 2.4)
    P(bigblast(5), "boom", 0, 1.8); P(crash(50, 1.2), "boom", .5, 1.0, -.4); P(crash(51, 1.2), "boom", 1, 1.1, .4); P(beams(1.2, 1), "roof", -.2, 1.3); P(bigblast(6), "roof", 1, .8)
    P(rubble(1.6, 60, 40), "ruin", 0, 1.2); P(slam(14), "ruin", 2.45, 1.2, .1); P(rubble(.8, 61, 20), "ruin", 2.5, 1.0)
    P(screech(.35, 420, 300, 4), "gone", .9, .5); P(rubble(.7, 62, 18), "gone", 1, .8)
    P(la.whoosh(1.4, 180, 700, 5), "fogged", 0, .8); P(horn(.7, (110, 139)), "fogged", 2, .35, .4)
    P(horn(.55, (554, 698)), "train", 0, .55, .3)
    for b in range(4):
        P(chuff(b), "train", b, 1.2, .3); P(chuff(b + 9, .6), "train", b + .5, 1.0, .3)
    for b in range(8):
        P(tock(b % 2 == 0), "mins", b * .5, 1.5)
    for b in range(4):
        P(flame(b), "eight", b, 1.0, -.3 + .2 * b)
    for b in range(4):
        P(step(70 + b), "fence", .25 * b, .8)
    P(ring(((1900, .5, .03), (900, .5, .03)), .2), "fence", 1, 1.4, -.4); P(ring(((2000, .5, .03), (950, .5, .03)), .2), "fence", 1.12, 1.4, .4)
    for b in range(4):
        P(slam(80 + b), "ask", b, .9, (-.3, .3)[b % 2]); P(knock(90 + b), "again_", b, 1.0); P(tock(b % 2 == 0), "again_", b + .5, 1.0)
    P(la.whoosh(.5, 700, 4000, 3), "papers", 0, 1.1); P(la.whoosh(.5, 700, 4000, 4), "papers", 2, 1.1); P(slam(85), "papers", 0, .7)
    for b in range(8):
        P(tock(b % 2 == 0), "stare", b * .5, 1.9)
    for b in range(6):
        P(step(100 + b, 1.2), "walk_", b * .5, .9, (-.3, .3)[b % 2])
    P(slam(110), "walk_", 3, 1.8)
    for b in range(4):
        P(flame(20 + b), "candles", b, .8, (-.5, .5)[b % 2]); P(shave(.36, 10 + b), "shop", b, 1.0, (-.15, .15)[b % 2]); P(tock(b % 2 == 0), "last_", b, 1.0, -.2)
    P(ring(((523, .5, .5), (1046, .3, .4), (1310, .2, .25)), 1.2), "candles", 0, .5)
    return s


if __name__ == "__main__":
    a, _ = phonk.score(); s = sounds(); t = np.arange(N) / SR
    a = a[:N] * np.interp(t, [0, B(5), B(5, 3.9), B(8), B(8, .03), B(14, 3.98), B(15), B(16, 3.9), B(17), B(21, 3.9), B(22), B(24, 3.95), B(25), B(25, 3.9), B(26), B(29)], [1.12, 1.12, 1.0, 1.0, 1.14, 1.14, .95, .85, .72, .76, .90, 1.05, .72, .72, .95, .95])[:, None]
    mix = a + s[:N] * 10 ** ((I(a) - 8.5 - I(s)) / 20); mix *= np.clip((DUR - t) / .10, 0, 1)[:, None]
    for _ in range(4):
        mix = g.limit(mix * 10 ** ((-12.5 - I(mix)) / 20), ceil_db=-2.6)
    g.write_wav24(sys.argv[1], mix); r = lambda x, i: 20 * np.log10(np.sqrt((x[int(B(i) * SR):int(B(i + 1) * SR)] ** 2).mean()) + 1e-9)
    print(f"{I(mix):.1f} LUFS, peak {g.true_peak_db(mix):.1f} dBTP"); print("bars", " ".join(f"{r(mix, i):.0f}" for i in range(30))); print("sfx ", " ".join(f"{r(s, i) - r(a, i) + I(a) - 8.5 - I(s):.0f}" for i in range(30)))
