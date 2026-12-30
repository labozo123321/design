"""Background Guy, the phonk mix: an original track on the same grid as the picture (144 BPM, 30 bars, D minor).
   python3 phonk.py OUT.wav [STEM_DIR]

0-4 cowbells and the kick, straight in . 5 pulled under water as he wakes . 6 the driver, bass slides . 7 the climb . 8-14 the drop
15-16 half speed . 17-21 slowed: a far-off cowbell, a choir, a heartbeat . 22-24 it winds up . 25 one bell . 26 the truck . 27-29 the riff again, in the light"""
import sys
import numpy as np
import music as M
from music import B, BEAT, N, PAD, SR, DUR, bus, put, once, ta, midi, smooth, lp, hp, bp, fade, rng, la, fa, g, kick, snare
I = lambda x: g.integrated(x[:N])


# ---------------------------------------------------------------------------------------------- the kit
def bell(n, sec=.20, dirt=1.0):
    """an 808 cowbell played as a melody: two hollow squares a rough fifth apart, clipped"""
    def f():
        t = ta(sec + .22); fr = midi(n); x = np.zeros(len(t))
        for r, a in ((1.0, 1.0), (1.481, .62)):
            for h in range(1, int(min(27, 15000 / (fr * r))) + 1, 2):
                x += a * np.sin(2 * np.pi * fr * r * h * t) / h ** .9
        e = .55 * np.exp(-t / .020) + .45 * np.exp(-t / sec); x = np.tanh(x * e * (1.5 + 1.6 * dirt)) * smooth(0, .0015, t)
        return fade((bp(x, max(220, fr * .8), 9000, 1) + .5 * bp(x, 1800, 6500, 2)) * .52, 0, .06)
    return once(("bell", n, round(sec, 3), dirt), f)


def b808(n, sec, to=None, drive=5.0):
    """the bass: a sine pushed until it growls. `to` slides it to another note"""
    def f():
        t = ta(sec + .04); k = midi(n) * (1 + 1.6 * np.exp(-t / .014))
        if to is not None:
            k = k * (midi(to) / midi(n)) ** smooth(sec * .35, sec * .80, t)
        x = np.sin(2 * np.pi * np.cumsum(k) / SR) * (.75 + .25 * np.exp(-t / .12)) * np.exp(-t / (sec * 2.6)); y = np.tanh(drive * x + .35)
        y = y - y.mean(); return fade(.46 * lp(y, 260, 2) + .78 * bp(y, 260, 3200, 2), .002, .035) * .72
    return once(("b808", n, round(sec, 3), to, drive), f)


def hard():
    def f():
        t = ta(.30); x = np.sin(2 * np.pi * np.cumsum(50 + 260 * np.exp(-t / .011) + 70 * np.exp(-t / .045)) / SR) * np.exp(-t / .11)
        return fade(np.tanh(5 * x) * .85 + .5 * bp(rng("hk").standard_normal(len(t)), 2200, 8000, 2) * np.exp(-t / .0025), 0, .05)
    return once("hard", f)


def clap():
    def f():
        t = ta(.34); r = rng("cl"); w = r.standard_normal(len(t)); e = sum(np.exp(-np.maximum(0, t - d) / .007) * (t >= d) for d in (0, .010, .021)) + 1.1 * np.exp(-np.maximum(0, t - .030) / .075) * (t >= .030)
        return fade(np.tanh(2.2 * bp(w, 850, 7500, 2) * e) * .55 + .35 * snare(), 0, .05) if len(snare()) == len(t) else fade(np.tanh(2.2 * bp(w, 850, 7500, 2) * e) * .6, 0, .05)
    return once("clap", f)


def hat(o=False, k=0):
    def f():
        t = ta(.22 if o else .05); return fade(hp(rng("ht", k, o).standard_normal(len(t)), 7500, 2) * np.exp(-t / (.075 if o else .014)) * .30, 0, .01)
    return once(("hat", o, k % 5), f)


