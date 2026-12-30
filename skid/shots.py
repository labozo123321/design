"""37 shots, 30 bars. Something lands on every beat."""
import importlib.util
from world import *
_s = importlib.util.spec_from_file_location("romeshots", os.path.join(HERE, "../rome/shots.py")); _m = importlib.util.module_from_spec(_s); _s.loader.exec_module(_m)
for _k in ("LAUGH GRIN SMIRK MAD SHOCK mix hand_m rod follow merge").split():
    globals()[_k] = getattr(_m, _k)
from anim import *
from groove import env, between, jolt

YELL = dict(open=.95, worry=-.9, brow=(-.7, -.7), squint=.5, frown=.3)
RAGE = dict(open=.55, grin=.8, worry=-1.1, brow=(-.9, -.9), squint=.5, frown=.4)
COLD = dict(worry=-.7, brow=(-.5, -.5), squint=.6, press=.3)
SAD = dict(frown=.7, worry=1.0, brow=(.3, .3), sleepy=.25)
FEAR = dict(open=.55, worry=1.0, brow=(.8, .8), wide=.9, frown=.3)
HF = ("fist", "fist")
HEART = dict(handL=("c", .015, -.235, 1.235), poleL=(1, .1, -.7))  # the fist on the chest
UPH = dict(handR=("c", -.33, -.10, 1.66), handL=("c", .33, -.10, 1.66), poleR=(-1, .4, -.4), poleL=(1, .4, -.4))
BUP = dict(handR=("c", -.40, -.10, 1.75), handL=("c", .40, -.10, 1.75), poleR=(-1, .4, -.4), poleL=(1, .4, -.4))


def go(*v):
    """one value per beat, snapping from the last to the next"""
    j, e = NOW["j"], NOW["e"]
    a, b = v[max(0, min(len(v) - 1, j - 1))], v[min(len(v) - 1, j)]
    return tuple(p + (q - p) * e for p, q in zip(a, b)) if isinstance(a, (tuple, list)) else a + (b - a) * e


def on(b, a=0.0, c=1.0, d=.05):
    """a until beat b, then quickly c"""
    s = hitat(b)
    return a if s < 0 else a + (c - a) * (1 - math.exp(-(s + 1 / 24) / d))


def at_(b):
    """time since beat b for things that are thrown: goes, hangs, goes again on the next beats"""
    return leap(hitat(b), beats_after(b)) if hitat(b) >= 0 else -1


def ride(c, f, a, b, ta, tb, lens=30, focus=None, sh=1.0, roll=0.0, hand=.15):
    """the camera jumps along its way on every beat, creeps in between, and takes the hit in the shoulder"""
    n = max(1, NOW["n"] - 1); u = max(0, NOW["j"] + (NOW["e"] - 1) * (NOW["j"] > 0) + .22 * NOW["p"]) / n
    J = math.exp(-NOW["s"] / .10) * sh; q = math.cos(2 * PI * NOW["s"] / .10); sg = 1 if NOW["k"] % 2 else -1
    p, t = Vector(a).lerp(Vector(b), u), Vector(ta).lerp(Vector(tb), u)
    cam_key(c, f, tuple(p + Vector((.020 * J * q * sg, 0, .024 * J * q))), tuple(t + Vector((.035 * J * q * sg, 0, .055 * J * q))), lens, focus=focus or tuple(t), roll=roll + .014 * sg + .022 * J * q * sg, hand=hand, seed=NOW["k"] % 5)


def heading(u):
    return math.atan2(u[0], -u[1])


def running(g, k=1.0, lean=.55, cad=2 * BEAT / 3, ph=0.0):
    """flat out: bent to the ground, arms and ears streaming behind. k: how much of it"""
    w = walk(g, 3.4, cad, ph, 1.3); st = lambda s: (s * .098, .012, .085); m = lambda a, b: tuple(x + (y - x) * k for x, y in zip(a, b))
    return dict(hip=m((0, 0, 0), (0, 0, -.03)), hipr=(lean * k, 0, 0), bend=(.22 * k, 0, w["bend"][2] * k), headr=(-.62 * k, 0, 0), footR=m(st(-1), w["footR"]), footL=m(st(1), w["footL"]), fpR=w["fpR"] * k, fpL=w["fpL"] * k,
                handR=("c", -.34 - .04 * k, -.03 + .36 * k, .90 + .24 * k), handL=("c", .34 + .04 * k, -.03 + .36 * k, .90 + .24 * k), ear=(1.05 * k, -.08 * k))


# -------------------------------------------------------------------------------------- guns and extras
def rivetgun():
    b, w = BLACK(), iron("#4a4a4e", .4)
    e = bundle([cyl((0, .22, .05), (0, -.30, .05), .050, w, 20), cyl((0, -.28, .05), (0, -.62, .05), .030, b, 18), cyl((0, -.60, .05), (0, -.70, .05), .046, w, 18), cyl((0, .0, -.10), (0, 0, .04), .022, b, 14), cyl((.0, -.12, .05), (0, -.12, -.16), .055, iron("#8a3a1c", .4), 20), cyl((0, -.30, .05), (0, -.30, -.09), .020, b, 12)], "rgun")
    e["muzzle"] = -.70
    return e


def hold(gun, G, f, s=1.0):
    follow(gun, G, f); p = lambda y, z: tuple(G @ Vector((0, y, z)))
    return dict(handR=Vector(p(.03, .02)), handL=Vector(p(-.30, .02)), poleR=(-.9, .5, -.6), poleL=(.9, .5, -.6))


TOWN = (("#8a6a52", "#5a6a72"), ("#a8a29a", "#8a4a2e"), ("#d8cdb8", "#4a6a4e"), ("#5e4636", "#b08a3a"), ("#9a7a5a", "#6a3a4e"))


def townie(i, hands=("flat", "flat")):
    """somebody who lives here"""
    if i % 5 == 3:
        S = bspec("tort", name=f"tn{i}", skin="#8a8a4e", cream="#d8cc9a", mark="#4e5a2c", eye=(.0430, -.0800, .0080), eye_r=.0235, iris="#6a4a20", brow="#6a6a3a", brow_w=1.6, brow_h=.006)
        P = X.Troop(S, dict(top="#777", mat=linen("#a8683a", dirt=.4), pants="#4a4438", shoe="#3a2a20", fat=1.18, loose=1.10), None, "#333", s=.96, hs=1.26, hands=hands, pockets=False, h=.0078)
        return P
    k, c = TOWN[i % 5]
    P = _hare_(f"tn{i}", k, dict(top="#777", mat=linen(c, dirt=.35), pants=("#5a5048", "#40484e")[i % 2], shoe="#3a2a20", fat=(1.0, .95, 1.06)[i % 3], loose=1.08), (.96, 1.0, .90, 1, .94)[i % 5], hands, False, (.26, .30, .24)[i % 3], iris=("#7a5a2a", "#6a9a5a", "#4f86a8")[i % 3], cream="#ece0cc")
    return P


import beasts
_hare_ = beasts._hare


def flee(P, f, g, x, y0, sp=2.6, face=0.0, ph=0.0, **k):
    runner(P, f, g, (x, y0 - sp * g, 0), face, sp, 4 * BEAT / 3, ph, **{**FEAR, **k})


class Bits:
    """nuts, bolts and sparks knocked out of iron, on the beat"""

    def __init__(self, n=14, seed=0, s=1.0):
        self.c = Chunks(n, iron("#5a5854", .4), (.018 * s, .060 * s), seed); r = np.random.default_rng(seed + 8); m = glow("#ffc45a", 5)
        self.sp = [(cyl((0, 0, 0), (0, 0, 1), .0065 * s, m, 6, r2=.001), Vector((r.normal(), r.normal(), r.normal() + .5)).normalized() * r.uniform(3, 8) * s) for _ in range(16)]
        self.l = light("POINT", (0, 0, -50), (0, 0, 0), 0, "#ffb45a", .1); self.s = s
        for o, _ in self.sp:
            o.visible_shadow = False

    def key(self, f, b, at, vel=(0, 0, 1.5)):
        a = hitat(b); at = Vector(at); live = 0 <= a < .5
        self.c.key(f, at_(b), at, vel, spread=.08, vs=1.7 * self.s)
        for o, v in self.sp:
            p = at + v * (1 - math.exp(-5 * max(a, 0))) / 5 + Vector((0, 0, -3 * a * a)); k = max(0, 1 - a / .42)
            put(o, Matrix.Translation(p) @ v.to_track_quat("Z", "Y").to_matrix().to_4x4() @ Matrix.Diagonal((k + 1e-4, k + 1e-4, .28 * self.s * k + 1e-4, 1)) if live and k > 0 else T(0, 0, -70) @ Matrix.Scale(1e-4, 4), f); o.keyframe_insert("scale", frame=f)
        self.l.location = at + Vector((0, -.25, .1)); self.l.data.energy = 240 * self.s * math.exp(-a / .07) if live else 0
        self.l.keyframe_insert("location", frame=f); self.l.data.keyframe_insert("energy", frame=f)


def step_bot(b, f, k0, at, stride=.62, face=0.0, **k):
    """marching: one foot comes down on every beat, all of them together"""
    j, e = NOW["j"] + k0, NOW["e"]; y = at[1] - stride * (j + e); odd = (j % 2) * 2 - 1
    fr = .40 * stride; up = .16 * math.sin(PI * min(1, e)) * (e < 1)
    a, c = (1, -1) if odd > 0 else (-1, 1)
    F1 = lambda sd: (sd * .115, (-fr if sd * odd > 0 else fr) * (2 * min(1, e) - 1), .085 + (up if sd * odd > 0 else 0))
    b.key(f, at=(at[0], y, at[2] if len(at) > 2 else 0), face=face, footR=F1(-1), footL=F1(1), hip=(0, 0, -.02 - .03 * NOW["J"]), **{**dict(handR=("c", -.30, -.05 - .20 * odd * (2 * min(1, e) - 1), .86), handL=("c", .30, -.05 + .20 * odd * (2 * min(1, e) - 1), .86)), **k})
    return y


# ================================================================================================ 1. the fall
def fall(d, T0):
    c = camera(6); sky("#1a1648", "#03030c", "#ff6a1a"); lane(1, 6.4, 1.0, 3, .55, ws=1.6); key3(ke=900, re=1500, re2=900, y=2.5)
    W1 = Walker(1.15); W2 = Walker(1.0); P = [townie(i) for i in (0, 1, 3)]
    X_ = [Blast((-3.0, 7.5, 3.6), 1.5, 13, 1, e=1300), Blast((3.0, 6.2, 2.6), 1.4, 13, 2, e=1300)]

    def fr(f, t):
        X_[0].key(f, at_(0)); X_[1].key(f, at_(1))
        W1.key(f, (go(-.5, -.1), go(11.0, 9.4), 0), .05, 4.4, tilt=(.10 + .05 * NOW["J"], 0, 0)); W2.key(f, (4.5, go(21, 20), 0), -.1, 5.0)
        for i, (p, x, y) in enumerate(zip(P, (-.85, .75, -.05), (2.0, 2.6, 4.2))):
            flee(p, f, env(t), x, y, 2.4, ph=.33 * i)
        ride(c, f, (0, -3.2, .75), (0, -2.8, .7), (0, 3.5, 2.55), (0, 3.5, 2.6), 26, focus=(0, 2, 1.2))
    return fr


