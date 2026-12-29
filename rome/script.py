"""The story: 24 two-line cards, each cut on the beat of the track (112.25 BPM). python3 script.py -> timeline.json"""
import json, os
FPS, BEAT, OFF = 24, 60 / 112.25, 8.07 - 15 * 60 / 112.25  # OFF: the first beat
CUTS = [0] + [OFF + BEAT * k for k in (4, 8, 11)] + [8.07 + 4 * BEAT * k for k in range(20)] + [50.80]  # every cut on a beat
Y, R = "gold", "red"
CARDS = [
    ("PIRATES KIDNAPPED", "THE WRONG MAN.", Y), ("HE MADE THEM", "ONE PROMISE.", R), ("AT 25 HE SAILS", "TO SCHOOL.", Y), ("THEN PIRATES", "TAKE HIS SHIP.", R),
    ("THEY WANT", "HALF A TON OF SILVER.", Y), ("HE LAUGHS", "IN THEIR FACES.", R), ("\"I'M WORTH", "OVER A TON.\"", Y), ("HIS MEN SAIL OFF", "TO FIND IT.", Y),
    ("38 DAYS", "WITH KILLERS.", R), ("HE TELLS THEM", "TO SHUT UP.", Y), ("HE MAKES THEM", "HEAR HIS POEMS.", Y), ("NOBODY CLAPS.", "HE CALLS THEM DUMB.", R),
    ("THEN HE SAYS", "\"I'LL KILL YOU ALL.\"", R), ("THEY THINK", "HE'S JOKING.", Y), ("THE SILVER COMES.", "HE'S FREE.", Y), ("HE DOESN'T", "GO HOME.", R),
    ("HE GETS SHIPS", "AND SOLDIERS.", Y), ("THE PIRATES ARE", "STILL THERE.", Y), ("HE CATCHES", "ALMOST ALL OF THEM.", R), ("THE GOVERNOR SAYS", "\"LET'S WAIT.\"", Y),
    ("HE DOESN'T", "WAIT.", R), ("HE KEEPS", "HIS PROMISE.", R), ("THEY NEVER KNEW", "WHO HE WAS.", Y), ("HIS NAME WAS", "JULIUS CAESAR.", Y),
]
assert len(CUTS) == len(CARDS) + 1
F = [round(c * FPS) for c in CUTS]
SH = {f"s{i + 1:02d}": dict(start=F[i], frames=F[i + 1] - F[i], a=a, b=b, c=c) for i, (a, b, c) in enumerate(CARDS)}
if __name__ == "__main__":
    json.dump(dict(fps=FPS, beat=BEAT, off=OFF, total=F[-1], shots=SH), open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "timeline.json"), "w"), indent=1)
    print(F[-1], "frames", [v["frames"] for v in SH.values()])
