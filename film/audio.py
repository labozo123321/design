"""The soundtrack of In the Picture, episode 1: score and every sound synthesised, the narration on top.
   python3 audio.py VOICE.wav OUT.wav

THE SCORE  78 BPM, D major. A felt piano that starts with two notes and only gets a whole tune when June draws him in;
           a lazy kick-and-shaker groove for school that stops dead on "I was right there"; piano alone for the photos,
           one glass note as the smile is drawn; fridge hum and nothing else; the first full chord when he pushes his hair
           back; a bad gym beat through a phone speaker; the groove again, hopeful, for A and B; then the two notes.
MIX        -14 LUFS, true peak under -1 dBTP; the score ducks 8 dB under the voice."""
import importlib.util, json, os, sys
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
EV = {k: {e: S0[k] + t for e, t in v["ev"].items()} for k, v in TL["shots"].items()}
LEN = {k: v["frames"] / 24 for k, v in TL["shots"].items()}
L = TL["lines"]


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


BPM = 78
Q = 60 / BPM
# D  | Bm7 | G  | A      (low, then the hand)
PROG = [(38, (57, 62, 66)), (35, (57, 62, 66)), (43, (59, 62, 67)), (45, (57, 61, 64))]
TUNE = [(0, 78), (.75, 76), (1.5, 74), (2.5, 69), (4, 71), (4.75, 74), (5.5, 73), (6.5, 69), (8, 67), (8.75, 71), (9.5, 74), (10.5, 76), (12, 73), (13, 69), (14, 71)]


def arp(mus, t0, bars, vel=.6, start=0, tune=0.0, low=True, rate=.5):
    for b in range(bars):
        lo, ch = PROG[(b + start) % 4]
        t = t0 + b * 4 * Q
        if low:
            put(mus, felt(lo + 12, 3.2, vel * .8, b), t, .9, -.1)
        pat = [ch[0], ch[1], ch[2], ch[1] + 12, ch[2], ch[1], ch[0], ch[1]]
        for i, m in enumerate(pat):
            if rate == 1 and i % 2:
                continue
            h = rng("hum", b, i, start)
            put(mus, felt(m, 2.0, vel * (.72 + .2 * (i % 4 == 0) + h.uniform(-.06, .06)), i), t + i * Q * .5 + h.uniform(-.008, .012), .62, .15 * np.sin(i))
    if tune:
        for q, m in TUNE:
            if q < bars * 4:
                put(mus, felt(m, 3.0, .8, 7), t0 + q * Q + .008, tune, .12)


def groove(mus, t0, t1, start=0, bright=1.0, drums=1.0, gain=1.0):
    t, i = t0, 0
    while t < t1 - .02:
        b = i // 8
        lo, ch = PROG[(b + start) % 4]
        s = i % 8
        if s in (0, 5):
            put(mus, lp(la.kick(i, .8), 1800, 1), t, .62 * drums * gain)
            put(mus, la.bass(lo, Q * (.9 if s == 0 else .5), i), t, .55 * gain)
        if s in (2, 6):
            put(mus, lp(la.snap_clap(i), 5200, 1), t + .006, .26 * drums * gain, .1)
        sw = .035 if s % 2 else 0
        put(mus, la.shaker(i), t + sw, .20 * drums * (1.0 if s % 2 else .6) * gain, .35)
        if s in (0, 3, 6):
            for k, m in enumerate(ch):
                put(mus, la.pluck(m + 12 * (k == 0), .7, .6 * bright, i + k), t + sw + k * .012, .30 * gain, -.3 + .25 * k)
        t = t0 + (i + 1) * Q * .5
        i += 1


