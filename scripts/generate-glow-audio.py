#!/usr/bin/env python3
"""
The soundtrack of Glow, day 1 (3:47 AM, a number you don't know: "Don't send the photo."): the narration
(out/glow/vo.wav, from generate-glow-voice.py), an original score and every sound effect, synthesised
with numpy/scipy (no samples). Timed from src/glow/vo.json (the words) and src/glow/shots.tsx (the cuts).

THE SCORE   A lonely 3 AM pad and room tone, a low hit on the text. The freeze on "This is you" starts a
            soft lo-fi groove in F (84 BPM) under the life recap: muffled in the hallway, warm bells for
            the October memory. The beach trip opens it up (brighter, with waves). Maya's text drops it to
            a held pad and a quick heartbeat; a little plucked motif while she types. The mirror: a thin
            ticking pulse, a sour low note on "Ribs". The AI app: a rising digital arpeggio and a shimmer
            burst on "And it does". Sending it: a dark pulse in D minor, a drone and a heartbeat under
            "Theo. Don't.", a warm release on Maya's reply, then nothing but a drone on "Fine." The twist:
            a suspense pulse climbing to a reversed swell and a huge hit on "Me.", a bending vertigo tone
            under the dolly zoom. Future you: a big warm half-time anthem at sunset that carries the vote.
SOUNDS      phone buzzes, message pops, typing, the shutter, the photo in the bin, the send, the app's
            sparkle, the dialog, room tone at night, the school hallway, waves and gulls at the beach.
THE MIX     the voice on top; the score ducked about 9 dB under it, the sounds about 3 dB; -14 LUFS
            integrated, true peak under -1 dBTP.

    python3 scripts/generate-glow-audio.py      # out/glow/mix.wav (48 kHz 24-bit) + public/glow/mix.mp3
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
VO = json.load(open(os.path.join(ROOT, "src", "glow", "vo.json")))
DUR = float(VO["duration"])
N = int(round(DUR * SR))
PAD = SR * 4
TARGET = -14.0

rng, ns, ta, smooth = g.rng, g.ns, g.ta, g.smooth
lp, hp, bp, peq, fade, pan2 = g.lp, g.hp, g.bp, g.peq, g.fade, g.pan2


def bus():
    return np.zeros((N + PAD, 2))


place = lv.place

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


def at_end(i, w):
    for x in SENT[i]["words"]:
        if clean(x["w"]) == clean(w):
            return x["e"]
    raise KeyError(w)


def shot_starts():
    src = open(os.path.join(ROOT, "src", "glow", "shots.tsx")).read()
    env = {"cut": lambda i, w=0, lead=0.1: at(i, w) - lead, "at": at}
    out = {}
    for m in re.finditer(r'shot\("([^"]+)",\s*([^,]+(?:\([^)]*\))?)\s*,\s*\(', src):
        out[m.group(1)] = eval(m.group(2), env)
    return out


SHOT = shot_starts()
VOTE_AT = at(24, 0) - 0.1
ME = at(21, 0)

# ============================================================================================ sounds


def buzz(seed=0, n=2):
    """A phone vibrating on a mattress: two short buzzes."""
    out = np.zeros(ns(0.25 * n + 0.3))
    for k in range(n):
        t = ta(0.18)
        f = 175 + 4 * np.sin(2 * np.pi * 9 * t)
        x = np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * 0.5 + np.sin(2 * np.pi * np.cumsum(f * 2) / SR) * 0.3
        x = lp(x, 900, 2) * smooth(0, 0.01, t) * np.clip((0.18 - t) / 0.02, 0, 1)
        la.place_m(out, x * 0.5, k * 0.25)
    return fade(out, 0.0, 0.03)


def msg_pop(seed=0, up=True):
    """An incoming (or sent) bubble: a soft two-note pop."""
    out = np.zeros(ns(0.6))
    notes = (79, 86) if up else (84, 79)
    for k, m in enumerate(notes):
        la.place_m(out, la.blip(m, seed + k) * 0.8, k * 0.07)
    return out * 0.7


def special_ding(seed=0):
    """Maya's text: a brighter three-note chime."""
    return lv.chime([81, 85, 88], 0.07, seed) * 0.6


