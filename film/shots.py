"""Every shot: a function of (duration, events) that builds a place, puts people in it and returns frame(f, t)."""
import math, os
import numpy as np
import bpy
from mathutils import Matrix, Vector
from PIL import Image, ImageDraw
from sdf import A
from bl import *
import sets, cast, drawing
from sets import TEX, font
from anim import *

PI = math.pi
_TL = {}


def talk(ev, who):
    """the mouth of one character while they speak: f -> dict, from the take that is in the film"""
    import json
    if not _TL:
        _TL.update(json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "timeline.json"))))
    L = [m for m in _TL["mouth"] if m["who"] == who]

    def g(f):
        F = f + ev["f0"]
        for m in L:
            k = F - m["f0"]
            if 0 <= k < len(m["v"]):
                return m["v"][k]
        return None
    return g


def act(m, f, amt=1.0, **k):
    """lay speech over an expression: lips take over, the brow and head follow the stress of the line"""
    v = m(f)
    if v is None:
        return k
    o, r, s, p, fv, on, e = v
    a = on
    k["open"] = k.get("open", 0) * (1 - a) + o * amt * a
    k["press"] = k.get("press", 0) * (1 - a) + p * a
    k["round"], k["spread"], k["fv"] = r * a, s * a * .8, fv * a
    k["smile"] = k.get("smile", 0) * (1 - .35 * a)
    k["frown"] = k.get("frown", 0) * (1 - .4 * a)
    b = k.get("brow", (0, 0))
    k["brow"] = (b[0] + .22 * e * a, b[1] + .22 * e * a)
    h = k.get("headr", (0, 0, 0))
    k["headr"] = (h[0] - .035 * (e - .4) * a, h[1], h[2])
    return k
SIT = dict(hip=(0, 0, -0.27), footR=(-0.11, -0.40, 0.085), footL=(0.11, -0.38, 0.085))


def hold_phone(char, c=(0.0, -0.30, 1.14), tilt=0.62, yaw=0.0, two=True):
    """the phone's matrix from the chest, and hands that hold it"""
    s = char.s

    def P(Hc, He=None):
        m = Hc @ T(*c) @ R(tilt) @ R(0, 0, PI + yaw)
        l, q, _ = m.decompose()
        return Matrix.Translation(l) @ q.to_matrix().to_4x4()

    a = dict(handR=lambda Hc, He: grip(P(Hc), "R", s), poleR=(-0.9, 0.5, -0.7))
    if two:
        a.update(handL=lambda Hc, He: grip(P(Hc), "L", s), poleL=(0.9, 0.5, -0.7))
    return P, a


def glow(phone, energy, color="#cfe0ff"):
    """light from the screen"""
    l = light("AREA", (0, 0, 0), (0, -1, 0), energy, color, 0.07, 0.15)
    l.parent = phone
    l.location = (0, -0.012, 0)
    l.rotation_mode = "XYZ"
    l.rotation_euler = (-PI / 2, 0, 0)
    l.visible_camera = False
    return l


def kv(o, path, v, f):
    setattr(o, path, v)
    o.keyframe_insert(path, frame=f)


def on_bed(w, f, t, P, a, **k):
    b = dict(at=(-0.80, 2.32, 0), face=PI / 2, bend=(0.42, 0, 0), headr=(0.34, 0, 0), sleepy=.55, frown=.2, worry=.3, look=(0, -.30), **SIT)
    b.update(a)
    b.update(k)
    w.key(f, **b)



# ================================================================================================= 1 the night before the funeral
def many(n, seed, sx=.60, sy=.36, z0=0.0):
    r = np.random.default_rng(seed)
    N_ = ["gramps", "cake", "moms", "blur", "aunt", "two", "tooth"]
    out = []
    for i in range(n):
        p = drawing.print_(f"p_{N_[i % 7]}.png", .105, .105, .0025)
        p.location = (TBL.x + r.uniform(-sx, sx), TBL.y + r.uniform(-sy, sy), TBL.z + .0010 * i + .001 + z0)
        p.rotation_euler = (r.normal(0, .012), r.normal(0, .012), r.uniform(-.9, .9) + (0 if r.random() < .5 else PI))
        out.append(p)
    return out


def vigil(lamp=150):
    """the kitchen, late: one lamp, four thousand photographs"""
    fr = sets.kitchen("night")
    L = sets.pendant(lamp, 1.80)
    # what the lamp sends back up off the table
    b = light("AREA", (-.55, 1.75, .82), (-.55, 1.75, 3), 9, "#ffbf80", 1.1, .7)
    b.visible_camera = False
    return L


MAT = (-.62, 2.42, 0)


def a01(d, ev):
    """hands going through photographs"""
    vigil()
    m = cast.mom(("pinch", "pinch"), black=True)
    many(46, 3)
    N_ = ["two", "gramps", "aunt", "tooth", "cake", "moms"]
    mov = [drawing.print_(f"p_{n}.png", .105, .105, .003) for n in N_]
    oc = sets.old_camera(1.0)
    put(oc, T(-.17, 1.60, TBL.z + .085) @ R(.0, 0, -.35))
    c = camera(2.2)
    per = 1.2  # slow hands: nobody hurries tonight
    A0, H0, B0 = Vector((-.90, 1.98, .815)), Vector((-.66, 1.96, .945)), Vector((-.42, 1.93, .815))
    L0 = Vector((-.40, 2.02, .82))

    def pose(f, t, hr, hl):
        m.key(f, at=MAT, face=0, bend=(.34, 0, 0), headr=(.42, 0, .15 * wob(t, 3)), handR=hr + Vector((.0, .10, .045)), handL=hl + Vector((.02, .10, .045)), poleR=(-1, .4, -.2), poleL=(1, .4, -.2))
        return m.hw["R"] @ Vector((.02, -.04, -.10)) + Vector((0, -.01, -.004))

    pick, drop = pose(0, 0, A0, L0), pose(0, 0, B0, L0)

    def fr(f, t):
        i = min(5, int(t / per))
        u = (t - i * per) / per
        k1, k2, k3 = K(u, (.0, 0), (.33, 1)), K(u, (.48, 0), (.72, 1)), K(u, (.72, 0), (1, 1))
        hr = A0.lerp(H0, k1).lerp(B0, k2).lerp(A0, k3) + Vector((0, .02, .075)) * math.sin(math.pi * k3)
        hl = L0.lerp(H0 + Vector((.09, .02, 0)), k1 * (1 - k2))
        lp = pose(f, t, hr, hl)
        for q, p in enumerate(mov):
            yaw = .10 * math.sin(q * 3)
            if q == i and u < .72:
                put(p, Matrix.Translation(lp + Vector((.02 * k1, 0, 0))) @ R(1.05 * k1 * (1 - k2) + .10, 0, yaw), f)
            elif q <= i:  # let go: it settles on the pile over the next few frames
                g = K((t - (q + .72) * per) / .16, (0, 0), (1, 1))
                a = Vector((drop.x + .02, drop.y, drop.z))
                put(p, Matrix.Translation(a.lerp(Vector((a.x + .012 * math.sin(q * 4), a.y - .012, TBL.z + .052 + .002 * q)), g)) @ R(.10 * (1 - g), 0, yaw + .22 * math.sin(q * 5) * g), f)
            else:
                put(p, Matrix.Translation(Vector((pick.x, pick.y, pick.z - .003 * (q - i)))) @ R(.10, 0, yaw), f)
        cam_key(c, f, K(t, (0, (-1.10, 1.10, 1.24)), (d, (-.80, 1.08, 1.17)), e=lin), K(t, (0, (-.72, 1.86, .82)), (d, (-.56, 1.86, .83)), e=lin), 40, (-.62, 1.90, .85), seed=3, hand=.5)

    return fr


WIDE = ((-.55, -.42, 1.50), (-.55, .02, 1.45), (-.55, 2.2, 1.14))


def a02(d, ev):
    """the whole of it: three people and a table. the same picture comes back later"""
    vigil(170)
    m, g, w = cast.mom(("flat", "flat"), black=True), cast.grandpa(("relax", "relax"), black=True), cast.young_wes()
    many(60, 3)
    oc = sets.old_camera(1.0)
    put(oc, T(-.17, 1.60, TBL.z + .085) @ R(0, 0, -.35))
    c = camera(2.8)
    tp = talk(ev, "pop")
    p1 = ev["p1"][0]

    def fr(f, t):
        m.key(f, at=MAT, face=0, bend=(.30, 0, 0), headr=(.38, 0, .16 * wob(t, 3, .9)), handR=Vector((-.86, 2.08, .84)) + Vector((.05 * wob(t, 5, 1.3), .03 * wob(t, 6, 1.1), 0)), handL=Vector((-.38, 2.08, .84)) + Vector((.04 * wob(t, 8, 1.2), 0, 0)), poleR=(-1, .5, 0), poleL=(1, .5, 0), worry=.6, frown=.3)
        g.key(f, **act(tp, f, .8, at=(-.10, 2.62, 0), face=-.55, aim=(-.6, 2.35, 1.45), aimw=.7, bend=(.14, 0, 0), worry=.6, handR=("c", -.20, -.22, 1.02 + .10 * K(t, (p1 - .2, 0), (p1 + .5, 1))), handL=("c", .20, -.05, .87), blink=blinks(t, (.7, 2.1))))
        w.key(f, at=(-1.22, 2.92, 0), face=.55, aim=(-.55, 1.9, .85), aimw=.7, bend=(.05, 0, 0), handR=("c", -.12, -.17, 1.05), handL=("c", .10, -.20, 1.08), worry=.5)
        cam_key(c, f, Vector(WIDE[0]).lerp(Vector(WIDE[1]), t / max(d, .1)), WIDE[2], 29, (-.6, 2.2, 1.2), seed=2, hand=.5)

    return fr


