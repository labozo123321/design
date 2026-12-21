#!/usr/bin/env python3
"""
Narration for Mog, part 1: Kai (first person) has thirty days to out-glow Rex Holloway before yearbook
picture day. Funny and fast, with real ups and downs; ends on a vote that decides part 2.

Kai is one male voice (Kokoro-82M am_puck) with a mood per line: each mood is a speed, a light blend of
another male style vector (fenrir for hype and grit, michael for soft and uneasy) and a level, so he
sounds hyped, embarrassed, proud, uneasy or nervous as the story needs. Rex is fenrir and michael,
slower and smug. The gaps are scaled so the film runs exactly 61.0 s. Every word is timed by aligning a
Whisper transcript of each clip to the script (Lift's helpers).

    KOKORO_DIR=/path/to/models python3 scripts/generate-mog-voice.py

Writes out/mog/vo.wav, public/mog/vo.mp3 and src/mog/vo.json.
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
SR_OUT = 48000
LEAD_IN = 0.3
TOTAL = 61.0
TAIL = 2.3

# mood: (style blend, speed, level)
MOODS = {
    "hype": ({"am_puck": 0.75, "am_fenrir": 0.25}, 1.1, 1.0),
    "dead": ({"am_puck": 0.65, "am_michael": 0.35}, 0.92, 0.82),
    "rant": ({"am_puck": 0.85, "am_fenrir": 0.15}, 1.16, 0.95),
    "embar": ({"am_puck": 1.0}, 1.0, 0.8),
    "deter": ({"am_puck": 0.55, "am_fenrir": 0.45}, 0.9, 1.0),
    "pain": ({"am_puck": 1.0}, 1.08, 0.92),
    "proud": ({"am_puck": 0.8, "am_fenrir": 0.2}, 1.06, 0.95),
    "soft": ({"am_puck": 0.7, "am_michael": 0.3}, 0.94, 0.8),
    "uneasy": ({"am_puck": 0.55, "am_michael": 0.45}, 0.86, 0.68),
    "brush": ({"am_puck": 1.0}, 1.12, 0.85),
    "tense": ({"am_puck": 0.55, "am_fenrir": 0.45}, 0.9, 0.9),
    "rex": ({"am_fenrir": 0.6, "am_michael": 0.4}, 0.94, 0.95),
    "nervous": ({"am_puck": 1.0}, 1.14, 0.9),
}

# (gap before, who, mood, sentence). k = Kai, r = Rex.
LINES = [
    (0.0, "k", "hype", "My name's Kai. And in thirty days, I'm going to mog Rex Holloway."),
    (0.45, "k", "dead", "Small problem."),
    (0.3, "k", "rant", "Rex looks like a movie poster. I look like the before picture."),
    (0.45, "k", "embar", "Last week, he walked past me, and I walked into a door."),
    (0.25, "k", "dead", "Everyone saw."),
    (0.5, "k", "deter", "So tonight, it starts."),
    (0.3, "k", "hype", "Mewing! Skincare! Cold showers!"),
    (0.25, "k", "pain", "The cold showers were a mistake."),
    (0.4, "k", "pain", "Day four. I mewed so hard, I bit my tongue."),
    (0.4, "k", "proud", "Day nine. Mom asked if I was okay. I said, I'm ascending."),
    (0.45, "k", "soft", "Day fourteen. A girl in the hallway looked at me. On purpose."),
    (0.4, "k", "proud", "Day twenty. I barely recognize myself."),
    (0.55, "k", "uneasy", "Weird thing, though. Lately, my reflection looks more ready than me."),
    (0.3, "k", "brush", "Probably the lighting."),
    (0.5, "k", "tense", "Then Rex noticed."),
    (0.3, "r", "rex", "Nice glow-up, bro. Picture day's Friday. Let's see who wins."),
    (0.45, "k", "nervous", "Friday. The whole school votes on the yearbook photos. If I lose, I'm the before picture. Forever."),
    (0.4, "k", "hype", "So, chat. What do I do?"),
    (0.3, "k", "rant", "Ask Rex for help, and swallow my pride in front of everyone? Or swap his hair gel for mayonnaise?"),
    (0.4, "k", "hype", "Comment A or B. You decide what I do next."),
]

lv.SHOW = [
    ("thirty days", "30 days"),
    ("day four.", "Day 4."),
    ("day nine.", "Day 9."),
    ("day fourteen.", "Day 14."),
    ("day twenty.", "Day 20."),
]
lv.BIND = {("mog", "rex"), ("rex", "holloway"), ("movie", "poster"), ("before", "picture"), ("a", "door"), ("cold", "showers"), ("my", "tongue"), ("on", "purpose"), ("the", "lighting"), ("rex", "noticed"), ("glow-up", "bro"), ("who", "wins"), ("yearbook", "photos"), ("hair", "gel"), ("a", "or"), ("for", "mayonnaise"), ("my", "pride")}
lv.LEAD_WORDS = lv.LEAD_WORDS | {"my", "the", "a", "his"}
lv.chunk.__defaults__ = (3, 18)


def style(k, blend):
    v = None
    for name, w in blend.items():
        s = k.get_voice_style(name) * w
        v = s if v is None else v + s
    return v.astype(np.float32)


def main():
    vo_json = os.path.join(ROOT, "src", "mog", "vo.json")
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
    clips = []
    for i, (gap, who, mood, text) in enumerate(LINES):
        blend, speed, level = MOODS[mood]
        x, sr = k.create(text, voice=style(k, blend), speed=speed, lang="en-us")
        x = lv.trim(np.asarray(x, dtype=np.float32), sr)
        x = x / (np.abs(x).max() + 1e-9) * 0.89 * level
        if mood == "uneasy":
            # a little closer and darker: roll off the top
            from scipy.signal import butter, sosfilt

            x = sosfilt(butter(2, 5200, fs=sr, output="sos"), x).astype(np.float32)
        clips.append((x, sr))
    speech = sum(len(x) / sr for x, sr in clips)
    gaps = [g0 for g0, *_ in LINES]
    room = TOTAL - TAIL - LEAD_IN - speech
    scale = max(0.35, room / sum(gaps))
    print(f"speech {speech:.2f}s, gaps x{scale:.2f}")
    track = np.zeros(int(SR_OUT * (TOTAL + 5)), dtype=np.float32)
    t = LEAD_IN
    sentences = []
    for i, ((gap, who, mood, text), (x, sr)) in enumerate(zip(LINES, clips)):
        y = lv.resample(x, sr, SR_OUT)
        t += gap * scale if i else 0.0
        a = int(round(t * SR_OUT))
        track[a:a + len(y)] += y
        a16 = lv.resample(x / (np.abs(x).max() + 1e-9) * 0.89, sr, 16000).astype(np.float32)
        segs, _ = asr.transcribe(a16, word_timestamps=True, beam_size=5, language="en", initial_prompt=text)
        heard = [{"w": w.word, "s": w.start, "e": w.end} for s in segs for w in s.words]
        script_words = text.split(" ")
        times = lv.align(script_words, heard)
        dur = len(y) / SR_OUT
        words = [{"w": w, "s": round(t + max(0.0, min(dur, s0)), 3), "e": round(t + max(0.0, min(dur, e0)), 3)} for w, (s0, e0) in zip(script_words, times)]
        sentences.append({"i": i, "who": who, "mood": mood, "text": text, "s": round(t, 3), "e": round(t + dur, 3), "words": words})
        heard_txt = " ".join(h["w"].strip() for h in heard)
        print(f"{t:6.2f}-{t + dur:6.2f} [{who}/{mood}] {text}\n               heard: {heard_txt}")
        t += dur
    total = max(TOTAL, t + 1.2)
    track = track[: int(round(total * SR_OUT))]
    caps = lv.captions(sentences, total)
    os.makedirs(os.path.join(ROOT, "out", "mog"), exist_ok=True)
    os.makedirs(os.path.join(ROOT, "public", "mog"), exist_ok=True)
    wav = os.path.join(ROOT, "out", "mog", "vo.wav")
    sf.write(wav, track, SR_OUT, subtype="PCM_24")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", wav, "-ac", "1", "-b:a", "96k", os.path.join(ROOT, "public", "mog", "vo.mp3")], check=True)
    os.makedirs(os.path.dirname(vo_json), exist_ok=True)
    with open(vo_json, "w") as f:
        json.dump({"voices": {"k": "am_puck (+ mood blends)", "r": "am_fenrir + am_michael"}, "duration": round(total, 3), "sentences": sentences, "captions": caps}, f, indent=1)
    print(f"total {total:.2f}s, {sum(len(s['words']) for s in sentences)} words, {len(caps)} captions")


if __name__ == "__main__":
    sys.exit(main())
