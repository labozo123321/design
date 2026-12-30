"""The battle: shots that cut in on a beat inside the 24 cards. Nobody poses here, things happen to people."""
from machines import *
import shots
from shots import *

# name: (card it cuts into, first beat, beat it ends on)
INS = dict(s01a=("s01", 0, 2), s01b=("s01", 2, 9), s02a=("s02", 0, 2), s05b=("s05", 2, 9), s07b=("s07", 2, 9), s12b=("s12", 2, 9), s13b=("s13", 2, 9), s14b=("s14", 2, 9), s15b=("s15", 2, 9),
           s16a=("s16", 0, 2), s17b=("s17", 2, 9), s18b=("s18", 2, 9), s19a=("s19", 0, 2), s20a=("s20", 0, 2))


def frames(name):
    p, a, b = INS[name]
    out = []
    for f in range(SH[p]["frames"]):
        groove.at(p, f)
        if a <= NOW["j"] < b:
            out.append(f)
    return out


def ride(c, f, a, b, ta, tb, lens=30, j0=0, n=2, focus=None, shake_=1.0, fstop=None):
    """the camera jumps along its way on every beat, creeps in between, and takes the blast in the shoulder"""
    u = max(0, NOW["j"] - j0 + (NOW["e"] - 1) * (NOW["j"] > j0) + .22 * NOW["p"]) / n
    J = math.exp(-NOW["s"] / .11) * shake_; q = math.cos(2 * PI * NOW["s"] / .11); sg = 1 if NOW["k"] % 2 else -1
    p, t = Vector(a).lerp(Vector(b), u), Vector(ta).lerp(Vector(tb), u)
    cam_key(c, f, tuple(p + Vector((.018 * J * q * sg, 0, .022 * J * q))), tuple(t + Vector((.03 * J * q * sg, 0, .05 * J * q))), lens, focus=focus or tuple(t), roll=.012 * sg + .02 * J * q * sg, hand=.15, seed=NOW["k"] % 5)


def big(key="#ffd9a8", ke=620, rim="#ff6a20", re=900, rim2="#ff9a3a", re2=700, amb="#2a1408", a=.7, y=2.5):
    world(amb, a * 1.25)
    light("AREA", (-2.6, -3.0, 4.2), (0, y - .4, 1.1), ke * 1.9, key, 1.8)
    light("AREA", (4.2, y + 4, 4.2), (0, y, 1.0), re, rim, 1.6)
    light("AREA", (-4.2, y + 4, 3.6), (0, y, 1.0), re2, rim2, 1.6)


def tommy(i=0, hands=HH):
    """one of ours"""
    S_ = F.spec(name=f"tom{i}", seed=i + 25, **GERS[(i + 1) % 4])
    P = Troop(S_, dict(top=KHAKI, mat=linen(("#6a6236", "#74683c")[i % 2], dirt=.5), pants="#5a5230", shoe="#1a120c", sole="#0c0806", fat=(1.05, 1.0)[i % 2], loose=1.10), None, "#5a3a1e", s=1.02, hs=1.11, hands=hands, web=leather("#8a7a4a"))
    helm_can(P, helm_mat(("#4c4a28", "#55502e")[i % 2], True)); ammo(P, 1 if i % 2 else -1); neckcloth(P, ("#3a5a7a", "#8a5a2a")[i % 2]); gloves(P)
    return P


class Volley:
    """rounds that arrive exactly on their beat"""

    def __init__(self, hits, src=(.3, -2.6, 1.1), col="#ffd890"):
        self.h, self.src = hits, Vector(src); m = glow(col, 18)
        self.t = [[cyl((0, 0, 0), (0, 0, 1.0), .010, m, 8) for _ in range(2)] for _ in hits]
        self.d = [Chunks(7, pbr("#7a7466", .9), (.012, .040), i + 3) for i in range(len(hits))]; self.p = [Puffs(3, "#9a8e7c", i + 40) for i in range(len(hits))]

    def key(self, f):
        for i, (b, to) in enumerate(self.h):
            s = hitat(b); e = Vector(to); s0 = self.src * 1.0; s0.x *= (-1) ** i; d = e - s0; Q = d.to_track_quat("Z", "Y").to_matrix().to_4x4()
            for k, o in enumerate(self.t[i]):
                u = .72 + (s * FPS - k * 2) * .24
                on = 0 < u < 1.35 and s * FPS > -3
                put(o, Matrix.Translation(s0 + d * u + Vector((.05 * k, 0, .03 * k))) @ Q @ Matrix.Scale(1 if on else 1e-4, 4), f); o.keyframe_insert("scale", frame=f)
            self.d[i].key(f, leap(s) if 0 <= s < 1.2 else -1, e, (0, -.6, 1.2), spread=.03, vs=1.3)
            self.p[i].key(f, s if 0 <= s < 1.2 else -1, e + Vector((0, -.12, 0)), reach=(.25, .25, .3), size=(.08, .20), life=.7, span=.05, spread=(.05, .05, .05), a=.5)


def lid(P):
    """his helmet, ready to come off"""
    return helmet_prop(True)


def redstreet(seed=1, ground="#5a4640", W=6.0, c="#8a2c08"):
    night(c, "#0a0302", "#ff7a20", ("#6a3a2a", "#5a3024", "#7a4a34"), seed=seed, lit_=.3, ground=ground, W=W)


UPH = dict(handR=("c", -.33, -.10, 1.66), handL=("c", .33, -.10, 1.66), poleR=(-1, .4, -.4), poleL=(1, .4, -.4))


