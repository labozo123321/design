"""The soundtrack of The Bellkeeper: score, bells, foley, the dialogue mix. Every sound but the voices is made here.
   python3 audio.py VOICE.wav OUT.wav

THE SCORE  low strings, horns, a felt piano, big drums, in D minor. Three short repeated notes are his father's: the piano plays them
           with the bell, the horns when he lifts the hammer, and nobody plays them at the end. The door does.
SILENCE    after the note, everything stops but the wind."""
import importlib.util, json, math, os, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
_s = importlib.util.spec_from_file_location("film_audio", os.path.join(HERE, "../film/audio.py"))
fa = importlib.util.module_from_spec(_s); _s.loader.exec_module(fa)
la, lv, da, g = fa.la, fa.lv, fa.da, fa.g
SR, rng, ta, midi, smooth, lp, hp, bp, peq, fade, pan2 = fa.SR, fa.rng, fa.ta, fa.midi, fa.smooth, fa.lp, fa.hp, fa.bp, fa.peq, fa.fade, fa.pan2
TL = json.load(open(os.path.join(HERE, "timeline.json")))
DUR = TL["frames"] / TL["fps"]
N = int(round(DUR * SR)); PAD = SR * 5
fa.N, fa.PAD = N, PAD
S0 = {k: v["start"] / 24 for k, v in TL["shots"].items()}
LEN = {k: v["frames"] / 24 for k, v in TL["shots"].items()}
EV = {k: {e: S0[k] + t for e, t in v["ev"].items() if isinstance(t, float)} for k, v in TL["shots"].items()}
L = TL["lines"]
s_, e_ = (lambda i: L[i]["s"]), (lambda i: L[i]["e"])
bus, put, key, strings, solo, drum, spic, pizz, ostinato = fa.bus, fa.put, fa.key, fa.strings, fa.solo, fa.drum, fa.spic, fa.pizz, fa.ostinato
HIT = EV["s30"]["hit"]
KNOCK = [EV["s39"][k] for k in ("d1", "d2", "d3")]


# ------------------------------------------------------------------------------------------ bells
def bell(f=130, sec=6.0, bright=1.0, tau=2.6, seed=0):
    """a church bell: hum, prime, a minor tierce, quint, nominal, and the clang that dies first"""
    r = rng("bell", seed, int(f))
    t = ta(sec)
    x = np.zeros((len(t), 2))
    for q, a, d in ((.5, .55, 1.7), (1, .60, 1.0), (1.19, .52, .85), (1.5, .30, .55), (2.0, .75, .55), (2.52, .26, .32), (2.67, .22, .30), (3.01, .34, .24), (4.02, .28, .16), (5.35, .20, .10), (6.8, .13, .07), (8.3, .09, .05)):
        for b in (-1, 1):  # every partial of a real bell is a pair, and beats
            w = a * (bright if q > 2.2 else 1) * np.sin(2 * np.pi * (f * q + b * .18 * (1 + q * .4)) * t + r.uniform(0, 6)) * np.exp(-t / (tau * d))
            x[:, 0] += w * (.5 + .16 * b); x[:, 1] += w * (.5 - .16 * b)
    c = bp(r.standard_normal(len(t)), 1800, 7000, 2) * np.exp(-t / .012) * .5 * bright
    return fade(x * smooth(0, .002, t)[:, None] + c[:, None], 0, .4) * .16


def horn(notes, end, dyn, seed=0):
    """[(t, midi)] a section of horns, legato: brighter as it gets louder. returns (start, signal)"""
    t0 = notes[0][0]
    t = ta(end - t0 + .5)
    T = t + t0
    f = np.full(len(t), float(notes[0][1]))
    for (a, n), (b, m) in zip(notes, notes[1:]):
        f += (m - n) * smooth(b - .03, b + .05, T)
    e = np.array(dyn(T)) * smooth(t0, t0 + .09, T) * (1 - smooth(end - .25, end + .15, T))
    for a, n in notes[1:]:
        e = e * (1 - .35 * np.exp(-((T - a) / .045) ** 2))
    x = np.zeros(len(t))
    for d in (-7, 0, 6):
        r = rng("horn", seed, d)
        ph = 2 * np.pi * np.cumsum(midi(f + d / 100 + .05 * np.sin(2 * np.pi * (4.7 + d * .03) * t + r.uniform(0, 6)) * smooth(t0 + .4, t0 + 1.0, T))) / SR
        for h in range(1, 15):
            x += np.sin(ph * h + r.uniform(0, 6)) * np.exp(-(h - 1) * (1.05 - .80 * np.clip(e, 0, 1))) / 3
    x = peq(peq(x, 420, 3, .8), 1500, 2, 1.2)
    return t0, fade(lp(x * e, 5200, 1), .005, .2) * .16


