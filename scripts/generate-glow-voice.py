#!/usr/bin/env python3
"""
Narration for Glow, day 1 ("POV: a number you don't know texts you at 3:47 AM: don't send the photo").
A glow-up series that opens on a mystery and ends on a vote: the number turns out to be your own, you
from day thirty, and the comments choose what he texts you each day.

Three voices, one clip per sentence (Kokoro-82M): the narrator (am_michael), Maya's texts (af_bella),
and the number's texts (am_onyx). Every word is timed by aligning a Whisper transcript of each clip to
the script (Lift's helpers), so the cuts and the captions land on the voice.

    pip install kokoro-onnx soundfile faster-whisper
    KOKORO_DIR=/path/to/models python3 scripts/generate-glow-voice.py

Writes out/glow/vo.wav, public/glow/vo.mp3 and src/glow/vo.json (sentences with who speaks, words,
caption chunks).
"""

import importlib.util
import json
import os
import subprocess
import sys

import numpy as np
import soundfile as sf

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_spec = importlib.util.spec_from_file_location("liftvoice", os.path.join(ROOT, "scripts", "generate-lift-voice.py"))
lv = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(lv)

MODELS = os.environ.get("KOKORO_DIR", os.path.join(ROOT, "models"))
VOICES = {"n": ("am_michael", 1.1), "m": ("af_bella", 1.08), "x": ("am_onyx", 0.98)}
SR_OUT = 48000
LEAD_IN = 0.35

# (gap before, who, sentence). n = narrator, m = Maya's text, x = the number's text.
LINES = [
    (0.0, "n", "It's 3:47 AM, and a number you don't know just texted you."),
    (0.45, "x", "Don't send the photo."),
    (0.45, "n", "What photo?"),
    (0.7, "n", "Okay, quick. This is you."),
    (0.3, "n", "Four hours of sleep. Four energy drinks. The same hoodie since March."),
    (0.5, "n", "At school, people look straight through you."),
    (0.4, "n", "Except Maya. She said hi to you once, in October. You still think about it."),
    (0.6, "n", "Tonight, the group chat booked a beach trip. Thirty days from now."),
    (0.4, "n", "Then Maya texts you. Just you."),
    (0.3, "m", "Wait, which one is Theo? Send a pic!"),
    (0.5, "n", "You lift your hoodie for a mirror pic. Ribs. Delete."),
    (0.4, "n", "So you open the AI app. Make me ripped."),
    (0.3, "n", "And it does."),
    (0.6, "n", "Your thumb is on send, when the number texts again."),
    (0.35, "x", "Theo. Don't."),
    (0.4, "n", "It knows your name."),
    (0.6, "n", "You send it anyway."),
    (0.4, "m", "Okay, wow. See you at the beach!"),
    (0.6, "x", "Fine. Now you have thirty days to become him."),
    (0.6, "n", "You go to save the number, to see who it is."),
    (0.4, "n", "Contact already exists."),
    (0.45, "n", "Me."),
    (0.6, "n", "It's your own number."),
    (0.6, "x", "I'm you, from day thirty. I get one text a day. They pick what it says."),
    (0.5, "n", "Day one. A, no more energy drinks. Or B, twenty push-ups before bed."),
    (0.5, "n", "Comment A or B. Day two starts with your choice."),
]
TAIL = 2.6

lv.SHOW = [
    ("3:47 am", "3:47 AM"),
    ("thirty days", "30 days"),
    ("day thirty", "day 30"),
    ("day one", "Day 1"),
    ("day two", "Day 2"),
    ("twenty push-ups", "20 push-ups"),
    ("four hours", "4 hours"),
    ("four energy", "4 energy"),
    ("ai app", "AI app"),
]
lv.BIND = {("energy", "drinks"), ("group", "chat"), ("beach", "trip"), ("mirror", "pic"), ("ai", "app"), ("own", "number"), ("a", "or"), ("same", "hoodie"), ("in", "october")}
lv.LEAD_WORDS = lv.LEAD_WORDS | {"which", "your", "own", "no", "before", "since"}
lv.chunk.__defaults__ = (3, 18)


def main():
    vo_json = os.path.join(ROOT, "src", "glow", "vo.json")
    if "--captions-only" in sys.argv:
        d = json.load(open(vo_json))
        d["captions"] = lv.captions(d["sentences"], d["duration"])
        with open(vo_json, "w") as f:
            json.dump(d, f, indent=1)
        print(len(d["captions"]), "captions")
        return
    from kokoro_onnx import Kokoro
    from faster_whisper import WhisperModel

    k = Kokoro(os.path.join(MODELS, "kokoro-v1.0.onnx"), os.path.join(MODELS, "voices-v1.0.bin"))
    asr = WhisperModel(os.environ.get("ASR_MODEL", "small.en"), device="cpu", compute_type="int8")
    track = np.zeros(int(SR_OUT * 300), dtype=np.float32)
    t = LEAD_IN
    sentences = []
    for i, (gap, who, text) in enumerate(LINES):
        voice, speed = VOICES[who]
        x, sr = k.create(text, voice=voice, speed=speed, lang="en-us")
        x = lv.trim(np.asarray(x, dtype=np.float32), sr)
        x = x / (np.abs(x).max() + 1e-9) * 0.89
        y = lv.resample(x, sr, SR_OUT)
        t += gap if i else 0.0
        a = int(round(t * SR_OUT))
        track[a:a + len(y)] += y
        # the clip goes in as samples (not a file), so no audio decoder is needed
        a16 = lv.resample(x, sr, 16000).astype(np.float32)
        segs, _ = asr.transcribe(a16, word_timestamps=True, beam_size=5, language="en", initial_prompt=text)
        heard = [{"w": w.word, "s": w.start, "e": w.end} for s in segs for w in s.words]
        script_words = text.split(" ")
        times = lv.align(script_words, heard)
        dur = len(y) / SR_OUT
        words = [{"w": w, "s": round(t + max(0.0, min(dur, s0)), 3), "e": round(t + max(0.0, min(dur, e0)), 3)} for w, (s0, e0) in zip(script_words, times)]
        sentences.append({"i": i, "who": who, "text": text, "s": round(t, 3), "e": round(t + dur, 3), "words": words})
        heard_txt = " ".join(h["w"].strip() for h in heard)
        print(f"{t:6.2f}-{t + dur:6.2f} [{who}] {text}\n               heard: {heard_txt}")
        t += dur
    total = t + TAIL
    track = track[: int(total * SR_OUT)]
    caps = lv.captions(sentences, total)
    os.makedirs(os.path.join(ROOT, "out", "glow"), exist_ok=True)
    os.makedirs(os.path.join(ROOT, "public", "glow"), exist_ok=True)
    wav = os.path.join(ROOT, "out", "glow", "vo.wav")
    sf.write(wav, track, SR_OUT, subtype="PCM_24")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", wav, "-ac", "1", "-b:a", "96k", os.path.join(ROOT, "public", "glow", "vo.mp3")], check=True)
    os.makedirs(os.path.dirname(vo_json), exist_ok=True)
    with open(vo_json, "w") as f:
        json.dump({"voices": {k2: v[0] for k2, v in VOICES.items()}, "duration": round(total, 3), "sentences": sentences, "captions": caps}, f, indent=1)
    print(f"total {total:.2f}s, {sum(len(s['words']) for s in sentences)} words, {len(caps)} captions")


if __name__ == "__main__":
    sys.exit(main())
