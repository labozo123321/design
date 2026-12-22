"""The soundtrack of In the Picture, episode 1: score, room, foley and the dialogue mix. Every sound but the voices is made here.
   python3 audio.py VOICE.wav OUT.wav

THE SCORE  strings (bass, celli, violas, bowed one player at a time) and a felt piano. One idea: two falling notes. In the
           kitchen they fall a minor third, on the title a major third, and they are the last thing in the film.
           Silence is scored too: nothing plays while June says she looked at all of them, nor after "Hiding".
MIX        dialogue first: -14 LUFS, true peak under -1 dBTP, music 7 dB down under a voice."""
import importlib.util, json, math, os, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))


def _load(name, file):
    s = importlib.util.spec_from_file_location(name, os.path.join(HERE, "../scripts", file))
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m


la, lv, da = _load("la", "generate-lift-audio.py"), _load("lv", "generate-lava-audio.py"), _load("da", "generate-dare-audio.py")
g = la.g
SR, rng, ta, midi, smooth, lp, hp, bp, peq, fade, pan2 = g.SR, g.rng, g.ta, g.midi, g.smooth, g.lp, g.hp, g.bp, g.peq, g.fade, g.pan2
TL = json.load(open(os.path.join(HERE, "timeline.json")))
DUR = TL["frames"] / TL["fps"]
N = int(round(DUR * SR))
PAD = SR * 5
S0 = {k: v["start"] / 24 for k, v in TL["shots"].items()}
LEN = {k: v["frames"] / 24 for k, v in TL["shots"].items()}
EV = {k: {e: S0[k] + t for e, t in v["ev"].items() if isinstance(t, float)} for k, v in TL["shots"].items()}
L = TL["lines"]
s_, e_ = (lambda i: L[i]["s"]), (lambda i: L[i]["e"])


def bus():
    return np.zeros((N + PAD, 2))


def put(b, x, t, gain=1.0, pan=0.0):
    x = np.asarray(x)
    if x.ndim == 1:
        x = pan2(x, pan)
    i = int(t * SR)
    if i < 0:
        x, i = x[-i:], 0
    n = min(len(x), len(b) - i)
    if n > 0:
        b[i:i + n] += x[:n] * gain


def felt(m, sec=2.6, vel=1.0, seed=0):
    """a felt piano: soft hammer, few overtones, a little wood"""
    r = rng("felt", m, seed)
    f = midi(m)
    t = ta(sec)
    x = np.zeros_like(t)
    B = 0.0004
    for h in range(1, 9):
        a = np.exp(-(h - 1) * (1.05 - 0.35 * vel)) * (1 if h != 7 else .4)
        tau = 1.5 * (262 / f) ** .45 / h ** .75
        for d in (-.35, .35):
            x += .5 * a * np.sin(2 * np.pi * (f * h * np.sqrt(1 + B * h * h) + d * h * .5) * t + r.uniform(0, 6)) * (.75 * np.exp(-t / tau) + .25 * np.exp(-t / (tau * 3)))
    x *= smooth(0, .007, t)
    k = lp(r.standard_normal(len(t)), 420, 2) * np.exp(-t / .018)
    return fade(lp(x, 2600, 1) * .30 * vel + k * .30 * vel, 0, .3)


def key(m, t, note, vel=.4, held=1.6, gain=1.0):
    """one note of the felt piano"""
    x = g.piano_raw(note, round(held, 2), round(vel, 2), 0) * (midi(note) / 261.6) ** .32
    put(m, x, t, .55 * gain, float(np.clip((note - 62) / 40, -.4, .4)))


def strings(m, seq, end, dyn, gain=1.0, players=2):
    """seq: [(t, (bass, cello, cello, viola, viola))]: each voice bowed legato by `players` slightly different hands"""
    parts = (("bass", -.05, 1.0), ("cello", .28, .95), ("cello", .10, .85), ("viola", -.30, .85), ("viola", -.45, .75))
    for v, (part, pan, gg) in enumerate(parts):
        notes = [(t, c[v]) for t, c in seq if v < len(c) and c[v]]
        if not notes:
            continue
        slim = [notes[0]] + [b for a, b in zip(notes, notes[1:]) if a[1] != b[1]]
        for p in range(1 if part == "bass" else players):
            y = g.string_line(slim, end, part, dyn, seed=v * 7 + p + int(slim[0][0]) * 31, vib_cents=13 + 4 * p)
            put(m, y, slim[0][0] + .011 * p, gain * gg * .8, pan + .16 * p)