VOW = {"a": ((720, 1.0), (1150, .7), (2500, .3)), "o": ((430, 1.0), (820, .6), (2400, .15)), "e": ((480, 1.0), (1750, .5), (2450, .3))}
def choir(notes, sec, v="o", att=.02, seed=0):
    """voices nobody sang: saws through a throat, low and close"""
    def f():
        t = ta(sec + .3); r = rng("ch", seed, *notes); out = np.zeros((len(t), 2))
        for n in notes:
            for k in range(4):
                fr = midi(n + r.uniform(-.14, .14)) * (1 + .004 * np.sin(2 * np.pi * r.uniform(4.6, 5.8) * t + r.uniform(0, 6)))
                out[:, k % 2] += g.polyblep_saw(fr, r)
        for c in (0, 1):
            out[:, c] = sum(a * bp(out[:, c], F * .82, F * 1.2, 2) for F, a in VOW[v])
        return out * (smooth(0, att, t) * (1 - smooth(sec, sec + .28, t)))[:, None] / (len(notes) * 1.1)
    return once(("choir", tuple(notes), round(sec, 3), v, att), f)


def hey(n=50, v="a"):
    def f():
        x = choir((n, n + 12), .11, v, .006, 7).mean(1); return np.tanh(x * 4) * np.exp(-ta(1)[:len(x)] / .10) * .6
    return once(("hey", n, v), f)


# ---------------------------------------------------------------------------------------------- the riff
R1 = [(0, 74), (.5, 74), (.75, 77), (1, 74), (1.5, 81), (1.75, 79), (2, 77), (2.5, 74), (2.75, 72), (3, 74), (3.5, 69), (3.75, 72)]
R2 = [(0, 74), (.5, 74), (.75, 77), (1, 74), (1.5, 82), (1.75, 81), (2, 77), (2.5, 79), (2.75, 77), (3, 76), (3.5, 73), (3.75, 76)]
R3 = [(0, 86), (.25, 81), (.5, 77), (.75, 81), (1, 86), (1.5, 84), (1.75, 82), (2, 81), (2.25, 77), (2.5, 74), (3, 82), (3.25, 81), (3.5, 79), (3.75, 76)]
SLOW = {17: ((0, 74), (1, 77), (2, 81), (3, 79)), 18: ((0, 77), (1, 74), (2, 82), (3, 81)), 19: ((0, 77), (1, 72), (2, 77), (3, 81)), 20: ((0, 86), (1, 84), (2, 82), (3, 81)), 21: ((0, 79), (1, 76), (2, 72), (3, 73))}
HOME = {27: ((0, 77), (.5, 77), (.75, 81), (1, 77), (1.5, 86), (1.75, 84), (2, 82), (2.5, 81), (3, 77), (3.5, 79)), 28: ((0, 79), (.5, 79), (.75, 84), (1, 79), (1.5, 88), (1.75, 86), (2, 84), (2.5, 82), (3, 79), (3.5, 76)), 29: ((0, 77), (.5, 77), (.75, 81), (1, 84), (1.5, 86), (1.75, 84), (2, 81), (2.5, 79))}


