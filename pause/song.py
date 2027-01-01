"""Two Minutes: the score, every sound and the mix. Nothing here comes from a recording except the voices.
   python3 song.py STEMDIR OUT.wav      (stems from track.py; SONG_KEEP=folder keeps the long parts)

THE TUNE   eight bars of a cheerful old game, in C. It is cut off one note before it gets home, when the boy presses pause.
           It comes back as brass on the bridge, as strings in the air, as a slow piano on the ledge. The note it was
           missing is the last thing in the film."""
import importlib.util, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); X = os.path.join(HERE, "../extra")


def _load(n, f, first=None):
    keep = list(sys.path); sys.path = ([first] if first else []) + [p for p in sys.path if os.path.abspath(p or ".") != HERE]
    for k in ("script", "groove"): sys.modules.pop(k, None)
    s = importlib.util.spec_from_file_location(n, f); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); sys.path = keep; sys.modules.pop("script", None); return m


mu, ba = _load("mu", os.path.join(X, "music.py"), X), _load("ba", os.path.join(HERE, "../bell/audio.py"), os.path.join(HERE, "../bell"))
sc = _load("pause_script", os.path.join(HERE, "script.py")); SH, BEAT, SAID = sc.SH, sc.BEAT, sc.SAID
SR, ta, smooth, lp, hp, bp, fade, rng, la, g, lead, kick, snare, crash, sub, midi = mu.SR, mu.ta, mu.smooth, mu.lp, mu.hp, mu.bp, mu.fade, mu.rng, mu.la, mu.g, mu.lead, mu.kick, mu.snare, mu.crash, mu.sub, mu.midi
put, key, strings, solo, drum, spic, pizz, ostinato, brass, choir = mu.put, ba.key, ba.strings, ba.solo, ba.drum, ba.spic, ba.pizz, ba.ostinato, ba.brass, ba.choir
peq = g.peq
DUR = sc.TOTAL / sc.FPS; N = int(DUR * SR); PAD = 5 * SR; bus = lambda: np.zeros((N + PAD, 2))
S0 = {k: v["start"] / 24 for k, v in SH.items()}; at = lambda s, l: S0[s] + SAID[s][l]["t"]
TP, TU = 3.5, 9.0
TUNE = [(0, 67), (.5, 72), (1, 76), (1.5, 74), (2, 72), (2.5, 74), (3, 76), (3.5, 79), (4, 81), (5, 79), (5.5, 76), (6, 74), (6.5, 76), (7, 74), (8, 72)]
C_, G_, A_, F_ = (36, 48, 55, 60, 64), (43, 50, 55, 59, 62), (45, 52, 57, 60, 64), (41, 48, 57, 60, 65)


def box(n, sec=2.2, v=1.0):
    """a music box, a little old"""
    t = ta(sec); f = midi(n); r = rng("box", n); w = 1 + .0012 * np.sin(2 * np.pi * .9 * t + r.uniform(0, 6)); ph = 2 * np.pi * np.cumsum(f * w) / SR
    return fade((np.sin(ph) * np.exp(-t / .9) + .45 * np.sin(3.98 * ph) * np.exp(-t / .16) + .18 * np.sin(9.1 * ph) * np.exp(-t / .03)) * .28 * v, .001, .2)