def s01a(d, T0):
    c = camera(4)
    redstreet(3); big()
    P = [german(i, ("flat", "flat")) for i in (1, 0, 3, 2)]
    X = [Blast((-.2, 4.3, .1), 2.1, 15, 1, e=1100, rocks=22), Blast((1.0, 3.0, .1), 1.55, 13, 2, e=900, rocks=20), Blast((-1.7, 6.5, .5), 1.8, 12, 4)]
    W_ = [(0, (-.75, 2.4, 0), (-.75, -1.3, 3.7), (-1.9, .5, .6)), (0, (.35, 3.2, 0), (.35, -1.2, 4.4), (PI * 1.5, .2, -.4)), (1, (.95, 1.9, 0), (-.9, -.9, 3.6), (-1.7, -1.1, .5)), (1, (-.1, 4.9, 0), (-.8, -.6, 4.4), (-PI * 1.4, 0, 1))]

    def fr(f, t):
        X[0].key(f, leap(hitat(0))); X[1].key(f, leap(hitat(1)) if hitat(1) >= 0 else -1); X[2].key(f, hitat(.5))
        for i, (p, (b, at, v, tn)) in enumerate(zip(P, W_)):
            s = hitat(b)
            fling(p, f, b, at, v, tn, face=(.3, -.4, .2, 0)[i], alive={**UPH, **SHOCK_}, i=i, g=7.5)
        ride(c, f, (0, -2.9, 1.05), (0, -2.2, 1.0), (0, 3, 1.95), (0, 3, 1.9), 30, 0, 2, focus=(0, 2.4, 1.2))
    return fr


def s01b(d, T0):
    """a man seen from behind, walking into it: we do not get to see who"""
    c = camera(3)
    n0 = set(bpy.data.objects); redstreet(1)
    piv = link(bpy.data.objects.new("turned", None))
    for o in set(bpy.data.objects) - n0 - {piv}:
        if o.parent is None:
            o.parent = piv
    piv.rotation_euler.z = PI
    world("#1c0c06", .5); light("AREA", (2.2, -4.5, 3.6), (0, 0, 1.2), 900, "#ff7a28", 1.4); light("AREA", (-2.4, -4.5, 3.2), (0, 0, 1.2), 900, "#ff9a40", 1.4); light("AREA", (1.5, 3.5, 3.5), (0, 0, 1.2), 170, "#8a9ad8", 1.6)
    H = leo(HH, under=True); g1, g2 = sten(), sten()
    X = [Blast((-.9, -3.6, .2), 1.9, 14, 5, e=1300), Blast((1.1, -3.9, .3), 2.1, 14, 6, e=1300), Blast((.1, -6, .3), 2.6, 14, 7, e=1200)]
    G1 = german(0, ("flat", "flat"))

    def fr(f, t):
        g = T0 + env(t); X[0].key(f, leap(hitat(2))); X[1].key(f, leap(hitat(3)) if hitat(3) >= 0 else -1); X[2].key(f, hitat(2.5))
        w = walk(g, 1.0, 2 * BEAT, .1, 1.0); y = .3 - .22 * (NOW["j"] - 2 + NOW["e"])
        fling(G1, f, 3, (.95, -3.0, 0), (.45, 1.0, 3.6), (1.8, .4, .3), face=PI, alive={**UPH, **SHOCK_}, i=2)
        H.key(f, at=(0, y, 0), hip=w["hip"], hipr=w["hipr"], bend=(.02, 0, w["bend"][2]), footR=w["footR"], footL=w["footL"], fpR=w["fpR"], fpL=w["fpL"], headr=(.02, 0, go(0, 0, .3, -.3)), **upright(g1, (-.36, y - .16, 1.27), f, "R", -.30, -.05), **upright(g2, (.36, y - .16, 1.27), f, "L", .30, -.05))
        ride(c, f, (.0, 2.95, 1.10), (0, 2.4, 1.0), (0, 0, 1.55), (0, 0, 1.55), 30, 2, 2, focus=(0, .2, 1.3))
    return fr


def s02a(d, T0):
    c = camera(5)
    redstreet(6, W=7.0); big(ke=700)
    K = Tank(seed=1); A_ = [tommy(0), tommy(1)]; q = [sten(), sten()]
    X = [Blast((-2.0, 9.0, .5), 2.2, 14, 1, e=1300), Blast((2.2, 8.0, .5), 2.2, 14, 3, e=1300)]
    O_ = tommy(2, ("fist", "point"))

    def fr(f, t):
        g = T0 + env(t); u = NOW["j"] + NOW["e"] + .12 * NOW["p"]
        X[0].key(f, leap(hitat(0))); X[1].key(f, leap(hitat(1)) if hitat(1) >= 0 else -1)
        y = 7.0 - 1.35 * u
        M = T(.10, y + .5, 0) @ R(0, 0, .16)
        K.key(f, M, run=1.35 * u, yaw=-.30 + .10 * u, lift=-.08, shot=hitat(1) if hitat(1) >= 0 else hitat(0), rock=.05 * NOW["J"], dusty=1, now=.8 + t)
        O_.key(f, base=M @ T(.26, .12, .92), handR=("c", -.30, -.18, 1.24), handL=("c", .30, -.50, 1.52), rotL=hand_m("L", (0, -1, .25), (0, -.2, -1)), headr=(0, 0, .1), **YELL)
        for i, (P, x, y0) in enumerate(((A_[0], -1.12, 3.5), (A_[1], 1.30, 4.1))):
            yy = y0 - 1.1 * u; w = walk(g, 2.0, BEAT * 4 / 3, .3 + .4 * i, 1.4); z = .05 * abs(math.sin(2 * PI * g / (BEAT * 4 / 3)))
            P.key(f, at=(x, yy, z), hip=w["hip"], hipr=(.16, 0, 0), bend=(.10, 0, 0), footR=w["footR"], footL=w["footL"], fpR=w["fpR"], fpL=w["fpL"], headr=(-.18, 0, 0), **two(q[i], T(x - .06, yy - .30, 1.10 + z) @ R(0, 0, .25) @ R(-.05, 0, 0), f), **YELL)
        ride(c, f, (-.5, -3.0, .75), (-.3, -2.4, .65), (.1, 4, 2.0), (.1, 3.5, 1.95), 30, 0, 2, focus=(0, 4.2, 1.2))
    return fr


