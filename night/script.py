"""2 A.M. One take, sixteen bars, 150 beats a minute, thirty pictures a second: twelve pictures to a beat.
The song arrives a layer at a time, and so does the city."""
import json, os
FPS, BPM = 30, 150
BEAT, BAR, OFF = 60 / BPM, 240 / BPM, 0.0
FB = 12
BARS = 16
TOTAL = BARS * 4 * FB
HERE = os.path.dirname(os.path.abspath(__file__))
SH = {"night": dict(start=0, frames=TOTAL, beats=BARS * 4)}
#        first bar, words on top, colour
PARTS = [(0, "VOCALS", "#8fc4ff"), (2, "+ MELODY", "#b48cff"), (4, "+ DRUMS", "#ff5fae"), (6, "+ BASS", "#ff3b30"), (10, "FULL SONG", "#ffc21a"), (14, "WHICH SONG\nIS NEXT?", "#ffc21a")]
# where the ball meets the ring, in beats of its bar
_P = {0: (0, 1, 2, 3), 4: (0, 1, 1.5, 2, 3), 6: (0, .75, 1.5, 2, 2.75, 3.5), 10: (0, 1, 1.5, 2, 3, 3.5), 14: (0, .75, 1.5, 2, 3, 3.5)}


def pat(bar):
    if bar == 13: return (0, 2, 3)  # he says it into silence
    return _P[max(k for k in _P if k <= bar)]


HITS = [b * 4 + x for b in range(BARS) for x in pat(b)]
HITS = [h for h in HITS if h < 61.5]  # the last one goes through the gap
OUT = 62.0  # and this is when it leaves


def part(beat):
    """(index, how far into it in beats)"""
    k = max(i for i, p in enumerate(PARTS) if p[0] * 4 <= beat + 1e-6); return k, beat - PARTS[k][0] * 4


def B(bar, beat=0.0):
    return (bar * 4 + beat) * BEAT


_f = os.path.join(HERE, "said.json")
SAID = json.load(open(_f)) if os.path.exists(_f) else {}
