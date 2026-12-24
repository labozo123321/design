"""python voice.py MODEL_DIR TAKES_DIR N [ids]   N takes of every line, acted from the direction in script.py.
Qwen3-TTS VoiceDesign invents each voice from its description: nobody's real voice is copied."""
import os, sys, time
import numpy as np, soundfile as sf, torch
from qwen_tts import Qwen3TTSModel
sys.path.insert(0, os.getcwd())
from script import CAST, LINES

torch.set_num_threads(int(os.environ.get("THREADS", "4")))
src, out, N = sys.argv[1], sys.argv[2], int(sys.argv[3])
ids = sys.argv[4].split(",") if len(sys.argv) > 4 else None
os.makedirs(out, exist_ok=True)
m = Qwen3TTSModel.from_pretrained(src, device_map="cpu", dtype=getattr(torch, os.environ.get("DTYPE", "bfloat16")))
for k in range(N):
    for i, who, text, note, _ in LINES:
        fn = f"{out}/{i}_{k}.wav"
        if (ids and i not in ids) or os.path.exists(fn):
            continue
        torch.manual_seed(1000 * k + sum(map(ord, i)) * 7)
        t = time.time()
        w, sr = m.generate_voice_design(text=text, language="English", instruct=f"{CAST[who]} How this line is played: {note}", max_new_tokens=220, temperature=0.95 if k else 0.8)
        sf.write(fn, np.asarray(w[0], np.float32), sr)
        print(i, k, "audio %.1f took %.1f" % (len(w[0]) / sr, time.time() - t), flush=True)