def score():
    m = bus()
    # two notes, before anything
    put(m, felt(69, 3, .55), EV["s01"]["yeah"] + .05, .6)
    put(m, felt(66, 3, .5), EV["s01"]["yeah"] + .95, .55)
    a = S0["s02"] + .15
    arp(m, a, 2, .52, 0, 0, True, 1)
    # yard: warm, moving
    t4, t5 = S0["s04"], S0["s05"]
    put(m, la.pad_chord((50, 57, 62, 66), 2.6, 1100, 1, att=.8), t4 - .3, .42)
    put(m, la.pad_chord((43, 59, 62, 67), LEN["s04"] - 2.4, 1300, 2, att=.7, rel=.7), t4 + 2.4, .42)
    arp(m, t4 + .05, 1, .6, 0, 0); arp(m, t4 + .05 + 4 * Q, 1, .62, 2, 0)
    stop = EV["s06"]["right"] - .16
    groove(m, t5, stop, 1, .9, 1.0, .95)
    put(m, felt(66, 3.4, .5), EV["s06"]["right"] + .35, .7)
    # the photos: piano alone
    t7 = S0["s07"] + .2
    arp(m, t7, 2, .50, 0, 0, True, 1)
    put(m, felt(62, 4, .5), L[8]["s"] + .3, .7); put(m, felt(57, 4, .45), L[8]["s"] + .35, .6)
    # she draws him in: the tune
    t9 = L[9]["s"] - .05
    arp(m, t9, 3, .55, 0, .62)
    put(m, la.pad_chord((50, 57, 62, 66), 3.0, 900, 3, att=1.6), t9, .30)
    put(m, la.pad_chord((47, 57, 62, 66), 3.0, 1000, 4, att=1.0), t9 + 4 * Q, .34)
    put(m, la.pad_chord((43, 59, 62, 67), 3.4, 1100, 5, att=1.0, rel=1.4), t9 + 8 * Q, .36)
    sm = EV["s09"]["smile"] + .28
    put(m, la.celesta(86, 2.4), sm, .34, .15); put(m, la.celesta(90, 2.6), sm + .13, .30, .2)
    # "I don't know where she got that"
    put(m, felt(69, 4, .5), EV["s10"]["got"] + .15, .75); put(m, felt(66, 4.5, .45), EV["s10"]["got"] + .95, .7)
    # deciding: a slow swell into the one full chord
    t12 = S0["s12"]
    hit = EV["s12"]["real"] - .62
    put(m, la.pad_chord((43, 50, 59, 62), hit - t12 - .6, 900, 6, att=2.0, rel=.9), t12 + .3, .42)
    put(m, da.reverse_swell(1.9, (57, 61, 64, 69)), hit - 1.9, .30)
    for i, x in enumerate((38, 50, 57, 62, 66, 69, 74)):
        put(m, felt(x, 5, .85, i), hit + i * .022, .62, -.3 + .1 * i)
    put(m, la.pad_chord((38, 50, 57, 62, 66), 1.7, 1900, 7, att=.12, rel=.35), hit, .62)
    put(m, la.bell(81, 2.5), hit + .05, .10, .3)
    # A and B: the groove, on its feet
    t14 = EV["s14"]["no"] + .05
    t17 = S0["s17"]
    groove(m, t14, t17 - .02, 2, 1.0, .85, .80)
    put(m, la.pad_chord((43, 55, 59, 62), 3.4, 1200, 8, att=1.0), t14, .26)
    # vote: held breath, building
    put(m, la.pad_chord((45, 57, 61, 64), LEN["s17"] - .2, 1500, 9, att=.5, rel=.8), t17, .46)
    for i in range(int(LEN["s17"] / (Q * .5))):
        put(m, la.pluck((69, 73, 76, 81)[i % 4], .5, .7, i), t17 + i * Q * .5, .10 + .012 * i, .3 * (-1) ** i)
        if i % 2 == 0:
            put(m, lp(la.kick(i, .6), 900, 1), t17 + i * Q * .5, .40)
    # the two notes again, answered
    e = S0["s18"] + .1
    put(m, la.pad_chord((38, 50, 57, 62), 3.2, 900, 10, att=.4, rel=1.6), e, .36)
    put(m, felt(69, 4, .55), e, .75); put(m, felt(66, 4, .5), e + .9, .7)
    off = EV["s18"]["off"]
    put(m, felt(62, 5, .5), off + .55, .75); put(m, felt(50, 5, .5), off + .57, .6); put(m, la.celesta(86, 3), off + 1.35, .14, .2)
    wet = g.verb(m[:N + PAD].copy(), "lift_hall", 1.0)
    out = m.copy()
    k = min(len(out), len(wet))
    out[:k] += .30 * wet[:k]
    # the phone's own music: a gym beat through a tiny speaker, cut off mid-bar
    ph = np.zeros(N + PAD)
    a0, a1 = S0["s13"], EV["s14"]["different"] + .42
    n = int((a1 - a0) * SR)
    x = np.zeros(n + SR)
    bt = 60 / 140
    for i in range(int((a1 - a0) / (bt / 2)) + 1):
        t = int(i * bt / 2 * SR)
        def ad(y, k_):
            q = min(len(y), len(x) - t)
            x[t:t + q] += y[:q] * k_
        if i % 4 in (0, 3):
            ad(la.kick(i, 1.4), 1.0)
        ad(la.hat(i), .35)
        cb = np.sign(np.sin(2 * np.pi * midi((62, 62, 65, 60, 62, 67, 65, 60)[i % 8]) * ta(.17))) * np.exp(-ta(.17) / .06)
        ad(cb, .5)
        ad(np.tanh(3 * np.sin(2 * np.pi * midi((38, 38, 41, 36)[(i // 2) % 4]) * ta(.2))), .5)
    x = x[:n]
    x = bp(np.tanh(1.6 * x), 480, 4200, 2)
    x[-600:] *= np.linspace(1, 0, 600)
    ph[int(a0 * SR):int(a0 * SR) + n] = x
    out += pan2(ph, .08)[: len(out)] * .15
    return out


def beep():
    t = ta(.16)
    return fade(np.sin(2 * np.pi * 2010 * t) * .5 + .08 * np.sin(2 * np.pi * 4020 * t), .004, .02)


def sounds():
    s, b = bus(), bus()
    def bed(x, t0, t1, gain, pan=0, f=.25):
        n = int((t1 - t0) * SR)
        x = (x if x.ndim == 2 else pan2(x, pan))[:n].copy()
        k = int(f * SR)
        x[:k] *= np.linspace(0, 1, k)[:, None]; x[-k:] *= np.linspace(1, 0, k)[:, None]
        put(b, x, t0, gain)
    r = rng("film")
    rain = lambda sec, k: da.rain(sec, k)
    room = lambda sec, k: la.noise_bed(sec, 60, 420, k)
    # 1 bedroom, rain on the glass
    for a_, z_, k in ((0, S0["s04"], 1), (S0["s13"], S0["s15"], 2), (S0["s17"], DUR + 1.5, 3)):
        bed(rain(z_ - a_ + 1, k), max(0, a_ - .12), z_ + .12, .30)
        bed(room(z_ - a_ + 1, k), a_, z_, .10)
    put(s, g.switch_click(1), .18, .5); put(s, la.blip(76), .21, .10)
    fl = EV["s01"]["accident"]
    put(s, g.cloth(.35, "cotton", 2), fl, 1.6); put(s, la.whoosh(.25, 300, 900, 2), fl - .02, .18)
    end1 = S0["s02"]
    put(s, la.whoosh(.55, 260, 1500, 3), end1 - .45, .55); put(s, g.pillow(2, .8), end1 + .02, .8); put(s, g.phone_down(1), end1 + .03, .5)
    # 3 thumb on glass
    z = EV["s03"]["zero"]
    for t in (S0["s03"] + .12, S0["s03"] + .55, z - 1.25):
        put(s, bp(rng("sw", t).standard_normal(int(.28 * SR)), 1500, 5200, 2) * np.hanning(int(.28 * SR)), t, .055)
    for i in range(34):
        u = i / 34
        put(s, g.odo_tick(i), S0["s03"] + .15 + (z - S0["s03"] - .3) * (u ** .9), .10 + .05 * r.random(), .2 * np.sin(i))
    put(s, la.pop(60), z + .02, .22)
    # 4 yard
    t4, t5 = S0["s04"], S0["s05"]
    bed(la.noise_bed(t5 - t4 + 1, 300, 2600, 4), t4 - .1, t5 + .1, .055)
    for i in range(9):
        t = t4 + r.uniform(0, LEN["s04"] - .4)
        f = r.uniform(3000, 4600); q = ta(.09)
        for k in range(r.integers(1, 4)):
            put(s, fade(np.sin(2 * np.pi * (f + 900 * np.sin(2 * np.pi * 22 * q)) * q) * np.hanning(len(q)), .004, .01), t + k * .13, .022, r.uniform(-.8, .8))
    put(s, la.crowd(1.5, 3, .5), EV["s04"]["group"] - .25, .14, -.2)
    tk = EV["s04"]["take"]
    put(s, g.cloth(.5, "cotton", 5), tk - .3, 1.4)
    put(s, _shutter(), t5 - .20, .55)
    # 5 hallway
    t6 = S0["s06"]
    bed(la.crowd(t6 - t5 + 1, 5, .15), t5 - .1, t6 + .15, .16)
    put(s, lv.steps(LEN["s05"], 1.96, 2), t5, .35); put(s, lv.steps(LEN["s05"], 3.4, 5), t5 + .1, .22, .5); put(s, lv.steps(LEN["s05"], 3.1, 6), t5 + .2, .20, -.5)
    for t, p in ((t5 + .7, -.7), (t5 + 2.6, .6)):
        put(s, da.clank(int(t * 10), .5), t, .16, p)
    bp_ = min(t5 + LEN["s05"] - 1.0, EV["s05"]["hair"] - .1)
    put(s, lv.thud(3), bp_, .45); put(s, g.cloth(.3, "cotton", 7), bp_, 1.8); put(s, g.cloth(.45, "cotton", 8), EV["s05"]["hood"] - .3, 1.8)
    # 6 classroom: a clock, a pen ticking names off
    t7 = S0["s07"]
    bed(room(t7 - t6 + 1, 6), t6, t7, .16)
    for i in range(int(LEN["s06"])):
        put(s, g.clock_tick(i % 2 == 1, i), t6 + .3 + i, .5, .4)
    for i in range(5):
        put(s, da.scribble(.12, i), t6 + .32 + .38 * i, .28, -.3)
    # 7-9 the kitchen, photos, the marker
    t10 = S0["s10"]
    bed(room(t10 - t7 + 1, 7), t7, t10, .15)
    bed(la.noise_bed(t10 - t7 + 1, 90, 240, 8), t7, t10, .06)
    per = (LEN["s07"] - .2) / 5
    for i in range(5):
        put(s, da.paper(i, .2, 1.0), t7 + i * per + .05, .55, -.2); put(s, g.paper_tap(i), t7 + i * per + per * .93, .7, .2)
    put(s, da.paper(9, .3, 1.0), S0["s08"] + .5, .45)
    a, k, sm = EV["s09"]["drew"], EV["s09"]["phone"], EV["s09"]["smile"]
    for x, y in ((a, a + .75), (a + .8, a + 1.65), (a + 1.7, k - 1.05), (k - 1.0, k - .30), (k - .20, k + .85), (k + .95, sm - .48), (sm - .32, sm + .30)):
        put(s, da.scribble(max(.12, y - x), int(x * 7)), x, .34, .1)
    # 10-12 the fridge
    t13 = S0["s13"]
    sh = S0["s12"] + .25
    t = ta(sh + .5 - t10 + .4)
    hum = sum(a_ * np.sin(2 * np.pi * f * t + a_) for f, a_ in ((60, .6), (120, 1), (180, .35), (240, .3), (360, .12)))
    bed(hum * .12 * (1 + .1 * np.sin(2 * np.pi * 7 * t)), t10 - .05, sh + .52, .42)
    bed(room(t13 - t10 + 1, 9), t10, t13, .14)
    bz = EV["s11"]["beeping"]
    for i in range(3):
        put(s, beep(), bz + i * .30, .16, .25)
    put(s, lv.thud(8), sh + .5, .8, .2); put(s, g.metal([(210, .1, 1), (540, .05, .5)], 3), sh + .5, .25, .2)
    rl = EV["s12"]["real"] - .62
    put(s, g.cloth(.7, "cotton", 11), rl - .65, 1.8); put(s, la.whoosh(.5, 500, 2200, 9), rl - .22, .14)
    # 14 the phone goes
    no = EV["s14"]["no"] - .15
    put(s, g.cloth(.4, "cotton", 12), no - .3, 1.8); put(s, la.whoosh(.35, 400, 1400, 12), no, .22); put(s, g.pillow(5, 1.0), no + .40, .9, -.3)
    # 15 clippers
    t15, t16 = S0["s15"], S0["s16"]
    cu = EV["s15"]["cut"]
    x = da.clippers(t16 - cu + .55, 3)
    put(s, fade(x, .05, .06), cu - .5, .30, -.25)
    dg = EV["s15"]["dogs"]
    put(s, g.tags(3, 2), dg - .25, .8, .4); put(s, _yip(), dg + .42, .32, .4)
    # 16 the kitchen at ten
    bed(room(LEN["s16"] + 1, 10), t16, S0["s17"], .16)
    for i in range(4):
        put(s, g.clock_tick(i % 2 == 1, i + 9), t16 + .25 + i, .8, -.4)
    put(s, _buzz(), t16 + .35, .32); put(s, _buzz(), EV["s16"]["ten"] + .55, .30)
    # 17 paper in his hands; two soft taps as the cards land
    put(s, da.paper(12, .3, .8), S0["s17"] + .1, .4)
    for k_ in ("a", "b"):
        put(s, la.pop(64 if k_ == "a" else 69), EV["s17"][k_] - .02, .30)
    # 18 lamp off
    off = EV["s18"]["off"]
    put(s, g.switch_click(4), off, 1.3, .2)
    wet = g.verb(s.copy(), "lift_room", 1.0)
    k = min(len(s), len(wet))
    s[:k] += .22 * wet[:k]
    return s, b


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


def main(voice, out):
    import soundfile as sf
    x, sr = sf.read(voice, dtype="float64")
    vo = np.zeros(N + PAD)
    vo[: min(len(x), len(vo))] = x[: len(vo)]
    vo = hp(vo, 75, 2); vo = peq(vo, 210, 1.5, .8); vo = peq(vo, 420, -1.5, 1.0); vo = peq(vo, 3400, 2.5, .9); vo = peq(vo, 7500, 1.0, .8)
    e = np.sqrt(lp(vo ** 2, 12, 1).clip(1e-9))
    vo *= np.clip((.10 / np.maximum(e, .02)) ** .28, .7, 1.5)  # a gentle levelling, so quiet lines stay quiet but clear
    v = pan2(vo, 0)
    air = g.verb(v.copy(), "lift_room", 1.0)
    k = min(len(v), len(air)); v[:k] += .045 * air[:k]
    mus, (sfx, amb) = score(), sounds()
    dm, df = la.duck_env(np.r_[vo][: len(mus)], 8.0), la.duck_env(np.r_[vo][: len(mus)], 3.0)
    def fit(d, n):
        return np.pad(d, (0, max(0, n - len(d))), mode="edge")[:n]
    music = mus * fit(dm, len(mus))[:, None]
    fx = sfx * fit(df, len(sfx))[:, None] + amb * fit(df, len(amb))[:, None]
    I = lambda q: g.integrated(q[:N])
    a, b, c = I(v), I(mus), I(sfx + amb)
    mix = (v + music * 10 ** ((a - 5.5 - b) / 20) + fx * 10 ** ((a - 9.0 - c) / 20))[:N]
    mix *= np.clip((DUR - np.arange(N) / SR) / .9, 0, 1)[:, None]
    for _ in range(3):
        mix = g.limit(mix * 10 ** ((-14.0 - g.integrated(mix)) / 20))
    g.write_wav24(out, mix)
    print(f"mix {g.integrated(mix):.1f} LUFS, true peak {g.true_peak_db(mix):.1f} dBTP, {DUR:.2f} s; voice {a:.1f} music {b:.1f} fx {c:.1f}")
    # is the voice always on top? voice vs everything else, line by line
    rest = mix * 0 + (music * 10 ** ((a - 5.5 - b) / 20) + fx * 10 ** ((a - 9.0 - c) / 20))[:N]
    rm = lambda q, s_, e_: 20 * np.log10(np.sqrt((q[int(s_ * SR):int(e_ * SR)] ** 2).mean()) + 1e-9)
    print("voice over bed, dB:", " ".join(f"{i}:{rm(v, l['s'], l['e']) - rm(rest, l['s'], l['e']):.0f}" for i, l in enumerate(L)))


if __name__ == "__main__":
    main(*sys.argv[1:3])
