#!/usr/bin/env python3
"""
The soundtrack of Dare, part 1 (sticky-note dares in your locker, signed with a yellow star): the
narration (out/dare/vo.wav, from generate-dare-voice.py), an original score and every sound effect,
synthesised with numpy/scipy (no samples). Timed from src/dare/vo.json; the shot starts below mirror
src/dare/shots.tsx.

THE SCORE   Day one is quiet and a little sad: a soft A-minor pad and a slow music-box figure. The hallway
            goes sour on "zombie". The first note opens with a shimmer and a bell; the dares get a light,
            bright groove in C (96 BPM) that grows through the montage to a full band on the stage, a
            riser through "week by week". Dare #29 turns it dark: a D-minor pulse and a heartbeat, a hit on
            the shove, a heroic major chord when you step in. Dare #30 is a ticking clock. The flipping
            notes climb to a swell on "one drawing"; the reveal is warm and slow in F, a bell on "Milo".
            The replay rewinds; last year is cold and bare (rain); the vote rides a hopeful groove.
SOUNDS      school crowd, a bathroom hum and drip, scissors, a 3 AM clock, the hallway, the locker clank,
            paper and pencil on every note, the faucet and splashes, the phone powering off, the bottle,
            the cafeteria, fries, the robot, laughs, clippers, a crowd cheering, the shove (lockers),
            stomp, notes landing and flipping, the rewind, rain, the empty locker's creak, the vote pops.
THE MIX     the voice on top; the score ducked about 9 dB under it, the sounds about 3 dB; -14 LUFS
            integrated, true peak under -1 dBTP.

    python3 scripts/generate-dare-audio.py      # out/dare/mix.wav (48 kHz 24-bit) + public/dare/mix.mp3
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
g = la.g

SR = g.SR
VO = json.load(open(os.path.join(ROOT, "src", "dare", "vo.json")))
DUR = float(VO["duration"])
N = int(round(DUR * SR))
PAD = SR * 4
TARGET = -14.0

rng, ns, ta, smooth = g.rng, g.ns, g.ta, g.smooth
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


# shot starts (as in src/dare/shots.tsx)
SHOT = {
    "stall": at(0, "bathroom"),
    "kitchen": start(2),
    "mirror-skin": at(2, "skin") - 0.1,
    "mirror-bags": at(2, "And") - 0.05,
    "awake": at(2, "You") - 0.05,
    "zombie": start(3),
    "locker": start(4),
    "note1": start(5),
    "who": start(6),
    "star": at(6, "Just") - 0.05,
    "wash": start(7),
    "phone": start(8),
    "water": at(8, "three,") - 0.08,
    "sayhi": at(8, "four,") - 0.08,
    "lunch": start(9),
    "fries": at(9, "Extra") - 0.06,
    "scan": start(10),
    "jules": at(10, "You") - 0.06,
    "dev": at(10, "and") - 0.06,
    "funny": start(11),
    "barber": start(12),
    "straight": at(12, "fifteen,") - 0.08,
    "stage": at(12, "twenty,") - 0.08,
    "timelapse": start(13),
    "notes": start(14),
    "finish": at(14, "Finish") - 0.06,
    "note29": start(15),
    "shove": start(16),
    "stepin": at(16, "you") - 0.06,
    "note30": start(17),
    "floor": start(18),
    "drawing": start(19),
    "its-you": start(20),
    "signed": start(21),
    "milo": start(22),
    "nextstall": at(22, "He") - 0.06,
    "replay": start(23),
    "lastyear": start(24),
    "empty": at(24, "Nobody") - 0.06,
    "choice": start(25),
}
WHIPS = ["kitchen", "zombie", "who", "water", "lunch", "scan", "funny", "barber", "stage", "shove"]
VOTE_AT = at(25, "Do") - 0.1
DARE_HITS = [at(5, 0), at(8, 0), at(8, "three,"), at(8, "four,"), at(10, 0), at(12, 0), at(12, "fifteen,"), at(12, "twenty,"), at(15, 0), at(17, 0)]


def flip_times():
    t0 = at(18, "turn")
    out = []
    for order in range(30):
        out.append(t0 + order * 0.32 if order < 3 else t0 + 0.96 + ((order - 3) / 26) ** 0.85 * 1.55)
    return out


# ============================================================================================ sounds


def clank(seed=0, big=1.0):
    """a metal locker door: inharmonic ring and a latch click"""
    r = rng("clank", seed)
    t = ta(1.0)
    x = np.zeros(len(t))
    for f, a, tau in ((420, 1.0, 0.18), (1013, 0.7, 0.12), (1547, 0.5, 0.09), (2290, 0.35, 0.06), (190, 0.8, 0.25)):
        x += np.sin(2 * np.pi * f * (1 + 0.01 * r.standard_normal()) * t) * np.exp(-t / tau) * a
    x += bp(r.standard_normal(len(t)), 1500, 6000, 2) * np.exp(-t / 0.01) * 1.5
    return fade(x * 0.35 * big, 0.0, 0.2)


def snip(seed=0):
    r = rng("snip", seed)
    t = ta(0.12)
    x = hp(r.standard_normal(len(t)), 3500, 2) * np.exp(-t / 0.006)
    x += np.sin(2 * np.pi * 4200 * t) * np.exp(-t / 0.02) * 0.3
    return fade(x * 0.5, 0.0, 0.02)


def scribble(sec, seed=0):
    """pencil on paper"""
    r = rng("scrib", seed)
    t = ta(sec)
    x = bp(r.standard_normal(len(t)), 1200, 6000, 2)
    env = 0.4 + 0.6 * np.abs(np.sin(2 * np.pi * (7 + 2 * r.random()) * t + r.random() * 3)) ** 2
    return fade(x * env * 0.18, 0.03, 0.08)


def paper(seed=0, sec=0.18, amt=1.0):
    r = rng("paper", seed)
    t = ta(sec)
    x = bp(r.standard_normal(len(t)), 700, 5000, 2) * np.exp(-t / (sec * 0.35)) * smooth(0.0, 0.01, t)
    return fade(x * 0.4 * amt, 0.0, 0.03)


def drop_tap(seed=0):
    r = rng("tap", seed)
    t = ta(0.15)
    x = lp(r.standard_normal(len(t)), 1800, 2) * np.exp(-t / 0.02)
    return fade(x * 0.5, 0.0, 0.03)


def water_run(sec, seed=0):
    r = rng("water", seed)
    t = ta(sec)
    x = bp(r.standard_normal(len(t)), 600, 7000, 2) * (0.7 + 0.3 * np.sin(2 * np.pi * 9 * t + r.random()))
    return fade(x * 0.12, 0.05, 0.15)


def splash_s(seed=0):
    r = rng("spl", seed)
    t = ta(0.9)
    x = bp(r.standard_normal(len(t)), 400, 6000, 2) * np.exp(-t / 0.18) * smooth(0.0, 0.015, t)
    out = x * 0.6
    for k in range(10):
        dt = r.random() * 0.6
        tt = ta(0.08)
        f0 = 900 + r.random() * 1600
        d = np.sin(2 * np.pi * np.cumsum(f0 * (1 + 1.5 * tt / 0.08)) / SR) * np.exp(-tt / 0.02) * 0.25
        la.place_m(out, d, dt)
    return fade(out, 0.0, 0.2)


def power_down(seed=0):
    t = ta(0.5)
    f = 900 * np.exp(-t / 0.15) + 120
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / 0.2)
    return fade(x * 0.35, 0.0, 0.1)


def clippers(sec, seed=0):
    r = rng("clip", seed)
    t = ta(sec)
    ph = 2 * np.pi * 118 * t
    x = np.sign(np.sin(ph)) * 0.4 + np.sin(2 * ph) * 0.3
    x = lp(x, 2500, 2) + hp(r.standard_normal(len(t)), 3000, 2) * 0.15
    x *= 0.8 + 0.2 * np.sin(2 * np.pi * 3.0 * t)
    return fade(x * 0.18, 0.04, 0.08)


def servo(seed=0):
    t = ta(0.35)
    f = 500 + 500 * np.minimum(1, t / 0.25)
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) * 0.4 + np.sin(2 * np.pi * np.cumsum(f * 2.01) / SR) * 0.2
    return fade(x * 0.15, 0.02, 0.06)


def drip(seed=0):
    t = ta(0.25)
    f = 700 + 1200 * np.exp(-t / 0.02)
    return fade(np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / 0.05) * 0.25, 0.0, 0.05)


def hum(sec, seed=0):
    t = ta(sec)
    x = np.sin(2 * np.pi * 120 * t) * 0.5 + np.sin(2 * np.pi * 240 * t) * 0.25 + np.sin(2 * np.pi * 360 * t) * 0.08
    return fade(x * 0.03, 0.3, 0.3)


def rain(sec, seed=0):
    return la.noise_bed(sec, 900, 9000, seed, slope=0.3, wob=0.15, rate=0.3) * 0.7


def creak(seed=0):
    return la.creak(0.7, 160, 300, seed) * 0.6


def rewind(sec, seed=0):
    """tape rewinding: a fast chattering sweep"""
    r = rng("rew", seed)
    t = ta(sec)
    f = 600 + 1800 * t / sec
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) * (0.5 + 0.5 * np.sign(np.sin(2 * np.pi * 28 * t))) * 0.2
    x += bp(r.standard_normal(len(t)), 1500, 6000, 2) * 0.15
    return fade(x * 0.5, 0.05, 0.1)


def reverse_swell(sec, notes, seed=0):
    x = la.pad_chord(notes, sec, 1600, seed, att=0.01, rel=0.2)
    x = x[::-1] if x.ndim == 1 else x[::-1, :]
    t = ta(len(x) / SR)
    env = (t / t[-1]) ** 2
    return x * (env[:, None] if x.ndim == 2 else env)


def music_box(notes, t0, step, seed=0, gain=0.4, mus=None):
    for k, m in enumerate(notes):
        if m is None:
            continue
        place(mus, la.celesta(m, 1.4, seed + k) * gain, t0 + k * step, pan=0.25 * np.sin(k))


# ============================================================================================ score

Am = [(45, [57, 60, 64]), (41, [57, 60, 65]), (48, [55, 60, 64]), (43, [55, 59, 62])]
C = [(48, [60, 64, 67]), (45, [60, 64, 69]), (41, [60, 65, 69]), (43, [59, 62, 67])]
Dm = [(38, [62, 65, 69]), (34, [62, 65, 70]), (36, [60, 64, 67]), (33, [61, 64, 69])]
Fm = [(41, [57, 60, 65]), (36, [55, 60, 64]), (45, [57, 60, 64]), (43, [55, 59, 62])]


def score():
    mus = bus()
    # day one: a soft pad and a lonely music box (A minor)
    t = 0.0
    k = 0
    while t < SHOT["zombie"] - 0.2:
        root, tri = Am[k % 4]
        place(mus, la.pad_chord([root, root + 7] + tri, 3.4, 700, 10 + k, att=0.8, rel=1.0) * 0.55, t)
        t += 3.2
        k += 1
    mb = [76, 72, 69, 72, 74, 71, 67, None, 72, 69, 64, 69, 71, 67, 62, None]
    music_box(mb * 3, 0.4, 0.62, 20, 0.33, mus)
    place(mus, la.boom(1, 46, 0.6) * 0.6, SHOT["stall"] - 0.02)
    # the hallway: sour, then a low hit on "zombie"
    z0 = SHOT["zombie"]
    place(mus, la.pad_chord([40, 47, 52, 55, 58], SHOT["locker"] - z0 + 0.3, 500, 30, att=0.3, rel=0.4) * 0.7, z0)
    place(mus, la.boom(2, 40, 0.9) * 1.0, at(3, "zombie") - 0.02)
    place(mus, la.pad_chord([37, 44, 49, 52], 1.5, 400, 31, att=0.01, rel=0.8) * 0.6, at(3, "zombie"))
    # the locker: a shimmer, a bell, the note
    place(mus, la.riser(0.9, 400, 4000, 3) * 0.5, at(4, "locker") - 0.6)
    place(mus, la.sparkle(4, 1.2) * 0.8, at(4, "sticky") - 0.1)
    place(mus, lv.chime([76, 79, 84, 88], 0.09, 5) * 0.6, at(4, "sticky") - 0.05)
    place(mus, la.pad_chord([48, 55, 60, 64, 67], SHOT["note1"] - SHOT["locker"] + 0.6, 1300, 32, att=0.6, rel=0.6) * 0.6, SHOT["locker"] + 0.5)
    # the dares: a light, bright groove in C, growing
    d0 = SHOT["note1"]
    lv.groove(mus, d0, SHOT["phone"] - 0.05, 96, C, arp_div=2, drums=0.0, bright=0.9, gain=0.7, seed=40)
    lv.groove(mus, SHOT["phone"], SHOT["barber"] - 0.05, 96, C, arp_div=2, drums=0.6, bright=1.0, gain=0.75, seed=50)
    lv.groove(mus, SHOT["barber"], SHOT["stage"] - 0.05, 96, C, arp_div=4, drums=0.85, bright=1.05, gain=0.8, seed=60)
    lv.groove(mus, SHOT["stage"], SHOT["timelapse"] + 0.05, 96, C, arp_div=4, drums=1.1, bassline=[0, 0, 7, 0], bright=1.2, gain=0.95, seed=70)
    place(mus, la.boom(5, 44, 0.7) * 0.7, at(12, "everyone.") - 0.03)
    place(mus, la.pad_chord([48, 55, 60, 64, 67, 72], 1.8, 2200, 71, att=0.05, rel=0.8) * 0.6, at(12, "everyone."))
    # week by week: a riser and a whoosh per step, a bright chord on "disappears"
    tl = SHOT["timelapse"]
    place(mus, la.riser(SHOT["notes"] - tl - 0.3, 300, 6000, 6) * 0.7, tl)
    place(mus, la.pad_chord([48, 55, 64, 67, 72, 76], SHOT["notes"] - at(13, "disappears.") + 0.4, 2500, 72, att=0.02, rel=0.6) * 0.7, at(13, "disappears.") + 0.05)
    # every note ends the same way: lighter groove, then mystery on "who I am"
    lv.groove(mus, SHOT["notes"], at(14, "who") - 0.05, 96, C, arp_div=2, drums=0.4, bright=0.9, gain=0.7, seed=80)
    place(mus, la.pad_chord([44, 51, 56, 60, 63], SHOT["note29"] - at(14, "who") + 0.3, 700, 81, att=0.2, rel=0.5) * 0.7, at(14, "who") - 0.05)
    place(mus, la.bell(80, 2.5, 82) * 0.4, at(14, "who"))
    # dare #29: dark pulse, heartbeat, the shove
    s0 = SHOT["note29"]
    place(mus, la.boom(7, 38, 0.9) * 0.9, s0 - 0.02)
    lv.groove(mus, s0 + 0.05, SHOT["stepin"] - 0.05, 100, Dm, arp_div=4, drums=0.7, bassline=[0, 0, 0, 0], bright=0.7, gain=0.8, seed=90)
    for k, tt in enumerate(np.arange(SHOT["shove"], SHOT["stepin"], 0.55)):
        place(mus, lv.heartbeat(40 + k, 0.9), tt)
    place(mus, la.boom(8, 40, 0.8) * 1.1, at(16, "shove") + 0.05)
    # you step in: heroic major
    si = SHOT["stepin"]
    place(mus, la.boom(9, 44, 0.9) * 1.1, si + 0.08)
    place(mus, la.pad_chord([38, 45, 50, 54, 57, 62, 66], SHOT["note30"] - si + 0.6, 2400, 91, att=0.03, rel=0.7) * 0.85, si + 0.08)
    place(mus, lv.chime([74, 78, 81, 86], 0.07, 92) * 0.6, si + 0.1)
    # dare #30: a ticking clock under a held chord
    n30 = SHOT["note30"]
    place(mus, la.pad_chord([41, 48, 53, 56, 60], SHOT["floor"] - n30 + 0.4, 800, 93, att=0.3, rel=0.5) * 0.6, n30)
    for k, tt in enumerate(np.arange(n30, SHOT["floor"], 0.5)):
        place(mus, lv.clock_tick(94 + k) * 0.8, tt)
    # the floor: plucks climbing with the flips, a swell to the drawing
    fl = SHOT["floor"]
    place(mus, la.pad_chord([41, 48, 53, 57, 60], SHOT["drawing"] - fl + 0.2, 900, 95, att=0.6, rel=0.3) * 0.55, fl)
    for k, tt in enumerate(flip_times()):
        place(mus, la.pluck(60 + [0, 4, 7, 12, 16, 19, 24][k % 7] + (k // 7) * 0, 0.4, 0.9, 100 + k) * 0.22, tt)
    place(mus, reverse_swell(1.6, [53, 60, 65, 69, 72], 96) * 0.8, at(19, "drawing.") - 1.6)
    # the reveal: warm and slow in F; a bell on "Milo"
    rv = at(19, "drawing.")
    place(mus, la.boom(10, 41, 1.0) * 0.9, rv)
    t = rv
    k = 0
    while t < SHOT["replay"] - 0.1:
        root, tri = Fm[k % 4]
        place(mus, la.pad_chord([root, root + 12] + tri, 2.8, 1500, 110 + k, att=0.2, rel=0.8) * 0.6, t)
        t += 2.6
        k += 1
    theme = [72, 69, 65, 67, 69, None, 72, 74, 72, 69, 67, None, 65, 67, 69, 72, 69, None, 67, 65]
    music_box(theme, rv + 0.6, 0.5, 120, 0.3, mus)
    place(mus, la.bell(77, 3.5, 121) * 0.55, at(21, "Milo."))
    place(mus, la.boom(11, 41, 1.2) * 0.8, at(21, "Milo.") - 0.02)
    place(mus, la.sparkle(12, 1.0) * 0.6, at(21, "star.") - 0.1)
    # the replay: rewinding, ticks on each cut
    rp = SHOT["replay"]
    place(mus, la.pad_chord([41, 48, 53, 57, 64], SHOT["lastyear"] - rp + 0.3, 1100, 130, att=0.1, rel=0.4) * 0.5, rp)
    # last year: cold and bare
    ly = SHOT["lastyear"]
    place(mus, la.pad_chord([33, 40, 45, 48, 52], SHOT["choice"] - ly + 0.4, 450, 140, att=0.4, rel=0.6) * 0.7, ly)
    music_box([69, None, 64, None, 65, 64, None, 60, None, 62], ly + 0.3, 0.42, 141, 0.28, mus)
    # the choice: hopeful groove to the end
    ch = SHOT["choice"]
    place(mus, la.riser(0.8, 300, 3000, 13) * 0.4, ch - 0.8)
    lv.groove(mus, ch, DUR, 90, [(41, [57, 60, 65]), (48, [60, 64, 67]), (45, [57, 60, 64]), (43, [55, 59, 62])], arp_div=2, drums=0.75, bright=1.0, gain=0.85, seed=150)
    t = ch
    k = 0
    while t < DUR:
        root, tri = [(41, [57, 60, 65]), (48, [60, 64, 67]), (45, [57, 60, 64]), (43, [55, 59, 62])][k % 4]
        place(mus, la.pad_chord([root + 12] + tri, 2.9, 1300, 160 + k, att=0.3, rel=0.6) * 0.45, t)
        t += 60 / 90 * 4
        k += 1
    place(mus, la.bell(81, 3.0, 25) * 0.4, VOTE_AT + 0.05)
    return mus


# ============================================================================================ the sounds


def sounds():
    sfx = bus()
    amb = bus()
    # ambience
    place(amb, la.crowd(SHOT["stall"] + 0.3, 1, cheer=0.0) * 0.45, 0.0)
    place(amb, hum(SHOT["kitchen"] - SHOT["stall"] + 0.3, 2), SHOT["stall"])
    for k in range(3):
        place(sfx, drip(3 + k) * 0.6, SHOT["stall"] + 0.6 + k * 1.1, pan=0.3)
    for a, b in (("zombie", "locker"), ("who", "star"), ("water", "lunch"), ("straight", "stage"), ("shove", "note30"), ("milo", "nextstall"), ("choice", None)):
        ta_ = SHOT[a]
        tb = SHOT[b] if b else DUR
        place(amb, la.crowd(tb - ta_ + 0.3, 4 + len(a), cheer=0.0) * 0.3, ta_)
    place(amb, la.crowd(SHOT["barber"] - SHOT["lunch"] + 0.2, 7, cheer=0.0) * 0.35, SHOT["lunch"])
    place(amb, lv.steps(SHOT["locker"] - SHOT["zombie"], 2.6, 3) * 0.45, SHOT["zombie"])
    for k, tt in enumerate(np.arange(SHOT["awake"], SHOT["zombie"], 0.5)):
        place(sfx, lv.clock_tick(10 + k) * 0.5, tt)
    place(amb, rain(SHOT["choice"] - SHOT["lastyear"] + 0.4, 5), SHOT["lastyear"])
    # whip cuts
    for k, name in enumerate(WHIPS):
        place(sfx, la.whoosh(0.45, 400, 2600, 40 + k, 0.4) * 0.55, SHOT[name] - 0.22)
    # scissors
    for k, tt in enumerate(np.arange(SHOT["kitchen"] + 0.1, SHOT["mirror-skin"] - 0.1, 0.22)):
        place(sfx, snip(k) * (0.8 + 0.2 * np.sin(k)), tt, pan=0.15)
    # the locker, the note
    place(sfx, clank(1), at(4, "locker") - 0.02)
    place(sfx, paper(2, 0.3), at(4, "sticky") - 0.05)
    for key, segs in (
        ("note1", [(at(5, 0) - 0.05, at(5, "one.") + 0.25), (at(5, "Wash") - 0.05, at(5, "face.") + 0.3), (at(5, "Morning") - 0.05, at(5, "night.") + 0.3)]),
        ("finish", [(at(14, "Finish") - 0.05, at(14, "thirty,") + 0.3), (at(14, "and") - 0.1, at(14, "out") + 0.25), (at(14, "who") - 0.05, at(14, "am.") + 0.2)]),
        ("note29", [(at(15, 0) - 0.05, at(15, "twenty-nine.") + 0.35), (at(15, "Stand") - 0.05, at(15, "up") + 0.15), (at(15, "for") - 0.05, at(15, "someone.") + 0.3)]),
        ("note30", [(at(17, 0) - 0.05, at(17, "thirty.") + 0.35), (at(17, "Flip") - 0.05, at(17, "notes") + 0.1), (at(17, "notes") + 0.1, at(17, "over.") + 0.3)]),
    ):
        for j, (a, b) in enumerate(segs):
            place(sfx, scribble(max(0.15, b - a), hash(key) + j), a, pan=0.1)
    place(sfx, la.sparkle(6, 0.8) * 0.6, at(6, "yellow") - 0.05)
    place(sfx, paper(7, 0.2), SHOT["who"] + 0.1)
    # the wash
    tw = at(7, "You")
    place(sfx, water_run(end(7) - tw + 0.3, 8), tw)
    place(sfx, splash_s(9), tw + 0.55)
    place(sfx, splash_s(10) * 0.8, tw + 1.1)
    # the phone, the bottle, the soda
    place(sfx, la.blip(79, 11) * 0.4, SHOT["phone"] + 0.2)
    place(sfx, power_down(12), at(8, "eleven.") + 0.3)
    place(sfx, la.pop(74, 13) * 0.7, at(8, "water,"))
    place(sfx, la.sparkle(14, 0.6) * 0.5, at(8, "water,") + 0.1)
    place(sfx, la.blip(52, 15) * 0.6, at(8, "soda.") - 0.02)
    place(sfx, la.whoosh(0.4, 800, 300, 16, 0.4) * 0.5, at(8, "soda.") + 0.02)
    # rushing past
    for k in range(4):
        place(sfx, la.whoosh(0.35, 300, 1800, 17 + k, 0.4) * 0.5, SHOT["sayhi"] + 0.2 + k * 0.5, pan=(-1) ** k * 0.5)
    # lunch: fries
    for k in range(18):
        place(sfx, drop_tap(20 + k) * 0.5, SHOT["fries"] + k * 0.033, pan=0.2 * np.sin(k))
    place(sfx, la.sparkle(21, 0.6) * 0.5, SHOT["fries"] + 0.4)
    # the robot
    for k, tt in enumerate(np.arange(SHOT["dev"] + 0.1, SHOT["funny"], 0.52)):
        place(sfx, servo(30 + k), tt, pan=-0.3)
    # laughs: a little table cheer
    place(sfx, la.crowd(1.3, 31, cheer=1.0) * 0.25, at(11, "funny?") + 0.25)
    # clippers, the reveal
    place(sfx, clippers(at(12, "haircut.") - SHOT["barber"] + 0.05, 32), SHOT["barber"])
    place(sfx, la.sparkle(33, 1.0) * 0.8, at(12, "haircut.") + 0.05)
    place(sfx, la.whoosh(0.4, 500, 3500, 34, 0.4) * 0.6, at(12, "stand"))
    place(sfx, la.sparkle(35, 0.6) * 0.6, at(12, "stand") + 0.1)
    # the stage
    place(amb, la.crowd(SHOT["timelapse"] - at(12, "everyone.") + 0.6, 36, cheer=1.0) * 0.6, at(12, "everyone.") - 0.1)
    # timelapse flashes
    for k, tt in enumerate(np.arange(at(13, "disappears."), at(13, "disappears.") + 0.75, 0.085)):
        place(sfx, la.pop(70 + k, 40 + k) * 0.25, tt)
    # the shove: thud into lockers, papers
    tS = at(16, "shove") + 0.05
    place(sfx, lv.thud(41) * 0.8, tS)
    place(sfx, clank(42, 1.3), tS + 0.08)
    for k in range(6):
        place(sfx, paper(43 + k, 0.25, 0.6), tS + 0.1 + k * 0.08, pan=0.3 * np.sin(k))
    place(sfx, drop_tap(49) * 0.9, tS + 0.5)
    # step in
    place(sfx, la.whoosh(0.35, 300, 2500, 50, 0.4) * 0.8, SHOT["stepin"] - 0.05)
    place(sfx, lv.thud(51) * 0.9, SHOT["stepin"] + 0.3)
    # the floor: notes land, flip
    laid0, laid1 = at(18, "lay") - 0.05, at(18, "floor,") + 0.3
    for k in range(30):
        place(sfx, drop_tap(60 + k) * 0.35, laid0 + (laid1 - laid0) * (k * 0.9 + 1) / 30, pan=0.3 * np.sin(k))
    for k, tt in enumerate(flip_times()):
        place(sfx, paper(100 + k, 0.14, 0.8), tt + 0.1, pan=0.3 * np.sin(k * 1.7))
    # the replay: rewind, a tick per cut
    rp = SHOT["replay"]
    place(sfx, rewind(0.45, 70), rp - 0.3)
    dt = (start(24) - start(23)) / 7
    for k in range(7):
        place(sfx, lv.clock_tick(71 + k, big=True) * 0.5, rp + k * dt)
        place(sfx, la.sparkle(80 + k, 0.4) * 0.3, rp + k * dt + 0.15)
    # the cutaway lifts
    place(sfx, la.whoosh(0.7, 300, 1500, 90, 0.5) * 0.6, at(22, "lunch") - 0.1)
    # the empty locker
    place(sfx, creak(91), SHOT["empty"] + 0.1)
    place(sfx, clank(92, 0.5), SHOT["empty"] + 0.15)
    # the vote
    place(sfx, la.whoosh(0.5, 400, 2400, 93, 0.4) * 0.5, VOTE_AT - 0.2)
    place(sfx, la.pop(72, 94) * 0.6, at(25, "find") - 0.06)
    place(sfx, la.pop(76, 95) * 0.6, at(25, "Or") - 0.05)
    place(sfx, la.ding(96) * 0.5, start(26) - 0.05)
    # dare counter pops
    for k, tt in enumerate(DARE_HITS):
        place(sfx, la.pop(79 + (k % 3) * 2, 200 + k) * 0.45, tt)
    return sfx, amb


def hash(s):
    return sum(ord(c) * (i + 1) for i, c in enumerate(s)) % 997


# ============================================================================================ the mix


def vo_track():
    import soundfile as sf

    x, sr = sf.read(os.path.join(ROOT, "out", "dare", "vo.wav"), dtype="float64")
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
    d_sfx = la.duck_env(vo, 3.0)
    music = mus * d_mus[:, None]
    fx = (sfx + amb) * d_sfx[:, None]

    def lufs(x):
        return g.integrated(x[:N])

    lv_ = lufs(voice)
    lm = lufs(mus)
    lf = lufs(sfx + amb)
    music *= 10 ** ((lv_ - 4.5 - lm) / 20)
    fx *= 10 ** ((lv_ - 7.5 - lf) / 20)
    mix = (voice + music + fx)[:N]
    mix *= np.clip((DUR - np.arange(N) / SR) / 1.2, 0, 1)[:, None]
    gtot = 1.0
    for _ in range(3):
        k = 10 ** ((TARGET - g.integrated(mix)) / 20)
        gtot *= k
        mix = g.limit(mix * k)
    os.makedirs(os.path.join(ROOT, "out", "dare"), exist_ok=True)
    os.makedirs(os.path.join(ROOT, "public", "dare"), exist_ok=True)
    wav = os.path.join(ROOT, "out", "dare", "mix.wav")
    g.write_wav24(wav, mix)
    g.write_mp3(wav, os.path.join(ROOT, "public", "dare", "mix.mp3"))
    print(f"mix: {g.integrated(mix):.1f} LUFS, true peak {g.true_peak_db(mix):.1f} dBTP, {DUR:.2f} s")
    print(f"voice {lv_:.1f}, music {lm:.1f}, sounds {lf:.1f} (master gain {20 * np.log10(gtot):+.1f} dB)")


if __name__ == "__main__":
    sys.exit(main())