def a03(d, ev):
    """her"""
    vigil(150)
    m = cast.mom(("pinch", "flat"), black=True)
    g = cast.grandpa(black=True)
    many(40, 3)
    p = drawing.print_("p_blur.png", .105, .105, .003)
    light("AREA", (-1.35, 1.35, 1.75), (-.62, 2.25, 1.45), 5, "#ffcf9e", .5)
    c = camera(1.9)
    tk = talk(ev, "mom")
    a, b = ev["m2"]

    def fr(f, t):
        brk = K(t, (b - 1.5, 0), (b - .3, 1))
        up = K(t, (a - .1, 0), (a + .8, 1))
        m.key(f, **act(tk, f, .85, at=MAT, face=0, bend=(.20 - .06 * brk, 0, 0), headr=(.30 - .24 * up + .10 * brk, .05 * brk, .06 * wob(t, 3, .8) + .22 * K(t, (b - 1.9, 0), (b - 1.2, 1))), look=(.10 * math.sin(t * 4) * (1 - up) + .22 * brk, -.30 + .26 * up - .05 * brk), worry=.65 + .35 * brk, frown=.35 + .4 * brk, press=.25 + .35 * brk * (t > b), squint=.10 + .35 * brk, brow=(.15, .15), wide=.05,
                       blink=blinks(t, (.5, a + 1.5, b - .7, b + .15, b + .55)), handR=("c", -.13, -.30, 1.10 - .06 * brk), handL=Vector((-.36, 2.10, .84)), shrug=.18 * brk, hip=(0, 0, .003 * math.sin(t * 5) * brk)))
        put(p, Matrix.Translation(m.hw["R"] @ Vector((.02, -.04, -.10)) + Vector((.01, 0, 0))) @ R(.8, 0, PI), f)
        g.key(f, at=(.02, 2.78, 0), face=-.6, aim=m.headM.translation, aimw=.6, worry=.7, blink=blinks(t, (1.6, 3.9)))
        cam_key(c, f, K(t, (0, (-.98, 1.42, 1.36)), (d, (-.90, 1.54, 1.38))), m.headM @ Vector((.012, -.03, -.022)), K(t, (0, 37), (d, 41)), m.headM @ Vector((0, -.09, .008)), seed=5, hand=.9)

    return fr


def a04(d, ev):
    """him, and then the thing on the table"""
    vigil(150)
    g = cast.grandpa(("relax", "relax"), black=True)
    many(46, 3)
    oc = sets.old_camera(1.0)
    put(oc, T(-.24, 1.62, TBL.z + .085) @ R(0, 0, -.25))
    light("AREA", (.75, 1.55, 1.75), (.0, 2.35, 1.5), 5, "#ffcf9e", .5)
    c = camera(1.7)
    tk = talk(ev, "pop")
    a, b = ev["p2"]

    def fr(f, t):
        rk = K(t, (b - .35, 0), (b + .35, 1))
        dn = K(t, (b - 1.0, 0), (b - .3, 1))
        g.key(f, **act(tk, f, .75, at=(-.02, 2.46, 0), face=-.12, bend=(.14, 0, 0), aim=Vector((-.8, 2.0, 1.4)).lerp(Vector((-.24, 1.62, .85)), dn), aimw=.55, gaze=Vector((-.8, 2.2, 1.45)).lerp(Vector((-.24, 1.62, .85)), dn), worry=.85, frown=.4, squint=.25, sleepy=.25, blink=blinks(t, (.45, a + 1.1, b - .55, b + .6)), handR=("c", -.17, -.18, .96), handL=("c", .17, -.18, .96)))
        cam_key(c, f, K(t, (0, (-.33, 1.02, 1.00)), (d, (-.30, 1.10, .985))), K(t, (0, (-.10, 2.3, 1.32)), (b - .5, (-.10, 2.3, 1.31)), (d, (-.20, 2.0, 1.00))), 33, Vector((-.03, 2.30, 1.52)).lerp(Vector((-.235, 1.565, .85)), rk), seed=6, hand=.6)

    return fr


def a05(d, ev):
    """him, fourteen, in the doorway of it"""
    vigil(150)
    w = cast.young_wes()
    m = cast.mom(("flat", "flat"), black=True)
    many(46, 3)
    light("AREA", (.05, 1.6, 1.55), (1.0, 2.75, 1.4), 9, "#ffc78e", .5)
    light("AREA", (2.0, 3.1, 2.2), (1.0, 2.8, 1.4), 14, "#7fa2ff", .5)
    c = camera(1.8)
    w2 = ev["w2"]

    def fr(f, t):
        dn = K(t, (.8, 0), (1.5, 1), (w2[0] - .3, 1), (w2[0] + .3, 0))
        cam = Vector((.22, 1.55, 1.30))
        w.key(f, at=(.95, 2.80, 0), face=-.72, bend=(.05, 0, 0), headr=(.10 * dn + .02 * wob(t, 2, .5), .03, 0), gaze=Vector((-.24, 1.62, .85)).lerp(Vector((-.6, 2.3, 1.4)), 1 - dn), worry=.45, press=.35, frown=.2, blink=blinks(t, (.65, 1.9, w2[0] - .1, w2[1] + .1)), handR=("c", -.19, -.04, .87), handL=("c", .19, -.04, .87), hip=(0, 0, .004 * math.sin(t * 1.8)))
        m.key(f, at=(-.52, 2.45, 0), face=.2, bend=(.45, 0, 0), headr=(.55, 0, 0), handR=Vector((-.75, 2.05, .84)), handL=Vector((-.35, 2.05, .84)), worry=1)
        cam_key(c, f, K(t, (0, (.10, 1.42, 1.26)), (d, (.44, 1.95, 1.36)), e=lin), w.headM @ Vector((0, -.02, -.02)) + Vector((0, 0, -.12)) * (1 - t / max(d, .1)), 35, w.headM @ Vector((0, -.09, .01)), seed=4, hand=.6)

    return fr


# ================================================================================================= 2 two years later
def a06(d, ev):
    """two years later. the camera goes round him and there is everybody he is not standing with"""
    sets.yard()
    sets.sunset(4.6, 0.30, 0.36)
    w = cast.wes(("hold", "hold"))
    g, m, j, e = cast.grandpa(), cast.mom(), cast.june(("flat", "flat")), cast.dee()
    ph = sets.phone(f"{TEX}/p_group.png", 1.3)
    c = camera(2.8)
    call, take = ev["d1"][0] + .25, ev["w3"][1] + .15
    tw, td = talk(ev, "wes"), talk(ev, "dee")
    light("AREA", (0.5, -0.1, 1.9), (0.3, -2.05, 1.4), 44, "#ffdcb4", 1.0)
    for i, (x, y, z) in enumerate(((-4.6, -8.5, 1.35), (-1.9, -10.5, 1.5), (7.2, -9.0, 1.5), (-7.5, -6.0, 1.2))):
        sets.tree((x, y, 0), z, ("#5f8a3a", "#4f7d33")[i % 2], 5 + i, 14000)
    s0 = take - 0.35
    Pw = lambda Hc: (lambda m_: Matrix.Translation(m_.translation) @ m_.to_3x3().normalized().to_4x4())(Hc @ T(*pp[0]) @ R(pp[1]) @ R(0, 0, PI) @ R(0, PI / 2 * pp[2], 0))
    pp = [None, None, None]

    def fr(f, t):
        up = K(t, (s0 - 0.15, 0), (s0 + 0.55, 1))
        pp[0] = K(up, (0, (-0.10, -0.24, 1.05)), (1, (0.0, -0.36, 1.50)), e=lin)
        pp[1] = 0.65 * (1 - up) + 0.02
        pp[2] = 0
        turn = K(t, (call - 0.05, 0), (call + 0.45, 1))
        w.key(f, **act(tw, f, 1.0, at=(0.30, -2.05, 0), face=PI - 0.55 * (1 - turn), bend=(0.10 - 0.05 * up, 0, 0), headr=(0.10, 0.03 * wob(t, 1), 0), aim=Vector((0.0, 0.7, 1.35)) * turn + Vector((1.1, -0.9, 1.45)) * (1 - turn), aimw=0.75,
              handR=lambda Hc, He: grip(Pw(Hc), "R", w.s), handL=(lambda Hc, He: grip(Pw(Hc), "L", w.s)) if up > 0.55 else ("c", *K(up, (0, (0.21, -0.06, 0.87)), (0.55, (0.10, -0.30, 1.42)), e=lin)), poleR=(-1, .4, -.7), poleL=(1, .4, -.7),
              sleepy=.35, smile=K(t, (call - .1, 0.05), (call + .45, 0.62), (take, 0.55), (take + .5, 0.05)), brow=(0, K(t, (call - .1, 0), (call + .2, 0.7), (take, .4), (take + .3, 0))), look=(0, 0), blink=blinks(t, (0.4, call + 0.05)), worry=.2, hip=(0.008 * wob(t, 6), 0, 0)))
        put(ph, Pw(w.Hc), f)
        hey = K(t, (call - 0.2, 0), (call + 0.15, 1), (take + 0.9, 1), (take + 1.6, 0))
        wv = 0.16 * math.sin((t - call) * 13) * hey
        j.key(f, at=(-0.02, 0.10, 0.05 * abs(math.sin((t - call) * 6.5)) * hey), face=0.02, smile=1, open=.35 + .5 * hey, handR=("c", -.36 + wv, -.10, 1.62), handL=("c", .36, -.10, K(t, (take, 1.15), (take + .5, 1.60))), poleR=(-1, .5, -.6), poleL=(1, .5, -.6), aim=(0.3, -2.0, 1.4), aimw=.5, blink=blinks(t, (1.2, 3.1)))
        g.key(f, at=(-0.80, 0.72, 0), face=0.10, smile=.6, handL=("c", .34, .10, 1.24), squint=.3, aim=(0.3, -2.0, 1.5), aimw=.6, bend=(0, 0.02 * wob(t, 11, .7), 0), blink=blinks(t, (.8, 3.4)))
        m.key(f, at=(-0.26, 0.62, 0), face=0.02, smile=.9, open=.2 + .3 * hey, handR=("c", -.14 - .2 * hey, -.24, 1.02 + .3 * hey), aim=(0.3, -2.0, 1.5), aimw=.6, bend=(0, 0.03 * wob(t, 12, .7), 0), blink=blinks(t, (1.7, 3.9)))
        e.key(f, **act(td, f, 1.25, at=(0.34, 0.66, 0), face=-0.08, smile=1, open=.3, handR=("c", -.30 - .06 * hey, -.10 * hey, 1.28 + .42 * hey), aim=(0.3, -2.0, 1.5), aimw=.6, bend=(0, 0.03 * wob(t, 13, .8), 0), blink=blinks(t, (.5, 2.6, 4.9))))
        # orbit: from his face, round his shoulder, to behind him
        a_ = K(t, (0.0, 0), (take - 0.55, 0.20), (take + 0.75, 0.90), (d, 1))
        th = -0.62 + a_ * 2.22  # angle from +y toward +x
        r = 1.15 + 0.62 * a_
        ctr = Vector((0.30, -2.05, 1.30))
        pos = ctr + Vector((math.sin(th + 0.95) * r, math.cos(th + 0.95) * r, 0.10 + 0.30 * a_))
        tgt = ctr.lerp(Vector((-0.26, 0.4, 0.98)), K(a_, (0.40, 0), (0.97, 1))) + Vector((0, 0, 0.10 * (1 - a_)))
        fo = Vector((0.30, -2.0, 1.45)).lerp(Vector((0, .5, 1.2)), K(a_, (0.55, 0), (0.95, 1)))
        cam_key(c, f, pos, tgt, K(a_, (0, 40), (1, 31)), fo, seed=3, hand=1.1)

    return fr



