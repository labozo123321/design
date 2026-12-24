"""Chosen takes -> dialogue track, word times, mouths and the cut.   python timeline.py HEARD.json|draft OUT.wav [picks.json]"""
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
GAP = dict(n16=3.0, n19=2.5, n20=4.3, b4=1.7, n23=4.6, n12=.6, k2=.9)
PRE = dict(n1=1.25)
LEVEL = dict(g1=1.15, g2=1.15, g3=1.15, r1=.9, r2=.85, n7=.92, n24=.9)
SLOW = dict(giant=.80)


def main(heard, out, picks=None):
    draft = heard == "draft"
    if not draft:
        R = json.load(open(heard))
        P = ftl.pick(R)
        if picks and os.path.exists(picks):
            for i, k in json.load(open(picks)).items():
                P[i] = next(q for q in R[i] if q["k"] == k)
    t, track, W, span, M = 0.0, [], [], {}, []
    for i, who, text, _, after in LINES:
        after = GAP.get(i, after)
        ws = text.split()
        if draft:
            tm, u = [], .05
            for w in ws:
                d_ = .17 + .035 * len(w) + (.30 if w[-1] in ".?!," else 0)
                tm.append((u, u + d_ - (.28 if w[-1] in ".?!," else .01))); u += d_
            y = np.zeros(int(u * SR)); a = 0
        else:
            q = P[i]
            x, sr = sf.read(q["fn"])
            x = lv.resample(x, sr, SR)
            idx = np.where(np.abs(x) > .035 * np.abs(x).max())[0]
            a, b = max(0, idx[0] - int(.05 * SR)), min(len(x), idx[-1] + int(.12 * SR))
            y = x[a:b].copy()
            n = int(.012 * SR)
            y[:n] *= np.linspace(0, 1, n); y[-5 * n:] *= np.linspace(1, 0, 5 * n)
            y *= .12 / np.sqrt((y[np.abs(y) > .15 * np.abs(y).max()] ** 2).mean()) * LEVEL.get(i, 1.0)
            tm = lv.align(ws, q["ws"])
            if who in SLOW:  # a chest the size of a church: lower and longer, words and mouth with it
                r = SLOW[who]
                y = np.interp(np.arange(int(len(y) / r)) * r, np.arange(len(y)), y)
                tm = [((s - a / SR) / r + a / SR, (e - a / SR) / r + a / SR) for s, e in tm]
        t += PRE.get(i, 0)
        off, d = t - a / SR, len(y) / SR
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
    q3 = (st("n4") - .15 - (st("n3") - .12)) / 3
    cut = [("s01", 0), ("s02", st("n2") - .15), ("s03a", st("n3") - .12), ("s03b", st("n3") - .12 + q3), ("s03c", st("n3") - .12 + 2 * q3), ("s04", st("n4") - .15), ("s05", st("n5") - .25), ("s06", st("n6") - .40), ("s07", st("n7") - .35),
           ("s08", st("n8") - .45), ("s09", st("n9") - .25), ("s10", st("r1") - .25), ("s11", st("b1") - .15), ("s12", st("n10") - .30), ("s13", st("k1") - .15), ("s14", st("b2") - .20), ("s15", st("k2") - .25), ("s16", st("n11") - .50),
           ("s17a", st("n12") - .30), ("s17b", at("n12", "i") - .20), ("s18", st("n13") - .30), ("s19", st("r2") - .22), ("s20", st("n14") - .22), ("s21", st("n15") - .45), ("s22", st("n16") - .30), ("s23", at("n16", "then") - .12), ("s24", en("n16") + 1.15),
           ("s25", st("n17") - .20), ("s26", st("n18") - .15), ("s27", st("n19") - .20), ("s28", en("n19") + .25), ("s29", st("n20") - .20), ("s30", en("n20") + .18), ("s31", en("n20") + 1.75), ("s32", st("g1") - .75), ("s33", st("b3") - .22),
           ("s34a", st("g2") - .25), ("s34b", at("g2", "then") - .15), ("s34c", at("g2", "i", 1) - .12), ("s35", st("g3") - .28), ("s36", st("b4") - .20), ("s37", st("n21") - 1.15), ("s38", st("n22") - .35), ("s38b", at("n22", "someone", 1) - .15), ("s39", st("n23") - .50), ("s40", st("n24") - .70), ("end", en("n24") + 1.55)]
    total = cut[-1][1] + 4.2
    extra = dict(s08=dict(hit=at("n8", "keep") - .05), s30=dict(hit=en("n20") + .42), s39=dict(d1=en("n23") + .75, d2=en("n23") + 1.55, d3=en("n23") + 2.35), s23=dict(up=at("n16", "hills", 1) - .1), s21=dict(br=st("n15") + .35), s04=dict(three=at("n4", "three")), s02=dict(b=st("n2") + .45))
    fr = [round(c * FPS) for _, c in cut] + [round(total * FPS)]
    shots = {}
    for k, (n, _) in enumerate(cut):
        f0, f1 = fr[k], fr[k + 1]
        assert f1 - f0 > 8, (n, f1 - f0)
        ev = {i: [round(s - f0 / FPS, 3), round(e - f0 / FPS, 3)] for i, (s, e) in span.items() if e > f0 / FPS - 1 and s < f1 / FPS + 1}
        ev.update({q: round(v - f0 / FPS, 3) for q, v in extra.get(n, {}).items()})
        ev["f0"] = f0
        shots[n] = dict(start=f0, frames=f1 - f0, ev=ev)
    mix = np.zeros(int(fr[-1] / FPS * SR) + SR, np.float32)
    for a, y in track:
        k = int(a * SR); mix[k:k + len(y)] += y
    sf.write(out, mix, SR, subtype="FLOAT")
    json.dump(dict(fps=FPS, frames=fr[-1], shots=shots, words=W, mouth=M, extra={n: extra[n] for n in extra}, lines={i: dict(who=BY[i][1], s=round(a, 3), e=round(b, 3), text=BY[i][2]) for i, (a, b) in span.items()}), open(os.path.join(HERE, "timeline.json"), "w"), indent=0)
    print("total", round(fr[-1] / FPS, 2), "s", fr[-1], "frames")
    print(" ".join(f"{n}:{shots[n]['frames'] / FPS:.1f}" for n in shots))
    if not draft:
        for i in P:
            print(i, "take", P[i]["k"], "sim", P[i].get("sim"), "med", P[i]["med"], "dur", P[i]["dur"], "wer", P[i]["wer"], P[i]["said"] if P[i]["wer"] else "")


if __name__ == "__main__":
    main(*sys.argv[1:])
