#!/usr/bin/env python3
"""
The soundtrack of Mog, part 1 (Kai has thirty days to out-glow Rex before picture day): Kai's narration
(out/mog/vo.wav, from generate-mog-voice.py), an original score and every sound effect, synthesised with
numpy/scipy (no samples). Timed from src/mog/vo.json; the shot starts mirror src/mog/shots.tsx.

THE SCORE   A hyped groove for the intro, a choir swell for Rex in slow motion, a record stop on "small
            problem", a fanfare for the poster and a deflating horn for the before picture. A walking bass
            for the hallway, silence and a sad pad after the door. The night mirror is low and determined.
            The routine montage is a fast groove that dies in the cold shower. A rising strain to the
            tongue bite; a choir on "ascending"; a soft music box for the girl; a confident groove on day
            twenty. Then it goes wrong: a detuned music box and a drone under the uneasy mirror, the light
            flicking out over a reversed swell. Rex gets a tense pulse and a swaggering bass, the yearbook a
            ticking clock to a stamp. The vote rides the hype groove, and the last wink gets its own sting.
SOUNDS      hallway crowd, footsteps, the door bonk, dizzy chimes, phone shutters and laughs, a bathroom
            hum, water and an icy wind, teeth chattering, the bite (a ring in the ears), the kitchen, the
            light switch, the rivalry zap, the stamp, whooshes on the whips, pops on the vote.
THE MIX     the voice on top; the score ducked about 9 dB under it, the sounds about 3 dB; -14 LUFS
            integrated, true peak under -1 dBTP.

    python3 scripts/generate-mog-audio.py      # out/mog/mix.wav (48 kHz 24-bit) + public/mog/mix.mp3
"""

import importlib.util
import json
import os
import re
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)


def _load(name, file):
    spec = importlib.util.spec_from_file_location(name, os.path.join(HERE, file))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


la = _load("liftaudio", "generate-lift-audio.py")  # instruments
lv = _load("lavaaudio", "generate-lava-audio.py")  # heartbeat, groove, chimes, steps
da = _load("dareaudio", "generate-dare-audio.py")  # clank, water, paper, taps, hum, swells
g = la.g

SR = g.SR
VO = json.load(open(os.path.join(ROOT, "src", "mog", "vo.json")))
DUR = float(VO["duration"])
N = int(round(DUR * SR))
PAD = SR * 4
TARGET = -14.0

rng, ta, smooth = g.rng, g.ta, g.smooth
lp, hp, bp, peq, fade, pan2 = g.lp, g.hp, g.bp, g.peq, g.fade, g.pan2
place = lv.place


def bus():
    return np.zeros((N + PAD, 2))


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
    raise KeyError(f"{w} not in {s['text']}")


def start(i):
    return SENT[i]["s"]


def end(i):
    return SENT[i]["e"]


# shot starts (as in src/mog/shots.tsx)
SHOT = {
    "rex": at(0, "mog") - 0.05,
    "small": start(1) - 0.05,
    "poster": start(2) - 0.05,
    "before": at(2, "I") - 0.05,
    "door": start(3) - 0.05,
    "everyone": start(4) - 0.05,
    "tonight": start(5) - 0.05,
    "mew": at(6, "Mewing!") - 0.26,
    "skin": at(6, "Skincare!") - 0.03,
    "shower": at(6, "Cold") - 0.03,
    "cold": start(7) - 0.05,
    "tongue": start(8) - 0.05,
    "ascend": start(9) - 0.05,
    "girl": start(10) - 0.05,
    "purpose": at(10, "On") - 0.05,
    "recognize": start(11) - 0.05,
    "uneasy": start(12) - 0.05,
    "lighting": start(13) - 0.05,
    "noticed": start(14) - 0.05,
    "rex-talk": start(15) - 0.05,
    "yearbook": start(16) - 0.05,
    "chat": start(17) - 0.05,
    "optA": start(18) - 0.05,
    "optB": at(18, "Or") - 0.05,
    "final": start(19) - 0.05,
}
WHIPS = ["rex", "door", "ascend", "noticed", "optA", "optB"]
BONK = at(3, "door.") - 0.04
BIT = at(8, "bit") - 0.02
ASC = at(9, "ascending.") - 0.05
FLICK = at(13, "lighting.") - 0.05
NOTICED = at(14, "noticed.") - 0.08
STAMP = at(16, "before") - 0.05
TWITCH = start(6) - 0.5
WINK = DUR - 1.15
DAY_HITS = [start(5), SHOT["skin"], SHOT["shower"], start(8), start(9), start(10), start(11), start(12), start(14), at(15, "Picture"), start(16)]