# ================================================================================================= 3 the hallway
def a07(d, ev):
    """he walks past them, and the whole corridor behind him is having a wonderful time"""
    sets.hallway()
    w = cast.wes(("pinch", "fist"), hood_up=True)
    ks, own = [], []
    for i in range(5):
        had = set(bpy.data.objects)
        ks.append(cast.kid(i, h=.0068, hh=.0021) if i < 2 else cast.kid(i))
        own.append([o for o in bpy.data.objects if o not in had and o.type != "EMPTY"])
    t1, t2 = talk(ev, "kid1"), talk(ev, "kid2")
    # (lane x, start y, direction, speed, phase)
    lanes = [(-0.62, 7.6, -1, 1.95, .1), (0.74, 6.9, -1, 1.75, .6), (0.52, -0.6, 1, 1.35, .3), (-0.84, 0.6, 1, 1.25, .8), (0.92, 9.2, -1, 1.8, .45)]
    phs = [sets.phone(None, 1.5) for _ in range(2)]
    k2s, k2e = ev["k2"]
    fill = light("AREA", (0, 0, 0), (0, 1, 0), 19, "#fff0da", 0.7)
    fill2 = light("AREA", (0, 0, 0), (0, 1, 0), 19, "#fff0da", 0.7)  # the same light for the boy who overtakes: it comes up slowly as he walks into it
    late = bpy.data.collections.new("late")
    for o in own[2]:
        late.objects.link(o)
    fill2.light_linking.receiver_collection = late
    rest = bpy.data.collections.new("rest")
    for o in own[2]:
        rest.objects.link(o)
    fill.light_linking.receiver_collection = rest
    for x in rest.collection_objects:
        x.light_linking.link_state = "EXCLUDE"
    w.hands[1].children[0].hide_render = True  # in his pocket
    c = camera(4.5)
    yl = 6.1 - .84 * (k2s + 1.3)
    who = bpy.data.collections.new("who")
    for o in own[0] + own[1]:
        who.objects.link(o)
    light("AREA", (-.15, yl - 1.5, 1.75), (-.65, yl - .2, 1.4), 11, "#fff0da", .5).light_linking.receiver_collection = who  # so that we see who is laughing
    hoodt = 99
    k1, k3 = ev["k1"][0], ev["k3"][1]
    bump = 99
    Y0 = 4.75 + .62 * 0

    def fr(f, t):
        y = 6.1 - .84 * t
        q = walk(t, .84, 1.10)
        hurt = K(t, (k3 - .9, 0), (k3 - .1, 1))
        tug = K(t, (hoodt - 0.35, 0), (hoodt + 0.05, 1), (hoodt + 0.45, 1), (hoodt + 0.95, 0))
        b = math.exp(-((t - bump) / 0.16) ** 2)
        sw = q.pop("swing")
        q["bend"] = (0.17, 0, q["bend"][2] * .6 - 0.30 * b)
        w.key(f, at=(0.02 - 0.05 * b, y, 0), face=0.0, headr=(0.26 - 0.06 * tug, 0.02 * sw, 0.10 * b), sleepy=.35, worry=.35 + .45 * hurt, frown=.2 + .3 * hurt, press=.55 * hurt, blink=blinks(t, (0.7, k1 + .4, k3 - .55, k3 + .5)), look=(0.06 * wob(t, 3, .6) - .42 * K(t, (k1 + .25, 0), (k1 + .45, 1), (k1 + .95, 1), (k1 + 1.15, 0)), -.10 - .16 * hurt),
              handL=("c", .115, -.118, 1.00), poleL=(.45, 1, -.35), handR=("c", *K(tug, (0, (-.20, -.05 - .10 * sw, .865)), (1, (-.155, -.17, 1.60)), e=lin)), poleR=(-1, .4 - .3 * tug, -.4), shrug=.6, **q)
        # two of them at the lockers
        hd = w.headM.translation
        lean = dict(hip=(0, .02, -.01), bend=(.02, 0, 0))
        yk = 6.1 - .84 * (k2s + 1.3)
        fo = K(t, (k2s + 1.2, 0), (k2s + 2.2, 1))  # they turn after him and step out to see better
        tt = K(t, (k1 - .5, 0), (k1 - .05, 1))
        ha = K(t, (k2e - .5, 0), (k2e, .6), (k3 - .7, .7), (k3, 1))  # it gets funnier
        sh = .05 * ha * math.sin(t * 21)
        ks[0].key(f, **act(t1, f, 1.0, at=(-.86 + .30 * fo, yk - .25 * fo, 0), face=(PI / 2 - .35) * (1 - fo) + .30 * fo, aim=hd, aimw=.75 * tt, smile=.55 + .45 * ha, open=.85 * ha + 3 * sh, squint=.7 * ha, brow=(.1, .35 * tt), shrug=.25 * ha + 4 * sh, handR=("c", -.12, -.25, 1.18), handL=("c", .20, -.16, .98), blink=blinks(t, (.4, 1.9, 3.7)), **dict(lean, bend=(.02 + .20 * ha * fo + .6 * sh, 0, 0), headr=(-.22 * ha * fo + sh, .10 * ha * fo, 0))))
        ks[1].key(f, **act(t2, f, 1.0, at=(-.90 + .02 * fo, yk - .52 + .30 * fo, 0), face=(PI / 2 + .45) * (1 - fo) + .45 * fo, aim=hd, aimw=.7 * tt, smile=.5 + .5 * ha, open=.90 * ha - 3 * sh, squint=.6 * ha, shrug=.25 * ha - 4 * sh, headr=(-.10 * ha * fo - sh, -.18 * ha * fo, 0), handR=("c", -.12, -.25, 1.14), handL=("c", .05 , -.20, 1.05 + .30 * ha), blink=blinks(t, (1.1, 2.6)), **lean))
        for k, p_ in zip(ks, phs):
            put(p_, Matrix.Translation(k.hw["R"] @ Vector((.018, -.030, -.085))) @ k.hw["R"].to_3x3().normalized().to_4x4() @ R(PI, 0, 0), f)
        for i, (k, (x, y0, s, v, ph)) in enumerate(zip(ks, lanes)):
            if i < 2:
                continue
            qq = walk(t, v * 0.85, 0.86, ph)
            sw2 = qq.pop("swing")
            k.key(f, at=(x, y0 + s * v * t, 0), face=0 if s < 0 else PI, smile=1, open=.35 + .25 * math.sin(t * 9 + i), aim=hd if s < 0 else None, aimw=.6, headr=(0, 0, (.35 if x < 0 else -.35) * (1 if i % 2 else .3)),
                  handR=("c", -.23, -.04 - .17 * sw2, .87), handL=("c", .23, -.04 + .17 * sw2, .87), blink=blinks(t, (.5 + i * .4, 2.2 + i * .3)), **qq)
        for q_ in (fill, fill2):
            q_.location = (.45, y - 1.25, 1.62)
            look(q_, (0, y, 1.45))
            q_.keyframe_insert("location", frame=f)
            q_.keyframe_insert("rotation_quaternion", frame=f)
        kv(fill2.data, "energy", 19 * K(t, (1.72, 0), (2.95, 1)), f)
        dist = K(t, (0, 2.00), (k2e, 1.55), (d, 1.25))
        cam_key(c, f, (0.16 + 0.05 * math.sin(t * 1.1) - .40 * K(t, (k2s + .2, 0), (k2s + 2.4, 1)), y - dist, 1.36 + 0.012 * math.sin(t * 6.1)), (0.03 - .17 * K(t, (k2s + .2, 0), (k2s + 2.4, 1)), y, 1.37), K(t, (0, 34), (d, 35)), (0, y - 0.08, 1.45), seed=9, hand=1.6)

    return fr



def vote_img():
    """what they are all looking at"""
    p = os.path.join(TEX, "vote.png")
    im = Image.new("RGB", (720, 1520), "#f3f1f7")
    q = ImageDraw.Draw(im)
    q.rectangle((0, 0, 720, 250), fill="#3b2a78")
    q.text((360, 95), "PROM KING", font=font(92, "Nunito-Black.ttf"), fill="#ffd76a", anchor="mm")
    q.text((360, 185), "Live vote", font=font(44, "Nunito-Bold.ttf"), fill="#cfc4f5", anchor="mm")
    f = Image.open(os.path.join(TEX, "p_wesid.png")).convert("RGB")
    e = f.width / 640
    f = f.crop(tuple(int(q * e) for q in (95, 25, 555, 485))).resize((500, 500), Image.LANCZOS)
    m = Image.new("L", (500, 500), 0)
    ImageDraw.Draw(m).rounded_rectangle((0, 0, 499, 499), 40, fill=255)
    im.paste(f, (110, 280), m)
    q.text((60, 845), "Wes", font=font(84, "Nunito-Black.ttf"), fill="#1d1733", anchor="lm")
    q.text((660, 845), "412 votes", font=font(74, "Nunito-Black.ttf"), fill="#3b2a78", anchor="rm")
    q.rounded_rectangle((60, 905, 660, 945), 20, fill="#ddd7ee")
    q.rounded_rectangle((60, 905, 612, 945), 20, fill="#ffb53a")
    for k, (n, w) in enumerate((("LMAOOO vote for him", 520), ("he's gonna cry", 400), ("do it do it do it", 430))):
        y = 985 + k * 120
        q.ellipse((60, y, 140, y + 80), fill=("#ff7a8a", "#6ac7ff", "#8fd67a")[k])
        q.rounded_rectangle((160, y, 160 + w, y + 80), 36, fill="#ffffff")
        q.text((190, y + 40), n, font=font(44, "Nunito-Bold.ttf"), fill="#1d1733", anchor="lm")
    im.save(p)
    return p


