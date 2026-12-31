"""Thirteen Minutes. Georg Elser, Munich, 1939. 24 cards, 34 shots, cut on the track the Caesar and Major films use: 112.25 BPM, bass in on beat 15, out on beat 79.

Checked against the Bundesarchiv, the DHM and Wikipedia: 30 to 35 nights in the hall; the pillar behind the podium; rubble carried out in a suitcase; clock
movements as the timer; set for 9:20 pm on 8 November 1939; fog ruled out the flight, Hitler spoke early, stopped at 9:07 and took the train; 8 people died;
Elser was stopped 25 m from the Swiss fence at 8:45, before it went off; the Gestapo made him rebuild it; shot at Dachau on 9 April 1945, 20 days before
the camp was freed. Hitler is the villain here: small, seen from behind or in the dark, no symbols, no salutes."""
FPS, BEAT, OFF = 24, 60 / 112.25, 8.07 - 15 * 60 / 112.25  # OFF: the first beat
END = 50.80
Y, R = "gold", "red"
CARDS = [
    ("EVERY NIGHT THIS MAN", "GETS LOCKED IN.", Y, [("close_", 2), ("hide", 2)]),
    ("OVER 30 NIGHTS.", "ON HIS KNEES.", Y, [("dig", 4)]),
    ("INSIDE THE ONE PILLAR", "THAT MATTERS.", R, [("pillar", 3)]),
    ("HE CARRIES OUT THE DUST.", "NOBODY LOOKS.", Y, [("out_", 2), ("beer", 2)]),
    ("BECAUSE HE'S SEEN", "WHAT'S COMING.", R, [("planes", 2), ("eyes_", 2)]),  # the bass comes in here
    ("HITLER. SAME ROOM.", "SAME NIGHT. EVERY YEAR.", R, [("him", 4)]),
    ("EVERYBODY CHEERS.", "ONE MAN BUILDS A BOMB.", Y, [("cheer", 2), ("build", 2)]),
    ("THEN THE WAR", "STARTS.", R, [("tanks_", 4)]),
    ("POLAND FALLS", "IN FIVE WEEKS.", R, [("fall1", 2), ("fall2", 2)]),
    ("8 NOVEMBER 1939.", "SET FOR 9:20.", R, [("shut", 2), ("cars", 2)]),
    ("HITLER STARTS TALKING.", "TICK. TICK.", R, [("talk", 2), ("ticking", 2)]),
    ("9:20.", "BOOM.", R, [("boom", 2), ("roof", 2)]),
    ("THE ROOF CAME DOWN", "RIGHT WHERE HE STOOD.", R, [("ruin", 4)]),
    ("EXCEPT HITLER WASN'T", "STANDING THERE.", Y, [("gone", 4)]),
    ("FOG. NO FLIGHT. HE LEFT", "EARLY FOR THE TRAIN.", Y, [("fogged", 2), ("train", 2)]),
    ("THIRTEEN MINUTES", "TOO EARLY.", R, [("mins", 4)]),
    ("EIGHT PEOPLE DIED.", "HITLER WASN'T ONE.", R, [("eight", 4)]),
    ("THE CARPENTER IS CAUGHT", "25 METRES FROM SAFETY.", R, [("fence", 4)]),
    ("THEY ASK WHO SENT HIM.", "NOBODY DID.", Y, [("ask", 2), ("papers", 2)]),
    ("THEY MAKE HIM BUILD IT AGAIN.", "HE DOES. PERFECTLY.", Y, [("again_", 2), ("stare", 2)]),
    ("20 DAYS BEFORE FREEDOM,", "THEY SHOT HIM.", R, [("walk_", 4)]),  # and goes out here
    ("THAT WAR KILLED OVER", "60 MILLION PEOPLE.", R, [("candles", 4)]),
    ("ONE CARPENTER TRIED", "TO STOP IT.", Y, [("shop", 4)]),
    ("GEORG ELSER.", "REMEMBER HIM.", Y, [("last_", 4)]),
]
TOTAL = round(END * FPS)
frame_of = lambda k: 0 if k == 0 else round((OFF + k * BEAT) * FPS)
SH, LINES, _k, _last = {}, [], 0, sum(k for c in CARDS for _, k in c[3])
for _i, (_a, _b, _c, _s) in enumerate(CARDS):
    LINES.append(dict(a=_a, b=_b, c=_c, start=frame_of(_k)))
    for _n, _m in _s:
        _f, _g = frame_of(_k), TOTAL if _k + _m == _last else frame_of(_k + _m)
        SH[_n] = dict(start=_f, frames=_g - _f, card=_i, beats=_m, beat=_k)
        _k += _m
    LINES[-1]["end"] = _g
F = [v["start"] for v in SH.values()] + [TOTAL]
assert _k == 95 and TOTAL == sum(v["frames"] for v in SH.values()) == 1219, (_k, TOTAL)