def s05b(d, T0):
    c = camera(5)
    wall("#c8603a", "#1a1030", y=60, w=140, h=70, z=14, glow="#ffc070", gx=6, gz=3, gr=10, mid=.33)
    plane((0, 16, 0), 80, 60, ground_mat("#3a2a20", "#5a4028")); skyline(34, "#3a1c28", 70, seed=5, h=(2, 4), tower=5)
    big("#ffe0b8", 620, "#ff8a4a", 900, "#8a7aff", 500, "#2a1828")
    K = [Tank(seed=i, hatch=i == 1) for i in range(3)]; AT = ((-1.30, 3.7, .62), (.55, 7.0, .62), (2.6, 10.6, .62)); A_ = tommy(1, ("flat", "flat"))
    ON = ((2, 3.0), (2.5, 3.5), (2, 3))

    def fr(f, t):
        g = T0 + env(t)
        for i, (k, (x, y, r)) in enumerate(zip(K, AT)):
            last = min([hitat(b) for b in ON[i] if hitat(b) >= 0] or [9]); q = math.exp(-last / .14)
            k.key(f, T(x, y, 0) @ R(0, 0, r) @ T(0, .10 * q, 0), run=-.10 * q, lift=-.24, shot=last, rock=.05 * q)
        A_.key(f, at=(.46, .55, -.42 - .09 * NOW["J"]), face=-.30, bend=(.20, 0, 0), headr=(.12 * NOW["J"], -.12, 0), shrug=1.0, **easy(A_, "L", ("h", .185, -.03, .030), (-.25, -.05, 1), (-1, 0, -.2), (1, .1, -.5), 1.0), **easy(A_, "R", ("h", -.185, -.03, .030), (.25, -.05, 1), (1, 0, -.2), (-1, .1, -.5), 1.0), open=.15, grin=.9, blink=.8, worry=.9, brow=(.5, .5))
        ride(c, f, (-.2, -3.4, 1.0), (-.1, -2.9, .95), (.5, 4, 1.95), (.5, 4, 1.9), 30, 2, 2, focus=(0, 2.6, 1.2))
    return fr


def s07b(d, T0):
    c = camera(4)
    wall("#12306e", "#02040c", y=50, w=110, h=60, z=12, glow="#3a78d8", gx=0, gz=3, gr=9, mid=.33)
    plane((0, 16, 0), 80, 60, ground_mat("#101c2c", "#1c2c40")); skyline(24, "#060b18", 50, seed=5, h=(2, 4), tower=2, win="#ffae48")
    world("#0c1a3c", .8); light("AREA", (-1.6, -2.6, 2.6), (0, 0, .7), 190, "#b8ccff", 1.2); light("AREA", (4, 7, 4), (0, 4, 1), 1500, "#6a96ff", 1.6); light("AREA", (-4, 7, 3.5), (0, 4, 1), 1100, "#5a88f0", 1.6)
    K = Tank("#4a5052", True, seed=2, hatch=False); L_, W_ = leo(), willy(); G_ = [german(1, HH), german(0, HH)]; q = [rifle(), rifle()]
    sandbags(-1.5, 1.5, -.34, 3, "#4a5266", 3); beam = light("SPOT", (0, 0, 0), (0, 0, 0), 900, "#ffe2a0", .1, angle=.6, blend=.6)

    def fr(f, t):
        g = T0 + env(t); u = NOW["j"] - 2 + NOW["e"] + .15 * NOW["p"]
        x = -2.9 + 1.30 * u; M = T(x, 5.4, 0) @ R(0, 0, PI / 2 - .45)
        K.key(f, M, run=1.3 * u, yaw=go(0, 0, -.5, .35), lift=-.02, rock=.025 * NOW["J"], dusty=.6, now=.8 + t)
        for i, P in enumerate(G_):
            xx = -.5 + 1.15 * i + .55 * u; w = walk(g, 1.0, 2 * BEAT, .5 * i, 1)
            P.key(f, at=(xx, 3.2 + .2 * i, 0), face=PI / 2 - .4, hip=w["hip"], hipr=w["hipr"], footR=w["footR"], footL=w["footL"], fpR=w["fpR"], fpL=w["fpL"], headr=(0, 0, go(0, 0, -.9, .2)), **two(q[i], T(xx + .16, 3.05 + .2 * i, 1.12) @ R(0, 0, PI / 2 - .2) @ R(-.5, 0, 0), f, s=1.0), frown=.4, brow=(-.4, -.4))
        dk = -.10 * go(0, 0, 0, 1) - .05 * NOW["J"]
        L_.key(f, at=(-.30, .0, -.86 + dk), face=.12, bend=(.10, 0, 0), headr=(.06, .10, go(0, 0, .30, -.10)), look=(go(0, 0, .5, -.4), .12), shrug=.6, **mix(MAD, SMIRK, .3))
        W_.key(f, at=(.32, .03, -.92 + dk * 1.3), face=-.12, bend=(.12, 0, 0), headr=(.06, -.08, go(0, 0, -.2, .3)), look=(go(0, 0, -.6, .5), .16), shrug=1.0, **SHOCK_)
        ride(c, f, (0, -2.9, 1.05), (0, -2.45, 1.0), (0, 2, 1.42), (0, 2, 1.40), 30, 2, 2, focus=(0, .1, 1), shake_=.5)
    beam.data.energy = 0
    return fr