def keys(sec, seed=0, rate=11.0):
    """Typing on glass: soft ticks."""
    r = rng("keys", seed)
    out = np.zeros(ns(sec + 0.2))
    t = 0.0
    while t < sec:
        tt = ta(0.03)
        x = bp(r.standard_normal(len(tt)), 1800, 6500, 2) * np.exp(-tt / 0.006)
        la.place_m(out, x * (0.25 + 0.1 * r.random()), t)
        t += (0.6 + 0.8 * r.random()) / rate
    return out


def tap(seed=0):
    t = ta(0.06)
    r = rng("tap", seed)
    x = bp(r.standard_normal(len(t)), 900, 4000, 2) * np.exp(-t / 0.008) + np.sin(2 * np.pi * 220 * t) * np.exp(-t / 0.015) * 0.5
    return x * 0.5


def shutter(seed=0):
    out = np.zeros(ns(0.4))
    r = rng("shut", seed)
    for dt, a in ((0.0, 1.0), (0.09, 0.7)):
        t = ta(0.07)
        x = bp(r.standard_normal(len(t)), 1200, 7000, 2) * np.exp(-t / 0.012)
        la.place_m(out, x * a * 0.8, dt)
    return out


def crumple(seed=0):
    """The photo into the bin: a papery rustle and a whoosh down."""
    r = rng("crum", seed)
    t = ta(0.5)
    x = bp(r.standard_normal(len(t)), 1500, 6000, 2) * (0.3 + 0.7 * (r.random(len(t)) > 0.97)) * np.exp(-t / 0.18)
    out = np.zeros(ns(0.6))
    la.place_m(out, x * 0.5, 0.0)
    la.place_m(out, la.whoosh(0.45, 2200, 400, seed, 0.3) * 0.6, 0.0)
    return fade(out, 0.0, 0.05)


def room_tone(sec, seed=0):
    """3 AM: a fridge-low hum, a faint hiss."""
    return la.noise_bed(sec, 60, 900, seed, slope=0.9, wob=0.2, rate=0.1) * 0.5


def vertigo(sec, seed=0):
    """A tone that bends down and detunes (the dolly zoom)."""
    t = ta(sec)
    f = 440 * 2 ** (-1.5 * (t / sec) ** 1.4)
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) + np.sin(2 * np.pi * np.cumsum(f * 1.012) / SR) + 0.4 * np.sin(2 * np.pi * np.cumsum(f * 0.5) / SR)
    x *= smooth(0, 0.3, t) * np.clip((sec - t) / 0.5, 0, 1)
    return x * 0.12


def reverse_swell(sec, notes, seed=0):
    x = la.pad_chord(notes, sec, 1600, seed, att=0.01, rel=0.2)
    x = x[::-1] if x.ndim == 1 else x[::-1, :]
    t = ta(len(x) / SR)
    env = (t / t[-1]) ** 2
    return x * (env[:, None] if x.ndim == 2 else env)


# ============================================================================================ the score