def b07(d, ev):
    """the joke, in somebody's hand"""
    sets.hallway()
    k, o = cast.kid(0, ("offer", "relax"), h=.0068, hh=.0021), cast.kid(3)
    ph = sets.phone(vote_img(), 1.15)
    light("AREA", (.5, 2.2, 1.9), (0, 3.0, 1.2), 8, "#fff0da", .5)
    c = camera(1.5)

    def fr(f, t):
        sh = .004 * math.sin(t * 23) * K(t, (.7, 0), (1.2, 1))
        P = Matrix.Translation((0, 2.70, 1.26 + sh)) @ R(-.12, .03 * wob(t, 2), .06)
        put(ph, P, f)

        def hold(Hc, He):  # open palm behind the phone, wrist under it, thumb along the edge
            H = (P @ R(0, .16, 0) @ Matrix(((0, -1, 0, 0), (-1, 0, 0, 0), (0, 0, -1, 0), (0, 0, 0, 1)))).to_3x3()
            return P @ Vector((0, .0050, .0)) - H @ Vector((.0245, .004, -.098)) * k.s, H

        k.key(f, at=(.07, 3.02, -.09), face=0, smile=1, handR=hold, poleR=(-.35, -.1, -1), handL=("c", .2, -.1, .9), headr=(.3, 0, 0))
        o.key(f, at=(-.55, 3.9, 0), face=.25, smile=1, open=.4 + .3 * math.sin(t * 17), squint=.6, headr=(.1, .1, 0), handR=("c", -.12, -.25, 1.1))
        cam_key(c, f, K(t, (0, (.03, 2.20, 1.29)), (d, (.02, 2.34, 1.285)), e=lin), (.0, 2.70, 1.262), 36, (0, 2.695, 1.26), seed=4, hand=.45)

    return fr


WP, MP = Vector((.15, 3.60, 0)), Vector((-.45, 2.90, 0))


def lockers(back=True):
    """the two of them, and the ones who are laughing"""
    sets.hallway()
    w, m = cast.wes(("relax", "relax"), hood_up=True), cast.miles()
    ks = [cast.kid(0), cast.kid(1), cast.kid(2), cast.kid(4)]
    light("AREA", (-1.0, 2.2, 1.9), (.15, 3.6, 1.4), 9, "#fff0da", .6)

    def crowd(f, t, amt=1.0, where=((-.75, .55, 2.75), (-.15, .25, -2.95), (.85, 6.6, -.35), (.35, 7.3, .1))):
        for i, (k, (x, y, fc)) in enumerate(zip(ks, where)):
            hh = max(0, math.sin(t * 1.3 + i * 1.9)) * amt
            k.key(f, at=(x, y, 0), face=fc, smile=1, open=.15 + .5 * hh * (.6 + .4 * math.sin(t * 19 + i)), squint=.6 * hh, headr=(-.10 * hh, .05 * i, 0), bend=(.12 * hh, 0, 0), shrug=.2 * hh * math.sin(t * 19 + i), handR=("c", -.12, -.25, 1.15), handL=("c", .20, -.10, .95))
    return w, m, crowd


def wes_hall(w, f, t, tk, **k):
    b = dict(at=WP, face=-.71, bend=(.20, 0, 0), headr=(.06, .04, 0), aim=MP + Vector((0, 0, 1.52)), aimw=.6, gaze=MP + Vector((0, 0, 1.52)), worry=1, frown=.45, sleepy=.1, handR=("c", -.17, -.12, .90), handL=("c", .17, -.12, .90), shrug=-.2)
    b.update(k)
    w.key(f, **act(tk, f, .85, **b))


def c07(d, ev):
    """he already knows"""
    w, m, crowd = lockers()
    c = camera(1.7)
    tk = talk(ev, "wes")
    a, b = ev["w14"]

    def fr(f, t):
        crowd(f, t)
        wes_hall(w, f, t, tk, press=.3, brow=(.3, .3), blink=blinks(t, (.35, a + .75, b + .3)))
        m.key(f, at=MP, face=2.43, bend=(.06, 0, 0), headr=(.16, .05, -.25), handR=("c", -.18, -.1, .9), handL=("c", .18, -.1, .9))
        cam_key(c, f, K(t, (0, (-.42, 2.10, 1.50)), (d, (-.36, 2.20, 1.50)), e=lin), w.headM @ Vector((-.02, -.04, -.03)), 47, w.headM @ Vector((.03, -.09, .01)), seed=12, hand=1.0)

    return fr


def d07(d, ev):
    """and whose it was"""
    w, m, crowd = lockers()
    light("AREA", (.9, 2.6, 1.9), (-.45, 2.9, 1.5), 7, "#fff0da", .5)
    c = camera(1.7)
    tk = talk(ev, "miles")
    a, b = ev["f1"], ev["f2"]
    we = WP + Vector((0, 0, 1.46))

    def fr(f, t):
        crowd(f, t)
        dn = K(t, (a[1] - .2, 0), (a[1] + .3, 1), (b[0] + .9, 1), (b[1] - .1, .1), (b[1] + .3, 0), (b[1] + .8, 1))
        wes_hall(w, f, t, lambda f: None)
        bk = K(t, (a[1], 0), (a[1] + .4, 1), (b[0] - .1, 1), (b[0] + .3, 0))  # he looks round at them
        m.key(f, **act(tk, f, .9, at=MP, face=2.43, bend=(.07, 0, 0), headr=(.05 + .16 * dn, .04, -.55 * bk), aim=we, aimw=.6 * (1 - bk), look=(-.45 * bk, -.22 * dn), worry=.9, smile=.35 * K(t, (a[0], 0), (a[0] + .2, 1), (a[1], 1), (a[1] + .35, 0)), press=.3 * dn, frown=.25 * dn, brow=(.2, .2), shrug=.7 * K(t, (a[0], 0), (a[0] + .25, 1), (a[1], .8), (a[1] + .4, 0)), handR=("c", -.16, -.14, .95), handL=("c", .14, -.16, .97), blink=blinks(t, (.15, a[1] + .2, b[0] + .8, b[1] + .35))))
        cam_key(c, f, K(t, (0, (.86, 3.62, 1.52)), (d, (.76, 3.54, 1.52)), e=lin), m.headM @ Vector((.02, -.04, -.03)), 50, m.headM @ Vector((0, -.09, .01)), seed=14, hand=1.0)

    return fr


def e07(d, ev):
    """he goes and sits with them"""
    w, m, crowd = lockers()
    c = camera(2.4)

    def fr(f, t):
        crowd(f, t, 1.3, ((-.88, 5.75, .95), (-.30, 6.55, .10), (-.98, 6.75, .75), (.25, 6.9, -.45)))
        go = K(t, (0, 0), (d + .3, 1), e=lin)
        q = walk(t, 1.12, .90)
        q.pop("swing")
        m.key(f, at=(-.62 + .10 * go, 3.35 + 1.12 * (d + .3) * go, 0), face=PI - .10, headr=(.18, 0, 0), handR=("c", -.20, -.06, .88), handL=("c", .20, -.06, .88), **q)
        dn = K(t, (1.0, 0), (1.7, 1))
        wes_hall(w, f, t, lambda f: None, aim=(-.9, 1.4, 1.35), aimw=.4, gaze=Vector((-.45, 2.6, 1.50)).lerp(Vector((-.25, 2.6, .7)), dn), headr=(.08 + .14 * dn, .05, 0), press=.9, worry=1, frown=.75, squint=.25, blink=blinks(t, (.55, 1.5)))
        h = w.headM.translation
        cam_key(c, f, K(t, (0, (.28, 2.34, 1.47)), (d, (.24, 2.46, 1.47)), e=lin), (h.x - .17, h.y, h.z - .06), 40, w.headM @ Vector((.03, -.09, .01)), seed=16, hand=.7)

    return fr


# ================================================================================================= 4 the same kitchen
TBL = Vector((-0.55, 1.75, 0.762))


def pile(n=20, seed=5, skip=1.0):
    r = np.random.default_rng(seed)
    N_ = ["gramps", "cake", "moms", "blur", "aunt", "two", "tooth"]
    out = []
    for i in range(n):
        p = drawing.print_(f"p_{N_[i % 7]}.png", 0.105, 0.105, 0.0025)
        a, b = r.uniform(-.56, .56), r.uniform(-.34, .24)
        p.location = (TBL.x + a, TBL.y + b, TBL.z + 0.0012 * i + 0.001)
        p.rotation_euler = (0, 0, r.uniform(-.9, .9) + (0 if r.random() < .3 else PI))
        out.append(p)
    return out


JAT = (-0.55, 2.42, 0.20)



WST = (.62, 1.60, 0)  # where he stands: the end of the table, facing along it


def a08(d, ev):
    """the same frame as two years ago. now she is the one looking"""
    sets.kitchen("evening")
    cube((-0.55, 2.42, 0.10), (.36, .34, .20), sets.wood("#8a5a36"), .01)
    j, m = cast.june(("pinch", "pinch")), cast.mom()
    many(60, 3)
    p = drawing.print_("p_group.png", .105, .105, .003)
    c = camera(2.8)
    tj = talk(ev, "june")
    a = ev["j1"][0]

    def fr(f, t):
        up = K(t, (a - .35, 0), (a + .15, 1))
        j.key(f, **act(tj, f, 1.0, at=JAT, face=0, bend=(.20 - .06 * up, 0, 0), headr=(.32 * (1 - up), 0, .10 * wob(t, 3)), aim=(.62, 1.6, 1.45), aimw=.55 * up, handR=("c", -.13 + .06 * wob(t, 4, 1.2) * (1 - up), -.36, 1.02), handL=("c", .15 + .05 * wob(t, 5, 1.3) * (1 - up), -.36, 1.02), poleR=(-1, .3, -.5), poleL=(1, .3, -.5), worry=.2, brow=(.2, .3), blink=blinks(t, (.5, 1.7))))
        put(p, Matrix.Translation(j.hw["R"] @ Vector((.02, -.04, -.10))) @ R(.5, 0, PI), f)
        m.key(f, at=(-1.02, 3.02, 0), face=PI + .05, bend=(.14, 0, .05 * wob(t, 3, .9)), handR=("c", -.12 + .05 * wob(t, 5, 1.7), -.38, 1.02), handL=("c", .12 + .05 * wob(t, 6, 1.9), -.38, 1.02), headr=(.24, 0, .06 * wob(t, 7, .5)))
        cam_key(c, f, Vector(WIDE[0]).lerp(Vector(WIDE[1]), t / max(d, .1)), WIDE[2], 29, (-.55, 2.3, 1.05), seed=2, hand=.5)

    return fr