def s12b(d, T0):
    c = camera(4)
    night("#6a3408", "#080301", "#ff9a30", ("#6a4430", "#5a3828", "#7a5038"), seed=7, lit_=.3, ground="#5a4638", W=6.4); big("#ffe0b4", 560, "#ff9a30", 800, "#6a8aff", 500, "#221004")
    K = Truck(); P = [german(1, ("flat", "flat")), german(3, ("flat", "flat")), german(0, ("flat", "flat"))]; gr, ring = grenade(2.2); ring.location = (0, 0, -9)
    X = [Blast((0, 3.9, .1), 1.75, 15, 2, e=1500, rocks=26), Blast((.7, 5.6, 1.1), 2.2, 14, 5, e=1200)]
    W_ = (((-.85, 2.1, 0), (-.8, -1.5, 3.9), (-1.7, .6, .5), .5), ((.85, 2.0, 0), (.75, -1.4, 4.2), (PI * 1.5, -.3, .4), -.5), ((.1, 2.9, 0), (-.1, .5, 5.2), (-PI * 1.5, .2, .3), 0))

    def fr(f, t):
        s = hitat(3); a = leap(s); q = min(1, hitat(2) / .30); b = max(0, min(1, (hitat(2) - .30) / .20))
        p = Vector((-.5 + .5 * q, -.9 + 2.2 * q + .2 * b, .06 + 1.5 * (1 - q) ** 1.0 * (1 + .6 * q) + .16 * math.sin(PI * b)))
        put(gr, Matrix.Translation(p) @ R(5 * q + 1.3 * b, 0, 1.5) @ Matrix.Scale(2.2 if s < 0 else 1e-4, 4), f); gr.keyframe_insert("scale", frame=f)
        X[0].key(f, a if s >= 0 else -1); X[1].key(f, leap(s - .12) if s > .12 else -1)
        h = max(0, 2.6 * a - 4.2 * a * a) if s >= 0 else 0; e = 1 - math.exp(-max(0, a) / .25)
        K.key(f, T(.55, 6.2, h) @ R(.30 * e * (h > 0), .34 * e, .42))
        for i, (P_, (at, v, tn, fa)) in enumerate(zip(P, W_)):
            nz = go(0, 0, 1, 1)
            fling(P_, f, 3, at, v, tn, face=fa, alive=dict(bend=(.16, 0, 0), headr=(.42 * nz, 0, -fa * .5), look=(0, -.4), shrug=.8, handR=("c", -.40, -.16, 1.22), handL=("c", .40, -.16, 1.22), **SHOCK_), i=i, g=7.5)
        ride(c, f, (0, -2.5, 1.20), (0, -2.1, 1.0), (0, 3, 1.72), (0, 3, 1.85), 30, 2, 2, focus=(0, 2.0, 1), shake_=1.4 if s >= 0 else .4)
    return fr


def s13b(d, T0):
    c = camera(4)
    redstreet(1, "#5a4438", 6.4); big()
    P = [german(i, HH) for i in (0, 1, 3, 2)]; q = [rifle() for _ in range(4)]; sandbags(-1.5, 1.5, 3.9, 4, "#7a5a44", 2)
    AT = ((-.62, 1.7, 0), (.62, 2.0, 0), (-.05, 2.9, 0), (1.05, 3.3, 0)); B_ = (2, 2.5, 3, 3.5)
    TN = ((-1.62, .35, .3), (-1.6, -.5, -.3), (-1.65, .2, .2), (-1.6, -.3, 0)); V_ = ((-.35, 1.3, 1.5), (.5, 1.2, 1.7), (-.1, 1.1, 2.0), (.3, 1, 1.4))
    vo = Volley([(b, (x, y - .16, 1.22)) for b, (x, y, _) in zip(B_, AT)]); L_ = [helmet_prop(True) for _ in P]
    X = [Blast((-1.8, 6.6, .3), 1.9, 13, 8, e=1000), Blast((1.8, 7.2, .3), 2.1, 13, 9, e=1000)]

    def fr(f, t):
        g = T0 + env(t); X[0].key(f, leap(hitat(2))); X[1].key(f, leap(hitat(3)) if hitat(3) >= 0 else -1); vo.key(f)
        for i, p in enumerate(P):
            x, y, _ = AT[i]; s = hitat(B_[i]); a = leap(s, beats_after(B_[i]))
            G0 = T(x - .05, y - .30, 1.16) @ R(0, 0, .15) @ R(-.04, 0, 0)
            al = {**two(q[i], G0, f), **YELL, "bend": (.10, 0, 0)} if s < 0 else {}
            fling(p, f, B_[i], AT[i], V_[i], TN[i], face=(.1, -.1, 0, -.2)[i], alive=al, i=i, g=8)
            if s >= 0:
                put(q[i], T(x + .35 * a * (-1) ** i, y - .4 - .8 * a, max(.06, 1.16 + 2.4 * a - 4.5 * a * a)) @ R(5 * a, 2 * a, .4 + 3 * a), f)
            put(L_[i], T(0, 0, -30), f)
        ride(c, f, (0, -2.4, 1.30), (0, -1.8, 1.2), (.1, 2.4, 1.60), (.1, 2.4, 1.52), 30, 2, 2, focus=(0, 2.0, 1))
    return fr


