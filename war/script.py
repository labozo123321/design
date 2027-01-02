"""The Answer. Two strangers, one in Tehran and one in Tel Aviv, and how it came to this. 24 cards on the track the Caesar, Major and Elser films use: 112.25 BPM, bass in on beat 15, out on beat 79.

Facts, sources and what was left out are in story.md. People first: four moments with missiles in the air, no blood, no bodies, no real leaders."""
FPS, BEAT, OFF = 24, 60 / 112.25, 8.07 - 15 * 60 / 112.25  # OFF: the first beat
END = 50.80
Y, R = "gold", "red"
CARDS = [
    ("TWO STRANGERS.", "SAME NIGHT.", Y, [("her", 2), ("him_", 2)]),
    ("ONE IN TEHRAN.", "ONE IN TEL AVIV.", Y, [("down_f", 2), ("down_m", 2)]),
    ("THEY NEVER MET.", "THEY NEVER CHOSE THIS.", R, [("strangers", 3)]),
    ("SO HOW DID IT", "COME TO THIS?", Y, [("map_", 4)]),
    ("7 OCTOBER 2023.", "HAMAS ATTACKS ISRAEL.", R, [("sunrise", 2), ("hiding", 2)]),  # the bass comes in here
    ("ABOUT 1,200 KILLED.", "251 TAKEN HOSTAGE.", R, [("chair", 4)]),
    ("ISRAEL GOES TO WAR", "IN GAZA.", R, [("gaza", 4)]),
    ("75,000 KILLED THERE,", "GAZA'S HEALTH MINISTRY SAYS.", R, [("kite", 4)]),
    ("HEZBOLLAH JOINS IN.", "FAMILIES RUN ON BOTH SIDES.", Y, [("north1", 2), ("north2", 2)]),
    ("APRIL 2024. ISRAEL IS BLAMED FOR", "A STRIKE ON IRAN'S CONSULATE.", R, [("teahouse", 4)]),
    ("IRAN FIRES ABOUT 300", "DRONES AND MISSILES BACK.", R, [("arcs", 2), ("rooftop", 2)]),
    ("BOTH SIDES SAY", "THEY'RE JUST ANSWERING.", Y, [("desks", 4)]),
    ("JUNE 2025. ISRAEL HITS IRAN.", "THEN AMERICA DOES TOO.", R, [("tea", 2), ("shelter", 2)]),
    ("AFTER 12 DAYS IT STOPS.", "PEOPLE SWEEP UP.", Y, [("sweep", 4)]),
    ("FEBRUARY 2026. THE US", "AND ISRAEL STRIKE AGAIN.", R, [("window_", 2), ("carry", 2)]),
    ("IRAN'S SUPREME LEADER", "IS KILLED.", R, [("phones", 4)]),
    ("THOUSANDS DIE IN IRAN AND LEBANON.", "DOZENS IN ISRAEL. 25 US TROOPS.", R, [("father", 2), ("porch", 2)]),
    ("A KEY OIL ROUTE SHUTS.", "THE WHOLE WORLD PAYS.", Y, [("pump", 4)]),
    ("A TRUCE. THEN A DEAL.", "BOTH FALL APART.", Y, [("deal", 4)]),
    ("2 JAN 2027. US AND ISRAEL HIT IRAN.", "IRAN FIRES BACK.", R, [("launch", 2), ("lookup", 2)]),
    ("SO TWO STRANGERS SIT", "AND COUNT THE BOOMS.", Y, [("count_f", 2), ("count_m", 2)]),  # and goes out here
    ("THEY SEND THE SAME TEXT:", "\u201cI'M OK. ARE YOU?\u201d", Y, [("texts", 4)]),
    ("NEITHER OF THEM", "STARTED THIS.", R, [("wall_", 4)]),
    ("THEY JUST WANT IT", "TO BE OVER.", Y, [("dawn_", 4)]),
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
