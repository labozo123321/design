"""The track and every sound in Background Guy, made from nothing here. 144 BPM, 30 bars, D minor and home to F.
   python3 music.py OUT.wav

bars 0-2 a cheeky little shop tune . 3-4 four hits . 5 waking up . 6 the driver . 7 he remembers (climb)
bars 8-14 the drop . 15-16 half time . 17-21 a heartbeat and a piano . 22-24 it all winds up again . 25 waiting . 26 the truck . 27-29 the shop tune comes back, warm"""
import importlib.util, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
_s = importlib.util.spec_from_file_location("faudio", os.path.join(HERE, "../film/audio.py")); fa = importlib.util.module_from_spec(_s); _s.loader.exec_module(fa)
la, g = fa.la, fa.g
SR, rng, ta, midi, smooth, lp, hp, bp, fade, pan2 = g.SR, g.rng, g.ta, g.midi, g.smooth, g.lp, g.hp, g.bp, g.fade, g.pan2
sys.path.insert(0, HERE)
from script import SH, BEAT
DUR = 50.0
N = int(DUR * SR); PAD = SR * 4
B = lambda bar, beat=0.0: (bar * 4 + beat) * BEAT
bus = lambda: np.zeros((N + PAD, 2))


def put(b, x, t, gain=1.0, pan=0.0):
    x = np.asarray(x, float); x = pan2(x, pan) if x.ndim == 1 else x
    i = int(round(t * SR)); s = max(0, -i); i = max(0, i); j = min(len(b), i + len(x) - s)
    if j > i:
        b[i:j] += x[s:s + j - i] * gain


_C = {}
def once(k, f):
    if k not in _C:
        _C[k] = f()
    return _C[k]


# ---------------------------------------------------------------------------------------------- instruments
def kick(v=1.0):
    def f():
        t = ta(.34); p = 2 * np.pi * np.cumsum(47 + 190 * np.exp(-t / .016) + 60 * np.exp(-t / .05)) / SR
        return fade(np.tanh(2.6 * np.sin(p) * np.exp(-t / .13)) * .9 + .35 * bp(rng("k").standard_normal(len(t)), 2000, 7000, 2) * np.exp(-t / .0022), 0, .05)
    return once("kick", f) * v


def snare(v=1.0):
    def f():
        t = ta(.26); r = rng("sn"); x = bp(r.standard_normal(len(t)), 1100, 8500, 2) * (np.exp(-t / .055) + .5 * np.exp(-np.abs(t - .013) / .006))
        return fade(np.tanh(1.8 * x + 1.1 * np.sin(2 * np.pi * (185 + 90 * np.exp(-t / .01)) * t) * np.exp(-t / .05)) * .62, 0, .04)
    return once("snare", f) * v


def sub(n, sec, drive=2.4):
    """a long low note that bites at the front"""
    def f():
        t = ta(sec + .05); fr = midi(n) * (1 + .9 * np.exp(-t / .012)); x = np.sin(2 * np.pi * np.cumsum(fr) / SR)
        x = np.tanh(drive * x * (1 + .8 * np.exp(-t / .05))) * np.exp(-t / (sec * 1.4)); return fade(lp(x, 1500, 1) * .5, .002, .05)
    return once(("sub", n, round(sec, 3), drive), f)


def stab(notes, sec=.26, bright=3800, v=1.0):
    """a fat section of saws, short"""
    def f():
        t = ta(sec + .1); r = rng("stab", *notes); out = np.zeros((len(t), 2))
        for n in notes:
            for k, d in enumerate((-.12, -.05, .06, .13)):
                out[:, k % 2] += g.polyblep_saw(np.full(len(t), midi(n + d)), r)
        for c in (0, 1):
            a = lp(out[:, c], bright, 2); b = lp(out[:, c], bright * .25, 2); m = np.exp(-t / .07); out[:, c] = a * m + b * (1 - m)
        e = smooth(0, .006, t) * np.exp(-t / (sec * .8)); return np.tanh(out * e[:, None] / (len(notes) * 1.5)) * .55
    return once(("stab", tuple(notes), sec, bright), f) * v