def wes_table(w, f, t, tk=None, **k):
    b = dict(at=WST, face=-PI / 2 + .12, bend=(.07, 0, 0), handL=("c", .20, -.05, .87), hip=(0, 0, .004 * math.sin(t * 1.9)))
    b.update(k)
    w.key(f, **(act(tk, f, .8, **b) if tk else b))


def even_key(e=12, sky=0):
    light("AREA", (-.25, .95, 1.95), (.55, 1.6, 1.45), e, "#ffe9d2", .5)
    if sky:  # what is left of the daylight, on the side of his face we see
        light("AREA", (-.55, 1.15, 1.25), (.55, 1.6, 1.45), sky, "#bcd4ff", .7)
    light("AREA", (1.6, 2.6, 2.1), (.6, 1.65, 1.5), e * .9, "#ffb577", .4)


def a09(d, ev):
    sets.kitchen("evening")
    even_key()
    w = cast.wes(("hold", "relax"))
    ph = sets.phone(None, 1.3)
    glow(ph, .8)
    P, a = hold_phone(w, two=False)
    many(40, 3)
    c = camera(2.0)
    tk = talk(ev, "wes")

    def fr(f, t):
        wes_table(w, f, t, tk, bend=(.12, 0, 0), headr=(.26, .02, 0), look=(.02 * math.sin(t * 7), -.26), sleepy=.45, blink=blinks(t, (.35, 1.5)), **a)
        put(ph, P(w.Hc), f)
        cam_key(c, f, K(t, (0, (-.22, 1.24, 1.30)), (d, (-.17, 1.27, 1.31))), w.headM @ Vector((0, -.02, -.10)), 36, w.headM @ Vector((.03, -.09, .01)), seed=3, hand=.9)

    return fr


def june_close(d, ev, line, up_t, kind):
    sets.kitchen("evening")
    j = cast.june(("pinch", "pinch"))
    j.tuck = True
    many(44, 3)
    light("AREA", (.45, 1.05, 1.65), (-.5, 2.3, 1.15), 5, "#ffd9ac", .4)
    p = drawing.print_("p_group.png")
    if kind == "give":
        drawing.finished(p)
    c = camera(1.9)
    tk = talk(ev, "june")
    him = Vector((.60, 1.55, 1.52))

    def fr(f, t):
        up = K(t, (up_t, 0), (up_t + .5, 1))
        if kind == "ask":
            ex = dict(worry=.35 + .45 * up, frown=.10 + .25 * K(t, (ev[line][1] - .2, 0), (ev[line][1] + .3, 1)), brow=(.15, .2), wide=.12 * up)
            hd = dict(headr=(.30 * (1 - up), .06 * up, .10 * wob(t, 2, .9) * (1 - up)), look=(.16 * math.sin(t * 5.2) * (1 - up), -.26 * (1 - up)))
        else:
            ex = dict(smile=.28 + .22 * K(t, (ev[line][1] - .1, 0), (ev[line][1] + .5, 1)), brow=(.25, .3), wide=.10, worry=.05)
            hd = dict(headr=(0, .10 * K(t, (ev[line][0], 0), (ev[line][0] + .5, 1)), 0))
            up = 1
        j.key(f, **act(tk, f, 1.0, at=JAT, face=.16 * up, bend=(.14, 0, 0), aim=him, aimw=.62 * up, gaze=him if up > .5 else None, handR=("c", -.105, -.35, 1.10), handL=("c", .105, -.35, 1.10), poleR=(-1, .3, -.6), poleL=(1, .3, -.6), blink=blinks(t, (up_t + .06, ev[line][1] + .35)), **hd, **ex))
        q = (j.hw["R"] @ Vector((0, -.03, -.09)) + j.hw["L"] @ Vector((0, -.03, -.09))) / 2
        put(p, Matrix.Translation(q + Vector((0, 0, .005))) @ R(.55, 0, PI), f)
        a, b = ((-.22, 1.56, 1.19), (-.25, 1.64, 1.185)) if kind == "ask" else ((-.12, 1.72, 1.24), (-.16, 1.79, 1.23))
        cam_key(c, f, K(t, (0, a), (d, b), e=lin), j.headM @ Vector((0, -.02, -.035)), 40, j.headM @ Vector((0, -.08, .004)), seed=7, hand=.7)

    return fr


def a10(d, ev):
    return june_close(d, ev, "j2", .12, "ask")


def a11(d, ev):
    """her mother has heard this before"""
    sets.kitchen("evening")
    m = cast.mom()
    light("AREA", (.55, 2.2, 1.9), (-.35, 3.0, 1.45), 9, "#ffd9ac", .4)
    c = camera(1.8)
    tn = ev["turn"]

    def fr(f, t):
        st = K(t, (tn - .35, 1), (tn - .05, 0))
        r = K(t, (tn, 0), (tn + .75, 1))
        m.key(f, at=(-.40, 3.02, 0), face=PI - .75 * r, bend=(.14 - .10 * r, 0, .05 * wob(t, 3, .9) * st - .50 * r), handR=("c", -.12 + .05 * wob(t, 5, 1.9) * st, -.36, 1.02), handL=("c", .12 + .05 * wob(t, 6, 2.1) * st, -.36, 1.02), headr=(.26 * (1 - r), .04 * r, -.85 * r), look=(-.38 * r, -.12 * r), worry=.4 + .55 * r, frown=.25 * r, open=.13 * r, wide=.18 * r, blink=blinks(t, (tn + .12, tn + 1.1)))
        cam_key(c, f, K(t, (0, (.36, 2.02, 1.44)), (d, (.27, 2.14, 1.44)), e=lin), m.headM.translation + Vector((0, 0, -.02)), 40, m.headM.translation + Vector((.06, -.06, .01)), seed=5, hand=.7)

    return fr


def a12(d, ev):
    """the last stroke is the smile"""
    sets.kitchen("evening")
    j = cast.june(("relax", "pinch"))
    pile(16, 9)
    p = drawing.print_("p_group.png")
    base = Matrix.Translation((-.56, 2.03, TBL.z + .034)) @ R(0, 0, PI + .07)
    put(p, base)
    D = drawing.Drawing(p)
    k, sm = -.6, ev["smile"]  # the camera is already moving in when we cut to it
    D.schedule(dict(head=(-9, -8), hair=(-8, -7), body=(-7, -6), arm=(-6, -5), phone=(-5, -4), eyes=(.02, sm - .50), smile=(sm - .32, sm + .50)))
    mk = drawing.marker()
    pen = R(-.62, 0, 0) @ R(0, .55, 0)
    # in the hand: the pen passes between thumb and finger
    hold = T(.030, -.056, -.112)
    light("AREA", (-.95, 1.55, 1.45), (-.55, 2.0, .78), 3.5, "#ffe6c4", .35)
    c = camera(3.2)
    end = d

    def fr(f, t):
        x, y, z = D.key(t, f)
        tip = base @ Vector((x, y, z + .0012))
        M = Matrix.Translation(tip) @ Vector((-.42, .50, .80)).to_track_quat("Z", "Y").to_matrix().to_4x4()
        put(mk, M, f)
        g = M @ Vector((0, 0, .030))
        hr = R(1.05, 0.25, -.15 + PI * 0).to_3x3()
        # her right hand, seen from over her shoulder
        zz = -Vector((.22, -.74, -.62)).normalized()
        xx = Vector((.80, .10, -.58))
        xx = (xx - zz * xx.dot(zz)).normalized()
        rot = Matrix((xx, zz.cross(xx), zz)).transposed()
        off = rot @ (Vector((.036, -.052, -.104)) * j.s)
        j.key(f, at=(-.77, 2.27, .12), face=.35, bend=(.10, 0, 0), handR=lambda Hc, He: (g - off, rot), poleR=(-1, .6, -.2), handL=("c", .16, -.40, .99), poleL=(1, .3, -.4), headr=(.2, 0, 0))
        w0 = base @ Vector((.022, -.004, 0))
        w1 = base @ Vector((.046, -.004, 0))
        w2 = base @ Vector((.047, .013, 0))
        q = Vector(K(t, (sm - .5, tuple(w1)), (sm + .35, tuple(w2))))
        r = K(t, (k - .2, (.015, .125, .165)), (sm - .5, (.0, .118, .155)), (sm + .4, (-.012, .066, .092)), (d, (-.016, .060, .086)))
        cam_key(c, f, q + Vector(r), q, 33, q, seed=3, hand=.16)

    show(j.head.e, False, 0)
    return fr



def a13(d, ev):
    """he looks at it"""
    sets.kitchen("evening")
    even_key(7, 9)
    w = cast.wes(("pinch", "pinch"))
    p = drawing.print_("p_group.png")
    drawing.finished(p)
    many(40, 3)
    c = camera(1.9)
    tk = talk(ev, "wes")
    a, b = ev["w5"]

    def fr(f, t):
        g = K(t, (a - .4, 0), (a + .3, 1))
        wes_table(w, f, t, tk, bend=(.12, 0, 0), headr=(.27 - .03 * g, .05 * g, 0), look=(.03 * math.sin(t * 2.6), -.28), worry=.35 + .4 * g, smile=.16 * g, press=.2, brow=(.1, .25 * g), blink=blinks(t, (.3, a - .25, b + .1)), handR=("c", -.105, -.34, 1.13), handL=("c", .105, -.34, 1.13), poleR=(-1, .3, -.6), poleL=(1, .3, -.6))
        q = (w.hw["R"] @ Vector((.02, -.03, -.09)) + w.hw["L"] @ Vector((-.02, -.03, -.09))) / 2
        put(p, Matrix.Translation(q + Vector((-.005, 0, .02))) @ R(0, 0, -PI / 2) @ R(.95, 0, 0), f)
        cam_key(c, f, K(t, (0, (-.17, 1.40, 1.36)), (d, (-.12, 1.42, 1.37)), e=lin), w.headM @ Vector((0, -.02, -.055)), 38, w.headM @ Vector((.03, -.09, .01)), seed=2, hand=.8)

    return fr


def a14(d, ev):
    return june_close(d, ev, "j4", -.6, "give")


