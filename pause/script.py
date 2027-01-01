"""Two Minutes. A boy pauses his game in the middle of a jump because dinner is ready. He comes back nineteen years later.
Five takes, seen through the player's eyes. 24 pictures a second, 120 beats a minute: twelve pictures to a beat."""
import json, os
FPS, BPM = 24, 120
BEAT, OFF = 60 / BPM, 0.0
HERE = os.path.dirname(os.path.abspath(__file__))
SHOTS = [("leap", 25), ("run", 20), ("fly", 24), ("sit", 44), ("door", 17)]  # name, beats
SH, _t = {}, 0
for _n, _b in SHOTS:
    SH[_n] = dict(start=_t, frames=_b * 12, beats=_b); _t += _b * 12
TOTAL = _t


def F(t):
    return round(t * FPS)


# when each line starts, in seconds of its own shot
SAID = json.load(open(os.path.join(HERE, "said.json"))) if os.path.exists(os.path.join(HERE, "said.json")) else {}