def brass(m, seq, end, dyn, gain=1.0):
    n = max(len(c) for _, c in seq)
    for v in range(n):
        ns = [(t, c[v]) for t, c in seq if v < len(c) and c[v]]
        if ns:
            ns = [ns[0]] + [b for a, b in zip(ns, ns[1:]) if a[1] != b[1]]
            t, x = horn(ns, end, dyn, v)
            put(m, x, t + .008 * v, gain * (.95 if v == 0 else .75), (-.35, .15, -.1, .4)[v % 4])


def choir(m, chord, t0, t1, gain=1.0, att=1.4, rel=1.2):
    put(m, la.pad_chord(chord, t1 - t0, 900, 3, att=att, rel=rel), t0, gain * .5)


def three(t0, st, f):
    for k in range(3):
        f(t0 + k * st, k)


def pulse(m, a, z, st, pat, chords, v0, v1, gain=1.0):
    """drums under a run"""
    n = int((z - a) / st)
    for i in range(n):
        c = pat[i % len(pat)]
        if c:
            put(m, drum(c * (v0 + (v1 - v0) * i / max(1, n)), 52 if c > .8 else 70, .30, i % 4), a + i * st, gain)


# ------------------------------------------------------------------------------------------ score
def rings():
    """every stroke of the bell on screen: (time, how hard, damped by a hand soon after)"""
    r = []
    t = EV["s02"]["b"]
    while t < S0["s04"] - .25:
        r.append((t, 1.0, 1.5)); t += 1.2
    r += [(EV["s04"]["three"] + .62 * k, .85, .95) for k in range(3)]
    q = S0["s07"] - .42 + 2.1 / 4  # the boy's rope, then the man's: a quarter and three quarters of the way through each swing
    r += [(t, .7, 1.3) for t in (q, q + 1.05) if S0["s07"] < t < S0["s07b"] - .05]
    q = S0["s07b"] - .42 + .6
    r += [(t, .9, 1.7) for t in (q, q + 1.2) if S0["s07b"] <= t < S0["s09"] - .1]
    return r


