"""onevoice.py TAKES OUT EMB.json     every line of a character in one and the same voice: the performance of each take, the timbre of
that character's own most typical takes (all of them invented by voice.py)."""
import glob, json, os, sys, time
import numpy as np, soundfile as sf, torch
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from script import LINES
from chatterbox.vc import ChatterboxVC
torch.set_num_threads(4)
src, out, emb = sys.argv[1:4]
who = {l[0]: l[1] for l in LINES}
E = {k: np.array(v) for k, v in json.load(open(emb)).items()}
os.makedirs(out, exist_ok=True)
vc = ChatterboxVC.from_pretrained("cpu")
for ch in (sys.argv[4].split(",") if len(sys.argv) > 4 else ["bram"]):
    fs = [f for f in sorted(E) if who[os.path.basename(f).split("_")[0]] == ch and f.startswith(src)]
    M = np.array([E[f] / np.linalg.norm(E[f]) for f in fs]); c = (M @ M.T).mean(1)
    ref, n = [], 0
    for k in np.argsort(-c):
        x, sr = sf.read(fs[k]); ref += [x, np.zeros(int(.15 * sr))]; n += len(x) / sr
        print("ref", os.path.basename(fs[k]), round(c[k], 2))
        if n > 14 or os.path.exists(f"{out}/../ref_{ch}.wav"):
            break
    rf = f"{out}/../tmpref_{ch}.wav"; sf.write(rf, np.concatenate(ref), sr)
    keep = f"{out}/../ref_{ch}.wav"  # once chosen, the voice stays chosen
    if not os.path.exists(keep):
        os.rename(rf, keep)
    vc.set_target_voice(keep)
    for f in fs:
        o = f"{out}/{os.path.basename(f)}"
        if os.path.exists(o):
            continue
        t = time.time()
        w = vc.generate(f)
        sf.write(o, w.squeeze(0).numpy(), vc.sr)
        print(os.path.basename(f), round(time.time() - t, 1), flush=True)
