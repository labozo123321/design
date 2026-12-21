"""Best takes -> one narration track, word times, and the cut.   python timeline.py heard.json OUT_VOICE.wav"""
import json, os, re, sys
import numpy as np
import soundfile as sf
from takes import lv, LINES, SR, HERE

PICK = [1, 1, 0, 1, 0, 1, 0, 0, 0, 1, 1, 0, 0, 1, 0, 1, 0, 1, 1, 0, 0]
GAP = {0: 0.62, 1: 0.50, 2: 1.75, 4: 0.40, 6: 0.50, 7: 0.60, 8: 0.50, 9: 0.75, 10: 0.80, 11: 0.55, 12: 1.05, 13: 0.95, 14: 0.75, 17: 0.45, 18: 0.45, 19: 0.45, 20: 0.60}
FPS = 24


def main(heard, out):
    R = json.load(open(heard))
    t, track, W, spans = 0.0, [], [], []
    for i, L in enumerate(LINES):
        q = R[str(i)][PICK[i]]
        x, sr = sf.read(q["fn"])
        x = lv.resample(x, sr, SR)
        idx = np.where(np.abs(x) > 0.012)[0]
        a, b = max(0, idx[0] - int(.02 * SR)), min(len(x), idx[-1] + int(.07 * SR))
        y = x[a:b].copy()
        n = int(.008 * SR)
        y[:n] *= np.linspace(0, 1, n)
        y[-3 * n:] *= np.linspace(1, 0, 3 * n)
        # one loudness for every line, quieter for the quiet ones
        rms = np.sqrt((y[np.abs(y) > .02] ** 2).mean())
        y *= .11 / rms * {1: .85, 6: .80, 8: .84, 9: .90, 11: .92, 12: .82, 20: .84}.get(i, 1.0)
        t += GAP.get(i, L[0])
        ws = L[1].split()
        tm = lv.align(ws, q["ws"])
        off = t - a / SR
        spans.append((t, t + len(y) / SR))
        for w, (s, e) in zip(ws, tm):
            W.append(dict(line=i, w=w, s=round(max(t, s + off), 3), e=round(min(t + len(y) / SR, e + off), 3)))
        track.append((t, y))
        t += len(y) / SR
    total = t + 3.0

    def at(line, word, k=0, end=False):
        c = [w for w in W if w["line"] == line and re.sub(r"[^a-z0-9']", "", w["w"].lower()) == word]
        return c[k]["e" if end else "s"]

    st = lambda i: spans[i][0]
    en = lambda i: spans[i][1]
    cut = dict(s01=0, s02=en(1) + .42, s03=at(2, "four") - .30, s04=st(3) - .18, s05=st(4) - .16, s06=st(5) - .22, s07=st(7) - .30, s08=st(8) - .42, s09=st(9) - .62, s10=st(12) - .42, s11=st(13) - .55, s12=st(14) - .50, s13=st(15) - .18, s14=at(15, "step") - .15, s15=st(17) - .16, s16=st(18) - .18, s17=st(19) - .20, s18=st(20) - .45)
    ev = dict(s01=dict(accident=at(0, "accident"), yeah=st(1)), s03=dict(zero=at(2, "zero")), s04=dict(group=at(3, "group"), take=at(3, "take")), s05=dict(hood=at(4, "hood"), hair=at(4, "hair")), s06=dict(absent=at(5, "absent"), right=at(6, "right")),
              s09=dict(drew=st(9) + .25, phone=at(10, "phone"), smile=at(11, "smile")), s10=dict(got=at(12, "got")), s11=dict(beeping=at(13, "beeping")), s12=dict(picture=at(14, "picture"), real=at(14, "real")), s14=dict(different=at(15, "different"), no=at(16, "no"), easy=at(16, "easy")),
              s15=dict(cut=at(17, "cut"), dogs=at(17, "dogs")), s16=dict(ten=at(18, "ten")), s17=dict(actually=at(19, "actually"), a=at(19, "a"), b=at(19, "b")), s18=dict(off=en(20) + .30))
    names = list(cut)
    fr = [round(cut[n] * FPS) for n in names] + [round(total * FPS)]
    shots = {}
    for i, n in enumerate(names):
        shots[n] = dict(start=fr[i], frames=fr[i + 1] - fr[i], ev={k: round(v - fr[i] / FPS, 3) for k, v in ev.get(n, {}).items()})
    mix = np.zeros(int(fr[-1] / FPS * SR) + 1, np.float32)
    for a, y in track:
        k = int(a * SR)
        mix[k:k + len(y)] += y[: len(mix) - k]
    sf.write(out, mix, SR, subtype="FLOAT")
    json.dump(dict(fps=FPS, frames=fr[-1], shots=shots, words=W, lines=[dict(s=round(a, 3), e=round(b, 3), text=LINES[i][1]) for i, (a, b) in enumerate(spans)]), open(os.path.join(HERE, "timeline.json"), "w"), indent=0)
    print("total", fr[-1] / FPS, "s", fr[-1], "frames")
    for n in names:
        print(n, shots[n]["start"], shots[n]["frames"], round(shots[n]["frames"] / FPS, 2), shots[n]["ev"])


if __name__ == "__main__":
    main(*sys.argv[1:3])
