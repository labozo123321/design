"""Narration takes: Chatterbox (expressive TTS) speaking in a synthetic teen voice (its reference clip is itself
generated with Kokoro, so no real person is imitated). Several takes a line; keeps the one that says the words right
and moves the most in pitch.   v/bin/python voice.py REF.wav OUTDIR [takes] [i,j,...]"""
import json, os, re, sys
import numpy as np
import soundfile as sf
import torch
from script import LINES

ref, out = sys.argv[1], sys.argv[2]
takes = int(sys.argv[3]) if len(sys.argv) > 3 else 2
only = [int(x) for x in sys.argv[4].split(",")] if len(sys.argv) > 4 else range(len(LINES))
os.makedirs(out, exist_ok=True)
torch.set_num_threads(int(os.environ.get("NT", "2")))
from chatterbox.tts import ChatterboxTTS

m = ChatterboxTTS.from_pretrained(device="cpu")
m.prepare_conditionals(ref, exaggeration=0.5)
for i in only:
    gap, text, ex, cfg, tempo, note = LINES[i]
    for k in range(takes):
        fn = f"{out}/{i:02d}_{k}.wav"
        if os.path.exists(fn):
            continue
        torch.manual_seed(100 * i + k + 7)
        w = m.generate(text, exaggeration=ex, cfg_weight=cfg, temperature=0.75)
        sf.write(fn, w.squeeze().numpy(), m.sr)
        print(i, k, round(w.shape[-1] / m.sr, 2), flush=True)
print("DONE")
