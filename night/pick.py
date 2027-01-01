"""python pick.py TAKES_DIR OUT_DIR   hear every take back, keep the one that says the line, in that character's voice, with the most life in it"""
import glob, importlib.util, json, os, sys
import numpy as np, soundfile as sf
H = os.path.dirname(os.path.abspath(__file__)); from lines import LINES
sys.path.insert(1, os.path.join(H, "../film")); sp = importlib.util.spec_from_file_location("tk", os.path.join(H, "../film/takes.py"))
import types; sys.modules["script"] = types.SimpleNamespace(LINES=LINES, CAST={}); tk = importlib.util.module_from_spec(sp); sp.loader.exec_module(tk)
from faster_whisper import WhisperModel
m = WhisperModel("small.en", device="cpu", compute_type="int8", cpu_threads=4); d, out = sys.argv[1:3]; os.makedirs(out, exist_ok=True); fn = f"{out}/heard.json"; Hd = json.load(open(fn)) if os.path.exists(fn) else {}
for i, who, text, _ in LINES:
    for f in sorted(glob.glob(f"{d}/{i}_*.wav")):
        k = os.path.basename(f)[:-4]
        if k in Hd: continue
        x, sr = sf.read(f); y = tk.lv.resample(x, sr, 16000).astype(np.float32); s, _i = m.transcribe(y, word_timestamps=True, beam_size=3, initial_prompt="Two A.M., black car creepin."); W = [[w.word.strip(), round(w.start, 2), round(w.end, 2)] for q in s for w in q.words]
        p = tk.f0(x, sr); said = " ".join(w[0] for w in W); Hd[k] = dict(said=said, wer=round(float(tk.wer(text, said)), 2), f0=round(float(np.median(p)), 1), span=round(float(np.percentile(p, 90) - np.percentile(p, 10)), 1), sec=round(len(x) / sr, 2), W=W, cps=round(len(text) / (len(x) / sr), 1))
json.dump(Hd, open(fn, "w"))
med = {w: np.median([v["f0"] for k, v in Hd.items() for l in LINES if l[0] == k.rsplit("_", 1)[0] and l[1] == w]) for w in {l[1] for l in LINES}}
for i, who, text, _ in LINES:
    R = sorted([(v["wer"] * 12 + max(0, abs(v["f0"] - med[who]) - 2.5) * .5 - min(v["span"], 12) * .12 + max(0, v["cps"] - 20) * .2, k) for k, v in Hd.items() if k.rsplit("_", 1)[0] == i]); print(i, who, "|", text)
    for s, k in R: v = Hd[k]; print("   %-6s %.1f wer %.2f f0 %.1f span %.1f sec %.1f | %s" % (k, s, v["wer"], v["f0"], v["span"], v["sec"], v["said"]))
