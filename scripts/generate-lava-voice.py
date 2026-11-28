#!/usr/bin/env python3
"""
Narration for Lava, part 1 ("POV: the floor is lava, your power-up is a bucket of water, and nobody
who falls comes back"), which ends on a choice for the comments to vote on.

Same method as Lift's narration (its helpers are reused): one Kokoro-82M clip per sentence, laid end to
end with short gaps, every word timed by aligning a Whisper transcript of each clip to the script, so
the word-by-word captions and the cuts land on the voice.

    pip install kokoro-onnx soundfile faster-whisper
    # kokoro-v1.0.onnx + voices-v1.0.bin from huggingface.co/fastrtc/kokoro-onnx
    KOKORO_DIR=/path/to/models python3 scripts/generate-lava-voice.py
    python3 scripts/generate-lava-voice.py --captions-only    # re-chunk the captions from vo.json

Writes out/lava/vo.wav (48 kHz master for the mix), public/lava/vo.mp3 (preview) and
src/lava/vo.json (sentences, words and caption chunks, in seconds).
"""

import importlib.util
import json
import os
import subprocess
import sys
import tempfile

import numpy as np
import soundfile as sf

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_spec = importlib.util.spec_from_file_location("liftvoice", os.path.join(ROOT, "scripts", "generate-lift-voice.py"))
lv = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(lv)

MODELS = os.environ.get("KOKORO_DIR", os.path.join(ROOT, "models"))
VOICE = os.environ.get("VO_VOICE", "am_michael")
SPEED = float(os.environ.get("VO_SPEED", "1.1"))
SR_OUT = 48000
LEAD_IN = 0.45

# (gap before the sentence, s; the sentence). Longer gaps where the story turns. Part 1 of a series:
# it opens on a flash-forward, ends on a choice, and the comments vote on what happens next.
LINES = [
    (0.0, "One bucket of water. One choice. And no way out."),
    (0.8, "You join a game where the floor is lava."),
    (0.25, "Every round, it rises."),
    (0.35, "Everyone spawns with a power-up."),
    (0.2, "Rocket boots. A jetpack. A grappling hook."),
    (0.4, "You get a bucket of water."),
    (0.3, "The whole server laughs at you."),
    (0.6, "Round one. The lava floods the streets, and everyone runs for the roofs."),
    (0.5, "Round two. Jetpack guy is showing off, until his fuel runs out."),
    (0.35, "He falls in."),
    (0.8, "But he never shows up in the spectator box."),
    (0.5, "Nobody who falls comes back."),
    (0.6, "You run for the exit portal."),
    (0.35, "It's gone dark."),
    (0.7, "Round three. The lava is rising twice as fast."),
    (0.4, "There's one place left. The clock tower."),
    (0.35, "Nineteen players. One tiny roof."),
    (0.4, "The grappling hook kid starts shoving people."),
    (0.35, "Then Rocket Boots slips."),
    (0.3, "She's hanging by one hand, right above the lava."),
    (0.5, "The tower starts to crack."),
    (0.6, "You can't hold the bucket and grab her."),
    (0.4, "Pour the water on the lava, and maybe turn it to stone."),
    (0.3, "Or drop the bucket, and save her."),
    (0.6, "You have five seconds."),
    (4.6, "Comment A or B. You decide what happens next."),
]
TAIL = 3.0  # after the last word: the vote card holds

lv.SHOW = [
    ("round one", "Round 1"),
    ("round two", "Round 2"),
    ("round three", "Round 3"),
    ("nineteen", "19"),
    ("five seconds", "5 seconds"),
]
lv.BIND = {("rocket", "boots"), ("jetpack", "guy"), ("grappling", "hook"), ("clock", "tower"), ("spectator", "box"), ("exit", "portal"), ("tiny", "roof"), ("one", "choice"), ("one", "bucket"), ("a", "or")}
lv.LEAD_WORDS = lv.LEAD_WORDS | {"every", "his", "by", "onto", "into", "right", "until", "never"}
lv.chunk.__defaults__ = (3, 18)  # up to 3 words, 18 characters: "A grappling hook." stays whole


def main():
    vo_json = os.path.join(ROOT, "src", "lava", "vo.json")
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
    for i, (gap, text) in enumerate(LINES):
        x, sr = k.create(text, voice=VOICE, speed=SPEED, lang="en-us")
        x = lv.trim(np.asarray(x, dtype=np.float32), sr)
        x = x / (np.abs(x).max() + 1e-9) * 0.89
        y = lv.resample(x, sr, SR_OUT)
        t += gap if i else 0.0
        a = int(round(t * SR_OUT))
        track[a:a + len(y)] += y
        with tempfile.TemporaryDirectory() as d:
            w16 = os.path.join(d, "s.wav")
            sf.write(w16, lv.resample(x, sr, 16000), 16000)
            segs, _ = asr.transcribe(w16, word_timestamps=True, beam_size=5, language="en", initial_prompt=text)
            heard = [{"w": w.word, "s": w.start, "e": w.end} for s in segs for w in s.words]
        script_words = text.split(" ")
        times = lv.align(script_words, heard)
        dur = len(y) / SR_OUT
        words = [{"w": w, "s": round(t + max(0.0, min(dur, s0)), 3), "e": round(t + max(0.0, min(dur, e0)), 3)} for w, (s0, e0) in zip(script_words, times)]
        sentences.append({"i": i, "text": text, "s": round(t, 3), "e": round(t + dur, 3), "words": words})
        heard_txt = " ".join(h["w"].strip() for h in heard)
        print(f"{t:6.2f}-{t + dur:6.2f}  {text}\n               heard: {heard_txt}")
        t += dur
    total = t + TAIL
    track = track[: int(total * SR_OUT)]
    caps = lv.captions(sentences, total)
    os.makedirs(os.path.join(ROOT, "out", "lava"), exist_ok=True)
    os.makedirs(os.path.join(ROOT, "public", "lava"), exist_ok=True)
    wav = os.path.join(ROOT, "out", "lava", "vo.wav")
    sf.write(wav, track, SR_OUT, subtype="PCM_24")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", wav, "-ac", "1", "-b:a", "96k", os.path.join(ROOT, "public", "lava", "vo.mp3")], check=True)
    os.makedirs(os.path.dirname(vo_json), exist_ok=True)
    with open(vo_json, "w") as f:
        json.dump({"voice": VOICE, "speed": SPEED, "duration": round(total, 3), "sentences": sentences, "captions": caps}, f, indent=1)
    print(f"total {total:.2f}s, {sum(len(s['words']) for s in sentences)} words, {len(caps)} captions")


if __name__ == "__main__":
    sys.exit(main())