# ============================================================================================ sounds


def record_stop(seed=0):
    """the groove grinding to a halt: a pitch dive and a scratch"""
    r = rng("rec", seed)
    t = ta(0.45)
    f = 220 * np.exp(-t / 0.12) + 30
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / 0.25) * 0.6
    x += bp(r.standard_normal(len(t)), 800, 4000, 2) * np.exp(-t / 0.08) * 0.5
    return fade(x * 0.5, 0.0, 0.08)


def horn(m, sec, seed=0, bend=0.0):
    """a soft brass note (saw through a lowpass, a little vibrato), optionally sagging in pitch"""
    t = ta(sec)
    f0 = 440 * 2 ** ((m - 69) / 12)
    f = f0 * (1 + 0.012 * np.sin(2 * np.pi * 5.5 * t) * smooth(0.1, 0.3, t)) * 2 ** (bend * t / sec / 12)
    ph = np.cumsum(f) / SR
    x = 2 * (ph % 1) - 1
    x = lp(x, 900 + 900 * np.exp(-t / 0.2), 2)
    return fade(x * 0.25, 0.03, 0.12)


def shutter(seed=0):
    r = rng("shut", seed)
    t = ta(0.12)
    x = hp(r.standard_normal(len(t)), 2500, 2) * (np.exp(-t / 0.008) + 0.6 * np.exp(-np.maximum(0, t - 0.05) / 0.008) * (t > 0.05))
    return fade(x * 0.35, 0.0, 0.02)


