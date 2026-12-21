"""Hear every take back (Whisper), measure its melody, keep the best of each line, and lay out the film's timeline.
   python takes.py TAKES_DIR OUT_WAV"""
import glob, importlib.util, json, os, re, sys
import numpy as np
import soundfile as sf
HERE = os.path.dirname(os.path.abspath(__file__))
sp = importlib.util.spec_from_file_location("lv", os.path.join(HERE, "../scripts/generate-lift-voice.py"))
lv = importlib.util.module_from_spec(sp); sp.loader.exec_module(lv)
from script import LINES

SR = 48000


def f0(x, sr):
    """autocorrelation pitch track, semitones"""
    n, h = int(.04 * sr), int(.01 * sr)
    o = []
    for i in range(0, len(x) - n, h):
        w = x[i:i + n] * np.hanning(n)
        if np.sqrt((w ** 2).mean()) < .015:
            continue
        a = np.correlate(w, w, "full")[n - 1:]
        lo, hi = int(sr / 320), int(sr / 70)
        k = lo + int(np.argmax(a[lo:hi]))
        if a[k] > .45 * a[0]:
            o.append(12 * np.log2(sr / k / 100))
    return np.array(o) if o else np.zeros(1)


def words(t):
    return re.findall(r"[a-z0-9']+", t.lower().replace(",000", "000").replace("4000", "four thousand").replace("100", "a hundred").replace("10 p.m", "ten pm").replace("p.m.", "pm").replace("gonna", "going to").replace("'ll", " will").replace("a a ", "a ").replace("10 pm", "ten pm"))


def wer(a, b):
    a, b = words(a), words(b)
    d = np.arange(len(b) + 1)
    for i, x in enumerate(a, 1):
        p, d[0] = d[0], i
        for j, y in enumerate(b, 1):
            p, d[j] = d[j], min(d[j] + 1, d[j - 1] + 1, p + (x != y))
    return d[-1] / max(1, len(a))


if __name__ == "__main__":
    from faster_whisper import WhisperModel
    asr = WhisperModel("small.en", device="cpu", compute_type="int8", cpu_threads=4)
    R = {}
    for fn in sorted(glob.glob(sys.argv[1] + "/*.wav")):
        i, k = map(int, os.path.basename(fn)[:-4].split("_"))
        x, sr = sf.read(fn)
        seg, _ = asr.transcribe(lv.resample(x, sr, 16000).astype(np.float32), word_timestamps=True, beam_size=5)
        ws = [dict(w=w.word, s=w.start, e=w.end) for g in seg for w in g.words]
        said = "".join(w["w"] for w in ws).strip()
        p = f0(x, sr)
        R.setdefault(i, []).append(dict(k=k, wer=round(wer(LINES[i][1], said), 2), sd=round(float(np.std(p)), 2), med=round(float(np.median(p)), 1), dur=round(len(x) / sr, 2), said=said, ws=ws, fn=fn))
    json.dump(R, open(sys.argv[2], "w"))
    for i, r in R.items():
        for q in r:
            print(i, q["k"], "wer", q["wer"], "sd", q["sd"], "med", q["med"], "dur", q["dur"], "|", q["said"] if q["wer"] else "ok")
