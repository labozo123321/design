"""python3 track.py TAKES HEARD.json STEMDIR : puts every line where it is said, writes said.json (times and mouth shapes) and one dry stem per speaker"""
import json, os, sys
import numpy as np, soundfile as sf
from scipy.signal import resample_poly, butter, sosfilt
from script import SH, FPS, TOTAL
SR = 48000
#        shot, id, take, start (s of the shot), from, to
CUES = [("leap", "m1", "m1_1", .30, 0, None), ("leap", "k1", "k1_3", 1.45, 0, None), ("leap", "m2a", "m2_0", 2.90, 0, .60), ("leap", "a1", "a1_1", 10.05, 0, None),
        ("run", "y1", "y1_2", .52, 0, None), ("run", "a2", "a2_5", 1.50, 0, None), ("run", "a3", "a3_4", 4.0, 0, None), ("run", "y2", "y2_1", 5.90, 0, None), ("run", "a4", "a4_0", 7.0, 0, None),
        ("fly", "a5", "a5_2", 1.1, 0, None), ("fly", "y3", "y3_0", 4.15, 0, None), ("fly", "a6", "a6_1", 5.85, 0, None), ("fly", "y4", "y4_2", 7.95, 0, None), ("fly", "a7", "a7_0", 9.05, 0, None),
        ("sit", "a8", "a8_2", 2.5, 0, None), ("sit", "y5", "y5_0", 5.0, 0, None), ("sit", "y6", "y6_0", 7.8, 0, None), ("sit", "a9", "a9_0", 10.9, 0, None), ("sit", "y7", "y7_1", 14.25, 0, None), ("sit", "a10", "a10_4", 15.2, 0, None), ("sit", "m2b", "m2_0", 18.3, .50, None),
        ("door", "y8", "y8_3", 5.9, 0, None)]
WHO = dict(m="mum", k="kid", y="you", a="ace")


def main(takes, heard, out):
    os.makedirs(out, exist_ok=True); H = json.load(open(heard)); said = {}; n = int(TOTAL / FPS * SR) + SR; stem = {w: np.zeros(n, np.float32) for w in ("mum", "mum2", "kid", "you", "ace")}; rows = []
    for shot, lid, take, t, a, b in CUES:
        x, r = sf.read(os.path.join(takes, take + ".wav"), dtype="float32"); x = x if x.ndim == 1 else x.mean(1)
        x = resample_poly(x, SR // 100, r // 100); k = np.convolve(np.abs(x), np.ones(480) / 480, "same"); on = np.flatnonzero(k > .03 * k.max()); i0 = max(0, on[0] - 480) if a == 0 else int(a * SR); i1 = min(len(x), on[-1] + 2400) if b is None else int(b * SR); off = i0 / SR; x = x[i0:i1].copy()
        x *= .1 / np.sqrt(np.mean(x[np.abs(x) > .02 * np.abs(x).max()] ** 2)); f = min(len(x) // 4, 240 if a == 0 else 720); x[:f] *= np.linspace(0, 1, f); g = 60 if b else 1200; x[-g:] *= np.linspace(1, 0, g)
        w = WHO[lid[0]]; p = int((SH[shot]["start"] / FPS + t) * SR); q = stem["mum2" if lid == "m2b" else w]; q[p:p + len(x)] += x[:len(q) - p]
        nf = int(np.ceil(len(x) / SR * FPS)); hop = SR // FPS; lo = sosfilt(butter(4, (280, 900), "band", fs=SR, output="sos"), x); hi = sosfilt(butter(4, (1700, 3600), "band", fs=SR, output="sos"), x); rm = lambda s, i: float(np.sqrt(np.mean(s[i * hop:(i + 1) * hop] ** 2) + 1e-12)) if i * hop < len(s) else 0.0
        E = np.array([rm(lo, i) for i in range(nf)]); Q = np.array([rm(hi, i) for i in range(nf)]); en = np.clip(E / (np.percentile(E, 92) + 1e-9), 0, 1.15) ** .7; en[en < .12] = 0; z = np.log((Q + 1e-5) / (E + 1e-5)); m = np.median(z[en > .3]) if (en > .3).any() else 0; br = np.clip((z - m) / 1.6, -1, 1) * np.minimum(1, en * 2.5)
        sm = lambda v: np.convolve(np.pad(v, 1, "edge"), (.2, .6, .2), "valid"); tx = H[take]; W = [[c, round(u - off, 3), round(v - off, 3)] for c, u, v in tx["W"] if v - off > 0 and u - off < len(x) / SR]
        said.setdefault(shot, {})[lid] = dict(who=w, t=round(t, 3), a=[round(float(v), 3) for v in sm(en)], b=[round(float(v), 3) for v in sm(br)], W=W); rows.append((shot, lid, take, t, round(t + len(x) / SR, 2)))
    e = said["leap"]["a1"]; L = SH["leap"]["frames"] / FPS; said["run"] = {"a1x": dict(e, t=round(e["t"] - L, 3)), **said["run"]}  # he is still shouting when the next take begins
    json.dump(said, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "said.json"), "w"))
    for w, x in stem.items(): sf.write(os.path.join(out, w + ".wav"), x, SR)
    for r in rows: print(*r)


main(*sys.argv[1:])