def score():
    d, b, m, q = bus(), bus(), bus(), bus()  # drums, bass, bells, far away
    def beat(bar, v=1.0, claps=True, hats=True, roll=False, extra=True):
        for x in range(4):
            put(d, hard(), B(bar, x), 1.0 * v)
            if claps and x % 2:
                put(d, clap(), B(bar, x), .95 * v)
            if hats:
                put(d, hat(True, x), B(bar, x + .5), .9 * v, .15)
                for h in (0, .25, .75):
                    put(d, hat(False, x), B(bar, x + h), .7 * v, -.2)
        if extra:
            put(d, hard(), B(bar, 2.75), .6 * v)
        if roll:
            for k in range(6):
                put(d, hat(False, k), B(bar, 3 + k / 6), (.5 + .1 * k) * v, -.4 + .16 * k)
            put(d, clap(), B(bar, 3.75), .6 * v)
    def riff(bar, T_, v=.8, dirt=1.0, low=False, to=None):
        for x, n in T_:
            put(m if to is None else to, bell(n, .16, dirt), B(bar, x), v * (1.0 if x % 1 == 0 else .80), .10 if n % 2 else -.10)
            if low:
                put(m, bell(n - 12, .16, dirt), B(bar, x), v * .55)
    def low(bar, r, v=1.0, slide=None, drive=5.0):
        for x, L, o in ((0, .70, 0), (.75, .24, 0), (1, .48, 0), (1.5, .48, 12), (2, .70, 0), (2.75, .24, 3), (3, .48, 0)):
            put(b, b808(r + o, L * BEAT, None, drive), B(bar, x), v)
        put(b, b808(r, .5 * BEAT, r + 12 if slide is None else slide, drive), B(bar, 3.5), v)
    # straight in
    for bar, (T_, r) in enumerate(((R1, 26), (R2, 26), (R1, 29), (R2, 31), (R1, 33))):
        beat(bar, .92, roll=bar in (2, 4)); low(bar, r, .80 + .04 * (bar > 2), drive=4.2); riff(bar, T_, .72, .8, low=bar > 2)
        if bar > 2:
            for x in (0, 2):
                put(m, hey(50), B(bar, x), .8)
        put(q, choir((50, 57, 62), 3.6 * BEAT, "o", .05, bar), B(bar), .7)
    # under water
    w = bus()
    for x, n in R1:
        put(w, bell(n, .3, .4), B(5, x), .8)
    for x in range(4):
        put(w, hard(), B(5, x), .8)
    put(w, b808(26, 3.6 * BEAT, 38, 3.0), B(5), .8); i0, i1 = int(B(5) * SR), int(B(6) * SR); f1, f2 = lp(w, 420, 2), lp(w, 2600, 2)
    k = np.clip((np.arange(len(w)) - i0) / (i1 - i0), 0, 1)[:, None] ** 2; w = f1 * (1 - k) * 1.5 + f2 * k; b += w
    # the driver
    for x in range(4):
        put(d, hard(), B(6, x), 1.0); put(b, b808((26, 27, 26, 25)[x], .86 * BEAT, (27, 26, 25, 38)[x], 6.5), B(6, x), .95); put(m, bell((74, 75, 74, 73)[x], .35, 1.2), B(6, x), .75); put(m, hey(38, "o"), B(6, x), 1.0)
    put(d, clap(), B(6, 1), .8); put(d, clap(), B(6, 3), .8); put(q, choir((38, 45, 50, 51), 3.7 * BEAT, "o", .1, 60), B(6), 1.2)
    # the climb
    for x in range(4):
        put(d, hard(), B(7, x), .95); put(b, b808(26 + x, .8 * BEAT, None, 5), B(7, x), .75)
    for k_ in range(28):
        x = k_ / 4 if k_ < 8 else 2 + (k_ - 8) / 12
        if x < 3.55:
            put(d, clap(), B(7, x), .22 + .026 * k_); put(m, bell(74 + (k_ % 2) * 3 + int(x) * 2, .08, 1.0), B(7, x), .35 + .012 * k_)
    put(d, la.riser(3 * BEAT, 300, 7000, 3), B(7, 3.6) - 3 * BEAT, 1.5); put(m, hey(50), B(7, 3.62), 1.5)
    # the drop
    for i, (bar, r, T_) in enumerate(((8, 26, R1), (9, 26, R2), (10, 29, R3), (11, 31, R2), (12, 26, R3), (13, 22, R1), (14, 33, R3))):
        beat(bar, 1.0, roll=i % 2 == 1); low(bar, r if r > 24 else r + 12, 1.0, drive=8.0); riff(bar, T_, .98, 1.5, low=True)
        put(q, choir((50, 57, 62, 65), .8 * BEAT, "a", .01, i), B(bar), 1.6)
        for x in (0, 1.5, 3):
            put(m, hey(50 if x < 3 else 53), B(bar, x), 1.05, (-.3, .3)[i % 2] if x else 0)
        if i in (0, 2, 4):
            t = ta(1.9); put(d, hp(rng("cr", i).standard_normal(len(t)), 4200, 2) * np.exp(-t / .5) * .30, B(bar))
    # half speed
    for bar, r, T_ in ((15, 26, ((0, 74), (1, 77), (2, 81), (3, 79))), (16, 22, ((0, 77), (1, 74), (2, 72), (3, 69)))):
        for x in range(4):
            put(d, hard(), B(bar, x), (.95, .5, .75, .5)[x])
        put(d, clap(), B(bar, 2), .8); put(b, b808(r + 12 * (r < 24), 1.9 * BEAT, None, 4), B(bar), .85); put(b, b808(r + 12 * (r < 24), 1.8 * BEAT, 33, 4), B(bar, 2), .75)
        for x, n in T_:
            put(q, bell(n, .55, .5), B(bar, x), .95)
        put(q, choir((50, 57, 62, 65), 3.8 * BEAT, "o", .12, bar), B(bar), 1.5)
    # slowed: the bell is the only one talking
    for bar, ch in ((17, (50, 57, 62, 65)), (18, (46, 53, 62, 65)), (19, (53, 57, 60, 65)), (20, (46, 58, 62, 65)), (21, (45, 57, 61, 64))):
        for x in range(4):
            v = (.62, .42, .56, .42)[x]; put(d, lp(hard(), 700, 1), B(bar, x), v); put(d, lp(hard(), 420, 1), B(bar, x + .32), v * .42)
        put(q, choir(ch, 3.8 * BEAT, "o", .25, bar), B(bar), 1.7); put(b, b808(ch[0] - 12, 3.4 * BEAT, None, 1.6), B(bar), .34)
        for x, n in SLOW[bar]:
            put(q, lp(bell(n, .60, .25), 3800, 1), B(bar, x), 1.05); put(q, lp(bell(n, .60, .25), 2000, 1), B(bar, x + .75), .30, .5); fa.key(q, B(bar, x), n - 12, .40, 1.2, 1.3)
    # it winds up
    for i, (bar, r) in enumerate(((22, 26), (23, 29), (24, 33))):
        beat(bar, .75 + .11 * i, claps=i > 0, hats=i > 0, roll=i == 2, extra=i > 0); low(bar, r, .62 + .14 * i, drive=4 + 1.5 * i); riff(bar, (R1, R2, R3)[i], .55 + .14 * i, .6 + .4 * i, low=i == 2)
        put(q, choir((50, 57, 62, 65) if i < 2 else (49, 57, 61, 64), 3.7 * BEAT, "oaa"[i], .1, bar), B(bar), 1.1)
    # one bell. then the truck
    for x in range(4):
        put(q, bell((74, 77, 81, 77)[x], .5, .3), B(25, x), .95); put(d, lp(hard(), 600, 1), B(25, x), .62); put(d, hat(False, x), B(25, x + .5), 1.0)
    put(q, choir((50, 57, 60, 65), 3.6 * BEAT, "o", .3, 25), B(25), 1.1)
    for x in range(4):
        put(d, hard(), B(26, x), .95); put(b, b808((31, 31, 29, 29)[x], .8 * BEAT, 24 if x == 1 else None, 6 if x < 2 else 3), B(26, x), .9); put(q, bell((82, 81, 77, 81)[x], .5, .5), B(26, x), .9)
    put(q, choir((53, 60, 65, 69), 1.9 * BEAT, "a", .05, 26), B(26, 2), 1.6)
    # the riff again, in the light
    for i, (bar, r, ch) in enumerate(((27, 34, (58, 62, 65)), (28, 36, (60, 64, 67)), (29, 29, (57, 60, 65)))):
        T_ = HOME[bar]; n_ = 4 if bar < 29 else 3
        for x in range(n_):
            put(d, hard(), B(bar, x), .82 + .08 * i); put(d, hat(True, x), B(bar, x + .5), .8, .15); put(d, hat(False, x), B(bar, x + .75), .6, -.2)
            if x % 2:
                put(d, clap(), B(bar, x), .78)
        for x, L in ((0, .7), (.75, .24), (1.5, .48), (2, .7)):
            put(b, b808(r, L * BEAT, None, 3.8), B(bar, x), .75)
        riff(bar, T_, .70, .7); put(q, choir(ch, (n_ - .3) * BEAT, "a", .08, bar), B(bar), 1.3)
        for x, n in T_[::2]:
            fa.key(q, B(bar, x), n - 12, .5, .7, 1.3)
    put(d, hard(), B(29, 3), 1.0); put(d, clap(), B(29, 3), .7); put(b, b808(29, .55, None, 4), B(29, 3), .85); put(m, bell(77, .45, .6), B(29, 3), .8); put(m, bell(89, .45, .4), B(29, 3), .4)
    # tape: everything ducks under the kick, then gets squashed together
    t = np.arange(N + PAD) / SR; ph = (t % BEAT); quiet = (t >= B(17)) & (t < B(22)) | (t >= B(25)) & (t < B(26)); D = np.where(quiet, .28, .72)
    pump = 1 - D * np.exp(-ph / .075) * (1 - .0 * ph)
    room, hall = g.room_ir("lift_room"), g.room_ir("lift_hall")
    wet = lambda x, ir, k: x + k * np.stack([g.signal.fftconvolve(x[:, c], ir[:, c] if ir.ndim == 2 else ir)[:len(x)] for c in (0, 1)], -1)
    b = b * (1 - .85 * np.exp(-ph / .050))[:, None]; m = wet(m, room, .14) * (1 - .45 * np.exp(-ph / .05))[:, None]; q = wet(q, hall, .34) * pump[:, None]
    x = hp(d, 38, 1) * .74 + b * .90 + m * 1.12 + q * .66; x = np.tanh(x * 1.25) / 1.25
    hiss = bp(rng("tape").standard_normal((N + PAD)), 1200, 9000, 1) * .0022; return x + hiss[:, None], dict(drums=d, bass=b, bells=m, far=q)


