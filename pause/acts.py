"""What the takes share: the lens that is your eye, mouths that say the words, bodies in the air."""
from isles import *
from script import SAID, SH, FPS
from anim import K, smooth, wob, blinks, lin


def mouth(shot, who, t):
    """how far the mouth is open at t, from the voice itself: (open, wide, round)"""
    for v in SAID.get(shot, {}).values():
        if v["who"] == who and v["t"] - .05 <= t <= v["t"] + len(v["a"]) / FPS + .05:
            i = (t - v["t"]) * FPS + .6; i = max(0, min(len(v["a"]) - 1, int(i))); return dict(open=.10 + .80 * v["a"][i], grin=.55 * max(0, v["b"][i]), round=.75 * max(0, -v["b"][i]) * min(1, v["a"][i] * 3))
    return {}


def when(shot, line, d=0.0):
    return SAID.get(shot, {}).get(line, {}).get("t", d)


def talk(face, shot, who, t):
    """an expression, with the words on top"""
    m = mouth(shot, who, t); f = dict(face)
    if m:
        f["open"] = m["open"] * (1.15 if f.pop("loud", 0) else .85); f["grin"] = max(f.get("grin", 0) * .5, m["grin"]); f["round"] = m["round"]; f["press"] = 0
    f.pop("loud", 0); return f


def faces(t, *keys):
    """one expression after another: (time, dict)"""
    a = keys[0][1]
    for t1, b in keys[1:]:
        if t < t1: break
        u = smooth((t - t1) / .22)
        if u < 1: return mix(a, b, u)
        a = b
    return dict(a)


def eye(c, f, pos, tgt, lens=17.0, roll=0.0, sh=1.0, focus=None):
    cam_key(c, f, pos, tgt, lens, focus or 6.0, roll, sh, 3)


def sprint(ph, st=.52, lift=.34, lean=.30, arms=True, fistL=True):
    """one full run cycle per ph. feet fly behind, knees come up"""
    d = {}
    for n, sd, p in (("R", -1, ph % 1), ("L", 1, (ph + .5) % 1)):
        if p < .36: u = p / .36; y, z, fp = -st * (1 - 2 * u), 0, .55 * max(0, u - .5) * 2
        else: u = (p - .36) / .64; y, z, fp = st * (1 - 2 * smooth(u)), lift * math.sin(PI * min(1, u * 1.1)) ** .8 * (1.25 - .7 * u) if u < .9 else 0, .9 * (1 - u) ** 1.5
        d["foot" + n] = (sd * .07, y + .06, .085 + max(0, z) + .07 * fp); d["fp" + n] = fp
    c = math.cos(2 * PI * ph); s2 = math.cos(4 * PI * ph + .8); d["hip"] = (0, 0, -.06 + .045 * s2); d["hipr"] = (.10, 0, .16 * c); d["bend"] = (lean, 0, -.30 * c)
    if arms:
        d["handR"] = ("c", -.27, -.16 - .24 * c, 1.14 + .16 * max(0, c)); d["handL"] = ("c", .27, -.16 + .24 * c, 1.14 + .16 * max(0, -c)); d["poleR"] = (-.5, 1, .1); d["poleL"] = (.5, 1, .1)
    return d


def blendp(a, b, u):
    """from one pose to another"""
    o = {}
    for k in {*a, *b}:
        x, y = a.get(k), b.get(k)
        if x is None or y is None: o[k] = x if (y is None and u < .5) or x is not None and u < .5 else y
        elif isinstance(x, tuple) and isinstance(x[0], str): o[k] = (x[0], *(p + (q - p) * u for p, q in zip(x[1:], y[1:]))) if x[0] == y[0] else (x if u < .5 else y)
        elif isinstance(x, tuple): o[k] = tuple(p + (q - p) * u for p, q in zip(x, y))
        else: o[k] = x + (y - x) * u
    return {k: v for k, v in o.items() if v is not None}


def poses(t, *keys, d=.25):
    a = keys[0][1]
    for t1, b in keys[1:]:
        if t < t1: break
        u = smooth((t - t1) / d); a = blendp(a, b, u) if u < 1 else b
    return a


AIR = dict(footR=(-.16, .42, .42), footL=(.12, -.46, .52), fpR=.7, fpL=-.1, hip=(0, 0, .02), hipr=(.12, 0, 0))  # mid-leap: one leg ahead, one behind
GLAD = dict(smile=.75, grin=.55, brow=(.35, .15), wide=.25)
LIVID = dict(worry=-.95, brow=(-.7, -.7), squint=.25, frown=.35, wide=.35, loud=1)
DEADPAN = dict(press=.25, brow=(.05, .05), sleepy=.22)
HUH = dict(brow=(.9, -.3), wide=.45, worry=-.2, loud=1)
KIND = dict(smile=.32, worry=.45, brow=(.28, .28), wide=.12)
TENDER = dict(smile=.48, worry=.70, brow=(.36, .36), wide=.12)


class Button:
    """the one thing the boy pressed"""

    def __init__(self, r=.075):
        k, w, a = pbr("#1f2740", .35, coat=.8), glow("#fff2d0", 3.2), glow("#ffb52e", 2.6)
        P = [lathe([(0, -.16 * r), (r * .92, -.16 * r), (r, -.05 * r), (r, .07 * r), (r * .9, .16 * r), (0, .16 * r)], k, seg=44, rot=(PI / 2, 0, 0)), lathe([(r * .99, -.05 * r), (r * 1.10, 0), (r * .99, .07 * r)], a, seg=44, rot=(PI / 2, 0, 0))]
        self.b = bundle(P, "btn"); self.ii = bundle([cube((s * .27 * r, -.19 * r, 0), (.20 * r, .08 * r, .80 * r), w, .004) for s in (-1, 1)], "ii"); tri = pyobj("tri", [(-.28 * r, -.22 * r, -.44 * r), (-.28 * r, -.22 * r, .44 * r), (.50 * r, -.22 * r, 0)], [(0, 1, 2), (0, 2, 1)], w); self.tr = bundle([tri], "tri")
        for e in (self.ii, self.tr): e.parent = self.b

    def key(self, f, M, k=1.0, play=False, push=0.0):
        put(self.b, M @ T(0, .02 * push, 0) @ Matrix.Scale(max(1e-4, k), 4), f); self.b.keyframe_insert("scale", frame=f)
        for e, v in ((self.ii, not play), (self.tr, play)):
            e.scale = ((1.0 if v else 1e-4),) * 3; e.keyframe_insert("scale", frame=f)


def camM(c):
    return Matrix.Translation(c.location) @ c.rotation_quaternion.to_matrix().to_4x4()


def far_isles(kind=0, falls=True):
    """the view"""
    W_ = []
    for k, (x, y, z, r) in enumerate((((-24, 52, -5, 9), (21, 66, 2, 11), (-46, 98, 8, 16), (44, 125, 3, 18), (5, 150, -6, 15), (-80, 150, 20, 20), (85, 170, 24, 22)), ((-20, 40, -8, 8), (28, 58, -3, 11), (-40, 88, 4, 15), (52, 110, 8, 18), (-8, 140, -10, 14)))[kind]):
        w = isle((x, y, z), r, k, 8, k % 2 == 0, (-PI / 2 + .35 * (1 if x < 0 else -1), r * .24, 26) if falls and k % 3 != 1 else None)[1]
        if w: W_.append(w)
    return W_