def solo(m, notes, end, dyn, gain=1.0):
    put(m, g.string_line(notes, end, "cello", dyn, seed=99, vib_cents=19), notes[0][0], gain, .08)


_SP = {}


def spic(note, vel=.6, seed=0):
    """a short bow stroke, off the string"""
    k = (note, round(vel, 2), seed % 4)
    if k not in _SP:
        r = rng("spic", *k)
        t = ta(.34)
        f = midi(note)
        x = np.zeros_like(t)
        for d in (-4, 5):
            for h in range(1, int(min(40, 9000 / f)) + 1):
                x += np.sin(2 * np.pi * f * 2 ** (d / 1200) * h * t + r.uniform(0, 6)) / h * np.exp(-h * f / (900 + 2600 * vel))
        x = x * smooth(0, .010, t) * np.exp(-t / (.075 + 6 / f)) + bp(r.standard_normal(len(t)), 1400, 6000, 2) * .10 * np.exp(-t / .012)
        for fq, dB, q in g.BODY["cello" if note < 60 else "viola"]:
            x = peq(x, fq, dB, q)
        _SP[k] = fade(x * .10 * vel, .001, .05)
    return _SP[k]


def pizz(note, vel=.7, seed=0):
    r = rng("pizz", note, seed % 3)
    t = ta(.7)
    f = midi(note)
    x = sum(np.sin(2 * np.pi * f * h * (1 + .0002 * h * h) * t + r.uniform(0, 6)) / h ** 1.2 * np.exp(-t * (5 + 2.6 * h) * (f / 200) ** .4) for h in range(1, 14))
    return fade((x + bp(r.standard_normal(len(t)), 700, 2600, 2) * .5 * np.exp(-t / .006)) * .22 * vel, .001, .08)


def drum(vel=1.0, f=46, tau=.55, seed=0):
    """a big low drum in a big room"""
    return lp(la.boom(seed, f, tau), 520, 1) * vel


def ostinato(m, t0, t1, step, chords, v0, v1, span=1.0, gain=1.0):
    """low strings driving in quavers under a changing chord"""
    n = int((t1 - t0) / step)
    for i in range(n):
        c = chords[min(len(chords) - 1, int(i / n * len(chords)))]
        v = v0 + (v1 - v0) * (i / max(1, n - 1)) ** 1.4
        put(m, spic(c[(0, 1, 2, 1)[i % 4]], v * (1.0 if i % 4 == 0 else .72), i), t0 + i * step, gain, (-.25, .1, .3, .1)[i % 4])