def score():
    mus = bus()
    hit = at(1, 0)
    # ---- 3:47 AM: a lonely pad, a low hit on the text
    place(mus, la.pad_chord([41, 48, 57, 64], hit + 0.2, 600, 1, att=1.5, rel=0.4) * 0.8, 0.0)
    place(mus, la.boom(3, 42, 0.8) * 0.9, hit - 0.02)
    place(mus, la.pad_chord([38, 45, 53, 60], SHOT["this-is-you"] - hit, 450, 2, att=0.2, rel=0.6) * 0.8, hit)
    # ---- the freeze, and the lo-fi groove under the recap
    frz = at(3, "This") - 0.05
    place(mus, la.whoosh(0.5, 400, 2600, 4, 0.5) * 0.8, frz - 0.25)
    F = [(41, [57, 60, 64]), (38, [57, 60, 65]), (46, [58, 62, 65]), (48, [55, 60, 64])]
    school, october, home = SHOT["school"], SHOT["october"], SHOT["still-think"]
    lv.groove(mus, frz + 0.05, school - 0.05, 84, F, arp_div=2, drums=0.65, bright=0.7, gain=0.8, seed=10)
    # the hallway: the same loop, muffled, no drums
    hall = bus()
    lv.groove(hall, school, october, 84, F, arp_div=2, drums=0.4, bright=0.5, gain=0.8, seed=20)
    mus += np.stack([lp(hall[:, 0], 900, 2), lp(hall[:, 1], 900, 2)], axis=1)
    # October: warm bells over a held chord
    place(mus, la.pad_chord([53, 57, 60, 64], home - october + 0.4, 1100, 3, att=0.4, rel=0.8) * 0.8, october)
    for k, m in enumerate([76, 72, 69, 72, 77]):
        place(mus, la.bell(m, 2.0, 30 + k) * 0.35, october + 0.2 + k * 0.42)
    lv.groove(mus, home, SHOT["group-chat"] - 0.05, 84, F, arp_div=2, drums=0.5, bright=0.65, gain=0.7, seed=40)
    # ---- the trip: brighter, a swell into the beach
    beach = SHOT["beach-30"]
    lv.groove(mus, SHOT["group-chat"], SHOT["maya-notif"] - 0.05, 84, F, arp_div=4, drums=0.9, bright=1.1, gain=0.85, seed=50)
    place(mus, la.riser(1.2, 300, 3000, 5) * 0.6, beach - 1.2)
    place(mus, la.pad_chord([53, 57, 60, 65, 69], SHOT["maya-notif"] - beach + 0.3, 1500, 6, att=0.1, rel=0.6) * 0.7, beach)
    # ---- Maya texts you: a held pad, a quick heartbeat; a plucked motif while she types
    mn = SHOT["maya-notif"]
    place(mus, la.pad_chord([46, 53, 58, 62, 65], SHOT["mirror-lift"] - mn, 900, 7, att=0.3, rel=0.5) * 0.7, mn)
    for k, tt in enumerate(np.arange(SHOT["just-you"], SHOT["maya-chat"], 0.36)):
        place(mus, lv.heartbeat(10 + k, 0.8), tt)
    for k, m in enumerate([72, 74, 77, 79, 77, 74, 81, 79]):
        place(mus, la.pluck(m, 0.45, 0.9, 60 + k) * 0.45, SHOT["maya-chat"] + 0.1 + k * 0.31, pan=0.2 * np.sin(k))
    # ---- the mirror: a thin ticking pulse; a sour low note on "Ribs."
    m0 = SHOT["mirror-lift"]
    for k, tt in enumerate(np.arange(m0, SHOT["ai-app"], 0.25)):
        place(mus, la.hat(70 + k) * (0.35 if k % 2 else 0.2), tt, pan=0.3)
    place(mus, la.pad_chord([38, 44], SHOT["ai-app"] - m0, 500, 8, att=0.5, rel=0.3) * 0.7, m0)
    place(mus, la.pad_chord([37, 43, 49], 1.4, 400, 9, att=0.02, rel=0.8) * 0.9, at(10, "Ribs."))
    # ---- the AI app: a rising digital arpeggio, then the shimmer burst
    a0 = SHOT["ai-app"]
    does = at(12, "does.") - 0.15
    for k, tt in enumerate(np.arange(a0 + 0.2, does, 0.125)):
        m = [62, 65, 69, 72, 74, 77, 81, 84][k % 8] + (12 if k > 16 else 0)
        place(mus, la.blip(m, 80 + k) * 0.35, tt, pan=0.4 * np.sin(k * 1.3))
    place(mus, la.riser(does - a0 - 0.2, 200, 6000, 10) * 0.9, a0 + 0.2)
    place(mus, la.boom(11, 40, 0.9) * 1.0, does)
    place(mus, la.pad_chord([50, 57, 62, 66, 69, 74], SHOT["thumb-on-send"] - does + 0.4, 2200, 11, att=0.03, rel=0.8) * 0.8, does)
    # ---- sending it: a dark pulse; a drone and a heartbeat under "Theo. Don't."
    s0 = SHOT["thumb-on-send"]
    Dm = [(38, [62, 65, 69]), (34, [62, 65, 70]), (36, [60, 64, 67]), (33, [61, 64, 69])]
    lv.groove(mus, s0, SHOT["theo-dont"] - 0.05, 100, Dm, arp_div=4, drums=0.8, bassline=[0, 0, 0, 0], bright=0.8, gain=0.85, seed=90)
    td = SHOT["theo-dont"]
    place(mus, la.boom(12, 38, 0.9), td)
    place(mus, la.pad_chord([26, 38, 45], SHOT["send-anyway"] - td + 0.3, 350, 12, att=0.05, rel=0.5) * 0.9, td)
    for k, tt in enumerate(np.arange(td, SHOT["send-anyway"], 0.62)):
        place(mus, lv.heartbeat(30 + k, 1.0), tt)
    sa = SHOT["send-anyway"]
    lv.groove(mus, sa, SHOT["okay-wow"] - 0.05, 100, Dm, arp_div=4, drums=1.0, bright=0.9, gain=0.8, seed=95)
    # Maya's reply: a warm release
    ow = SHOT["okay-wow"]
    place(mus, la.pad_chord([46, 53, 58, 62, 65, 69], SHOT["fine"] - ow + 0.2, 1700, 13, att=0.05, rel=0.6) * 0.8, ow)
    place(mus, lv.chime([77, 81, 84, 89], 0.08, 14) * 0.5, ow + 0.05)
    # "Fine.": a drone only; the mirror shimmer on "become him"
    f0 = SHOT["fine"]
    place(mus, la.pad_chord([33, 40], SHOT["save-number"] - f0, 300, 15, att=0.02, rel=0.4) * 1.0, f0)
    place(mus, la.sparkle(16, 1.4) * 0.5, SHOT["become-him"])
    # ---- the twist: a climbing pulse, the reversed swell, the hit on "Me."
    sv = SHOT["save-number"]
    for k, tt in enumerate(np.arange(sv, ME, 0.3)):
        place(mus, la.pluck(50 + (k // 4), 0.25, 0.8, 100 + k) * 0.4, tt)
        if k % 2 == 0:
            place(mus, la.kick(100 + k, 0.6) * 0.4, tt)
    place(mus, la.pad_chord([38, 45, 51], ME - sv, 600, 17, att=1.0, rel=0.1) * 0.7, sv)
    place(mus, reverse_swell(1.6, [50, 57, 62, 65], 18) * 1.1, ME - 1.6)
    place(mus, la.boom(19, 34, 1.6) * 1.5, ME - 0.02)
    place(mus, la.bell(74, 3.5, 20) * 0.5, ME)
    place(mus, la.pad_chord([38, 45, 50, 53], SHOT["own-number"] - ME + 0.6, 500, 21, att=0.02, rel=0.6) * 0.8, ME)
    on = SHOT["own-number"]
    place(mus, vertigo(SHOT["future-reveal"] - on + 0.2, 22), on)
    place(mus, la.riser(1.0, 300, 5000, 23) * 0.8, SHOT["future-reveal"] - 1.0)
    # ---- future you: a warm half-time anthem that carries the vote
    fr = SHOT["future-reveal"]
    place(mus, la.boom(24, 44, 0.8) * 0.9, fr)
    A = [(41, [60, 65, 69]), (36, [60, 64, 67]), (38, [62, 65, 69]), (46, [62, 65, 70])]
    lv.groove(mus, fr, DUR, 96, A, arp_div=2, drums=1.0, bassline=[0, 0, 7, 0], bright=1.1, gain=0.9, seed=120)
    k = 0
    t = fr
    while t < DUR:
        root, tri = A[k % 4]
        place(mus, la.pad_chord([root + 12] + [m for m in tri], 2.5 + 0.2, 1300, 130 + k, att=0.3, rel=0.6) * 0.55, t)
        t += 60 / 96 * 4
        k += 1
    place(mus, la.bell(81, 3.0, 25) * 0.4, VOTE_AT + 0.05)
    return mus


# ============================================================================================ the sounds


def sounds():
    sfx = bus()
    amb = bus()
    # ambience: night room tone (bedroom shots), the hallway, the beach
    place(amb, room_tone(DUR, 1) * 0.6, 0.0)
    sc, oc = SHOT["school"], SHOT["still-think"]
    place(amb, la.crowd(oc - sc, 2, cheer=0.0) * 0.35, sc)
    place(amb, lv.steps(SHOT["maya"] - sc, 3.0, 3) * 0.5, sc)
    for a, b in ((SHOT["beach-30"], SHOT["maya-notif"]), (SHOT["future-reveal"], VOTE_AT + 1.0)):
        place(amb, la.waves(b - a + 0.5, 4) * 0.8, a)
        place(amb, la.gull(5) * 0.4, a + 0.6, pan=-0.4)
    # the phone
    place(sfx, buzz(1), at(0, "texted") - 0.05)
    place(sfx, msg_pop(2), at(1, 0) - 0.03)
    wp = at(2, "photo?")
    place(sfx, keys(0.45, 3), wp - 0.2)
    place(sfx, msg_pop(4, up=False), wp + 0.3)
    for k in range(3):
        place(sfx, msg_pop(10 + k) * 0.8, at(7, "booked") - 0.6 + k * 0.32)
    place(sfx, buzz(5), at(7, "booked") - 0.1)
    place(sfx, special_ding(6), at(8, "texts") - 0.1)
    place(sfx, buzz(7, 1) * 0.7, at(8, "texts") - 0.1)
    place(sfx, msg_pop(8), at(9, 0) - 0.03)
    place(sfx, shutter(9), at(10, "pic."))
    place(sfx, tap(10), at(10, "Delete.") - 0.05)
    place(sfx, crumple(11), at(10, "Delete.") + 0.1)
    place(sfx, keys(at_end(11, "ripped.") - at(11, "Make") + 0.1, 12), at(11, "Make") - 0.1)
    place(sfx, tap(13), at_end(11, "ripped.") + 0.05)
    place(sfx, la.sparkle(14, 1.2) * 0.9, at(12, "does.") - 0.15)
    place(sfx, la.whoosh(0.5, 300, 3000, 15, 0.45) * 0.6, at(12, "does.") - 0.4)
    place(sfx, buzz(16), at(13, "texts") - 0.1)
    place(sfx, msg_pop(17), at(13, "texts") - 0.1)
    press = at(16, "send") + 0.05
    place(sfx, tap(18), press)
    place(sfx, la.whoosh(0.4, 600, 3500, 19, 0.4) * 0.8, press + 0.05)
    place(sfx, msg_pop(20, up=False), press + 0.12)
    place(sfx, special_ding(21), at(17, 0) - 0.03)
    place(sfx, msg_pop(22), at(17, "See") - 0.03)
    place(sfx, msg_pop(23), at(18, 0) - 0.03)
    place(sfx, msg_pop(24), at(18, "Now") - 0.03)
    place(sfx, keys(at(19, "is.") - at(19, "see") + 0.2, 25), at(19, "see") - 0.1)
    place(sfx, tap(26), at(19, "is.") + 0.35)
    place(sfx, la.pop(76, 27) * 0.6, at(20, 0) - 0.05)
    place(sfx, buzz(28), at(25, 0) + 0.1)
    place(sfx, msg_pop(29), at(25, 0) + 0.1)
    # cuts with motion: soft whooshes
    for k, name in enumerate(["school", "beach-30", "mirror-lift", "future-reveal", "day-one"]):
        place(sfx, la.whoosh(0.5, 400, 2400, 40 + k, 0.4) * 0.5, SHOT[name] - 0.25)
    # push-ups: effort thumps
    pu = SHOT["push-ups"]
    for k, tt in enumerate(np.arange(pu + 0.4, DUR, 1 / 0.7)):
        place(sfx, lv.thud(60 + k) * 0.35, tt)
    return sfx, amb


# ============================================================================================ the mix


def vo_track():
    import soundfile as sf

    x, sr = sf.read(os.path.join(ROOT, "out", "glow", "vo.wav"), dtype="float64")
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
    fx *= 10 ** ((lv_ - 7.0 - lf) / 20)
    mix = (voice + music + fx)[:N]
    mix *= np.clip((DUR - np.arange(N) / SR) / 1.2, 0, 1)[:, None]
    gtot = 1.0
    for _ in range(3):
        k = 10 ** ((TARGET - g.integrated(mix)) / 20)
        gtot *= k
        mix = g.limit(mix * k)
    os.makedirs(os.path.join(ROOT, "out", "glow"), exist_ok=True)
    os.makedirs(os.path.join(ROOT, "public", "glow"), exist_ok=True)
    wav = os.path.join(ROOT, "out", "glow", "mix.wav")
    g.write_wav24(wav, mix)
    g.write_mp3(wav, os.path.join(ROOT, "public", "glow", "mix.mp3"))
    print(f"mix: {g.integrated(mix):.1f} LUFS, true peak {g.true_peak_db(mix):.1f} dBTP, {DUR:.2f} s")
    print(f"voice {lv_:.1f}, music {lm:.1f}, sounds {lf:.1f} (master gain {20 * np.log10(gtot):+.1f} dB)")


if __name__ == "__main__":
    sys.exit(main())
