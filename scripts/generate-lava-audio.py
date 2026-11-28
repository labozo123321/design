#!/usr/bin/env python3
"""
The soundtrack of Lava, part 1 ("POV: the floor is lava, your power-up is a bucket of water, and nobody
who falls comes back"): the narration (out/lava/vo.wav, from generate-lava-voice.py), an original score
and every sound effect, all synthesised with numpy/scipy (no samples). Timed from src/lava/vo.json (the
words) and src/lava/shots.tsx (the cuts).

THE SCORE   A cold open of drone, wind and a heartbeat, a sub hit on "no way out". Then a bouncy game
            lobby tune in C (120 BPM) for the spawn and the power-ups, deflating to a little falling
            motif on the bucket. An urgent A-minor groove (132 BPM) for the first rounds that stops dead
            when the jetpack's fuel runs out. Eerie stillness after the fall: a low drone, a beating high
            tone, a heartbeat; the portal's hum and its power-down into silence. Round three is a
            driving D-minor ostinato (140 BPM) with big drums and risers, dropping to one low note in the
            slow-motion slip, then a tense held chord with the clock tower ticking through the choice.
            The countdown is five clock strokes over a heartbeat and a riser; the freeze is a hit and a
            long ringing chord under the vote.
SOUNDS      spawn chimes, crates, rocket boots, the jetpack's roar and sputter, the hook's zip, a water
            slosh, the round sirens, the lava's roar and bubbles, the flood, footsteps and ladders, the
            fall and the lava splash, wind, the portal, thunder, the crowd's panic, the shove, the slip
            and the catch, the boots spluttering, cracking stone and falling debris, steam in the vision.
THE MIX     the voice on top; the score ducked about 9 dB under it, the sounds about 3 dB; -14 LUFS
            integrated, true peak under -1 dBTP.

    python3 scripts/generate-lava-audio.py      # out/lava/mix.wav (48 kHz 24-bit) + public/lava/mix.mp3
"""

import importlib.util
import json
import os
import re
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)

# Lift's soundtrack (its instruments, and through it the knock soundtrack's DSP toolkit)
_spec = importlib.util.spec_from_file_location("liftaudio", os.path.join(HERE, "generate-lift-audio.py"))
la = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(la)
g = la.g

SR = g.SR
VO = json.load(open(os.path.join(ROOT, "src", "lava", "vo.json")))
DUR = float(VO["duration"])
N = int(round(DUR * SR))
PAD = SR * 4
TARGET = -14.0

rng, ns, ta, midi, smooth = g.rng, g.ns, g.ta, g.midi, g.smooth
lp, hp, bp, peq, fade, norm, pan2 = g.lp, g.hp, g.bp, g.peq, g.fade, g.norm, g.pan2
pink, wander = g.pink, g.wander


def bus():
    return np.zeros((N + PAD, 2))


def place(b, x, t, gain=1.0, pan=0.0):
    x = np.asarray(x, float)
    if x.ndim == 1:
        x = pan2(x, pan)
    i = int(round(t * SR))
    s0 = max(0, -i)
    i = max(0, i)
    j = min(len(b), i + len(x) - s0)
    if j > i:
        b[i:j] += x[s0 : s0 + (j - i)] * gain


# ============================================================================================ timing
SENT = VO["sentences"]


def clean(w):
    return re.sub(r"[^a-z0-9'-]", "", w.lower())


def at(i, w=0):
    s = SENT[i]
    if isinstance(w, int):
        return s["words"][max(0, min(len(s["words"]) - 1, w))]["s"]
    for x in s["words"]:
        if clean(x["w"]) == clean(w):
            return x["s"]
    raise KeyError((i, w))


def end(i):
    return SENT[i]["e"]


LAST = len(SENT) - 1
COUNT_START = SENT[LAST - 1]["e"] + 0.1
COUNT_STEP = (SENT[LAST]["s"] - 0.15 - COUNT_START) / 5
VOTE_AT = SENT[LAST]["s"] - 0.15


def CD(n):
    return COUNT_START + (5 - n) * COUNT_STEP - 0.04