def s14b(d, T0):
    c = camera(5)
    night("#4a1a5a", "#07020c", "#ff7a30", ("#7a3a6a", "#6a3060", "#84446e"), seed=4, lit_=.3, ground="#5a4660", W=7.4); big("#ffe0c0", 700, "#c86aff", 900, "#ff8a3a", 800, "#241030")
    K = Tank("#59605e", True, seed=4); P = [german(3, ("flat", "flat")), german(2, ("flat", "flat"))]
    X = [Blast((-1.6, 4.2, .2), 1.15, 12, 3, e=1200), Blast((.1, 6.0, 1.0), 2.0, 16, 4, e=1700, rocks=30)]; Q = Fire((.15, 4.6, 1.15), 3.0, False, 0, 3, "#ff8a3a")
    for (o, _, _), (col, st) in zip(Q.F, [("#e83a06", 1.1)] * 4 + [("#ff8a12", 1.5)] * 3 + [("#ffc23a", 2.0)] * 3):
        o.data = o.data.copy(); o.data.materials.clear(); o.data.materials.append(glow(col, st))

    def fr(f, t):
        g = T0 + env(t); s = hitat(3); a = max(0, leap(s))
        X[0].key(f, leap(hitat(2))); X[1].key(f, a if s >= 0 else -1)
        r = go(0, 0, 0, 0); M = T(.15, 4.8, .10 * math.exp(-max(0, s) / .1) * (s >= 0)) @ R(0, .05 * math.exp(-hitat(2) / .12), .62)
        tur = None if s < 0 else T(-.3 * a, .9 * a, 1.16 + 3.6 * a - 3.2 * a * a) @ R(-1.1 * a, .8 * a, .5 + 1.2 * a)
        K.key(f, M, run=.3 * min(1, NOW["j"] - 2 + NOW["e"]), yaw=go(0, 0, -.5, -.5), lift=-.05, shot=99, rock=.10 * math.exp(-hitat(2) / .14), tur=tur)
        Q.key(f, g)
        for o, _, _ in Q.F:
            o.hide_render = s < 0; o.keyframe_insert("hide_render", frame=f)
        for i, (p, at, v, tn) in enumerate(((P[0], (.05, 4.6, .95), (-1.0, -2.2, 4.6), (PI * 1.5, .3, .4)), (P[1], (1.35, 3.6, 0), (.35, -1.5, 3.7), (-1.7, .5, .2)))):
            fling(p, f, 3, at, v, tn, face=(.5, -.6)[i], alive=({**UPH, **SHOCK_}), i=i, g=7.0)
        ride(c, f, (-.3, -3.2, 1.0), (-.2, -2.7, .9), (.1, 4, 2.2), (.1, 4, 2.25), 30, 2, 2, focus=(0, 4, 1), shake_=1.5)
    return fr


def s15b(d, T0):
    c = camera(4)
    redstreet(8, "#4a2c28", 6.8, "#9a1a0c"); big("#ffd4a8", 620, "#ff4a20", 900, "#ff8a40", 700, "#2a0804")
    P = [german(i, ("flat", "flat")) for i in (0, 1, 3, 2)] + [officer(1, ("flat", "flat"))]; K = Tank("#4a5052", True, seed=5)
    X = [Blast((-2.0, 7.2, .3), 2.2, 14, 8, e=1300), Blast((1.6, 6.4, .3), 2.2, 14, 9, e=1300)]
    AT = ((-.85, 3.2), (.15, 2.3), (.95, 3.4), (-.35, 4.7), (.62, 5.0))

    def fr(f, t):
        g = T0 + env(t); u = NOW["j"] - 2 + NOW["e"] + .2 * NOW["p"]
        X[0].key(f, leap(hitat(2))); X[1].key(f, leap(hitat(3)) if hitat(3) >= 0 else -1)
        K.key(f, T(.3, 9.6 - .5 * u, 0) @ R(0, 0, .3), run=.5 * u, yaw=go(0, 0, -.6, .5), shot=hitat(3) if hitat(3) >= 0 else 99, rock=.03 * NOW["J"], dusty=1, now=1 + t)
        for i, p in enumerate(P):
            x, y = AT[i]; y -= .95 * u; ph = .23 * i
            fx = dict(YELL, worry=1.0, brow=(.7, .7)) if i % 2 else SHOCK_
            if i == 1 and hitat(3) >= 0:
                fling(p, f, 3, (x, AT[1][1] - .95, 0), (.1, -1.1, 1.7), (PI / 2 * 1.02, .15, .2), g=8, i=1)
            else:
                p.tumble = False; runner(p, f, g, (x, y, 0), face=(.10, 0, -.12, .1, -.05)[i], cad=BEAT * 4 / 3, ph=ph, headr=(-.12, .10 * (-1) ** i, go(0, 0, .5, -.4) * (i in (2, 3))), **fx)
        ride(c, f, (0, -3.0, 1.35), (0, -2.8, 1.2), (.05, 3, 1.72), (.05, 3, 1.66), 30, 2, 2, focus=(0, 2.2, 1))
    return fr


