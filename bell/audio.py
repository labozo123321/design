"""The soundtrack of The Bellkeeper: score, bells, foley, the dialogue mix. Every sound but the voices is made here.
   python3 audio.py VOICE.wav OUT.wav

THE SCORE  low strings, horns, a felt piano, big drums, in D minor. Three short repeated notes are his father's: the piano plays them
           when the boy hears them, the horns when he lifts the hammer, and nobody plays them at the end. The door does.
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
def score():
    m = bus()
    # 1. the city, and what is under it
    a, b = .15, s_("n2") - .1
    strings(m, [(a, (38, 45, 50, 57, 62)), (s_("n1") + 1.1, (34, 46, 50, 58, 62))], b, lambda T: .18 + .34 * smooth(a, b, T), 1.0)
    choir(m, (50, 57, 62, 65), a, b + .3, .55, 1.6, .6)
    put(m, drum(.9, 38, 1.1, 1), S0["s01"] + 1.7, .8)
    # the family: a piano figure that never quite finishes
    st = .30
    ch = [(50, 57, 62, 65), (46, 58, 62, 65), (41, 57, 60, 65), (48, 55, 60, 64)]
    a, z = s_("n2") - .1, EV["s04"]["three"] - 1.15
    for i in range(int((z - a) / st)):
        c = ch[(i // 8) % 4]
        key(m, a + i * st, (c[0], c[2], c[3], c[1], c[2], c[3], c[1], c[2])[i % 8], .28 + .08 * (i % 8 == 0), .8, .8)
    strings(m, [(a + 8 * st * k, (ch[k % 4][0] - 12, ch[k % 4][0], ch[k % 4][1], ch[k % 4][2], ch[k % 4][3])) for k in range(int((z - a) / (8 * st)) + 1)], z + .2, lambda T: .16 + .26 * smooth(a, z, T), .95)
    # his three
    t3 = EV["s04"]["three"] - .74
    three(t3, .62, lambda t, k: (key(m, t, 74, .42, 1.6), key(m, t, 62, .34, 1.6, .7)))
    strings(m, [(t3 + 1.6, (31, 43, 50, 58, 62)), (S0["s05"] + .1, (29, 41, 48, 57, 60)), (s_("n5") + 1.3, (33, 45, 49, 57, 61))], S0["s06"] + .1, lambda T: .30 - .14 * smooth(S0["s05"], S0["s06"], T), .95)
    key(m, S0["s05"] + .3, 69, .30, 2.6); key(m, S0["s05"] + 1.3, 65, .28, 2.8)
    # the boy on the step: one hand on the piano
    three(S0["s06"] + .15, .62, lambda t, k: key(m, t, 74, (.26, .22, .16)[k], 1.8))
    solo(m, [(S0["s06"] + 1.9, 57), (S0["s07"] + .1, 58), (S0["s07"] + 1.2, 57), (S0["s07"] + 2.3, 53)], S0["s08"] - .1, lambda T: .20 + .34 * smooth(S0["s06"] + 1.8, S0["s07"] + 1.8, T), 1.0)
    strings(m, [(S0["s07"] + .1, (34, 46, 53, 58, 62)), (S0["s07"] + 1.9, (33, 45, 52, 57, 61))], S0["s08"] - .05, lambda T: .14 + .36 * smooth(S0["s07"], S0["s07"] + 1.6, T), .95)
    # 2. thanks: plucked, dry
    z = EV["s08"]["hit"]
    for i, n in enumerate((38, 50, 53, 57, 36, 48, 52, 55, 34, 46, 50, 53)):
        t = S0["s08"] + .05 + i * .235
        if t < z - .1:
            put(m, pizz(n, .8 if i % 4 == 0 else .55, i), t, .60, -.2 + (n - 40) / 50)
    put(m, pizz(45, .8), z + 1.1, .5); put(m, pizz(38, .8), z + 1.35, .55)
    # what it cost him: the same figure, slower
    st = .42
    a, z = S0["s09"] + .1, S0["s12"] - .25
    c4 = [(46, 58, 62, 65), (41, 57, 60, 65), (43, 58, 62, 67), (45, 57, 61, 64)]
    for i in range(int((z - a) / st)):
        c = c4[(i // 6) % 4]
        key(m, a + i * st, (c[0], c[1], c[3], c[2], c[1], c[2])[i % 6], .24 + .06 * (i % 6 == 0), 1.1, .72)
    strings(m, [(s_("r1") - .1, (None, 46, 53, 58, None)), (s_("b1"), (None, 43, 50, 58, None)), (e_("b1") + .1, (33, 45, 52, 57, 61))], z + .2, lambda T: .10 + .22 * smooth(s_("r1"), z, T), .9)
    # 3. the king: a small, very pleased march
    a, z = S0["s12"], s_("b2") - .2
    st = 60 / 116 / 2
    for i in range(int((z - a) / st)):
        c = ((43, 59, 62, 67), (38, 57, 60, 66), (40, 59, 64, 67), (36, 60, 64, 67))[(i // 8) % 4]
        put(m, pizz(c[0] if i % 4 == 0 else c[1 + i % 3], .8 if i % 4 == 0 else .5, i), a + i * st, .50, .2)
        if i % 8 == 0:
            put(m, drum(.35, 72, .2, 2), a + i * st, .5)
    if S0["s13"] - a > 1:
        brass(m, [(a, (67, 62)), (a + 2 * st, (71, 67)), (a + 4 * st, (74, 71))], a + 7.5 * st, lambda T: .30 * np.ones_like(T), .55)
    # "Him." and it goes cold
    strings(m, [(s_("b2") + .1, (38, 45, None, None, None)), (e_("b2") - .3, (34, 46, 50, 58, None))], S0["s15"] + .1, lambda T: .22 + .2 * smooth(s_("b2"), e_("b2"), T), 1.0)
    # the fire
    t = S0["s16"]
    put(m, drum(1.0, 40, 1.0, 4), t, .9)
    brass(m, [(t, (38, 45, 50)), (t + 1.5, (34, 46, 53)), (t + 2.6, (33, 45, 49))], S0["s17a"], lambda T: .50 + .22 * smooth(t, S0["s17a"], T), .85)
    strings(m, [(t, (38, 50, 57, 62, 65)), (t + 1.5, (34, 46, 58, 62, 65)), (t + 2.6, (33, 45, 57, 61, 64))], S0["s17a"] + .3, lambda T: .60 * (1 - .8 * smooth(S0["s17a"] - .2, S0["s17a"] + .3, T)), .9)
    # 4. three quiet nights. almost happy, which is how you know
    t = S0["s17a"] + .3
    put(m, la.pad_chord((38, 45), S0["s18"] - t, 240, 3, att=1.0, rel=.6), t, .40)
    key(m, S0["s17b"] + .5, 62, .20, 2.4)
    st = .40
    a, z = S0["s18"] - .1, S0["s21"] - .35
    c4 = [(41, 57, 60, 65), (46, 58, 62, 65), (43, 58, 62, 67), (48, 55, 64, 67)]
    for i in range(int((z - a) / st)):
        c = c4[(i // 6) % 4]
        key(m, a + i * st, (c[0], c[1], c[2], c[3], c[2], c[1])[i % 6], .27 + .06 * (i % 6 == 0), 1.0, .85)
    strings(m, [(a + 6 * st * k, (c4[k % 4][0] - 12, c4[k % 4][0], *c4[k % 4][1:])) for k in range(int((z - a) / (6 * st)) + 1)], z - .02, lambda T: .15 + .16 * smooth(a, z, T), .95)
    # the breath
    br = EV["s21"]["br"]
    put(m, la.pad_chord((26, 38), S0["s22"] - br + .6, 220, 3, att=1.8, rel=.6), br - .3, .75)
    put(m, da.reverse_swell(1.6, (50, 53, 56, 62)), br + 1.7, .20)
    # 5. he gets up
    up = EV["s23"]["up"]
    a = S0["s22"]
    ostinato(m, a, up - .05, .16, [(38, 45, 50), (38, 46, 50), (34, 46, 53)], .35, .75, 1, 1.0)
    pulse(m, a, up - .1, .32, (1, .45, .6, .45), None, .5, .8, .8)
    for k, (n0, n1) in enumerate(((26, 27), (38, 39))):
        put(m, horn([(up, n0), (up + 1.4, n1)], S0["s25"] - .05, lambda T: .72 + .28 * smooth(up, up + 1.2, T), 5 + k)[1], up, 1.0, (-.2, .2)[k])
    brass(m, [(up, (50, 57, 62)), (up + .95, (51, 58, 63)), (S0["s24"] - .05, (53, 60, 65)), (S0["s24"] + .8, (50, 57, 65))], S0["s25"] - .02, lambda T: .55 + .40 * smooth(up, S0["s24"], T), .95)
    choir(m, (62, 65, 69, 74), up + .3, S0["s25"] + .1, .75, .8, .4)
    for t, v in ((up, 1.0), (up + .95, .9), (S0["s24"] - .05, 1.2), (S0["s24"] + .8, 1.0)):
        put(m, drum(v, 38, 1.0, int(t)), t, 1.0)
    # everyone runs: funny for four seconds
    a, z = S0["s25"], S0["s26"]
    st = .135
    for i in range(int((z - a) / st)):
        c = ((38, 45, 50), (39, 46, 51), (38, 45, 53), (37, 45, 52))[(i // 6) % 4]
        put(m, spic(c[i % 3], .75 if i % 3 == 0 else .5, i), a + i * st, .95, -.2 + .2 * (i % 3))
        if i % 3 == 0:
            put(m, drum(.6, 66, .22, i % 3), a + i * st, .7)
    # not him: it slows round him, and the horns find the three
    a, z = S0["s26"], S0["s27"]
    strings(m, [(a, (38, 45, 50, 57, None)), (s_("n18") + 1.6, (34, 46, 53, 58, 62)), (z - 1.0, (36, 48, 55, 60, 64))], z + .1, lambda T: .22 + .50 * smooth(a, z, T), 1.0)
    t = min(z - 2.0, e_("n18") + .15)
    three(z - 1.55, .46, lambda t, k: (put(m, horn([(t, 62)], t + .34, lambda T: (.55 + .12 * k) * np.ones_like(T), k)[1], t, .9, -.1), put(m, drum(.7 + .1 * k, 50, .5, k), t, .8)))
    # the run: everything
    a, z = S0["s27"], S0["s29"]
    st = .152
    chs = [(38, 45, 50), (38, 45, 53), (34, 46, 50), (34, 46, 53), (41, 48, 53), (41, 48, 57), (36, 48, 52), (36, 48, 55)]
    ostinato(m, a, z, st, chs, .72, 1.0, 1, 1.25)
    pulse(m, a, z, st * 2, (1, .4, .55, .4, .95, .4, .7, .6), None, .8, 1.15, .95)
    q = (z - a) / 4
    brass(m, [(a, (50, 57, 62)), (a + q, (46, 58, 65)), (a + 2 * q, (53, 60, 69)), (a + 3 * q, (48, 60, 67))], z - .03, lambda T: .62 + .30 * smooth(a, z, T), 1.0)
    strings(m, [(a, (26, 38, 50, 62, 65)), (a + q, (34, 46, 53, 62, 70)), (a + 2 * q, (29, 41, 53, 65, 69)), (a + 3 * q, (36, 48, 55, 64, 72))], z, lambda T: .62 + .22 * smooth(a, z, T), 1.0)
    # the lift
    a, z = S0["s29"], HIT
    ostinato(m, a, z - .12, .152, [(33, 45, 52), (33, 45, 49), (33, 45, 57)], .5, 1.0, 1, .9)
    strings(m, [(a, (33, 45, 52, 57, 61)), ((a + z) / 2, (33, 45, 57, 64, 69))], z - .02, lambda T: .30 + .70 * smooth(a, z, T) ** 1.4, 1.0)
    brass(m, [(a + .2, (45, 52, 57)), ((a + z) / 2, (45, 57, 64))], z - .03, lambda T: .30 + .68 * smooth(a, z, T) ** 1.5, .95)
    put(m, da.reverse_swell(1.8, (57, 61, 64, 69)), z - 1.8, .34)
    # and nothing at all, until somebody says something
    # 6. his voice: held low, like the breath of a room
    a, z = s_("g1") + .4, S0["s37"]
    strings(m, [(a, (38, 45, None, None, None)), (s_("g2") - .1, (34, 46, 50, 58, None)), (S0["s34c"], (31, 43, 50, 58, 62)), (s_("g3") - .2, (33, 45, 52, 57, 60)), (e_("g3") + .2, (38, 45, 50, None, None))], z + .2, lambda T: .12 + .22 * smooth(a, S0["s34c"], T) - .14 * smooth(e_("g3"), z, T), 1.0)
    three(e_("g2") + .15, .62, lambda t, k: key(m, t, 74, .20 - .03 * k, 1.8))
    # the door
    t = S0["s37"] + .5
    put(m, da.reverse_swell(1.5, (38, 45, 51, 56)), t - .1, .22)
    put(m, la.pad_chord((26, 38, 39), S0["s38"] - t, 300, 3, att=1.2, rel=.6), t, .85)
    choir(m, (50, 51, 57, 62), t + .4, S0["s38"] + .1, .60, 1.4, .5)
    # what the bell was for. the theme, at last, all of it
    a, z = S0["s38"] - .05, s_("n23") - .25
    q = (z - a) / 5
    seq = [(a, (46, 34, 58, 62, 65)), (a + q, (41, 29, 57, 60, 65)), (a + 2 * q, (43, 31, 58, 62, 70)), (a + 3 * q, (45, 33, 57, 64, 69)), (a + 4 * q, (38, 26, 57, 62, 66))]
    strings(m, [(t, (c[1], c[0], c[2], c[3], c[4])) for t, c in seq], z + .3, lambda T: .30 + .40 * smooth(a, a + 3 * q, T) - .40 * smooth(a + 4 * q, z, T), 1.05)
    st = q / 6
    for i in range(int((z - a) / st)):
        c = seq[min(4, i // 6)][1]
        key(m, a + i * st, (c[0], c[2], c[3], c[4], c[3], c[2])[i % 6], .30 + .06 * (i % 6 == 0), 1.0, .85)
    solo(m, [(a + .1, 65), (a + q, 69), (a + 2 * q, 70), (a + 2.6 * q, 67), (a + 3 * q, 69), (a + 4 * q, 66)], z, lambda T: .30 + .30 * smooth(a, a + 2.4 * q, T) - .3 * smooth(a + 4.2 * q, z, T), .95)
    choir(m, (62, 65, 70, 74), a + 1.6 * q, z - .1, .50, 1.4, 1.0)
    # the door again. no music under the knocks
    put(m, la.pad_chord((26, 33), KNOCK[0] - S0["s39"] - .2, 200, 3, att=1.0, rel=.4), S0["s39"], .55)
    # he knows that hand
    t = S0["s40"] + .1
    strings(m, [(t, (None, 50, None, None, None)), (s_("n24") + .1, (34, 46, 53, 58, None)), (e_("n24") - .1, (34, 46, 53, 62, 65))], S0["end"] - .05, lambda T: .10 + .55 * smooth(t, S0["end"], T) ** 1.4, 1.0)
    put(m, da.reverse_swell(1.4, (46, 58, 62, 65)), S0["end"] - 1.35, .26)
    # the card
    t = S0["end"] + .04
    put(m, drum(1.1, 38, 1.2, 7), t, 1.0)
    strings(m, [(t, (26, 38, 57, 62, 65)), (t + 1.7, (34, 46, 58, 62, 65)), (t + 2.8, (38, 50, 57, 62, 69))], DUR + .4, lambda T: .60 * (1 - .75 * smooth(t + 1.8, DUR + .2, T)), 1.0)
    brass(m, [(t, (38, 50, 57)), (t + 1.7, (34, 53, 58))], t + 3.0, lambda T: .62 * (1 - .8 * smooth(t + .6, t + 2.8, T)), .9)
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
    # 1. over the city, and down through the ground
    bed(wind(S0["s02"] + 1, 1), 0, S0["s02"], .10); put(s, bell(196, 5, .5, 2.2), .15, .22, .3)
    bed(rumble(S0["s02"] + 1, 1), .9, S0["s02"], .30, f=.8)
    for k in range(2):  # he breathes
        put(s, whoosh(1.7, k, 60, 420), 1.0 + 1.55 * k, .22 - .05 * k)
    strikes = [(EV["s02"]["b"] + 1.2 * k, 130.8, 1.0) for k in range(4) if EV["s02"]["b"] + 1.2 * k < S0["s03a"] - .15]
    strikes += [(S0[k] + 1.05, 130.8, .9) for k in ("s03a", "s03b", "s03c")]
    strikes += [(EV["s04"]["three"] - .74 + .62 * k, 130.8, .8) for k in range(3)]
    strikes += [(S0["s07"] + .825 + .95 * k, 130.8, .8) for k in range(3)]
    for i, (t, f, v) in enumerate(strikes):
        x = bell(f, 3.4, .9, 1.25 if S0["s04"] < t < S0["s05"] else 1.7, i % 3)
        put(s, x, t, .62 * v); put(s, drum(.5, 66, .2, 1), t, .3)
        put(s, g.creak(.4, 120, 190, i), t - .5, .16, .3)
    bed(wind(S0["s08"] - S0["s02"] + 1, 2), S0["s02"], S0["s08"], .07)
    for i in range(8):  # down the stair
        put(s, lp(lv.thud(i), 1500 - 120 * i, 1), S0["s05"] + .25 + .46 * i, .34 * .86 ** i, -.2 + .1 * (i % 4))
    bed(g.birds(LEN["s06"] + 1, .6, 5), S0["s06"], S0["s07"], .7, f=.3)
    # 2. the street, the boot
    a, z = S0["s08"], S0["s09"]
    bed(wind(z - a + 1, 3), a, z, .06); put(s, lv.steps(EV["s08"]["hit"] - a, 1.9, 2), a, .38)
    put(s, g.creak(.3, 420, 560, 3), EV["s08"]["hit"] - .75, .22, .6)
    put(s, whoosh(.42, 5, 500, 3200), EV["s08"]["hit"] - .40, .42, .3)
    put(s, lv.thud(4), EV["s08"]["hit"], .95); put(s, drum(.5, 120, .10, 2), EV["s08"]["hit"], .6)
    put(s, lv.thud(6), EV["s08"]["hit"] + .74, .45, -.4); put(s, lv.thud(7), EV["s08"]["hit"] + .92, .2, -.45)
    # home
    a, z = S0["s09"], S0["s12"]
    bed(fire(z - a + 1, 1), a, z, .13, .3); bed(room(z - a + 1, 3), a, z, 1.0)
    put(s, lp(bell(130.8, 4, .2, 1.8, 1), 700, 1), S0["s09"] + 1.0, .30, -.5)
    cloth(S0["s10"] + .1, .4, .8, 3); cloth(S0["s11"] + .1, .5, .6, 4)
    # 3. the hall
    a, z = S0["s12"], S0["s16"]
    bed(room(z - a + 1, 7), a, z, 1.5); cloth(S0["s13"] + .4, .5, .6, 5); cloth(S0["s15"] + .3, .4, .8, 6)
    # the fire
    a, z = S0["s16"], S0["s17a"]
    bed(fire(z - a + 1, 3), a, z, .55, f=.05); bed(rumble(z - a + 1, 3, 40, 180), a, z, .26)
    for i in range(9):
        put(s, da.clank(i, .4), a + .2 + i * .31, .10, .2)
    put(s, lp(bell(98, 3, 1.0, .8, 5), 2400, 1), a + .25, .36)
    # 4. three nights
    a, z = S0["s17a"], S0["s18"]
    bed(g.crickets(z - a + 1, 2) if hasattr(g, "crickets") else room(z - a + 1, 1), a, z, .8, f=.3); bed(wind(z - a + 1, 5), a, z, .05)
    for i in range(int(LEN["s17b"] * 2.4)):
        put(s, lp(lv.thud(i), 900, 1), S0["s17b"] + .1 + i * .419, .13, .1)
    a, z = S0["s18"], S0["s21"]
    bed(fire(z - a + 1, 6), a, z, .15, .4); bed(room(z - a + 1, 5), a, z, 1.0)
    for i, t in enumerate((a + .5, a + 1.5, a + 2.7, S0["s20"] + .5)):
        put(s, g.metal([(1900, .04, .6), (3100, .03, .4)], i), t, .10, .3 * (-1) ** i)
    # the ground
    br = EV["s21"]["br"]
    a, z = S0["s21"], S0["s22"]
    bed(wind(z - a + 1, 7), a, z, .06)
    x = rumble(z - br + 1.4, 5); e = np.interp(np.arange(len(x)) / SR, [0, 1.6, 2.1, 3.2, z - br + 1.4], [0, 1, .9, .35, .3])
    put(s, x * e, br, .95); put(s, whoosh(2.4, 9, 45, 330), br, .85)
    bed(rocks(2.6, 26, 3) * .5, br + .1, br + 2.7, .55, f=.4)
    for i in range(7):
        put(s, da.clank(20 + i, .3), br + .4 + i * .17, .07, .5 * (-1) ** i)
    for i in range(12):  # the birds are first to leave
        put(s, whoosh(.10, 20 + i, 900, 3800), br + .3 + i * .085, .16, -.5 + .09 * i)
    # 5. he stands
    a, z, up = S0["s22"], S0["s25"], EV["s23"]["up"]
    bed(rumble(z - a + 1, 7), a, up, .40); put(s, lv.steps(1.4, 3.6, 4), a + 1.45, .34, .2)
    bed(rumble(z - up + 1, 8), up - .1, z, 1.25, f=.2); bed(rocks(z - up + .5, 42, 5, (90, 520)), up, z, .85, f=.2)
    for t, v in ((up, 1.0), (up + .5, .7), (up + 1.1, .8), (S0["s24"], 1.0), (S0["s24"] + .75, .8)):
        put(s, la.boom(int(t * 3) % 7, 34, .8), t, .75 * v)
    x = _groan(2.8); put(s, x, up + .45, .75); put(s, _groan(1.6, 1.12, 3), S0["s24"] + .1, .60)
    # the crowd
    a, z = S0["s25"], S0["s27"]
    c = la.crowd(z - a + 1, 5, .8)
    e = np.interp(np.arange(len(c)) / SR, [0, .1, S0["s26"] - a, S0["s26"] - a + 1.0, z - a], [0, 1, 1, .45, .2])
    put(s, c * (e if c.ndim == 1 else e[:, None]), a, .60)
    for i in range(9):
        put(s, _yell(i), a + .10 + i * .47, .17 if i < 6 else .08, -.7 + .17 * i)
    for i in range(4):
        put(s, lv.steps(LEN["s25"] + 1.5, 4.4 + .3 * i, 10 + i), a + .03 * i, .22, -.6 + .4 * i)
    bed(rumble(S0["s29"] - a + 1, 9), a, S0["s29"], .55)
    for k in range(3):
        put(s, la.boom(k, 38, .6), a + .5 + 1.9 * k, .55)
    put(s, da.clank(5, .7), s_("n18") + .62, .22); cloth(s_("n18") + .7, .4, 1.0, 9)
    # the climb
    a, z = S0["s27"], S0["s28"]
    put(s, lv.steps(z - a, 5.0, 6), a, .55); bed(rocks(z - a + .3, 16, 9), a, z, .42)
    for i, (t, k) in enumerate(((.7, 1), (1.25, 2), (1.9, 3), (2.75, 4), (3.4, 5))):
        if a + t < z:
            put(s, whoosh(.36, 40 + i, 200, 1500), a + t - .18, .42, (-1) ** i * .6); put(s, lv.thud(k), a + t, .55, (-1) ** i * .6)
    put(s, whoosh(LEN["s28"] - .1, 50, 180, 1700), z + .10, .75); put(s, lv.thud(9), S0["s29"] - .30, .85); put(s, da.clank(8, .8), S0["s29"] - .28, .25)
    a, z = S0["s29"], HIT
    bed(wind(z - a + 1, 11, 220, 1500), a, z, .20, f=.3); cloth(a + .5, .6, .8, 14); put(s, whoosh(.55, 60, 260, 3000), HIT - .50, .75)
    # THE NOTE
    put(s, bell(65.4, 9, 1.15, 5.2, 9), HIT, 1.55); put(s, bell(130.8, 7, .9, 3.4, 8), HIT, .62); put(s, bell(32.7, 7, .3, 5.0, 7), HIT, .70)
    put(s, la.boom(3, 33, 1.5), HIT, 1.25); put(s, whoosh(1.2, 70, 80, 900), HIT + .02, .55)
    # and the quiet after it
    a, z = HIT + 1.0, S0["s37"]
    bed(wind(z - a + 1, 12, 200, 1100), a, z, .12, f=.6)
    for i in range(10):
        put(s, rocks(.3, 6, 60 + i) * .5, S0["s31"] + .3 + i * .33, .22 * .9 ** i)
    put(s, _groan(1.5, .92, 5), S0["s31"] + .7, .28)
    for t in (S0["s32"] + .1, S0["s35"] + .6):
        bed(rocks(1.3, 12, int(t), (120, 500)), t, t + 1.3, .26, f=.3)
    # the door
    a, z = S0["s37"], S0["s38"]
    bed(wind(z - a + 1, 13), a, z, .10); bed(rumble(z - a + 1, 14, 28, 80), a + .4, z, .50, f=1.0)
    t = ta(z - a)
    hum = sum(q * np.sin(2 * np.pi * f * t + 1.2 * np.sin(2 * np.pi * .37 * t)) for f, q in ((55, 1), (82.6, .6), (110.4, .5), (233, .12), (349, .06)))
    put(s, fade(hum * smooth(.4, 2.5, t), .1, .3) * .05, a, 1.6)
    a, z = S0["s38"], S0["s38b"]
    bed(rumble(z - a + 1, 15), a, z, .32)
    for k in range(4):  # from far above, and every night
        t = a + .25 + 1.2 * k
        if t < z - .3:
            put(s, lp(bell(130.8, 4, .35, 2.0, k), 1100, 1), t, .42)
    a, z = S0["s38b"], S0["s39"]
    bed(wind(z - a + 1, 16), a, z, .07); put(s, lv.thud(3), a + .75, .16)
    # three short ones
    a, z = S0["s39"], S0["s40"]
    bed(wind(z - a + 1, 17, 120, 600), a, KNOCK[0], .06); bed(rumble(z - a + 1, 18, 26, 70), a, z, .30)
    for k, t in enumerate(KNOCK):
        x = lp(bell(130.8, 3.0, .8, .62, 2), 1500, 1)
        put(s, x, t, 1.35); put(s, la.boom(k, 40, .5), t, .60); bed(rocks(.6, 30, 80 + k, (400, 2200)) * .5, t + .03, t + .6, .22, f=.02)
    a, z = S0["s40"], S0["end"]
    put(s, lp(bell(130.8, 5, .3, 2.6, 2), 900, 1), KNOCK[2], .45)
    put(s, _breath(), S0["s40"] + .15, .30)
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
PLACE = dict(r1=(.12, 9000, -.05, 0, 0), b1=(.12, 9500, .05, 0, 0), k1=(.26, 9500, 0, 0, 1), b2=(.24, 9500, 0, 0, 1), k2=(.26, 9500, 0, 0, 1), r2=(.12, 9000, .05, 0, 0), b3=(.10, 10000, 0, 0, 1), b4=(.10, 10000, 0, 0, 1),
             g1=(.42, 8000, 0, 1.5, 1), g2=(.42, 8000, 0, 1.5, 1), g3=(.42, 8000, 0, 1.5, 1))


def dialogue(x):
    v = bus()
    send, hall = v.copy(), v.copy()
    for i, l in L.items():
        a, b = int(max(0, l["s"] - .05) * SR), int((l["e"] + .10) * SR)
        y = hp(x[a:b], 48 if i[0] == "g" else 66, 2)
        rv, top, pan, db, big = PLACE.get(i, (.035, 12000, 0, 0, 0))
        y = peq(peq(y, 180 if l["who"] == "bram" else 230, 1.6, .8), 3200, 2.2, .9)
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
