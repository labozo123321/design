"""Background Guy. 25 cards, 34 shots, 144 BPM: a beat is exactly ten frames. Our own city, our own people."""
FPS = 24
BPM = 144
BEAT = 60 / BPM
OFF = 0.0
Y, R = "gold", "red"
CARDS = [
    ("THIS GUY DIES", "EVERY SINGLE DAY.", R, [("stroll", 2), ("bump", 2)]),
    ("HE'S NOT THE HERO.", "HE'S BACKGROUND.", Y, [("crowd", 4)]),
    ("HIS NAME IN THE GAME:", "MAN WITH COFFEE.", Y, [("name", 4)]),
    ("CAR. BUS.", "PIANO. PLANE.", R, [("car", 2), ("bus", 2), ("piano1", 2), ("swoop", 2)]),
    ("HE WAKES UP. SAME", "CORNER, SAME COFFEE.", Y, [("spawn", 4)]),
    ("AND THE SAME DRIVER", "IS ALWAYS THERE.", R, [("driver", 4)]),
    ("THEN ONE DAY", "HE REMEMBERS.", R, [("mem", 4)]),
    ("SO THIS TIME", "HE JUMPS.", Y, [("jump", 4)]),
    ("THEN HE TAKES THE BUS.", "LITERALLY.", Y, [("ride_", 4)]),
    ("THEN A TANK. STILL", "HAS THE COFFEE.", Y, [("tank", 4)]),
    ("EVERYONE ELSE", "WAKES UP TOO.", R, [("wake", 4)]),
    ("HOT DOG MAN WAITED", "YEARS FOR THIS.", Y, [("dog", 4)]),
    ("FIVE YEARS OF", "GETTING RUN OVER.", R, [("riot", 4)]),
    ("THE PLAYER RUNS", "OUT OF MAP.", Y, [("chase", 2), ("edge", 2)]),
    ("HE COULD FIGHT BACK.", "HE DOESN'T.", Y, [("kneel", 4)]),
    ("HE JUST HOLDS", "OUT HIS HAND.", Y, [("hand", 4)]),
    ("SO HE LOOKS UP", "AND SEES THE SCREEN.", Y, [("up", 4), ("screen", 4)]),
    ("IT'S A KID.", "HE'S ELEVEN.", Y, [("kid", 4)]),
    ("HIS DAD DIED", "ON THAT CORNER.", R, [("photo", 4), ("same", 4)]),
    ("HE WASN'T TRYING", "TO HIT HIM.", Y, [("truck", 4)]),
    ("HE WAS TRYING TO", "GET THERE FIRST.", Y, [("race", 4)]),
    ("1,826 TRIES.", "ALWAYS TOO LATE.", R, [("late", 4)]),
    ("SO TODAY HE", "DOESN'T CROSS.", Y, [("wait", 4), ("pass_", 4)]),
    ("THE KID PUTS THE", "CONTROLLER DOWN.", Y, [("down", 4)]),
    ("NEXT DAY.", "TWO COFFEES.", Y, [("two_", 4), ("end", 4)]),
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