def shot_starts():
    src = open(os.path.join(ROOT, "src", "lava", "shots.tsx")).read()
    env = {"cut": lambda i, w=0, lead=0.1: at(i, w) - lead, "at": at, "CD": CD}
    out = {}
    for m in re.finditer(r'shot\("([^"]+)",\s*([^,]+(?:\([^)]*\))?)\s*,\s*\(', src):
        out[m.group(1)] = eval(m.group(2), env)
    return out


SHOT = shot_starts()
R1, R2, R3 = at(7, 0), at(8, 0), at(14, 0)
OUT = at(8, "out.")
DARK = at(13, 0)
SLIP = at(18, "slips.")
CRACK = at(20, 0)


def jp_hit():
    y0 = 13.6 + 0.6 * np.sin(OUT * 2.4)
    a, b, c = 4.9, -0.8, 5.8 - y0
    return OUT + (-b + np.sqrt(b * b - 4 * a * c)) / (2 * a)


HIT = jp_hit()

# ============================================================================================ sounds


def heartbeat(seed=0, gain=1.0):
    """Lub-dub: two low thumps."""
    out = np.zeros(ns(0.6))
    for dt, a in ((0.0, 1.0), (0.17, 0.65)):
        t = ta(0.35)
        f = 46 + 30 * np.exp(-t / 0.02)
        x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / 0.07) * a
        la.place_m(out, x, dt)
    return fade(lp(out, 220, 2) * 0.9 * gain, 0.0, 0.05)


def siren(sec, seed=0):
    """A round siren: a buzzy tone that winds up and wails."""
    t = ta(sec)
    f = 180 + 420 * (1 - np.exp(-t / 0.5)) + 40 * np.sin(2 * np.pi * 0.9 * t)
    x = g.polyblep_saw(f, rng("siren", seed)) + 0.6 * g.polyblep_saw(f * 1.5, rng("siren2", seed))
    x = bp(x, 300, 3200, 2)
    x *= smooth(0, 0.15, t) * np.clip((sec - t) / 0.4, 0, 1)
    return fade(np.tanh(1.5 * x) * 0.22, 0.02, 0.1)


def bubble(seed=0):
    r = rng("bub", seed)
    t = ta(0.25)
    f = 140 * (1 + 0.8 * np.exp(-t / 0.03)) * (0.8 + 0.4 * r.random())
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / 0.06)
    x += 0.2 * lp(r.standard_normal(len(t)), 900, 2) * np.exp(-t / 0.02)
    return fade(x * 0.45, 0.0, 0.03)


def lava_bed(sec, seed=0, amt=1.0):
    """The lava: a deep churning roar, crackle and the odd bubble."""
    r = rng("lavabed", seed)
    n = ns(sec)
    out = np.zeros((n, 2))
    for c in range(2):
        x = lp(pink(n, r, 0.9), 220, 2)
        x = x / (np.std(x) + 1e-9) * np.clip(0.7 + 0.4 * wander(n, 0.4, r), 0.2, 2)
        cr = bp(g.scatter(n, 35, r, 1.0), 600, 4000, 2)
        out[:, c] = x * 0.3 + 0.08 * cr / (np.std(cr) + 1e-9)
    for k in range(int(sec * 1.4)):
        b = bubble(seed * 100 + k)
        tt = r.uniform(0, max(0.01, sec - 0.3))
        i = int(tt * SR)
        j = min(n, i + len(b))
        out[i:j, k % 2] += b[: j - i] * 0.6
    return fade(out * amt, 0.3, 0.3)


def roar(sec, seed=0, f0=60):
    """The lava surging: a swelling low roar."""
    r = rng("roar", seed)
    n = ns(sec)
    t = np.arange(n) / SR
    x = lp(pink(n, r, 1.0), 300, 2)
    x = x / (np.std(x) + 1e-9)
    sub = np.sin(2 * np.pi * f0 * t + 2 * np.sin(2 * np.pi * 0.7 * t))
    e = np.sin(np.pi * np.clip(t / sec, 0, 1)) ** 0.8
    return fade((x * 0.35 + sub * 0.25) * e, 0.05, 0.2)