def chatter(sec, seed=0):
    """teeth chattering: quick little clicks"""
    out = np.zeros(int(sec * SR) + SR // 4)
    r = rng("chat", seed)
    for k, tt in enumerate(np.arange(0, sec, 1 / 17)):
        c = da.drop_tap(seed * 50 + k)
        c = hp(c, 1500, 2) * (0.6 + 0.4 * r.random())
        i = int((tt + 0.006 * r.standard_normal()) * SR)
        i = max(0, i)
        out[i:i + len(c)] += c[: len(out) - i]
    return out * 0.55


def wind(sec, seed=0):
    return la.noise_bed(sec, 300, 3000, seed, slope=0.5, wob=0.5, rate=0.6) * 0.8


def ring(sec, f=3200, seed=0):
    """a ring in the ears"""
    t = ta(sec)
    return fade(np.sin(2 * np.pi * f * t) * np.exp(-t / (sec * 0.45)) * 0.08, 0.01, 0.2)


def switch_click(seed=0):
    r = rng("sw", seed)
    t = ta(0.06)
    x = bp(r.standard_normal(len(t)), 1500, 7000, 2) * np.exp(-t / 0.004) + np.sin(2 * np.pi * 2200 * t) * np.exp(-t / 0.01) * 0.3
    return fade(x * 0.5, 0.0, 0.01)


def zap(sec, seed=0):
    r = rng("zap", seed)
    t = ta(sec)
    x = bp(r.standard_normal(len(t)), 1200, 8000, 2) * (0.4 + 0.6 * (np.sin(2 * np.pi * 37 * t) > 0))
    x += np.sign(np.sin(2 * np.pi * 110 * t)) * 0.15
    return fade(x * 0.22 * np.exp(-t / (sec * 0.6)), 0.01, 0.1)


def detuned_box(notes, t0, step, mus, seed=0, gain=0.3):
    """a music box slightly out of tune with itself"""
    for k, m in enumerate(notes):
        if m is None:
            continue
        place(mus, la.celesta(m, 1.6, seed + k) * gain, t0 + k * step, pan=-0.3)
        place(mus, la.celesta(m + 0.35, 1.6, seed + 50 + k) * gain * 0.6, t0 + k * step + 0.012, pan=0.3)


# ============================================================================================ score

Em = [(40, [64, 67, 71]), (36, [64, 67, 72]), (43, [62, 67, 71]), (38, [62, 66, 69])]
G = [(43, [62, 67, 71]), (40, [64, 67, 71]), (36, [64, 67, 72]), (38, [62, 66, 69])]
Dm = [(38, [62, 65, 69]), (34, [62, 65, 70]), (36, [60, 64, 67]), (33, [61, 64, 69])]
Bb = [(46, [62, 65, 70]), (41, [60, 65, 69]), (43, [62, 67, 70]), (45, [61, 64, 69])]


def score():
    mus = bus()
    # intro: a hyped groove; a boom on "mog"
    lv.groove(mus, 0.0, SHOT["small"] - 0.02, 100, Em, arp_div=2, drums=0.9, bassline=[0, 0, 7, 0], bright=1.0, gain=0.85, seed=10)
    place(mus, la.boom(1, 40, 0.9) * 1.0, at(0, "mog") - 0.02)
    # Rex in slow motion: a choir-like swell and a sparkle
    place(mus, la.pad_chord([55, 62, 67, 71, 74, 79], SHOT["small"] - SHOT["rex"] + 0.2, 2600, 11, att=0.25, rel=0.3) * 0.7, SHOT["rex"])
    place(mus, la.sparkle(2, 1.0) * 0.6, SHOT["rex"] + 0.3)
    # "small problem": the record stops
    place(mus, record_stop(3), SHOT["small"] - 0.05)
    place(mus, la.pad_chord([40, 47, 52], 1.3, 400, 12, att=0.2, rel=0.4) * 0.35, SHOT["small"] + 0.2)
    # the poster: a fanfare
    for k, m in enumerate([67, 71, 74, 79]):
        place(mus, horn(m, 1.4 - k * 0.15, 20 + k) * 0.8, SHOT["poster"] + 0.02 + k * 0.09)
    place(mus, la.pad_chord([43, 55, 59, 62, 67, 71], 1.6, 2800, 21, att=0.02, rel=0.5) * 0.6, SHOT["poster"])
    # the before picture: a horn that deflates
    for k, (m, d) in enumerate([(55, 0.32), (54, 0.32), (53, 0.32), (52, 0.9)]):
        place(mus, horn(m, d, 30 + k, bend=-1.0 if k == 3 else 0.0) * 1.0, SHOT["before"] + 0.15 + k * 0.33)
    # the hallway: a walking bass; silence on the bonk
    lv.groove(mus, SHOT["door"], BONK - 0.02, 104, G, arp_div=2, drums=0.5, bright=0.8, gain=0.7, seed=40)
    place(mus, la.boom(4, 36, 1.1) * 1.0, BONK)
    place(mus, la.pad_chord([40, 46, 52, 55], SHOT["tonight"] - SHOT["everyone"] + 0.4, 500, 41, att=0.4, rel=0.4) * 0.5, SHOT["everyone"])
    # tonight: low and determined; an odd reversed sting when he looks away
    place(mus, la.pad_chord([38, 45, 50, 53, 57], SHOT["mew"] - SHOT["tonight"] + 0.3, 700, 50, att=0.5, rel=0.3) * 0.65, SHOT["tonight"])
    place(mus, la.boom(5, 38, 0.8) * 0.9, at(5, "starts.") - 0.02)
    place(mus, da.reverse_swell(0.5, [61, 68, 73], 51) * 0.5, TWITCH - 0.35)
    # the routine montage: a fast groove that dies in the cold
    place(mus, la.riser(0.35, 300, 3000, 6) * 0.5, SHOT["mew"] - 0.3)
    lv.groove(mus, SHOT["mew"], SHOT["cold"], 118, G, arp_div=4, drums=1.1, bassline=[0, 0, 7, 0], bright=1.2, gain=0.95, seed=60)
    for k, nm in enumerate(["mew", "skin", "shower"]):
        place(mus, la.boom(60 + k, 43 + k * 2, 0.5) * 0.7, SHOT[nm])
    place(mus, record_stop(61), SHOT["cold"] - 0.05)
    place(mus, la.pad_chord([71, 76, 78, 83], SHOT["tongue"] - SHOT["cold"] + 0.2, 4000, 62, att=0.3, rel=0.3) * 0.25, SHOT["cold"] + 0.1)
    # day four: strain rises to the bite
    place(mus, la.riser(BIT - SHOT["tongue"], 200, 2500, 7) * 0.55, SHOT["tongue"])
    place(mus, la.boom(8, 36, 1.0) * 1.1, BIT)
    # day nine: a light groove; a choir on "ascending"
    lv.groove(mus, SHOT["ascend"], ASC - 0.05, 100, G, arp_div=2, drums=0.55, bright=0.95, gain=0.7, seed=80)
    place(mus, la.pad_chord([55, 62, 67, 71, 74, 79, 83], SHOT["girl"] - ASC + 0.4, 3200, 81, att=0.3, rel=0.6) * 0.8, ASC)
    place(mus, la.bell(79, 2.5, 82) * 0.5, ASC + 0.05)
    # day fourteen: soft, a music box, a chime on "on purpose"
    t = SHOT["girl"]
    for k, (root, tri) in enumerate([(41, [60, 65, 69]), (45, [60, 64, 69]), (38, [62, 65, 69]), (43, [62, 67, 71])]):
        place(mus, la.pad_chord([root] + tri, 1.0, 1500, 90 + k, att=0.2, rel=0.5) * 0.5, t + k * 0.95)
    da.music_box([72, 76, 79, 77, 76, 72, None, 74, 77], SHOT["girl"] + 0.2, 0.42, 91, 0.3, mus)
    place(mus, lv.chime([79, 84, 88], 0.08, 92) * 0.55, SHOT["purpose"] + 0.05)
    # day twenty: confident
    lv.groove(mus, SHOT["recognize"], SHOT["uneasy"] - 0.1, 100, Em, arp_div=4, drums=0.9, bassline=[0, 0, 7, 0], bright=1.1, gain=0.85, seed=100)
    # the uneasy mirror: everything drops; a drone, a detuned music box, a low hit on "ready"
    u0 = SHOT["uneasy"]
    place(mus, la.pad_chord([34, 41, 46, 49, 52], SHOT["lighting"] - u0 + 0.5, 450, 110, att=0.6, rel=0.4) * 0.8, u0)
    detuned_box([76, 72, 71, None, 67, 66, None, 64, 63], u0 + 0.3, 0.48, mus, 111, 0.28)
    place(mus, la.boom(9, 33, 1.0) * 0.8, at(12, "ready") - 0.03)
    # "probably the lighting": a shrug of a pluck, then the light goes and a reversed swell
    place(mus, la.pluck(67, 0.3, 0.9, 120) * 0.25, SHOT["lighting"] + 0.05)
    place(mus, la.pluck(72, 0.3, 0.9, 121) * 0.25, SHOT["lighting"] + 0.25)
    place(mus, da.reverse_swell(0.9, [34, 46, 53, 58], 122) * 0.8, FLICK - 0.45)
    place(mus, la.pad_chord([34, 40, 46, 49], SHOT["noticed"] - FLICK + 0.2, 380, 123, att=0.05, rel=0.2) * 0.7, FLICK + 0.4)
    # then Rex noticed: a tense pulse
    lv.groove(mus, SHOT["noticed"], SHOT["rex-talk"] - 0.05, 100, Dm, arp_div=4, drums=0.7, bassline=[0, 0, 0, 0], bright=0.7, gain=0.8, seed=130)
    place(mus, la.boom(10, 38, 0.8) * 1.0, NOTICED + 0.25)
    # Rex talks: a swaggering bass groove; a sparkle on the wink
    lv.groove(mus, SHOT["rex-talk"], SHOT["yearbook"] - 0.05, 92, Bb, arp_div=2, drums=0.8, bassline=[0, 0, 7, 5], bright=0.85, gain=0.8, seed=140)
    place(mus, la.sparkle(11, 0.6) * 0.6, at(15, "wins.") - 0.05)
    # the yearbook: a clock over a held chord, the stamp, a low echo on "forever"
    y0 = SHOT["yearbook"]
    place(mus, la.pad_chord([38, 45, 50, 53, 57], STAMP - y0 + 0.1, 900, 150, att=0.3, rel=0.2) * 0.6, y0)
    place(mus, la.riser(STAMP - at(16, "If"), 200, 3000, 12) * 0.5, at(16, "If"))
    place(mus, la.boom(13, 33, 1.3) * 1.2, STAMP)
    place(mus, la.pad_chord([33, 40, 45, 48], SHOT["chat"] - STAMP + 0.2, 400, 151, att=0.02, rel=0.5) * 0.7, STAMP + 0.02)
    place(mus, la.bell(57, 2.0, 152) * 0.35, at(16, "Forever.") - 0.02)
    # the vote: the hype groove back to the end; a tense heartbeat under A, plucks under B
    place(mus, la.riser(0.5, 300, 3000, 14) * 0.5, SHOT["chat"] - 0.45)
    lv.groove(mus, SHOT["chat"], SHOT["optA"], 100, Em, arp_div=2, drums=1.0, bassline=[0, 0, 7, 0], bright=1.1, gain=0.9, seed=160)
    lv.groove(mus, SHOT["optA"], SHOT["optB"] - 0.02, 100, Dm, arp_div=2, drums=0.5, bright=0.8, gain=0.75, seed=170)
    for k, tt in enumerate(np.arange(SHOT["optA"] + 0.2, SHOT["optB"], 0.6)):
        place(mus, lv.heartbeat(171 + k, 0.8), tt)
    for k, m in enumerate([62, 65, 69, 70, 69, 65, 62, 61, 62, 65, 69, 74]):
        place(mus, la.pluck(m, 0.25, 0.8, 180 + k) * 0.3, SHOT["optB"] + 0.1 + k * 0.2, pan=0.3 * np.sin(k))
    place(mus, la.pad_chord([38, 50, 53, 57], SHOT["final"] - SHOT["optB"] + 0.2, 900, 181, att=0.2, rel=0.3) * 0.45, SHOT["optB"])
    lv.groove(mus, SHOT["final"], DUR, 100, Em, arp_div=4, drums=1.0, bassline=[0, 0, 7, 0], bright=1.1, gain=0.85, seed=190)
    # the reflection winks: a reversed swell and a cold bell
    place(mus, da.reverse_swell(0.6, [64, 70, 75], 191) * 0.7, WINK - 0.6)
    place(mus, la.bell(82, 1.8, 192) * 0.4, WINK + 0.02)
    return mus


# ============================================================================================ the sounds


def sounds():
    sfx = bus()
    amb = bus()
    # hallway crowds
    for a, b in (("kai", "small"), ("door", "tonight"), ("girl", "purpose"), ("noticed", "yearbook")):
        ta_ = 0.0 if a == "kai" else SHOT[a]
        place(amb, la.crowd(SHOT[b] - ta_ + 0.3, 4 + len(a), cheer=0.0) * 0.3, ta_)
    place(amb, la.crowd(SHOT["optB"] - SHOT["optA"] + 0.2, 9, cheer=0.0) * 0.4, SHOT["optA"])
    place(amb, lv.steps(BONK - SHOT["door"], 2.6, 3) * 0.5, SHOT["door"])
    place(amb, lv.steps(SHOT["purpose"] - SHOT["girl"], 2.4, 4) * 0.4, SHOT["girl"])
    # bathrooms: a hum and a drip
    for a, b in (("tonight", "mew"), ("recognize", "noticed"), ("final", None)):
        tb = SHOT[b] if b else DUR
        place(amb, da.hum(tb - SHOT[a] + 0.3, 2), SHOT[a])
    for k in range(3):
        place(sfx, da.drip(3 + k) * 0.5, SHOT["uneasy"] + 0.8 + k * 1.3, pan=0.3)
    # whips
    for k, name in enumerate(WHIPS):
        place(sfx, la.whoosh(0.45, 400, 2600, 40 + k, 0.4) * 0.55, SHOT[name] - 0.22)
    # the poster: sparkles; the fly
    place(sfx, la.sparkle(5, 0.8) * 0.6, SHOT["poster"] + 0.2)
    t = ta(SHOT["door"] - SHOT["before"])
    buzz = np.sin(2 * np.pi * np.cumsum(210 + 30 * np.sin(2 * np.pi * 4.2 * t)) / SR)
    buzz = lp(np.sign(buzz) * 0.5 + buzz * 0.5, 1800, 2) * 0.05 * (0.6 + 0.4 * np.sin(2 * np.pi * 4.2 * t))
    place(sfx, fade(buzz, 0.1, 0.1), SHOT["before"], pan=0.2)
    # the door
    place(sfx, lv.thud(6) * 1.1, BONK)
    place(sfx, da.clank(7, 0.6), BONK + 0.01)
    place(sfx, lv.chime([84, 88, 91, 88, 84, 88], 0.09, 8) * 0.35, BONK + 0.25)
    place(sfx, lv.thud(9) * 0.6, BONK + 0.3)
    # everyone saw: shutters, laughs
    for k in range(7):
        place(sfx, shutter(10 + k), SHOT["everyone"] + 0.15 + k * 0.19 + 0.05 * np.sin(k), pan=0.5 * np.sin(k * 2.1))
    place(sfx, la.crowd(1.4, 11, cheer=1.0) * 0.35, SHOT["everyone"] + 0.2)
    # montage
    place(sfx, la.whoosh(0.3, 300, 2000, 12, 0.4) * 0.6, SHOT["mew"] - 0.1)
    place(sfx, la.sparkle(13, 0.5) * 0.6, SHOT["skin"] + 0.05)
    place(sfx, da.paper(14, 0.2), SHOT["skin"] + 0.1)
    place(sfx, da.water_run(SHOT["tongue"] - SHOT["shower"] - 0.1, 15) * 1.6, SHOT["shower"] + 0.2)
    place(amb, wind(SHOT["tongue"] - SHOT["cold"] + 0.2, 16) * 0.8, SHOT["cold"])
    place(sfx, chatter(SHOT["tongue"] - SHOT["cold"] - 0.3, 17), SHOT["cold"] + 0.15)
    # the bite
    place(sfx, lv.thud(18) * 0.8, BIT)
    place(sfx, ring(1.4, 3200, 19), BIT + 0.05)
    place(sfx, lv.chime([86, 89, 93], 0.07, 20) * 0.3, BIT + 0.2)
    # ascending
    place(sfx, la.sparkle(21, 1.0) * 0.6, ASC + 0.3)
    # the girl
    place(sfx, la.sparkle(22, 0.6) * 0.5, SHOT["purpose"] + 0.35)
    # day twenty: shine on the glass
    place(sfx, la.whoosh(0.6, 1500, 5000, 23, 0.3) * 0.35, SHOT["recognize"] + 0.4)
    place(sfx, la.sparkle(24, 0.8) * 0.6, at(11, "recognize") - 0.1)
    # the light switch flicking
    for k, dt in enumerate([0.0, 0.12, 0.2, 0.3, 0.36]):
        place(sfx, switch_click(25 + k) * (1.0 if k == 0 else 0.5), FLICK + dt)
    # the rivalry zap
    place(sfx, zap(0.9, 26), NOTICED + 0.25)
    # the yearbook: ticks, tallies, the stamp
    for k, tt in enumerate(np.arange(SHOT["yearbook"], STAMP, 0.5)):
        place(sfx, lv.clock_tick(30 + k) * 0.6, tt)
    for k in range(22):
        place(sfx, da.drop_tap(40 + k) * 0.25, at(16, "votes") + k * 0.1, pan=-0.3)
    place(sfx, lv.thud(62) * 1.2, STAMP)
    place(sfx, da.paper(63, 0.25, 1.2), STAMP + 0.02)
    # the vote
    place(sfx, la.pop(72, 64) * 0.6, SHOT["optA"] + 0.02)
    place(sfx, la.pop(76, 65) * 0.6, SHOT["optB"] + 0.02)
    place(sfx, la.whoosh(0.5, 400, 2400, 66, 0.4) * 0.5, SHOT["final"] - 0.2)
    place(sfx, la.pop(72, 67) * 0.6, SHOT["final"] + 0.25)
    place(sfx, la.pop(76, 68) * 0.6, SHOT["final"] + 0.55)
    place(sfx, la.ding(69) * 0.5, at(19, "A") - 0.1)
    # mayo lid
    place(sfx, da.paper(70, 0.1, 0.6), at(18, "mayonnaise?") - 0.05)
    # day counter pops
    for k, tt in enumerate(DAY_HITS):
        place(sfx, la.pop(79 + (k % 3) * 2, 200 + k) * 0.4, tt)
    return sfx, amb


# ============================================================================================ the mix


def vo_track():
    import soundfile as sf

    x, sr = sf.read(os.path.join(ROOT, "out", "mog", "vo.wav"), dtype="float64")
    if x.ndim == 2:
        x = x.mean(axis=1)
    assert sr == SR
    out = np.zeros(N + PAD)
    out[: min(len(x), len(out))] = x[: len(out)]
    out = peq(out, 160, 1.5, 0.8)
    out = peq(out, 3200, 2.5, 1.0)
    return out


def main():
    vo = vo_track()
    mus = score()
    sfx, amb = sounds()
    voice = pan2(vo, 0.0)
    d_mus = la.duck_env(vo, 9.0)
    d_sfx = la.duck_env(vo, 3.0)
    music = mus * d_mus[:, None]
    fx = (sfx + amb) * d_sfx[:, None]

    def lufs(x):
        return g.integrated(x[:N])

    lv_ = lufs(voice)
    lm = lufs(mus)
    lf = lufs(sfx + amb)
    music *= 10 ** ((lv_ - 4.5 - lm) / 20)
    fx *= 10 ** ((lv_ - 7.0 - lf) / 20)
    mix = (voice + music + fx)[:N]
    mix *= np.clip((DUR - np.arange(N) / SR) / 0.8, 0, 1)[:, None]
    gtot = 1.0
    for _ in range(3):
        k = 10 ** ((TARGET - g.integrated(mix)) / 20)
        gtot *= k
        mix = g.limit(mix * k)
    os.makedirs(os.path.join(ROOT, "out", "mog"), exist_ok=True)
    os.makedirs(os.path.join(ROOT, "public", "mog"), exist_ok=True)
    wav = os.path.join(ROOT, "out", "mog", "mix.wav")
    g.write_wav24(wav, mix)
    g.write_mp3(wav, os.path.join(ROOT, "public", "mog", "mix.mp3"))
    print(f"mix: {g.integrated(mix):.1f} LUFS, true peak {g.true_peak_db(mix):.1f} dBTP, {DUR:.2f} s")
    print(f"voice {lv_:.1f}, music {lm:.1f}, sounds {lf:.1f} (master gain {20 * np.log10(gtot):+.1f} dB)")


if __name__ == "__main__":
    sys.exit(main())