def tanks(d, T0):
    c = camera(6); sky("#2a1238", "#05030a", "#ff7a20"); lane(4, 7.4, 1.0, 3, .4, tower=False); key3(ke=800, re=1500, re2=700, y=3)
    K = [Tank("#3a3a3c", True, False, seed=i, load=False) for i in range(2)]; G = [bot() for _ in range(4)]; P = [townie(2), townie(1)]
    X_ = [Blast((-2.0, 3.0, .1), .95, 13, 3, e=1100), Blast((2.0, 3.4, .1), 1.0, 13, 4, e=1100)]

    def fr(f, t):
        for i, k in enumerate(K):
            u = NOW["j"] + NOW["e"]; y = (6.4, 9.6)[i] - .75 * u; b0 = (0, 1)[i]; s = hitat(b0); s = hitat(b0 + 2) if hitat(b0 + 2) >= 0 else s
            k.key(f, T((-.55, 1.5)[i], y, 0) @ R(0, 0, (-.10, .08)[i]), run=.75 * u, yaw=(-.05, -.12)[i], shot=s if s >= 0 else 99, rock=.05 * NOW["J"], dusty=.8, now=t + .5)
        for i, b in enumerate(G):
            step_bot(b, f, 0, ((-2.6, 2.7, -2.7, 2.6)[i], (6.2, 7.0, 9.0, 9.8)[i]))
        X_[0].key(f, at_(1)); X_[1].key(f, at_(2))
        fling(P[0], f, 1, (-.95, 1.2, 0), (-.5, -1.1, 3.6), (1.5, .4, .5), alive={**UPH, **FEAR}, i=0); fling(P[1], f, 2, (.95, 1.5, 0), (.6, -1.0, 3.9), (1.6, -.5, -.5), alive={**UPH, **FEAR}, i=1)
        ride(c, f, (0, -2.6, .9), (.1, -2.1, .8), (0, 3, 1.75), (0, 3, 1.7), 28, focus=(0, 2.4, 1.2))
    return fr


def tower(d, T0):
    c = camera(8); sky("#241440", "#04030a", "#ff5a18", gz=3); lane(7, 9.0, 3.0, 3, .5, tower=False); key3(ke=900, re=1300, re2=900, y=5, d=1.6)
    L = lantern(); Q = Chunks(40, pbr("#8f6a50", .9, var=.3), (.12, .55), 5)
    X_ = [Blast((-1.6, 14.0, .8), 1.7, 14, 6, e=1800), Blast((1.9, 13.6, 1.8), 1.5, 14, 7, e=1800), Blast((5.0, 13.0, .6), 2.4, 15, 8, e=2400)]
    dust = Puffs(14, "#8a6a50", 4); P = [townie(0), townie(4)]

    def fr(f, t):
        for i, x in enumerate(X_):
            x.key(f, at_(i))
        a = go(.08, .30, .72) + (.30 * NOW["p"] if NOW["j"] == 2 else 0)
        put(L, T(0, 15.8, 0) @ T(1.5, 0, 0) @ R(0, a, 0) @ T(-1.5, 0, 0), f)
        Q.key(f, at_(0), (0, 15, 5), (.8, -1.4, 1.5), spread=1.2, vs=3.0); dust.key(f, hitat(2), (3.5, 13, .8), reach=(5, 3, 3), size=(1.0, 2.4), life=2.0, span=.1, spread=(3, 1, .3), a=.5)
        for i, p in enumerate(P):
            flee(p, f, env(t), (-.75, .55)[i], (2.4, 3.2)[i], 2.2, ph=.4 * i)
        ride(c, f, (-.3, -3.4, .8), (0, -3.0, .7), (.2, 6, 3.6), (.9, 6, 3.0), 25, focus=(0, 5, 2))
    return fr


# =============================================================================================== 2. the army
def works(c="#6a1408", glow_="#ff6a18", floor="#3a2620"):
    """the Foreman's yard: chimneys against a burning sky"""
    wall(c, "#070202", y=40, w=90, h=46, z=11, glow=glow_, gx=0, gz=3.5, gr=10, mid=.33); cobbles(floor, .42, 0, 22, y1=40)
    d = iron("#1c1a1c", .2); r = np.random.default_rng(4)
    for i in range(9):
        x, y = -14 + i * 3.5 + r.uniform(-.6, .6), r.uniform(20, 27); h = r.uniform(7, 14); o = cyl((x, y, 0), (x, y, h), .75, d, 20, r2=.5); cyl((x, y, h - .1), (x, y, h + .5), .66, d, 20); cyl((x, y, h + .5), (x, y, h + .55), .5, fire_mat(1.6), 20)
        cube((x + 1.6, y + 1, 1.8), (3.0, 3, 3.6), d, .05); cube((x + 1.6, y - .55, 2.0), (.9, .1, .9), fire_mat(1.5), .02)


def march(d, T0):
    c = camera(5); works(); key3("#ffb880", 700, "#ff5a18", 1700, "#ff8a3a", 1300, "#2a0e0a", .8, y=3.5, d=1.3)
    G = [(bot(), x, y) for y in range(6) for x in range(5)]; K = Tank("#333336", True, False, load=False, seed=2)

    def fr(f, t):
        for b, x, y in G:
            step_bot(b, f, 0, ((x - 2) * 1.02 + .1 * (y % 2), 4.4 + y * 1.45), headr=(.05, 0, go(0, 0, .5, 0) if (x, y) != (3, 0) else 0))
        K.key(f, T(0, 16 - .6 * (NOW["j"] + NOW["e"]), 0), run=.6 * NOW["j"], shot=99)
        ride(c, f, (-.5, -.4, .42), (.35, -.8, .50), (-.1, 4, 1.35), (.1, 4, 1.30), 24, focus=(0, 2.8, 1.2))
    return fr


def boss(d, T0):
    c = camera(4); works("#7a1a08"); key3("#ffc890", 500, "#ff5a18", 1600, "#ff9a4a", 1200, "#260c08", .8, y=2.4, z=2, d=1.35)
    M_ = foreman(); G = [bot() for _ in range(4)]; S1 = Puffs(12, "#6a3a2c", 5); X_ = Blast((0, 6.5, .5), 2.6, 14, 4, e=1300, rocks=0)

    def fr(f, t):
        X_.key(f, at_(0)); S1.key(f, t + .6, (0, 3.6, .3), reach=(4, 1, 2.5), size=(.9, 2.0), life=3, spread=(2.5, .5, .2), a=.35)
        op = go(0, 0, 1, 1); y = go(4.0, 3.4, 3.0, 2.8)
        M_.key(f, (0, y, 0), 0, bend=(.05 + .10 * op, go(0, .05, -.04, .06), 0), headr=(go(.45, .2, .1, .05), go(0, .12, -.12, .16), go(0, .3, -.2, 0)), handR=mix_((-.55, -.20, -.15), (-.86, -.62, .62), op), handL=mix_((.55, -.20, -.15), (.86, -.62, .62), op), clawR=-.9 * op, clawL=-.9 * op, eye=(go(1, .45, .35, .5), go(1, .45, .35, .15)), tilt=go(0, .28, .34, .22), fire=1.0 + op)
        for i, b in enumerate(G):
            step_bot(b, f, 0, ((-1.55, 1.55, -2.5, 2.5)[i], (5.6, 5.6, 7.4, 7.4)[i]))
        ride(c, f, (.25, -1.7, .75), (0, -1.15, 1.15), (0, 3, 2.05), (0, 3, 2.42), 34, focus=(0, 2.6, 2.4))
    return fr


def mix_(a, b, k):
    return tuple(x + (y - x) * k for x, y in zip(a, b))


def taken(d, T0):
    """they go in on the left. on the right, robots come out"""
    c = camera(6); works("#4a1a10", "#ff7a28"); key3("#ffc89a", 620, "#ff5a18", 1200, "#3ac0d0", 700, "#1c0e14", .8, y=2.5, d=1.2)
    d_, br = iron("#3a3638", .45), iron("#232226", .25); hot = fire_mat(1.8)
    for x in (-1.15, 1.15):
        cube((x, 7.2, 1.55), (1.75, .4, 3.1), d_, .05); cube((x, 6.98, 1.25), (1.28, .1, 2.5), hot, .02)
        for s in (-1, 1):
            cube((x + s * .72, 6.9, 1.3), (.16, .3, 2.6), br, .03)
    cube((0, 7.6, 4.0), (5.6, 1.4, 2.0), d_, .12); cube((0, 6.8, 3.25), (5.0, .3, .3), br, .04)
    for k in range(9):
        cyl((-2.0 + k * .5, 6.62, 3.25), (-2.0 + k * .5, 6.70, 3.25), .05, br, 10)
    for x in (-1.6, 0, 1.6):
        cyl((x, 7.8, 5), (x, 7.8, 8.5), .42, d_, 24, r2=.32); cyl((x, 7.8, 8.4), (x, 7.8, 8.6), .40, hot, 24)
    P = [townie(i) for i in (0, 1, 3, 2)]; G = [bot() for _ in range(4)]; H = [bot(), bot()]; g_ = [rivetgun(), rivetgun()]; S1 = Puffs(8, "#8a5a44", 5)

    def fr(f, t):
        u = NOW["j"] + NOW["e"]; S1.key(f, t, (1.1, 6.6, 1.0), reach=(1, 1.4, 1.5), size=(.4, 1.0), life=2.0, spread=(.6, .2, .6), a=.35)
        for i, p in enumerate(P):
            w = walk(u * BEAT * 1.0, 1.1, 2 * BEAT, .5 * i, .8); last = i == 0
            p.key(f, at=(-1.15 + .05 * (i % 2), 2.2 + 1.35 * i + .50 * u, 0), face=PI + (go(0, 0, 1, 1) * -2.0 if last else 0) * .8, **UPH, footR=w["footR"], footL=w["footL"], fpR=w["fpR"], fpL=w["fpL"], hip=w["hip"], headr=(.2 if not last else 0, 0, go(0, 0, -.7, -.8) if last else 0), ear=(.6, .2) if i != 2 else (0, 0), **FEAR) if i != 2 else p.key(f, at=(-1.10, 2.2 + 1.35 * i + .50 * u, 0), face=PI, **UPH, footR=w["footR"], footL=w["footL"], hip=w["hip"], **FEAR)
        for i, b in enumerate(G):
            step_bot(b, f, 0, (1.15, 3.6 + 1.25 * i), .62)
        for i, b in enumerate(H):
            x = (-2.35, .0)[i]; b.key(f, at=(x, (3.3, 5.6)[i], 0), face=(.9, -.9)[i], **hold(g_[i], T(x + (.16, -.16)[i], (3.3, 5.6)[i] - .25, 1.10) @ R(0, 0, (.9, -.9)[i]), f))
        ride(c, f, (0, -2.6, 1.55), (0, -1.7, 1.45), (0, 4, 1.75), (0, 4, 1.70), 28, focus=(-.6, 3, 1.3))
    return fr


