"""Hear every take back (Whisper), compare its voice with the rest of that character's, measure its melody, keep the best.
   python takes.py TAKES_DIR OUT_JSON"""
import glob, importlib.util, json, os, re, sys
import numpy as np
import soundfile as sf
HERE = os.path.dirname(os.path.abspath(__file__))
sp = importlib.util.spec_from_file_location("lv", os.path.join(HERE, "../scripts/generate-lift-voice.py"))
lv = importlib.util.module_from_spec(sp); sp.loader.exec_module(lv)
from script import LINES

SR = 48000
BY = {l[0]: l for l in LINES}


def f0(x, sr):
    """autocorrelation pitch track, semitones over 100 Hz"""
    n, h = int(.04 * sr), int(.01 * sr)
    o = []
    for i in range(0, len(x) - n, h):
        w = x[i:i + n] * np.hanning(n)
        if np.sqrt((w ** 2).mean()) < .012:
            continue
        a = np.correlate(w, w, "full")[n - 1:]
        lo, hi = int(sr / 500), int(sr / 65)
        k = lo + int(np.argmax(a[lo:hi]))
        if a[k] > .45 * a[0]:
            o.append(12 * np.log2(sr / k / 100))
    return np.array(o) if len(o) else np.zeros(1)


def words(t):
    t = t.lower().replace("4,000", "four thousand").replace("4000", "four thousand").replace("100", "a hundred").replace("10 o'clock", "ten o'clock").replace("10", "ten").replace("gonna", "going to").replace("a a ", "a ").replace("okay", "ok")
    return re.findall(r"[a-z0-9']+", t)


def wer(a, b):
    a, b = words(a), words(b)
    d = np.arange(len(b) + 1)
    for i, x in enumerate(a, 1):
        p, d[0] = d[0], i
        for j, y in enumerate(b, 1):
            p, d[j] = d[j], min(d[j] + 1, d[j - 1] + 1, p + (x != y))
    return d[-1] / max(1, len(a))


if __name__ == "__main__":
    import torch
    from faster_whisper import WhisperModel
    from chatterbox.models.voice_encoder import VoiceEncoder
    from huggingface_hub import hf_hub_download
    from safetensors.torch import load_file
    ve = VoiceEncoder()
    ve.load_state_dict(load_file(hf_hub_download("ResembleAI/chatterbox", "ve.safetensors")))
    ve.eval()
    asr = WhisperModel("small.en", device="cpu", compute_type="int8", cpu_threads=4)
    old = json.load(open(sys.argv[2])) if os.path.exists(sys.argv[2]) else {}
    R = {}
    for fn in sorted(glob.glob(sys.argv[1] + "/*.wav")):
        i, k = os.path.basename(fn)[:-4].split("_")
        hit = [q for q in old.get(i, []) if q["k"] == int(k) and q["mt"] == os.path.getmtime(fn)]
        if hit:
            R.setdefault(i, []).append(hit[0])
            continue
        x, sr = sf.read(fn)
        y = lv.resample(x, sr, 16000).astype(np.float32)
        seg, _ = asr.transcribe(y, word_timestamps=True, beam_size=5)
        ws = [dict(w=w.word, s=w.start, e=w.end) for g in seg for w in g.words]
        said = "".join(w["w"] for w in ws).strip()
        p = f0(x, sr)
        with torch.no_grad():
            em = ve.embeds_from_wavs([y], sample_rate=16000)[0]
        R.setdefault(i, []).append(dict(k=int(k), mt=os.path.getmtime(fn), wer=round(wer(BY[i][2], said), 2), sd=round(float(np.std(p)), 2), med=round(float(np.median(p)), 1), dur=round(len(x) / sr, 2), said=said, ws=ws, fn=fn, em=[round(float(v), 5) for v in em]))
    json.dump(R, open(sys.argv[2], "w"))
    print(sum(map(len, R.values())), "takes heard")