def lead(n, sec=.2, soft=False):
    """the shop tune's voice: a hollow, plucky pulse"""
    def f():
        t = ta(sec + .16); fr = midi(n); x = np.zeros(len(t))
        for h in range(1, int(min(24, 9000 / fr)) + 1):
            x += np.sin(np.pi * h * .28) / h * np.sin(2 * np.pi * fr * h * t + .3 * h) * np.exp(-t * h * (.9 if soft else .35) / .12)
        return fade(x * smooth(0, .003, t) * np.exp(-t / (sec * 1.1)) * .5, 0, .04)
    return once(("lead", n, round(sec, 3), soft), f)


def screech(sec=.5, f0=1500, f1=950, seed=0):
    t = ta(sec); r = rng("scr", seed); w = f0 + (f1 - f0) * t / sec + 60 * lp(r.standard_normal(len(t)), 30, 1) * 8
    x = sum(a * np.sin(2 * np.pi * np.cumsum(w * k) / SR) for k, a in ((1, 1), (1.51, .6), (2.03, .5), (2.9, .3)))
    return fade((np.tanh(1.5 * x) * .3 + bp(r.standard_normal(len(t)), 900, 5000, 2) * .5) * np.sin(np.pi * np.clip(t / sec, 0, 1)) ** .5 * .3, .01, .08)


def crash(seed=0, big=1.0):
    t = ta(1.3); r = rng("crash", seed); x = np.zeros(len(t))
    for k in range(16):
        f = r.uniform(180, 3800); x += np.sin(2 * np.pi * f * t + r.uniform(0, 6)) * np.exp(-t / r.uniform(.03, .22)) * r.uniform(.3, 1) * (220 / f) ** .25
    x = np.tanh(x * .5) + bp(r.standard_normal(len(t)), 300, 7000, 2) * np.exp(-t / .07) * 1.3; b = la.boom(seed, 50, .32)
    y = np.zeros(max(len(t), len(b))); y[:len(t)] += x * .42; y[:len(b)] += b * .8; return fade(y * big * .7, 0, .2)


def motor(sec, f0=60, f1=110, seed=0):
    t = ta(sec); r = rng("mot", seed); f = f0 + (f1 - f0) * t / sec; ph = 2 * np.pi * np.cumsum(f) / SR
    return fade(lp(np.tanh(2 * sum(np.sin(k * ph + k) / k ** .7 for k in range(1, 9))) + .3 * r.standard_normal(len(t)), 1300, 2) * .22, .03, .08)


def horn(sec=.5, a=(311, 392)):
    t = ta(sec); return fade(lp(sum(np.tanh(3 * np.sin(2 * np.pi * f * t)) for f in a), 2600, 2) * .16, .012, .06)


def clink():
    t = ta(.5); return fade(sum(a * np.sin(2 * np.pi * f * t) * np.exp(-t / d) for f, a, d in ((900, .5, .03), (1720, .5, .025), (420, .8, .02))) * .5, 0, .05)


# ---------------------------------------------------------------------------------------------- the tune
TUNE = [(0, 74), (.5, 77), (.75, 74), (1.5, 72), (2, 69), (2.5, 72), (3, 74), (3.25, 77), (3.5, 79)]
TUNE2 = [(0, 81), (.5, 79), (.75, 77), (1.5, 79), (2, 74), (2.5, 77), (2.75, 74), (3, 72), (3.5, 69)]
HOOK = [(0, 74), (.75, 77), (1, 81), (1.75, 79), (2, 77), (2.5, 74), (3, 72), (3.5, 74), (3.75, 69)]
CH = [(38, (62, 65, 69)), (34, (62, 65, 70)), (41, (60, 65, 69)), (36, (60, 64, 67))]  # Dm Bb F C