def s16a(d, T0):
    c = camera(5)
    wall("#0e5058", "#010a0e", y=40, w=90, h=50, z=12, glow="#38b0a8", gx=0, gz=3, gr=8, mid=.30); street(("#1c4a50", "#183e44", "#22565a"), "#ffc46a", 9.0, 4.0, 4, .25, 5, "#2a4448", far="#0a2a30")
    big("#ffe6c0", 700, "#3fe0d4", 900, "#ffb860", 500, "#062a2e")
    P = [german(i % 4, ("flat", "flat"), web=False) for i in (1, 0, 3, 2, 1, 0, 3, 2, 1, 0)]; H = leo(HH); q = sten()

    def fr(f, t):
        g = T0 + env(t); u = NOW["j"] + NOW["e"] + .15 * NOW["p"]
        for i, p in enumerate(P):
            x, y = -.62 + .25 * i - .03 * u, 1.35 + .84 * i - .50 * u; w = walk(g, 1.0, 2 * BEAT, .5 * (i % 2), 1.0); b = .04 * NOW["J"] * (-1) ** i
            p.key(f, at=(x, y, 0), face=.04, hip=w["hip"], hipr=w["hipr"], footR=w["footR"], footL=w["footL"], fpR=w["fpR"], fpL=w["fpL"], headr=(.06, .10 * (-1) ** i, .12 * flip() * (-1) ** i), handR=("c", -.37, -.03, 1.70 + b), handL=("c", .37, -.03, 1.70 - b), rotR=hand_m("R", (-.12, 0, 1), (.2, -1, 0)), rotL=hand_m("L", (.12, 0, 1), (-.2, -1, 0)), poleR=(-1, .4, -.4), poleL=(1, .4, -.4), **(dict(frown=.7, worry=.9, brow=(.4, .4)) if i % 3 else dict(DEAD, brow=(.5, .5))))
        x, y = .74 - .05 * u, 1.75 - .50 * u; w = walk(g, 1.0, 2 * BEAT, .2, 1)
        H.key(f, at=(x, y, 0), face=-.35, hip=w["hip"], hipr=w["hipr"], footR=w["footR"], footL=w["footL"], fpR=w["fpR"], fpL=w["fpL"], headr=(0, .06, .1), **two(q, T(x - .16, y - .24, 1.12) @ R(0, 0, -.55) @ R(-.05, 0, 0), f), **SMIRK)
        ride(c, f, (-.15, -2.7, 2.25), (-.1, -2.2, 2.2), (.1, 4, 1.02), (.1, 4, 1.02), 30, 0, 2, focus=(0, 1.8, 1.2), shake_=.7)
    return fr


def room(col="#7a2018", wd="#4a1e14"):
    pw = pbr(col, .8, bump=(4, .3, .02), var=.15)
    cube((0, 4.2, 1.9), (9, .12, 4.4), pw, .0); plane((0, 1, 0), 9, 12, wood("#4a2a1a", .6, 6))
    for z, h in ((.95, .07), (.12, .24)):
        cube((0, 4.11, z), (9, .06, h), wood(wd, .5, 4), .01)
    cube((-.95, 4.10, 2.0), (1.25, .05, .95), wood("#7a4a24", .4, 5), .01); cube((-.95, 4.07, 2.0), (1.12, .02, .82), pbr("#a8946a", .8, bump=(5, .4, .01), var=.5), .002)
    cube((1.05, 4.10, 1.95), (.75, .05, 1.0), wood("#7a4a24", .4, 5), .01); cube((1.05, 4.07, 1.95), (.63, .02, .88), pbr("#4a5a6a", .8, bump=(3, .4, .01), var=.35), .002)
    pendant((0, 2.4, 2.75), 4.4, 110, "#ffb060", .2)


class Papers:
    def __init__(self, n=16, seed=1):
        r = np.random.default_rng(seed); m = pbr("#e8dfc8", .9)
        self.o = [(cube((0, 0, 0), (.15, .21, .002), m, 0), r.uniform(-1, 1, 3), r.uniform(0, 6, 3)) for _ in range(n)]

    def key(self, f, a, at):
        for o, v, w in self.o:
            if a < 0:
                put(o, T(at[0] + .4 * v[0], at[1] + .25 * v[1], at[2]) @ R(0, 0, w[0]), f)
            else:
                put(o, T(at[0] + 1.7 * v[0] * a + .4 * v[0], at[1] + (1.1 * v[1] - .8) * a, max(.02, at[2] + (3.4 + 1.2 * v[2]) * a - 2.6 * a * a)) @ R(w[0] + 5 * a, w[1] + 4 * a, w[2]), f)


