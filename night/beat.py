"""The track under the verse, made from nothing here: dark piano, drill drums, a bass that slides, then everything at once.
   python3 beat.py VOCAL_DIR OUT.wav [STEM_DIR]     150 BPM, D minor: Dm  Bb  Gm  A"""
import importlib.util, os, sys
import numpy as np, soundfile as sf
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
import script
from script import B, BEAT, BARS, PARTS, HITS, pat
def _l(n, p):
    s = importlib.util.spec_from_file_location(n, os.path.join(H, p)); m = importlib.util.module_from_spec(s); sys.modules[n] = m; s.loader.exec_module(m); return m
M = _l("music", "../extra/music.py"); P = _l("phonk", "../extra/phonk.py"); sys.path.insert(0, H)
from scipy.signal import fftconvolve
g, la, SR, put, ta, midi, smooth, lp, hp, bp, fade, rng, once = M.g, M.la, M.SR, M.put, M.ta, M.midi, M.smooth, M.lp, M.hp, M.bp, M.fade, M.rng, M.once
N = int(BARS * 4 * BEAT * SR); PAD = SR * 4; bus = lambda: np.zeros((N + PAD, 2))
RMS = lambda x: np.sqrt(np.mean(x ** 2) + 1e-12)


def piano(n, v=.8, L=1.6):
    """an upright in a cold room: struck, a little out of tune"""
    def f():
        t = ta(L); r = rng("pno", n); out = np.zeros((len(t), 2)); f0 = midi(n); br = .5 + .7 * v
        for s in range(3):
            d = 1 + r.uniform(-1, 1) * .0009; h = np.arange(1, int(min(18, 9000 / f0)) + 1)
            for k in h:
                fk = f0 * d * k * np.sqrt(1 + .00035 * k * k); a = np.exp(-(k - 1) / (3.2 * br)) * (abs(np.sin(np.pi * k * .123)) + .15); q = (1.25 if n < 60 else .8) / (1 + .28 * k); x = a * np.sin(2 * np.pi * fk * t + r.uniform(0, 6)) * (.7 * np.exp(-t / (q * .45)) + .3 * np.exp(-t / (q * 2)))
                out[:, 0] += x * (.5 + .18 * (s - 1)); out[:, 1] += x * (.5 - .18 * (s - 1))
        th = lp(r.standard_normal(len(t)), 900, 2) * np.exp(-t / .012); out += th[:, None] * .5
        return out * (smooth(0, .002, t) * (1 - smooth(L - .25, L, t)))[:, None] * .22
    return once(("pno", n, round(v, 2), L), f) * v


def verb(sec, dark, seed):
    t = ta(sec); r = rng("vb", seed); return np.stack([lp(hp(r.standard_normal(len(t)), 220, 1), dark, 1) * np.exp(-t / (sec / 5)) * smooth(0, .012, t) for _ in (0, 1)], 1) * .035


def wet(x, sec=2.0, dark=4200, seed=0):
    i = verb(sec, dark, seed); return np.stack([fftconvolve(x[:, c], i[:, c])[:len(x)] for c in (0, 1)], 1)


CH = [(38, (62, 65, 69)), (34, (62, 65, 70)), (31, (62, 67, 70)), (33, (61, 64, 69))]
# every place the ball touches the ring has a note; the tune climbs with the story
TUNE = {0: (74, 69, 77, 76), 1: (74, 70, 77, 74), 2: (74, 70, 79, 77), 3: (76, 73, 69, 73)}
TUNE6 = {0: (74, 81, 77, 76, 74, 69), 1: (74, 82, 77, 74, 77, 74), 2: (79, 82, 77, 79, 74, 70), 3: (76, 81, 79, 76, 73, 69)}
# bass: (beat, length, slide to)
LOW = [[(0, .7, None), (.75, .7, None), (1.5, 1.0, 12), (2.75, .7, None), (3.5, .5, 3)], [(0, .7, None), (.75, .7, None), (1.5, .9, None), (2.75, 1.2, -5)], [(0, 1.2, None), (1.5, .5, 12), (2, .6, None), (2.75, .7, None), (3.5, .5, 2)], [(0, .7, None), (.75, .6, None), (1.5, 1.1, 7), (2.75, .5, None), (3.25, .7, -12)]]


