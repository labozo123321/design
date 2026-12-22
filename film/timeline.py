"""Chosen takes -> the dialogue track, every word's time, every character's mouth, and the cut.
   python timeline.py heard.json OUT_VOICE.wav [picks.json]"""
import json, os, re, sys
import numpy as np
import soundfile as sf
from takes import lv, LINES, BY, SR, HERE

FPS = 24
# room for silence that belongs to the picture, before a line
PRE = dict(m1=1.5, d1=2.0, k1=2.9, w14=.5, f1=.25, j1=1.35, w7=3.9, w15=.2, p3=.15, m3=3.1, w5=0.4, w13=0.2)
LEVEL = dict(m1=.80, p1=.72, m2=1.0, p2=.80, w1=.92, w2=.78, d1=1.05, w3=.95, d2=1.0, k1=.98, k2=.86, k3=.80, w14=.90, f1=.82, f2=.80, j1=.95, w4=.85, j2=.90, j3=.90, w5=.80, j4=.88, m3=.80, w6=.80, m4=.72, w7=.92, w8=.82, w15=.90, w16=.98, w9=.95, w10=.95, d3=1.08, w11=1.0, p3=1.02, w12=.90, j5=.72, w13=.92, j6=.92)

VOW = dict(AA=(.95, 0, .1), AE=(.85, 0, .45), AH=(.52, 0, .12), AO=(.75, .45, 0), AW=(.80, .30, 0), AY=(.80, 0, .35), EH=(.60, 0, .40), ER=(.38, .40, 0), EY=(.50, 0, .70), IH=(.38, 0, .50), IY=(.28, 0, .90), OW=(.55, .80, 0), OY=(.6, .6, .1), UH=(.40, .60, 0), UW=(.30, 1.0, 0))
CON = dict(M="p", B="p", P="p", F="f", V="f", W=(.14, .90, 0), R=(.24, .45, 0), SH=(.18, .55, 0), CH=(.18, .55, 0), JH=(.18, .50, 0), ZH=(.18, .55, 0), TH=(.24, 0, .15), DH=(.22, 0, .15), L=(.30, 0, .20), Y=(.22, 0, .60))


def mouth(words, dur, y):
    """[open, round, spread, press, fv, on, energy] at 24 fps for one line; words = [(text, start, end)] from the line's start"""
    PH = json.load(open(os.path.join(HERE, "phones.json")))
    sr2 = 480
    n = int(dur * sr2) + sr2
    c = np.zeros((n, 5))
    on = np.zeros(n)
    for w, s, e in words:
        ph = [re.sub(r"\d", "", p) for p in PH.get(re.sub(r"[^a-z']", "", w.lower()), ["AH"])]
        wt = np.array([1.7 if p in VOW else .9 for p in ph])
        ed = s + (e - s) * np.concatenate([[0], np.cumsum(wt) / wt.sum()])
        for p, a, b in zip(ph, ed[:-1], ed[1:]):
            i, j = int(a * sr2), max(int(a * sr2) + 8, int(b * sr2))
            v = VOW.get(p) or CON.get(p, (.20, 0, .25))
            c[i:j] = (0, 0, 0, .75, 0) if v == "p" else (.08, 0, 0, 0, 1) if v == "f" else (*v, 0, 0)
        on[int(s * sr2):int(e * sr2)] = 1
    k = np.hanning(int(.095 * sr2))
    k /= k.sum()
    lead = int(.035 * sr2)
    c = np.stack([np.convolve(q, k, "same") for q in c.T], -1)
    k2 = np.hanning(int(.24 * sr2))
    on = np.clip(np.convolve(on, k2 / k2.sum(), "same") * 1.6, 0, 1)
    h = SR // sr2
    env = np.sqrt(np.array([(y[i * h:(i + 1) * h] ** 2).mean() if (i + 1) * h <= len(y) else 0 for i in range(n)]))
    k3 = np.hanning(int(.11 * sr2))
    env = np.convolve(env, k3 / k3.sum(), "same")
    env = np.clip(env / (np.percentile(env[env > 1e-4], 92) + 1e-6), 0, 1.15)
    c[:, 0] *= .35 + .75 * env
    out = []
    for f in range(int(dur * FPS) + 8):
        i = min(n - 1, int(f / FPS * sr2) + lead)
        out.append([round(float(v), 3) for v in (*c[i], on[i], env[max(0, i - lead)])])
    return out


def pick(R):
    """the voice of a character is the centre of all their clean takes; choose takes close to it, and alive"""
    who = {l[0]: l[1] for l in LINES}
    P = {}
    for ch in set(who.values()):
        T = [(i, q) for i, r in R.items() if who[i] == ch for q in r if q["wer"] <= .01]
        if not T:
            continue
        E = np.array([q["em"] for _, q in T])
        c = np.median(E, 0)
        for _ in range(4):  # settle on the densest voice, not the average of several
            s = E @ c / np.linalg.norm(c)
            keep = s >= np.quantile(s, .55)
            c = E[keep].mean(0)
        c /= np.linalg.norm(c)
        mp = np.median([q["med"] for (_, q), e in zip(T, E) if e @ c > np.median(E @ c)])  # their usual pitch
        for (i, q), e in zip(T, E):
            sec = q["dur"] / max(2, len(BY[i][2].split()))
            q["sim"] = round(float(e @ c), 3)
            q["score"] = q["sim"] * 3 + .05 * min(q["sd"], 6) - .35 * max(0, sec - .75) - .07 * max(0, abs(q["med"] - mp) - 3)
            if i not in P or q["score"] > P[i]["score"]:
                P[i] = q
    for i, r in R.items():  # nothing word-perfect yet: the nearest one, for a draft
        P.setdefault(i, min(r, key=lambda q: q["wer"]))
    return P


