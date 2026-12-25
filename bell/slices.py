"""slices.py READ.wav CHARS.json OUT.json   find every line of the script inside the narrator's one long read.
READ.wav.json holds the heard words [[word, start, end], ...]; CHARS.json gives the other characters {line: [[wav, from, to], ...]} (their pieces, in order).
Cuts are made at the quietest moment between two lines, never inside a breath of speech."""
import difflib, json, os, re, sys
import numpy as np, soundfile as sf
from script import LINES
NUM = {"300": ["three", "hundred"], "3": ["three"]}


def norm(w):
    w = re.sub(r"[^a-z0-9']", "", w.lower().replace("’", "'"))
    return NUM.get(w, [w] if w else [])


def spans(x, sr):
    h = int(.01 * sr)
    e = np.sqrt(np.array([(x[k:k + h] ** 2).mean() for k in range(0, len(x) - h, h)]))
    return np.convolve(e, np.ones(3) / 3, "same")


def edges(e, a, b, lo, hi, th):
    """grow a word span to where the voice really starts and stops"""
    i, j = int(a * 100), int(b * 100)
    lo, hi = int(max(0, lo) * 100), int(min(len(e), hi * 100))
    i = min(max(i, lo), len(e) - 1); j = min(max(j, i + 1), len(e))
    while i > lo and e[max(lo, i - 6):i].max(initial=0) > th: i -= 1
    while i < j - 5 and e[i] < th: i += 1
    while j < hi and e[j:min(hi, j + 8)].max(initial=0) > th: j += 1
    while j > i + 5 and e[j - 1] < th: j -= 1
    return max(lo, i - 4) / 100, min(hi, j + 9) / 100


def tighten(x, sr, W, keep=.26, more=.12):
    """nobody waits this long in a one-minute story: the silences (and only the silences) get shorter, long ones stay the longest"""
    e = spans(x, sr); q = e < .03 * np.percentile(e, 98)
    out, src, k = [], [], 0
    n = len(q)
    while k < n:
        j = k
        while j < n and q[j] == q[k]:
            j += 1
        a, b = k * int(.01 * sr), min(len(x), j * int(.01 * sr))
        want = keep + more * ((j - k) / 100 - keep)
        if q[k] and (j - k) / 100 > keep + .06:
            h = int(want / 2 * sr); f = int(.03 * sr)
            u, v = x[a:a + h].copy(), x[b - h:b].copy()
            u[-f:] *= np.linspace(1, 0, f); v[:f] *= np.linspace(0, 1, f)
            out += [u, v]; src += [(a, h), (b - h, h)]
        else:
            out.append(x[a:b]); src.append((a, b - a))
        k = j
    A = np.cumsum([0] + [m for _, m in src])

    def new(t):
        for (a, m), o in zip(src, A):
            if t * sr < a + m:
                return (o + max(0, t * sr - a)) / sr
        return A[-1] / sr
    return np.concatenate(out), [[w, round(new(s), 3), round(new(t), 3)] for w, s, t in W]


def main(read, chars, out):
    x, sr = sf.read(read); x = x if x.ndim == 1 else x.mean(1)
    x, W = tighten(x, sr, json.load(open(read + ".json")))
    read = out[:-5] + ".wav"; sf.write(read, x, sr, subtype="FLOAT"); json.dump(W, open(read + ".json", "w"))
    heard = [(n, s, e) for w, s, e in json.load(open(read + ".json")) for n in norm(w)]
    lines = [(l[0], [n for w in l[2].split() for n in norm(w)], l[2].split()) for l in LINES if l[1] == "bram"]
    # the reads say the lines in story order, with his two spoken lines in between
    want = [(i, n) for i, ns, _ in lines for n in ns]
    sm = difflib.SequenceMatcher(None, [n for _, n in want], [h[0] for h in heard], autojunk=False)
    hit = {}
    for a, b, n in sm.get_matching_blocks():
        for k in range(n):
            hit[a + k] = heard[b + k]
    e = spans(x, sr); th = .035 * np.percentile(e, 98)
    P, k, miss = {}, 0, []
    rough = []
    for i, ns, _ in lines:
        got = [(ns[q], *hit[k + q][1:]) for q in range(len(ns)) if k + q in hit]
        miss += [f"{i}:{ns[q]}" for q in range(len(ns)) if k + q not in hit]
        k += len(ns)
        rough.append((i, got))
    for q, (i, got) in enumerate(rough):
        if not got:
            print("NOT HEARD", i); continue
        lo = rough[q - 1][1][-1][2] - .02 if q and rough[q - 1][1] else 0
        hi = rough[q + 1][1][0][1] + .12 if q + 1 < len(rough) and rough[q + 1][1] else len(x) / sr
        a, b = edges(e, got[0][1], got[-1][2], lo, hi, th)
        P[i] = dict(fn=os.path.abspath(read), a=a, b=b, ws=[list(g) for g in got], read=1)
    json_chars = json.load(open(chars)) if os.path.exists(chars) else {}
    P.update(json_chars)
    json.dump(P, open(out, "w"), indent=0)
    print("missing words:", miss or "none")
    for q, v in P.items():
        print(q, round(v["a"], 2), round(v["b"], 2), " ".join(w[0] for w in v["ws"]))


if __name__ == "__main__":
    main(*sys.argv[1:])
