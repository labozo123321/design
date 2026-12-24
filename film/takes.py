"""Hear every take back (Whisper), compare its voice with the rest of that character's, measure its melody, keep the best.
"""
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
    t = t.lower().replace("4,000", "four thousand").replace("4000", "four thousand").replace("300", "three hundred").replace("11", "eleven").replace("100", "a hundred").replace("10 o'clock", "ten o'clock").replace("10", "ten").replace("gonna", "going to").replace("a a ", "a ").replace("okay", "ok").replace("a.m.", "am").replace("a.m", "am").replace("5am", "five am").replace("5 am", "five am").replace("warm-up", "warmup").replace("warm up", "warmup")
    return re.findall(r"[a-z0-9']+", t)


def wer(a, b):
    a, b = words(a), words(b)
    d = np.arange(len(b) + 1)
    for i, x in enumerate(a, 1):
        p, d[0] = d[0], i
        for j, y in enumerate(b, 1):
            p, d[j] = d[j], min(d[j] + 1, d[j - 1] + 1, p + (x != y))
    return d[-1] / max(1, len(a))


def embed(d, out):
    """how each take's voice sounds, as a vector (Chatterbox's speaker encoder; runs in its own environment)"""
    import torch
    from chatterbox.models.voice_encoder import VoiceEncoder
    from huggingface_hub import hf_hub_download
    from safetensors.torch import load_file
    ve = VoiceEncoder()
    ve.load_state_dict(load_file(hf_hub_download("ResembleAI/chatterbox", "ve.safetensors")))
    ve.eval()
    E = json.load(open(out)) if os.path.exists(out) else {}
    for fn in sorted(glob.glob(d + "/*.wav")):
        if fn not in E:
            x, sr = sf.read(fn)
            with torch.no_grad():
                E[fn] = [round(float(v), 5) for v in ve.embeds_from_wavs([lv.resample(x, sr, 16000).astype(np.float32)], sample_rate=16000)[0]]
    json.dump(E, open(out, "w"))


def hear(d, emb, out):
    from faster_whisper import WhisperModel
    asr = WhisperModel("small.en", device="cpu", compute_type="int8", cpu_threads=4)
    E = json.load(open(emb))
    old = {q["fn"]: q for r in json.load(open(out)).values() for q in r} if os.path.exists(out) else {}
    R = {}
    for fn in sorted(E):
        i, k = os.path.basename(fn)[:-4].split("_")
        q = old.get(fn)
        if q is None:
            x, sr = sf.read(fn)
            seg, _ = asr.transcribe(lv.resample(x, sr, 16000).astype(np.float32), word_timestamps=True, beam_size=5)
            ws = [dict(w=w.word, s=w.start, e=w.end) for g in seg for w in g.words]
            said = "".join(w["w"] for w in ws).strip()
            p = f0(x, sr)
            q = dict(k=int(k), wer=round(wer(BY[i][2], said), 2), sd=round(float(np.std(p)), 2), med=round(float(np.median(p)), 1), dur=round(len(x) / sr, 2), said=said, ws=ws, fn=fn, em=E[fn])
        R.setdefault(i, []).append(q)
    json.dump(R, open(out, "w"))
    print(sum(map(len, R.values())), "takes heard,", sum(q["wer"] > .01 for r in R.values() for q in r), "with a wrong word")
    for i, r in R.items():
        for q in r:
            if q["wer"] > .01:
                print(i, q["k"], q["wer"], q["said"])


if __name__ == "__main__":
    """takes.py embed TAKES EMB.json   |   takes.py hear TAKES EMB.json HEARD.json"""
    dict(embed=embed, hear=hear)[sys.argv[1]](*sys.argv[2:])