def snr():
    def f():
        t = ta(.42); r = rng("dsn"); x = bp(r.standard_normal(len(t)), 900, 9500, 2) * (np.exp(-t / .06) + .35 * np.exp(-t / .16)) * 1.5 + 1.1 * np.sin(2 * np.pi * (205 + 120 * np.exp(-t / .009)) * t) * np.exp(-t / .045); return fade(np.tanh(1.9 * x) * .62, 0, .06)
    return once("dsn", f)


def rim():
    def f(): t = ta(.10); return fade(np.tanh(2.5 * (np.sin(2 * np.pi * 820 * t) + .6 * np.sin(2 * np.pi * 1730 * t)) * np.exp(-t / .011)) * .4, 0, .02)
    return once("rim", f)


def score():
    """one bus for each thing the words on screen promise"""
    mel, drm, low, big, fx = bus(), bus(), bus(), bus(), bus()
    for bar in range(2, BARS):
        c = bar % 4; root, tri = CH[c]; o = bar >= 10; cut = bar == 13; end = bar >= 14
        ht = [h - bar * 4 for h in HITS if bar * 4 <= h < bar * 4 + 4]
        T = TUNE6[c] if len(ht) > 4 else TUNE[c]
        for k, h in enumerate(ht):
            n = T[k % len(T)]; put(mel, piano(n, .95), B(bar, h), 1.0); put(mel, piano(n + 12, .55), B(bar, h), .5)
        if not cut:
            for n in (root + 12, root + 24): put(mel, piano(n, .8, 2.4), B(bar), .8)
            for h in ((.5, 1.5, 2.5, 3.5) if bar < 6 else (.5, 2.5)): put(mel, piano(tri[int(h) % 3], .42), B(bar, h), .6, 0)
    # drums
    for bar in range(4, BARS):
        d6 = bar >= 6; cut = bar == 13
        if cut:  # he says it into silence
            put(drm, rim(), B(bar, 0), .5); continue
        for h in ((0, 2.75) if not d6 else [x[0] for x in LOW[bar % 4]]): put(drm, P.hard(), B(bar, h), 1.0 if d6 else .85)
        put(drm, snr(), B(bar, 2), 1.0); put(drm, P.clap(), B(bar, 2), .55)
        if bar % 2: put(drm, snr(), B(bar, 3.5), .5)
        for h in (.75, 1.25, 3.25): put(drm, rim(), B(bar, h), .35, .3)
        for k in range(8):
            if k == 5 and bar % 2 == 0:
                for j in range(3): put(drm, P.hat(False, j), B(bar, 2.5 + j / 6), .75 + .1 * j, .2)
            elif k == 7 and bar % 2:
                for j in range(6): put(drm, P.hat(False, j), B(bar, 3.5 + j / 12), .45 + .09 * j, .2 - .08 * j)
            else: put(drm, P.hat(False, k), B(bar, k * .5), .95 if k % 2 == 0 else .6, .18)
        if d6: put(drm, P.hat(True), B(bar, 3), .6, -.2)
        if bar in (5,):
            for j in range(8): put(drm, snr(), B(bar, 3 + j / 8), .15 + .08 * j)
    # bass
    for bar in range(6, BARS):
        if bar == 13: continue
        root = CH[bar % 4][0]; root = root if root >= 33 else root + 12 if root < 31 else root
        for h, L, sl in LOW[bar % 4]:
            x = P.b808(root, L * BEAT, None if sl is None else root + sl, 4.2); put(low, x, B(bar, h), 1.0)
    # the full song: strings, a choir, a bell on top
    for bar in range(10, BARS):
        root, tri = CH[bar % 4]; v = .55 if bar < 12 else .35 if bar == 12 else 0 if bar == 13 else 1.0
        if v:
            put(big, P.choir(tuple(n for n in (root + 24, *tri)), 4 * BEAT, "o", .05, bar), B(bar), .9 * v)
            for h in (0, 1.5, 2.75): put(big, M.stab([n for n in tri] + [root + 24], .22, 2600), B(bar, h), .55 * v)
            for k in range(16): n = (*tri, tri[0] + 12)[(k * 3) % 4] + 12; put(big, M.lead(n, .12, True), B(bar, k / 4), .16 * v, .5 * (-1) ** k)
    # noises of the street and of the story
    r = rng("fx"); t = ta(BARS * 4 * BEAT); rain = bp(r.standard_normal(len(t)), 900, 7000, 1); rain = np.stack([rain, np.roll(rain, 4000)], 1) * .012; put(fx, rain * (1 - .5 * smooth(B(6), B(6, 1), t))[:, None], 0)
    for k in range(4):  # shoes on a wet pavement
        for b_ in (0, 2): put(fx, step(k * 2 + b_), B(k, b_ + 0.0), .5, -.1 + .2 * (b_ > 0))
    put(fx, M.motor(6.4, 38, 52, 3) * smooth(0, 3, ta(6.4)), B(0), .55); put(fx, slam(), B(5, 1), 1.0)
    for k in range(8): put(fx, step(40 + k), B(4, k * .5), .35)
    u = ta(4 * BEAT); up = bp(rng("rise").standard_normal(len(u)), 500, 6000, 1) * (u / u[-1]) ** 2.2 * .5 * (1 - smooth(u[-1] - .05, u[-1], u)); put(fx, up, B(5), .8)
    b = la.boom(3, 40, .55); put(fx, b, B(6), 1.1); put(fx, la.boom(5, 42, .5), B(10), .7); put(fx, la.boom(7, 42, .5), B(14), .9); put(fx, M.crash(2, .8), B(7, 1), .6); put(fx, glass(), B(7, 2.9), .7); put(fx, gate(), B(8, 3), 1.0); put(fx, gate(2), B(9, 0), .4)
    put(fx, ding(), B(13, 3.5), .8); put(fx, whoosh(), B(15, 2) - .1, .9); return dict(melody=mel, drums=drm, bass=low, full=big, fx=fx)