def jet(sec, seed=0, thrust=1.0):
    """A jetpack: hissing thrust and a low burble."""
    r = rng("jet", seed)
    n = ns(sec)
    t = np.arange(n) / SR
    hiss = bp(r.standard_normal(n), 900, 6000, 2)
    hiss = hiss / (np.std(hiss) + 1e-9)
    burble = lp(r.standard_normal(n), 180, 2)
    burble = burble / (np.std(burble) + 1e-9) * (0.7 + 0.3 * np.sin(2 * np.pi * 23 * t))
    return fade((hiss * 0.22 + burble * 0.35) * thrust, 0.05, 0.1)


def ignite(seed=0):
    r = rng("ignite", seed)
    t = ta(0.9)
    x = bp(r.standard_normal(len(t)), 300, 5000, 2) * np.exp(-t / 0.3) * smooth(0, 0.02, t)
    x += 0.6 * np.sin(2 * np.pi * np.cumsum(70 + 40 * np.exp(-t / 0.1)) / SR) * np.exp(-t / 0.25)
    return fade(x * 0.45, 0.0, 0.1)


def sputter(sec, seed=0):
    """The jetpack running dry: the thrust cutting in and out, coughs, then nothing."""
    r = rng("sputter", seed)
    n = ns(sec)
    t = np.arange(n) / SR
    base = jet(sec, seed)[:n]
    gate = (np.sin(2 * np.pi * (6 + 10 * t / sec) * t) > -0.2 + 0.9 * t / sec).astype(float)
    gate = lp(gate, 60, 1)
    x = base * gate * (1 - t / sec) ** 0.5
    for k in range(6):
        tt = r.uniform(0.2, sec - 0.1)
        c = la.pop(40 + int(r.integers(0, 8)), k) * 1.2
        i = int(tt * SR)
        j = min(n, i + len(c))
        x[i:j] += c[: j - i]
    return x


def zip_(seed=0):
    r = rng("zip", seed)
    t = ta(0.45)
    f = 500 * (1 + 5 * (t / 0.3))
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) * 0.4 + bp(r.standard_normal(len(t)), 2000, 8000, 2) * 0.4
    x *= np.exp(-((t - 0.15) ** 2) / 0.01)
    thunk = la.pop(45, seed) * 1.5
    out = np.zeros(len(t) + len(thunk))
    out[: len(t)] += x
    la.place_m(out, thunk, 0.3)
    return fade(out * 0.6, 0.0, 0.02)


def slosh(seed=0):
    r = rng("slosh", seed)
    t = ta(0.7)
    x = bp(r.standard_normal(len(t)), 300, 2500, 2) * (np.sin(np.pi * np.clip(t / 0.6, 0, 1)) ** 2)
    glug = np.sin(2 * np.pi * np.cumsum(220 + 120 * np.sin(2 * np.pi * 7 * t)) / SR) * np.exp(-t / 0.2) * 0.3
    return fade((x * 0.3 + glug) * 0.6, 0.01, 0.05)


def splash(seed=0):
    """Something heavy dropping into lava: a thick blorp, a hiss, a boom."""
    r = rng("splash", seed)
    t = ta(2.5)
    blorp = np.sin(2 * np.pi * np.cumsum(90 * (1 + np.exp(-t / 0.05))) / SR) * np.exp(-t / 0.25)
    hiss = hp(r.standard_normal(len(t)), 2500, 2) * np.exp(-t / 0.9) * smooth(0.02, 0.1, t)
    out = blorp * 0.8 + hiss * 0.2
    la.place_m(out, la.boom(seed, 45, 0.7)[: len(t)] * 0.8, 0.0)
    return fade(out * 0.8, 0.0, 0.3)


def fall_whistle(sec=1.2, seed=0):
    t = ta(sec)
    f = 1400 * (1 - 0.6 * t / sec)
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) * smooth(0, 0.2, t) * 0.25
    x += bp(rng("fallw", seed).standard_normal(len(t)), 600, 3000, 2) * 0.25 * t / sec
    return fade(x * 0.6, 0.02, 0.03)


def thunder(seed=0, sec=3.5):
    r = rng("thunder", seed)
    t = ta(sec)
    crack = hp(r.standard_normal(len(t)), 800, 2) * np.exp(-t / 0.06)
    rum = lp(pink(len(t), r, 1.0), 200, 2)
    rum = rum / (np.std(rum) + 1e-9) * np.exp(-t / 1.2) * smooth(0, 0.08, t)
    return fade(crack * 0.4 + rum * 0.5, 0.0, 0.4)


