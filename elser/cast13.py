"""One carpenter. The people who never look at him. And the one he is waiting for."""
from place13 import *
from people import tie, passer
from troops import neckcloth, gloves, press, cap_flat, capmesh, tf_of, sig_of, officer, german, woman, granny, grandpa, kid, lapels
import folk

import inspect
exec(inspect.getsource(troops.officer).replace("hem=.50", "hem=.70"), troops.__dict__); officer = troops.officer

SITC = dict(hip=(0, .10, -.42), footR=(-.13, -.36, .085), footL=(.13, -.38, .085))
KNEEL = dict(hip=(0, 0, -.44), footR=(-.14, .36, .115), footL=(.16, -.22, .085), fpR=.9)
SOFT = dict(worry=.7, brow=(.3, .3), wide=.15)
WORK = dict(worry=-.35, brow=(-.35, -.35), squint=.35, press=.45)
CALM = dict(press=.2, brow=(-.05, .05), sleepy=.10)
TIRED = dict(sleepy=.40, worry=.5, brow=(.1, .1), press=.2)


def elser(hands=("relax", "relax"), cap=False, **k):
    """Georg Elser, 36. blue work jacket, yellow scarf, sawdust"""
    S = F.spec(name="els", skin="#e6ae88", w=.96, jaw=1.02, chin=1.06, cheek=1.15, nose=1.06, nose_w=.95, iris="#3f86b8", brow="#24160e", brow_w=1.5, bags=.55, stub=.35, neck=1.0, eye_r=.0238, ear=1.05, lips=.95)
    h = F.roman(n=720, L=.074, seed=3)
    P = X.Troop(S, dict(top="#777", mat=linen("#2f78b4", dirt=.28), pants="#5a4a3c", shoe="#2e1e14", sole="#1a100a", loose=1.10, fat=.98), press(h) if cap else h, "#24160e", s=1.01, hs=1.16, hands=hands, pockets=True, **k)
    neckcloth(P, "#f0b02c")
    if cap:
        cap_flat(P, "#6a4a30")
    return P


def dictator(hands=("fist", "fist"), **k):
    """small, sour and sweating. he does not get a good angle"""
    S = F.spec(name="dic", skin="#d9b49a", w=1.0, jaw=.94, chin=.88, nose=1.15, nose_w=1.35, old=.5, iris="#7a98a8", brow="#17100c", brow_w=1.3, bags=1.0, neck=.95, flush=.7, ear=1.1, eye_r=.0215)
    P = X.Troop(S, dict(top="#777", mat=linen("#7a6238", dirt=.2), pants="#2a2622", shoe="#14100c", sole="#080605", loose=1.14, fat=1.10), F.roman(n=620, L=.046, seed=9), "#17100c", s=.93, hs=1.16, hands=hands, pockets=True, **k)
    tie(P, "#1c1a1c"); m = pbr("#17100c", .8, bump=(90, .8, .003)); o = cube((0, 0, 0), (.033, .022, .017), m, .004); o.location = (0, -.112, -.0475); folk.on_head(P, o); P.st = o
    for k in range(9):
        u = k / 8; folk.on_head(P, cyl((.052 - .010 * u, -.050 - .035 * u, .136 - .012 * u), (-.040 + .012 * u, -.104 - .006 * u, .100 - .030 * u), .0095, m, 10, r2=.0035))
    return P


def waiter(hands=("relax", "relax")):
    S = F.spec(name="wai", skin="#e8b090", w=1.05, jaw=1.05, fat=.7, nose=1.1, nose_w=1.3, iris="#5a7a8a", brow="#8a5a2a", brow_w=1.5, flush=1.0, neck=1.2, beard=dict(n=300, L=.04, full=0.0), beardc="#a8682c")
    P = X.Troop(S, dict(top="#777", mat=linen("#f4efe2", dirt=.1), pants="#2a2c34", shoe="#1c1612", sole="#0c0806", fat=1.16, loose=1.08), F.roman(n=520, L=.045, seed=4), "#a8682c", s=1.0, hs=1.15, hands=hands, pockets=False)
    tf = tf_of(P); P.on("wap" + sig_of(P), lambda p: smax(smax(np.abs(tf(p) - .010) - .006, np.abs(p[:, 0]) - .20, .004), np.maximum(np.maximum(p[:, 2] - 1.02, .60 - p[:, 2]), p[:, 1] + .02), .004), (-.24, -.34, .58), (.24, .02, 1.06), linen("#3a5a4a"), ["hips", "chest"], h=.0040)
    return P


class Mass:
    """the crowd as one thing: heads and shoulders in the dark, mugs in the air"""

    def __init__(self, x=(-2.6, 2.6), y=(1.0, 6.0), nx=7, ny=5, seed=1, c="#3a2a2c", mugs=True, face=0.0, skin="#8a5a48"):
        r = np.random.default_rng(seed); b, s = pbr(c, .8), pbr(skin, .7); h = pbr("#2a1a14", .8); self.R = []; base = None
        for j in range(ny):
            row = []
            for i in range(nx):
                P = []
                for (sx, sy, sz), z, m, yy in (((.13, .15, .17), 1.56, s, 0), ((.138, .158, .13), 1.63, h, .02), ((.07, .07, .10), 1.40, s, 0)):
                    o = ell_(1.0, m); o.scale = (sx, sy, sz); o.location = (0, yy if abs(face) < 1 else -yy, z); P.append(o)
                o = lathe([(0, .55), (.19, .55), (.20, .95), (.245, 1.20), (.25, 1.32), (.20, 1.41), (.09, 1.46), (0, 1.47)], b, seg=20); o.scale = (1, .62, 1); P.append(o)
                if not (mugs and (i + j) % 2 == 0):
                    P.append(cyl((.24, 0, 1.34), (.28, -.05, .85), .062, b, 10))
                P.append(cyl((-.24, 0, 1.34), (-.28, -.05, .85), .062, b, 10))
                if mugs and (i + j) % 2 == 0:
                    P.append(cyl((.26, -.02, 1.25), (.33, -.08, 1.92), .050, b, 10)); q = mug(1.0); q.location = (.35, -.10, 2.03); P.append(q)
                e = bundle(P, "m"); row.append((e, x[0] + (x[1] - x[0]) * (i + .5 * (j % 2)) / max(1, nx - 1) + r.uniform(-.1, .1), y[0] + (y[1] - y[0]) * j / max(1, ny - 1) + r.uniform(-.12, .12), r.uniform(.92, 1.06)))
            self.R.append(row)
        self.f = face

    def key(self, f, up=1.0, z=0.0):
        for j, row in enumerate(self.R):
            for i, (e, x, y, s) in enumerate(row):
                put(e, T(x, y, z + .10 * up * NOW["J"] * (1 if (i + j + NOW["k"]) % 2 else .35)) @ R(0, .05 * (1 if (i + NOW["k"]) % 2 else -1) * up, self.f) @ Matrix.Scale(s, 4), f)
