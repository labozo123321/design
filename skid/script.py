"""SKID: one night, one city, one twist. 30 bars at 144 BPM, so a beat is exactly 10 frames."""
FPS, BPM = 24, 144
BEAT, OFF = 60 / BPM, 0.0
Y, R = "gold", "red"
# line, line, colour, then the shots under it: (name, beats)
CARDS = [
    ("THE LAST FREE CITY", "FELL IN ONE NIGHT.", R, [("fall", 2), ("tanks", 3), ("tower", 3)]),
    ("AN ARMY THAT", "NEVER GETS TIRED.", R, [("march", 4)]),
    ("IT HAS ONE BOSS.", "THE FOREMAN.", R, [("boss", 4)]),
    ("HE TAKES PEOPLE.", "NOBODY COMES BACK.", R, [("taken", 4)]),
    ("LAST YEAR HE TOOK", "SKID'S BROTHER.", Y, [("bros", 4)]),
    ("SO SKID", "CAME FOR HIM.", Y, [("arrive", 4)]),
    ("THEY SHOOT.", "HE'S ALREADY GONE.", Y, [("volley", 2), ("dash", 2)]),
    ("HE GOES THROUGH THEM", "LIKE PAPER.", R, [("paper", 4)]),
    ("ONE OF THEM", "DOESN'T FIGHT.", Y, [("one", 4)]),
    ("MOSS BROUGHT", "A HAMMER.", Y, [("moss", 2), ("smash", 2)]),
    ("THE TANKS", "DIDN'T HELP.", R, [("flip", 4)]),
    ("THEN VESPER", "DROPS IN.", R, [("drop", 2), ("wings", 2)]),
    ("SHE KEEPS SAYING", "\"STOP.\"", Y, [("clash", 2), ("stop", 2)]),
    ("HE DOESN'T KNOW", "HOW TO STOP.", Y, [("past", 4)]),
    ("EVERY STREET.", "EVERY MACHINE.", R, [("walker", 3), ("chain", 3), ("legs", 2)]),
    ("THAT ONE AGAIN.", "HANDS DOWN.", Y, [("again", 4)]),
    ("SO HE HITS IT", "THE HARDEST.", R, [("charge", 2), ("hit", 2)]),
    ("AND THE FOREMAN", "LAUGHS.", R, [("laugh", 4)]),
    ("BECAUSE THE MASK", "COMES OFF.", Y, [("mask", 4)]),
    ("THERE'S SOMEONE", "INSIDE.", R, [("inside", 4), ("eyes", 4)]),
    ("THERE'S SOMEONE", "IN ALL OF THEM.", R, [("all", 4)]),
    ("VESPER KNEW.", "SHE TRIED TO SAY.", Y, [("knew", 4)]),
    ("FOR THE FIRST TIME", "SKID STANDS STILL.", Y, [("still", 4), ("still2", 4)]),
    ("HIS BROTHER", "STARTS BREATHING.", Y, [("breath", 4)]),
    ("NOW THE FOREMAN", "SHOULD RUN.", R, [("up", 4), ("last", 4)]),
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
INS = {}