# ============================================================================================= 3. the brothers
def bros(d, T0):
    c = camera(2.8); wall("#f0a04a", "#5a3a7a", y=60, w=140, h=70, z=14, glow="#ffe6a0", gx=-4, gz=1.5, gr=11, mid=.34, s=1.0); sand("#8f5c34", "#b07a48"); world("#c88a6a", .62)
    light("AREA", (-2.6, -2.6, 2.8), (0, 0, 1.3), 260, "#ffe2b8", 1.4); light("AREA", (-1.8, 3.0, 2.2), (0, 0, 1.3), 520, "#ffb050", 1.0); light("AREA", (2.4, 2.4, 2.4), (0, 0, 1.3), 260, "#c080ff", 1.0)
    for i, (x, y, r) in enumerate(((-9, 26, 5), (8, 30, 6), (1, 40, 8))):
        o = lathe([(r * 1.9 * math.cos(a), r * .55 * math.sin(a)) for a in np.linspace(0, PI / 2 - .02, 10)], pbr("#c98a50", 1.0), (x, y, -.3), 40)
    A1, A2 = skid(("fist", "relax"), bag=False), brother(("hold", "fist")); du = Puffs(6, "#e8b880", 3)

    def fr(f, t):
        du.key(f, t + .8, (0, .8, .1), reach=(2, .5, .5), size=(.3, .8), life=3, spread=(1.4, .3, .1), a=.25)
        k = go(0, 1, 0, 0); h = go(0, 0, 1, 1)
        A2.key(f, at=(.30, .05, 0), face=-.24, headr=(go(0, .10, 0, -.05), go(.08, .16, 0, .05), go(0, -.35, 0, 0)), handR=tuple_c(mix_((-.34, -.02, 1.34), (-.38, -.12, 1.62), k)), poleR=(-.6, .6, -.6), handL=tuple_c(mix_((.30, -.04, .92), (.015, -.235, 1.235), h)), poleL=(1, .2, -.6), ear=(0, .05), **(GRIN if NOW["j"] < 2 else dict(smile=.8, brow=(.3, .3), press=.1)))
        A1.key(f, at=(-.36, 0, 0), face=.24, headr=(go(0, .22, 0, -.08), go(-.08, .14, .05, -.05), go(.1, .1, .35, 0)), handR=tuple_c(mix_((-.30, -.06, .92), (-.02, -.215, 1.225), go(0, 0, 0, 1))), poleR=(-1, .2, -.6), handL=("c", .32, -.02, .92), ear=(go(0, .5, 0, 0), .1), **(dict(smile=1.0, open=.6, squint=.4, brow=(.5, .5)) if NOW["j"] == 1 else GRIN))
        ride(c, f, (0, -2.75, 1.52), (0, -2.35, 1.50), (0, 0, 1.70), (0, 0, 1.66), 33, focus=(0, -.1, 1.55), sh=.6)
    return fr


def tuple_c(v):
    return ("c", *v)


# ============================================================================================== 4. he arrives
def arrive(d, T0):
    c = camera(3); sky("#0c2a5a", "#02040c", "#ff7a28"); lane(2, 6.2, 1.2, 3, .5, on=False); key3(ke=560, re=1300, re2=1100, y=.6)
    P = skid(HF); Z = Zip(10, 1, 1.2); G = [bot(), bot()]; dust = Puffs(16, "#d09a60", 2)

    def fr(f, t):
        p, u = Z.key(f, [(1.0, 13, 0), (-1.0, 6.0, 0), (0, .15, 0), (0, .15, 0), (0, .15, 0)]); j = NOW["j"]
        k = math.exp(-NOW["s"] / .16) if j < 2 else 0
        if j < 2:
            P.key(f, at=tuple(p), face=heading(u) * .6, **running(env(t), 1.0), visor=1.0, **MAD)
        else:
            q = go(0, 0, 1, .55); v = go(0, 0, 1, 0)
            P.key(f, at=(0, .15, 0), face=.55 * q * (NOW["j"] == 2) + .20 * (NOW["j"] == 3), hip=(0, 0, -.22 * q), hipr=(.12 * q, 0, 0), bend=(.18 * q, 0, -.2 * q), footR=(-.20, -.42 * q, .085), footL=(.18, .28 * q, .085), handR=("c", -.40, -.20, .95), handL=("c", .52 * q + .28 * (1 - q), .10, 1.10), headr=(-.10, go(0, 0, .10, -.12), -.25 * q), ear=(go(1.0, 1.0, .5, 0), .1), visor=v, **(MAD if j == 2 else dict(smile=.35, press=.2, worry=-.8, brow=(-.75, -.2), squint=.35)))
        dust.key(f, hitat(2), (0, .3, .1), reach=(2.4, 1.6, .9), size=(.35, .95), life=1.1, span=.05, spread=(.4, .2, .05), a=.32)
        for i, b in enumerate(G):
            b.key(f, at=((-1.5, 1.6)[i], (7.4, 8.4)[i], 0), brk=at_(.5 + .5 * i), push=((-1.5, 1.5)[i], -1.0, 2.6))
        ride(c, f, (0, -2.9, 1.05), (0, -2.25, 1.42), (0, 2, 1.35), (0, 1, 1.66), 30, focus=tuple(p + Vector((0, 0, 1.3))))
    return fr


def volley(d, T0):
    c = camera(5); sky("#141a4a", "#02030a", "#ff6a1a"); lane(3, 6.8, 2.6, 2, .4, tower=False); key3("#ffc89a", 700, "#ff5a18", 1200, "#38b8d8", 900, y=2)
    G = [(bot(), rivetgun(), (i - 2) * .92, 1.9 + .5 * (i % 2)) for i in range(5)]; M_ = [Muzzle(g, 1.7, 1, 3, e=170, every=2, last=10, dur=1, seed=i * 3) for i, (_, g, _, _) in enumerate(G)]

    def fr(f, t):
        for i, ((b, g, x, y), m) in enumerate(zip(G, M_)):
            n = (NOW["s"] * FPS) % 2; q = T(x + .10, y - .32 + .05 * (n < 1), 1.22) @ R(0, 0, -.04 * x) @ R(.02 * (n < 1), 0, 0)
            b.key(f, at=(x, y, 0), bend=(.10, 0, -.15), footR=(-.16, .20, .085), footL=(.14, -.22, .085), **hold(g, q, f)); m.key(f, q, (0, 1), speed=90)
        ride(c, f, (-.5, -1.9, .85), (.5, -1.6, 1.0), (-.1, 2, 1.50), (.1, 2, 1.55), 24, focus=(0, 1.9, 1.3))
    return fr


def dash(d, T0):
    """he is standing behind them with an arm round one of their shoulders"""
    c = camera(3); sky("#0c2450", "#02030a", "#ff7a28"); lane(3, 6.4, 1.8, 2, .4, on=False); key3(ke=560, re=1200, re2=1000, y=.4)
    P = skid(("relax", "fist")); G = [(bot(), rivetgun()), (bot(), rivetgun())]; Z = Zip(8, 3)

    def fr(f, t):
        p, u = Z.key(f, [(2.6, 5.0, 0), (.05, .10, 0), (.05, .10, 0)])
        for i, (b, g) in enumerate(G):
            x = (-.60, .66)[i]; look_ = go(0, 1) * (.9, -.9)[i]
            b.key(f, at=(x, -.05, 0), face=(.05, -.05)[i], headr=(0, go(0, 1) * (.2, -.2)[i], look_), **hold(g, T(x + .08, -.40, 1.18) @ R(.10, 0, 0), f))
        P.key(f, at=tuple(p), face=.0, handR=("c", -.44, .02, 1.56), poleR=(-.7, .5, -.6), handL=("c", .30, -.10, .98), headr=(0, go(.05, .16), go(.1, .25)), hipr=(0, .05, 0), ear=(go(.7, .0), .12), **dict(smile=.9, press=.1, squint=.35, brow=(go(-.2, .9), -.2)))
        ride(c, f, (.1, -2.95, 1.50), (0, -2.65, 1.55), (0, 0, 1.62), (0, 0, 1.68), 30, focus=(0, 0, 1.5))
    return fr


def paper(d, T0):
    c = camera(5); sky("#1a1a4c", "#02030a", "#ff6a1a"); lane(5, 7.0, 1.6, 3, .45, on=False); key3(ke=700, re=1500, re2=1100, y=2.4, d=1.15)
    P = skid(HF); Z = Zip(12, 4, 1.25); AT = [(1.5, 8.0), (-1.2, 6.0), (1.25, 4.2), (-.95, 2.6)]; G = [bot() for _ in range(8)]; B_ = [Bits(12, i) for i in range(4)]
    PT = [(2.6, 11, 0), (1.0, 7.4, 0), (-.8, 5.4, 0), (.75, 3.5, 0), (-.30, 1.5, 0)]

    def fr(f, t):
        p, u = Z.key(f, PT)
        for i in range(4):
            x, y = AT[i]; B_[i].key(f, i, (x, y - .2, 1.3), (np.sign(x) * 1.5, -1, 2))
            for m in (0, 1):
                xx = x + (0, .95 * (-1) ** i)[m]; yy = y + (0, .55)[m]
                G[i * 2 + m].key(f, at=(xx, yy, 0), face=heading(Vector((p.x - xx, p.y - yy, 0))) * .7 if hitat(i) < 0 else .3, **({} if hitat(i) >= 0 else BUP if m else {}), brk=at_(i + .1 * m), push=(np.sign(x) * (1.6 + m), -.8 - m, 2.9), burst=1.5)
        P.key(f, at=tuple(p), face=heading(u) * .75, **running(env(t), 1.0), visor=1.0, **RAGE)
        ride(c, f, (.2, -2.2, 1.05), (0, -2.0, 1.0), (0, 3, 1.60), (0, 3, 1.55), 30, focus=tuple(p + Vector((0, 0, 1.2))))
    return fr