def main(heard, out, picks=None):
    R = json.load(open(heard))
    P = pick(R)
    if picks and os.path.exists(picks):
        for i, k in json.load(open(picks)).items():
            P[i] = next(q for q in R[i] if q["k"] == k)
    t, track, W, span, M = 0.0, [], [], {}, []
    for i, who, text, _, after in LINES:
        q = P[i]
        x, sr = sf.read(q["fn"])
        x = lv.resample(x, sr, SR)
        idx = np.where(np.abs(x) > .035 * np.abs(x).max())[0]
        a, b = max(0, idx[0] - int(.05 * SR)), min(len(x), idx[-1] + int(.12 * SR))
        y = x[a:b].copy()
        n = int(.012 * SR)
        y[:n] *= np.linspace(0, 1, n)
        y[-5 * n:] *= np.linspace(1, 0, 5 * n)
        rms = np.sqrt((y[np.abs(y) > .15 * np.abs(y).max()] ** 2).mean())
        y *= .12 / rms * LEVEL[i]
        t += PRE.get(i, 0)
        ws = text.split()
        tm = lv.align(ws, q["ws"])
        off = t - a / SR
        d = len(y) / SR
        span[i] = (t, t + d)
        rel = []
        for w, (s, e) in zip(ws, tm):
            s, e = max(t, s + off), min(t + d, e + off)
            W.append(dict(line=i, who=who, w=w, s=round(s, 3), e=round(max(e, s + .06), 3)))
            rel.append((w, s - t, max(e, s + .06) - t))
        M.append(dict(id=i, who=who, f0=round(t * FPS), v=mouth(rel, d, y)))
        track.append((t, y, i, who))
        t += d + after
    st, en = (lambda i: span[i][0]), (lambda i: span[i][1])

    def at(line, word, k=0):
        return [w for w in W if w["line"] == line and re.sub(r"[^a-z0-9']", "", w["w"].lower()) == word][k]["s"]

    cut = [("a01", 0), ("a02", en("m1") + .45), ("a03", st("m2") - .30), ("a04", st("p2") - .55), ("a05", st("w1") - .55), ("title", en("w2") + .75), ("a06", st("d1") - .85),
           ("b07", st("k1") - 2.85), ("a07", st("k1") - .85), ("c07", st("w14") - .70), ("d07", st("f1") - .45), ("e07", en("f2") + .55), ("a08", st("j1") - 1.05), ("a09", st("w4") - .30), ("a10", st("j2") - .45), ("a11", en("j2") + .30), ("a12", st("j3") - .45), ("a13", st("w5") - .75), ("a14", st("j4") - .40), ("a15", en("j4") + .30),
           ("a16", st("m3") - 2.6), ("a17", st("w6") - .30), ("a18", st("m4") - .45), ("a19", en("m4") + .75), ("a20", st("w7") - 1.05), ("c20", st("w15") - .55), ("a20b", st("w9") - .45), ("a21", st("w10") - .12), ("a22", st("w11") - .18), ("a23", st("w12") - .30),
           ("a24", st("j5") - .55), ("a25", st("w13") - .45), ("a26", st("j6") - .60), ("end", en("j6") + 1.75)]
    total = cut[-1][1] + 4.0
    lines = {i: span[i] for i in span}
    extra = dict(a12=dict(smile=en("j3") - .55), a19=dict(sw=en("m4") + 2.15), a21=dict(dogs=at("d3", "poodles")), a06=dict(click=en("d2") + .55), a26=dict(click=en("j6") + 1.70), a02=dict(), a11=dict(turn=en("j2") + .55))
    fr = [round(c * FPS) for _, c in cut] + [round(total * FPS)]
    shots = {}
    for k, (n, _) in enumerate(cut):
        f0, f1 = fr[k], fr[k + 1]
        assert f1 - f0 > 14, (n, f1 - f0)
        ev = {i: [round(s - f0 / FPS, 3), round(e - f0 / FPS, 3)] for i, (s, e) in lines.items() if e > f0 / FPS - 1 and s < f1 / FPS + 1}
        ev.update({q: round(v - f0 / FPS, 3) for q, v in extra.get(n, {}).items()})
        ev["f0"] = f0
        shots[n] = dict(start=f0, frames=f1 - f0, ev=ev)
    mix = np.zeros(int(fr[-1] / FPS * SR) + SR, np.float32)
    stems = {}
    for a, y, i, who in track:
        k = int(a * SR)
        stems.setdefault(who, np.zeros_like(mix))[k:k + len(y)] += y
        mix[k:k + len(y)] += y
    sf.write(out, mix, SR, subtype="FLOAT")
    json.dump(dict(fps=FPS, frames=fr[-1], shots=shots, words=W, mouth=M, lines={i: dict(who=BY[i][1], s=round(a, 3), e=round(b, 3), text=BY[i][2]) for i, (a, b) in span.items()}), open(os.path.join(HERE, "timeline.json"), "w"), indent=0)
    print("total", fr[-1] / FPS, "s", fr[-1], "frames")
    for n in shots:
        print(n, shots[n]["start"], shots[n]["frames"], round(shots[n]["frames"] / FPS, 2))
    for i in P:
        print(i, "take", P[i]["k"], "sim", P[i].get("sim"), "sd", P[i]["sd"], "med", P[i]["med"], "dur", P[i]["dur"], "wer", P[i]["wer"])


if __name__ == "__main__":
    main(*sys.argv[1:])