def score():
    d, m, q = bus(), bus(), bus()  # drums, music, quiet things
    def drums(bar, lvl=1.0, four=True, brk=False, clap=True, hats=2, last=4):
        for b in range(last):
            if four or b in (0, 2):
                put(d, kick(), B(bar, b), .92 * lvl)
            if clap and b % 2 == 1:
                put(d, snare(), B(bar, b), .78 * lvl)
            for h in range(hats):
                put(d, la.hat(b * 4 + h, h == hats // 2 and hats > 1), B(bar, b + h / hats), (.55, .8)[h == hats // 2] * lvl, (-.3, .3)[h % 2])
        if brk:
            for x, v in ((.75, .5), (1.75, .35), (2.25, .55), (2.75, .6), (3.75, .5)):
                put(d, snare() if x in (1.75, 3.75) else kick(), B(bar, x), v * lvl)
    def bassline(bar, n, pat=((0, .7), (.75, .35), (1.5, .6), (2.5, .4), (3, .6)), v=1.0, drive=2.4, up=()):
        for x, L in pat:
            put(m, sub(n + (12 if x in up else 0), L * BEAT * 1.15, drive), B(bar, x), v)
    def tune(bar, T_, tr=0, v=.5, soft=False, oct_=False, b=None):
        for x, n in T_:
            put(b if b is not None else m, lead(n + tr, .16, soft), B(bar, x), v, -.12); put(b if b is not None else m, lead(n + tr, .16, soft), B(bar, x + .375), v * .28, .5)
            if oct_:
                put(m, lead(n + tr - 12, .2), B(bar, x), v * .7, .15)
    # the shop tune
    for bar, T_, c in ((0, TUNE, 0), (1, TUNE2, 1), (2, TUNE, 0)):
        drums(bar, .85, hats=2, last=4); bassline(bar, CH[c][0], v=.75); tune(bar, T_, 0, .55)
        for b in (.5, 1.5, 2.5, 3.5):
            put(m, stab(CH[c][1], .10, 2400), B(bar, b), .45)
    # four ways to go
    for bar, c in ((3, 1), (4, 3)):
        drums(bar, .95, brk=True); bassline(bar, CH[c][0], v=.85); tune(bar, TUNE2 if bar == 3 else TUNE, 0, .45)
        for b in (0, 2):
            put(m, stab([n - 12 for n in CH[c][1]] + list(CH[c][1]), .34, 4600), B(bar, b), .85)
    # waking up
    for k in range(16):
        put(m, lead((62, 65, 69, 74, 77, 81, 86, 89)[k % 8], .12, True), B(5, k / 4), .34, (-.5, .5)[k % 2])
    drums(5, .6, clap=False, hats=1); tune(5, TUNE[4:], 0, .4); put(m, sub(38, 1.0), B(5), .5)
    # the driver, then he remembers
    for b in range(4):
        put(m, sub(26 if b % 2 == 0 else 27, .36, 4.0), B(6, b), 1.0); put(d, kick(), B(6, b), .9); put(m, stab((50, 53, 56), .30, 1500), B(6, b), .5)
    for b in range(4):
        put(d, kick(), B(7, b), .9); put(m, stab([x + b for x in (50, 57, 62)], .24, 1800 + 900 * b), B(7, b), .55 + .12 * b)
    for k in range(20):
        x = (k / 2 if k < 4 else 2 + (k - 4) / 8); put(d, snare(), B(7, x), .25 + .03 * k) if x < 3.8 else None
    put(m, la.riser(2.5 * BEAT + .6, 300, 6000, 3), B(7, 3.92) - 2.5 * BEAT - .6, 1.3)
    # the drop
    for i, bar in enumerate(range(8, 15)):
        c = (0, 0, 1, 3, 0, 1, 3)[i]; drums(bar, 1.0, brk=True, hats=4)
        bassline(bar, CH[c][0] - 12 if CH[c][0] > 36 else CH[c][0], ((0, .55), (.5, .2), (.75, .4), (1.5, .45), (2, .5), (2.75, .2), (3, .4), (3.5, .4)), 1.0, 4.2, (.5, 2.75))
        for b, L in ((0, .30), (.75, .14), (1.5, .14), (2, .26), (3, .2), (3.5, .12)):
            put(m, stab([CH[c][1][0] - 12] + list(CH[c][1]) + [CH[c][1][0] + 12], L, 5200), B(bar, b), .62 if b else .85)
        tune(bar, HOOK if i % 2 == 0 else TUNE2, 0, .50, oct_=True)
        if i in (0, 4):
            put(d, g.norm(hp(rng("cy", i).standard_normal(int(1.8 * SR)), 5000, 2) * np.exp(-ta(1.8) / .45)[:int(1.8 * SR)]), B(bar), .22)
    # half time: he doesn't hit back
    for bar, c in ((15, 1), (16, 2)):
        for b in range(4):
            put(d, kick(), B(bar, b), (.8, .45, .7, .45)[b])
        put(d, snare(), B(bar, 2), .5); put(m, sub(CH[c][0], 1.3), B(bar), .75); put(m, la.pad_chord(CH[c][1], 4 * BEAT, 1500, bar, att=.08, rel=.4), B(bar), 1.0)
        for x, n in ((0, 77), (1, 74), (2, 72), (3, 69)) if bar == 15 else ((0, 72), (1, 69), (2, 67), (3, 65)):
            put(m, lead(n, .3, True), B(bar, x), .42)
    # a heartbeat and a piano
    for bar in range(17, 22):
        for b in range(4):
            v = (.62, .40, .56, .40)[b]; put(d, lp(kick(), 900, 1), B(bar, b), v); put(d, lp(kick(), 500, 1), B(bar, b + .32), v * .45)
    for bar, (lo, ch) in zip(range(17, 22), ((38, (62, 65, 69)), (34, (58, 62, 65)), (41, (60, 65, 69)), (34, (62, 65, 70)), (36, (60, 64, 67)))):
        put(q, la.pad_chord([lo + 12] + list(ch), 4 * BEAT, 1100, bar, att=.25, rel=.6), B(bar), .85)
        fa.key(q, B(bar), lo + 12, .45, 1.6, 1.3); fa.key(q, B(bar, 2), ch[0], .35, 1.0, 1.0)
    for bar, x, n, v in ((17, 0, 69, .42), (17, 1, 72, .42), (17, 2, 74, .48), (17, 3, 72, .40), (18, 0, 74, .50), (18, 1, 77, .50), (18, 2, 74, .45), (18, 3, 72, .40), (19, 0, 72, .5), (19, 1, 69, .45), (19, 2, 72, .5), (19, 3, 77, .55), (20, 0, 81, .62), (20, 1, 79, .52), (20, 2, 77, .52), (20, 3, 74, .5), (21, 0, 79, .6), (21, 1, 76, .5), (21, 2, 72, .48), (21, 3, 67, .45)):
        fa.key(q, B(bar, x), n, v, 1.1, 1.9)
    # it winds up again
    for i, bar in enumerate((22, 23, 24)):
        lo, ch = CH[(0, 1, 3)[i]]; v = (.6, .8, 1.0)[i]
        for k in range(16):
            put(m, fa.spic((ch[0], ch[1], ch[2], ch[1])[k % 4] - 12, .55 + .13 * i + (.2 if k % 4 == 0 else 0), k), B(bar, k / 4), 2.6, (-.3, .3)[k % 2])
        for b in range(4):
            put(d, kick(), B(bar, b), .95 * (.75 + .1 * i)); put(m, sub(lo if lo < 38 else lo - 12, .34, 3.4), B(bar, b), .8 * v)
            if i:
                put(d, snare(), B(bar, b + .5), .22 * i)
            if i == 2:
                put(m, stab([ch[0] - 12] + list(ch), .34, 3600), B(bar, b), .9); put(d, snare(), B(bar, b), .55)
        put(m, la.pad_chord(ch, 4 * BEAT, 1800, bar, att=.1, rel=.3), B(bar), .6 * v)
    # waiting. then it goes by
    for b in range(4):
        put(d, la.tick(b), B(25, b), 1.6); put(d, la.tick(b + 9), B(25, b + .5), .8); put(d, lp(kick(), 700, 1), B(25, b), .62); fa.key(q, B(25, b), (69, 72, 74, 77)[b], .45, .9, 1.5)
    put(q, la.pad_chord((50, 57, 60, 65), 4 * BEAT, 900, 25, att=.4, rel=.3), B(25), .7)
    for b in range(4):
        put(d, kick(), B(26, b), .85); put(m, sub((31, 31, 29, 29)[b] + 0, .34, 2.6), B(26, b), .75)
    put(m, stab((58, 62, 65, 70), .5, 3000), B(26), .6); put(q, la.pad_chord((53, 60, 65, 69), 2.2 * BEAT, 2000, 26, att=.05, rel=.5), B(26, 2), 1.2); fa.key(q, B(26, 2), 77, .6, 1.2, 1.8); fa.key(q, B(26, 3), 81, .6, 1.0, 1.8)
    # home: the shop tune in F, with the piano
    for i, bar in enumerate((27, 28, 29)):
        lo, ch = ((34, (62, 65, 70)), (36, (60, 64, 67)), (29, (60, 65, 69)))[i]; full = min(1, .55 + .25 * i)
        for b in range(4):
            if bar == 29 and b == 3:
                break
            put(d, kick(), B(bar, b), .85 * full + .1); put(d, snare(), B(bar, b), .55 * full) if b % 2 else None
            for h in range(2):
                put(d, la.hat(h + b), B(bar, b + h / 2), .5 * full, .3)
            put(m, stab(ch, .10, 2400), B(bar, b + .5), .34 * full)
        bassline(bar, lo, ((0, .7), (1.5, .4), (2, .6)), .8); put(q, la.pad_chord([lo + 12] + list(ch), (4 if i < 2 else 3) * BEAT, 1700, bar, att=.1, rel=.5), B(bar), .8)
        for x, n in (((0, 77), (.5, 81), (.75, 77), (1.5, 74), (2, 74), (2.5, 77), (3, 81), (3.5, 82)), ((0, 84), (.5, 82), (.75, 79), (1.5, 82), (2, 79), (2.5, 76), (3, 72), (3.5, 76)), ((0, 77), (.5, 81), (.75, 84), (1.5, 81), (2, 79), (2.5, 77)))[i]:
            fa.key(q, B(bar, x), n - 0, .55, .7, 1.5); put(m, lead(n, .16, True), B(bar, x), .30 * full, -.2)
    put(m, stab((53, 60, 65, 69, 77), .5, 3000), B(29, 3), .55); put(d, kick(), B(29, 3), .95); put(m, sub(29, .5), B(29, 3), .8); fa.key(q, B(29, 3), 89, .6, .8, 1.6)
    # everything leans back on each beat, so the beat always shows
    t = np.arange(N + PAD) / SR; ph = (t % BEAT) / BEAT; quiet = (t >= B(17)) & (t < B(22)) | (t >= B(25)) & (t < B(26)); depth = np.where(quiet, .30, .55); duck = 1 - depth * np.exp(-ph * BEAT / .085)
    hall = g.room_ir("lift_hall"); room = g.room_ir("lift_room")
    wet = lambda x, ir, k: x + k * np.stack([g.signal.fftconvolve(x[:, c], ir[:, c] if ir.ndim == 2 else ir)[:len(x)] for c in (0, 1)], -1)
    return d + wet(m * duck[:, None], room, .10) + wet(q * (1 - .5 * (1 - duck))[:, None], hall, .22)


def sounds():
    s = bus(); at = lambda k, b=0.0: SH[k]["start"] / 24 + b * BEAT
    P = lambda x, k, b=0.0, v=1.0, pan=0.0: put(s, x, at(k, b), v, pan)
    P(motor(1.0, 50, 90), "stroll", 0, .5); P(horn(.42, (233, 277)), "stroll", 1.1, .9); P(crash(1), "bump", 0, 1.0); P(screech(.55, 1500, 900, 1), "bump", .75, .6, .3)
    P(la.pop(84), "name", 1, .7); P(la.blip(88), "name", 1.25, .5); P(la.blip(91), "name", 1.5, .5)
    P(crash(2), "car", 0, 1.0); P(screech(.45, 1600, 1000, 2), "car", .8, .5, .3); P(crash(3, 1.1), "bus", 0, 1.0); P(horn(.6), "bus", .05, .8); P(la.whizz(1, .42, 1300), "piano1", 0, .9); P(crash(4, .9), "piano1", 1, 1.0)
    for n in (33, 38, 40, 45, 51, 56, 61, 63, 70):
        put(s, g.piano_raw(n, 1.2, .8, 0), at("piano1", 1), .28)
    P(motor(.5, 130, 260, 4), "swoop", 0, 1.0); P(crash(5, 1.2), "swoop", 1, 1.1)
    P(la.sparkle(1, .7), "spawn", 0, 1.0); P(la.ding(1), "spawn", .75, .6); P(motor(.9, 90, 60, 5), "driver", 0, .5); P(la.door_slide(.3, 1), "driver", 1, .8)
    for b in (1, 2, 3):
        P(la.whoosh(.35, 400, 2600, b), "mem", b - .1, .9)
    P(motor(.5, 90, 170, 6), "jump", .1, .9); P(la.whoosh(.55, 500, 2800, 4, .4), "jump", .9, 1.3); P(crash(6), "jump", 3, .9)
    P(horn(.8), "ride_", 0, .7)
    for b in range(4):
        P(crash(7 + b, .85), "ride_", b, .9, (-.4, .4)[b % 2]); P(crash(20 + b, .8), "riot", b, .8, (.4, -.4)[b % 2])
    for b in (0, 2, 3):
        P(la.boom(b, 48, .5), "tank", b, 1.2); P(crash(14 + b, .8), "tank", b + .04, .7)
    P(motor(1.7, 40, 46, 7), "tank", 0, .6)
    for b in (0, 1, 2, 3):
        P(la.whoosh(.25, 700, 1800, b), "wake", b - .05, .8); P(la.boom(b + 9, 60, .15), "wake", b, .5)
        for k in range(3):
            P(la.whizz(k + 3 * b, .22, 900 + 200 * k), "dog", b + k * .12, .6, (-.4, 0, .4)[k])
    P(la.crowd(2.2, 3, 1.0), "riot", -.2, 1.2); P(motor(.84, 110, 180, 8), "chase", 0, .9); P(crash(31, .8), "chase", 1, .7); P(screech(.8, 1700, 800, 5), "edge", -.1, .9)
    r = rng("fall")
    for k in range(6):
        P(la.boom(k, 90, .08), "edge", .6 + .22 * k, .5, r.uniform(-.5, .5))
    P(la.whoosh(1.2, 200, 900, 8), "up", 1.6, .7); P(la.sparkle(4, .9), "screen", 0, .6); P(la.tick(2), "kid", 1.3, .8); P(la.tick(3), "kid", 2.4, .8)
    P(motor(1.7, 45, 95, 9), "truck", 0, .8); P(horn(1.0, (208, 247)), "truck", 1, .8); P(screech(.9, 1600, 900, 6), "truck", 1.7, .9, .3)
    for b in range(4):
        P(lp(la.boom(b, 80, .07), 500, 1), "race", b, .6); P(lp(la.boom(b, 80, .07), 500, 1), "race", b + .5, .5)
        if b < 3:
            P(crash(40 + b, .7), "late", b + .1, .7); P(la.sparkle(b + 6, .4), "late", b + .15, .7)
    P(clink(), "late", 3, 1.0); P(la.shaker(1), "wait", 1, 1.5)
    P(motor(1.3, 60, 100, 10), "pass_", 0, 1.1, -.2); P(horn(.7, (208, 247)), "pass_", .5, .8); P(la.whoosh(.9, 250, 2400, 9, .45), "pass_", .5, 2.0); P(screech(.4, 1200, 900, 7), "pass_", 1.9, .4, -.4)
    P(lp(la.boom(2, 90, .06), 700, 1), "down", 1, .8); P(motor(1.0, 80, 50, 11), "two_", .5, .45, -.4); P(la.ding(2), "two_", 3, .35); P(clink(), "end", 1, 1.6); P(clink(), "end", 3, 1.0, .3)
    return s


if __name__ == "__main__":
    a, b = score(), sounds(); I = lambda x: g.integrated(x[:N]); la_, lb = I(a), I(b)
    mix = a + b * 10 ** ((la_ - 6.5 - lb) / 20); mix = mix[:N]
    # the quiet middle must still be heard on a phone
    t = np.arange(N) / SR; lift = np.interp(t, [0, B(2, 3.9), B(3), B(5), B(5, 3.9), B(6), B(8), B(8, .05), B(14, 3.98), B(15), B(16, 3.9), B(17), B(21, 3.9), B(22), B(24), B(24, 3.95), B(25), B(25, 3.9), B(26), B(27), B(29)], [1.35, 1.35, 1.15, 1.2, 1.3, 1.0, 1.0, 1.25, 1.25, 1.15, 1.0, .50, .56, .85, 1.1, 1.1, .62, .62, 1.0, .85, 1.0]); mix *= lift[:, None]
    mix *= np.clip((DUR - t) / .10, 0, 1)[:, None]
    for _ in range(4):
        mix = g.limit(mix * 10 ** ((-14.0 - I(mix)) / 20), ceil_db=-3.6)
    g.write_wav24(sys.argv[1], mix)
    R_ = lambda i: 20 * np.log10(np.sqrt((mix[int(B(i) * SR):int(B(i + 1) * SR)] ** 2).mean()) + 1e-9)
    print(f"{I(mix):.1f} LUFS, peak {g.true_peak_db(mix):.1f} dBTP; bars", " ".join(f"{R_(i):.0f}" for i in range(30)))
