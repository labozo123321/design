"""The second story on the same track: 24 two-line cards, each cut on the beat (112.25 BPM)."""
FPS, BEAT, OFF = 24, 60 / 112.25, 8.07 - 15 * 60 / 112.25
CUTS = [0] + [OFF + BEAT * k for k in (4, 8, 11)] + [8.07 + 4 * BEAT * k for k in range(20)] + [50.80]
Y, R = "gold", "red"
CARDS = [
    ("THIS CITY WAS FREED", "IN ONE NIGHT.", Y), ("IT SOUNDED LIKE", "A WHOLE ARMY.", R), ("IT WAS", "NOT AN ARMY.", Y), ("HOLLAND, 1945.", "TWO BEST FRIENDS.", Y),
    ("IN THE MORNING", "THE BIG GUNS FIRE.", R), ("50,000 PEOPLE", "ARE STILL INSIDE.", Y), ("SO THE TWO", "SNEAK IN FIRST.", Y), ("THEN A MACHINE GUN", "KILLS HIS FRIEND.", R),
    ("HE COULD", "TURN BACK.", Y), ("HE TAKES", "HIS FRIEND'S GUNS.", R), ("HE TALKS AN OFFICER", "INTO LEAVING.", Y), ("THEN HE GETS", "VERY LOUD.", R),
    ("GUNS. GRENADES.", "EVERY STREET.", R), ("HE RUNS.", "HE DOES IT AGAIN.", Y), ("THE GERMANS", "PANIC.", R), ("HE TAKES PRISONERS", "TEN AT A TIME.", Y),
    ("HE KICKS IN", "THE SS HQ.", R), ("THEY MISS.", "HE DOESN'T.", Y), ("THE SECRET POLICE", "LOSE THEIR HQ.", R), ("BY MORNING", "THEY'RE ALL GONE.", Y),
    ("50,000 PEOPLE", "WAKE UP FREE.", Y), ("HE GOES BACK", "FOR HIS FRIEND.", Y), ("ONE NIGHT.", "ONE MAN. ONE EYE.", R), ("HIS NAME WAS", "LÉO MAJOR.", Y),
]
assert len(CUTS) == len(CARDS) + 1
F = [round(c * FPS) for c in CUTS]
SH = {f"s{i + 1:02d}": dict(start=F[i], frames=F[i + 1] - F[i], a=a, b=b, c=c) for i, (a, b, c) in enumerate(CARDS)}

# name: (card it cuts into, first beat, beat it ends on)
INS = dict(s01a=("s01", 0, 2), s01b=("s01", 2, 9), s02a=("s02", 0, 2), s05b=("s05", 2, 9), s07b=("s07", 2, 9), s12b=("s12", 2, 9), s13b=("s13", 2, 9), s14b=("s14", 2, 9), s15b=("s15", 2, 9),
           s16a=("s16", 0, 2), s17b=("s17", 2, 9), s18b=("s18", 2, 9), s19a=("s19", 0, 2), s20a=("s20", 0, 2))
