"""python flow.py TAKES HEARD.json OUTDIR   puts every word of the verse on its beat, then writes the two voices and said.json
A word may be squeezed or stretched a little; whatever room is left becomes a breath."""
import json, os, sys
import numpy as np, soundfile as sf
from script import B, BEAT, BARS, FPS
SR = 48000
# (take, [(word as heard, bar, beat)...]) filled in by CHOICE below; words are matched in order
GRID = dict(
    v1=[("true", 0, 0), ("story", 0, .5), ("i'm", 0, 1.5), ("walkin", 0, 2), ("home", 0, 3), ("two", 1, 0), ("eyes", 1, .5), ("glowin", 1, 1), ("i'm", 1, 2), ("all", 1, 2.5), ("alone", 1, 2.75)],
    v2=[("i", 1, 3.75), ("slow", 2, 0), ("down", 2, .5), ("it", 2, 1.5), ("slows", 2, 2), ("down", 2, 2.5), ("too", 2, 3), ("heart", 3, 0), ("goin", 3, .5), ("boom", 3, 1), ("what", 3, 2), ("would", 3, 2.25), ("you", 3, 2.5), ("do", 3, 3)],
    v3=[("so", 4, 0), ("i", 4, .5), ("run", 4, 1), ("i", 4, 1.75), ("don't", 4, 2), ("look", 4, 2.5), ("back", 4, 3), ("slap", 5, 0), ("slap", 5, .5), ("slap", 5, 1), ("yeah", 5, 2), ("i", 5, 2.25), ("heard", 5, 2.5), ("that", 5, 3)],
    v4=[("now", 6, 0), ("it's", 6, .5), ("runnin", 6, 1), ("and", 6, 2), ("it's", 6, 2.5), ("fast", 6, 3), ("over", 7, 0), ("bins", 7, 1), ("and", 7, 1.75), ("broken", 7, 2), ("glass", 7, 3)],
    v5=[("hit", 8, 0), ("the", 8, .5), ("alley", 8, .75), ("hit", 8, 2), ("a", 8, 2.5), ("gate", 8, 3), ("locked", 9, 0), ("of", 9, 1), ("course", 9, 1.25), ("well", 9, 2), ("this", 9, 2.25), ("is", 9, 2.5), ("great", 9, 3)],
    v6=[("it", 10, 0), ("walks", 10, .5), ("up", 10, 1), ("i'm", 10, 1.75), ("breathin", 10, 2), ("hard", 10, 3), ("reaches", 11, 0), ("in", 11, .75), ("a", 11, 1), ("bag", 11, 1.25), ("oh", 11, 2.5), ("god", 11, 3)],
    v7=[("pulls", 12, 0), ("it", 12, .5), ("out", 12, .75), ("slow", 12, 1.25), ("leans", 12, 2), ("in", 12, 2.5), ("close", 12, 3)],
    g1=[("baby", 13, 0), ("you", 13, 1.75), ("forgot", 13, 2), ("your", 13, 2.75), ("coat", 13, 3)])


def wsola(x, src, dst, n):
    """x read so that output sample dst[i] plays source sample src[i]"""
    W = int(.032 * SR); H = W // 4; S = int(.007 * SR); win = np.hanning(W); y = np.zeros(n + 2 * W); nm = np.zeros(n + 2 * W); px = np.pad(x, (W * 2, W * 3)); prev = None
    for o in range(0, n, H):
        c = int(np.interp(o, dst, src)) + 2 * W - W // 2
        if prev is not None:
            tgt = px[prev + H:prev + H + W]; a = px[c - S:c + S + W]
            if len(a) == 2 * S + W and len(tgt) == W and np.abs(tgt).max() > 1e-4:
                z = np.correlate(a, tgt, "valid"); e = np.sqrt(np.maximum(np.convolve(a * a, np.ones(W), "valid"), 1e-9)); c += int(np.argmax(z / e)) - S
        g = px[c:c + W]
        if len(g) < W: break
        y[o:o + W] += g * win; nm[o:o + W] += win; prev = c
    y = y / np.maximum(nm, .25); return y[W // 2:W // 2 + n]


def refine(x, t):
    """the moment the word really starts: the steepest rise near where it was heard"""
    h = int(.005 * SR); a, b = int((t - .09) * SR), int((t + .07) * SR); a = max(a, 0); e = np.array([np.sqrt(np.mean(x[i:i + 2 * h] ** 2) + 1e-9) for i in range(a, max(b, a + 3 * h), h)]); d = np.diff(np.log(e + .006)); return (a + (int(np.argmax(d)) + 1) * h) / SR if len(d) else t


def norm(w): return "".join(c for c in w.lower().replace("g ", " ") if c.isalpha() or c == "'").replace("ing", "in").strip("'")


def fit(line, x, words, maxs=1.45):
    """x: the take; words: [[text, start, end]...] as heard. returns the line on the grid, with the time it starts, and the placed words"""
    G = GRID[line]; M, j = [], 0; ws = [(norm(w), a, b) for w, a, b in words]
    for g, bar, bt in G:
        k = next((i for i in range(j, min(len(ws), j + 4)) if ws[i][0].startswith(g[:3]) or g.startswith(ws[i][0][:3] or "#")), None)
        if k is None: print("   missing", line, g, [w[0] for w in ws[j:j + 4]]); continue
        M.append((g, B(bar, bt), refine(x, ws[k][1]), ws[k][2])); j = k + 1
    t0 = M[0][1]; pre = .03; end = M[-1][1] + .62; n = int((end - t0 + pre) * SR); out = np.zeros(n + SR); P = []
    # phrases: split where he breathes, each phrase one continuous warp
    i = 0
    while i < len(M):
        j = i
        while j + 1 < len(M) and (M[j + 1][1] - M[j][1]) <= maxs * max(.09, M[j + 1][2] - M[j][2]) + .02: j += 1
        s = [M[k][2] for k in range(i, j + 1)]; d = [M[k][1] for k in range(i, j + 1)]
        room = (M[j + 1][1] if j + 1 < len(M) else end) - d[-1]; tail = min((M[j + 1][2] if j + 1 < len(M) else len(x) / SR) - s[-1], max(M[j][3] - s[-1] + .10, .16)); r = min(1.15, room / tail) if tail > 0 else 1
        s2 = [s[0] - pre] + s + [s[-1] + tail]; d2 = [d[0] - pre] + d + [d[-1] + tail * r]; a = d2[0]; m = int((d2[-1] - a) * SR)
        y = wsola(x, np.array(s2) * SR, (np.array(d2) - a) * SR, m); f1, f2 = int(.006 * SR), min(int(.05 * SR), m // 3); y[:f1] *= np.linspace(0, 1, f1); y[-f2:] *= np.linspace(1, 0, f2) ** 1.5; q = int((a - t0 + pre) * SR); q = max(q, 0); L = min(m, len(out) - q); out[q:q + L] += y[:L]
        for k in range(i, j + 1): P.append([M[k][0], round(M[k][1], 3), round(min(M[k][1] + (M[k][3] - M[k][2]) * 1.0, M[k + 1][1] if k + 1 < len(M) else 99), 3), round((M[k + 1][1] - M[k][1]) / max(.01, M[k + 1][2] - M[k][2]), 2) if k < j else 0])
        i = j + 1
    return out, t0 - pre, P