if __name__ == "__main__":
    a, st = score(); s = M.sounds(); t = np.arange(N) / SR
    if len(sys.argv) > 2:
        for k, v in st.items():
            print(k, " ".join(f"{20 * np.log10(np.sqrt((v[int(B(i) * SR):int(B(i + 1) * SR)] ** 2).mean()) + 1e-6):.0f}" for i in range(30)))
    a = a[:N] * np.interp(t, [0, B(5), B(5, 3.9), B(8), B(8, .03), B(14, 3.98), B(15), B(16, 3.9), B(17), B(21, 3.9), B(22), B(24, 3.95), B(25), B(25, 3.9), B(26), B(29)], [1.12, 1.12, 1.0, 1.0, 1.14, 1.14, .95, .85, .72, .76, .90, 1.05, .72, .72, .95, .95])[:, None]
    mix = a + s[:N] * 10 ** ((I(a) - 9.0 - I(s)) / 20); mix *= np.clip((DUR - t) / .10, 0, 1)[:, None]
    for _ in range(4):
        mix = g.limit(mix * 10 ** ((-12.5 - I(mix)) / 20), ceil_db=-2.6)
    g.write_wav24(sys.argv[1], mix)
    print(f"{I(mix):.1f} LUFS, peak {g.true_peak_db(mix):.1f} dBTP; bars", " ".join(f"{20 * np.log10(np.sqrt((mix[int(B(i) * SR):int(B(i + 1) * SR)] ** 2).mean()) + 1e-9):.0f}" for i in range(30)))
    F = np.abs(np.fft.rfft(mix[int(B(8) * SR):int(B(15) * SR)].mean(1))) ** 2; f = np.fft.rfftfreq(int(B(15) * SR) - int(B(8) * SR), 1 / SR)
    print("drop energy %:", {k: float(round(100 * F[(f >= lo) & (f < hi)].sum() / F.sum(), 1)) for k, lo, hi in (("sub", 20, 70), ("bass", 70, 200), ("lowmid", 200, 600), ("mid", 600, 2000), ("high", 2000, 6000), ("air", 6000, 16000))})
