"""Who is out at this hour: somebody walking home, and something behind him."""
from city import *


def locs(n=150, L=.235, r0=.0092, seed=12, part=-.012):
    """long dreadlocks, parted near the middle, hanging to the collar"""
    def h(S):
        line = lambda p: np.interp(p[:, 1], [-.10, -.06, -.030, 0, .03, .09], [.088, .084, .050, .004, -.036, -.085]); p, r = F.scalp(S, n, seed, line, .003)
        s = np.where(p[:, 0] > part, 1.0, -1.0); f = np.clip((-p[:, 1] + .01) / .08, 0, 1); comb = np.stack([s * (.14 + .58 * f), .16 * (1 - f) + .16 * f, -1.0 + .12 * f], -1)
        P = F.flow(S, p, r, F.grad(F.skull(S), p) * .9 + comb * .5 + A((0, 0, .30)) * f[:, None], comb, L * r.uniform(.78, 1.10, len(p)), np.full(len(p), .32), k=30, lift=(.003, .018), jit=.07, fall=1.0)
        u = np.linspace(0, 1, 30); ph = r.uniform(0, 6.28, len(p))[:, None]; rad = np.stack([F.taper(30, r0, .55, .2)] * len(p)) if np.ndim(F.taper(30, r0, .55, .2)) == 1 else F.taper(30, r0, .55, .2)
        P[..., 0] += .0035 * np.sin(u * 11 + ph) * u; P[..., 1] += .0030 * np.sin(u * 9 + ph * 1.7) * u
        return P, rad * (1 + .10 * np.sin(u * 62 + ph))  # twisted rope, not string
    h.key = ("locs4", n, L, r0, seed, part); return h


def me(hands=("relax", "relax")):
    """mid twenties, slim face, long dreads, a little goatee, two gold chains, white hoodie, very clean shoes"""
    S = F.spec(name="nite5", skin="#8f5838", w=.98, long=1.0, jaw=.96, chin=1.02, cheek=.98, nose=.90, nose_w=1.22, iris="#3a2214", brow="#0e0907", brow_w=1.15, bags=.0, stub=2.2, neck=.94, eye_r=.0232, ear=.95, lips=1.28)
    P = Ace_(S, dict(top="#777", mat=linen("#e9e6e0", dirt=.04), pants="#20222c", shoe="#f4f4f0", sole="#ffffff", loose=1.14, fat=1.0), locs(), "#0a0706", s=1.0, hs=1.17, hands=hands, pockets=False)
    tf = tf_of(P); sg = sig_of(P)
    def hood(p):  # thrown back, a roll of cloth round the neck
        a = np.arctan2(p[:, 0], -(p[:, 1] - .030)); z = 1.425 - .035 * np.cos(a); R0 = .104 + .020 * (1 - np.cos(a)) / 2; d = np.hypot(np.hypot(p[:, 0], (p[:, 1] - .030) / 1.05) - R0, (p[:, 2] - z) * .80) - (.024 + .014 * (1 - np.cos(a)) / 2)
        return smin(d, ell(p, (0, .165, 1.335), (.115, .050, .100)), .04) - .002 * fbm(p, 20, 2, 5)
    P.on("hood1" + sg, hood, (-.22, -.18, 1.18), (.22, .26, 1.53), linen("#e9e6e0", dirt=.04), ["chest"], h=.0036)
    def pocket(p): return smax(np.abs(tf(p) - .006) - .006, np.maximum(np.abs(p[:, 2] - 1.00) - .062, np.maximum(np.abs(p[:, 0]) - (.120 - .5 * np.clip(p[:, 2] - .98, 0, 1)), p[:, 1] + .03)), .008)
    P.on("kang1" + sg, pocket, (-.20, -.28, .90), (.20, .02, 1.10), linen("#e9e6e0", dirt=.04), ["hips", "chest"], h=.0036)
    for k, (dz, th) in enumerate(((.085, .0066), (.150, .0052))):
        f = lambda p, dz=dz, th=th: np.maximum(np.hypot(tf(p) - .012, p[:, 2] - (1.400 - dz * np.cos(np.arctan2(p[:, 0], -(p[:, 1] - .01))) ** 3)) - th - .0016 * np.sin(np.arctan2(p[:, 0], -(p[:, 1] - .01)) * 64), p[:, 1] + .03)
        P.on(f"chn{k}" + sg, f, (-.14, -.25, 1.20), (.14, .02, 1.46), gold("#f0b840", .22), ["chest"], h=.0025)
    P.on("pend1" + sg, lambda p: smax(np.abs(tf(p) - .016) - .006, np.hypot(p[:, 0], p[:, 2] - 1.232) - .026, .004), (-.05, -.25, 1.19), (.05, -.05, 1.28), gold("#ffd060", .18), ["chest"], h=.0024)
    for s in ("R", "L"): P.other(s, "fist")
    return P


