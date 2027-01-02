"""The ring. One take on a hook of sixteen bars, 160 beats a minute, thirty pictures a second: 11.25 pictures to a beat, 45 to a bar.
The song arrives a layer at a time, and so does the city. Beat 0 is half a bar before the first downbeat: the snare falls on 4, 8, 12... and every bar starts on 2, 6, 10..."""
import json, os
FPS, BPM = 30, 160
BEAT, BAR, OFF = 60 / BPM, 240 / BPM, 0.0
FB = BEAT * FPS
BEATS = 66
TOTAL = round(BEATS * FB)
HERE = os.path.dirname(os.path.abspath(__file__))
SH = {"night": dict(start=0, frames=TOTAL, beats=BEATS)}
MEL, DRU, BAS, HUSH, DROP, NEXT, LAST = 10, 18, 26, 32, 34, 58, 64  # beats: each layer, the held breath, the drop, the question, the last word
PARTS = [(0, "VOCALS", "#6fb4ff"), (MEL, "+ MELODY", "#a67cff"), (DRU, "+ DRUMS", "#ff4fb0"), (BAS, "+ BASS", "#ff3426"), (DROP, "FULL SONG", "#ffb91a"), (NEXT, "WHICH SONG\nIS NEXT?", "#ffb91a")]
_f = os.path.join(HERE, "sound.json")
SND = json.load(open(_f)) if os.path.exists(_f) else {}
HITS = list(range(LAST))   # the ball touches a wall on every beat
BREAKS = [MEL, DRU, BAS, DROP, 42, 50, 58]   # where it gets out of one ring and into the next
OUT = LAST
SAID = {"night": {"rap": dict(who="me", t=0.0, a=SND["a"], b=SND["b"], W=[])}} if SND else {}


def part(bt):
    """(index, beats since it began)"""
    k = max(i for i, p in enumerate(PARTS) if p[0] <= bt + 1e-6); return k, bt - PARTS[k][0]


def rgb(h): return tuple(int(h[i:i + 2], 16) / 255 for i in (1, 3, 5))


def tint(bt):
    """the colour of the light now"""
    k, u = part(bt); a, b = rgb(PARTS[max(0, k - 1)][2]), rgb(PARTS[k][2]); u = min(1, u / .5); return tuple(p + (q - p) * u for p, q in zip(a, b))