def score():
    m = bus()
    # 1. the kitchen. an open fifth so low it is nearly the room
    a, b = .4, S0["title"]
    dy = lambda T: .10 + .10 * smooth(s_("p2"), e_("p2"), T) + .16 * smooth(e_("w1"), e_("w2"), T) + .55 * smooth(e_("w2"), b, T)
    strings(m, [(a, (38, 45, 50, None, None)), (s_("p2") - .1, (34, 46, 50, 58, None)), (s_("w1") - .1, (31, 43, 50, 58, 62)), (e_("w1") + .2, (33, 45, 52, 57, 61))], b - .02, dy, .95)
    key(m, e_("m2") + .22, 69, .30, 2.0); key(m, e_("m2") + .95, 65, .26, 2.4)
    key(m, e_("p2") + .35, 62, .24, 2.4)
    # the title: the same two notes, the third turned major
    t = b + .30
    put(m, drum(.75, 41, .8), t, .75)
    strings(m, [(t, (38, 45, 54, 57, 62))], t + LEN["title"] - .9, lambda T: .34 * (1 - .8 * smooth(t + 1.2, t + 3.4, T)), .9)
    key(m, t + .05, 69, .42, 2.6, 1.1); key(m, t + 1.0, 66, .36, 3.0, 1.1); key(m, t + .05, 38, .34, 3.0, .8)
    # 2. the yard: the only easy music in the film. it stops when he takes the picture
    a, z = S0["a06"] - .15, EV["a06"]["click"]
    st = 60 / 104 / 2
    ch = [(43, 59, 62, 67), (38, 57, 62, 66), (40, 59, 64, 67), (36, 60, 64, 67)]
    n = int((z - a) / st)
    for i in range(n):
        c = ch[(i // 8) % 4]
        key(m, a + i * st, (c[1], c[2], c[3], c[2], c[1] + 12, c[3], c[2], c[3])[i % 8], .27 + .07 * (i % 4 == 0), .5, .62)
        if i % 8 == 0:
            key(m, a + i * st, c[0], .36, 1.8, .8)
    strings(m, [(a + 8 * st * k, (ch[k % 4][0], ch[k % 4][1] - 0, ch[k % 4][2], ch[k % 4][3], None)) for k in range(int(n / 8) + 1) if a + 8 * st * k < z - .4], z - .05, lambda T: .16 + .10 * smooth(a, z, T), .8)
    # 3. the hallway: a held breath, then one low note
    t = e_("f2") + .12
    solo(m, [(t, 50), (t + .95, 49)], S0["a08"] + .55, lambda T: .34 * (1 - smooth(S0["a08"] - .3, S0["a08"] + .6, T)), .95)
    put(m, la.pad_chord((26, 38), S0["a08"] - S0["b07"] - .8, 260, 3, att=1.6, rel=.6), S0["b07"] + .3, .40)
    key(m, e_("w14") + .10, 62, .26, 2.2); key(m, e_("f1") + .22, 58, .22, 2.4)  # two people who used to be friends
    # 4. the kitchen again: nothing, until she says it is okay
    t = s_("j3") - .10
    st = .44
    c4 = [(50, 57, 62, 66), (47, 54, 59, 62), (43, 55, 59, 62), (45, 52, 57, 61)]
    q = e_("j4") + .10
    i = 0
    while t + i * st < q:
        c = c4[(i // 6) % 4]
        key(m, t + i * st, (c[0], c[1], c[2], c[3], c[2], c[1])[i % 6], .24 + .05 * (i % 6 == 0), 1.0, .72)
        i += 1
    sm = EV["a12"]["smile"] + .30
    key(m, sm, 78, .30, 2.4, .8); key(m, sm + .7, 74, .26, 2.4, .8)
    z = S0["a16"] + 1.9
    dy = lambda T: .10 + .13 * smooth(e_("w5"), q, T) + .30 * smooth(q, q + 1.7, T) - .42 * smooth(q + 2.2, z, T)
    strings(m, [(e_("j3") + .2, (None, 50, 54, 57, None)), (e_("w5") + .1, (43, 50, 55, 59, None)), (q, (35, 47, 54, 62, 66)), (q + 1.8, (31, 43, 55, 62, 67)), (q + 3.3, (33, 45, 52, 62, 64))], z, dy, .95)
    key(m, q + .5, 69, .34, 2.6); key(m, q + 1.45, 66, .30, 3.0)
    # 5. "Hiding." and nothing. then the cello has something to say, and he does something about it
    sw = EV["a19"]["sw"]
    t = e_("m4") + .62
    solo(m, [(t, 57), (t + .62, 59), (t + 1.05, 62), (sw - .42, 61), (sw - .02, 62)], sw + 2.4, lambda T: .22 + .34 * smooth(t, sw, T) - .4 * smooth(sw + 1.4, sw + 2.6, T), .9)
    ostinato(m, S0["a19"] + .35, sw - .05, .165, [(38, 45, 50), (35, 47, 50), (31, 43, 50), (33, 45, 49)], .22, .85, 1, .85)
    strings(m, [(S0["a19"] + .4, (38, 45, 50, 57, None)), (sw - .75, (33, 45, 52, 57, 61)), (sw, (38, 50, 57, 62, 66)), (sw + 1.5, (43, 50, 59, 62, 67))], S0["a20"] + .75, lambda T: .10 + .62 * smooth(S0["a19"] + .4, sw + .1, T) - .50 * smooth(sw + .9, S0["a20"] + .5, T), .95)
    put(m, da.reverse_swell(1.3, (57, 61, 64, 69)), sw - 1.3, .22)
    put(m, drum(1.0, 44, .9, 2), sw, .95); put(m, drum(.55, 58, .5, 3), sw + .75, .6)
    for i, x in enumerate((38, 50, 57, 62, 66, 69)):
        key(m, sw + i * .018, x, .50, 3.0, .8)
    # 6. he tells us what they did, almost without music. then something in him turns, and the low strings turn with it
    key(m, s_("w7") - .75, 62, .22, 2.6); key(m, e_("w7") + .15, 65, .24, 2.4); key(m, e_("w8") + .18, 69, .28, 2.2); key(m, e_("w8") + .80, 65, .26, 2.6)
    a, b, z = s_("w15") - .1, e_("w16"), e_("w9") + .22
    put(m, drum(.8, 40, .9, 9), e_("w15") + .12, .8)
    ostinato(m, e_("w15") + .12, b + .05, .18, [(26 + 12, 45, 50), (38, 45, 50), (34, 46, 50), (34, 46, 53), (31, 43, 50), (33, 45, 49)], .20, .80, 1, .95)
    strings(m, [(a, (38, 45, 50, None, None)), (s_("w16") - .1, (38, 50, 53, 57, None)), ((s_("w16") + b) / 2, (34, 46, 53, 58, 62)), (b - .5, (33, 45, 52, 57, 61))], b + .25, lambda T: .10 + .62 * smooth(a, b, T), .95)
    put(m, da.reverse_swell(1.2, (45, 57, 61, 64)), b - 1.05, .20)
    put(m, drum(1.0, 44, 1.0, 2), b + .16, .95); key(m, b + .16, 38, .46, 3.0, .9); key(m, b + .16, 50, .40, 3.0, .8)
    strings(m, [(s_("w9") - .3, (31, 43, 50, 59, 62)), (e_("w9") - .9, (33, 45, 52, 57, 64))], z, lambda T: .10 + .16 * smooth(s_("w9"), z, T), .9)
    # A: Dee's shop. plucked, pleased with itself
    a, z = S0["a21"] + .04, S0["a22"]
    st = 60 / 124 / 2
    pt = [(43, 0), (62, 2), (67, 3), (38, 4), (62, 6), (66, 7), (40, 8), (59, 10), (64, 11), (45, 12), (61, 13), (64, 14), (67, 15)]
    bar = 0
    while a + bar * 16 * st < z:
        for nn, k in pt:
            t = a + (bar * 16 + k) * st
            if t < z - .06:
                put(m, pizz(nn, .9 if nn < 50 else .62, k), t, .62, -.2 + (nn - 40) / 60)
        bar += 1
    # B: a march that is enjoying itself more than he is
    a, z = S0["a22"] + .45, s_("w12") - .15
    st = 60 / 112 / 2
    for i in range(int((z - a) / st)):
        c = ((38, 50, 57), (38, 50, 58), (36, 48, 55), (33, 45, 52))[(i // 8) % 4]
        put(m, spic(c[0] if i % 2 == 0 else c[1 + (i // 2) % 2], .62 if i % 4 == 0 else .42, i), a + i * st, .95, -.1)
        if i % 4 == 0:
            put(m, drum(.42, 62, .22, i % 3), a + i * st, .5)
        if i % 8 in (6, 7):
            put(m, pizz(c[2] + 12, .5, i), a + i * st, .5, .3)
    put(m, drum(.8, 44, .7, 5), e_("p3") + .10, .8)
    # the joke is played dry; one pluck afterwards
    put(m, pizz(50, .8), e_("w12") + .16, .55); put(m, pizz(45, .7), e_("w12") + .42, .5)
    # 7. the doorway
    a, z = S0["a24"] + .25, EV["a26"]["click"]
    for k_, (n_, pn) in enumerate(((81, -.4), (86, .4))):
        t = ta(z - a)
        x = np.sin(2 * np.pi * midi(n_) * t + 1.1 * np.sin(2 * np.pi * 4.6 * t) * .05) * smooth(0, 2.2, t) * (.5 + .5 * smooth(z - a - 2.5, z - a, t))
        put(m, fade(x, .01, .01) * .010, a, 1.0, pn)
    key(m, e_("j5") + .18, 69, .30, 2.6); key(m, e_("j5") + .95, 65, .28, 2.6)
    strings(m, [(s_("j5") + .4, (38, None, None, None, None)), (s_("w13"), (38, 45, 50, None, None)), (S0["a26"], (34, 46, 53, 58, 62)), (e_("j6") + .1, (33, 45, 52, 57, 64))], z - .01, lambda T: .10 + .06 * smooth(s_("w13"), S0["a26"], T) + .62 * smooth(e_("j6") - .1, z, T) ** 1.3, 1.0)
    put(m, da.reverse_swell(1.5, (45, 57, 61, 64)), z - 1.5, .24)
    # the shutter. the card: the whole of the theme, once
    t = S0["end"] + .34
    put(m, drum(1.0, 41, 1.0, 7), t, .95)
    strings(m, [(t, (38, 50, 57, 62, 66)), (t + 1.35, (43, 50, 59, 62, 67)), (t + 2.35, (38, 45, 57, 62, 66))], DUR + .6, lambda T: .56 * (1 - .75 * smooth(t + 1.4, DUR + .3, T)), 1.0)
    key(m, t + .02, 69, .5, 2.4, 1.1); key(m, t + .92, 66, .42, 3.0, 1.1); key(m, t + .02, 38, .42, 3.0, .9)
    out = m.copy()
    wet = g.verb(m[:N + PAD].copy(), "lift_hall", 1.0)
    k = min(len(out), len(wet))
    out[:k] += .42 * wet[:k]
    return out


def sounds():
    s = bus()

    def bed(x, t0, t1, gain, pan=0, f=.12):
        n = int((t1 - t0) * SR)
        x = (x if x.ndim == 2 else pan2(x, pan))[:n].copy()
        k = min(int(f * SR), len(x) // 2)
        x[:k] *= np.linspace(0, 1, k)[:, None]; x[-k:] *= np.linspace(1, 0, k)[:, None]
        put(s, x, t0, gain)
    r = rng("film2")
    room = lambda sec, k: g.room_tone(sec, "night" if k % 2 else "first", k) * 1.0
    cloth = lambda t, sec=.45, gain=1.0, k=1: put(s, g.cloth(sec, "cotton", k), t, 1.3 * gain)
    paper = lambda t, k, gain=.5: put(s, da.paper(k, .22, 1.0), t, gain, .3 * math.sin(k * 3))
    # 1. night: the clock, the fridge, paper
    z = S0["title"]
    bed(room(z + 1, 1), 0, z, 1.5, f=.4)
    hum = lambda sec: sum(a_ * np.sin(2 * np.pi * f * ta(sec) + a_) for f, a_ in ((60, .6), (120, 1), (180, .35), (240, .3), (360, .12))) * .12
    bed(hum(z + .5), 0, z, .07, .4, .5)
    for i in range(int(z)):
        put(s, g.clock_tick(i % 2 == 1, i), .55 + i, .55, -.45)
    per = max(.62, (LEN["a01"] - .1) / 5.2)
    for i in range(int(LEN["a01"] / per) + 1):
        if i * per < LEN["a01"] - .3:
            paper(i * per + .06, i, .62); put(s, g.paper_tap(i), i * per + per * .68, .8, .1)
    for i, t in enumerate((S0["a02"] + .5, S0["a02"] + 1.5, S0["a03"] + .5)):
        paper(t, 20 + i, .35)
    cloth(s_("m2") - .1, .5, .7, 3); cloth(e_("m2") + .3, .5, .6, 4)
    # 2. late sun, birds, people who love him, too far away
    a, z = S0["a06"], S0["a07"]
    bed(g.birds(z - a + 1, .8, 3), a - .05, z, 1.0, f=.3); bed(la.noise_bed(z - a + 1, 300, 2600, 4), a - .05, z, .05, f=.3)
    put(s, lp(la.crowd(1.6, 3, .3), 2600, 1), s_("d1") - .5, .10, .3); put(s, lp(la.crowd(1.6, 8, .3), 2600, 1), e_("d2") - .3, .10, .3)
    cloth(e_("w3") - .2, .6, 1.0, 5); put(s, _shutter(), EV["a06"]["click"], .9)
    # 3. school: everybody is having a wonderful time
    a, z = S0["b07"], S0["a08"]
    tt = a + ta(z - a + .4)
    q = .55 + .45 * smooth(s_("k3") - .4, s_("k3") + .3, tt) - .50 * smooth(S0["c07"] - .2, S0["c07"] + .3, tt)
    c = la.crowd(z - a + 1, 5, .08)[: len(q)]
    bed(c * q[: len(c), None], a, z + .15, .17)
    put(s, _buzz(), a + .25, .16, .2); put(s, _buzz(), a + 1.2, .10, -.5)
    put(s, lv.steps(LEN["a07"], 1.88, 2), S0["a07"], .40); put(s, lv.steps(LEN["a07"] - 1.5, 3.3, 5), S0["a07"] + .1, .18, .5)
    for t, p in ((a + .6, -.7), (S0["a07"] + 2.4, .6)):
        put(s, da.clank(int(t * 10), .5), t, .16, p)
    put(s, lv.steps(1.4, 2.1, 7), S0["e07"] + .15, .34, -.25)  # he goes and sits with them
    near, far = [(a + .05, 0, .3), (a + .9, 1, -.3), (e_("k2") + .02, 2, -.5), (s_("k3") + .7, 0, -.2), (e_("k3") - .1, 3, .4), (e_("k3") + .15, 1, -.45)], [(S0["c07"] + .3, 2, .5), (e_("w14") + .1, 3, -.4), (e_("f1") + .0, 0, .5), (e_("f2") + .35, 1, -.3), (e_("f2") + .75, 2, .3), (e_("f2") + 1.1, 3, -.1)]
    for T, top, gg in ((near, 6500, .34), (far, 2300, .30)):
        for t, k, p in T:
            x = laugh(k)
            put(s, lp(x[: int(max(.3, z + .25 - t) * SR)], top, 1), t, gg, p)
    # 4. evening
    a, z = S0["a08"], S0["a16"]
    bed(room(z - a + 1, 7), a, z, 1.4); bed(g.birds(z - a + 1, .25, 9), a, z, .35)
    tn = EV["a11"]["turn"]
    x = da.water_run(tn - a + .3, 2)
    bed(x, a, tn + .12, .16, -.4, .1)  # the tap: she turns it off
    put(s, g.metal([(310, .05, 1), (820, .03, .5)], 6), tn - .02, .16, -.4)
    for i, t in enumerate((a + .3, a + 1.0, s_("j2") - .35)):
        paper(t, 30 + i, .5)
    sm = EV["a12"]["smile"]
    put(s, da.scribble(max(.3, sm - S0["a12"] - .55), 3), S0["a12"] + .05, .36, .1); put(s, da.scribble(.82, 9), sm - .32, .46, .1)
    paper(S0["a13"] + .1, 41, .5); cloth(S0["a15"] + .75, .6, .5, 12)
    # 5. the fridge
    a, z = S0["a16"], S0["a20"]
    sh = S0["a19"] + .25
    bed(hum(sh + .55 - a), a - .02, sh + .5, .34, .1); bed(room(z - a + 1, 9), a, z, 1.3)
    put(s, lv.thud(8), sh + .5, .75, .2); put(s, g.metal([(210, .1, 1), (540, .05, .5)], 3), sh + .5, .22, .2)
    sw = EV["a19"]["sw"]
    cloth(sw - .7, .8, 1.3, 11)
    # 6. his room, rain; the shop; the yard at five in the morning
    bed(da.rain(S0["a21"] - z + 1, 2), z - .1, S0["a21"], .26); bed(room(S0["a21"] - z + 1, 3), z, S0["a21"], 1.0)
    put(s, la.blip(76), z + .28, .10); cloth(s_("w7") - .6, .5, .6, 15)
    a, z = S0["a21"], S0["a22"]
    x = da.clippers(z - a - .3, 3)
    e = np.interp(np.arange(len(x)) / SR + a, [a, s_("d3") - .9, s_("d3") - .5, s_("d3") - .1, e_("d3"), e_("d3") + .15, z], [0, 0, 1, .28, .28, .9, .9])
    put(s, x * (e if x.ndim == 1 else e[:, None]), a, .30, -.25)
    put(s, g.tags(3, 2), EV["a21"]["dogs"] + .3, .8, .4); put(s, _yip(), min(z - .55, e_("d3") + .12), .34, .4)
    a, z = S0["a22"], S0["a23"]
    bed(g.birds(z - a + 1, .7, 13), a, z, .9); bed(la.noise_bed(z - a + 1, 200, 1800, 6), a, z, .06)
    put(s, _whistle(), a + .10, .20, .25)
    for i in range(int((z - a) / .70)):  # he is dying
        put(s, _pant(i), a + .55 + i * .698, .30, -.3)
    # 7. rain, a floorboard, the shutter
    a, z = S0["a23"], EV["a26"]["click"]
    bed(da.rain(z - a + 1, 5), a, z, .24); bed(room(z - a + 1, 3), a, z, 1.0)
    put(s, g.creak(.45, 170, 230, 4), S0["a24"] - .50, .30, .4); cloth(S0["a24"] + .3, .5, .6, 21)
    put(s, g.odo_detent(2), S0["a26"] + 1.2, .5, .1)
    put(s, _shutter(), z, 1.25)
    wet = g.verb(s.copy(), "lift_room", 1.0)
    k = min(len(s), len(wet))
    s[:k] += .22 * wet[:k]
    return s


def _shutter():
    t = ta(.16)
    r = rng("shut")
    x = np.zeros_like(t)
    for a, f in ((0, 2600), (.055, 1900)):
        n = r.standard_normal(len(t)) * np.where(t >= a, np.exp(-(t - a) / .007), 0)
        x += bp(n, f * .6, f * 1.7, 2)
    return fade(x, .001, .02) * .5


def _buzz():
    """a phone buzzing on wood"""
    t = ta(.42)
    e = smooth(0, .03, t) * (1 - smooth(.36, .42, t))
    return (np.tanh(2.2 * np.sin(2 * np.pi * 158 * t)) * .6 + bp(rng("bz").standard_normal(len(t)), 500, 1600, 2) * .25 * (np.sin(2 * np.pi * 158 * t) > 0)) * e * .5


def _whistle():
    t = ta(.42)
    f = 2650 + 110 * np.sin(2 * np.pi * 34 * t)
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) * (.62 + .38 * np.sin(2 * np.pi * 34 * t)) + .12 * bp(rng("wh").standard_normal(len(t)), 2000, 6000, 2)
    return fade(x * smooth(0, .015, t) * (1 - smooth(.33, .42, t)), .002, .02) * .4


def _pant(k):
    """out, and in again"""
    t = ta(.62)
    r = rng("pant", k)
    e = np.exp(-((t - .10) / .075) ** 2) + .55 * np.exp(-((t - .43) / .085) ** 2)
    n = r.standard_normal(len(t))
    return fade((bp(n, 500, 1500, 2) + .5 * bp(n, 1900, 3400, 2)) * e, .01, .05) * .28


LAUGH = {}


def laugh(k):
    """other people's fun: laughs acted by the same voices as the dialogue (laugh_K.wav beside the voice track)"""
    if k not in LAUGH:
        import soundfile as sf
        x, sr = sf.read(os.path.join(os.path.dirname(os.path.abspath(sys.argv[1])), "laughs", f"laugh_{k}.wav"))
        x = np.interp(np.arange(int(len(x) * SR / sr)) * sr / SR, np.arange(len(x)), x)
        LAUGH[k] = fade(x / (np.sqrt((x[np.abs(x) > .1 * np.abs(x).max()] ** 2).mean()) + 1e-9) * .16, .02, .12)
    return LAUGH[k]


def _yip():
    o = np.zeros(int(.42 * SR))
    for a in (0, .20):
        t = ta(.13)
        f = 620 + 480 * np.exp(-((t - .035) / .03) ** 2)
        p = 2 * np.pi * np.cumsum(f) / SR
        x = sum(np.sin(p * h) / h ** .9 for h in range(1, 9)) * np.sin(np.pi * t / .13) ** .7
        i = int(a * SR)
        o[i:i + len(x)] += bp(x, 500, 5200, 1)
    return o * .4


# where each line is spoken: how much room there is round it, how far off it is, which side it comes from
PLACE = dict(d1=(.16, 3600, .20, -2.0), d2=(.16, 3600, .20, -2.0), k1=(.42, 5200, -.45, 0), k2=(.42, 5200, -.55, 0), k3=(.42, 5200, -.40, 0), p1=(.16, 7000, .25, 0), p2=(.12, 9000, .05, 0), m1=(.12, 9000, 0, 0), m2=(.12, 9000, 0, 0),
             w1=(.03, 12000, 0, 0), w2=(.03, 12000, 0, 0), j1=(.20, 6500, 0, 0), m3=(.18, 6500, -.18, 0), d3=(.14, 9000, -.12, 0), w10=(.03, 12000, 0, 0), w11=(.03, 12000, 0, 0), w14=(.22, 9000, .05, 0), f1=(.22, 9000, -.05, 0), f2=(.20, 10000, -.05, 0), p3=(.05, 9000, .18, 0), j5=(.14, 8000, .08, 0), j6=(.08, 10000, .05, 0))


def dialogue(x):
    v = np.zeros((N + PAD, 2))
    send, hall = v.copy(), v.copy()
    for i, l in L.items():
        a, b = int(max(0, l["s"] - .05) * SR), int((l["e"] + .10) * SR)
        y = hp(x[a:b], 72, 2)
        rv, top, pan, db = PLACE.get(i, (.10, 11000, 0, 0))
        y = peq(peq(y, 230, 1.0, .8), 3200, 1.8, .9)
        if top < 11000:
            y = lp(y, top, 1)
        e = np.sqrt(lp(y ** 2, 12, 1).clip(1e-9))
        y = y * np.clip((.10 / np.maximum(e, .02)) ** .22, .75, 1.4) * 10 ** (db / 20)
        put(v, y, a / SR, 1.0, pan)
        put(hall if (i[0] in "kdf" or i == "w14") and i != "d3" else send, y, a / SR, rv, pan * .5)
    for q, n in ((send, "lift_room"), (hall, "lift_hall")):
        w = g.verb(q, n, 1.0)
        k = min(len(v), len(w))
        v[:k] += w[:k]
    return v


def main(voice, out):
    import soundfile as sf
    x, sr = sf.read(voice, dtype="float64")
    x = np.pad(x, (0, max(0, N + PAD - len(x))))[: N + PAD]
    v = dialogue(x)
    mus, sfx = score(), sounds()
    fit = lambda d, n: np.pad(d, (0, max(0, n - len(d))), mode="edge")[:n]
    dm, df = la.duck_env(x, 9.0), la.duck_env(x, 3.0)
    music, fx = mus * fit(dm, len(mus))[:, None], sfx * fit(df, len(sfx))[:, None]
    I = lambda q: g.integrated(q[:N])
    a, b, c = I(v), I(mus), I(sfx)
    gm, gf = 10 ** ((a - 3.5 - b) / 20), 10 ** ((a - 11.0 - c) / 20)
    mix = (v[: len(mus)] + music * gm + fx * gf)[:N]
    mix[int(S0["title"] * SR):int((S0["title"] + .02) * SR)] *= 1
    mix *= np.clip((DUR - np.arange(N) / SR) / .7, 0, 1)[:, None]
    for _ in range(3):
        mix = g.limit(mix * 10 ** ((-14.0 - g.integrated(mix)) / 20))
    g.write_wav24(out, mix)
    print(f"mix {g.integrated(mix):.1f} LUFS, true peak {g.true_peak_db(mix):.1f} dBTP, {DUR:.2f} s; voice {a:.1f} music {b:.1f} fx {c:.1f}")
    rest = (music * gm + fx * gf)[:N]
    rm = lambda q, s0, e0: 20 * np.log10(np.sqrt((q[int(s0 * SR):int(e0 * SR)] ** 2).mean()) + 1e-9)
    print("voice over bed, dB:", " ".join(f"{i}:{rm(v, l['s'], l['e']) - rm(rest, l['s'], l['e']):.0f}" for i, l in L.items()))


if __name__ == "__main__":
    main(*sys.argv[1:3])
