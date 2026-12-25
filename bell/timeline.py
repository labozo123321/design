"""The recorded lines -> dialogue track, word times, mouths and the cut.   python timeline.py SLICES.json|draft OUT.wav
SLICES.json: {line: {"fn": wav, "a": start, "b": end, "ws": [[word, start, end], ...]}} in seconds of the wav"""
import importlib.util, json, os, re, sys
import numpy as np
import soundfile as sf
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import script
sys.path.append(os.path.join(HERE, "../film"))
_s = importlib.util.spec_from_file_location("ftl", os.path.join(HERE, "../film/timeline.py"))
ftl = importlib.util.module_from_spec(_s); _s.loader.exec_module(ftl)
from takes import lv, SR
from script import LINES
FPS = 24
BY = {l[0]: l for l in LINES}
PRE = dict(n1=.35)
LEVEL = dict(g1=1.12, g2=1.12)
SLOW = dict(giant=.90, bram=1.05)  # the giant a little lower and longer; the narrator a touch quicker
RING = .62  # seconds between his father's three; the door uses the same


def main(slices, out):
    draft = slices == "draft"
    P = {} if draft else json.load(open(slices))
    t, track, W, span, M = 0.0, [], [], {}, []
    for i, who, text, after in LINES:
        ws = text.split()
        if draft:
            tm, u = [], .05
            for w in ws:
                d_ = .13 + .032 * len(w) + (.24 if w[-1] in ".?!," else 0)
                tm.append((u, u + d_ - (.22 if w[-1] in ".?!," else .01))); u += d_
            y = np.zeros(int(u * SR)); a = 0
        else:
            q = P[i]
            x, sr = sf.read(q["fn"])
            x = x if x.ndim == 1 else x.mean(1)
            x = lv.resample(x, sr, SR)
            a, b = int(q["a"] * SR), min(len(x), int((q["b"] + q.get("tail", 0)) * SR))
            y = x[a:b].copy()
            n = int(.012 * SR)
            y[:n] *= np.linspace(0, 1, n); y[-4 * n:] *= np.linspace(1, 0, 4 * n)
            # one level for a whole read, so quiet words stay quiet
            ref = x if who == "bram" and q.get("read") else y
            y *= .12 / np.sqrt((ref[np.abs(ref) > .15 * np.abs(ref).max()] ** 2).mean()) * LEVEL.get(i, 1.0) * q.get("gain", 1)
            tm = lv.align(ws, [dict(w=w_, s=s_, e=e_) for w_, s_, e_ in q["ws"]])
            if who in SLOW:  # words and mouth go with it
                r = SLOW[who]
                y = np.interp(np.arange(int(len(y) / r)) * r, np.arange(len(y)), y)
                tm = [((s - a / SR) / r + a / SR, (e - a / SR) / r + a / SR) for s, e in tm]
        t += PRE.get(i, 0)
        off, d = t - a / SR, len(y) / SR
        d -= 0 if draft else P[i].get("tail", 0) / SLOW.get(who, 1)  # a last consonant that rings on
        span[i] = (t, t + d)
        rel = []
        for w, (s, e) in zip(ws, tm):
            s, e = max(t, s + off), min(t + d, e + off)
            W.append(dict(line=i, who=who, w=w, s=round(s, 3), e=round(max(e, s + .06), 3)))
            rel.append((w, s - t, max(e, s + .06) - t))
        M.append(dict(id=i, who=who, f0=round(t * FPS), v=ftl.mouth(rel, d, y if not draft else np.random.default_rng(1).normal(0, .1, len(y)))))
        track.append((t, y))
        t += d + after
    st, en = (lambda i: span[i][0]), (lambda i: span[i][1])

    def at(line, word, k=0):
        return [w for w in W if w["line"] == line and re.sub(r"[^a-z0-9']", "", w["w"].lower()) == word][k]["s"]
    hit = en("n11") + .22
    d1 = en("n13") + .55
    cut = [("s01", 0), ("s02", st("n2") - .12), ("s04", st("n3") - .14), ("s05", st("n4") - .12), ("s06", at("n4", "and") - .08), ("s07", st("n5") - .22), ("s07b", at("n5", "i") - .10), ("s09", st("n6") - .14),
           ("s12", st("n7") - .16), ("s13", at("n7", "and") - .10), ("s16", en("k1") + .22), ("s20", st("n8") - .22), ("s21", st("n9") - .20), ("s23", at("n9", "the", 1) - .12), ("s25", st("n10") - .18), ("s26", at("n10", "i") - .16),
           ("s29", st("n11") - .24), ("s30", hit - .32), ("s32", st("g1") - .70), ("s33", st("b1") - .18), ("s34a", st("g2") - .20), ("s36", st("b2") - .18), ("s38", st("n12") - .45), ("s39", st("n13") - .28), ("s40", st("n14") - .40), ("end", en("n14") + .95)]
    total = cut[-1][1] + 3.0
    extra = dict(s02=dict(b=st("n2") + .30), s04=dict(three=at("n3", "three")), s13=dict(), s21=dict(br=st("n9") - .05), s23=dict(up=at("n9", "hills") - .05), s26=dict(up=at("n10", "hammer") - .15), s30=dict(hit=hit), s38=dict(hold=at("n12", "holding")), s39=dict(d1=d1, d2=d1 + RING, d3=d1 + 2 * RING))
    fr = [round(c * FPS) for _, c in cut] + [round(total * FPS)]
    shots = {}
    for k, (n, _) in enumerate(cut):
        f0, f1 = fr[k], fr[k + 1]
        assert f1 - f0 > 12, (n, f1 - f0)
        ev = {i: [round(s - f0 / FPS, 3), round(e - f0 / FPS, 3)] for i, (s, e) in span.items() if e > f0 / FPS - 1 and s < f1 / FPS + 1}
        ev.update({q: round(v - f0 / FPS, 3) for q, v in extra.get(n, {}).items()})
        ev["f0"] = f0
        shots[n] = dict(start=f0, frames=f1 - f0, ev=ev)
    mix = np.zeros(int(fr[-1] / FPS * SR) + SR, np.float32)
    for a, y in track:
        k = int(a * SR); mix[k:k + len(y)] += y
    sf.write(out, mix, SR, subtype="FLOAT")
    json.dump(dict(fps=FPS, frames=fr[-1], shots=shots, words=W, mouth=M, extra=extra, lines={i: dict(who=BY[i][1], s=round(a, 3), e=round(b, 3), text=BY[i][2]) for i, (a, b) in span.items()}), open(os.environ.get("BELL_TL", os.path.join(HERE, "timeline.json")), "w"), indent=0)
    print("total", round(fr[-1] / FPS, 2), "s", fr[-1], "frames")
    print(" ".join(f"{n}:{shots[n]['frames'] / FPS:.1f}" for n in shots))


if __name__ == "__main__":
    main(*sys.argv[1:])