def a15(d, ev):
    """it lands"""
    sets.kitchen("evening")
    even_key(7, 9)
    w = cast.wes(("pinch", "pinch"))
    c = camera(1.7)

    def fr(f, t):
        g = K(t, (.15, 0), (.9, 1))
        wes_table(w, f, t, None, bend=(.10, 0, 0), headr=(.10 + .16 * K(t, (.7, 0), (1.3, 1)), .03, 0), aim=(-.55, 2.3, 1.1), aimw=.30, look=(.10 * (1 - g), -.10 - .16 * K(t, (.8, 0), (1.2, 1))), worry=.45 + .5 * g, smile=.18 * (1 - g), press=.15 + .75 * g, frown=.30 * g, squint=.22 * g, brow=(.1, .1), blink=blinks(t, (.35, 1.0, 1.32)), handR=("c", -.105, -.34, 1.10), handL=("c", .105, -.34, 1.10))
        cam_key(c, f, K(t, (0, (-.17, 1.56, 1.42)), (d, (-.10, 1.57, 1.425)), e=lin), w.headM @ Vector((.005, -.03, .0)), 40, w.headM @ Vector((.036, -.09, .01)), seed=2, hand=.6)

    return fr


# ================================================================================================= 5 the fridge
FD = 0.42  # how far the door is open


def night_kitchen(col="#dff0ff", e=26):
    fr = sets.kitchen("night")
    L = light("POINT", fr["light"], (0, 0, 0), e, col, 0.08)
    L2 = light("AREA", (1.05, 3.12, 1.25), (1.02, 1.6, 1.1), e * .55, col, .16, 1.35)
    L2.visible_camera = False
    fr["door"].rotation_euler = (0, 0, FD)
    # the photo, under a magnet, on the outside of the door
    p = drawing.print_("p_group.png")
    drawing.finished(p)
    p.parent = fr["door"]
    p.scale = (1.35,) * 3
    p.location, p.rotation_euler = (-.50, -.0725, 1.43), (PI / 2, .05, 0)
    mg = lathe([(.0001, 0), (.015, 0), (.015, .006), (.0001, .008)], pbr("#e8543f", .3, coat=.5), (-.50, -.074, 1.518), 24, (PI / 2, 0, 0))
    mg.parent = fr["door"]
    for i, (x, z, cc) in enumerate(((-.30, 1.62, "#e2b13c"), (-.16, 1.20, "#3c8f8a"), (-.12, 1.60, "#7d5ba6"))):
        q = lathe([(.0001, 0), (.013, 0), (.013, .006), (.0001, .008)], pbr(cc, .3), (x, -.072, z), 20, (PI / 2, 0, 0))
        q.parent = fr["door"]
    note = cube((-.15, -.0715, 1.10), (.10, .001, .14), pbr("#f3e9a8", .8), 0)
    note.parent = fr["door"]
    return fr, p, L, L2



def a16(d, ev):
    """pull back from the drawing until he is small, and she is there"""
    fr_, p, L, L2 = night_kitchen(e=40)
    w = cast.wes(("relax", "fist"))
    c = camera(2.6)
    bpy.context.view_layer.update()
    ph = fr_["door"].matrix_world @ Vector((-.48, -.08, 1.43))
    n = (fr_["door"].matrix_world.to_3x3() @ Vector((0, -1, 0))).normalized()
    bp = ev["m3"][0] + .1
    m = cast.mom()
    light("AREA", (-1.4, -1.0, 2.1), (-.5, .3, 1.3), 9, "#ffb877", .5)
    ex = (fr_["door"].matrix_world.to_3x3() @ Vector((1, 0, 0))).normalized()

    def fr(f, t):
        jmp = 0
        w.key(f, at=(1.10, 2.36, 0), face=PI - .25, bend=(.10 - .08 * jmp, 0, 0), aim=ph, aimw=.6, headr=(.05 - .10 * jmp, -.05, 0), shrug=.9 * jmp, hip=(0, 0, .004 * math.sin(t * 1.9)), handR=("c", -.20, -.05, .87), handL=("c", .20, -.06, .87), worry=.5)
        s = K(t, (.35, 0), (max(bp - .1, 2.2), 1), (d + .5, 1.06))
        a0 = ph + n * .27 + ex * .05
        a1 = Vector((1.62, 2.20, 1.52))
        a2 = Vector((-.62, -.75, 1.30))
        pos = a0.lerp(a1, min(1, s / .35)).lerp(a2, max(0, (s - .18) / .82))
        tg = (ph + ex * .055 * (1 - min(1, s * 4))).lerp(Vector((1.02, 2.9, .98)), K(s, (.1, 0), (.8, 1)))
        m.key(f, at=(-.46, .42, 0), face=PI - .62, aim=(1.10, 2.36, 1.4), aimw=.5, handR=("c", -.08, -.17, 1.12), handL=("c", .10, -.19, 1.08), headr=(0, .07, 0), hip=(.02, 0, .004 * math.sin(t * 1.7)))
        cam_key(c, f, pos, tg, K(s, (0, 40), (1, 29), e=lin), ph.lerp(Vector((1.0, 2.4, 1.2)), min(1, s * 2)), seed=6, hand=.5)

    return fr



def fridge_face(d, ev):
    fr_, p, L, L2 = night_kitchen()
    w = cast.wes(("relax", "relax"))
    light("AREA", (1.75, 2.35, 1.85), (1.12, 2.3, 1.5), 3.4, "#ffcf9e", .3)
    bpy.context.view_layer.update()
    return w, fr_["door"].matrix_world @ Vector((-.50, -.08, 1.45))


def a17(d, ev):
    """he does not turn round"""
    w, ph = fridge_face(d, ev)
    m = cast.mom()
    c = camera(1.8)
    tk = talk(ev, "wes")
    a, b = ev["w6"]

    def fr(f, t):
        g = K(t, (0, 0), (.5, 1), (b, 1), (b + .4, .2))
        w.key(f, **act(tk, f, .8, at=(1.10, 2.36, 0), face=PI - .25, bend=(.07, 0, 0), aim=ph, aimw=.45, headr=(.04, -.05, .20 * g), look=(.40 * g, .02), sleepy=.2, worry=.35, brow=(.1, .3 * g), press=.2, frown=.1, smile=.06, shrug=.35 * K(t, (a, 0), (a + .3, 1), (b, 1), (b + .4, 0)), blink=blinks(t, (.25, b + .15)), hip=(0, 0, .004 * math.sin(t * 1.9))))
        m.key(f, at=(-.46, .42, 0), face=PI - .6)
        cam_key(c, f, K(t, (0, (1.335, 2.92, 1.52)), (d, (1.31, 2.89, 1.52))), w.headM @ Vector((0, -.05, .000)), 34, w.headM @ Vector((.036, -.09, .01)), seed=5, hand=.7)

    return fr


def a18(d, ev):
    """one word"""
    fr_, p, L, L2 = night_kitchen()
    sets.hall_behind()
    m = cast.mom(("relax", "relax"))
    light("AREA", (.65, 1.25, 1.60), (-.45, .42, 1.4), 9.5, "#dfe9fb", .5)
    light("AREA", (-1.25, -.45, 2.0), (-.45, .42, 1.45), 13, "#ffb877", .4)
    c = camera(1.7)
    tk = talk(ev, "mom")
    a, b = ev["m4"]

    def fr(f, t):
        g = K(t, (b - .1, 0), (b + .7, 1))
        w_ = Vector((1.10, 2.36, 1.45))
        m.key(f, **act(tk, f, .75, at=(-.46, .42, 0), face=PI - .62, aim=w_, aimw=.75, gaze=w_, headr=(.02 + .05 * g, .06, 0), worry=.75 + .2 * g, frown=.1, smile=.16 * (1 - .6 * g), press=.45 * g, squint=.18, brow=(.1, .1), blink=blinks(t, (.2, b + .25)), handR=("c", -.08, -.17, 1.12), handL=("c", .10, -.19, 1.08), hip=(.02, 0, .004 * math.sin(t * 1.7))))
        cam_key(c, f, K(t, (0, (.06, 1.20, 1.45)), (d, (.01, 1.12, 1.45)), e=lin), m.headM @ Vector((0, -.03, .0)), 50, m.headM @ Vector((0, -.09, .008)), seed=8, hand=.6)

    return fr


def a19(d, ev):
    """he shuts the fridge; pushes his hair back; there he is"""
    fr_, p, L, L2 = night_kitchen()
    w = cast.wes(("flat", "relax"))
    # second hair, pushed back, swapped in under the hand
    import head as H
    S = w.S
    hb = lambda S_: H.wes_hair(S_, back=1.0)
    hb.key = "wesback"
    w2 = H.Head(dict(S), hb, cast.BR, 0.0019)
    keep = [o for o in w2.e.children_recursive if o.type == "CURVES"]
    for o in [q for q in w2.e.children_recursive if q not in keep]:
        o.hide_render = True
    w2.e.parent = w.head.e
    front = [o for o in w.head.e.children_recursive if o.type == "CURVES" and o not in keep]
    big = max(front, key=lambda o: len(o.data.points))
    # same strands, one groom per frame between the two, so it really moves back under his hand
    import inspect
    sw = ev["sw"]
    f0, f1 = round((sw - .12) * FPS), round((sw + .38) * FPS)
    mids = {}
    for g in range(f0 + 1, f1):
        b = K(g, (f0, 0.0), (f1, 1.0))
        P, ra = H.cached(f"wesmid{b:.4f}" + repr(sorted(S.items(), key=lambda q: q[0])) + inspect.getsource(H.wes_hair) + inspect.getsource(H.groom), lambda: H.wes_hair(S, back=b))
        mids[g] = H.curves_obj("mid", P, ra, H.hair_mat(cast.BR))
        mids[g].parent = w2.e
    moon = light("AREA", (-.95, 3.35, 1.95), (.30, 2.3, 1.45), 34, "#8fb2ff", .8)
    warm = light("AREA", (1.6, 1.3, 1.9), (.35, 2.3, 1.45), 5.0, "#ffcf9e", .5)
    c = camera(2.2)
    sw = ev["sw"]
    pic, real = sw - 1.1, sw + .62
    at = (.38, 2.35, 0)

    def fr(f, t):
        cl = K(t, (.25, 0), (.75, 1))
        kv(L.data, "energy", 26 * (1 - cl), f)
        kv(L2.data, "energy", 14 * (1 - cl), f)
        up = K(t, (sw - .75, 0), (sw - .12, .55), (sw + .32, 1), (sw + .75, 1), (sw + 1.35, 1.6))
        hp = K(up, (0, (-.20, -.06, .87)), (.55, (-.10, -.235, 1.545)), (1, (-.105, -.045, 1.665)), (1.6, (-.20, -.05, .90)), e=lin)
        dec = K(t, (pic - .4, 0), (pic + .3, 1))
        w.key(f, at=at, face=PI + .55 - .10 * dec, bend=(.12 - .10 * dec, 0, 0), headr=(.20 - .20 * dec - .06 * K(t, (sw - .1, 0), (sw + .3, 1)), .03 * wob(t, 2, .6), .04 * wob(t, 3, .5)), look=(.0, -.22 + .24 * dec), sleepy=.25 * (1 - dec), worry=.55 * (1 - .7 * dec), press=.35, frown=.12, brow=(-.15 * dec, -.15 * dec), handR=("c", *hp), poleR=(-1, .1, -.35),
              blink=blinks(t, (.7, sw - .02, real + .55)))
        kv(big, "hide_render", f > f0, f)
        for o in keep:
            kv(o, "hide_render", f < f1, f)
        for g, o in mids.items():
            kv(o, "hide_render", f != g, f)
        fc = w.headM @ Vector((0, -.09, .012))
        pos = Vector(K(t, (0, (-.42, 3.32, 1.42)), (d, (-.14, 3.06, 1.49))))
        cam_key(c, f, pos, w.headM @ Vector((0, -.04, -.010)), K(t, (0, 34), (d, 46)), fc, seed=8, hand=.8)

    return fr