def score():
    d, m, q = bus(), bus(), bus()
    # ---- the old game, as it was: 1 3/4 bars, then his thumb
    for b, n in TUNE:
        if b < 7: put(m, lead(n, .17, True), b * BEAT, .62, -.1); put(m, lead(n, .17, True), b * BEAT + .19, .16, .5); put(m, lead(n - 12, .12, True), b * BEAT, .22, .2)
    for b in range(7):
        put(d, kick(), b * BEAT, .42) if b % 2 == 0 else put(d, snare(), b * BEAT, .26)
        put(m, sub((36, 36, 43, 43, 41, 41, 43)[b] + 0, .22, 1.6), b * BEAT, .50)
        for h in (0, .5): put(d, la.hat(b * 2 + int(h * 2), False), (b + h) * BEAT, .34, .3)
    for x in (d, m): x[int(TP * SR):] = 0
    # ---- nineteen years: the same notes, falling out of a music box, slower and slower
    t = TP + 1.25
    for i, (b, n) in enumerate(TUNE[:7]): put(q, box(n + 12 - (i > 4) * 12, 2.4), t, .50 - .035 * i, (-.3, .3)[i % 2]); t += .42 * 1.13 ** i
    choir(q, (45, 52, 60, 64), TP + 1.2, TU - .4, .22, 1.6, .9)
    # ---- play
    strings(m, [(TU + .05, A_), (TU + 1.5, F_), (TU + 2.5, G_)], S0["run"], lambda T: .35 + .6 * smooth(TU, TU + 3.3, T), 1.0); ostinato(m, TU + 1.5, S0["run"], .125, [(45, 52, 57), (43, 50, 55)], .4, .95, gain=1.5)
    put(d, la.boom(1, 40, .9), TU + .95, 1.0)
    for i, b in enumerate((3, 4, 5, 5.5, 6, 6.25, 6.5, 6.75)): put(d, drum(.55 + .06 * i, 52, .3, i), TU + b * BEAT, 1.0)
    # ---- the bridge: five bars, flat out
    R0 = S0["run"]; ch = [A_, F_, C_, G_, A_]; mute = lambda a, z: 1
    for k, c in enumerate(ch):
        o = R0 + 2 * k; ostinato(m, o, o + 2, .125, [(c[1], c[2], c[3])], .85, .95, gain=1.45); put(d, la.boom(k, 42, .6), o, .55)
        for b in range(4):
            put(d, kick(), o + b * BEAT, .80); put(d, drum(.8, 58, .28, b), o + b * BEAT, .5)
            if b % 2: put(d, snare(), o + b * BEAT, .55)
            for h in (.5, .75): put(d, drum(.5, 78, .18, int(h * 4)), o + (b + h) * BEAT, .42, .3)
        put(m, sub(c[0] - (12 if c[0] > 42 else 0), 1.8, 2.0), o, .55)
    strings(m, [(R0 + 2 * k, c) for k, c in enumerate(ch)], S0["fly"] + .1, lambda T: .72 + 0 * T, .8)
    hero = [(0, 64), (1, 69), (2, 72), (3, 71), (3.5, 69), (4, 69), (5, 67), (5.5, 65), (6, 69), (8, 67), (9, 72), (10, 76), (11, 74), (11.5, 72), (12, 74), (14, 71), (15, 74), (16, 76), (18, 79), (19, 77)]
    brass(m, [(R0 + b * BEAT, (n, n - 12)) for b, n in hero if b < 20], S0["fly"] + .1, lambda T: .62 + .25 * smooth(R0 + 6, R0 + 10, T), 1.55)
    # ---- the air: wide open, then it comes back for them
    Y0 = S0["fly"]; cy = [(0, F_), (2, C_), (4, G_), (6, A_), (7.5, (38, 50, 57, 62, 65)), (9, G_), (10.5, (43, 50, 55, 62, 67))]
    strings(m, [(Y0 + a, c) for a, c in cy], S0["sit"] - .15, lambda T: np.interp(T, [Y0, Y0 + 1, Y0 + 4, Y0 + 6.5, Y0 + 9, Y0 + 11.8], [.9, .8, .55, .6, .95, 1.0]), 1.05); choir(m, (53, 60, 65, 69), Y0, Y0 + 4.2, .9, .5, .8); choir(m, (55, 62, 67, 74), Y0 + 9, Y0 + 12, 1.1, .8, .5)
    soar = [(0, 77), (1.5, 76), (2, 72), (4, 79), (5.5, 76), (6, 74), (8, 74), (10, 71), (11, 74), (12, 72)]
    brass(m, [(Y0 + b * BEAT, (n - 12,)) for b, n in soar], Y0 + 6.9, lambda T: np.interp(T, [Y0, Y0 + 1, Y0 + 3, Y0 + 5], [.8, .7, .5, .35]), 1.3)
    for b in (0, 3, 4, 7): put(d, la.boom(b, 44, .8), Y0 + b * BEAT, .75 if b in (0, 4) else .45)
    for b in range(14): put(m, pizz((60, 64, 67, 72)[b % 4] + (0, 2)[b // 8], .7, b), Y0 + 1 + b * .25, .55, (-.4, .4)[b % 2]) if b < 12 else None
    for k in range(16):
        o = Y0 + 7.5 + k * .25
        if o < Y0 + 11.5: put(d, drum(.6 + .03 * k, 56 if k % 4 == 0 else 74, .28, k), o, 1.0); put(m, spic((50, 57, 62, 57)[k % 4], .95, k), o, 1.5); put(m, spic((50, 57, 62, 57)[k % 4] + 12, .8, k), o + .125, 1.0)
    put(d, la.boom(9, 38, 1.2), Y0 + 7.5, 1.0); put(d, la.boom(10, 38, 1.0), Y0 + 9.5, .9)
    # ---- the ledge: the tune, slowly, on a piano with a blanket over it. it stops when nobody knows what to say
    Z0 = S0["sit"]; sl = lambda b: Z0 + .6 + b * 1.0
    for b, n in TUNE[:9]:
        t = sl(b)
        if t < at("sit", "y6") + 1.9: key(q, t, n, .34, 1.9, 1.25)
    for a, c in ((.6, (48, 55)), (2.6, (45, 52)), (4.6, (41, 53)), (7.1, (43, 50))): [key(q, Z0 + a + .03 * i, n, .26, 2.8, 1.1) for i, n in enumerate(c)]
    a9, a10, mb = at("sit", "a9"), at("sit", "a10"), at("sit", "m2b")
    strings(q, [(a9 - .6, (45, 52, 57, 60, None)), (a9 + 1.6, (41, 48, 57, 60, None)), (a10, (43, 50, 55, 59, None)), (a10 + 1.5, (43, 50, 55, 60, None))], mb - .1, lambda T: .10 + .22 * smooth(a9, a10 + 2.4, T), .9)
    for i, (x, n) in enumerate(((0, 64), (1.0, 62), (2.0, 60), (3.0, 57), (a10 - a9 + .2, 59), (a10 - a9 + 1.2, 62))): key(q, a9 + x, n + 12, .24, 2.0, .9)
    # ---- the rest of the sentence
    cs = [(mb - .05, C_), (mb + 1.6, (40, 52, 55, 60, 67)), (mb + 3.0, F_), (S0["door"] + 1.0, (38, 50, 57, 60, 65)), (S0["door"] + 2.5, G_), (S0["door"] + 4.0, A_), (S0["door"] + 5.2, F_), (S0["door"] + 6.2, (43, 50, 55, 60, 62))]
    strings(q, cs, S0["door"] + 7.0, lambda T: np.interp(T, [mb, mb + 2.5, mb + 4.5, S0["door"] + 3, S0["door"] + 5, S0["door"] + 7], [.20, .30, .46, .50, .36, .22]), .80); choir(q, (48, 60, 64, 67), mb - .2, mb + 3.2, .50, 1.0, 1.4); choir(q, (53, 60, 65, 69), mb + 2.8, S0["door"] + 2.6, .40, 1.2, 1.2)
    D0 = S0["door"]
    for b, n in TUNE[:-1]: t = D0 - .2 + b * .98; key(q, t, n, .42, 1.8, 1.25); put(q, box(n + 12, 1.8), t + .01, .30, .25); [key(q, t, n - 12, .28, 1.5, .8) if b in (0, 2, 4, 6) else None]
    h = D0 + 7.15  # home
    for i, n in enumerate((36, 48, 55, 64, 72)): key(q, h + .02 * i, n, .42, 2.6, 1.3)
    put(q, box(84, 2.4), h, .6); choir(q, (48, 55, 60, 64), h - .5, DUR, .45, .6, .5)
    for b_, s in ((d, .10), (m, .20), (q, .42)):
        w = g.verb(b_ * s, "lift_hall", 1.0); k = min(len(w), len(b_)); w = w[:k]
        if b_ is not q: w[int(TP * SR):int((TU) * SR)] *= np.exp(-np.arange(int((TU) * SR) - int(TP * SR)) / SR / .10)[:, None]  # paused is paused
        b_[:k] += w
    return d * .9 + m + q * 2.0


def chirp(seed=0, angry=False):
    r = rng("ch", seed); out = np.zeros(int(.5 * SR))
    for k in range(3 if not angry else 2):
        t = ta(.07 if not angry else .13); f = (3200 + 900 * r.uniform() + (1500 if not angry else -1400) * t / t[-1]); x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * t / t[-1]) ** .7; i = int(k * .12 * SR); out[i:i + len(x)] += x * .35
    return out


def ding(k=0):
    t = ta(.7); f = midi((84, 86, 88, 91)[k % 4]); return fade(sum(a * np.sin(2 * np.pi * f * h * t) * np.exp(-t / d_) for h, a, d_ in ((1, .6, .22), (2, .3, .12), (3.01, .2, .05))) * .32, .001, .1)


def click(up=False):
    t = ta(.16); r = rng("ck", up); return fade((np.sin(2 * np.pi * (190 if not up else 260) * t) * np.exp(-t / .03) + bp(r.standard_normal(len(t)), 1500, 6000, 2) * np.exp(-t / .004) * 1.4 + np.sin(2 * np.pi * 1250 * t) * np.exp(-t / .012) * .6) * .8, 0, .04)


def step(seed=0, v=1.0):
    r = rng("st", seed); t = ta(.18); return fade((np.sin(2 * np.pi * (80 + 45 * np.exp(-t / .02)) * t) * np.exp(-t / .04) + bp(r.standard_normal(len(t)), 600, 3200, 2) * np.exp(-t / .018) * .7) * .6 * v, 0, .03)


def wind(sec, lo=160, hi=900, seed=0, sway=.35):
    t = ta(sec); r = rng("w", seed); n = np.stack([bp(r.standard_normal(len(t)), lo, hi, 2) for _ in (0, 1)], 1); e = 1 - sway + sway * np.sin(2 * np.pi * .23 * t + seed) * np.sin(2 * np.pi * .61 * t + 2 * seed); return n * e[:, None] * .5


def water(sec, seed=0):
    t = ta(sec); r = rng("wa", seed); return np.stack([bp(r.standard_normal(len(t)), 350, 7000, 1) for _ in (0, 1)], 1) * .5


def shimmer(sec, seed=0, lo=84, hi=103, n=26):
    r = rng("shi", seed); out = np.zeros((int((sec + 1.6) * SR), 2)); sc_ = [x for x in range(lo, hi) if x % 12 in (0, 2, 4, 7, 9)]
    for k in range(n): x = box(int(r.choice(sc_)), 1.4, r.uniform(.25, .7)); i = int(r.uniform(0, sec) * SR); p = r.uniform(.15, .85); out[i:i + len(x)] += np.stack([x * p, x * (1 - p)], 1)[:len(out) - i]
    return out * .5


def roar(sec=1.6, f=1.0, seed=2):
    x = ba._groan(sec, f, seed); x = x if x.ndim == 1 else x.mean(1); t = np.arange(len(x)) / SR; r = rng("ro", seed); return np.tanh(2.2 * x / (np.abs(x).max() + 1e-9) + lp(r.standard_normal(len(x)), 420, 2) * 1.2 * np.sin(np.pi * np.clip(t / sec, 0, 1))) * .8


def sounds():
    s = bus(); P = lambda x, k, t=0.0, v=1.0, pan=0.0: put(s, x, S0[k] + t, v, pan)
    env = lambda x, *pts: x * np.interp(np.arange(len(x)) / SR, *zip(*pts))[:, None]
    # the boy's game
    P(env(wind(3.5, 300, 1400, 1), (0, .5), (1.7, .5), (2.0, 1.2), (3.5, 1.3)), "leap", 0, .35)
    for k in range(6): P(step(k, .9), "leap", .05 + k * .285, .7, (-.2, .2)[k % 2])
    for k in range(3): P(ding(k), "leap", (1.0, 2.5, 4.0)[k] / 3.31 - .04, .8, -.2)
    P(la.whoosh(.6, 300, 2200, 1), "leap", 1.7, .9); P(la.rumble(1.4) if hasattr(la, "rumble") else ba.rumble(1.4, 1), "leap", 2.1, .9, .3); P(roar(1.2, 1.1, 3), "leap", 2.45, 1.0, .35); P(crash(3, .7), "leap", 2.3, .6, .4)
    s[int((TP + .01) * SR):] = 0; P(click(), "leap", TP - .03, 1.6)
    # nobody here
    P(env(wind(5.5, 120, 520, 5, .5), (0, 0), (1.2, .45), (4.6, .45), (5.3, 0)), "leap", TP, .32)
    for k in range(4): P(la.whoosh(.75, 160, 800, 20 + k), "leap", 5.05 + .75 * k, .35, (-.5, .5)[k % 2])
    for t_, a in ((6.95, False), (7.5, False), (8.1, True)): P(chirp(int(t_ * 10), a), "leap", t_, .55, -.25)
    P(click(True), "leap", TU - .03, 1.6)
    P(la.whoosh(.7, 200, 2600, 3), "leap", TU, 1.4); P(crash(8, 1.1), "leap", TU + .22, 1.5, .3); P(roar(1.3, .9, 4), "leap", TU + .3, 1.3, .3); P(step(40, 1.6), "leap", TU + .95, 1.6); P(crash(9, .5), "leap", TU + .97, .9, -.2); P(chirp(81, True), "leap", TU + 1.6, .5, -.2)
    # the bridge
    P(env(wind(10, 220, 1300, 7), (0, .3), (1.8, .8), (9, .9), (10, 1.3)), "run", 0, .30)
    for k in range(25): P(step(50 + k, 1.0), "run", 1.75 + k * .2857, .55, (-.15, .15)[k % 2]); P(step(90 + k, 1.0), "run", 1.9 + k * .2857, .38, -.1)
    for t_, v, pn in ((1.35, 1.2, .6), (2.1, .8, .3), (2.9, 1.1, -.4), (3.6, .9, -.5), (7.25, 1.1, -.4), (8.1, 1.5, .3), (8.35, 1.0, .1), (8.7, .8, 0)): P(crash(int(t_ * 30), v), "run", t_, v, pn); P(ba.rocks(1.0, 26, int(t_ * 9)), "run", t_ + .1, .7 * v, pn)
    P(roar(1.9, .85, 5), "run", 1.5, 1.4, .3); P(ba.rumble(3.2, 3), "run", 1.3, 1.2); P(roar(1.5, .95, 6), "run", 8.0, 1.5, .3); P(ba.rumble(2.0, 4), "run", 7.2, 1.2)
    for k, t_ in enumerate((2.3, 2.65, 3.0, 5.2, 5.5, 5.8)): P(ding(k), "run", t_, .5, .3)
    P(la.whoosh(.8, 250, 2000, 8), "run", 8.75, 1.2); P(click(), "run", 9.5, .9); P(la.whoosh(.5, 400, 3000, 9), "run", 9.55, 1.0)
    # the air
    P(env(wind(12, 260, 1700, 9, .25), (0, 1.3), (1.4, 1.5), (3, .8), (6.5, .75), (8, 1.1), (11, 1.2), (12, .6)), "fly", 0, .46)
    for k, t_ in enumerate((.9, 2.2, 3.4, 5.0, 6.4, 8.3, 10.2)): x = ta(.28); P(fade(bp(rng("cr", k).standard_normal(len(x)) * (np.sin(2 * np.pi * 34 * x) > .5), 500, 1800, 2) * .5, .03, .08), "fly", t_, .5, (-.4, .4)[k % 2])
    for k in range(6): P(ding(k), "fly", 1.7 + .19 * k, .45, .35)
    P(la.whoosh(.7, 200, 1600, 12), "fly", 3.8, 1.2); P(la.whoosh(.5, 300, 1800, 13), "fly", 5.1, .6, .5); P(chirp(5), "fly", 4.85, .7, -.1); P(chirp(6, True), "fly", 7.15, .6, -.1)
    P(ba.rumble(2.6, 6), "fly", 6.4, 1.5, .3); P(la.whoosh(1.0, 150, 1500, 14), "fly", 6.7, 1.5, .4); P(roar(1.9, .8, 7), "fly", 7.1, 1.7, .3); P(crash(70, 1.3), "fly", 9.62, 1.6, .2); P(roar(1.2, 1.0, 8), "fly", 9.9, .8, -.3)
    P(env(water(4.2, 1), (0, 0), (1.6, .25), (2.9, .9), (3.25, 1.6), (3.6, .9), (4.2, 0)), "fly", 8.9, .9); P(la.boom(4, 60, .5), "fly", 11.95, .5)
    # the ledge
    P(env(wind(31, 110, 480, 11, .5), (0, .5), (3, .4), (26, .4), (31, 0)), "sit", 0, .26); P(env(water(22, 3), (0, .25), (2, .05), (22, .04)), "sit", 0, .30)
    for k in range(6): x = ta(1.9); P(fade(lp(rng("sn", k).standard_normal(len(x)), 240, 2) * np.sin(np.pi * x / 1.9) ** 2 * (1 + .6 * np.sin(2 * np.pi * 27 * x)) * .8, .1, .2), "sit", 1.2 + 3.3 * k, .45, -.5)
    for t_ in (3.3, 9.1, 15.5): P(chirp(int(t_ * 7)), "sit", t_, .22, -.3)
    o, mb = SAID["sit"]["a10"]["t"] + 1.9, SAID["sit"]["m2b"]["t"]; P(shimmer(.8, 1, n=12), "sit", o, .8, -.2); P(shimmer(3.4, 2, n=34), "sit", mb - .1, .6); x = la.whoosh(2.4, 90, 420, 15); P(x, "sit", mb - .1, .9); P(la.whoosh(1.4, 200, 1200, 16), "sit", mb + 1.3, .5)
    # the door
    for k in range(8): P(step(200 + k, 1.2), "door", .05 + .11 * k, .35, .1)
    for k in range(8): P(step(220 + k, .9), "door", 2.15 + .667 * k, .40, (-.12, .12)[k % 2])
    P(shimmer(1.0, 4, n=16), "door", 5.4, .9); P(chirp(99), "door", 1.55, .45, -.3)
    for k in range(8): P(ba_tick(k), "door", 4.5 + .5 * k, .10 + .05 * min(k, 4), .3)
    P(mu.clink(), "door", 4.75, .30, .15); P(mu.clink(), "door", 6.95, .22, .15)
    return s


def ba_tick(k):
    t = ta(.1); f = (2300, 1900)[k % 2]; return fade((np.sin(2 * np.pi * f * t) * np.exp(-t / .008) + np.sin(2 * np.pi * 760 * t) * np.exp(-t / .014)) * .7, 0, .02)


PLACE = dict(mum=(.55, 4200, .25, -3.5), mum2=(.38, 14000, 0, 1.5), kid=(.05, 14000, 0, 0), you=(.05, 14000, 0, -.5), ace=(.085, 14000, -.06, .5))  # room, top, pan, dB


def voices(stem):
    import soundfile as sf
    v, send, dry = bus(), bus(), np.zeros(N + PAD)
    for w, (rv, top, pan, db) in PLACE.items():
        x, sr = sf.read(os.path.join(stem, w + ".wav")); assert sr == 48000
        if sr != SR: from scipy.signal import resample_poly; from math import gcd; k = gcd(SR, sr); x = resample_poly(x, SR // k, sr // k)
        x = np.pad(x, (0, max(0, N + PAD - len(x))))[:N + PAD]; x = hp(x, 75, 2); x = peq(peq(x, 210, 1.6 if w == "ace" else .8, .8), 3300, 2.2, .9)
        if top < 9000: x = lp(x, top, 2)
        e = np.sqrt(lp(x ** 2, 12, 1).clip(1e-9)); x = x * np.clip((.10 / np.maximum(e, .02)) ** .28, .75, 1.5) * 10 ** (db / 20); dry += x; put(v, x, 0, 1.0, pan); put(send, x, 0, rv, pan * .5)
    w = g.verb(send, "lift_hall", 1.0); k = min(len(v), len(w)); v[:k] += w[:k]; i = int(TP * SR); v[i:i + int(1.0 * SR)] *= np.exp(-np.arange(int(1.0 * SR)) / SR / .05)[:, None]; return v, dry


def main(stem, out):
    import multiprocessing as mp
    with mp.get_context("fork").Pool(2) as p: a, b = p.apply_async(score), p.apply_async(sounds); mus, fx = a.get(), b.get()
    v, dry = voices(stem); I = lambda q: g.integrated(q[:N]); fit = lambda d, n: np.pad(d, (0, max(0, n - len(d))), mode="edge")[:n]
    dm, df = fit(la.duck_env(dry, 8.0), N + PAD)[:, None], fit(la.duck_env(dry, 5.0), N + PAD)[:, None]; lv, lm, lf = I(v), I(mus), I(fx)
    mus, fx = mus * dm * 10 ** ((lv - 2.5 - lm) / 20), fx * df * 10 ** ((lv - 7.0 - lf) / 20)
    from scipy.signal import butter, sosfiltfilt, oaconvolve; band = butter(3, (250, 4500), "bandpass", fs=SR, output="sos"); vb, rb = sosfiltfilt(band, v[:N].mean(1)), sosfiltfilt(band, (mus + fx)[:N].mean(1)); dip = np.zeros(N + PAD); lev = lambda x, a, z: 20 * np.log10(np.sqrt((x[int(a * SR):int(z * SR)] ** 2).mean()) + 1e-9)
    for n in SAID:  # where the bed crowds the words, the bed gives way
        for l, q in SAID[n].items(): a = max(0, S0[n] + q["t"]); z = S0[n] + q["t"] + len(q["a"]) / 24; i, j = int(max(0, a - .15) * SR), int((z + .12) * SR); dip[i:j] = np.maximum(dip[i:j], np.clip(13 - lev(vb, a, z) + lev(rb, a, z), 0, 12))
    h = np.hanning(int(.34 * SR)); dip = 10 ** (-oaconvolve(dip, h / h.sum(), "same") / 20)[:, None]; mus, fx = mus * dip, fx * dip
    mix = (v + mus + fx)[:N]; mix *= 10 ** ((-14.0 - I(mix)) / 20); mix = g.limit(mix, ceil_db=-1.5); mix *= np.clip((DUR - np.arange(N) / SR) / .35, 0, 1)[:, None]; g.write_wav24(out, mix)
    r = lambda x, a, z: 20 * np.log10(np.sqrt((x[int(a * SR):int(z * SR)] ** 2).mean()) + 1e-9); print(f"mix {I(mix):.1f} LUFS, peak {g.true_peak_db(mix):.1f} dBTP"); k0 = 10 ** 0
    for n, l in ((n, l) for n in SAID for l in SAID[n]):
        q = SAID[n][l]; a = max(0, S0[n] + q["t"]); z = S0[n] + q["t"] + len(q["a"]) / 24; bd = (mus + fx)[:N]
        from scipy.signal import butter, sosfiltfilt; band = butter(3, (250, 4500), "bandpass", fs=SR, output="sos"); f = lambda x: 20 * np.log10(np.sqrt((sosfiltfilt(band, x[int(a * SR):int(z * SR)].mean(1)) ** 2).mean()) + 1e-9); print(l, f"{f(v) - f(bd):+.0f}", end="  ")
    print(); print("per second", " ".join(f"{r(mix, k, k + 1):.0f}" for k in range(int(DUR))))


if __name__ == "__main__": main(*sys.argv[1:])