def score():
    m = bus()
    # the city, and what is under it
    a, b = .05, s_("n2") - .1
    strings(m, [(a, (38, 45, 50, 57, 62)), (s_("n1") + 1.0, (34, 46, 50, 58, 62))], b, lambda T: .24 + .36 * smooth(a, b, T), 1.0)
    choir(m, (50, 57, 62, 65), a, b + .3, .60, .9, .6)
    put(m, drum(1.0, 38, 1.1, 1), .10, .9); put(m, drum(.8, 38, 1.1, 2), s_("n1") + 1.0, .8)
    # the family: a piano figure that never quite finishes
    st = .29
    ch = [(50, 57, 62, 65), (46, 58, 62, 65), (41, 57, 60, 65), (48, 55, 60, 64)]
    a, z = s_("n2") - .1, EV["s04"]["three"] - .1
    for i in range(int((z - a) / st)):
        c = ch[(i // 6) % 4]
        key(m, a + i * st, (c[0], c[2], c[3], c[1], c[2], c[3])[i % 6], .30 + .08 * (i % 6 == 0), .8, .85)
    strings(m, [(a + 6 * st * k, (ch[k % 4][0] - 12, ch[k % 4][0], ch[k % 4][1], ch[k % 4][2], ch[k % 4][3])) for k in range(int((z - a) / (6 * st)) + 1)], z + .3, lambda T: .20 + .28 * smooth(a, z, T), .95)
    # his three, with the bell
    t3 = EV["s04"]["three"]
    three(t3, .62, lambda t, k: (key(m, t, 74, .40, 1.6), key(m, t, 62, .32, 1.6, .7)))
    # down the stair
    a, z = S0["s05"], S0["s07"]
    strings(m, [(a - .3, (31, 43, 50, 58, 62)), (a + 1.6, (29, 41, 48, 57, 60)), (S0["s06"] + .1, (33, 45, 49, 57, 61))], z + .05, lambda T: .36 - .12 * smooth(a, z, T), .95)
    key(m, a + .3, 69, .30, 2.6); key(m, a + 1.3, 65, .28, 2.8); three(S0["s06"] + .20, .55, lambda t, k: key(m, t, 74, (.24, .20, .14)[k], 1.6))
    # the same rope
    a, z = S0["s07"] - .05, S0["s12"] - .1
    solo(m, [(a, 57), (S0["s07b"], 58), (S0["s09"], 57), (S0["s09"] + 1.3, 53)], z, lambda T: .30 + .30 * smooth(a, S0["s09"], T) - .22 * smooth(S0["s09"] + 1.2, z, T), 1.0)
    strings(m, [(a, (34, 46, 53, 58, 62)), (S0["s09"] - .1, (31, 43, 50, 58, 62)), (S0["s09"] + 1.5, (33, 45, 52, 57, 61))], z, lambda T: .24 + .20 * smooth(a, S0["s09"], T) - .16 * smooth(S0["s09"] + .4, z, T), .95)
    for i in range(int((z - S0["s09"]) / .42)):
        c = ((43, 58, 62, 67), (45, 57, 61, 64))[(i // 5) % 2]
        key(m, S0["s09"] + i * .42, c[(0, 1, 3, 2, 1)[i % 5]], .24, 1.1, .72)
    # the king: a small, very pleased march
    a, z = S0["s12"], s_("k1") - .12
    st = 60 / 116 / 2
    for i in range(int((z - a) / st)):
        c = ((43, 59, 62, 67), (38, 57, 60, 66), (40, 59, 64, 67), (36, 60, 64, 67))[(i // 8) % 4]
        put(m, pizz(c[0] if i % 4 == 0 else c[1 + i % 3], .8 if i % 4 == 0 else .5, i), a + i * st, .55, .2)
        if i % 8 == 0:
            put(m, drum(.35, 72, .2, 2), a + i * st, .5)
    # the fire
    t, z = S0["s16"], S0["s20"]
    put(m, drum(1.0, 40, 1.0, 4), t, 1.0)
    brass(m, [(t, (38, 45, 50)), (t + .75, (34, 46, 53))], z + .02, lambda T: .56 + .22 * smooth(t, z, T), .9)
    strings(m, [(t, (38, 50, 57, 62, 65)), (t + .75, (34, 46, 58, 62, 65))], z + .15, lambda T: .62 * (1 - .8 * smooth(z - .15, z + .12, T)), .9)
    # dinner
    st = .36
    a, z = S0["s20"] + .05, S0["s21"] - .15
    c4 = [(41, 57, 60, 65), (46, 58, 62, 65), (43, 58, 62, 67), (48, 55, 64, 67)]
    for i in range(int((z - a) / st)):
        c = c4[(i // 6) % 4]
        key(m, a + i * st, (c[0], c[1], c[2], c[3], c[2], c[1])[i % 6], .30 + .06 * (i % 6 == 0), 1.0, .88)
    strings(m, [(a + 6 * st * k, (c4[k % 4][0] - 12, c4[k % 4][0], *c4[k % 4][1:])) for k in range(int((z - a) / (6 * st)) + 1)], z, lambda T: .18 + .18 * smooth(a, z, T), .95)
    # the breath, and he gets up
    br, up = EV["s21"]["br"], EV["s23"]["up"]
    put(m, la.pad_chord((26, 38), up - br + .4, 220, 3, att=.5, rel=.4), br - .1, .85)
    put(m, da.reverse_swell(1.1, (50, 53, 56, 62)), up - 1.1, .30)
    a, z = up, S0["s25"]
    for k, (n0, n1) in enumerate(((26, 27), (38, 39))):
        put(m, horn([(up, n0), (up + 1.1, n1)], z - .02, lambda T: .74 + .26 * smooth(up, up + 1.0, T), 5 + k)[1], up, 1.0, (-.2, .2)[k])
    brass(m, [(up, (50, 57, 62)), (up + .8, (51, 58, 63)), (up + 1.6, (53, 60, 65))], z - .02, lambda T: .60 + .38 * smooth(up, z, T), .95)
    choir(m, (62, 65, 69, 74), up + .1, z + .1, .80, .5, .4)
    for t, v in ((up, 1.2), (up + .8, 1.0), (up + 1.6, 1.0)):
        if t < z - .2:
            put(m, drum(v, 38, 1.0, int(t)), t, 1.0)
    # everybody runs; and one man does not
    a, z = S0["s25"], S0["s26"]
    st = .135
    for i in range(int((z - a) / st)):
        c = ((38, 45, 50), (39, 46, 51), (38, 45, 53), (37, 45, 52))[(i // 6) % 4]
        put(m, spic(c[i % 3], .8 if i % 3 == 0 else .5, i), a + i * st, 1.0, -.2 + .2 * (i % 3))
        if i % 3 == 0:
            put(m, drum(.65, 66, .22, i % 3), a + i * st, .75)
    a, z = S0["s26"], S0["s29"]
    strings(m, [(a, (38, 45, 50, 57, None)), ((a + z) / 2, (34, 46, 53, 58, 62))], z + .05, lambda T: .28 + .40 * smooth(a, z, T), 1.0)
    three(z - .95, .32, lambda t, k: (put(m, horn([(t, 62)], t + .24, lambda T: (.6 + .12 * k) * np.ones_like(T), k)[1], t, .85, -.1), put(m, drum(.7 + .1 * k, 50, .4, k), t, .8)))
    # the lift
    a, z = S0["s29"], HIT
    ostinato(m, a, z - .10, .135, [(33, 45, 52), (33, 45, 49), (33, 45, 57)], .6, 1.0, 1, 1.0)
    strings(m, [(a, (33, 45, 52, 57, 61)), ((a + z) / 2, (33, 45, 57, 64, 69))], z - .02, lambda T: .40 + .60 * smooth(a, z, T) ** 1.3, 1.0)
    brass(m, [(a, (45, 52, 57)), ((a + z) / 2, (45, 57, 64))], z - .03, lambda T: .40 + .58 * smooth(a, z, T) ** 1.4, .95)
    put(m, da.reverse_swell(1.4, (57, 61, 64, 69)), z - 1.4, .36)
    # and nothing at all, until somebody says something. his voice: held low, like the breath of a room
    a, z = s_("g1") + .3, S0["s38"]
    strings(m, [(a, (38, 45, None, None, None)), (s_("g2") - .1, (34, 46, 50, 58, None)), (s_("g2") + (e_("g2") - s_("g2")) * .6, (33, 45, 52, 57, 60))], z + .1, lambda T: .16 + .20 * smooth(a, e_("g2"), T), 1.0)
    three(e_("g2") - .05, .40, lambda t, k: key(m, t, 74, .18 - .03 * k, 1.8))
    # what he was doing down there. the theme, at last
    a, z = S0["s38"], S0["s39"]
    h = EV["s38"]["hold"]
    put(m, drum(1.0, 36, 1.2, 3), a + .02, .8); put(m, drum(1.2, 36, 1.2, 4), h, 1.0)
    strings(m, [(a, (46, 34, 58, 62, 65)), (h, (43, 31, 58, 62, 70)), ((h + z) / 2, (45, 33, 57, 64, 69))], z + .1, lambda T: .40 + .42 * smooth(a, h + .3, T) - .35 * smooth(z - .7, z, T), 1.05)
    brass(m, [(h, (43, 50, 58)), ((h + z) / 2, (45, 52, 57))], z - .1, lambda T: .50 + .10 * np.sin((T - h) * 2) - .35 * smooth(z - .7, z - .1, T), .8)
    choir(m, (62, 65, 70, 74), a + .1, z, .60, .7, .5)
    # the other side. no music under the knocks
    put(m, la.pad_chord((26, 33), max(.8, KNOCK[0] - S0["s39"] - .15), 200, 3, att=.6, rel=.3), S0["s39"], .60)
    # he knows that hand
    t = S0["s40"] + .05
    strings(m, [(t, (None, 50, None, None, None)), (s_("n14") + .1, (34, 46, 53, 58, None)), (e_("n14") - .1, (34, 46, 53, 62, 65))], S0["end"] - .05, lambda T: .14 + .55 * smooth(t, S0["end"], T) ** 1.4, 1.0)
    put(m, da.reverse_swell(1.2, (46, 58, 62, 65)), S0["end"] - 1.15, .26)
    # the card
    t = S0["end"] + .04
    put(m, drum(1.1, 38, 1.2, 7), t, 1.0)
    strings(m, [(t, (26, 38, 57, 62, 65)), (t + 1.3, (34, 46, 58, 62, 65)), (t + 2.2, (38, 50, 57, 62, 69))], DUR + .4, lambda T: .60 * (1 - .75 * smooth(t + 1.6, DUR + .2, T)), 1.0)
    brass(m, [(t, (38, 50, 57)), (t + 1.3, (34, 53, 58))], min(DUR, t + 2.6), lambda T: .62 * (1 - .8 * smooth(t + .5, t + 2.4, T)), .9)
    out = m.copy()
    wet = g.verb(m[: N + PAD].copy(), "lift_hall", 1.0)
    k = min(len(out), len(wet))
    out[:k] += .46 * wet[:k]
    # the silence is cut with scissors
    T = np.arange(len(out)) / SR
    out *= (1 - (smooth(HIT - .01, HIT + .02, T) * (1 - smooth(s_("g1") + .2, s_("g1") + .8, T))))[:, None]
    return out


# ------------------------------------------------------------------------------------------ sounds
def rumble(sec, seed=0, lo=22, hi=95):
    r = rng("rum", seed)
    t = ta(sec)
    x = bp(r.standard_normal(len(t)), lo, hi, 2)
    return x * (.65 + .35 * lp(r.standard_normal(len(t)), 5, 1) / .02).clip(.2, 1.6) / (np.abs(x).max() + 1e-9)


def rocks(sec, rate, seed=0, f=(180, 900)):
    """stone on stone, many times"""
    r = rng("rocks", seed)
    o = np.zeros((int(sec * SR) + SR, 2))
    for _ in range(int(sec * rate)):
        t = ta(.25)
        q = r.uniform(*f)
        x = (bp(r.standard_normal(len(t)), q, q * 3, 2) * np.exp(-t / r.uniform(.012, .05)) + .5 * np.sin(2 * np.pi * q * .6 * t) * np.exp(-t / .03)) * r.uniform(.2, 1) ** 2
        i = int(r.uniform(0, sec) * SR)
        o[i:i + len(x)] += pan2(x, r.uniform(-.8, .8))
    return o


def whoosh(sec, seed=0, lo=250, hi=2400):
    r = rng("wh2", seed)
    t = ta(sec)
    e = np.sin(np.pi * np.clip(t / sec, 0, 1)) ** 2.2
    return fade(bp(r.standard_normal(len(t)), lo, hi, 2) * e, .01, .02)


def fire(sec, seed=0):
    r = rng("fire", seed)
    t = ta(sec)
    x = bp(r.standard_normal(len(t)), 90, 700, 1) * (.7 + .3 * np.clip(lp(r.standard_normal(len(t)), 6, 1) / .02, -1, 1)) * .25
    for _ in range(int(sec * 13)):
        i = int(r.uniform(0, sec - .03) * SR)
        c = r.standard_normal(int(.02 * SR)) * np.exp(-np.arange(int(.02 * SR)) / SR / r.uniform(.001, .005)) * r.uniform(.1, 1) ** 2
        x[i:i + len(c)] += hp(c, 1200, 1) * .9
    return x


def sounds():
    s = bus()

    def bed(x, t0, t1, gain, pan=0, f=.12):
        n = int((t1 - t0) * SR)
        x = (x if x.ndim == 2 else pan2(x, pan))[:n].copy()
        k = min(int(f * SR), len(x) // 2)
        x[:k] *= np.linspace(0, 1, k)[:, None]; x[-k:] *= np.linspace(1, 0, k)[:, None]
        put(s, x, t0, gain)
    wind = lambda sec, k, lo=160, hi=900: la.noise_bed(sec, lo, hi, k)
    room = lambda sec, k: g.room_tone(sec, "night" if k % 2 else "first", k)
    cloth = lambda t, sec=.45, gain=1.0, k=1: put(s, g.cloth(sec, "cotton", k), t, 1.3 * gain)
    # over the city, and down through the ground
    bed(wind(S0["s02"] + 1, 1), 0, S0["s02"], .10); bed(rumble(S0["s02"] + 1, 1), .5, S0["s02"], .32, f=.6)
    put(s, whoosh(1.5, 3, 80, 700), .45, .30)
    put(s, whoosh(1.7, 1, 60, 420), 1.3, .22)  # he breathes
    for i, (t, v, tau) in enumerate(rings()):
        put(s, bell(130.8, 3.4, .95, tau, i % 3), t, .66 * v); put(s, drum(.5, 66, .2, 1), t, .3)
        put(s, g.creak(.4, 120, 190, i), t - .5, .20, .3)
    bed(wind(S0["s09"] - S0["s02"] + 1, 2), S0["s02"], S0["s09"], .07)
    for i in range(6):  # down the stair
        t = S0["s05"] + 1.0 + .31 * i
        if t < S0["s06"] + .4:
            put(s, lp(lv.thud(i), 1500 - 150 * i, 1), t, .40 * .86 ** i, -.2 + .1 * (i % 4))
    put(s, da.clank(3, .3), S0["s05"] + .75, .08, .3)
    bed(g.birds(LEN["s06"] + 1, .6, 5), S0["s06"], S0["s07"], .6, f=.3)
    # home
    a, z = S0["s09"], S0["s12"]
    bed(fire(z - a + 1, 1), a, z, .13, .3); bed(room(z - a + 1, 3), a, z, 1.0)
    put(s, lp(bell(130.8, 4, .2, 1.8, 1), 700, 1), a + .75, .34, -.5)  # his bell, from her table
    # the hall
    a, z = S0["s12"], S0["s16"]
    bed(room(z - a + 1, 7), a, z, 1.5); cloth(S0["s13"] + .3, .5, .6, 5); cloth(s_("k1") - .1, .3, .9, 6)
    # the fire
    a, z = S0["s16"], S0["s20"]
    bed(fire(z - a + 1, 3), a, z, .60, f=.05); bed(rumble(z - a + 1, 3, 40, 180), a, z, .30)
    for i in range(6):
        put(s, da.clank(i, .4), a + .1 + i * .26, .12, .2)
    x = lp(bell(98, 3, 1.0, .9, 5), 2400, 1); T_ = ta(len(x) / SR)  # its last note, sinking
    n_ = np.interp(T_ * (1 - .05 * T_), T_, np.arange(len(x)))
    put(s, np.stack([np.interp(n_, np.arange(len(x)), x[:, c]) for c in (0, 1)], 1), a + .12, .50)
    a, z = S0["s20"], S0["s21"]
    bed(fire(z - a + 1, 6), a, z, .15, .4); bed(room(z - a + 1, 5), a, z, 1.0)
    for i, t in enumerate((a + .4, a + 1.6, a + 2.9)):
        put(s, g.metal([(1900, .04, .6), (3100, .03, .4)], i), t, .10, .3 * (-1) ** i)
    # the ground, and him
    br, up = EV["s21"]["br"], EV["s23"]["up"]
    a, z = S0["s21"], S0["s25"]
    x = rumble(up - br + .6, 5); e = np.interp(np.arange(len(x)) / SR, [0, up - br, up - br + .6], [0, 1, .5])
    put(s, x * e, br, .95); put(s, whoosh(up - br + .3, 9, 45, 330), br, .85); bed(rocks(up - br, 26, 3) * .5, br + .1, up, .55, f=.3)
    for i in range(10):  # the birds are first to leave
        put(s, whoosh(.10, 20 + i, 900, 3800), br + .2 + i * .075, .16, -.5 + .1 * i)
    bed(rumble(z - up + 1, 8), up - .1, z, 1.25, f=.15); bed(rocks(z - up + .5, 42, 5, (90, 520)), up, z, .85, f=.15)
    for t, v in ((up, 1.0), (up + .5, .7), (up + 1.1, .8)):
        put(s, la.boom(int(t * 3) % 7, 34, .8), t, .75 * v)
    put(s, _groan(1.9), up + .35, .75)
    # the crowd
    a, z = S0["s25"], S0["s29"]
    c = la.crowd(z - a + 1, 5, .8)
    e = np.interp(np.arange(len(c)) / SR, [0, .1, S0["s26"] - a, S0["s26"] - a + .8, z - a], [0, 1, 1, .45, .2])
    put(s, c * (e if c.ndim == 1 else e[:, None]), a, .60)
    for i in range(5):
        put(s, _yell(i), a + .08 + i * .42, .17 if i < 3 else .08, -.6 + .3 * i)
    for i in range(4):
        put(s, lv.steps(LEN["s25"] + 1.2, 4.4 + .3 * i, 10 + i), a + .03 * i, .22, -.6 + .4 * i)
    bed(rumble(z - a + 1, 9), a, z, .50)
    put(s, da.clank(5, .7), EV["s26"]["up"] + .30, .22); cloth(EV["s26"]["up"] - .1, .4, 1.0, 9)
    a, z = S0["s29"], HIT
    bed(wind(z - a + 1, 11, 220, 1500), a, z, .20, f=.2); cloth(a + .1, .6, .8, 14); put(s, whoosh(.42, 60, 260, 3000), HIT - .38, .80)
    # THE NOTE
    put(s, bell(65.4, 9, 1.15, 5.2, 9), HIT, 1.55); put(s, bell(130.8, 7, .9, 3.4, 8), HIT, .62); put(s, bell(32.7, 7, .3, 5.0, 7), HIT, .70)
    put(s, la.boom(3, 33, 1.5), HIT, 1.25); put(s, whoosh(1.2, 70, 80, 900), HIT + .02, .55)
    # and the quiet after it
    a, z = HIT + 1.0, S0["s38"]
    bed(wind(z - a + 1, 12, 200, 1100), a, z, .12, f=.6)
    put(s, _groan(1.3, .92, 5), S0["s32"] + .05, .30); bed(rocks(1.3, 12, 3, (120, 500)), S0["s32"], S0["s32"] + 1.3, .26, f=.3)
    # the door
    a, z = S0["s38"], S0["s39"]
    bed(rumble(z - a + 1, 14, 28, 80), a, z, .60, f=.3); bed(rocks(z - a + 1, 9, 21, (120, 500)), a, z, .30, f=.3)
    t = ta(z - a)
    hum = sum(q * np.sin(2 * np.pi * f * t + 1.2 * np.sin(2 * np.pi * .37 * t)) for f, q in ((55, 1), (82.6, .6), (110.4, .5), (233, .12), (349, .06)))
    put(s, fade(hum * (.55 + .45 * np.sin(5.2 * t)) * smooth(.1, 1.0, t), .1, .3) * .05, a, 1.6)
    # three short ones
    a, z = S0["s39"], S0["s40"]
    bed(wind(z - a + 1, 17, 120, 600), a, KNOCK[0], .06); bed(rumble(z - a + 1, 18, 26, 70), a, z, .30)
    for k, t in enumerate(KNOCK):
        x = lp(bell(130.8, 3.0, .8, .62, 2), 1500, 1)
        put(s, x, t, 1.35); put(s, la.boom(k, 40, .5), t, .60); bed(rocks(.6, 30, 80 + k, (400, 2200)) * .5, t + .03, t + .6, .22, f=.02)
    put(s, lp(bell(130.8, 5, .3, 2.6, 2), 900, 1), KNOCK[2], .45)
    put(s, _breath(), S0["s40"] + .08, .30)
    wet = g.verb(s.copy(), "lift_hall", 1.0)
    k = min(len(s), len(wet))
    s[:k] += .26 * wet[:k]
    return s


def _groan(sec, f=1.0, seed=2):
    """stone that was a man a long time ago"""
    r = rng("groan", seed)
    t = ta(sec)
    p = 46 * f * (1 + .25 * np.sin(np.pi * t / sec) + .03 * lp(r.standard_normal(len(t)), 9, 1) / .02)
    ph = 2 * np.pi * np.cumsum(p) / SR
    x = np.tanh(1.8 * sum(np.sin(ph * h + r.uniform(0, 6)) / h ** .8 for h in range(1, 22)) * (.75 + .25 * np.sin(ph * .5)))
    x = peq(peq(lp(x, 900, 2), 210, 6, 1.2), 480, 5, 1.5) + .5 * bp(r.standard_normal(len(t)), 70, 420, 2)
    return fade(x * np.sin(np.pi * np.clip(t / sec, 0, 1)) ** .8, .05, .2) * .32


def _yell(k):
    """somebody, some way off, no longer calm"""
    r = rng("yell", k)
    t = ta(r.uniform(.45, .8))
    d = t[-1]
    p = r.uniform(240, 520) * (1 + .35 * np.sin(np.pi * t / d) + .02 * np.sin(2 * np.pi * 7 * t))
    ph = 2 * np.pi * np.cumsum(p) / SR
    x = sum(np.sin(ph * h) / h ** .7 for h in range(1, 12))
    x = bp(x, 700, 1500, 1) + .6 * bp(x, 2200, 3200, 1) + .10 * hp(r.standard_normal(len(t)), 2000, 1)
    return lp(fade(x * smooth(0, .05, t) * (1 - smooth(d * .7, d, t)), .01, .05), 3400, 1) * .5


def _breath():
    t = ta(.9)
    r = rng("br")
    return fade(bp(r.standard_normal(len(t)), 700, 3200, 1) * (np.exp(-((t - .35) / .16) ** 2)), .05, .1) * .4


# ------------------------------------------------------------------------------------------ voices
# room, top, pan, dB, hall?
PLACE = dict(k1=(.26, 11000, 0, 0, 1), b1=(.10, 12000, 0, 0, 1), b2=(.10, 12000, 0, 0, 1), g1=(.42, 8000, 0, 1.5, 1), g2=(.42, 8000, 0, 1.5, 1))


def dialogue(x):
    v = bus()
    send, hall = v.copy(), v.copy()
    for i, l in L.items():
        a, b = int(max(0, l["s"] - .05) * SR), int((l["e"] + (.24 if i == "g1" else .10)) * SR)
        y = hp(x[a:b], 48 if i[0] == "g" else 66, 2)
        rv, top, pan, db, big = PLACE.get(i, (.035, 12000, 0, 0, 0))
        y = peq(peq(peq(y, 180 if l["who"] == "bram" else 230, 1.6, .8), 3200, 2.2, .9), 7500, 2.0 if l["who"] == "bram" else 0, .7)
        if i[0] == "g":  # an octave of rock under every word
            e = np.sqrt(lp(y ** 2, 14, 1).clip(1e-9))
            y = peq(y, 110, 4.0, .8) + lp(np.tanh(6 * y) * .12, 160, 2) * .9 + bp(rng("gv", int(i[1])).standard_normal(len(y)), 60, 260, 2) * e * .55
        if top < 11000:
            y = lp(y, top, 1)
        e = np.sqrt(lp(y ** 2, 12, 1).clip(1e-9))
        y = y * np.clip((.10 / np.maximum(e, .02)) ** .25, .75, 1.45) * 10 ** (db / 20)
        put(v, y, a / SR, 1.0, pan)
        put(hall if big else send, y, a / SR, rv, pan * .5)
    for q, n in ((send, "lift_room"), (hall, "lift_hall")):
        w = g.verb(q, n, 1.0)
        k = min(len(v), len(w))
        v[:k] += w[:k]
    return v


CLEAR = 11.0  # dB of voice over everything else between 250 and 4500 Hz


def main(voice, out):
    import soundfile as sf
    x, sr = sf.read(voice, dtype="float64")
    x = np.pad(x, (0, max(0, N + PAD - len(x))))[: N + PAD]
    v = dialogue(x)
    import multiprocessing as mp
    keep = os.environ.get("BELL_STEMS")  # folder for the score and sounds, to rebalance without playing them again
    if keep and os.path.exists(f"{keep}/mus.npy"):
        mus, sfx = np.load(f"{keep}/mus.npy"), np.load(f"{keep}/sfx.npy")
    else:
      with mp.get_context("fork").Pool(2) as p:  # the two long jobs side by side
        A_, B_ = p.apply_async(score), p.apply_async(sounds)
        mus, sfx = A_.get(), B_.get()
      if keep:
        os.makedirs(keep, exist_ok=True); np.save(f"{keep}/mus.npy", mus); np.save(f"{keep}/sfx.npy", sfx)
    fit = lambda d, n: np.pad(d, (0, max(0, n - len(d))), mode="edge")[:n]
    dm, df = la.duck_env(x, 9.0), la.duck_env(x, 5.0)
    music, fx = mus * fit(dm, len(mus))[:, None], sfx * fit(df, len(sfx))[:, None]
    I = lambda q: g.integrated(q[:N])
    a, b, c = I(v), I(mus), I(sfx)
    gm, gf = 10 ** ((a - 3.0 - b) / 20), 10 ** ((a - 5.5 - c) / 20)
    v, music, fx = v[:N], music[:N] * gm, fx[:N] * gf
    # line by line: wherever the bed crowds the words, the bed gives way (and the voice leans in a little)
    from scipy.signal import butter, sosfiltfilt
    band = butter(3, (250, 4500), "bandpass", fs=SR, output="sos")
    vb, rb = sosfiltfilt(band, v.mean(1)), sosfiltfilt(band, (music + fx).mean(1))
    lift, dip = np.zeros(N), np.zeros(N)
    clear = lambda q, l: 20 * np.log10(np.sqrt((q[int(l["s"] * SR):int(l["e"] * SR)] ** 2).mean()) + 1e-9)
    for i, l in L.items():
        miss = max(0.0, CLEAR - (clear(vb, l) - clear(rb, l)))
        s0, e0 = max(0, int((l["s"] - .12) * SR)), min(N, int((l["e"] + .10) * SR))
        lift[s0:e0], dip[s0:e0] = np.maximum(lift[s0:e0], min(2.5, miss * .3)), np.maximum(dip[s0:e0], min(9.0, miss * .75))
    k = np.hanning(int(.30 * SR)); k /= k.sum()
    from scipy.signal import oaconvolve
    lift, dip = (oaconvolve(q, k, "same")[:, None] for q in (lift, dip))
    v, music, fx = v * 10 ** (lift / 20), music * 10 ** (-dip / 20), fx * 10 ** (-dip * .8 / 20)
    mix = v + music + fx
    mix *= np.clip((DUR - np.arange(N) / SR) / .8, 0, 1)[:, None]
    for _ in range(3):
        mix = g.limit(mix * 10 ** ((-14.0 - g.integrated(mix)) / 20))
    g.write_wav24(out, mix)
    print(f"mix {g.integrated(mix):.1f} LUFS, true peak {g.true_peak_db(mix):.1f} dBTP, {DUR:.2f} s; voice {a:.1f} music {b:.1f} fx {c:.1f}")
    vb, rb = sosfiltfilt(band, v.mean(1)), sosfiltfilt(band, (music + fx).mean(1))
    print("voice over bed in the speech band, dB:", " ".join(f"{i}:{clear(vb, l) - clear(rb, l):.0f}" for i, l in L.items()))


if __name__ == "__main__":
    main(*sys.argv[1:3])