def s17b(d, T0):
    """the other side of the door"""
    c = camera(4)
    room("#2c4a3c", "#3a2414"); big("#ffe2b0", 420, "#a8d0ff", 300, "#ffb060", 300, "#1a1c18", .7, 1.8)
    P = [officer(0, ("flat", "flat")), officer(1, ("flat", "flat")), german(1, ("flat", "flat"))]; L_ = Papers(18, 2)
    tb = link(bpy.data.objects.new("table", None)); wd = wood("#6a3e20", .5, 5)
    for o in [cube((0, 0, .80), (1.9, .85, .07), wd, .015)] + [cube((x, y, .39), (.08, .08, .78), wd, .01) for x in (-.85, .85) for y in (-.34, .34)]:
        o.parent = tb
    bt = [lathe([(0, 0), (.045, 0), (.045, .17), (.016, .23), (.016, .30), (0, .30)], pbr("#3a6a2a", .1, coat=1), seg=22) for _ in range(3)]
    sp = [Chunks(14, wood("#a87048", .6, 6), (.02, .08), 5 + i) for i in range(2)]

    def fr(f, t):
        a = leap(hitat(3)); q = max(0, a); e = 1 - math.exp(-q / .20)
        put(tb, T(0, 1.55 - .55 * e, .75 * e) @ R(1.35 * e, .12 * e, 0), f); L_.key(f, a, (0, 1.5, .86))
        for i, o in enumerate(bt):
            x = (-.55, .1, .6)[i]; put(o, T(x + (.8 * x) * q, 1.5 - 1.3 * q, max(.05, .84 + 3.4 * q - 4 * q * q)) @ R(6 * q, 4 * q, 0), f)
        for k, s in enumerate(sp):
            s.key(f, .04 + .5 * hitat(2), Vector((-.5 + k, -1.2, 1.3)), (0, 2.6, .7), g=3, spread=.3, vs=1.1)
        J = NOW["J"]; up = go(0, 0, 0, 1)
        for i, (p, x, y, fa) in enumerate(((P[0], -.66, 2.35, .2), (P[1], .62, 2.45, -.2), (P[2], .0, 3.05, 0))):
            z = -.16 * (1 - up) * (i < 2) + .10 * J
            p.key(f, at=(x, y + .18 * up, z), face=fa, bend=(-.10 - .10 * up, 0, 0), headr=(-.10, .12 * flip() * (-1) ** i, 0), shrug=1.0, handR=("c", -.36 - .04 * up, -.16, 1.34 + .30 * up), handL=("c", .36 + .04 * up, -.16, 1.34 + .30 * up), poleR=(-1, .4, -.4), poleL=(1, .4, -.4), **SHOCK_)
        ride(c, f, (0, -2.0, 1.45), (0, -1.6, 1.4), (0, 2.4, 1.58), (0, 2.4, 1.50), 30, 2, 2, focus=(0, 2.3, 1.5))
    return fr


def s18b(d, T0):
    c = camera(4)
    room(); big("#ffe0b8", 420, "#ff4a28", 420, "#ff9a50", 340, "#260604", .7, 1.8)
    P = [officer(0, HH), german(1, HH), officer(1, HH), german(2, HH)]; q = [pistol() for _ in P]
    AT = ((-.70, 1.9, 0), (.66, 2.1, 0), (-.05, 2.6, 0), (1.05, 3.0, 0)); B_ = (2, 2.5, 3, 3.5); TN = ((-1.62, .45, .3), (-1.6, -.5, -.3), (-1.65, .15, .2), (-1.6, -.4, 0)); V_ = ((-.3, 1.0, 1.7), (.35, .9, 1.7), (0, .7, 2.0), (.2, .5, 1.6))
    vo = Volley([(b, (x, y - .16, 1.24)) for b, (x, y, _) in zip(B_, AT)], (.45, -2.4, .9)); L_ = Papers(14, 5); fl = light("POINT", (0, -2.0, 1.2), (0, 0, 0), 0, "#ffc070", .2); fl.visible_camera = False

    def fr(f, t):
        vo.key(f); L_.key(f, leap(hitat(2)) * .8, (0, 2.2, 1.0)); n = NOW["s"] * FPS
        fl.data.energy = 260 if n % 3 < 1 and n < 11 else 0; fl.data.keyframe_insert("energy", frame=f)
        for i, p in enumerate(P):
            x, y, _ = AT[i]; s = hitat(B_[i]); a = leap(s, beats_after(B_[i])); G0 = T(x - .10, y - .46, 1.36) @ R(0, 0, -.05 * x)
            al = {**rod(G0 @ T(0, 0, -.02), "R"), "poleR": (-.8, .6, -.6), **YELL, "headr": (0, 0, 0)} if s < 0 else {}
            fling(p, f, B_[i], AT[i], V_[i], TN[i], face=(.15, -.15, 0, -.2)[i], alive=al, i=i, g=8)
            put(q[i], G0 if s < 0 else T(x + .3 * a * (-1) ** i, y - .46 - .7 * a, max(.05, 1.36 + 2.2 * a - 4.5 * a * a)) @ R(7 * a, 3 * a, 0), f)
        ride(c, f, (0, -2.1, 1.35), (0, -1.6, 1.3), (.1, 2.4, 1.56), (.1, 2.4, 1.46), 30, 2, 2, focus=(0, 2.1, 1.3))
    return fr