# ============================================================================================ 5. the one, first
def one(d, T0):
    c = camera(2.4); sky("#10204a", "#02030a", "#3a7ab0", gz=4); lane(6, 6.4, 2.0, 3, .3, on=False); key3("#ffd9b8", 420, "#ff7a30", 700, "#48c8e0", 1000, "#10162c", .8, y=1)
    L = lost(); wreck(34, (-2.4, 2.4, .2, 9), 3); em = Puffs(8, "#5a5a6a", 6); G = [bot() for _ in range(3)]

    def fr(f, t):
        em.key(f, t + .8, (0, 3.5, .2), reach=(2.6, 1.0, 1.4), size=(.5, 1.2), life=3, spread=(2, .8, .1), a=.28)
        h = go(0, 0, 0, 1)
        L.key(f, at=(0, 1.0, 0), headr=(go(.30, .30, 0, .08), go(0, .05, .18, .10), 0), handR=("c", -.29, -.03, .82), handL=tuple_c(mix_((.29, -.03, .82), (.05, -.27, 1.18), h)), poleL=(1, .3, -.6))
        for i, b in enumerate(G):
            b.key(f, at=((-1.5, 1.45, -.8)[i], (3.6, 4.4, 5.8)[i], 0), face=(.4, -.4, .2)[i], brk=at_(0) + .10 * i, push=((-2, 2, -1)[i], .4, 2.6))
        ride(c, f, (0, -2.6, 1.30), (0, -1.35, 1.52), (0, 1, 1.42), (0, 1, 1.62), 34, focus=(0, .85, 1.6), sh=.5)
    return fr


# =============================================================================================== 6. the hammer
def carry(H, P, f, G):
    follow(H, G, f)
    return dict(**rod(G @ T(0, 0, -.10), "R", 1.16), **rod(G @ T(0, 0, .30), "L", 1.16))


def moss_(d, T0):
    c = camera(3); sky("#16244a", "#02030a", "#ff7a28"); lane(8, 6.6, 1.4, 3, .5, on=False); key3(ke=640, re=1400, re2=900, y=.4)
    P = moss(HF); H = hammer(); X_ = Blast((0, 6, .3), 2.4, 14, 5, e=1100); G = [bot(), bot()]

    def fr(f, t):
        X_.key(f, at_(0)); k = go(0, 1)
        M = T(-.36, -.42, 1.02) @ R(.12, -.42 - .12 * NOW["J"], 0)
        P.key(f, at=(0, .2, 0), face=.06, handR=tuple_c((-.30, -.30, 1.06)), headr=(go(.15, -.05), go(.05, -.10), 0), hip=(0, 0, -.03 * NOW["J"]), handL=tuple_c(mix_((.42, -.20, .92), (.16, -.42, 1.10), k)), poleL=(1, .3, -.5), **(COLD if NOW["j"] == 0 else dict(smile=.6, press=.2, worry=-.7, brow=(-.6, .1), squint=.4)))
        w = P.hw["R"].translation; follow(H, T(w.x, w.y, w.z) @ R(.25, -.52, .1) @ T(0, 0, -.02), f)
        for i, b in enumerate(G):
            b.key(f, at=((-1.5, 1.6)[i], 4.6, 0), brk=at_(0), push=((-2, 2)[i], -1, 3.2))
        ride(c, f, (.2, -3.0, .95), (0, -2.55, 1.10), (0, 0, 1.55), (0, 0, 1.62), 30, focus=(0, 0, 1.6))
    return fr


def smash(d, T0):
    c = camera(5); sky("#2a1a40", "#04030a", "#ff6a1a"); lane(9, 7.4, 1.6, 3, .4, tower=False); key3(ke=850, re=1600, re2=1000, y=2, d=1.2)
    P = moss(HF); H = hammer(); K = Tank("#3a3a3e", True, True, seed=3, load=False); B_ = Bits(26, 4, 1.8); X_ = Blast((.6, 4.0, 1.3), 1.25, 13, 9, e=1100); G = [bot(), bot()]

    def fr(f, t):
        a = at_(1); hit = on(1, 0, 1, .025); sm = max(0, a)
        B_.key(f, 1, (.1, 2.0, 1.5), (0, -1.5, 3)); X_.key(f, at_(1))
        tur = T(0, -.10, 1.16) if a < 0 else T(1.9 * sm, .7 * sm, 1.16 + 5.2 * sm - 4.2 * sm * sm) @ R(1.5 * sm, 2.4 * sm, 1.2 * sm)
        K.key(f, T(.2, 3.1, -.10 * hit) @ R(.10 * hit, 0, .12), run=0, yaw=0, shot=hitat(0), tur=tur)
        A_ = T(-.55, .95, 1.5) @ R(on(1, .75, -1.15, .03) if hitat(1) >= 0 else go(.2, .9), 0, 0) @ T(0, 0, .15)
        P.key(f, at=(-.55, .75, 0), face=PI - .55, hipr=(on(1, -.15, .30, .03), 0, 0), handR=("c", -.12, -.42, on(1, 1.75, 1.05, .03)), handL=("c", .12, -.44, on(1, 1.80, 1.08, .03)), footR=(-.2, -.3, .085), footL=(.2, .25, .085), **RAGE)
        w = (P.hw["R"].translation + P.hw["L"].translation) / 2; fw = Matrix.Rotation(PI - .55, 4, "Z")
        follow(H, T(*w) @ fw @ R(on(1, -.55, 1.75, .028), 0, 0) @ T(0, 0, -.12), f)
        for i, b in enumerate(G):
            b.key(f, at=((1.7, 2.4)[i], (1.7, 4.6)[i], 0), face=-.5, **({} if hitat(1) >= 0 else {}), brk=at_(1), push=(1.6, -1.2, 3.2))
        ride(c, f, (.75, -3.5, 1.15), (.6, -3.0, 1.05), (.05, 2, 1.65), (.1, 2, 1.85), 27, focus=(0, 1.8, 1.4))
    return fr


def flip(d, T0):
    """a tank comes over the top"""
    c = camera(6); sky("#241a48", "#03030a", "#ff6a1a"); lane(10, 7.6, 1.4, 3, .45, tower=False); key3(ke=900, re=1600, re2=1100, y=3, d=1.3)
    K = [Tank("#3a3a3e", True, False, seed=i, load=False) for i in range(2)]; P = skid(HF); Z = Zip(10, 6, 1.3); G = [bot() for _ in range(6)]; S1 = Puffs(12, "#b08a5c", 4)
    X_ = [Blast((1.9, 7.6, .4), 1.8, 14, 5, e=1300), Blast((-1.0, 2.0, .3), 1.9, 14, 6, e=1300)]
    PT = [(0, 13, 0), (1.5, 8.0, 0), (1.9, 5.2, 0), (-1.55, 3.4, 0), (-.95, .2, 0)]

    def fr(f, t):
        p, u = Z.key(f, PT); a = max(0, at_(1)); q = go(0, 0, 0, 1)
        P.key(f, at=tuple(p), face=heading(u) * .7 * (1 - q), **merge(running(env(t), 1 - .85 * q)), visor=1, **(RAGE if NOW["j"] < 3 else COLD))
        y, z = 6.6 - 3.0 * a, 7.4 * a - 5.6 * a * a; ang = 3.5 * min(1, a / 1.25); ln = z < .75 and a > .4
        K[0].key(f, T(-.35 - .5 * a, y, max(z, .0 if a < .3 else 1.05)) @ T(0, 0, .7) @ R(ang if a < 1.25 else PI, .25 * a, .3 * a) @ T(0, 0, -.7), run=3 * a, shot=hitat(0), lift=-.02)
        K[1].key(f, T(2.4, 10, 0) @ R(on(1, 0, -.0), 0, .1), shot=hitat(1) if hitat(1) >= 0 else 99)
        X_[0].key(f, at_(1)); X_[1].key(f, at_(3)); S1.key(f, hitat(3), (-1.0, 2.6, .2), reach=(3, 2, 1.2), size=(.6, 1.3), life=1.3, span=.05, spread=(1.2, .8, .1), a=.45)
        for i, b in enumerate(G):
            at = [(-1.2, 3.3), (-.2, 2.6), (-1.9, 2.0), (1.9, 5.6), (2.9, 6.6), (1.4, 7.6)][i]; bb = 3 if i < 3 else 1
            b.key(f, at=(*at, 0), headr=(-.5 * (i < 3) * go(0, 0, 1, 1), 0, 0), **(BUP if i < 3 and NOW["j"] == 2 else {}), brk=at_(bb), push=((-1.5, 1.8, -2, 1.5, 2, -1)[i], -1.6, 3.0), burst=1.4)
        ride(c, f, (.4, -3.2, .8), (.2, -2.7, .75), (0, 3, 2.0), (0, 3, 1.6), 25, focus=(0, 2.5, 1.5))
    return fr


# ================================================================================================= 7. Vesper
def moon(c_="#1c1450", g_="#8a6aff"):
    sky(c_, "#03020c", g_, gz=6, gr=8)
    o = lathe([(0, 0), (3.2, 0), (3.2, .1), (0, .1)], glow("#e8e2ff", .95), (3.4, 44, 13.5), 60, (PI / 2, 0, 0)); o.visible_diffuse = o.visible_glossy = False


VK = dict(key="#e8e0ff", ke=560, rim="#ff7a30", re=900, rim2="#8a7aff", re2=1400, amb="#141030", a=.9)


def drop(d, T0):
    c = camera(4); moon(); lane(11, 6.6, 2.0, 3, .35, on=False, win="#ffb25a"); key3(**VK, y=1)
    V = vesper(HF); Q = Chunks(26, pbr("#7a5a42", .9), (.05, .24), 3); S1 = Puffs(14, "#8a7a9a", 5); G = [bot(), bot(), bot()]

    def fr(f, t):
        z = on(1, 0, 0) if hitat(1) >= 0 else 3.6 - 3.2 * NOW["p"] ** 1.4; l_ = on(1, 0, 1, .04)
        V.key(f, at=(0, 1.0, z), face=.25 * l_, spread=go(1.0, .75) if NOW["j"] == 0 else on(1, 1.0, .35, .10), flap=-.2 * (1 - l_), hip=(0, 0, -.42 * l_), hipr=(.45 * l_, 0, 0), footR=(-.22, -.20, .085) if l_ > 0 else (-.10, .15, .02), footL=(.24, .26, .085) if l_ > 0 else (.12, .28, .10), handR=("c", -.28 - .1 * l_, -.42, .92), handL=("c", .46, .10, 1.10), headr=(-.35 * l_ - .1, 0, -.2 * l_), **COLD)
        Q.key(f, at_(1), (0, 1.0, .05), (0, 0, 2.4), spread=.7, vs=2.2); S1.key(f, hitat(1), (0, 1.0, .1), reach=(3, 1.6, .7), size=(.4, 1.0), life=1.1, span=.04, spread=(.5, .3, .05), a=.5)
        for i, b in enumerate(G):
            b.key(f, at=((-1.35, 1.4, .5)[i], (2.4, 2.8, 4.4)[i], 0), headr=(-.6 * (hitat(1) < 0), 0, 0), brk=at_(1), push=((-3, 3, 1)[i], .8, 2.4))
        ride(c, f, (0, -2.9, .85), (0, -2.4, .95), (0, 1, 1.95), (0, 1, 1.25), 28, focus=(0, .9, 1.2))
    return fr