def hum(sec, f=110, seed=0, rise=0.0):
    t = ta(sec)
    ff = f * (1 + rise * t / sec)
    x = np.sin(2 * np.pi * np.cumsum(ff) / SR) + 0.5 * np.sin(2 * np.pi * np.cumsum(2 * ff) / SR) + 0.25 * np.sin(2 * np.pi * np.cumsum(3.01 * ff) / SR)
    x *= 0.7 + 0.3 * np.sin(2 * np.pi * 5.5 * t)
    return fade(x * 0.12, 0.2, 0.05)


def power_down(seed=0):
    t = ta(1.0)
    f = 440 * np.exp(-t / 0.25) + 30
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / 0.5) * 0.4
    clunk = la.boom(seed, 70, 0.12)
    x[: min(len(x), len(clunk))] += clunk[: len(x)] * 0.5
    return fade(x, 0.0, 0.1)


def clock_tick(seed=0, big=False):
    r = rng("ctick", seed)
    t = ta(0.4 if big else 0.12)
    x = bp(r.standard_normal(len(t)), 1800, 5000, 2) * np.exp(-t / (0.01 if big else 0.004))
    body = np.sin(2 * np.pi * 900 * t) * np.exp(-t / 0.03) * 0.5
    if big:
        body += np.sin(2 * np.pi * np.cumsum(60 + 50 * np.exp(-t / 0.03)) / SR) * np.exp(-t / 0.2) * 1.2
    return fade((x + body) * (0.5 if big else 0.25), 0.0, 0.02)


def crack_snd(seed=0):
    r = rng("crk", seed)
    t = ta(0.6)
    x = hp(g.scatter(len(t), 400, r, 1.0), 1500, 2) * np.exp(-t / 0.12)
    x += np.sin(2 * np.pi * np.cumsum(80 + 60 * np.exp(-t / 0.02)) / SR) * np.exp(-t / 0.15) * 0.6
    return fade(x * 0.6, 0.0, 0.05)


def debris(sec, seed=0):
    r = rng("debris", seed)
    n = ns(sec)
    x = bp(g.scatter(n, 25, r, 1.0), 400, 3000, 2)
    return fade(x / (np.std(x) + 1e-9) * 0.15, 0.02, 0.2)


def steps(sec, rate=6.0, seed=0, wood=False):
    out = np.zeros(ns(sec + 0.2))
    k = 0
    tt = 0.0
    while tt < sec:
        t = ta(0.08)
        x = bp(rng("step", seed, k).standard_normal(len(t)), 300 if wood else 600, 2500, 2) * np.exp(-t / 0.015)
        x += np.sin(2 * np.pi * (120 if wood else 90) * t) * np.exp(-t / 0.03) * 0.5
        la.place_m(out, x * 0.4, tt)
        tt += 1 / rate
        k += 1
    return out


def thud(seed=0):
    t = ta(0.3)
    x = np.sin(2 * np.pi * np.cumsum(70 + 60 * np.exp(-t / 0.02)) / SR) * np.exp(-t / 0.08)
    x += 0.3 * bp(rng("thud", seed).standard_normal(len(t)), 300, 1500, 2) * np.exp(-t / 0.02)
    return fade(x * 0.6, 0.0, 0.03)


def hiss(sec, seed=0):
    r = rng("hiss", seed)
    n = ns(sec)
    x = hp(r.standard_normal(n), 2500, 2)
    return fade(x / (np.std(x) + 1e-9) * 0.1, 0.1, 0.4)


def chime(notes, step=0.08, seed=0):
    out = np.zeros(ns(len(notes) * step + 1.6))
    for k, m in enumerate(notes):
        la.place_m(out, la.blip(m, seed + k) * 1.4, k * step)
        la.place_m(out, la.celesta(m, 0.8, seed + k) * 0.5, k * step)
    return out


# ============================================================================================ the score


