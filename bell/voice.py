"""python voice.py MODEL_DIR OUT.wav   the narrator reads his whole part in one go; slices.py finds the lines in it.
Qwen3-TTS VoiceDesign invents the voice from its description: nobody's real voice is copied. One read at a time: long reads side by side run out of memory."""
import os, sys
import numpy as np, soundfile as sf, torch
from qwen_tts import Qwen3TTSModel
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from script import CAST, READ, SEED

torch.set_num_threads(int(os.environ.get("THREADS", "4")))
m = Qwen3TTSModel.from_pretrained(sys.argv[1], device_map="cpu", dtype=torch.float32)
torch.manual_seed(SEED)
w, sr = m.generate_voice_design(text=[READ], language=["English"], instruct=[CAST["bram"]], max_new_tokens=900, temperature=0.9)
sf.write(sys.argv[2], np.asarray(w[0], np.float32), sr)
print("audio %.1f s" % (len(w[0]) / sr))
