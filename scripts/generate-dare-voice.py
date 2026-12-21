#!/usr/bin/env python3
"""
Narration for Dare, part 1 ("POV: you're the new kid, and someone keeps leaving dares in your locker").
An original story in bright 2D: thirty sticky-note dares turn a kid who eats lunch in a bathroom stall
into someone with friends, and the notes turn out to come from the quiet kid in the yellow raincoat who
has been in the background of every scene (and in the next stall on day one). Ends on a vote.

Two voices, one clip per sentence (Kokoro-82M): the narrator (af_heart) and Jules (af_bella). Every
word is timed by aligning a Whisper transcript of each clip to the script (Lift's helpers).

    KOKORO_DIR=/path/to/models python3 scripts/generate-dare-voice.py

Writes out/dare/vo.wav, public/dare/vo.mp3 and src/dare/vo.json.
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
VOICES = {"n": ("af_heart", 1.05), "j": ("af_bella", 1.1)}
SR_OUT = 48000
LEAD_IN = 0.35

# (gap before, who, sentence). n = narrator, j = Jules.
LINES = [
    (0.0, "n", "First day at a new school, and you eat lunch in a bathroom stall."),
    (0.4, "n", "Honestly? You get why."),
    (0.4, "n", "Your mom cut your hair with kitchen scissors. Your skin is breaking out. And those eye bags? You haven't slept since summer."),
    (0.5, "n", "In the hallway, someone calls you zombie. It sticks."),
    (0.6, "n", "Then you open your locker, and there's a sticky note."),
    (0.4, "n", "Dare number one. Wash your face. Morning and night."),
    (0.4, "n", "No name. Just a little yellow star."),
    (0.4, "n", "Weirdly specific. You do it anyway."),
    (0.5, "n", "Dare two, phone off by eleven. Dare three, water, not soda. Dare four, say hi to one person."),
    (0.4, "n", "So you say hi, to the lunch lady. Extra fries."),
    (0.5, "n", "Dare seven, sit somewhere new. You end up with Jules, who never stops talking, and Dev, who builds robots out of trash."),
    (0.3, "j", "Wait. You're actually funny?"),
    (0.5, "n", "Dare twelve, a real haircut. Dare fifteen, stand up straight. Dare twenty, sing, in front of everyone."),
    (0.4, "n", "Week by week, the zombie disappears."),
    (0.5, "n", "Every note ends the same way. Finish all thirty, and you'll find out who I am."),
    (0.6, "n", "Dare twenty-nine. Stand up for someone."),
    (0.3, "n", "So when two guys shove the quiet kid in the yellow raincoat, you step in."),
    (0.6, "n", "Dare thirty. Flip all the notes over."),
    (0.4, "n", "You lay them out on your floor, and turn them, one by one."),
    (0.4, "n", "The backs make one drawing."),
    (0.5, "n", "It's you. Day one. Alone in that stall."),
    (0.5, "n", "Signed with a yellow star. Milo."),
    (0.4, "n", "The kid in the yellow raincoat. He eats lunch in the stall next to yours."),
    (0.5, "n", "He's been in every scene. Go back and look."),
    (0.6, "n", "Last year, he was the zombie. Nobody ever left him a note."),
    (0.6, "n", "So. Do you find him and say thank you? Or leave him dare number one?"),
    (0.4, "n", "Comment A or B. Part two starts with your choice."),
]
TAIL = 2.6

lv.SHOW = [
    ("dare number one", "Dare #1"),
    ("dare two,", "Dare #2,"),
    ("dare three,", "Dare #3,"),
    ("dare four,", "Dare #4,"),
    ("dare seven,", "Dare #7,"),
    ("dare twelve,", "Dare #12,"),
    ("dare fifteen,", "Dare #15,"),
    ("dare twenty,", "Dare #20,"),
    ("dare twenty-nine", "Dare #29"),
    ("dare thirty", "Dare #30"),
    ("all thirty", "all 30"),
    ("by eleven", "by 11"),
]
lv.BIND = {("bathroom", "stall"), ("sticky", "note"), ("yellow", "star"), ("lunch", "lady"), ("extra", "fries"), ("yellow", "raincoat"), ("eye", "bags"), ("kitchen", "scissors"), ("a", "or"), ("thank", "you"), ("one", "by"), ("phone", "off"), ("not", "soda"), ("real", "haircut")}
lv.LEAD_WORDS = lv.LEAD_WORDS | {"your", "no", "just", "every", "the", "a"}
lv.chunk.__defaults__ = (3, 18)


def main():
    vo_json = os.path.join(ROOT, "src", "dare", "vo.json")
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
    os.makedirs(os.path.join(ROOT, "out", "dare"), exist_ok=True)
    os.makedirs(os.path.join(ROOT, "public", "dare"), exist_ok=True)
    wav = os.path.join(ROOT, "out", "dare", "vo.wav")
    sf.write(wav, track, SR_OUT, subtype="PCM_24")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", wav, "-ac", "1", "-b:a", "96k", os.path.join(ROOT, "public", "dare", "vo.mp3")], check=True)
    os.makedirs(os.path.dirname(vo_json), exist_ok=True)
    with open(vo_json, "w") as f:
        json.dump({"voices": {k2: v[0] for k2, v in VOICES.items()}, "duration": round(total, 3), "sentences": sentences, "captions": caps}, f, indent=1)
    print(f"total {total:.2f}s, {sum(len(s['words']) for s in sentences)} words, {len(caps)} captions")


if __name__ == "__main__":
    sys.exit(main())