# ================================================================================================= 6 he asks us
def selfie(d, ev, mood, nearer=Vector((0, 0, 0))):
    """his own phone, propped on the desk: he is talking to us"""
    h = sets.bedroom()
    sets.night_light(1.2, 1.0)
    light("POINT", h["lamp"], (0, 0, 0), 20, "#ffb468", 0.05)
    w = cast.wes(("relax", "relax"), back=.42)  # he has just pushed it off his face, and it is only half back
    scr = light("AREA", (.10, 1.62, 1.22), (-.62, 2.3, 1.2), 5.2, "#e4ebf8", .10, .18)
    scr.visible_camera = False
    light("AREA", (.55, 1.2, 1.9), (-.6, 2.3, 1.2), 11, "#ffd6ad", .4)
    c = camera(2.8)
    tk = talk(ev, "wes")
    cam0 = Vector((.02, 1.90, 1.13))

    def fr(f, t):
        if mood == "vow":  # hurt, and trying not to be
            a, b = ev["w7"], ev["w8"]
            on = K(t, (a[0] - .85, 0), (a[0] - .3, 1), (a[1] - .8, 1), (a[1] - .3, .3), (a[1] + .3, .2), (b[0] + .1, 1), (b[1] - .1, 1), (b[1] + .25, .1))
            ex = dict(worry=1.0, frown=.35, press=.35 * (1 - on), brow=(.15, .25), sleepy=.18, blink=blinks(t, (.3, a[0] + 1.3, a[1] + .1, b[0] - .2, b[1] + .3)))
            hd = (.14 * (1 - on), .05 * wob(t, 2, .8), .10 * wob(t, 4, .7) + .22 * (1 - on))
            lk = (.35 * (1 - on), -.26 * (1 - on))
            cam = cam0 + nearer + Vector((.10, -.05, 0)) * (1 - t / d)
            br = .05 * K(t, (a[0] - .7, 0), (a[0] - .35, 1), (a[0] - .02, 0))
        elif mood == "king":  # something in him goes quiet: chin down, eyes up, no blinking
            a, b = ev["w15"], ev["w16"]
            on, br = 1, 0
            ch = K(t, (a[0], 0), (a[1], 1))
            ex = dict(worry=.25 * (1 - ch), frown=.55 * ch, squint=.35 * ch, press=.25, smile=.22 * K(t, (b[1] + .15, 0), (b[1] + .8, 1)), brow=(-.55 * ch, -.55 * ch), sleepy=.1, blink=blinks(t, (.2, a[1] + .35)))
            hd = (.02 + .20 * ch, .02 * wob(t, 2, .5), .02 * wob(t, 4, .5))
            lk = (0, .16 * ch)
            cam = cam0 + nearer + Vector((-.17, .13, .045)) * K(t, (0, 0), (d, 1), e=lin)
        elif mood == "you":
            e = ev["w9"]
            you = e[1] - .55
            on, br = 1, 0
            ex = dict(worry=.45, smile=.20 * K(t, (e[0] + .9, 0), (e[0] + 1.5, 1), (you - .3, 1), (you + .1, 0)), brow=(.05, .10 + .35 * K(t, (you - .1, 0), (you + .2, 1))), sleepy=.15, blink=blinks(t, (.25, e[0] + 1.7, you + .75)))
            hd = (0, .05 * wob(t, 2, .8), .08 * wob(t, 4, .7))
            lk = (0, 0)
            cam = cam0 + nearer
        else:
            a = ev["w12"]
            hear = K(t, (a[1] + .35, 0), (a[1] + .6, 1))
            on, br = 1 - hear, 0
            ex = dict(worry=.20, sleepy=.35 * (1 - hear), wide=.25 * hear, press=.45 * K(t, (a[1], 0), (a[1] + .15, 1), (a[1] + .4, 1), (a[1] + .6, 0)), brow=(.0, .45 * K(t, (a[0], 0), (a[0] + .3, 1))), blink=blinks(t, (.2, a[1] + .22)))
            hd = (.02, .06, -.42 * hear)
            lk = (-.35 * hear, 0)
            cam = cam0 + Vector((-.02, .02, 0))
        cam = Vector(cam)
        on_bed(w, f, t, None, act(tk, f, .95, headr=hd, **ex), bend=(.20 - br, 0, 0), frown=.08, aim=cam, aimw=.72, gaze=cam if on > .6 else None, look=lk, handR=("c", -.14, -.32, .90), handL=("c", .15, -.33, .90), shrug=.10 + 2.2 * br)
        cam_key(c, f, cam, w.headM @ Vector((0, -.03, -.075)), 33, w.headM @ Vector((.03, -.09, .01)), seed=2, hand=.35, roll=-.015)

    return fr


def a20(d, ev):
    return selfie(d, ev, "vow")


def c20(d, ev):
    """the turn"""
    return selfie(d, ev, "king", Vector((-.06, .05, -.02)))


def a20b(d, ev):
    """he has picked the phone up"""
    return selfie(d, ev, "you", Vector((-.13, .10, .035)))


def a21(d, ev):
    """A"""
    sets.groomer(.29)
    w, e = cast.wes(("relax", "relax")), cast.dee(("hold", "flat"))
    dog = cast.poodle()
    dog.location, dog.rotation_euler = (.24, 2.0, .725), (0, 0, .35)
    cl = sets.clippers()
    # a cape round his shoulders
    cube((-.55, 2.02, .24), (.36, .36, .48), pbr("#3c8f8a", .4), .02)
    from sdf import mesh, ell, smax, smin, fbm, noise, cap as cp
    def cape(p):
        r = np.interp(p[:, 2], [.55, .80, 1.10, 1.30, 1.40], [.335, .295, .225, .172, .072])
        a = np.arctan2(p[:, 1], p[:, 0])
        rr = np.hypot(p[:, 0], (p[:, 1] + .215 * np.clip((1.33 - p[:, 2]) / .42, 0, 1)) * 1.05)
        ph = a * 7.5 + 2.2 * noise(p * np.array((1, 1, .35)), 5, 2)
        dr = np.clip((1.38 - p[:, 2]) / .55, 0, 1)
        o = (rr - r * (1 + .085 * (1.5 * np.sqrt(np.sin(ph) ** 2 + .015) - 1) * dr + .02 * np.sin(ph * 2.7 + 1) * dr)) * .7
        o = o - .0045 * fbm(p * np.array((1, 1, .4)), 15, 3, 3)
        return smax(smax(o, p[:, 2] - 1.40, .01), .56 - p[:, 2], .01)
    v, t_, _ = mesh("cape5", cape, (-.48, -.70, .52), (.48, .46, 1.44), .011)
    cp_ = meshobj("cape", v, t_, sets.cloth("#d9dfe0", 700, sheen=.35))
    c = camera(2.6)
    buzz, dogs = ev["d3"][0] - .5, ev["dogs"] + .15
    td = talk(ev, "dee")

    def fr(f, t):
        lk = K(t, (dogs - .60, 0), (dogs - .15, 1), (dogs + .55, 1), (dogs + .85, 0))
        z = .010 * math.sin(t * 1.9)
        w.key(f, at=(-.55, 2.02, 0), face=.10, hip=(0, 0, -.30), footR=(-.12, -.40, .085), footL=(.12, -.38, .085), headr=(.02, .02 * wob(t, 3, 2), .0 * lk), look=(.50 * lk, -.02), wide=.45 + .4 * lk, worry=.75, frown=.35, press=.5, brow=(.4, .5), shrug=.5, blink=blinks(t, (.8, dogs - .55, dogs + .75)), handR=("c", -.1, -.2, .86), handL=("c", .1, -.2, .86))
        put(cp_, Matrix.Translation((-.55, 2.02, -.265)) @ R(0, 0, .1), f)
        a = K(t, (buzz - .5, 0), (buzz + .1, 1))
        jit = .0016 * math.sin(t * 150) * a
        tip = w.headM @ Vector((-.170 + jit, -.010, .035))
        M = Matrix.Translation(tip + Vector((-.03, .03, .05)) * (1 + 1.6 * (1 - a))) @ R(.2, 1.25, .2)
        rot = (M @ R(0, 0, -PI / 2)).to_3x3()
        e.key(f, **act(td, f, 1.15, at=(-1.10, 2.40, 0), face=.80, bend=(.10, 0, 0), aim=w.headM @ Vector((-.08, 0, .1)), aimw=.6, handR=lambda Hc, He: (Vector((-.80, 2.10, 1.55)).lerp(tip + Vector((-.17, .06, -.01)), a), (R(0, PI / 2, 0) @ R(0, 0, .3)).to_3x3()) if False else (tip + Vector((-.150, .03, .0 + .07 * (1 - a))), (R(0, -1.35, 0) @ R(0, 0, PI)).to_3x3()),
              poleR=(-.6, .2, -1), handL=("c", .20, -.30, 1.22), smile=.9, open=.12, squint=.2, blink=blinks(t, (1.3, 3.0, 4.6))))
        hm = e.hw["R"]
        put(cl, Matrix.Translation(hm @ Vector((.030, -.012, -.085))) @ R(.1, 1.05, 0), f)
        dog.rotation_euler = (0, 0, .35 - .55 * lk + .05 * wob(t, 6, 1.3))
        dog.keyframe_insert("rotation_euler", frame=f)
        cam_key(c, f, K(t, (0, (-.86, .02, 1.42)), (dogs - .95, (-.86, .26, 1.42)), (dogs + .05, (-.12, -.32, 1.26)), (d, (-.10, -.28, 1.25))), K(t, (0, (-.86, 2.1, 1.26)), (dogs - .95, (-.88, 2.1, 1.27)), (dogs + .05, (-.12, 2.05, 1.13)), (d, (-.11, 2.05, 1.12))), K(t, (0, 34), (d, 33)), (-.54, 1.95, 1.35), seed=9, hand=.9)

    return fr