def s19a(d, T0):
    c = camera(5)
    wall("#7a2c08", "#080301", y=40, w=90, h=50, z=12, glow="#ff8020", gx=0, gz=4, gr=8, mid=.33); cobbles("#5a4034", W=1) if False else cobbles("#5a4034")
    house((.0, 6.6, 0), 5.6, 6.6, 0, "#6a3424", 90, "#ff6a10", 1.0, 0, ws=1.1); house((-5.3, 7.2, 0), 4.6, 5.4, 0, "#4a281e", 91, "#ffae48", .1, 1); house((5.4, 7.2, 0), 4.6, 5.8, 0, "#4a281e", 92, "#ffae48", .1, 2)
    big("#ffd8a8", 620, "#ff7a20", 700, "#ff8a30", 700, "#2a0e04", .7, 3.5)
    X = [Blast((-1.5, 6.0, 1.3), 1.5, 13, 1, e=1000), Blast((1.6, 6.0, 1.3), 1.5, 13, 2, e=1000), Blast((0, 5.9, 3.6), 2.4, 17, 3, e=1700, rocks=30, up=1.3), Blast((1.4, 6.0, 5.0), 1.9, 13, 4, e=900)]; BB = (0, .5, 1, 1.5)
    P = [german(1, ("flat", "flat")), officer(1, ("flat", "flat")), german(3, ("flat", "flat"))]; L_ = Papers(26, 9); e_ = Embers((0, 3.8, .3), 50, 2.6, spread=1.6)
    W_ = ((0, (-.9, 4.2, 0), (-.5, -1.8, 3.8), (PI * 1.5, .4, .3)), (1, (.1, 4.4, 0), (0, -2.0, 4.4), (-PI * 1.45, .2, .4)), (.5, (1.1, 3.8, 0), (.25, -1.3, 3.4), (1.6, -.4, -.3)))

    def fr(f, t):
        g = T0 + env(t); e_.key(f, g); L_.key(f, leap(hitat(1)) if hitat(1) >= 0 else -1, (0, 5.6, 2.6 if hitat(1) >= 0 else -9))
        for b, x in zip(BB, X):
            x.key(f, leap(hitat(b)) if hitat(b) >= 0 else -1)
        for i, (p, (b, at, v, tn)) in enumerate(zip(P, W_)):
            fling(p, f, b, at, v, tn, face=(.2, 0, -.3)[i], alive={**UPH, **SHOCK_}, i=i, g=7.5)
        ride(c, f, (0, -3.6, 1.0), (0, -2.9, .9), (0, 5, 2.55), (0, 5, 2.6), 30, 0, 2, focus=(0, 4.2, 1.5), shake_=1.4)
    return fr


def s20a(d, T0):
    c = camera(6)
    wall("#c8a8a0", "#5a7a9a", y=70, w=140, h=80, z=18, glow="#ffe4c0", gx=.5, gz=6, gr=13, mid=.36, s=1.1)
    street(("#8a6a5a", "#7a5e54", "#947464"), "#4a5a68", 7.4, 1.0, 5, .0, 9, "#7a7478", far="#6a6a7a", end=False)
    world("#6a7888", .8); light("AREA", (-3.4, -4, 5), (0, 3, 1), 620, "#fff0e0", 1.8); light("AREA", (4, 9, 5), (0, 4, 1), 700, "#ffd8b0", 1.8); light("AREA", (-4, 8, 4), (0, 4, 1), 500, "#a8c8f0", 1.8)
    K, K2, N = Truck(), Truck(seed=2), Tank("#5a625e", True, seed=6, hatch=True); P = [german(i, ("flat", "flat")) for i in (1, 3, 2)] + [officer(1, ("flat", "flat"))]; du = Puffs(12, "#b8aca0", 4)
    B0 = german(0, ("flat", "flat"))
    L_ = []
    for i, (x, y) in enumerate(((-.9, 1.1), (.9, 1.6), (-1.3, 2.6), (1.4, 3.0))):
        h = helmet_prop(True); h.location, h.rotation_euler = (x, y, .14), (PI + .1, .1, i * 2.0); L_.append(h)

    def fr(f, t):
        g = T0 + env(t); u = NOW["j"] + NOW["e"] + .2 * NOW["p"]
        M = T(-.62, 5.6 + .7 * u, .03 * NOW["J"]) @ R(0, 0, PI + .06); K.key(f, M, run=1.0 * u); K2.key(f, T(-.3, 16 + 1.2 * u, 0) @ R(0, 0, PI), run=u)
        N.key(f, T(1.55, 9.6 + 1.0 * u, 0) @ R(0, 0, PI - .05), run=1.0 * u, yaw=PI * .92, rock=.02 * NOW["J"])
        B0.key(f, base=M @ T(0, 1.65, .98), handR=("c", -.36, -.10, 1.62 + .06 * NOW["J"]), handL=("c", .30, -.40, 1.10), **SHOCK_) if False else B0.key(f, base=M @ T(.12, 1.93, .36) @ R(0, 0, PI), handR=("c", -.40, -.12, 1.62 + .10 * flip()), handL=("c", .30, -.40, 1.05), rotR=hand_m("R", (-.2, 0, 1), (0, -1, 0)), footR=(-.12, .25, .72), footL=(.12, .25, .72), **SHOCK_)
        for i, (p, x, y) in enumerate(zip(P, (-1.05, .50, 1.45, 1.0), (2.9, 1.9, 4.6, 3.3))):
            runner(p, f, g, (x, y + .55 * u, 0), face=PI + (.1, -.1, 0, .1)[i], cad=BEAT * 4 / 3, ph=.27 * i, headr=(-.1, 0, go(0, .9, 0, 0) * (i == 1)), **SHOCK_)
        du.key(f, .8 + .8 * NOW["t"], (-.2, 6.0, .2), reach=(1.8, .8, .5), size=(.5, 1.1), life=4, spread=(1.4, .6, .1), a=.35)
        ride(c, f, (0, -2.4, 1.75), (0, -1.9, 1.7), (0, 5, 1.75), (0, 5, 1.72), 30, 0, 2, focus=(0, 4, 1.2), shake_=.6)
    return fr


for _k in INS:  # the renderer looks shots up in one place
    setattr(shots, _k, globals()[_k])