def gran(hands=("relax", "relax")):
    """eighty. dressing gown, curlers, slippers. she has never lost a race"""
    S = F.spec(name="gran2", skin="#8a5a3c", w=1.02, jaw=.90, chin=.85, fat=.75, cheek=1.1, nose=1.0, nose_w=1.35, old=1.25, iris="#3a2416", brow="#c8c4c0", brow_w=1.0, lips=1.05, flush=.5, neck=.95, eye_r=.0250)
    P = Ace_(S, dict(top="#777", mat=linen("#e87aa8", dirt=.05), pants="#c8a8d8", shoe="#ff9ac8", sole="#f4e2ea", fat=1.16, loose=1.16, hem=.40), F.coils(n=420, L=.020, r0=.0052, turn=.0070, turns=1.8, seed=4, front=.082), "#cfcac6", s=.84, hs=1.26, hands=hands, pockets=False)
    neckcloth(P, "#f6eef2"); c = pbr("#ff5fa2", .35, coat=.5); w = pbr("#ffd0e4", .5); Q = []
    for (y, z, n, tilt) in ((-.060, .118, 3, .7), (-.005, .150, 4, 0), (.055, .135, 4, -.5), (.105, .080, 4, -1.1), (.125, .015, 3, -1.5)):  # curlers
        for i in range(n):
            x = (i - (n - 1) / 2) * .066; zz = z - 3.2 * x * x; o = lathe([(0, -.030), (.019, -.030), (.021, -.026), (.019, -.022), (.019, .022), (.021, .026), (.019, .030), (0, .030)], c, seg=18); e = bundle([o, cube((0, -.019, 0), (.008, .004, .05), w, .001)], "curl"); e.parent = P.head.e; e.matrix_local = T(x, y, zz) @ R(tilt * .6, PI / 2 + 2.2 * x * 1.6, 0); Q.append(e)
    P.glass = Lamp("specs", srgb("#eaf4ff"), .05); fr = pbr("#1a1216", .3, coat=.6)
    for s in (-1, 1):  # big round glasses that catch every light there is
        h = _t.hoop(.0330, .0042, fr, T(s * .0375, -.1405, -.008) @ R(.05, 0, s * .16)); h.parent = P.head.e; q = lathe([(0, 0), (.031, 0), (.031, .0015), (0, .0015)], P.glass.m, seg=28); q.parent = P.head.e; q.matrix_local = T(s * .0375, -.1420, -.008) @ R(PI / 2 + .05, 0, s * .16); q.visible_shadow = False; P.__dict__.setdefault("lens", []).append(q)
        q = cyl((s * .070, -.132, -.004), (s * .098, .02, .004), .0034, fr, 8); q.parent = P.head.e
    q = cyl((-.0075, -.144, -.004), (.0075, -.144, -.004), .0036, fr, 8); q.parent = P.head.e
    bag = pbr("#7a2f6a", .45, coat=.4); b = bundle([cube((0, 0, -.16), (.27, .11, .20), bag, .035), cube((0, -.060, -.13), (.06, .012, .035), gold(), .006)] + [cyl((.085 * math.cos(a), 0, -.06 + .10 * math.sin(a)), (.085 * math.cos(a + .3), 0, -.06 + .10 * math.sin(a + .3)), .009, bag, 8) for a in np.linspace(0, PI - .3, 10)], "bag"); P.bag = b
    P.other("L", "fist"); P.other("R", "fist"); return P


