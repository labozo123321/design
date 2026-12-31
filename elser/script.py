"""Thirteen Minutes. Georg Elser, Munich, 1939. 30 cards, 37 shots, 144 BPM: a beat is exactly ten frames, on the same track as Background Guy.

Checked against the Bundesarchiv, the DHM and Wikipedia: 30 to 35 nights in the hall; the pillar behind the podium; rubble carried out in a suitcase; clock
movements as the timer; set for 9:20 pm on 8 November 1939; fog ruled out the flight, Hitler spoke early, stopped at 9:07 and took the train; 8 people died;
Elser was stopped 25 m from the Swiss fence at 8:45, before it went off; the Gestapo made him rebuild it; shot at Dachau on 9 April 1945, 20 days before
the camp was freed. Hitler is the villain here: small, seen from behind or in the dark, no symbols, no salutes."""
FPS = 24
BPM = 144
BEAT = 60 / BPM
OFF = 0.0
Y, R = "gold", "red"
CARDS = [
    ("EVERY NIGHT THIS MAN", "GETS LOCKED IN.", Y, [("close_", 2), ("hide", 2)]),
    ("OVER 30 NIGHTS.", "ON HIS KNEES.", Y, [("dig", 4)]),
    ("INSIDE THE ONE PILLAR", "THAT MATTERS.", R, [("pillar", 4)]),
    ("EVERY MORNING HE", "CARRIES OUT THE DUST.", Y, [("out_", 4)]),
    ("NOBODY LOOKS", "AT A CARPENTER.", Y, [("beer", 4)]),
    ("BUT HE'S SEEN", "WHAT'S COMING.", R, [("eyes_", 4)]),
    ("HITLER. SAME ROOM.", "SAME NIGHT. EVERY YEAR.", R, [("him", 4)]),
    ("EVERYBODY CHEERS.", "ONE MAN BUILDS A BOMB.", Y, [("cheer", 2), ("build", 2)]),
    ("THEN THE WAR", "STARTS.", R, [("tanks_", 2), ("planes", 2)]),
    ("POLAND FALLS", "IN FIVE WEEKS.", R, [("fall1", 2), ("fall2", 2)]),
    ("THE CARPENTER", "KEEPS DIGGING.", Y, [("fast", 4)]),
    ("TWO CLOCKS.", "ONE CHANCE.", Y, [("clocks", 4)]),
    ("8 NOVEMBER 1939.", "SET FOR 9:20.", R, [("shut", 2), ("cars", 2)]),
    ("HITLER STARTS TALKING.", "TICK. TICK.", R, [("talk", 2), ("ticking", 2)]),
    ("9:20.", "BOOM.", R, [("boom", 2), ("roof", 2)]),
    ("THE ROOF CAME DOWN", "RIGHT WHERE HE STOOD.", R, [("ruin", 4)]),
    ("EXCEPT HITLER WASN'T", "STANDING THERE.", Y, [("gone", 4)]),
    ("IT WAS FOGGY", "THAT NIGHT.", Y, [("fogged", 4)]),
    ("NO FLIGHT. SO HE LEFT", "EARLY FOR THE TRAIN.", Y, [("train", 4)]),
    ("THIRTEEN MINUTES", "TOO EARLY.", R, [("mins", 4)]),
    ("EIGHT PEOPLE DIED.", "HITLER WASN'T ONE.", R, [("eight", 4)]),
    ("THE CARPENTER IS CAUGHT", "25 METRES FROM SAFETY.", R, [("fence", 4)]),
    ("THEY ASK WHO SENT HIM.", "NOBODY DID.", Y, [("ask", 4)]),
    ("THEY CAN'T BELIEVE", "ONE MAN DID IT.", Y, [("papers", 4)]),
    ("SO THEY MAKE HIM", "BUILD IT AGAIN.", R, [("again_", 4)]),
    ("HE DOES.", "PERFECTLY.", Y, [("stare", 4)]),
    ("20 DAYS BEFORE FREEDOM,", "THEY SHOT HIM.", R, [("walk_", 4)]),
    ("THAT WAR KILLED OVER", "60 MILLION PEOPLE.", R, [("candles", 4)]),
    ("ONE CARPENTER TRIED", "TO STOP IT.", Y, [("shop", 4)]),
    ("GEORG ELSER.", "REMEMBER HIM.", Y, [("last_", 4)]),
]
SH, LINES, _f = {}, [], 0
for _i, (_a, _b, _c, _s) in enumerate(CARDS):
    LINES.append(dict(a=_a, b=_b, c=_c, start=_f))
    for _n, _k in _s:
        SH[_n] = dict(start=_f, frames=_k * 10, card=_i, beats=_k)
        _f += _k * 10
    LINES[-1]["end"] = _f
TOTAL = _f
F = [v["start"] for v in SH.values()] + [TOTAL]
assert TOTAL == 1200, TOTAL
