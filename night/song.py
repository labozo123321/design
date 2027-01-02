"""python song.py STEMS_DIR FULL.wav OUT.wav : the hook, rebuilt from its own layers, and what every picture needs to know about the sound (sound.json).
The recording itself stays out of the repository."""
import json, sys
import numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt, sosfiltfilt, resample_poly, fftconvolve
from script import *
SR = 44100
T0 = 17.5 * 1.5 + .040      # beat 0 in the recording
N = int(TOTAL / FPS * SR)
bt = np.arange(N) / SR / BEAT


def cut(x, t0, n): i = int(round(t0 * SR)); return x[i:i + n].copy()


def env(*k): return np.interp(bt, *zip(*k))[:, None].astype(np.float32)


db = lambda v: 10 ** (v / 20)


def main(stems, full, out):
    X = {k: sf.read(f"{stems}/{k}.wav", dtype="float32")[0] for k in ("vocals", "other", "drums", "bass")}; Y = {k: cut(v, T0, N) for k, v in X.items()}
    e = .03
    v = Y["vocals"] * env((0, 0), (.06, 1), (LAST + .55, 1), (LAST + .95, 0), (BEATS, 0))
    m = Y["other"] * env((0, 0), (MEL - e, 0), (MEL, db(13)), (DRU, db(11)), (BAS, db(8)), (HUSH, db(8)), (HUSH + .1, 0), (DROP - e, 0), (DROP, db(5)), (LAST - .05, db(5)), (LAST + .1, 0))
    i, j = int(DRU * BEAT * SR), int(HUSH * BEAT * SR)
    d = Y["drums"] * env((0, 0), (DROP - .12, 0), (DROP - .04, 1), (LAST + .2, 1), (LAST + .5, 0)); d[i:j] = cut(X["drums"], T0 + (DRU + 32) * BEAT, j - i) * .92  # his own drums, eight bars early
    w = int(.004 * SR); d[i:i + w] *= np.linspace(.3, 1, w)[:, None]; d[j - 4 * w:j] *= np.linspace(1, 0, 4 * w)[:, None]
    b = Y["bass"] * env((0, 0), (BAS - e, 0), (BAS, 1), (HUSH, 1), (HUSH + .12, 0), (DROP - .05, 0), (DROP, 1), (LAST + .1, 1), (LAST + .6, 0))
    r = np.random.default_rng(3); ir = r.normal(size=(int(1.7 * SR), 2)) * np.exp(-np.arange(int(1.7 * SR)) / SR / .42)[:, None]; ir = sosfilt(butter(2, (350, 5200), "band", fs=SR, output="sos"), ir, axis=0); ir /= np.sqrt((ir ** 2).sum(0))
    send = v * env((0, .05), (HUSH - .3, .05), (HUSH, .5), (DROP - .1, .3), (DROP, .03), (LAST - .1, .03), (LAST, .8), (BEATS, .8)); wet = np.stack([fftconvolve(send[:, c], ir[:, c])[:N] for c in (0, 1)], 1).astype(np.float32); wet *= env((0, 1), (DROP - .03, 1), (DROP, .5), (LAST, 1), (BEATS - .7, 1), (BEATS, 0))
    # a breath in before the drop, and the floor when it lands
    n = r.normal(size=(N, 2)).astype(np.float32); u = np.clip((bt - HUSH) / (DROP - HUSH), 0, 1); rise = sosfilt(butter(2, (900, 7000), "band", fs=SR, output="sos"), n, axis=0) * (.055 * u ** 2.5 * (bt < DROP - .03))[:, None]
    t = bt * BEAT - DROP * BEAT; boom = np.where(t > 0, np.sin(2 * np.pi * (38 * t + 42 * .09 * (1 - np.exp(-np.maximum(t, 0) / .09)))) * np.exp(-np.maximum(t, 0) / .38), 0) * .20
    t2 = (bt - LAST) * BEAT; out_ = np.where(t2 > 0, np.sin(2 * np.pi * (34 * t2 + 50 * .1 * (1 - np.exp(-np.maximum(t2, 0) / .1)))) * np.exp(-np.maximum(t2, 0) / .30), 0) * .22
    lift = env((0, db(5)), (MEL, db(4)), (DRU, db(2)), (BAS, 1), (HUSH, 1), (HUSH + .2, db(4)), (DROP - .1, db(4)), (DROP, 1), (BEATS, 1))  # a voice alone should not sound far away
    mix = (v * lift + m + d + b + wet * lift + rise + (boom + out_)[:, None].astype(np.float32)); mix *= .74
    # soft ceiling
    pk = np.abs(mix).max(1); L = int(.004 * SR); from_ = np.lib.stride_tricks.sliding_window_view(np.pad(pk, (L, L)), 2 * L + 1).max(1); g = np.minimum(1, .84 / np.maximum(from_, 1e-6)); k = np.hanning(2 * L + 1); g = np.convolve(np.pad(g, L, "edge"), k / k.sum(), "valid"); mix = mix * g[:, None]; print("limiter deepest %.1f dB, median %.1f" % (20 * np.log10(g.min()), 20 * np.log10(np.median(g[int(DROP * BEAT * SR):]))))
    sf.write(out, mix, SR, subtype="PCM_24"); q = int(.02 * SR); mix[:0]
    # ---- for the pictures
    H = SR // FPS; rm = lambda x: np.array([np.sqrt(np.mean(x[i * H:(i + 1) * H] ** 2)) for i in range(TOTAL)])
    mono = v.mean(1); bp = lambda x, a, c: sosfiltfilt(butter(3, (a, c), "band", fs=SR, output="sos"), x)
    E, Q = rm(bp(mono, 280, 1000)), rm(bp(mono, 1700, 3600)); en = np.clip(E / np.percentile(E, 88), 0, 1.15) ** .7; en[en < .14] = 0; z = np.log((Q + 1e-5) / (E + 1e-5)); md = np.median(z[en > .2]); br = np.clip((z - md) / 1.3, -1, 1) * (en > .1)
    sm = lambda s: np.convolve(np.pad(s, 1, "edge"), (.2, .6, .2), "valid"); rd = lambda s: [round(float(c), 3) for c in s]
    def ons(x, a, c):  # how hard something starts, per picture
        y = np.log1p(40 * rm(bp(x.mean(1), a, c))); o = np.maximum(0, np.diff(y, prepend=0)); return o / (np.percentile(o[o > 0], 97) + 1e-9) if (o > 0).any() else o
    F = dict(a=rd(sm(en)), b=rd(sm(br)), low=rd(np.clip(rm(bp(b.mean(1), 25, 140)) / .32, 0, 1.3)))
    # the ball: on a grid of half beats it takes whatever is strongest in the newest layer
    fine = lambda x, a, c: (lambda y: np.maximum(0, y - np.concatenate([np.full(6, y[0]), y[:-6]])))(np.log1p(60 * np.sqrt(np.convolve(bp(x.mean(1), a, c) ** 2, np.ones(441) / 441, "same")[::220])))
    fs = SR / 220; G = np.arange(0, BEATS, .5); pick = lambda o: np.array([o[max(0, int((g * BEAT - .045) * fs)):int((g * BEAT + .07) * fs) + 1].max() for g in G]); norm = lambda s: s / (np.percentile(s, 95) + 1e-9)
    sv, so, sk, sn, sb = (norm(pick(fine(x, a, c))) for x, a, c in ((v, 200, 3000), (m, 180, 1500), (d, 30, 110), (d, 1200, 7000), (b, 30, 130)))
    hits = []; last = -9
    for i, g in enumerate(G):
        if g > LAST - .9: break
        k = part(g)[0]; on = g % 1 == 0; s = (sv, .5 * sv + 1.0 * so, 1.1 * sk + .3 * sn, 1.0 * sk + .6 * sb, 1.1 * sk + .5 * sb, 1.1 * sk + .5 * sb)[k][i] + (.25 if on else 0) + (.2 if g % 4 == 2 else 0)
        if HUSH <= g < DROP: s = 1 if g == HUSH else 0
        if g in (MEL, DRU, BAS, DROP, NEXT): s = 9
        if s > (.62 if k < 2 else .70) or (g - last >= 2 and g < HUSH): hits.append(float(g)); last = g
    keep = []
    for g in hits:  # never in the half beat before a new layer lands
        if any(0 < p - g < 1 for p in (MEL, DRU, BAS, HUSH, DROP, NEXT)): continue
        keep.append(g)
    F["hits"] = keep; gr = np.arange(0, BEATS, .25); pk4 = lambda o: norm(np.array([o[max(0, int((g * BEAT - .03) * fs)):int((g * BEAT + .05) * fs) + 1].max() for g in gr]))
    F["kick"] = [float(g) for g, s in zip(gr, pk4(fine(d, 30, 110))) if s > .45 and g >= DRU]; F["bass"] = [float(g) for g, s in zip(gr, pk4(fine(b, 30, 130))) if s > .5 and g >= BAS]; F["mel"] = [float(g) for g, s in zip(gr, pk4(fine(m, 180, 1500))) if s > .5 and g >= MEL]; F["snare"] = [float(g) for g, s in zip(gr, pk4(fine(d, 180, 420))) if s > .6 and g >= DRU]
    json.dump(F, open(os.path.join(HERE, "sound.json"), "w"))
    for k in ("hits", "kick", "snare", "bass", "mel"): print(k, len(F[k]), F[k])


main(*sys.argv[1:])