def wings(d, T0):
    c = camera(3); moon("#241664"); lane(11, 6.6, 2.4, 3, .35, on=False); key3(**VK, y=.4)
    V = vesper(("fist", "point")); fe = Puffs(6, "#6a5a8a", 5)

    def fr(f, t):
        s = go(1.0, 1.08) if NOW["j"] else on(0, .15, 1.0, .06); fe.key(f, t + .3, (0, 1.6, .2), reach=(2, .6, 1), size=(.4, .9), life=2, spread=(1, .3, .1), a=.25)
        V.key(f, at=(0, .35, 0), spread=s, flap=.12 * NOW["J"], handR=("c", -.36, -.10, .92), handL=tuple_c(go((.34, -.10, .95), (.10, -.52, 1.40))), poleL=(1, .2, -.6), headr=(go(.10, .02), go(.06, -.10), 0), **COLD)
        ride(c, f, (0, -2.75, 1.35), (0, -2.2, 1.50), (0, .3, 1.62), (0, .3, 1.68), 27, focus=(0, .2, 1.6))
    return fr


def clash(d, T0):
    c = camera(4); moon(); lane(12, 6.6, 1.8, 3, .35, on=False); key3(**VK, y=.6)
    P, V = skid(HF), vesper(HF); Z = Zip(9, 5); B_ = [Bits(8, i) for i in range(2)]
    PT = [(-2.4, 4.4, 0), (-.52, .55, 0), (-.40, .75, 0)]

    def fr(f, t):
        p, u = Z.key(f, PT); q = go(0, 1); B_[0].key(f, 0, (.05, .35, 1.42), (0, -1, 1)); B_[1].key(f, 1, (.10, .30, 1.12), (0, -1, 1))
        P.key(f, at=tuple(p), face=PI / 2 - .45, hipr=(.22, 0, 0), hip=(0, 0, -.06), footR=(-.14, .34, .085), footL=(.14, -.26, .085), handR=("c", *mix_((-.05, -.50, 1.42), (-.32, -.05, 1.20), q)), handL=("c", *mix_((.26, -.12, 1.22), (.06, -.52, 1.18), q)), headr=(-.1, 0, .30), ear=(.7, 0), visor=1, **RAGE)
        V.key(f, at=(.62, .60, 0), face=-PI / 2 + .45, spread=go(.62, .85), flap=go(-.5, .3), hipr=(.06, 0, 0), footR=(-.16, -.20, .085), footL=(.16, .30, .085), handR=("c", *mix_((-.10, -.44, 1.30), (-.10, -.46, 1.10), q)), handL=("c", *mix_((.10, -.44, 1.46), (.2, -.30, 1.30), q)), headr=(0, 0, -.30), **COLD)
        ride(c, f, (-.1, -2.6, 1.15), (.1, -2.25, 1.30), (.03, .5, 1.50), (.05, .5, 1.52), 30, focus=(0, .5, 1.45))
    return fr


def stop(d, T0):
    c = camera(2.2); moon("#2a1a70"); lane(12, 6.6, 3.0, 2, .3, tower=False); key3(**VK, y=0)
    V = vesper(("relax", "flat"))

    def fr(f, t):
        k = go(0, 1)
        V.key(f, at=(0, 0, 0), face=-.05, spread=.12, handL=tuple_c(mix_((.32, -.12, 1.0), (.26, -.42, 1.40), k)), rotL=hand_m("L", (.10, 0, 1), (0, -1, .1)) if k > .5 else None, poleL=(1, .2, -.5), headr=(go(.05, -.03), go(.05, -.12), .05), open=.7 + .4 * NOW["J"], worry=go(-.3, .8), brow=go((-.3, -.3), (.4, .4)), wide=.4)
        ride(c, f, (-.05, -1.75, 1.62), (-.04, -1.42, 1.63), (.02, 0, 1.70), (.03, 0, 1.68), 34, focus=(0, -.1, 1.68), sh=.8)
    return fr


def past(d, T0):
    c = camera(4); moon(); lane(13, 6.4, 1.6, 3, .4, on=False); key3(**VK, y=1.4)
    P, V = skid(HF), vesper(("relax", "relax")); Z = Zip(12, 7, 1.3); G = [bot() for _ in range(5)]; B_ = [Bits(10, i) for i in range(2)]
    PT = [(.6, 12, 0), (-1.0, 8.4, 0), (.62, 3.4, 0), (-.55, .55, 0), (-.95, -3.4, 0)]

    def fr(f, t):
        p, u = Z.key(f, PT); tw = go(0, 0, 1, 1)
        P.key(f, at=tuple(p), face=heading(u) * .8, **running(env(t), 1.0), visor=1.0, **RAGE)
        V.key(f, at=(.55, 1.5, 0), face=PI * .92 * (1 - tw) + .15 * tw, spread=go(.35, .35, .9, .25), flap=go(0, 0, .6, 0), bend=(0, go(0, 0, -.22, 0), 0), handR=("c", -.40, -.20, 1.10 + .2 * go(0, 0, 1, 0)), handL=("c", .42, -.25, 1.10), headr=(0, 0, go(0, 0, .3, -.35)), **(FEAR if NOW["j"] == 2 else SAD))
        for i, b in enumerate(G):
            bb = (0, 0, 1, 1, 2)[i]; x, y = ((-1.4, 9.2), (-.2, 10), (1.3, 5.6), (.1, 6.8), (-1.3, 4.2))[i]
            b.key(f, at=(x, y, 0), brk=at_(bb), push=(np.sign(x + .01) * 1.8, -1.2, 3.0), burst=1.4)
        for i in (0, 1):
            B_[i].key(f, i, ((-1.0, 8.8, 1.2), (.9, 5.2, 1.2))[i])
        ride(c, f, (.1, -2.7, 1.20), (.25, -2.2, 1.40), (0, 2, 1.60), (.25, 2, 1.62), 28, focus=(.3, 1.5, 1.5))
    return fr


# ======================================================================================== 8. every street
def walker(d, T0):
    c = camera(7); sky("#3a1430", "#05020a", "#ff6a18"); lane(14, 8.4, 2.0, 3, .5, on=False); key3(ke=950, re=1800, re2=1000, y=4, d=1.5)
    W1 = Walker(1.0); P = skid(HF); Z = Zip(12, 8, 1.4); X_ = [Blast((-2.6, 3.4, .1), .95, 13, 2, e=900), Blast((2.7, 4.0, .1), 1.0, 13, 3, e=900), Blast((.3, 7.8, 4.4), 2.3, 16, 4, e=2800, rocks=26)]; G = [bot() for _ in range(3)]
    PT = [(2.4, 11, 0), (-1.0, 3.2, 0), (1.6, 4.4, .2), (-.35, 4.7, 4.55)]

    def fr(f, t):
        p, u = Z.key(f, PT); j = NOW["j"]
        for i in range(3):
            X_[i].key(f, at_(i))
        W1.key(f, (0, 6.6, 0), go(0, .2, 0), 4.3 - go(0, 0, .5), tilt=(go(.22, .30, -.25), go(0, .14, -.2), 0), fire=1.4)
        P.key(f, at=tuple(p), face=heading(u) if j < 2 else PI, **(running(env(t), 1.0) if j < 2 else dict(handR=("c", -.15, -.35, 1.75), handL=("c", .35, .2, 1.2), footR=(-.15, .2, .25), footL=(.12, -.1, .4), ear=(.8, 0))), visor=1, **RAGE)
        for i, b in enumerate(G):
            b.key(f, at=((-2.4, 2.5, -1.4)[i], (6.2, 7.0, 9)[i], 0), **BUP, brk=at_((1, 1, 2)[i]), push=((-1.5, 1.5, 0)[i], -1, 3))
        ride(c, f, (0, -3.6, .7), (0, -3.0, .65), (0, 4, 2.55), (0, 4, 2.75), 25, focus=(0, 5, 2.4), sh=1.4)
    return fr