def a22(d, ev):
    """B"""
    sets.yard()
    sets.sky("#3a5590", "#ffb27e", 1.15)
    light("SUN", (-6, 9, 1.6), (0, 0, 0), 4.5, "#ffb07a", .02)
    light("AREA", (.9, -1.6, 2.2), (0, .9, 1.1), 150, "#b9cbf2", 1.4)
    w, p = cast.wes(("relax", "relax")), cast.grandpa(("relax", "hold"), track=True)
    w.tuck = True
    steel = pbr("#c9ccd2", .25, .9)
    wh = link(bpy.data.objects.new("whistle", None))
    for o in (cyl((-.012, 0, 0), (.012, 0, 0), .013, steel, 20), cube((0, -.018, .008), (.018, .030, .010), steel, .002)):
        o.parent = wh
    cord = [cyl((sx * .012, 0, .008), (sx * .075, .045, .225), .0022, pbr("#f0ece0", .6), 8) for sx in (-1, 1)]
    for o in cord:
        o.parent = wh
    mug = lathe([(.0001, 0), (.038, 0), (.040, .004), (.040, .092), (.036, .092), (.036, .010), (.0001, .010)], pbr("#f2ead8", .3, coat=.5), (0, 0, 0), 32)
    c = camera(2.2)
    td = talk(ev, "pop")
    a, b = ev["w11"], ev["p3"]

    def fr(f, t):
        pant = math.sin(t * 9.0)
        sag = K(t, (b[1] - 1.1, 0), (b[1] - .4, 1))
        w.key(f, at=(-.26, 1.0, 0), face=.30, hip=(0, .13, -.185 - .02 * sag), bend=(.80 + .030 * pant + .06 * sag, 0, 0), headr=(-.66 + .03 * pant + .26 * sag, .06, .10), open=.55 + .20 * pant, worry=1, frown=.4, sleepy=.45, squint=.3, shrug=.5 + .35 * pant, blink=blinks(t, (.6, 2.1, b[0] + .5, b[1] - .3)),
              handR=("w", 0, 0, 0) if False else Vector((-.405, .735, .625 - .015 * sag)), handL=Vector((-.10, .70, .625 - .015 * sag)), poleR=(-1, .3, .2), poleL=(1, .3, .2), footR=(-.17, 0, .085), footL=(.17, -.02, .085))
        sp = K(t, (b[0] - .5, 0), (b[0], 1))
        p.key(f, **act(td, f, 1.1, at=(.42, 1.18, 0), face=-.30, bend=(-.03, 0, 0), headr=(.05, 0, .25 * (1 - sp)), aim=w.headM.translation, aimw=.55, smile=.35 + .35 * K(t, (b[1] - .2, 0), (b[1] + .2, 1)), brow=(.3 * sp, .5 * sp), squint=.25, handL=("c", .13, -.27, 1.20), poleL=(1, .4, -.6), handR=("c", -.24, .02, .93), poleR=(-1, .6, 0), blink=blinks(t, (.9, 2.6, b[1]))))
        put(wh, p.Hc @ T(0, -.155, 1.17), f)
        hm = p.hw["L"]
        put(mug, Matrix.Translation(hm @ Vector((-.012, -.045, -.075)) + Vector((0, 0, -.045))), f)
        cam_key(c, f, K(t, (0, (-.10, -1.35, 1.02)), (b[0] - .4, (-.06, -1.22, 1.05)), (d, (.02, -1.10, 1.12))), K(t, (0, (.04, 1.05, .98)), (b[0] - .4, (.05, 1.05, 1.00)), (d, (.10, 1.05, 1.08))), 33, (.1, 1.0, 1.3), seed=3, hand=.8)

    return fr


def a23(d, ev):
    return selfie(d, ev, "joke")


# ================================================================================================= 7 the camera
def a24(d, ev):
    """she is in the doorway, with the light behind her"""
    h = sets.bedroom()
    bpy.data.objects.remove(h["oldcam"]) if False else show(h["oldcam"], False, 0)
    sets.doorway()
    light("AREA", (.75, 3.40, 1.75), (.4, .4, .9), 40, "#6f9cff", .95, .95)
    light("AREA", (-.35, 1.5, 1.35), (.5, .1, 1.0), 13, "#ffdcb8", .5)
    light("AREA", (.55, -1.35, 2.1), (.55, 0, 1.0), 42, "#ffbe78", .5)
    world("#1a2338", .5, 1.5)
    j = cast.june(("hold", "hold"))
    oc = sets.old_camera(1.0)
    c = camera(2.0)
    tk = talk(ev, "june")
    a, b = ev["j5"]
    him = Vector((-.55, 2.3, 1.2))

    def fr(f, t):
        dn = K(t, (b - 1.3, 0), (b - .8, 1), (b + .1, 1), (b + .5, 0))
        j.key(f, **act(tk, f, .85, at=(.52, .10, 0), face=PI + .22, bend=(.03, 0, 0), aim=him.lerp(Vector((.45, .6, .55)), .55 * dn), aimw=.75, gaze=him.lerp(Vector((.46, .36, .72)), dn), worry=.35, wide=.12, brow=(.25, .3), blink=blinks(t, (.4, b - 1.25, b + .2)), handR=("c", -.115, -.25, 1.075), handL=("c", .115, -.25, 1.075), poleR=(-1, .3, -.7), poleL=(1, .3, -.7), hip=(.01 * wob(t, 3, .7), 0, 0)))
        q = (j.hw["R"].translation + j.hw["L"].translation) / 2
        m_ = j.hw["R"].translation - j.hw["L"].translation
        yaw = math.atan2(m_.y, m_.x)
        put(oc, Matrix.Translation(q + Vector((0, .055, .012))) @ R(0, 0, yaw + PI) @ R(.10, 0, 0), f)
        cam_key(c, f, K(t, (0, (-.02, 1.74, 1.04)), (d, (.12, 1.36, 1.00)), e=lin), K(t, (0, (.51, .1, .86)), (d, (.51, .1, .85)), e=lin), 34, (.5, .2, .95), seed=6, hand=.7)

    return fr


def a25(d, ev):
    """he has stopped breathing"""
    h = sets.bedroom()
    sets.night_light(1.3, 1.2)
    light("POINT", h["lamp"], (0, 0, 0), 20, "#ffb468", 0.05)
    light("AREA", (.55, .75, 1.7), (-.6, 2.3, 1.2), 17, "#ffce9e", .4)
    w = cast.wes()
    c = camera(1.7)
    tk = talk(ev, "wes")
    a, b = ev["w13"]
    her = Vector((.50, .25, .80))

    def fr(f, t):
        on_bed(w, f, t, None, act(tk, f, .8, headr=(.02, .04, 0), worry=.45, wide=.42 * K(t, (.1, 0), (.4, 1)), brow=(.35, .45), press=.05, open=.10), bend=(.16, 0, -.25), frown=.05, sleepy=0, aim=her, aimw=.62, gaze=her, look=(0, 0), handR=("c", -.14, -.32, .90), handL=("c", .15, -.33, .90), blink=blinks(t, (.12,)))
        cam_key(c, f, K(t, (0, (-.12, 1.62, 1.18)), (d, (-.17, 1.70, 1.185)), e=lin), w.headM @ Vector((0, -.03, -.008)), 40, w.headM @ Vector((.034, -.09, .01)), seed=4, hand=.6)

    return fr


def a26(d, ev):
    """over her shoulder: 35 of 36, and him, out of focus, looking at it"""
    h = sets.bedroom()
    show(h["oldcam"], False, 0)
    sets.night_light(1.2, 1.0)
    light("POINT", h["lamp"], (0, 0, 0), 26, "#ffb468", 0.05)
    light("AREA", (.95, .25, 1.75), (.48, .4, .8), 3.4, "#ffcf9e", .3)
    light("AREA", (-.25, .9, 1.5), (.45, .5, .8), 3.0, "#bcd0ff", .25)
    light("AREA", (-.10, 1.65, 1.9), (-.7, 2.3, 1.1), 14, "#ffd0a0", .4)
    w = cast.wes()
    j = cast.june(("hold", "hold"))
    oc = sets.old_camera(1.0)
    c = camera(2.4)
    a, b = ev["j6"]
    sp = [o for o in oc.children_recursive if o.name.startswith("strap")]

    def fr(f, t):
        j.key(f, at=(.52, .10, 0), face=PI + .22, bend=(.05, 0, 0), headr=(.30, 0, 0), handR=("c", -.115, -.25, 1.075), handL=("c", .115, -.25, 1.075), poleR=(-1, .3, -.7), poleL=(1, .3, -.7), hip=(0, 0, .002 * math.sin(t * 2.2)))
        q = (j.hw["R"].translation + j.hw["L"].translation) / 2
        m_ = j.hw["R"].translation - j.hw["L"].translation
        yaw = math.atan2(m_.y, m_.x)
        M = Matrix.Translation(q + Vector((0, .055, .012))) @ R(0, 0, yaw + PI) @ R(-.16, 0, 0)
        put(oc, M, f)
        on_bed(w, f, t, None, {}, bend=(.18, 0, -.25), sleepy=0, headr=(.02, 0, 0), aim=(.5, .3, .8), aimw=.6, gaze=(.5, .3, .8), look=(0, 0), worry=.5, wide=.3, handR=("c", -.14, -.32, .90), handL=("c", .15, -.33, .90))
        ct = M @ Vector((.0535, .0055, .044))
        up = K(t, (0, 0), (d, 1), e=lin)
        pos = M @ Vector(K(up, (0, (.015, .098, .165)), (1, (.0525, .050, .118)), e=lin))
        tg = M @ Vector(K(up, (0, (.150, -.30, .00)), (.55, (.075, -.06, .036)), (1, (.0525, .004, .045)), e=lin))
        cam_key(c, f, pos, tg, K(up, (0, 27), (1, 46), e=lin), ct, seed=3, hand=.10)

    show(j.head.e, False, 0)
    return fr


SHOTS = ["a%02d" % i for i in range(1, 21)] + ["a20b"] + ["a%02d" % i for i in range(21, 27)]