def step(k): t = ta(.12); r = rng("st", k); return fade(bp(r.standard_normal(len(t)), 300 + 60 * (k % 3), 3800, 2) * (np.exp(-t / .012) + .35 * np.exp(-np.maximum(0, t - .045) / .012) * (t > .045)) * .5, 0, .02)
def slam(): t = ta(.5); r = rng("slam"); return fade(np.tanh(2 * (np.sin(2 * np.pi * np.cumsum(70 + 90 * np.exp(-t / .02)) / SR) * np.exp(-t / .07) + .5 * bp(r.standard_normal(len(t)), 200, 2600, 2) * np.exp(-t / .03))) * .8, 0, .1)
def glass(): t = ta(.9); r = rng("gl"); return fade(sum(np.sin(2 * np.pi * r.uniform(2400, 8800) * t) * np.exp(-np.maximum(0, t - q) / r.uniform(.02, .09)) * (t > q) * r.uniform(.2, 1) for q in r.uniform(0, .25, 26)) * .10, 0, .1)
def gate(k=1): t = ta(1.1); r = rng("gate", k); return fade((sum(np.sin(2 * np.pi * f * t + r.uniform(0, 6)) * np.exp(-t / d) * a for f, d, a in ((212, .30, 1), (388, .34, .8), (611, .22, .7), (1034, .2, .5), (1710, .12, .45), (2630, .08, .3))) * .35 + slam_(t)) * (1 + .6 * np.sin(2 * np.pi * 23 * t) * np.exp(-t / .2)) * .6, 0, .2)
def slam_(t): return np.sin(2 * np.pi * 75 * t) * np.exp(-t / .05)
def ding(): t = ta(1.4); return fade(sum(a * np.sin(2 * np.pi * f * t) * np.exp(-t / d) for f, a, d in ((1174.7, 1, .5), (1760, .6, .4), (2349.3, .3, .25))) * smooth(0, .003, t) * .22, 0, .2)
def whoosh(): t = ta(.9); r = rng("wh"); e = np.sin(np.pi * t / .9) ** 2; return fade(bp(r.standard_normal(len(t)), 700, 5000, 1) * e * .4, .02, .1)


def duck(x, key, amt, rel=.12):
    e = np.abs(key).max(1) if key.ndim > 1 else np.abs(key); e = lp(np.maximum(e, 0), 12, 1); e = np.clip(e / (np.percentile(e, 99) + 1e-9), 0, 1); return x * (1 - amt * e)[:len(x), None]