def groove(mus, t0, t1, bpm, chords, arp_div=2, drums=1.0, bassline=None, bright=1.0, gain=1.0, seed=0):
    """A loop: plucked arpeggio, bass, kick/clap/hats; chords are (root midi, triad) per bar."""
    beat = 60.0 / bpm
    bar = beat * 4
    k = 0
    t = t0
    while t < t1 - 1e-6:
        root, tri = chords[k % len(chords)]
        # arpeggio
        steps_ = int(4 * arp_div)
        for s in range(steps_):
            ts = t + s * beat / arp_div
            if ts >= t1:
                break
            m = tri[s % len(tri)] + 12 * ((s // len(tri)) % 2)
            place(mus, la.pluck(m, beat / arp_div * 1.8, bright, seed + k * 31 + s) * 0.5 * gain, ts, pan=0.25 * np.sin(s))
        # bass
        bl = bassline or [0, 0, 0, 0]
        for b in range(4):
            ts = t + b * beat
            if ts >= t1:
                break
            place(mus, la.bass(root - 12 + bl[b % len(bl)], beat * 0.9, seed) * 0.6 * gain, ts)
            if drums > 0:
                if b % 2 == 0:
                    place(mus, la.kick(seed + k * 4 + b) * 0.7 * drums * gain, ts)
                else:
                    place(mus, la.snap_clap(seed + k * 4 + b) * 0.55 * drums * gain, ts)
                for h in range(2):
                    place(mus, la.hat(seed + k * 8 + b * 2 + h) * 0.6 * drums * gain, ts + h * beat / 2, pan=0.3)
        t += bar
        k += 1


def score():
    mus = bus()
    # ---- cold open: drone, wind, heartbeat; a sub hit on "out"
    place(mus, la.pad_chord([38, 45, 50], 3.6, 500, 1, att=0.8, rel=0.6) * 0.9, 0.0)
    for k, tt in enumerate(np.arange(0.15, 3.9, 0.82)):
        place(mus, heartbeat(k, 1.0), tt)
    place(mus, la.riser(2.4, 120, 2500, 3) * 1.2, at(0, "out.") - 2.4)
    place(mus, la.boom(5, 40, 0.9) * 1.1, at(0, "out."))
    # ---- the lobby: a bouncy C-major loop from the game start to the bucket
    t0 = SHOT["join-aerial"]
    place(mus, chime([72, 76, 79, 84], 0.09, 11) * 0.9, t0 + 0.05)
    C = [(48, [60, 64, 67]), (43, [59, 62, 67]), (45, [60, 64, 69]), (41, [60, 65, 69])]
    groove(mus, t0 + 0.4, at(5, "bucket") - 0.05, 120, C, arp_div=2, drums=0.9, bright=1.1, gain=0.9, seed=100)
    # the bucket: a little falling motif, then the laugh: the loop, staccato and cheeky
    for k, m in enumerate([67, 66, 65, 64]):
        place(mus, la.pluck(m, 0.5, 0.8, 300 + k) * 0.7, at(5, "bucket") + k * 0.22)
    place(mus, la.bass(36, 0.9, 1) * 0.6, at(5, "bucket") + 0.66)
    groove(mus, at(6, 0), R1 - 0.1, 120, C, arp_div=4, drums=1.0, bright=1.2, gain=0.8, seed=150)
    # ---- rounds one and two: urgent A minor, stops dead when the fuel runs out
    Am = [(45, [57, 60, 64]), (41, [57, 60, 65]), (48, [55, 60, 64]), (43, [55, 59, 62])]
    groove(mus, R1, OUT + 0.02, 132, Am, arp_div=4, drums=1.2, bassline=[0, 0, 12, 0], bright=1.3, gain=0.95, seed=200)
    place(mus, la.boom(7, 38, 0.5) * 0.8, OUT + 0.02)
    # ---- the eerie stretch: drone, a beating high tone, a heartbeat
    t = ta(DARK + 0.6 - (HIT + 0.3))
    beat_tone = (np.sin(2 * np.pi * 1760 * t) + np.sin(2 * np.pi * 1763.5 * t)) * 0.02 * smooth(0, 2, t)
    place(mus, beat_tone, HIT + 0.3)
    place(mus, la.pad_chord([33, 40, 45], DARK - HIT - 0.2, 420, 2, att=1.5, rel=1.0) * 1.0, HIT + 0.2)
    for k, tt in enumerate(np.arange(at(11, 0) - 0.2, DARK + 0.4, 0.95)):
        place(mus, heartbeat(20 + k, 0.9), tt)
    # ---- round three to the hang: driving D minor
    Dm = [(38, [62, 65, 69]), (34, [58, 62, 65]), (41, [60, 65, 69]), (36, [60, 64, 67])]
    groove(mus, R3, SLIP - 0.05, 140, Dm, arp_div=4, drums=1.3, bassline=[0, 0, 3, 0], bright=1.4, gain=1.0, seed=300)
    place(mus, la.pad_chord([50, 53, 57, 62], SLIP - R3, 900, 4, att=1.0, rel=0.4) * 0.8, R3)
    place(mus, la.riser(2.0, 200, 5000, 6), SHOT["tower-hero"] - 2.0)
    place(mus, la.boom(8, 42, 0.6), SHOT["tower-hero"])
    place(mus, la.riser(1.6, 200, 5000, 7), SLIP - 1.6)
    # the slip: everything drops to one low note
    place(mus, la.pad_chord([26, 38], 0.9, 300, 5, att=0.05, rel=0.6) * 1.2, SLIP)
    # the hang and the choice: a tense held chord, the clock ticking
    hang0 = SHOT["hang"]
    place(mus, la.pad_chord([38, 45, 50, 52], at(24, 0) - hang0, 700, 6, att=0.5, rel=0.8) * 0.9, hang0)
    for k, tt in enumerate(np.arange(hang0, at(24, 0), 0.5)):
        place(mus, clock_tick(k) * 0.9, tt)
    place(mus, la.boom(9, 40, 0.7) * 0.9, CRACK)
    for k, tt in enumerate(np.arange(SHOT["dilemma"], at(24, 0), 0.75)):
        place(mus, heartbeat(40 + k, 0.8), tt)
    # ---- five seconds: strokes, a heartbeat speeding up, a riser; the freeze
    for n in (5, 4, 3, 2, 1):
        place(mus, clock_tick(60 + n, big=True) * 1.2, CD(n) + 0.04)
        place(mus, la.boom(60 + n, 36, 0.35) * 0.6, CD(n) + 0.04)
    for k, tt in enumerate(np.arange(at(24, 0), VOTE_AT - 0.1, 0.42)):
        place(mus, heartbeat(80 + k, 1.0), tt)
    place(mus, la.riser(VOTE_AT - COUNT_START, 150, 6000, 8) * 1.3, COUNT_START)
    place(mus, la.boom(10, 34, 1.4) * 1.4, VOTE_AT)
    place(mus, la.pad_chord([38, 45, 51, 57, 62], DUR - VOTE_AT, 1100, 9, att=0.08, rel=1.5) * 1.1, VOTE_AT)
    place(mus, la.bell(86, 4.0, 3) * 0.5, VOTE_AT + 0.05)
    for k, tt in enumerate(np.arange(VOTE_AT + 1.0, DUR, 1.0)):
        place(mus, heartbeat(120 + k, 0.7), tt)
    return mus


# ============================================================================================ the sounds


def sounds():
    sfx = bus()
    amb = bus()
    # cold open: wind and the lava below
    place(amb, la.noise_bed(4.2, 150, 1500, 1, 0.7, 0.4, 0.3) * 0.25, 0.0)
    place(amb, lava_bed(4.2, 1, 0.8), 0.0)
    place(sfx, thunder(1) * 0.8, SHOT["co-wide"] + 0.65)
    place(sfx, la.whoosh(0.5, 300, 3000, 2, 0.8) * 1.2, SHOT["join-aerial"] - 0.45)
    # the lobby: the lava far off, spawns, crates
    place(amb, lava_bed(R1 - SHOT["join-aerial"], 2, 0.35), SHOT["join-aerial"])
    for i in range(20):
        ts = SHOT["join-spawn"] + 0.25 if i == 0 else 4.3 + ((i * 7) % 20) * 0.14
        place(sfx, la.blip(84 + (i * 5) % 12, i) * (1.2 if i == 0 else 0.45), ts, pan=0.4 * np.sin(i))
    place(sfx, chime([79, 84, 88], 0.06, 3) * 0.6, SHOT["join-spawn"] + 0.25)
    for i in range(20):
        place(sfx, la.pop(70 + (i * 3) % 10, i) * 0.35, SHOT["spawn-crowd"] + 0.3 + i * 0.05, pan=0.4 * np.cos(i))
    place(sfx, lava_bed(1.8, 3, 1.0), SHOT["rises"])
    place(sfx, roar(1.6, 3) * 0.8, SHOT["rises"] + 0.1)
    # power-ups
    place(sfx, ignite(1), SHOT["pu-boots"] + 0.1)
    place(sfx, jet(0.8, 1, 0.6), SHOT["pu-boots"] + 0.15)
    place(sfx, ignite(2) * 1.2, SHOT["pu-jet"] + 0.05)
    place(sfx, jet(0.9, 2, 0.9), SHOT["pu-jet"] + 0.1)
    place(sfx, zip_(1), SHOT["pu-hook"] + 0.12)
    place(sfx, la.sparkle(4, 0.4) * 0.6, SHOT["pu-bucket"] + 0.1)
    place(sfx, slosh(1), SHOT["pu-bucket"] + 0.45)
    place(sfx, la.crowd(2.0, 5, 0.6) * 0.5, SHOT["laugh"])
    place(sfx, jet(2.0, 3, 0.4), SHOT["laugh"])
    # round one
    place(sfx, siren(2.2, 1), R1 - 0.05)
    place(sfx, roar(3.8, 4) * 1.1, SHOT["r1-flood"] - 0.3)
    place(amb, lava_bed(HIT - R1, 4, 0.8), R1)
    place(sfx, steps(2.0, 7, 1), SHOT["r1-flood"])
    place(sfx, steps(2.2, 5, 2, wood=True) * 0.8, SHOT["r1-run"])
    # round two: the jetpack
    place(sfx, siren(2.2, 2), R2 - 0.05)
    place(sfx, roar(3.6, 5) * 1.1, R2 + 0.1)
    place(sfx, jet(OUT - SHOT["r2-show"] - 1.1, 4, 1.0), SHOT["r2-show"])
    place(sfx, la.whoosh(0.8, 400, 2500, 5, 0.5) * 1.3, SHOT["r2-show"] + 0.3)
    place(sfx, sputter(1.3, 1), OUT - 1.15)
    place(sfx, fall_whistle(HIT - OUT, 1), OUT + 0.05)
    place(sfx, splash(1) * 1.3, HIT)
    # the empty box; nobody comes back
    place(amb, la.noise_bed(DARK - HIT, 120, 900, 6, 0.8, 0.5, 0.2) * 0.35, HIT + 0.5)
    place(amb, lava_bed(R3 - HIT, 6, 0.5), HIT)
    # the portal: footsteps on the plank, its hum, its death
    place(sfx, steps(DARK - SHOT["run-portal"] - 0.1, 7, 3, wood=True), SHOT["run-portal"] + 0.05)
    place(sfx, hum(DARK - SHOT["run-portal"] + 0.05, 110, 1, 0.3), SHOT["run-portal"])
    place(sfx, power_down(1) * 1.2, DARK - 0.1)
    # round three
    place(sfx, siren(3.0, 3) * 1.2, R3 - 0.05)
    place(sfx, thunder(2) * 0.9, R3 + 0.3)
    place(sfx, roar(7.0, 6) * 1.3, R3 + 0.3)
    place(amb, lava_bed(DUR - R3, 7, 1.0), R3)
    place(sfx, steps(1.4, 5, 4, wood=True) * 0.8, SHOT["climb"])
    place(sfx, thunder(3), SHOT["tower-hero"] + 0.05)
    place(sfx, la.crowd(SLIP - SHOT["roof-top"], 6, 0.9) * 0.7, SHOT["roof-top"])
    # the shove; the slip; the catch; the hang
    place(sfx, thud(1), SHOT["shove"] + 0.55)
    place(sfx, la.whoosh(0.5, 300, 2000, 6, 0.4), SHOT["shove"] + 0.6)
    place(sfx, la.whoosh(1.0, 200, 1500, 7, 0.5) * 1.2, SLIP - 0.3)
    place(sfx, thud(2) * 1.3, SLIP + 0.75)
    place(sfx, la.creak(0.8, 120, 200, 3) * 0.8, SLIP + 0.85)
    place(sfx, jet(at(24, 0) - SHOT["hang"], 7, 0.25), SHOT["hang"])
    # the cracks
    for k in range(6):
        place(sfx, crack_snd(k) * (1.2 if k == 0 else 0.7), CRACK + k * 0.33)
    place(sfx, debris(2.2, 1), CRACK + 0.2)
    place(sfx, la.rumble(2.5, 8) * 1.2, CRACK)
    # the visions: steam, a chime
    place(sfx, hiss(1.7, 1) * 1.2, SHOT["visionA"] + 0.1)
    place(sfx, la.whoosh(0.9, 300, 2500, 9, 0.4), SHOT["visionA"])
    place(sfx, la.bell(81, 2.0, 5) * 0.4, SHOT["visionB"] + 0.3)
    # vision B: the bucket let go (a whoosh down), your hand closing on hers, the bucket landing far below
    place(sfx, la.whoosh(0.8, 200, 1800, 11, 0.4) * 0.6, SHOT["visionB"] + 0.35)
    place(sfx, thud(4) * 0.55, SHOT["visionB"] + 1.08)
    place(sfx, lp(splash(4), 1800, 2) * 0.5, SHOT["visionB"] + 1.21)
    # the countdown: cracks and debris on its beats
    place(sfx, crack_snd(9) * 0.9, CD(3) + 0.05)
    place(sfx, debris(0.9, 2), CD(3) + 0.1)
    return sfx, amb


# ============================================================================================ the mix


def vo_track():
    import soundfile as sf

    x, sr = sf.read(os.path.join(ROOT, "out", "lava", "vo.wav"), dtype="float64")
    if x.ndim == 2:
        x = x.mean(axis=1)
    assert sr == SR
    out = np.zeros(N + PAD)
    out[: min(len(x), len(out))] = x[: len(out)]
    out = peq(out, 180, 1.5, 0.8)
    out = peq(out, 3500, 2.0, 1.0)
    return out


def main():
    vo = vo_track()
    mus = score()
    sfx, amb = sounds()
    voice = pan2(vo, 0.0)
    d_mus = la.duck_env(vo, 9.0)
    d_sfx = la.duck_env(vo, 3.5)
    music = mus * d_mus[:, None]
    fx = (sfx + amb) * d_sfx[:, None]

    def lufs(x):
        return g.integrated(x[:N])

    lv = lufs(voice)
    lm = lufs(mus)
    lf = lufs(sfx + amb)
    # the score sits closer under the voice than in the explainers: the tension carries this one
    music *= 10 ** ((lv - 3.5 - lm) / 20)
    fx *= 10 ** ((lv - 5.5 - lf) / 20)
    mix = (voice + music + fx)[:N]
    mix *= np.clip((DUR - np.arange(N) / SR) / 0.6, 0, 1)[:, None]
    gtot = 1.0
    for _ in range(3):
        k = 10 ** ((TARGET - g.integrated(mix)) / 20)
        gtot *= k
        mix = g.limit(mix * k)
    os.makedirs(os.path.join(ROOT, "out", "lava"), exist_ok=True)
    os.makedirs(os.path.join(ROOT, "public", "lava"), exist_ok=True)
    wav = os.path.join(ROOT, "out", "lava", "mix.wav")
    g.write_wav24(wav, mix)
    g.write_mp3(wav, os.path.join(ROOT, "public", "lava", "mix.mp3"))
    g.write_wav24(os.path.join(ROOT, "out", "lava", "stem-music.wav"), np.clip(music[:N] * gtot, -1, 1))
    g.write_wav24(os.path.join(ROOT, "out", "lava", "stem-fx.wav"), np.clip(fx[:N] * gtot, -1, 1))
    print(f"mix: {g.integrated(mix):.1f} LUFS, true peak {g.true_peak_db(mix):.1f} dBTP, {DUR:.2f} s")
    print(f"voice {lv:.1f}, music {lm:.1f}, sounds {lf:.1f} (master gain {20 * np.log10(gtot):+.1f} dB)")


if __name__ == "__main__":
    sys.exit(main())