def chain(d, T0):
    """the whole street, one after another"""
    c = camera(7); sky("#2a1444", "#04020a", "#ff5a18"); lane(15, 7.8, .8, 3, .5, on=False); key3(ke=900, re=1700, re2=1100, y=4, d=1.35)
    G = [bot() for _ in range(9)]; K = Tank("#3a3a3e", True, False, seed=3, load=False); X_ = [Blast((x, y, .3), s, 13, i, e=1100) for i, (x, y, s) in enumerate(((1.5, 11, 1.9), (-1.6, 8.5, 1.8), (1.4, 6.0, 1.9), (-1.4, 3.8, 1.7), (1.1, 1.8, 1.5)))]
    H = moss(HF); hm = hammer(); V = vesper(HF)

    def fr(f, t):
        for i, x in enumerate(X_):
            x.key(f, at_(i * .5))
        for i, b in enumerate(G):
            bb = (i // 2) * .5; x, y = (((.8, 2.1)[i % 2]) * (1 if (i // 2) % 2 == 0 else -1), 10.6 - 2.25 * (i // 2) + .3 * (i % 2))
            b.key(f, at=(x, y, 0), **BUP, brk=at_(bb), push=(-np.sign(x) * 1.0, -1.6, 3.6), burst=1.5)
        a = max(0, at_(1)); K.key(f, T(2.2 + .4 * a, 7.4, 1.4 * a - 2.2 * a * a if a < .63 else 0) @ R(0, min(1.35, 2.2 * a), .2), shot=99)
        q = go(-.5, .9, 1.6); H.key(f, at=(-2.0, 5.6, 0), face=.2, bend=(.1, 0, go(.7, -.7, .6)), handR=("c", -.2, -.45, 1.2), handL=("c", .2, -.45, 1.2), **RAGE)
        w = (H.hw["R"].translation + H.hw["L"].translation) / 2; follow(hm, T(*w) @ R(0, 0, q) @ R(1.5, 0, 0), f)
        V.key(f, at=(.4, 8.6, go(2.6, 3.2, 2.2)), face=go(.4, -.4, .2), spread=1.0, flap=go(.5, -.4, .5), hipr=(.6, go(.2, -.2, 0), 0), footR=(-.1, .5, .2), footL=(.1, .6, .15), headr=(-.5, 0, 0), handR=("c", -.4, .1, 1.1), handL=("c", .4, .1, 1.1), **COLD)
        ride(c, f, (0, -2.6, 1.9), (0, -2.0, 1.6), (0, 4, 1.7), (0, 4, 1.6), 25, focus=(0, 4, 1.4), sh=1.5)
    return fr


def legs(d, T0):
    """the machine comes down behind him, and he does not look"""
    c = camera(4); sky("#3a1230", "#05020a", "#ff6a18"); lane(16, 9.0, 2.6, 3, .45, tower=False); key3(ke=560, re=1700, re2=1000, y=.6)
    P = skid(HF); W1 = Walker(.92); X_ = [Blast((0, 8, .8), 3.4, 16, 3, e=2400, rocks=26), Blast((-2.2, 6.0, .2), 1.8, 13, 5, e=1200)]; S1 = Puffs(14, "#a8784e", 6)

    def fr(f, t):
        k = go(.35, 1); X_[0].key(f, at_(1)); X_[1].key(f, at_(.5)); S1.key(f, hitat(1), (0, 6, .2), reach=(5, 2, 2), size=(.8, 1.8), life=1.3, span=.05, spread=(2, .6, .1), a=.4)
        W1.key(f, (.3, 8.0, 0), .2, 4.2 - 2.9 * k, tilt=(.30 * k, .55 * k, 0), fire=1 - k)
        w = walk(env(t) + .2, 1.2, 2 * BEAT, .2, 1.0)
        P.key(f, at=(0, 1.0 - .35 * (NOW["j"] + NOW["e"]), 0), hip=w["hip"], hipr=w["hipr"], bend=(.05, 0, w["bend"][2]), footR=w["footR"], footL=w["footL"], fpR=w["fpR"], fpL=w["fpL"], headr=(.12, go(.05, -.08), 0), ear=(.25, .05), visor=go(1, 0), **COLD)
        ride(c, f, (.1, -2.5, 1.05), (0, -2.15, 1.25), (0, 1, 1.62), (0, 1, 1.60), 30, focus=(0, .5, 1.5), sh=1.3)
    return fr


# ================================================================================================= 9. the hit
def again(d, T0):
    c = camera(2.2); sky("#0e1c44", "#02030a", "#ff6a28", gz=3); lane(17, 6.4, 2.6, 3, .3, on=False); key3("#ffd9b8", 420, "#ff6a28", 1000, "#48c8e0", 900, "#10162c", .8, y=1)
    L = lost(); P = skid(("fist", "fist")); fi = [Blast((-1.8, 5, .1), 1.3, 12, 3, e=500), Blast((1.9, 6.4, .1), 1.5, 12, 4, e=500)]; wreck(20, (-2.6, 2.6, 2.6, 9), 5)

    def fr(f, t):
        fi[0].key(f, at_(0)); fi[1].key(f, at_(1)); h = go(0, 0, 1, 1)
        L.key(f, at=(.22, 1.5, 0), face=-.12, headr=(go(.2, .05, .05, .22), go(0, -.10, .15, .22), 0), handR=("c", -.29, -.05, .82), handL=tuple_c(mix_((.29, -.03, .82), (.05, -.27, 1.18), h)), poleL=(1, .3, -.6))
        P.key(f, at=(-.46, .12, 0), face=PI - .55, handR=("c", -.30, -.10, .95), handL=("c", .30, -.10, .95), headr=(0, 0, go(.1, .1, .2, 0)), shrug=.6 * NOW["J"], ear=(go(.3, .1, .3, .9), .1), **MAD)
        ride(c, f, (.12, -2.15, 1.50), (.22, -1.25, 1.56), (.10, 1.4, 1.55), (.20, 1.4, 1.62), 34, focus=(.2, 1.35, 1.6), sh=.6)
    return fr


def charge(d, T0):
    c = camera(2.8); wall("#7a1408", "#0a0203", y=20, w=60, h=30, z=6, glow="#ff8a28", gx=0, gz=2, gr=5); cobbles("#5a3a2c", .5); key3("#ffd0a0", 460, "#ff5a18", 1200, "#ffb040", 1000, "#2a0c08", .8, y=0)
    P = skid(HF); r = np.random.default_rng(3); m = [glow(k, 1.8) for k in ("#ffd070", "#ff8a1c", "#ff4a08")]
    S_ = [(cyl((0, 0, 0), (0, 0, 1), .012, m[i % 3], 6, r2=.002), r.uniform(.45, 1.5), r.uniform(0, 6.28), r.uniform(0, 1), r.uniform(.6, 1.6)) for i in range(46)]

    def fr(f, t):
        g = env(t)
        for o, rad, a, ph, l_ in S_:
            q = (ph + 2.6 * g) % 1; put(o, T(rad * math.cos(a), -1.2 + 6.5 * q, 1.35 + rad * math.sin(a) * 1.2) @ R(-PI / 2, 0, 0) @ Matrix.Diagonal((1, 1, l_, 1)), f)
        fist = go(0, 1); w = running(g, 1.0, .42); w.update(handR=("c", *mix_((-.36, .30, 1.20), (-.16, -.44, 1.52), fist)), poleR=(-1, .3, -.2), headr=(-.42, go(.05, -.06), 0))
        P.key(f, at=(0, .3, 0), **w, visor=0, **{**RAGE, "open": .7})
        ride(c, f, (.05, -2.0, 1.35), (0, -1.62, 1.45), (0, .1, 1.48), (0, 0, 1.52), 31, focus=(0, -.25, 1.5), sh=1.5, roll=.06)
    return fr


def hit(d, T0):
    c = camera(4); sky("#1a1240", "#02020a", "#ff6a20"); lane(17, 6.8, 2.6, 3, .3, on=False); key3("#ffd9b8", 640, "#ff6a28", 1500, "#48c8e0", 1000, y=1.2)
    L = lost(); P = skid(HF); B_ = [Bits(26, 3, 1.6), Bits(18, 5, 1.4)]; Z = Zip(10, 3, 1.4); X_ = Blast((.8, 6.4, .8), 1.9, 15, 7, e=1900); Q = Chunks(22, pbr("#8f6a50", .9), (.08, .30), 4)

    def fr(f, t):
        p, u = Z.key(f, [(-1.4, -2.6, 0), (-.42, .78, 0), (-.42, .78, 0)]); a = max(0, at_(0)); a = min(a, .9) * .62
        B_[0].key(f, 0, (.05, .95, 1.55), (0, 1, 2)); B_[1].key(f, 1, (.4, 5.2, 1.2), (0, -2, 2)); X_.key(f, at_(1)); Q.key(f, at_(1), (.4, 5.4, 1.2), (0, -2, 2), spread=.5, vs=2)
        w = 1 - math.exp(-a / .12); y = 1.30 + 4.6 * a; z = max(.16, .95 + .8 * a - 1.5 * a * a)
        M = T(.12 + .3 * a, y, z) @ R(-1.25 * w, .25 * w, .5 * w) @ T(0, 0, -.95)
        L.beat = 0; L.key(f, base=M, handR=("c", -.45, -.45 * w, 1.35 + .1 * w), handL=("c", .42, -.50 * w, 1.40), footR=(-.2, -.45 * w, .22), footL=(.2, -.35 * w, .15), headr=(-.5 * w, .3 * w, 0), brk=a, keep=("hips", "chest", "head", "mask", "slit", "rag", "uaR", "faR", "handR", "thR", "shR", "footR", "thL", "shL", "footL"), push=(1.2, .2, 3.0))
        P.key(f, at=tuple(p), face=PI - .18, hipr=(.34, 0, 0), bend=(.05, 0, .45), hip=(0, 0, -.06), footR=(-.2, -.40, .085), footL=(.18, .42, .10), handR=("c", -.02, -.54, 1.36), poleR=(-1, .2, -.1), handL=("c", .36, .22, 1.12), headr=(-.15, 0, 0), ear=(1.0, 0), **RAGE)
        ride(c, f, (1.35, -2.0, 1.05), (1.15, -1.75, 1.05), (.0, 1.4, 1.42), (.05, 2, 1.35), 27, focus=(0, 1.2, 1.4), sh=1.8)
    return fr


def laugh(d, T0):
    c = camera(3); works("#8a1a08", "#ff8a28"); key3("#ffc890", 520, "#ff5a18", 1600, "#ffa04a", 1300, "#2a0c08", .8, y=1.6, z=2.2, d=1.3)
    M_ = foreman(); X_ = [Blast((-2.4, 6, .5), 2.0, 13, 3, e=900), Blast((2.5, 7, .5), 2.2, 13, 5, e=900)]

    def fr(f, t):
        X_[0].key(f, at_(0)); X_[1].key(f, at_(2)); h = math.exp(-((NOW["s"] * FPS) % 5) / 1.8)
        up = go(.2, 1, 1, .1)
        M_.key(f, (0, 1.6, 0), 0, bend=(-.22 * up - .05 * h, go(.05, -.05, .05, 0), 0), headr=(-.55 * up + .15 * h + go(0, 0, 0, .25), go(.1, -.14, .14, .2), 0), handR=mix_((-.50, -.45, .35), (-.95, -.30, 1.05), up), handL=mix_((.50, -.45, .35), (.95, -.30, 1.05), up), clawR=-1.2 * up, clawL=-1.2 * up, eye=(go(.5, .75, .75, .4), go(.5, .75, .75, .1)), tilt=go(.2, -.45, -.45, .3), fire=1.3 + 1.2 * h)
        ride(c, f, (0, -1.6, 1.85), (0, -1.05, 2.20), (0, 1.5, 2.45), (0, 1.5, 2.62), 32, focus=(0, 1.4, 2.5), sh=1.2)
    return fr


# ============================================================================================= 10. the inside
def quiet(c="#0c1c3c", g_="#2a5a8a"):
    wall(c, "#010208", y=16, w=50, h=26, z=5, glow=g_, gx=0, gz=1.0, gr=4.5, mid=.3); cobbles("#4e4a50", .5)
    world("#0e1830", .7)


LIE = T(0, .75, .30) @ R(-PI / 2 + .42, 0, 0) @ T(0, 0, -.55)  # propped against rubble, his face to us


def rubble(seed=3):
    r = np.random.default_rng(seed); m = pbr("#7a5e4c", .9, bump=(6, .5, .03), var=.25)
    for i in range(26):
        s = r.uniform(.10, .42); x, y = r.normal(0, .9), 1.05 + abs(r.normal(0, .5)) + .2 * abs(r.normal())
        cube((x, y, s * .35), (s, s * r.uniform(.5, 1), s * r.uniform(.5, 1)), m, s * .10, tuple(r.uniform(-.6, .6, 3)))


def sit(a=0.0):
    """on the ground with his back on the stones"""
    return T(0, .55, -.62) @ R(-.30 + a, 0, 0)


SEAT = dict(footR=(-.16, -.66, .74), footL=(.18, -.60, .74), kneeR=(-.2, -.6, 1), kneeL=(.25, -.6, 1), handR=("c", -.40, -.14, .84))


def mask(d, T0):
    c = camera(2.0); quiet(); rubble(); light("AREA", (-1.4, -1.6, 2.0), (0, .4, .8), 90, "#cfe4ff", .8); light("AREA", (1.6, 1.8, 1.8), (0, .4, .8), 190, "#ff8a48", .7); light("AREA", (-1.7, 1.7, 1.6), (0, .4, .8), 170, "#4ac0e8", .7)
    L = lost(); L2 = lost().wear(rook_spec()); L.beat = L2.beat = 0; B_ = Bits(6, 3, .5); S1 = Puffs(5, "#8a9ab0", 4)
    for o in L.P.values():
        pass

    def fr(f, t):
        a = max(0, hitat(2)); hang_ = go(0, .10, 0, 0); hr = (go(.32, .28, .24, .16), go(.10, .16, .08, .12), 0)
        L2.key(f, base=sit(), **SEAT, handL=("c", .40, -.10, .84), headr=hr, off=("uaL", "faL", "handL") + (("head",) if NOW["j"] < 2 else ()), blink=1.0, frown=.2, brow=(.1, .1), worry=.4)
        L.key(f, base=sit(), **SEAT, handL=("c", .40, -.10, .84), headr=hr, off=tuple(k for k in L.P if k not in (("mask", "slit", "head") if NOW["j"] < 2 else ("mask", "slit"))))
        for k in ("mask", "slit"):
            M = L.Hd @ Matrix.Scale(L.s / L.s, 4)
            if NOW["j"] >= 2:
                M = T(.10 * a, -.55 * a, -2.2 * a * a) @ M @ R(1.6 * a + .1, .4 * a, 0)
            else:
                M = M @ T(0, 0, -.006 * NOW["J"]) @ R(0, hang_ + .05 * NOW["J"], 0)
            if M.translation.z < .06:
                M.translation.z = .06
            put(L.P[k], M, f)
        B_.key(f, go_i(0, 1, 2, 2), tuple(L.Hd @ Vector((.12, -.12, .03))), (0, -.4, .6)); S1.key(f, a if NOW["j"] >= 2 else -1, tuple(L.Hd @ Vector((0, -.2, 0))), reach=(.4, .4, .3), size=(.08, .20), life=1.0, spread=(.1, .05, .1), a=.16)
        p = L.Hd.translation
        ride(c, f, (.10, -1.55, .98), (.02, -1.10, .98), (0, p.y, p.z - .02), (0, p.y, p.z), 40, focus=tuple(p + Vector((0, -.14, 0))), sh=.5)
    return fr


def go_i(*v):
    return v[min(len(v) - 1, NOW["j"])]


def inside(d, T0):
    c = camera(1.8); quiet("#0a1830", "#285078"); rubble(); light("AREA", (-1.2, -1.5, 1.9), (0, .4, .8), 90, "#ffe6cc", .8); light("AREA", (1.6, 1.8, 1.8), (0, .4, .8), 170, "#ff9a58", .7); light("AREA", (-1.7, 1.7, 1.6), (0, .4, .8), 150, "#4ac0e8", .7)
    L2 = lost().wear(rook_spec()); L2.beat = .25

    def fr(f, t):
        L2.key(f, base=sit(), **SEAT, handL=("c", .40, -.10, .84), headr=(go(.16, .12, .08, .05), go(.12, .10, .10, .08), 0), off=("uaL", "faL", "handL"), blink=1.0, frown=.25, worry=.5, brow=(.15, .15))
        p = L2.Hd.translation
        ride(c, f, (.0, -.85, 1.00), (0, -.52, .98), (0, p.y, p.z - .015), (0, p.y, p.z - .01), 42, focus=tuple(p + Vector((0, -.14, 0))), sh=.35, hand=.10)
    return fr


def eyes(d, T0):
    c = camera(1.8); quiet("#141a3c", "#ff7a30"); light("AREA", (-1.0, -1.6, 2.2), (0, 0, 1.6), 80, "#ffe2c4", .8); light("AREA", (1.5, 1.4, 2.0), (0, 0, 1.6), 200, "#ff7a30", .7); light("AREA", (-1.5, 1.4, 2.0), (0, 0, 1.6), 190, "#48c0e8", .7)
    P = skid(("relax", "relax")); P.beat = .35

    def fr(f, t):
        P.key(f, at=(0, 0, 0), headr=(go(.05, .08, .14, .20), go(0, .05, -.05, .04), 0), ear=(go(0, .2, .6, 1.0), go(0, .1, .25, .35)), look=(0, -.12), shrug=go(0, .2, .4, 0), wide=go(0, .8, 1.0, .6), squint=0, worry=go(-.8, .2, .9, 1.1), brow=go((-.6, -.6), (.6, .6), (.8, .8), (.4, .4)), open=go(0, .25, .40, .18), frown=go(.3, .3, .5, .9))
        ride(c, f, (.05, -1.45, 1.62), (0, -.92, 1.66), (0, 0, 1.70), (0, 0, 1.685), 36, focus=(0, -.10, 1.70), sh=.5, hand=.1)
    return fr


def all_(d, T0):
    """the whole street of them"""
    c = camera(6); sky("#0e2048", "#02030a", "#ff8a48", gz=2); lane(18, 7.6, 1.4, 3, .35, on=False); key3("#dfe8ff", 620, "#ff8a40", 1100, "#48c0e8", 1100, "#121a34", .9, y=2.4, d=1.2)
    AT = [(-.62, .55, .3), (.72, .95, -.3), (-1.55, 2.2, .5), (.05, 2.5, 0), (1.75, 2.7, -.5), (-.75, 4.1, .2), (.95, 4.5, -.2), (-2.0, 5.2, .4), (2.2, 5.9, -.3)]
    G = []
    for i, a in enumerate(AT):
        b = Bot(rust=.5).wear(someone(i)); b.beat = .3; G.append(b)
    M_ = [dup(bot().P["mask"]) for _ in AT]; wreck(26, (-2.6, 2.6, .2, 8), 9); S1 = Puffs(8, "#6a7a92", 4)
    for b_ in list(bpy.data.objects):
        pass

    def fr(f, t):
        S1.key(f, t + .8, (0, 5, .2), reach=(3, 1, 1.4), size=(.6, 1.4), life=3, spread=(2.4, 1, .1), a=.25)
        for i, (b, (x, y, a)) in enumerate(zip(G, AT)):
            w = go(*[1.0 if k >= i % 4 else 0.0 for k in range(4)]); r_ = i % 2
            b.key(f, base=T(x, y, -.62) @ R(0, 0, a) @ R(.0 - .10 * r_, 0, 0), footR=(-.2, -.5, .74), footL=(.22, -.42, .74), kneeR=(-.6, -.5, 1), kneeL=(.6, -.5, 1), handR=("c", -.42, -.1, .84) if not (i % 3 == 0) else tuple_c(mix_((-.42, -.1, .84), (-.17, -.24, 1.62), w)), handL=("c", .42, -.12, .84), headr=(.45 - .5 * w, .1 * (-1) ** i, .3 * (-1) ** i * w), blink=1 - w, worry=.9, brow=(.5, .5), wide=.4 * w, open=.25 * w, frown=.4)
            put(M_[i], T(x + .45 * (-1) ** i, y - .45, .10) @ R(PI / 2 - .25, .3 * i, i * 1.3) @ Matrix.Scale(1.1, 4), f)
        ride(c, f, (0, -1.35, 1.10), (0, -2.9, 2.30), (0, 1.5, .85), (0, 2.6, .95), 28, focus=(0, 1.6, .9), sh=.5)
    return fr


def knew(d, T0):
    c = camera(2.4); moon("#221858", "#7a6ae0"); lane(12, 6.8, 2.6, 2, .3, tower=False); key3(**{**VK, "ke": 420}, y=0)
    V = vesper(("hold", "relax")); b_ = bot(); m, m2 = dup(b_.P["mask"]), dup(b_.P["slit"])

    def fr(f, t):
        V.key(f, at=(0, 0, 0), face=.05, spread=go(.5, .25, .08, .0), handR=("c", *go((-.30, -.12, 1.0), (-.05, -.42, 1.16), (-.05, -.42, 1.16), (-.05, -.40, 1.12))), rotR=("ch", 1.2, 0, .5), poleR=(-1, .3, -.6), handL=("c", .30, -.10, .92), headr=(go(-.05, .32, .32, .05), go(.05, .12, .12, -.05), go(0, -.1, -.1, .1)), blink=go(0, 0, .6, 0), open=go(0, 0, .35, 0), worry=1.0, brow=(.35, .35), sleepy=.2)
        w = V.hw["R"].translation; Q = T(w.x + .05, w.y - .06, w.z + .05) @ R(-.25, 0, .15 + .25 * NOW["J"]) @ Matrix.Scale(.92, 4); put(m, Q, f); put(m2, Q, f)
        ride(c, f, (0, -2.0, 1.42), (0, -1.55, 1.56), (0, 0, 1.46), (0, 0, 1.60), 34, focus=(0, -.15, 1.55), sh=.5)
    return fr


# ============================================================================================ 11. standing still
def dawn():
    wall("#e08a5a", "#2a2858", y=46, w=100, h=54, z=13, glow="#ffd8a0", gx=0, gz=3, gr=9, mid=.34)


def rookbot():
    """what the Foreman left of him: an iron body, his own head, one arm"""
    L = lost().wear(rook_spec(), helm=False, ears=.34); L.beat = .3
    L.NO = ("uaL", "faL", "handL")
    return L


def still(d, T0):
    c = camera(5); dawn(); lane(18, 7.4, 2.6, 3, .1, on=False); rubble(); wreck(24, (-2.8, 2.8, -.2, 8), 9); world("#8a6a78", .7)
    light("AREA", (-2.6, -3, 3.2), (0, .5, .8), 460, "#ffe0c8", 1.6); light("AREA", (.5, 5.5, 3.6), (0, .5, .8), 1200, "#ffa868", 1.6); light("AREA", (-3.2, 3, 2.6), (0, .5, .8), 420, "#7a8aff", 1.2)
    L, P, H, V = rookbot(), skid(("relax", "relax")), moss(("relax", "relax")), vesper(); hm = hammer(); S1 = Puffs(10, "#e8b090", 5)

    def fr(f, t):
        S1.key(f, t + 1, (0, 4, .3), reach=(3, 1, 1.4), size=(.6, 1.5), life=3.4, spread=(2.5, 1, .1), a=.25)
        L.key(f, base=sit(), **SEAT, handL=("c", .4, -.1, .84), headr=(.40, .18, 0), off=L.NO, blink=1.0, worry=.4)
        k = go(0, 1, 1, 1)
        P.key(f, at=(-.62, .10, 0), face=1.05, hip=(0, 0, -.46 * k), hipr=(.12 * k, 0, 0), bend=(.14 * k, 0, 0), footR=(-.14, .34 * k, .085 + .03 * k), footL=(.16, -.22 * k, .085), fpR=.9 * k, handR=("c", -.16, -.40, 1.02 + .02 * k), handL=("c", .20, -.44, 1.0), headr=(.30 * k, go(0, 0, .1, .1), .1), ear=(go(.1, .5, .9, 1.0), .25), **SAD)
        H.key(f, at=(1.35, 3.0, 0), face=-.45, handR=("c", -.30, -.34, 1.02), handL=("c", .10, -.42, 1.04), headr=(go(.1, .1, .4, .4), 0, 0), **SAD); follow(hm, T(1.12, 2.52, .42) @ R(PI, 0, .3) @ T(0, 0, -.7), f)
        V.key(f, at=(-1.45, 3.3, 0), face=.45, spread=0.0, headr=(go(0, .1, .3, .3), 0, 0), **SAD)
        ride(c, f, (.0, -3.7, 1.65), (-.1, -3.0, 1.35), (-.12, 1, 1.35), (-.15, .8, 1.15), 30, focus=(-.2, .5, 1.0), sh=.35, hand=.1)
    return fr


def close_set():
    dawn(); rubble(); cobbles("#7a6458", .6); world("#8a6a78", .7)
    light("AREA", (-1.6, -2.0, 2.2), (0, .4, .9), 150, "#ffe2cc", .9); light("AREA", (.8, 2.8, 2.0), (0, .4, .9), 380, "#ffa060", .8); light("AREA", (-1.8, 1.8, 1.8), (0, .4, .9), 170, "#8a90ff", .8)


def beside(P, f, x=-.52, **k):
    """on his knees next to him"""
    return P.key(f, **{**dict(at=(x, .16, 0), face=.62, hip=(0, 0, -.44), hipr=(.05, 0, 0), footR=(-.14, .36, .115), footL=(.16, -.20, .085), fpR=.9, handR=("c", -.10, -.38, 1.06), handL=("c", .30, -.36, 1.10)), **k})


def still2(d, T0):
    c = camera(2.2); close_set(); L, P = rookbot(), skid(("relax", "relax")); P.beat = .3
    tear = [ell_(.0055, pbr("#cfe8ff", .04, coat=1)) for _ in range(2)]

    def fr(f, t):
        L.key(f, base=sit(), **SEAT, handL=("c", .4, -.1, .84), headr=(.30, .05, .10), off=L.NO, blink=1.0, worry=.4, brow=(.1, .1))
        beside(P, f, headr=(go(.15, .25, .36, .42), go(-.05, -.12, -.16, -.18), .25), ear=(go(.6, .8, 1.0, 1.1), .3), blink=go(0, 0, 0, 1.0), **SAD, open=go(.1, .25, .05, 0), look=(.25, -.25))
        for i, o in enumerate(tear):
            u = hitat(1 + i); q = min(1, max(0, u) / 1.0); H_ = P.headM
            put(o, H_ @ T((.050, -.036)[i], -.112 + .010 * q, -.028 - .085 * q) @ Matrix.Scale(1 if 0 <= u < 1.0 else 1e-4, 4), f); o.keyframe_insert("scale", frame=f)
        ride(c, f, (-.16, -1.95, 1.12), (-.20, -1.60, 1.12), (-.22, .3, 1.14), (-.24, .3, 1.14), 35, focus=(-.35, .05, 1.2), sh=.35, hand=.1)
    return fr


def breath(d, T0):
    c = camera(2.0); close_set(); L, P = rookbot(), skid(("relax", "relax")); P.beat = .4; L.beat = .5; S1 = Puffs(5, "#ffe0c8", 3)

    def fr(f, t):
        h = go(0, 0, 1, 1); wk = go(0, 1, 1, 1)
        L.key(f, base=sit(.10 * wk), **{**SEAT, "handR": tuple_c(mix_((-.40, -.14, .84), (-.02, -.27, 1.18), h))}, handL=("c", .4, -.1, .84), poleR=(-1, .3, -.6), headr=(go(.30, .02, .02, -.02), .05, go(.10, -.10, -.25, -.30)), off=L.NO, blink=go(1, .25, 0, 0), smile=go(0, 0, .3, .8), open=go(0, .45, .1, 0), worry=.7, brow=(.4, .4), look=(-.15 * wk, 0))
        beside(P, f, -.60, headr=(go(.42, .10, .05, .05), go(-.18, .05, 0, -.10), .30), ear=(go(1.0, .2, -.1, 0), .15), blink=go(1, 0, 0, 0), wide=go(0, 1, .5, .2), worry=.9, brow=go((.2, .2), (.9, .9), (.7, .7), (.5, .5)), open=go(0, .5, .3, .25), smile=go(0, .2, .8, 1.0), look=(.2, -.1))
        S1.key(f, hitat(1), tuple(L.Hd @ Vector((0, -.18, -.04))), reach=(.2, .5, .3), size=(.06, .20), life=1.3, spread=(.03, .03, .02), a=.5)
        ride(c, f, (-.16, -1.85, 1.10), (-.18, -1.55, 1.10), (-.18, .3, 1.12), (-.20, .3, 1.12), 35, focus=(0, .15, 1.05), sh=.5, hand=.1)
    return fr


# ================================================================================================ 12. now run
def up(d, T0):
    c = camera(4); wall("#c83a14", "#1a0610", y=46, w=100, h=54, z=13, glow="#ffc060", gx=0, gz=3, gr=9, mid=.34); lane(18, 8.6, 3.6, 3, .2, on=False); key3("#ffe0c0", 620, "#ff6a18", 1700, "#ffb040", 1300, "#3a1410", .8, y=.8, d=1.1)
    P, H, V = skid(HF), moss(HF), vesper(HF); hm = hammer(); G = []
    for i, (x, y) in enumerate(((-.62, 2.7), (.70, 2.9), (-2.1, 3.3), (2.3, 3.4), (.05, 4.1), (-1.4, 4.4), (1.6, 4.6))):
        b = Bot(rust=.5).wear(someone(i)); G.append((b, x, y))
    X_ = [Blast((-3.0, 8, .5), 2.4, 14, 3, e=1500), Blast((3.0, 8, .5), 2.4, 14, 5, e=1500)]

    def fr(f, t):
        k = go(0, 1, 1, 1); X_[0].key(f, at_(1)); X_[1].key(f, at_(2)); r = go(0, 0, 1, 1); s = go(0, 0, 0, 1)
        P.key(f, at=(0, .15, 0), face=0, hip=(0, 0, -.36 * (1 - k)), hipr=(.35 * (1 - k), 0, 0), footL=(.14 + .02 * k, -.16, .085), footR=(-.14 - .02 * k, .14, .085), handR=("c", -.33, -.10, .95), handL=("c", .33, -.10, .95), headr=(go(.55, .22, .10, .08), go(.0, .08, 0, -.06), 0), ear=(go(.8, .25, .1, .35), .05), visor=s, worry=-1.0, brow=(-.85, -.85), squint=.35, press=.3, frown=.4)
        H.key(f, at=(1.12, 1.35, 0), face=-.18, handR=("c", -.28, -.32, 1.06), handL=("c", .36, -.24, .96), headr=(go(.3, .1, 0, 0), 0, 0), **COLD); w = H.hw["R"].translation; follow(hm, T(*w) @ R(.15, .50 * (1 - r) + .32 * r, 0), f)
        V.key(f, at=(-1.15, 1.35, 0), face=.18, spread=go(.0, .1, 1.0, .95), handR=("c", -.34, -.10, .94), handL=("c", .34, -.12, .94), headr=(go(.3, .1, 0, 0), 0, 0), **COLD)
        for i, (b, x, y) in enumerate(G):
            q = go(0, 0, 1, 1); b.key(f, at=(x, y, 0), face=-.10 * x, hip=(0, 0, -.36 * (1 - q)), hipr=(.5 * (1 - q), 0, 0), headr=(.4 * (1 - q), 0, 0), **({"handR": ("c", -.34, -.12, 1.70), "poleR": (-1, .3, -.4)} if i % 2 == 0 and NOW["j"] == 3 else {}), worry=-.8, brow=(-.5, -.5), frown=.3, open=.5 * s)
        ride(c, f, (0, -2.5, .95), (0, -2.9, 1.05), (0, 1, 1.45), (0, 1, 1.72), 27, focus=(0, .2, 1.5), sh=1.1)
    return fr


def last(d, T0):
    """the Foreman takes one step back"""
    c = camera(4); works("#5a1208", "#ff7a20"); key3("#ffc890", 520, "#ff5a18", 1300, "#ffa04a", 1000, "#260c08", .8, y=2.2, z=1.8, d=1.3)
    M_ = foreman(); P = skid(HF); Z = Zip(14, 9, 1.3); G = [bot() for _ in range(4)]; B_ = [Bits(24, 4, 2.0)]; X_ = Blast((0, 6.2, 1.8), 2.8, 16, 3, e=3200, rocks=26)
    PT = [(-1.6, -7, 0), (-1.2, -4.5, 0), (1.25, 1.6, 0), (-1.3, 1.4, 0), (-.25, 2.15, .95)]

    def fr(f, t):
        p, u = Z.key(f, PT); j = NOW["j"]; b_ = go(0, .5, 1.0, 1.0); hit_ = on(3, 0, 1, .04)
        M_.key(f, (0, 3.0 + .45 * b_, 0), 0, bend=(-.10 * b_ - .30 * hit_, go(0, .06, -.08, .1), 0), headr=(go(.05, .22, .20, 0) - .7 * hit_, go(.05, .15, -.15, .2), go(0, -.45, .45, 0)), handR=go((-.60, -.2, .1), (-.75, -.55, .7), (-.62, -.70, .95), (-1.0, .1, 1.2)), handL=go((.60, -.2, .1), (.75, -.55, .7), (.62, -.70, .95), (1.0, .1, 1.2)), clawR=-1.2 * b_, clawL=-1.2 * b_, eye=(go(.45, 0, 0, 0), go(.45, 0, 0, 0)), tilt=go(.25, -.5, -.6, -.6), fire=go(1, .7, .5, 2.5), footR=(-.22, .3 * b_, .09))
        P.key(f, at=tuple(p), face=heading(u) if j < 3 else PI, **(running(env(t), 1.0) if j < 3 else dict(hipr=(.30, 0, 0), handR=("c", -.05, -.54, 1.42), poleR=(-1, .2, -.1), handL=("c", .38, .25, 1.10), footR=(-.12, .35, .20), footL=(.14, .10, .40), headr=(-.3, 0, 0), ear=(1.0, 0))), visor=1, **RAGE)
        for i, b in enumerate(G):
            x, y = ((1.5, 1.9), (-1.7, 1.7), (2.6, 3.0), (-2.7, 3.1))[i]; b.key(f, at=(x, y, 0), brk=at_((1, 2, 1.5, 2.5)[i]), push=(np.sign(x) * 1.6, .6, 3.2), burst=1.6)
        B_[0].key(f, 3, (0, 2.5, 2.2), (0, -2, 2)); X_.key(f, at_(3))
        ride(c, f, (.1, -2.6, 1.0), (0, -2.0, 1.15), (0, 3, 1.95), (0, 3, 2.15), 33, focus=(0, 2.4, 2.0), sh=1.8)
    return fr


globals()["moss_shot"] = moss_