def coat():
    """a puffer coat, folded over, warm from the radiator"""
    m = pbr("#ffb020", .38, coat=.35); P = []
    for k in range(6):
        q = ell_(1.0, m); q.scale = (.165 + .012 * (k % 2), .060, .046); q.location = (0, .008 * (-1) ** k, .16 - k * .066); P.append(q)
    for s in (-1, 1):
        for k in range(4): q = ell_(1.0, m); q.scale = (.050, .052, .046); q.location = (s * (.155 + .012 * k), -.035, .10 - k * .066); P.append(q)
    return bundle(P + [cube((0, -.062, 0), (.012, .006, .36), pbr("#2a2024", .4), .002)], "coat")


def friend(i, hands=("relax", "relax")):
    """his people: dark clothes, loud shoes, no two alike"""
    S, top, mat, pants, shoe, hair, hc, s, fat = [
        (dict(skin="#8a5638", w=.98, jaw=1.06, chin=1.0, nose_w=1.22, iris="#3a2214", brow="#0e0907", brow_w=1.3, stub=.6, lips=1.2, neck=1.05), None, "#23252e", "#3d4252", "#ff4a3a", F.coils(n=420, L=.030, r0=.0052, turn=.0078, turns=2.0, seed=8, front=.084), "#120d0a", 1.02, 1.08),
        (dict(skin="#b07a54", w=.94, jaw=.88, chin=.86, cheek=.95, nose=.78, nose_w=1.0, lips=1.28, lipc="#a8403e", iris="#4a2c16", brow="#1a100b", brow_w=.9, neck=.80, eye_r=.0240), None, "#7a1f35", "#1b1c24", "#ffffff", F.mane(n=520, L=.15, wild=.10), "#1b100b", .93, .95),
        (dict(skin="#6a4029", w=1.05, jaw=1.10, chin=1.05, fat=.5, nose=1.05, nose_w=1.35, iris="#2a180e", brow="#0c0806", brow_w=1.5, stub=.9, lips=1.25, neck=1.2), None, "#1f3a38", "#22232a", "#ffd24a", F.coils(n=300, L=.014, r0=.0046, turn=.0055, turns=1.4, seed=3, front=.080), "#0d0907", 1.08, 1.22),
        (dict(skin="#a06a44", w=.96, jaw=.98, chin=.96, nose=.92, nose_w=1.1, iris="#3a2414", brow="#150d09", brow_w=1.2, stub=.4, lips=1.2, neck=.96), None, "#2a2440", "#2b2d36", "#7fe0ff", locs(n=110, L=.15, seed=21), "#15100d", .99, 1.0)][i]
    P = Ace_(F.spec(name="pal%d" % i, **S), dict(top="#777", mat=linen(mat, dirt=.04), pants=pants, shoe=shoe, sole="#ffffff", loose=1.14, fat=fat), hair, hc, s=s, hs=1.17, hands=hands, pockets=False)
    if i == 2: cap_flat(P, "#14151a")
    tf = tf_of(P); sg = sig_of(P); f = lambda p: np.maximum(np.hypot(tf(p) - .012, p[:, 2] - (1.395 - .100 * np.cos(np.arctan2(p[:, 0], -(p[:, 1] - .01))) ** 3)) - .0058 - .0016 * np.sin(np.arctan2(p[:, 0], -(p[:, 1] - .01)) * 64), p[:, 1] + .03)
    P.on("palchn" + sg, f, (-.16, -.27, 1.20), (.16, .02, 1.46), (gold("#f0b840", .22) if i % 2 else pbr("#d8dce4", .18, 1.0)), ["chest"], h=.0028); return P