def main(vd, out, stems=None):
    S = score(); v, r = sf.read(os.path.join(vd, "me.wav")); c, _ = sf.read(os.path.join(vd, "cab.wav")); z = np.zeros(N + PAD)
    def vox(x, body=1.0):
        q = z.copy(); q[:min(len(x), len(q))] = x[:len(q)]; q = hp(q, 95, 2); q = q / (np.sqrt(np.mean(q[np.abs(q) > .05 * np.abs(q).max()] ** 2)) + 1e-9) * .16
        e = np.sqrt(lp(q * q, 18, 1).clip(0) + 1e-9); q = q * np.minimum(1, (e / .11) ** -.55); q = np.tanh(2.2 * q) / 1.9; return q + .28 * hp(q, 3200, 1) + .10 * np.tanh(6 * bp(q, 300, 2500, 1)) * body
    m, k = vox(v), vox(c, .3); md = np.stack([np.r_[np.zeros(620), m[:-620]], np.r_[np.zeros(1010), m[:-1010]]], 1)
    drop = np.zeros(N + PAD); drop[int(B(6) * SR):int(B(10) * SR)] = 1; drop[int(B(14) * SR):] = 1; drop = lp(drop, 20, 1)
    V = np.stack([m, m], 1) * 1.0 + md * (.07 + .17 * drop)[:, None] + wet(np.stack([m, m], 1), 1.1, 5200, 4) * .9; d8 = int(.75 * BEAT * SR); ec = np.zeros_like(V)
    for i, a in ((1, .16), (2, .08)): ec[d8 * i:] += np.stack([bp(m, 500, 3200, 1)] * 2, 1)[:-d8 * i] * a * np.array([1, .5] if i % 2 else [.5, 1])
    V += ec; K = np.stack([k, k], 1) + wet(np.stack([k, k], 1), 1.4, 3600, 6) * 1.1; VO = V + K
    mel = S["melody"]; mel = mel + wet(mel, 2.6, 3600, 1) * 1.5; big = S["full"] + wet(S["full"], 2.8, 4200, 2) * 1.0; drm = S["drums"] + wet(hp(S["drums"][:, 0], 400)[:, None] * np.ones((1, 2)), .8, 6000, 3) * .25; fx = S["fx"] + wet(S["fx"], 2.0, 4200, 5) * .8
    kk = bus()
    lvl = dict(mel=.30, drm=.62, low=.60, big=.34, fx=.42)
    kick = np.zeros(N + PAD); [kick.__setitem__(slice(int(B(0, h) * SR), int((B(0, h) + .07) * SR)), 1.0) for b in range(6, BARS) if b != 13 for h in [b * 4 + x[0] for x in LOW[b % 4]]]
    bed = duck(duck(mel * lvl["mel"] + big * lvl["big"], VO, .42), lp(kick, 20, 1), .30); lowb = S["bass"] * lvl["low"]; dr = duck(drm * lvl["drm"], VO, .12); f = duck(fx * lvl["fx"], VO, .25)
    mix = bed + lowb + dr + f + VO * .92; mix = hp(mix, 28, 2) if mix.ndim == 1 else np.stack([hp(mix[:, i], 28, 2) for i in (0, 1)], 1)
    mix = mix[:N]; T = np.arange(N) / SR; mix *= (1 - smooth(N / SR - .22, N / SR - .01, T))[:, None]; ref = np.percentile(np.abs(mix), 99.9); y = mix / ref * 1.05
    for _ in range(6):
        L = g.integrated(np.tanh(y) * .86 if False else soft(y)); y *= 10 ** ((-11.5 - L) / 20 * .8)
    y = soft(y); sf.write(out, y.astype(np.float32), SR, subtype="PCM_24"); print("LUFS %.1f peak %.2f" % (g.integrated(y), 20 * np.log10(np.abs(y).max())))
    if stems:
        os.makedirs(stems, exist_ok=True)
        for n, x in dict(vocals=VO * .92, melody=bed, drums=dr, bass=lowb, fx=f).items(): sf.write(f"{stems}/{n}.wav", x[:N].astype(np.float32), SR)


def soft(y):
    """a ceiling that bends before it breaks"""
    a = np.abs(y); k = .62; c = .87; return np.sign(y) * np.where(a < k, a, k + (c - k) * np.tanh((a - k) / (c - k)))


if __name__ == "__main__": main(*sys.argv[1:])
